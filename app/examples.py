"""Учебные случаи. Это демонстрационные данные, не статистика театра."""

BASE = {
    "name": "Новая музыкальная постановка", "rights": "confirmed", "stage": "ready",
    "cast": "ready", "budget_required": "2000000", "budget_available": "2500000",
    "rehearsal_required": "40", "rehearsal_available": "50", "expected_occupancy": "80",
    "artistic_score": "4", "strategy": "yes", "genre_balance": "deficit",
}

EXAMPLES = {
    "ready": {"title": "Всё готово", "description": "Сильная концепция, спрос и ресурсы.", "values": BASE},
    "defer": {"title": "Не хватает ресурсов", "description": "Есть дефицит бюджета и репетиционных дней.", "values": {**BASE, "budget_available": "1500000", "rehearsal_available": "25"}},
    "blocked": {"title": "Нет прав", "description": "Высокий спрос при недоступных правах.", "values": {**BASE, "rights": "denied"}},
    "review": {"title": "Избыток жанра", "description": "Ресурсы готовы, но похожих спектаклей много.", "values": {**BASE, "genre_balance": "excess"}},
    "unknown": {"title": "Нет прогноза", "description": "Ожидаемая заполняемость пока неизвестна.", "values": {**BASE, "expected_occupancy": ""}},
    "weak": {"title": "Слабая концепция", "description": "Спрос высокий, художественная оценка низкая.", "values": {**BASE, "artistic_score": "2"}},
}
