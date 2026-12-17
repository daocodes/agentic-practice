import { useCallback, useEffect, useState } from "react";

const styles = {
  page: { fontFamily: "system-ui, sans-serif", maxWidth: 720, margin: "2rem auto", padding: "0 1rem", color: "#222" },
  row: { display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "flex-end" },
  field: { display: "flex", flexDirection: "column", fontSize: 13, gap: 4 },
  input: { padding: "6px 8px", fontSize: 14 },
  error: { color: "#b00020", fontSize: 13 },
  table: { width: "100%", borderCollapse: "collapse", marginTop: "1rem" },
  cell: { borderBottom: "1px solid #eee", padding: "6px 4px", textAlign: "left" },
  total: { fontSize: 28, fontWeight: 600, margin: "0.25rem 0" },
};

const money = (n) => n.toLocaleString("en-US", { style: "currency", currency: "USD" });

function todayISO() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (res.status === 204) return null;
  const body = await res.json();
  if (!res.ok) throw body;
  return body;
}

export default function App() {
  const [month, setMonth] = useState(todayISO().slice(0, 7));
  const [categories, setCategories] = useState([]);
  const [expenses, setExpenses] = useState([]);
  const [summary, setSummary] = useState(null);
  const [errors, setErrors] = useState({});
  const [form, setForm] = useState({
    description: "",
    category: "Food",
    amount: "",
    spent_on: todayISO(),
  });

  const refresh = useCallback(async () => {
    const [list, sum] = await Promise.all([
      api(`/api/expenses?month=${month}`),
      api(`/api/summary?month=${month}`),
    ]);
    setExpenses(list);
    setSummary(sum);
  }, [month]);

  useEffect(() => {
    api("/api/categories").then(setCategories);
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      await api("/api/expenses", { method: "POST", body: JSON.stringify(form) });
      setErrors({});
      setForm({ ...form, description: "", amount: "" });
      await refresh();
    } catch (err) {
      setErrors(err.errors || { form: "Something went wrong." });
    }
  }

  async function handleDelete(id) {
    await api(`/api/expenses/${id}`, { method: "DELETE" });
    await refresh();
  }

  return (
    <main style={styles.page}>
      <h1>Expense Tracker</h1>

      <form onSubmit={handleSubmit} style={styles.row}>
        <label style={styles.field}>
          Description
          <input style={styles.input} value={form.description} onChange={update("description")} />
        </label>
        <label style={styles.field}>
          Category
          <select style={styles.input} value={form.category} onChange={update("category")}>
            {categories.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>
        <label style={styles.field}>
          Amount
          <input style={{ ...styles.input, width: 90 }} type="number" step="0.01" min="0" value={form.amount} onChange={update("amount")} />
        </label>
        <label style={styles.field}>
          Date
          <input style={styles.input} type="date" value={form.spent_on} onChange={update("spent_on")} />
        </label>
        <button style={styles.input} type="submit">Add expense</button>
      </form>
      {Object.values(errors).map((msg) => (
        <div key={msg} style={styles.error}>{msg}</div>
      ))}

      <hr style={{ margin: "1.5rem 0" }} />

      <label style={styles.field}>
        Month
        <input style={{ ...styles.input, width: 180 }} type="month" value={month} onChange={(e) => setMonth(e.target.value)} />
      </label>

      {summary && (
        <section>
          <p style={styles.total}>{money(summary.total)}</p>
          <div style={{ fontSize: 14, color: "#555" }}>
            {Object.entries(summary.by_category).map(([cat, amt]) => (
              <span key={cat} style={{ marginRight: "1rem" }}>{cat}: {money(amt)}</span>
            ))}
          </div>
        </section>
      )}

      <table style={styles.table}>
        <thead>
          <tr>
            <th style={styles.cell}>Date</th>
            <th style={styles.cell}>Description</th>
            <th style={styles.cell}>Category</th>
            <th style={{ ...styles.cell, textAlign: "right" }}>Amount</th>
            <th style={styles.cell}></th>
          </tr>
        </thead>
        <tbody>
          {expenses.map((e) => (
            <tr key={e.id}>
              <td style={styles.cell}>{e.spent_on.slice(0, 10)}</td>
              <td style={styles.cell}>{e.description}</td>
              <td style={styles.cell}>{e.category}</td>
              <td style={{ ...styles.cell, textAlign: "right" }}>{money(e.amount)}</td>
              <td style={styles.cell}>
                <button onClick={() => handleDelete(e.id)}>Delete</button>
              </td>
            </tr>
          ))}
          {expenses.length === 0 && (
            <tr>
              <td style={styles.cell} colSpan={5}>No expenses this month.</td>
            </tr>
          )}
        </tbody>
      </table>
    </main>
  );
}
