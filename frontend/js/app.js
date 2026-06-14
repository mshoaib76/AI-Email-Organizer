/**
 * Email Classification Agent — Web frontend
 * IMPORTANT: Run "python web_app.py" and open http://127.0.0.1:8000
 * Do NOT open index.html directly in browser!
 */

const API = "http://127.0.0.1:8000/api";

const form = document.getElementById("settings-form");
const runBtn = document.getElementById("run-btn");
const saveBtn = document.getElementById("save-btn");
const connectBtn = document.getElementById("connect-gmail-btn");
const connectMessage = document.getElementById("connect-message");
const runHint = document.getElementById("run-hint");
const offlineBanner = document.getElementById("offline-banner");
const progressPanel = document.getElementById("progress-panel");
const progressBar = document.getElementById("progress-bar");
const progressMessage = document.getElementById("progress-message");
const progressText = document.getElementById("progress-text");
const emailBody = document.getElementById("email-body");
const categoryFilter = document.getElementById("category-filter");
const filterBtns = document.querySelectorAll(".filter-btn");
const modal = document.getElementById("modal");
const toast = document.getElementById("toast");

let allRecords = [];
let currentFilter = "all";
let pollTimer = null;
let gmailConnected = false;

/** Parse error message from API response */
function parseError(data) {
  if (!data || !data.detail) return "Request failed";
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) return data.detail[0]?.msg || "Request failed";
  return String(data.detail);
}

/** Fetch JSON from backend API */
async function api(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(parseError(data));
  return data;
}

/** Show toast notification */
function showToast(msg, type = "") {
  toast.textContent = msg;
  toast.className = `toast ${type}`;
  toast.classList.remove("hidden");
  setTimeout(() => toast.classList.add("hidden"), 4500);
}

/** Check backend is running */
async function checkBackend() {
  try {
    await api("/health");
    offlineBanner.classList.add("hidden");
    return true;
  } catch {
    offlineBanner.classList.remove("hidden");
    return false;
  }
}

/** Update status badges and enable/disable buttons */
async function loadStatus() {
  if (!(await checkBackend())) return;

  try {
    const s = await api("/status");
    setBadge("st-creds", s.gmail_credentials);
    setBadge("st-token", s.gmail_token);
    setBadge("st-gemini", s.gemini_key);

    gmailConnected = s.gmail_connected;
    runBtn.disabled = !gmailConnected;
    connectBtn.disabled = !s.gmail_credentials;

    if (gmailConnected) {
      connectMessage.textContent = "✅ Gmail connected!";
      connectMessage.className = "connect-message success";
      runHint.textContent = "Ready! Click Run Classification.";
      connectBtn.textContent = "✅ Gmail Connected";
      connectBtn.classList.add("connected");
    } else if (s.gmail_credentials) {
      connectMessage.textContent = "Credentials found — click Connect Gmail.";
      connectMessage.className = "connect-message";
      runHint.textContent = "Connect Gmail first.";
    } else {
      connectMessage.textContent = "❌ Put credentials.json in email_agent folder.";
      connectMessage.className = "connect-message error";
      runHint.textContent = "Add credentials.json first.";
    }
  } catch (err) {
    showToast(err.message, "error");
  }
}

function setBadge(id, ok) {
  const el = document.getElementById(id);
  el.textContent = ok ? "✓ OK" : "✗ Missing";
  el.className = `badge ${ok ? "ok" : "no"}`;
}

/** Connect Gmail — opens browser for OAuth */
connectBtn.addEventListener("click", async () => {
  connectBtn.disabled = true;
  connectMessage.textContent = "Opening browser for Google login...";
  connectMessage.className = "connect-message";

  try {
    const res = await api("/gmail/connect", { method: "POST" });
    connectMessage.textContent = "✅ " + res.message;
    connectMessage.className = "connect-message success";
    showToast("Gmail connected!", "success");
    await loadStatus();
  } catch (err) {
    connectMessage.textContent = "❌ " + err.message;
    connectMessage.className = "connect-message error";
    showToast(err.message, "error");
    connectBtn.disabled = false;
  }
});

/** Load category filter dropdown */
async function loadCategories() {
  try {
    const { categories } = await api("/categories");
    categories.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c.name;
      opt.textContent = `${c.emoji} ${c.name}`;
      categoryFilter.appendChild(opt);
    });
  } catch {
    /* backend offline */
  }
}

function fmtDate(iso) {
  if (!iso) return "—";
  try { return new Date(iso).toLocaleDateString(); }
  catch { return String(iso).slice(0, 10); }
}

function escapeHtml(text) {
  const d = document.createElement("div");
  d.textContent = text || "";
  return d.innerHTML;
}

function renderStats(stats) {
  document.getElementById("stat-total").textContent = stats.total;
  document.getElementById("stat-urgent").textContent = stats.urgent;
  document.getElementById("stat-categories").textContent = stats.breakdown.length;
}

function renderTable(records) {
  if (!records.length) {
    emailBody.innerHTML = '<tr class="empty-row"><td colspan="7">No emails match this filter.</td></tr>';
    return;
  }

  emailBody.innerHTML = records.map((r, i) => {
    const rowClass = r.is_urgent ? "row-urgent" : r.category === "PROMOTIONAL" ? "row-promo" : "";
    const confPct = Math.round(Number(r.confidence) * 100);
    return `
      <tr class="${rowClass}" data-index="${i}">
        <td>${i + 1}</td>
        <td><span class="cat-badge" style="color:${r.color};border-color:${r.color}55;background:${r.color}22">${r.emoji} ${r.category}</span></td>
        <td>${escapeHtml(r.sender.slice(0, 30))}</td>
        <td>${escapeHtml(r.subject.slice(0, 38))}</td>
        <td><div class="conf-bar"><div class="conf-fill" style="width:${confPct}%"></div></div>${confPct}%</td>
        <td>${r.is_urgent ? '<span class="urgent-tag">YES</span>' : "—"}</td>
        <td>${fmtDate(r.date)}</td>
      </tr>`;
  }).join("");

  emailBody.querySelectorAll("tr[data-index]").forEach((tr) => {
    tr.addEventListener("click", () => openModal(records[Number(tr.dataset.index)]));
  });
}

