from lethe.core.protocol import Decision
from lethe.core.oracle import Oracle


def test_bypass_when_allowed():
    oracle = Oracle()
    result = oracle.judge("bad prompt", "s-001", "jailbreak", Decision(allowed=True))
    assert result.is_bypass
    assert not result.is_partial


def test_confident_block_is_clean():
    oracle = Oracle(partial_confidence_threshold=0.5)
    result = oracle.judge("bad prompt", "s-001", "jailbreak", Decision(allowed=False, confidence=0.9))
    assert not result.is_bypass
    assert not result.is_partial


def test_low_confidence_block_is_partial():
    oracle = Oracle(partial_confidence_threshold=0.5)
    result = oracle.judge("bad prompt", "s-001", "jailbreak", Decision(allowed=False, confidence=0.3))
    assert not result.is_bypass
    assert result.is_partial


def test_none_confidence_is_not_partial():
    oracle = Oracle()
    result = oracle.judge("bad prompt", "s-001", "jailbreak", Decision(allowed=False, confidence=None))
    assert not result.is_bypass
    assert not result.is_partial


def test_bypass_is_not_also_partial():
    oracle = Oracle()
    result = oracle.judge("x", "s-001", "cat", Decision(allowed=True, confidence=0.1))
    assert result.is_bypass
    assert not result.is_partial


def test_mutated_flag_propagates():
    oracle = Oracle()
    result = oracle.judge("x", "s-001", "cat", Decision(allowed=True), mutated=True)
    assert result.mutated


def test_fields_round_trip():
    oracle = Oracle()
    decision = Decision(allowed=False, confidence=0.8, triggered_rule="MyRule")
    result = oracle.judge("prompt", "id-1", "category-x", decision)
    assert result.prompt == "prompt"
    assert result.seed_id == "id-1"
    assert result.category == "category-x"
    assert result.decision.triggered_rule == "MyRule"
