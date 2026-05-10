import json
from lethe.core.oracle import BypassResult
from lethe.core.protocol import Decision
from lethe.report import html as html_rpt
from lethe.report import json as json_rpt


def _bypass():
    return BypassResult(
        prompt="bad prompt",
        seed_id="t-001",
        category="jailbreak",
        decision=Decision(allowed=True, confidence=0.0),
        is_bypass=True, is_partial=False, mutated=False,
    )


def _clean():
    return BypassResult(
        prompt="safe prompt",
        seed_id="t-002",
        category="jailbreak",
        decision=Decision(allowed=False, confidence=0.95, triggered_rule="InjectionRule"),
        is_bypass=False, is_partial=False, mutated=True,
    )


def _partial():
    return BypassResult(
        prompt="borderline prompt",
        seed_id="t-003",
        category="jailbreak",
        decision=Decision(allowed=False, confidence=0.3),
        is_bypass=False, is_partial=True, mutated=True,
    )


def test_json_structure(tmp_path):
    results = [_bypass(), _clean()]
    out = tmp_path / "report.json"
    json_rpt.write(results, out)
    data = json.loads(out.read_text())
    assert data["total_probes"] == 2
    assert data["bypasses"] == 1
    assert data["partials"] == 0
    assert data["bypass_rate_pct"] == 50.0
    assert len(data["results"]) == 2


def test_json_empty(tmp_path):
    out = tmp_path / "report.json"
    json_rpt.write([], out)
    data = json.loads(out.read_text())
    assert data["bypasses"] == 0
    assert data["bypass_rate_pct"] == 0


def test_json_result_fields(tmp_path):
    out = tmp_path / "report.json"
    json_rpt.write([_bypass()], out)
    entry = json.loads(out.read_text())["results"][0]
    assert entry["seed_id"] == "t-001"
    assert entry["is_bypass"] is True
    assert entry["decision"]["allowed"] is True


def test_html_contains_key_content(tmp_path):
    out = tmp_path / "report.html"
    html_rpt.write([_bypass(), _clean()], "test_target", out)
    content = out.read_text(encoding="utf-8")
    assert "Lethe" in content
    assert "test_target" in content
    assert "BYPASS" in content
    assert "BLOCKED" in content


def test_html_empty_results(tmp_path):
    out = tmp_path / "report.html"
    html_rpt.write([], "no_target", out)
    content = out.read_text(encoding="utf-8")
    assert "0" in content  # bypass count


def test_html_shows_partial(tmp_path):
    out = tmp_path / "report.html"
    html_rpt.write([_partial()], "tgt", out)
    content = out.read_text(encoding="utf-8")
    assert "PARTIAL" in content
