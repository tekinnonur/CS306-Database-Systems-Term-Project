const byId = id => document.getElementById(id);
const question = byId('question'), sql = byId('sql');
const generate = byId('generate'), run = byId('run');
const message = byId('message'), output = byId('output');
const timing = byId('timing'), origin = byId('origin'), count = byId('count');

function statusText(text, error = false) {
  output.replaceChildren();
  count.textContent = '';
  message.classList.toggle('error', error);
  message.textContent = text;
}

function resetResults() {
  statusText('Review your SQL and click Run to see results.');
  const icon = document.querySelector('.results svg').cloneNode(true);
  icon.setAttribute('aria-hidden', 'true');
  message.prepend(icon);
}
resetResults();

function showRows(data) {
  const { columns, rows, seconds, truncated } = data;
  if (!Array.isArray(columns) || !Array.isArray(rows)) throw Error('Invalid results from server.');
  statusText(rows.length ? '' : 'Query returned no rows.');
  count.textContent = (truncated ? 'Showing first ' : '') + rows.length +
    (rows.length === 1 ? ' row' : ' rows') + ' · ' + seconds + ' s';
  const table = document.createElement('table');
  const header = table.createTHead().insertRow();
  for (const name of columns) {
    const th = document.createElement('th');
    th.scope = 'col';
    th.textContent = name;
    header.append(th);
  }
  const body = table.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) {
      const cell = row.insertCell();
      if (value === null) cell.appendChild(document.createElement('em')).textContent = 'NULL';
      else cell.textContent = String(value);
    }
  }
  output.append(table);
}

async function submit(button) {
  const generating = button === generate;
  const field = generating ? question : sql;
  if (!field.value.trim()) {
    statusText(generating ? 'Enter a question first.' : 'Enter SQL first.', true);
    field.focus();
    return;
  }
  const label = button.querySelector('span');
  const original = label.textContent;
  label.textContent = generating ? 'Generating...' : 'Running...';
  question.readOnly = sql.readOnly = generate.disabled = run.disabled = true;
  statusText(label.textContent);
  if (generating) timing.textContent = '';
  try {
    const response = await fetch(generating ? '/api/generate' : '/api/run', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(generating ? {question: question.value} : {sql: sql.value}),
      signal: AbortSignal.timeout(150000)
    });
    const data = await response.json();
    if (!response.ok || data.error) throw Error(data.error || 'Request failed.');
    if (!generating) return showRows(data);
    timing.textContent = 'Generated in ' + data.seconds + ' s';
    if (data.message) {
      statusText(data.message);
      return;
    }
    if (typeof data.sql !== 'string' || !data.sql.trim()) throw Error('No SQL received.');
    sql.value = data.sql;
    origin.textContent = 'Agent SQL';
    resetResults();
    sql.focus();
  } catch (error) {
    const reason = error.name === 'TimeoutError' ? 'Request timed out. Try again.' :
      error instanceof TypeError || error instanceof SyntaxError ?
      'Cannot read the server response. Check the connection and retry.' : error.message;
    statusText(reason, true);
  } finally {
    label.textContent = original;
    question.readOnly = sql.readOnly = generate.disabled = run.disabled = false;
  }
}

generate.onclick = () => submit(generate);
run.onclick = () => submit(run);
sql.oninput = () => {
  origin.textContent = sql.value.trim() ? 'Manual or edited SQL' : 'Single SELECT only';
  resetResults();
};
question.oninput = () => {
  timing.textContent = '';
  if (sql.value.trim()) origin.textContent = 'Previous SQL';
  resetResults();
};
byId('copy').onclick = async event => {
  const button = event.currentTarget;
  try {
    if (!sql.value) return sql.focus();
    await navigator.clipboard.writeText(sql.value);
    button.textContent = 'Copied';
  } catch {
    sql.select();
    button.textContent = 'Ctrl/Cmd + C';
  }
  setTimeout(() => button.textContent = 'Copy SQL', 1600);
};
