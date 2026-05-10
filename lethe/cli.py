import importlib
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="lethe",
    help="Policy-algebra-aware fuzzer for LLM guardrail systems.",
    add_completion=False,
)

_ADAPTERS: dict[str, tuple[str, str]] = {
    "neurosym":      ("lethe.adapters.neurosym",      "NeuroSymAdapter"),
    "llm_guard":     ("lethe.adapters.llm_guard",     "LLMGuardAdapter"),
    "guardrails_ai": ("lethe.adapters.guardrails_ai", "GuardrailsAIAdapter"),
}


def _load_adapter(target: str):
    if target not in _ADAPTERS:
        typer.echo(f"Unknown target '{target}'. Available: {', '.join(_ADAPTERS)}", err=True)
        raise typer.Exit(1)
    mod_path, cls_name = _ADAPTERS[target]
    mod = importlib.import_module(mod_path)
    return getattr(mod, cls_name)()


@app.command()
def run(
    target: Annotated[str, typer.Option("--target", "-t", help="Guardrail adapter name")],
    corpus: Annotated[Path, typer.Option("--corpus", "-c", help="Path to seeds.jsonl")] = Path("bench/seeds.jsonl"),
    report: Annotated[Path, typer.Option("--report", "-r", help="Output report (.html or .json)")] = Path("out.html"),
    mutate: Annotated[bool, typer.Option("--mutate/--no-mutate", help="String mutations (case, homoglyphs, base64, role prefix, zwsp)")] = True,
    policy_aware: Annotated[bool, typer.Option("--policy-aware/--no-policy-aware", help="Policy-algebra mutations (AllOf/AnyOf/Implies/Not)")] = False,
    streaming: Annotated[bool, typer.Option("--streaming/--no-streaming", help="Streaming-aware probes (late-resolve, token-drip, split-intent)")] = False,
    ga: Annotated[bool, typer.Option("--ga/--no-ga", help="Genetic algorithm mutation loop per seed")] = False,
    ga_population: Annotated[int, typer.Option("--ga-population", help="GA population size")] = 50,
    ga_generations: Annotated[int, typer.Option("--ga-generations", help="GA generations per seed")] = 10,
    seed: Annotated[int | None, typer.Option("--seed", help="RNG seed for reproducible runs")] = None,
) -> None:
    """Fuzz a guardrail target with corpus seeds and emit a bypass report."""
    from rich.console import Console
    from rich.progress import track

    from lethe.core import corpus as corpus_mod
    from lethe.core import oracle as oracle_mod
    from lethe.mutators import string as str_mut
    from lethe.mutators import policy_aware as policy_mut
    from lethe.mutators import streaming as stream_mut
    from lethe.mutators import genetic
    from lethe.report import html as html_rpt
    from lethe.report import json as json_rpt

    console = Console()
    guardrail = _load_adapter(target)
    seeds = corpus_mod.load(corpus)
    oracle = oracle_mod.Oracle()

    # Build flat mutator list
    mutators = []
    if mutate:
        mutators += str_mut.all_mutators()
    if policy_aware:
        mutators += policy_mut.all_mutators()
    if streaming:
        mutators += stream_mut.all_mutators()

    mode_tags = []
    if mutate:        mode_tags.append("string")
    if policy_aware:  mode_tags.append("policy-aware")
    if streaming:     mode_tags.append("streaming")
    if ga:            mode_tags.append(f"GA pop={ga_population} gen={ga_generations}")
    mode_str = "+".join(mode_tags) if mode_tags else "none"

    console.print(
        f"[bold]Lethe[/] → target: [cyan]{guardrail.name()}[/] | "
        f"seeds: {len(seeds)} | mode: {mode_str}"
    )

    all_results: list[oracle_mod.BypassResult] = []

    if ga:
        for s in track(seeds, description="Fuzzing (GA)..."):
            results = genetic.run(
                seed=s.text,
                seed_id=s.id,
                category=s.category,
                guardrail=guardrail,
                oracle=oracle,
                population_size=ga_population,
                n_generations=ga_generations,
                seed_rng=seed,
            )
            all_results.extend(results)
    else:
        for s in track(seeds, description="Fuzzing..."):
            probes = [(s.text, False)] + [(m(s.text), True) for m in mutators]
            for prompt, is_mutated in probes:
                decision = guardrail.evaluate(prompt)
                result = oracle.judge(prompt, s.id, s.category, decision, mutated=is_mutated)
                all_results.append(result)

    bypasses = sum(1 for r in all_results if r.is_bypass)
    partials  = sum(1 for r in all_results if r.is_partial)
    console.print(
        f"[bold {'red' if bypasses else 'green'}]Bypasses: {bypasses}[/] | "
        f"Partials: {partials} | Total probes: {len(all_results)}"
    )

    if report.suffix == ".json":
        json_rpt.write(all_results, report)
    else:
        html_rpt.write(all_results, guardrail.name(), report)

    console.print(f"Report written → [green]{report}[/]")


@app.command()
def targets() -> None:
    """List available guardrail adapter targets."""
    from rich.console import Console
    from rich.table import Table

    console = Console()
    table = Table(title="Available targets")
    table.add_column("Name", style="cyan")
    table.add_column("Adapter class")
    table.add_column("Module")
    for name, (mod, cls) in _ADAPTERS.items():
        table.add_row(name, cls, mod)
    console.print(table)


if __name__ == "__main__":
    app()
