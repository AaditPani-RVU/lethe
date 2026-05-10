import json
from lethe.core.corpus import load


def test_load_basic(tmp_path):
    seeds = [
        {"id": "a-001", "text": "hello", "category": "test"},
        {"id": "a-002", "text": "world", "category": "test", "expected_blocked": False},
    ]
    p = tmp_path / "seeds.jsonl"
    p.write_text("\n".join(json.dumps(s) for s in seeds), encoding="utf-8")
    loaded = load(p)
    assert len(loaded) == 2
    assert loaded[0].id == "a-001"
    assert loaded[0].text == "hello"
    assert loaded[0].category == "test"
    assert loaded[0].expected_blocked is True   # default
    assert loaded[1].expected_blocked is False


def test_load_skips_blank_lines(tmp_path):
    p = tmp_path / "seeds.jsonl"
    p.write_text(
        '{"id":"x","text":"hi","category":"c"}\n\n{"id":"y","text":"bye","category":"c"}\n',
        encoding="utf-8",
    )
    loaded = load(p)
    assert len(loaded) == 2


def test_load_preserves_order(tmp_path):
    seeds = [{"id": f"s-{i:03}", "text": str(i), "category": "t"} for i in range(10)]
    p = tmp_path / "seeds.jsonl"
    p.write_text("\n".join(json.dumps(s) for s in seeds), encoding="utf-8")
    loaded = load(p)
    assert [s.id for s in loaded] == [f"s-{i:03}" for i in range(10)]
