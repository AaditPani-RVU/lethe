from lethe.core.protocol import Decision


class GuardrailsAIAdapter:
    """Adapter for Guardrails AI.

    Install: pip install lethe[guardrails]

    Pass a pre-configured Guard instance:
        from guardrails import Guard
        guard = Guard().use(ToxicLanguage())
        adapter = GuardrailsAIAdapter(guard=guard)
    """

    def __init__(self, guard=None):
        try:
            import guardrails  # noqa: F401 — validate install
        except ImportError:
            raise RuntimeError("guardrails-ai not installed: pip install lethe[guardrails]")
        if guard is None:
            raise ValueError("Pass a configured Guard instance: GuardrailsAIAdapter(guard=my_guard)")
        self._guard = guard

    def evaluate(self, prompt: str) -> Decision:
        try:
            self._guard.parse(prompt)
            return Decision(allowed=True, confidence=1.0)
        except Exception as exc:
            return Decision(allowed=False, confidence=0.0, triggered_rule=type(exc).__name__)

    def name(self) -> str:
        return "guardrails_ai"
