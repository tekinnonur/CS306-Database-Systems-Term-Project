"""Web server: serves the interface and a small JSON API.

POST /api/generate  {"question": "..."}  -> {"sql": "..."} | {"message": "..."} | {"error": "..."}
POST /api/run       {"sql": "..."}       -> {"columns": [...], "rows": [[...]], "row_count": n} | {"error": "..."}

/api/generate never executes anything. /api/run is the only place where SQL
is executed, and only after the read-only check.
"""
import time

from flask import Flask, jsonify, render_template, request

from agent import AgentError
from database import DatabaseError
from sql_guard import check_select, clean_sql


def create_app(db, agent):
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html", model=agent.model, database=db.name)

    @app.post("/api/generate")
    def generate():
        data = request.get_json(silent=True) or {}
        try:
            return jsonify(agent.generate(data.get("question", "")))
        except AgentError as err:
            return jsonify(error=str(err), kind="agent"), 502
        except DatabaseError as err:
            return jsonify(error=err.message, kind=err.kind), 503
        except Exception as err:   # never crash the server
            return jsonify(error=f"Unexpected error: {err}", kind="server"), 500

    @app.post("/api/run")
    def run():
        data = request.get_json(silent=True) or {}
        sql = clean_sql(data.get("sql", ""))
        ok, why = check_select(sql)
        if not ok:
            return jsonify(error=why, kind="rejected"), 400
        started = time.perf_counter()
        try:
            result = db.run_select(sql)
        except DatabaseError as err:
            return jsonify(error=err.message, kind=err.kind), (503 if err.kind == "connection" else 400)
        except Exception as err:
            return jsonify(error=f"Unexpected error: {err}", kind="server"), 500
        result["seconds"] = round(time.perf_counter() - started, 3)
        return jsonify(result)

    return app
