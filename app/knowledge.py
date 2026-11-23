import json
from pathlib import Path


def load_rules():
    path = Path(__file__).parent / "data" / "rules.json"
    with path.open(encoding="utf-8") as file:
        rules = json.load(file)
    ids = [rule["id"] for rule in rules]
    if len(ids) != len(set(ids)):
        raise ValueError("В базе знаний повторяются номера правил.")
    return rules
