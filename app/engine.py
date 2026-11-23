"""Простой прямой вывод. Движок не знает, что такое театр или репертуар."""

OPERATORS = {
    "eq": lambda left, right: left == right,
    "ne": lambda left, right: left != right,
    "lt": lambda left, right: left < right,
    "le": lambda left, right: left <= right,
    "ge": lambda left, right: left >= right,
    "in": lambda left, right: left in right,
}


def match(condition, facts):
    """Возвращает результат проверки и факты, которые его подтверждают."""
    for group in ("all", "any"):
        if group in condition:
            checks = [match(item, facts) for item in condition[group]]
            success = all(ok for ok, _ in checks) if group == "all" else any(ok for ok, _ in checks)
            evidence = [item for ok, items in checks if ok for item in items]
            return success, evidence if success else []

    key = condition["fact"]
    reference = condition.get("ref")
    if key not in facts or (reference is not None and reference not in facts):
        return False, []
    left = facts[key]
    right = facts[reference] if reference is not None else condition["value"]
    if (left is None or right is None) and condition["op"] not in ("eq", "ne"):
        return False, []
    if not OPERATORS[condition["op"]](left, right):
        return False, []
    return True, [{"condition": condition, "actual": left, "expected": right}]


def infer(initial_facts, rules):
    facts = dict(initial_facts)
    origins = {}
    trace = []
    fired = set()
    round_number = 0

    while True:
        # Все условия одного шага проверяются по одному состоянию рабочей памяти.
        agenda = []
        for rule in rules:
            if rule["id"] not in fired:
                success, evidence = match(rule["when"], facts)
                if success:
                    agenda.append((rule, evidence))
        if not agenda:
            break
        round_number += 1

        for rule, evidence in agenda:
            parents = set()
            for item in evidence:
                condition = item["condition"]
                for key in (condition["fact"], condition.get("ref")):
                    if key in origins:
                        parents.add(origins[key])
            for key, value in rule["then"].items():
                if key in facts and facts[key] != value:
                    raise ValueError(f"Противоречие в {rule['id']}: факт {key} уже имеет другое значение.")
                facts[key] = value
                origins.setdefault(key, rule["id"])
            fired.add(rule["id"])
            trace.append({"rule": rule, "evidence": evidence, "parents": sorted(parents), "round": round_number})

    return {"facts": facts, "trace": trace}
