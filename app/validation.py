import re
from decimal import Decimal

from .domain import FIELDS


def validate_form(values):
    """Проверяет ввод. Пустой прогноз — отдельный факт, а не нулевой спрос."""
    facts = {}
    errors = {}
    name = values.get("name", "").strip()
    if not name or len(name) > 120:
        errors["name"] = "Укажите название длиной от 1 до 120 символов."
    else:
        facts["name"] = name

    for key, field in FIELDS.items():
        raw = values.get(key, "").strip()
        if not raw and field.get("optional"):
            facts[key] = None
            continue
        if field["type"] == "select":
            if raw not in field["choices"]:
                errors[key] = "Выберите один из вариантов."
            else:
                facts[key] = int(raw) if key == "artistic_score" else raw
            continue

        raw = raw.replace(",", ".")
        pattern = r"[0-9]{1,10}(\.[0-9]{1,2})?" if field["type"] == "money" else r"[0-9]{1,10}"
        if not re.fullmatch(pattern, raw):
            errors[key] = "Введите неотрицательную сумму, до двух знаков после запятой." if field["type"] == "money" else "Введите целое неотрицательное число."
            continue
        number = Decimal(raw) if field["type"] == "money" else int(raw)
        if not field["min"] <= number <= field["max"]:
            errors[key] = f"Допустимое значение: от {field['min']} до {field['max']}."
        else:
            facts[key] = number
    return facts, errors
