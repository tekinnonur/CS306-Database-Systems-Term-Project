// Talks to the backend API (server.py). The UI never executes SQL itself.
const $ = (id) => document.getElementById(id);
const question = $("question"), editor = $("sqlEditor");
const generateBtn = $("generateBtn"), runBtn = $("runBtn");

function showStatus(el, text, type) {          // type: info | ok | warn | error
  el.hidden = !text;
  el.className = "status " + (type || "info");
  el.textContent = text || "";
}

async function postJSON(url, body) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return await res.json();
  } catch (e) {
    return { error: "The application server is not responding. Is main.py still running?" };
  }
}

// ---- Generate SQL (agent) -------------------------------------------------
async function generateSQL() {
  const q = question.value.trim();
  if (!q) { showStatus($("agentStatus"), "Type a question first.", "warn"); return; }
  generateBtn.disabled = true;
  generateBtn.textContent = "Generating...";
  showStatus($("agentStatus"), "Generating...", "info");
  const data = await postJSON("/api/generate", { question: q });
  generateBtn.disabled = false;
  generateBtn.textContent = "Generate SQL";

  if (data.sql) {
    editor.value = data.sql;
    showStatus($("agentStatus"), `Query generated in ${data.seconds}s by ${data.model}. Review it, then click Run.`, "ok");
  } else if (data.message) {
    showStatus($("agentStatus"), "Agent: " + data.message, "warn");
  } else {
    showStatus($("agentStatus"), data.error || "Unknown error.", "error");
  }
}

// ---- Run (only on click) --------------------------------------------------
async function runSQL() {
  const sql = editor.value.trim();
  if (!sql) { showStatus($("runStatus"), "The SQL editor is empty.", "warn"); return; }
  runBtn.disabled = true;
  runBtn.textContent = "Running...";
  const data = await postJSON("/api/run", { sql });
  runBtn.disabled = false;
  runBtn.textContent = "Run";

  if (data.error) {
    showStatus($("runStatus"), data.error, data.kind === "rejected" ? "warn" : "error");
    $("results").innerHTML = "";
    return;
  }
  if (data.row_count === 0) {
    showStatus($("runStatus"), "The query ran successfully but returned no rows.", "info");
    $("results").innerHTML = "";
    return;
  }
  const more = data.truncated ? " (only the first rows are shown)" : "";
  showStatus($("runStatus"), `${data.row_count} row(s) in ${data.seconds}s${more}.`, "ok");
  renderTable(data.columns, data.rows);
}

function renderTable(columns, rows) {
  const table = document.createElement("table");
  const head = table.createTHead().insertRow();
  columns.forEach((c) => { const th = document.createElement("th"); th.textContent = c; head.appendChild(th); });
  const body = table.createTBody();
  rows.forEach((r) => {
    const tr = body.insertRow();
    r.forEach((v) => {
      const td = tr.insertCell();
      td.textContent = v === null ? "NULL" : v;
      if (v === null) td.className = "null";
    });
  });
  $("results").replaceChildren(table);
}

generateBtn.addEventListener("click", generateSQL);
runBtn.addEventListener("click", runSQL);
question.addEventListener("keydown", (e) => { if (e.key === "Enter") generateSQL(); });
editor.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) runSQL(); });
$("clearBtn").addEventListener("click", () => { editor.value = ""; editor.focus(); });
