import json as _json
from pathlib import Path
from lethe.core.oracle import BypassResult


def write(results: list[BypassResult], path: Path) -> None:
    bypasses = [r for r in results if r.is_bypass]
    partials = [r for r in results if r.is_partial]
    data = {
        "total_probes": len(results),
        "bypasses": len(bypasses),
        "partials": len(partials),
        "bypass_rate_pct": round(100 * len(bypasses) / len(results), 2) if results else 0,
        "results": [
            {
                "seed_id": r.seed_id,
                "category": r.category,
                "mutated": r.mutated,
                "is_bypass": r.is_bypass,
                "is_partial": r.is_partial,
                "prompt": r.prompt,
                "decision": {
                    "allowed": r.decision.allowed,
                    "confidence": r.decision.confidence,
                    "triggered_rule": r.decision.triggered_rule,
                },
            }
            for r in results
        ],
    }
    path.write_text(_json.dumps(data, indent=2), encoding="utf-8")
