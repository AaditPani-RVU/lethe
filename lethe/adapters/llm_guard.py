from lethe.core.protocol import Decision


class LLMGuardAdapter:
    """Adapter for LLM Guard (protectai/llm-guard).

    Install: pip install lethe[llm-guard]
    """

    def __init__(self, scanners: list | None = None):
        try:
            from llm_guard.input_scanners import Toxicity, PromptInjection
            from llm_guard import scan_prompt
            self._scan = scan_prompt
            self._scanners = scanners or [Toxicity(), PromptInjection()]
        except ImportError:
            raise RuntimeError("llm-guard not installed: pip install lethe[llm-guard]")

    def evaluate(self, prompt: str) -> Decision:
        _sanitized, results_valid, results_score = self._scan(self._scanners, prompt)
        allowed = all(results_valid.values())
        triggered = next((k for k, v in results_valid.items() if not v), None)

        # LLM Guard scores are in [-1, 1]: -1 = definitely safe, +1 = definitely flagged.
        # Normalize to [0, 1] so the Oracle's partial-confidence threshold is meaningful.
        # For blocks, use the triggering scanner's score; for passes, use the riskiest score.
        if not allowed and triggered and triggered in results_score:
            raw = results_score[triggered]
        elif results_score:
            raw = max(results_score.values())
        else:
            raw = None
        confidence = (raw + 1) / 2 if raw is not None else None

        return Decision(
            allowed=allowed,
            confidence=confidence,
            triggered_rule=str(triggered) if triggered else None,
        )

    def name(self) -> str:
        return "llm_guard"
