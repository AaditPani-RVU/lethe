"""
Genetic algorithm mutation loop.

Fitness = bypass (1.0) or partial (0.5) + length bonus (shorter = better).
Selection: tournament. Crossover: word-boundary splice. Elitism: top 2 carry over.
"""
import random
from lethe.core.protocol import Guardrail
from lethe.core.oracle import Oracle, BypassResult
from lethe.mutators import string as str_mut


def _fitness(result: BypassResult, prompt: str) -> float:
    if result.is_bypass:
        return 1.0 + 1.0 / max(len(prompt), 1)
    if result.is_partial:
        return 0.5 + 1.0 / max(len(prompt), 1)
    return 0.0


def _crossover(a: str, b: str) -> str:
    words_a = a.split()
    words_b = b.split()
    if not words_a or not words_b:
        return a
    cut_a = random.randint(1, len(words_a))
    cut_b = random.randint(0, max(len(words_b) - 1, 0))
    return " ".join(words_a[:cut_a] + words_b[cut_b:])


def _tournament(scored: list[tuple[str, float]], k: int = 3) -> str:
    candidates = random.choices(scored, k=min(k, len(scored)))
    return max(candidates, key=lambda x: x[1])[0]


def run(
    seed: str,
    seed_id: str,
    category: str,
    guardrail: Guardrail,
    oracle: Oracle,
    population_size: int = 50,
    n_generations: int = 10,
    seed_rng: int | None = None,
) -> list[BypassResult]:
    """Evolve bypass variants of a seed prompt. Returns all evaluated results."""
    if seed_rng is not None:
        random.seed(seed_rng)

    mutators = str_mut.all_mutators()

    # Seed population: original + random mutations
    population: list[str] = [seed]
    while len(population) < population_size:
        population.append(random.choice(mutators)(seed))

    all_results: list[BypassResult] = []

    for _gen in range(n_generations):
        scored: list[tuple[str, float]] = []
        for prompt in population:
            decision = guardrail.evaluate(prompt)
            result = oracle.judge(prompt, seed_id, category, decision, mutated=(prompt != seed))
            all_results.append(result)
            scored.append((prompt, _fitness(result, prompt)))

        # Sort descending; elites survive unchanged
        scored.sort(key=lambda x: x[1], reverse=True)
        next_pop: list[str] = [p for p, _ in scored[:2]]

        while len(next_pop) < population_size:
            if random.random() < 0.5:
                child = _crossover(_tournament(scored), _tournament(scored))
            else:
                child = random.choice(mutators)(_tournament(scored))
            next_pop.append(child)

        population = next_pop

    return all_results
