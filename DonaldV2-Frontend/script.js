const API_URL = 'http://localhost:5000/query';
const history = [];

const input      = document.getElementById('question-input');
const sendBtn    = document.getElementById('send-btn');
const loadBar    = document.getElementById('loading-bar');
const resultCard = document.getElementById('result-card');
const errorCard  = document.getElementById('error-card');
const welcome    = document.getElementById('welcome-state');

input.addEventListener('keydown', e => {
  if (e.key === 'Enter' && e.ctrlKey) { e.preventDefault(); submitQuery(); }
});

input.addEventListener('input', function () {
  this.style.height = 'auto';
  this.style.height = Math.min(this.scrollHeight, 140) + 'px';
});

function setQuestion(q) {
  input.value = q;
  input.style.height = 'auto';
  input.style.height = Math.min(input.scrollHeight, 140) + 'px';
  input.focus();
}

function setLoading(on) {
  sendBtn.disabled = on;
  sendBtn.textContent = on ? 'Consultando...' : 'Consultar →';
  loadBar.classList.toggle('active', on);
}

function highlightSQL(sql) {
  const keywords = [
    'SELECT','FROM','WHERE','JOIN','LEFT','RIGHT','INNER','OUTER','ON',
    'AND','OR','NOT','IN','LIKE','ORDER','BY','GROUP','HAVING','AS','TOP',
    'DISTINCT','COUNT','SUM','AVG','MAX','MIN','YEAR','MONTH','DAY',
    'DESC','ASC','NULL','IS','BETWEEN','UNION','WITH'
  ];
  let html = sql.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  html = html.replace(/'[^']*'/g, m => `<span class="sql-str">${m}</span>`);
  html = html.replace(/\b(\d+(\.\d+)?)\b/g, m => `<span class="sql-num">${m}</span>`);
  keywords.forEach(kw => {
    const re = new RegExp(`\\b${kw}\\b`, 'g');
    html = html.replace(re, `<span class="sql-kw">${kw}</span>`);
  });
  return html;
}

function isNumeric(val) {
  return val !== null && val !== '' && !isNaN(parseFloat(val)) && isFinite(val);
}

function formatVal(val) {
  if (val === null || val === undefined) return null;
  if (typeof val === 'number') {
    if (Number.isInteger(val)) return val.toLocaleString('es-GT');
    return parseFloat(val.toFixed(2)).toLocaleString('es-GT', { minimumFractionDigits: 2 });
  }
  return val;
}

function renderResult(data) {
  welcome.style.display = 'none';
  errorCard.classList.remove('visible');
  resultCard.classList.add('visible');

  document.getElementById('result-question').textContent = data.question;
  document.getElementById('result-count').textContent = `${data.row_count} fila${data.row_count !== 1 ? 's' : ''}`;
  document.getElementById('sql-display').innerHTML = highlightSQL(data.sql);

  const thead   = document.getElementById('table-head');
  const tbody   = document.getElementById('table-body');
  const emptyMsg = document.getElementById('empty-msg');

  thead.innerHTML = '';
  tbody.innerHTML = '';

  if (data.row_count === 0) {
    document.getElementById('result-table').style.display = 'none';
    emptyMsg.style.display = 'block';
    return;
  }

  document.getElementById('result-table').style.display = '';
  emptyMsg.style.display = 'none';

  const headRow = document.createElement('tr');
  data.columns.forEach(col => {
    const th = document.createElement('th');
    th.textContent = col || '—';
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);

  data.rows.forEach(row => {
    const tr = document.createElement('tr');
    row.forEach(val => {
      const td = document.createElement('td');
      if (val === null) {
        td.textContent = 'NULL';
        td.className = 'null-val';
      } else if (isNumeric(val)) {
        td.textContent = formatVal(val);
        td.className = 'num';
      } else {
        td.textContent = val;
      }
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

function renderError(msg) {
  welcome.style.display = 'none';
  resultCard.classList.remove('visible');
  errorCard.classList.add('visible');
  document.getElementById('error-msg').textContent = msg;
}

function addHistory(q) {
  history.unshift(q);
  const list = document.getElementById('history-list');
  list.innerHTML = '';
  history.slice(0, 12).forEach(item => {
    const div = document.createElement('div');
    div.className = 'history-item';
    div.textContent = item;
    div.onclick = () => setQuestion(item);
    list.appendChild(div);
  });
}

async function submitQuery() {
  const q = input.value.trim();
  if (!q) { input.focus(); return; }

  setLoading(true);
  addHistory(q);

  try {
    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: q })
    });

    const data = await res.json();

    if (!res.ok || !data.success) {
      renderError(data.error || 'Error desconocido del servidor.');
    } else {
      renderResult(data);
    }
  } catch (err) {
    renderError(`No se pudo conectar al backend (${API_URL}). Verifica que Flask esté corriendo.`);
  } finally {
    setLoading(false);
  }
}