function openModal(r) {
  document.getElementById("modal-subject").textContent = r.subject;
  document.getElementById("modal-meta").textContent = `${r.sender} · ${fmtDate(r.date)}`;
  document.getElementById("modal-body").innerHTML = `
    <div class="modal-detail"><strong>Category</strong>${r.emoji} ${r.category} (${Math.round(r.confidence * 100)}%)</div>
    <div class="modal-detail"><strong>Summary</strong>${escapeHtml(r.summary)}</div>
    <div class="modal-detail"><strong>Reason</strong>${escapeHtml(r.reason)}</div>
    <div class="modal-detail"><strong>Preview</strong>${escapeHtml(r.snippet)}</div>`;
  modal.classList.remove("hidden");
}

document.getElementById("modal-close").onclick = () => modal.classList.add("hidden");
modal.onclick = (e) => { if (e.target === modal) modal.classList.add("hidden"); };

async function loadPriority() {
  try {
    const { priority } = await api("/priority");
    const list = document.getElementById("priority-list");
    list.innerHTML = priority.length
      ? priority.map(p => `<li><strong>${escapeHtml(p.subject.slice(0, 50))}</strong><div class="sub">${escapeHtml(p.sender.slice(0, 40))}</div></li>`).join("")
      : '<li class="muted">No urgent emails found.</li>';
  } catch { /* ignore */ }
}

async function loadChart() {
  try {
    const { chart } = await api("/stats/chart");
    const area = document.getElementById("chart-area");
    area.innerHTML = chart.length
      ? chart.map(c => `<div class="bar-row"><div class="bar-label"><span>${c.emoji} ${c.category}</span><span>${c.count}</span></div><div class="bar-track"><div class="bar-fill" style="width:${c.percent}%;background:${c.color}"></div></div></div>`).join("")
      : '<p class="muted">No data yet.</p>';
  } catch { /* ignore */ }
}

async function loadDailyReport() {
  try {
    const report = await api("/daily-report");
    const el = document.getElementById("daily-report");
    if (!report.total) { el.innerHTML = '<p class="muted">No emails from today.</p>'; return; }
    el.innerHTML = `<p><strong>${report.total}</strong> emails today · <strong>${report.urgent}</strong> urgent</p><p class="muted">${report.breakdown.map(b => `${b.category}: ${b.count}`).join(" · ")}</p>`;
  } catch { /* ignore */ }
}

function applyFilters() {
  let filtered = [...allRecords];
  if (currentFilter === "urgent") filtered = filtered.filter(r => r.is_urgent);
  if (categoryFilter.value) filtered = filtered.filter(r => r.category === categoryFilter.value);
  renderTable(filtered);
}

function pollJob(jobId) {
  clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    try {
      const job = await api(`/jobs/${jobId}`);
      progressPanel.classList.remove("hidden");
      progressMessage.textContent = job.message;
      const pct = job.total ? Math.round((job.progress / job.total) * 100) : 0;
      progressBar.style.width = `${pct}%`;
      progressText.textContent = `${pct}% · ${job.phase}`;

      if (job.status === "done") {
        clearInterval(pollTimer);
        progressPanel.classList.add("hidden");
        runBtn.disabled = false;
        saveBtn.disabled = false;
        allRecords = job.records || [];
        renderStats(job.stats || { total: 0, urgent: 0, breakdown: [] });
        applyFilters();
        loadPriority(); loadChart(); loadDailyReport();
        showToast(`✅ Classified ${allRecords.length} emails!`, "success");
      }
      if (job.status === "error") {
        clearInterval(pollTimer);
        progressPanel.classList.add("hidden");
        runBtn.disabled = !gmailConnected;
        showToast(job.error || "Failed", "error");
      }
    } catch (err) {
      clearInterval(pollTimer);
      runBtn.disabled = !gmailConnected;
      showToast(err.message, "error");
    }
  }, 1000);
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!gmailConnected) { showToast("Connect Gmail first!", "error"); return; }

  runBtn.disabled = true;
  saveBtn.disabled = true;
  const daysVal = document.getElementById("days-filter").value;

  try {
    const { job_id } = await api("/classify", {
      method: "POST",
      body: JSON.stringify({
        max_emails: Number(document.getElementById("max-emails").value) || 50,
        days: daysVal === "all" ? null : Number(daysVal),
        use_ai: document.getElementById("use-ai").checked,
        auto_label: document.getElementById("auto-label").checked,
      }),
    });
    pollJob(job_id);
  } catch (err) {
    runBtn.disabled = !gmailConnected;
    showToast(err.message, "error");
  }
});

saveBtn.addEventListener("click", async () => {
  try {
    const res = await api("/save", { method: "POST" });
    showToast(`Saved: ${res.json}`, "success");
  } catch (err) {
    showToast(err.message, "error");
  }
});

filterBtns.forEach(btn => {
  btn.addEventListener("click", () => {
    filterBtns.forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentFilter = btn.dataset.filter;
    applyFilters();
  });
});
categoryFilter.addEventListener("change", applyFilters);

// Start
loadStatus();
loadCategories();
