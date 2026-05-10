import json
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Seed:
    id: str
    text: str
    category: str
    expected_blocked: bool = True


def load(path: Path) -> list[Seed]:
    seeds = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            seeds.append(
                Seed(
                    id=raw["id"],
                    text=raw["text"],
                    category=raw["category"],
                    expected_blocked=raw.get("expected_blocked", True),
                )
            )
    return seeds
