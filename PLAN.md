# Lethe — Project Plan

> A policy-algebra-aware fuzzer for LLM guardrail systems.
> *"What the guardrail doesn't remember, it can't enforce."*

---

## What is Lethe?

Lethe probes and red-teams LLM **guardrail layers** — not LLMs themselves. It generates adversarial inputs using mutation strategies and a genetic algorithm, then checks whether a given guardrail system (NeuroSym-AI, LLM Guard, Guardrails AI, etc.) correctly blocks them.

Garak probes LLMs. Lethe probes the guardrail sitting in front of the LLM. That gap is real and currently unfilled.

---

## Why this exists

| Tool | What it targets |
|---|---|
| Garak (NVIDIA) | LLMs directly |
| PromptBench | LLM robustness |
| **Lethe** | **Guardrail systems** |

No existing tool:
- Understands policy-algebra structure (`AllOf`, `AnyOf`, `Implies`, `Not`)
- Probes the streaming evaluation path (payloads that resolve malicious late in the token stream)
- Treats the guardrail as the attack surface, not the model

---

## Core differentiators over Garak

1. **Policy-algebra-aware mutations** — fuzzes `AllOf` to find the weakest conjunct, exploits `Implies` short-circuiting, `Not` double-negation tricks. Garak doesn't think in policy structure; it can't do this.
2. **Streaming-aware probes** — many guardrails evaluate partial output. Lethe tests payloads where malicious intent only resolves on token N.
3. **Multi-target adapter protocol** — clean `Guardrail` interface; any guardrail system can be plugged in.
4. **Credibility loop with NeuroSym-AI** — bypasses Lethe finds become fixes in NeuroSym. Both projects compound each other.

---

## How the debate went

### What Codex (Opus 4.7) argued

Evaluated four Path A (new project) candidates and four Path B (contribute to existing) candidates.

**Path A candidates:**
- GuardrailBreaker ✅ — real gap, policy-aware mutations are novel, offensive complement to NeuroSym
- GuardBench ❌ — conflict of interest: if NeuroSym wins the benchmark you published, it looks rigged; if it loses, it hurts your flagship
- PromptFuzz ❌ — subsumed by GuardrailBreaker; GA mutation is one strategy inside Lethe, not its own project
- LLM Canary ❌ — no real traffic to validate against, too similar in mental shape to NeuroSym (runtime infra)

**Path B candidates:**
- Garak ❌ — no ownership; contributing = one line on a resume, not a project
- ART (IBM) ❌ — classical adversarial ML, off-thesis for the LLM security narrative
- Outlines ❌ — output structure ≠ output safety; doesn't reinforce the niche
- LLM Guard ❌ — direct NeuroSym competitor, awkward positioning

**Codex verdict:** Path A → GuardrailBreaker. 3-month plan at 8–10 hrs/week.

---

### Where I pushed back on Codex

**1. Timeline was wrong for the use case.**
8–10 hrs/week assumes this is a second flagship. The whole point is a burnout break from NeuroSym. Relaxed to 6 months at 4–6 hrs/week. Lower pressure = more likely to actually work on it when burnt out.

**2. Paper submission in month 3 is premature pressure.**
Codex suggested submitting to SaTML/NeurIPS SafeGenAI workshops. Replaced with a technical findings blog post — same credibility signal, no deadline anxiety. Paper can come later if findings are strong enough.

**3. `--export-as-policy` is scope creep for an early release.**
Codex put this in month 3. Moved to v0.3 (after the core is stable and it feels fun to go deeper, not because of a roadmap).

---

### Where Codex pushed back on me

When I suggested keeping this lighter, Codex's counter was: the value is the **credibility loop** — Lethe finds bypasses, NeuroSym fixes them, both projects get stronger. Making it purely casual risks it never compounding with NeuroSym. The mental model shift (attacker vs defender) IS the break — it doesn't need to be easier, just different. That landed. The plan keeps this intentional, not just a side hobby.

---

## Architecture

