async function fetchJSON(url, opts = {}) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

async function loadSummary() {
  const data = await fetchJSON('/api/v1/analytics/summary');
  const el = document.getElementById('summary');
  el.innerHTML = `
    <div><strong>Total spend:</strong> $${data.total_spend.toFixed(2)}</div>
    <div><strong>Receipts:</strong> ${data.num_receipts}</div>
    <div><strong>Avg per receipt:</strong> $${data.avg_per_receipt.toFixed(2)}</div>
  `;
}

async function loadCategories() {
  const data = await fetchJSON('/api/v1/analytics/categories');
  const ctx = document.getElementById('catChart').getContext('2d');
  const labels = Object.keys(data.categories || {});
  const values = Object.values(data.categories || {});
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: ['#60a5fa','#f59e0b','#ef4444','#10b981','#a78bfa'] }]
    },
    options: { plugins: { legend: { labels: { color: '#e2e8f0' } } } }
  });
}

async function loadTrends() {
  const data = await fetchJSON('/api/v1/analytics/trends');
  const ctx = document.getElementById('trendChart').getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: { labels: data.months, datasets: [{ label: 'Spend', data: data.amounts, borderColor: '#60a5fa' }] },
    options: {
      scales: {
        x: { ticks: { color: '#e2e8f0' }, grid: { color: '#1f2937' } },
        y: { ticks: { color: '#e2e8f0' }, grid: { color: '#1f2937' } }
      },
      plugins: { legend: { labels: { color: '#e2e8f0' } } }
    }
  });
}

async function loadForecast() {
  const data = await fetchJSON('/api/v1/analytics/forecast');
  const el = document.getElementById('forecast');
  el.textContent = `Monthly: $${(data.forecast_monthly||0).toFixed(2)} | Daily: $${(data.forecast_daily||0).toFixed(2)}`;
}

async function loadReceipts() {
  const data = await fetchJSON('/api/v1/receipts');
  const list = document.getElementById('receipts');
  list.innerHTML = '';
  (data.records || []).slice().reverse().forEach(r => {
    const li = document.createElement('li');
    const title = [r.store_name || 'Unknown', r.date || ''].filter(Boolean).join(' — ');
    const total = r.total || (r.items||[]).reduce((s,i)=>s+(i.price||0),0);
    li.textContent = `${title}: $${total.toFixed(2)} (${r.category||'other'})`;
    list.appendChild(li);
  });
}

async function initUpload() {
  const form = document.getElementById('uploadForm');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const fileInput = document.getElementById('receiptFile');
    const file = fileInput.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    // optional emotion metadata
    fd.append('emotion', '🙂');
    const out = await fetchJSON('/api/v1/receipts/upload', { method: 'POST', body: fd });
    document.getElementById('uploadResult').textContent = JSON.stringify(out.parsed, null, 2);
    await Promise.all([loadSummary(), loadCategories(), loadTrends(), loadForecast(), loadReceipts()]);
  });
}

async function initChat() {
  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  const history = document.getElementById('chatHistory');
  function addMessage(text, who) {
    const div = document.createElement('div');
    div.className = `message ${who}`;
    div.textContent = text;
    history.appendChild(div);
    history.scrollTop = history.scrollHeight;
  }
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const msg = input.value.trim();
    if (!msg) return;
    addMessage(msg, 'user');
    input.value='';
    try {
      const res = await fetchJSON('/api/v1/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: msg, use_llm: true }) });
      addMessage(res.answer, 'bot');
    } catch (err) {
      addMessage('Error contacting chatbot', 'bot');
    }
  });
}

window.addEventListener('DOMContentLoaded', async () => {
  await Promise.all([loadSummary(), loadCategories(), loadTrends(), loadForecast(), loadReceipts()]);
  initUpload();
  initChat();
});
