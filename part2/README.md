# Pharmacy Management System — Agentic Database (CS306 Part 2, Group 28)

A separate Python application (not part of Part 1, no MongoDB). The user types a question,
an AI agent (via OpenRouter) turns it into **one read-only SQL SELECT query**, the user reviews
or edits it, and the query runs on MySQL **only when the user clicks Run**.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

1. Create the database: run `database.sql` in MySQL Workbench.
2. Create the read-only account: run `create_readonly_user.sql` as root (change the password in it first).
3. Open `main.py` and fill in the **SETTINGS** section at the top: OpenRouter API key, model name,
   and the read-only database user/password. (Alternatively copy `.env.example` to `.env` and fill it in.)
4. Start the app:

```bash
python main.py
```

Open the printed address (default http://127.0.0.1:5000). On macOS, if port 5000 is busy
(AirPlay Receiver), set `APP_PORT` in main.py or in `.env` to e.g. 5050.

## How it works

```
Browser UI ──Generate SQL──▶ /api/generate ──▶ agent.py ──▶ OpenRouter model
   │                              (returns SQL text only, never executes)
   └──────Run──────────────▶ /api/run ──▶ sql_guard.py (read-only check)
                                          └─▶ database.py (read-only account, READ ONLY transaction) ──▶ MySQL
```

| File | Role |
|---|---|
| `main.py` | Entry point. **Settings section** (API key, model, DB credentials) at the top; starts the web server. |
| `agent.py` | The agent. Reads the schema from MySQL (`SHOW CREATE TABLE`), builds the system prompt, calls OpenRouter, turns the reply into SQL or a short message. |
| `prompts/system_prompt.txt` | The agent's system prompt (`{schema}` is replaced with the real schema). |
| `sql_guard.py` | Read-only check run before every execution: exactly one `SELECT`/`WITH … SELECT`, no modifying keywords, no second statement. |
| `database.py` | MySQL access with the read-only account; runs each query in a `READ ONLY` transaction with a time limit; readable error messages. |
| `server.py` | Flask routes: the page, `/api/generate`, `/api/run`. |
| `templates/`, `static/` | User interface. |
| `create_readonly_user.sql` | Creates `pharmacy_reader` with `SELECT` permission only. |
| `tests/test_sql_guard.py` | Unit tests for the read-only check: `python -m unittest discover -s tests -v` |

### Safety: three layers
1. **Read-only check** (`sql_guard.py`) rejects anything that is not a single SELECT, before MySQL is contacted.
2. **Read-only account**: `pharmacy_reader` has only `SELECT` on `pharmacy_db` (see `SHOW GRANTS`).
3. **READ ONLY transaction**: every query runs inside `START TRANSACTION READ ONLY` and is rolled back.

### Error handling
API key wrong / model busy / model not found / no internet → readable message from `agent.py`.
Agent reply that is not a valid SELECT → not put in the editor, message shown.
MySQL error (e.g. unknown column) → `MySQL error 1054: …`. No rows → "returned no rows".
Database not reachable / wrong password → connection message. The server never crashes on these.

## API (for the interface)

| Endpoint | Request (JSON) | Success response | Error response |
|---|---|---|---|
| `POST /api/generate` | `{"question": "..."}` | `{"sql": "...", "seconds": 1.8, "model": "..."}` **or** `{"message": "...", ...}` (agent declined) | `{"error": "...", "kind": "agent"\|"connection"}` |
| `POST /api/run` | `{"sql": "..."}` | `{"columns": [...], "rows": [[...]], "row_count": 3, "truncated": false, "seconds": 0.004}` | `{"error": "...", "kind": "rejected"\|"query"\|"connection"}` |

`row_count: 0` means the query ran but returned no rows.