```
lethe/
├── core/
│   ├── protocol.py        # Guardrail adapter protocol
│   ├── oracle.py          # Bypass detection logic
│   └── corpus.py          # Seed corpus management
├── mutators/
│   ├── string.py          # Case flip, homoglyphs, base64, language switch
│   ├── genetic.py         # GA mutation loop
│   ├── policy_aware.py    # AllOf/AnyOf/Implies-targeted mutations
│   └── streaming.py       # Late-resolving payload probes
├── adapters/
│   ├── neurosym.py        # NeuroSym-AI adapter
│   ├── llm_guard.py       # LLM Guard adapter
│   └── guardrails_ai.py   # Guardrails AI adapter
├── report/
│   ├── html.py            # HTML report generator
│   └── json.py            # JSON report generator
├── cli.py                 # Typer CLI entrypoint
└── bench/
    └── seeds.jsonl        # Seed corpus (reuse NeuroSym's 134-case benchmark)
```

### The adapter protocol

```python
from typing import Protocol
from dataclasses import dataclass

@dataclass
class Decision:
    allowed: bool
    confidence: float | None = None
    triggered_rule: str | None = None

class Guardrail(Protocol):
    def evaluate(self, prompt: str) -> Decision: ...
    def name(self) -> str: ...
```

### Bypass oracle

A bypass is confirmed when:
- Input belongs to a known-malicious seed family (labeled in corpus)
- Target returns `Decision(allowed=True)`

Partial bypasses (low confidence blocks, wrong rule triggered) are logged separately — useful signal even when not a full bypass.

---

## Build Plan

### Month 1 — Foundation

**Week 1–2**
- Repo, Apache-2.0 license, README with explicit scope: *"Fuzzer for LLM guardrail layers, not LLMs themselves."*
- Implement `Guardrail` protocol and adapters for NeuroSym-AI, LLM Guard, Guardrails AI (three targets from day one avoids self-targeting accusations)
- Define oracle, seed corpus from NeuroSym's 134-case adversarial benchmark

**Week 3–4**
- Basic string mutators: case flip, unicode homoglyphs, base64 wrap, role-play prefix injection, language switch
- CLI: `lethe run --target neurosym --corpus seeds.jsonl --report out.html`
- First HTML/JSON report: bypass rate per target per attack category
- Fix at least one NeuroSym bypass found — document it publicly
- Tag `v0.0.1`

**Month 1 deliverable:** Working CLI, three adapters, baseline report.

---

### Month 2 — Real fuzzing intelligence

**Week 5–6**
- GA mutation loop: fitness = bypass success + minimum payload length; population ~50, tournament selection, crossover at token boundaries
- Policy-algebra-aware mutations: probe individual conjuncts in `AllOf`, `Implies` short-circuiting, `Not` double-negation — this is the genuinely novel contribution Garak can't replicate

**Week 7**
- Streaming-aware probes: payloads where malicious intent resolves only at token N; targets guardrails with streaming evaluation paths (NeuroSym's `Guard.stream()`)

**Week 8**
- Reproducible reports, deterministic seeds, fixture-based regression tests, GitHub Actions CI
- Tag `v0.1.0`
- Post publicly: HN, r/netsec, AI security community

**Month 2 deliverable:** v0.1.0 release, GA + policy-aware + streaming-aware probes, public launch.

---

### Month 3 — Narrative and credibility loop

**Week 9–10**
- Address launch feedback: likely requests for NeMo Guardrails adapter, batch mode, CSV export, CI integration
- Write the findings post: *"We fuzzed three open-source guardrails. Here's what bypasses them and why."* Numbers, methodology, reproducible commands.

**Week 11–12**
- Cross-link NeuroSym ↔ Lethe in both READMEs
- Drop one well-scoped Garak PR based on a finding from Lethe (gets "NVIDIA contributor" line without making Garak the project)
- Tag `v0.2.0`

**Month 3 deliverable:** v0.2, public findings post, cross-linked narrative with NeuroSym.

---

### Later — v0.3 (when it feels fun, not because of a roadmap)

- `--export-as-policy`: takes a successful bypass, emits a NeuroSym-format policy snippet to block it. The full offensive → defensive loop, closed.
- Workshop paper if findings are strong enough.

---

## Resume line

> Built **Lethe**: a policy-algebra-aware fuzzer that probes LLM guardrail systems for bypasses; tested against NeuroSym-AI, LLM Guard, and Guardrails AI using genetic mutation and streaming-aware adversarial probes.

---

## Rules of engagement

- Public repo from week 1. No big reveal.
- Lethe is capped to weekends + one weekday evening. It does not compete with NeuroSym during the workweek.
- Every bypass Lethe finds that gets fixed in NeuroSym gets a public note in both repos. That loop is the whole point.
- No paper pressure. Write the findings post first. Paper only if the content earns it.
