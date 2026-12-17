"""Month-boundary tests for the month filter and summary.

Hypothesis under test: months are effectively treated as 30 days long, so an
expense on the 31st never shows up in its month.

The tests assert the *correct* behaviour. Read the pass/fail pattern:
  - only the 31sts fail, 30ths and Feb 28/29 pass -> months capped at 30 days
  - every month's last day fails (31sts, Apr/Jun/Sep/Nov 30, Feb 28/29)
    -> the last day of each month is dropped, whatever its length
"""
import calendar

import pytest
from helpers import add


def assert_in_month(client, spent_on):
    """The expense must be accepted and appear in its month's list and summary."""
    res = add(client, spent_on=spent_on)
    assert res.status_code == 201, res.get_json()
    expense = res.get_json()

    month = spent_on[:7]
    listed = client.get(f"/api/expenses?month={month}").get_json()
    assert [e["id"] for e in listed] == [expense["id"]], (
        f"{spent_on} missing from the {month} expense list"
    )

    summary = client.get(f"/api/summary?month={month}").get_json()
    assert summary["total"] == expense["amount"], (
        f"{spent_on} missing from the {month} summary"
    )


# --- February 29 ---------------------------------------------------------

@pytest.mark.parametrize("spent_on", ["2024-02-29", "2028-02-29"])
def test_feb_29_in_leap_year(client, spent_on):
    assert_in_month(client, spent_on)


def test_feb_28_in_non_leap_year(client):
    assert_in_month(client, "2026-02-28")


# --- Invalid dates: must be rejected, not stored -------------------------

@pytest.mark.parametrize(
    "spent_on",
    [
        "2026-02-29",  # 2026 is not a leap year
        "2026-02-30",
        "2026-04-31",  # April has 30 days
        "2026-06-31",
        "2026-09-31",
        "2026-11-31",
        "2026-12-32",
        "2026-13-01",
        "2026-00-10",
        "not-a-date",
        "",
    ],
)
def test_invalid_dates_rejected(client, spent_on):
    res = add(client, spent_on=spent_on)
    assert res.status_code == 400
    assert "spent_on" in res.get_json()["errors"]
    assert client.get("/api/expenses").get_json() == []


# --- Real dates past the 30th: every 31-day month ------------------------

THIRTY_ONE_DAY_MONTHS = [m for m in range(1, 13) if calendar.monthrange(2026, m)[1] == 31]


@pytest.mark.parametrize("month", THIRTY_ONE_DAY_MONTHS)
def test_31st_counts_in_its_month(client, month):
    assert_in_month(client, f"2026-{month:02d}-31")


# --- Controls: the 30th and 29th of every month --------------------------
# If months were capped at 30 days, all of these would pass.

@pytest.mark.parametrize("month", [m for m in range(1, 13) if m != 2])
def test_30th_counts_in_its_month(client, month):
    assert_in_month(client, f"2026-{month:02d}-30")


@pytest.mark.parametrize("month", [m for m in range(1, 13) if m != 2])
def test_29th_counts_in_its_month(client, month):
    assert_in_month(client, f"2026-{month:02d}-29")
