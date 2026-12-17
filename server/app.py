import calendar
from datetime import datetime

from flask import Flask, g, jsonify, request

import db

CATEGORIES = ["Food", "Transport", "Housing", "Fun", "Other"]


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = str(db_path or db.DEFAULT_DB_PATH)
    db.init_db(app.config["DB_PATH"])

    def get_conn():
        if "conn" not in g:
            g.conn = db.connect(app.config["DB_PATH"])
        return g.conn

    @app.teardown_appcontext
    def close_conn(_exc):
        conn = g.pop("conn", None)
        if conn is not None:
            conn.close()

    def month_bounds(month):
        """'2026-03' -> ('2026-03-01', '2026-03-31T23:59:59')"""
        year, mon = (int(part) for part in month.split("-"))
        last_day = calendar.monthrange(year, mon)[1]
        return (
            f"{year:04d}-{mon:02d}-01",
            f"{year:04d}-{mon:02d}-{last_day:02d}T23:59:59",
        )

    def serialize(row):
        return {
            "id": row["id"],
            "description": row["description"],
            "category": row["category"],
            "amount": row["amount_cents"] / 100,
            "spent_on": row["spent_on"],
        }

    @app.get("/api/categories")
    def list_categories():
        return jsonify(CATEGORIES)

    @app.get("/api/expenses")
    def list_expenses():
        month = request.args.get("month")
        conn = get_conn()
        if month:
            start, end = month_bounds(month)
            rows = conn.execute(
                "SELECT * FROM expenses WHERE spent_on BETWEEN ? AND ? "
                "ORDER BY spent_on DESC, id DESC",
                (start, end),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM expenses ORDER BY spent_on DESC, id DESC"
            ).fetchall()
        return jsonify([serialize(r) for r in rows])

    @app.post("/api/expenses")
    def create_expense():
        data = request.get_json(silent=True) or {}
        errors = {}

        description = str(data.get("description", "")).strip()
        if not description:
            errors["description"] = "Description is required."

        category = data.get("category")
        if category not in CATEGORIES:
            errors["category"] = f"Category must be one of {', '.join(CATEGORIES)}."

        try:
            amount_cents = round(float(data.get("amount")) * 100)
            if amount_cents <= 0:
                raise ValueError
        except (TypeError, ValueError):
            errors["amount"] = "Amount must be a positive number."

        try:
            spent_on = datetime.fromisoformat(str(data.get("spent_on"))).isoformat()
        except ValueError:
            errors["spent_on"] = "Date must be in YYYY-MM-DD format."

        if errors:
            return jsonify({"errors": errors}), 400

        conn = get_conn()
        cur = conn.execute(
            "INSERT INTO expenses (description, category, amount_cents, spent_on) "
            "VALUES (?, ?, ?, ?)",
            (description, category, amount_cents, spent_on),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM expenses WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return jsonify(serialize(row)), 201

    @app.delete("/api/expenses/<int:expense_id>")
    def delete_expense(expense_id):
        conn = get_conn()
        cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Not found"}), 404
        return "", 204

    @app.get("/api/summary")
    def summary():
        month = request.args.get("month")
        if not month:
            return jsonify({"error": "month is required (YYYY-MM)"}), 400
        start, end = month_bounds(month)
        rows = get_conn().execute(
            "SELECT category, SUM(amount_cents) AS total_cents FROM expenses "
            "WHERE spent_on BETWEEN ? AND ? GROUP BY category ORDER BY category",
            (start, end),
        ).fetchall()
        by_category = {r["category"]: r["total_cents"] / 100 for r in rows}
        return jsonify(
            {
                "month": month,
                "total": sum(r["total_cents"] for r in rows) / 100,
                "by_category": by_category,
            }
        )

    return app


if __name__ == "__main__":
    create_app().run(port=5001, debug=True)
