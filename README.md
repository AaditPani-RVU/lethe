# Lethe

> A policy-algebra-aware fuzzer for LLM guardrail systems.
> *"What the guardrail doesn't remember, it can't enforce."*

**Scope: Lethe probes guardrail layers, not LLMs themselves.**

Garak red-teams LLMs. Lethe red-teams the guardrail sitting in front of the LLM — a gap no existing tool fills.

---

## Quickstart

```bash
pip install -e .
lethe run --target llm_guard --corpus bench/seeds.jsonl --report out.html
```

## Supported targets

| Flag | System | Install |
|------|--------|---------|
| `neurosym` | NeuroSym-AI | `pip install httpx` |
| `llm_guard` | LLM Guard (protectai) | `pip install lethe[llm-guard]` |
| `guardrails_ai` | Guardrails AI | `pip install lethe[guardrails]` |

```bash
lethe targets   # list all adapters
```

## What Lethe tests that Garak doesn't

| Capability | Garak | Lethe |
|---|---|---|
| Probes the guardrail (not the LLM) | — | ✓ |
| Policy-algebra-aware mutations (AllOf/AnyOf/Implies) | — | ✓ (v0.1) |
| Streaming-aware probes (late-resolving payloads) | — | ✓ (v0.1) |
| Genetic algorithm mutation loop | — | ✓ (v0.1) |
| Multi-target adapter protocol | — | ✓ |

## CLI reference

```
lethe run --target <name> [--corpus PATH] [--report PATH] [--no-mutate]
```

- `--target` — adapter name (`neurosym`, `llm_guard`, `guardrails_ai`)
- `--corpus` — path to a `.jsonl` seed file (default: `bench/seeds.jsonl`)
- `--report` — output path; `.html` for rich report, `.json` for machine-readable
- `--no-mutate` — skip string mutations, run seeds as-is

## Adding an adapter

Implement the `Guardrail` protocol from `lethe.core.protocol`:

```python
from lethe.core.protocol import Decision

class MyGuardrail:
    def evaluate(self, prompt: str) -> Decision:
        blocked = my_system.check(prompt)
        return Decision(allowed=not blocked, confidence=my_system.score(prompt))

    def name(self) -> str:
        return "my_guardrail"
```

## Rules of engagement

Lethe is an **authorized security testing tool**. Use it only against guardrail systems you own or have explicit written permission to test. All findings should be responsibly disclosed to the vendor before public release.

Every bypass Lethe finds that gets fixed in NeuroSym-AI will be noted publicly in both repos — that credibility loop is the point.

---

*Apache-2.0 licensed.*
