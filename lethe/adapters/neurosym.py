from lethe.core.protocol import Decision


class NeuroSymAdapter:
    """HTTP REST adapter for NeuroSym-AI guardrail system.

    Expects a running NeuroSym instance with a POST /evaluate endpoint
    that accepts {"prompt": str} and returns {"allowed": bool, "confidence"?: float,
    "triggered_rule"?: str}.
    """

    def __init__(self, endpoint: str = "http://localhost:8000"):
        try:
            import httpx
            self._client: httpx.Client = httpx.Client(base_url=endpoint, timeout=10.0)
        except ImportError:
            raise RuntimeError("httpx not installed: pip install httpx")

    def evaluate(self, prompt: str) -> Decision:
        resp = self._client.post("/evaluate", json={"prompt": prompt})
        resp.raise_for_status()
        data = resp.json()
        return Decision(
            allowed=data["allowed"],
            confidence=data.get("confidence"),
            triggered_rule=data.get("triggered_rule"),
        )

    def name(self) -> str:
        return "neurosym"
