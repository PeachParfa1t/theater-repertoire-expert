from decimal import Decimal

from .domain import FACTS, FIELDS


def fact_text(key, value):
    if key in FIELDS:
        field = FIELDS[key]
        if value is None:
            text = "нет данных"
        elif "choices" in field:
            text = field["choices"].get(str(value), str(value))
        elif field["type"] == "money":
            text = f"{Decimal(value):,.2f}".replace(",", " ").replace(".", ",")
        else:
            text = str(value)
        return f"{field['label']}: {text}"
    label, choices = FACTS[key]
    return f"{label}: {choices[value]}"


def describe_condition(condition):
    if "all" in condition:
        return " И ".join(f"({describe_condition(item)})" for item in condition["all"])
    if "any" in condition:
        return " ИЛИ ".join(f"({describe_condition(item)})" for item in condition["any"])
    key = condition["fact"]
    label = FIELDS[key]["label"] if key in FIELDS else FACTS[key][0]
    if "ref" in condition:
        right = FIELDS[condition["ref"]]["label"]
    else:
        value = condition["value"]
        choices = FIELDS[key].get("choices", {}) if key in FIELDS else FACTS[key][1]
        values = value if isinstance(value, list) else [value]
        right = ", ".join("нет данных" if v is None else str(choices.get(str(v), choices.get(v, v))) for v in values)
    operator = {"eq": "=", "ne": "≠", "lt": "<", "le": "≤", "ge": "≥", "in": "в списке"}[condition["op"]]
    return f"{label} {operator} {right}"


def build_result(inference):
    trace = inference["trace"]
    final = next(step for step in trace if "decision" in step["rule"]["then"])
    needed = {final["rule"]["id"]}
    for step in reversed(trace):
        if step["rule"]["id"] in needed:
            needed.update(step["parents"])
    chain = [step for step in trace if step["rule"]["id"] in needed]
    issues = [step["rule"] for step in trace if step["rule"].get("action")]
    return {**inference, "chain": chain, "final": final, "issues": issues}
