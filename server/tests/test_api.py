from helpers import add


def test_create_and_list_expense(client):
    res = add(client)
    assert res.status_code == 201
    body = res.get_json()
    assert body["description"] == "Lunch"
    assert body["amount"] == 12.5

    listed = client.get("/api/expenses").get_json()
    assert [e["id"] for e in listed] == [body["id"]]


def test_rejects_invalid_input(client):
    res = add(client, description="  ", amount="-3", category="Snacks")
    assert res.status_code == 400
    errors = res.get_json()["errors"]
    assert set(errors) == {"description", "amount", "category"}


def test_month_filter_excludes_other_months(client):
    add(client, description="Feb rent", spent_on="2026-02-01", category="Housing")
    add(client, description="March groceries", spent_on="2026-03-10")
    add(client, description="April bus pass", spent_on="2026-04-02", category="Transport")

    march = client.get("/api/expenses?month=2026-03").get_json()
    assert [e["description"] for e in march] == ["March groceries"]


def test_summary_totals_by_category(client):
    add(client, amount="10.10", spent_on="2026-03-01")
    add(client, amount="0.20", spent_on="2026-03-15")
    add(client, amount="40", category="Fun", spent_on="2026-03-20")
    add(client, amount="999", spent_on="2026-05-01")

    summary = client.get("/api/summary?month=2026-03").get_json()
    assert summary["total"] == 50.30
    assert summary["by_category"] == {"Food": 10.30, "Fun": 40.0}


def test_delete_expense(client):
    expense_id = add(client).get_json()["id"]
    assert client.delete(f"/api/expenses/{expense_id}").status_code == 204
    assert client.delete(f"/api/expenses/{expense_id}").status_code == 404
    assert client.get("/api/expenses").get_json() == []
