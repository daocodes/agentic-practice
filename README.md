# agentic-practice: Expense Tracker

A small full-stack app: React (Vite) frontend, Flask API, SQLite database.

```
server/   Flask API + SQLite (db file is created on first run)
client/   React app; the Vite dev server proxies /api to the Flask API
```

## Run it

Terminal 1, the API (http://127.0.0.1:5001):

```bash
cd server
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Terminal 2, the frontend (http://localhost:5173):

```bash
cd client
npm install
npm run dev
```

## Tests

```bash
cd server && source .venv/bin/activate
pytest -q
```

## API

| Method | Path                      | Notes                                  |
|--------|---------------------------|----------------------------------------|
| GET    | /api/categories           | List of allowed categories             |
| GET    | /api/expenses?month=YYYY-MM | Expenses, newest first; month optional |
| POST   | /api/expenses             | `{description, category, amount, spent_on}` |
| DELETE | /api/expenses/:id         |                                        |
| GET    | /api/summary?month=YYYY-MM | Monthly total and per-category totals |
