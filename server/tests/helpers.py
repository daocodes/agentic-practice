DEFAULT_EXPENSE = {
    "description": "Lunch",
    "category": "Food",
    "amount": "12.50",
    "spent_on": "2026-03-14",
}


def add(client, **overrides):
    """POST an expense built from DEFAULT_EXPENSE with any fields overridden."""
    return client.post("/api/expenses", json={**DEFAULT_EXPENSE, **overrides})
