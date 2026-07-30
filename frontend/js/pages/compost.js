/* ============================================================
   COMPOST TRACKER PAGE
   ============================================================ */

document.addEventListener('DOMContentLoaded', async () => {
  await loadCompostData();
  initAddEntryForm();
});

async function loadCompostData() {
  const { entries, progress } = await fetchCompostHistory();
  renderProgress(progress);
  renderHistoryTable(entries);
  renderCalendar(entries);
}

function renderProgress(progress) {
  const pct = Math.min(100, Math.round((progress.currentKg / progress.goalKg) * 100));
  document.getElementById('progress-pct').textContent = `${pct}%`;
  document.getElementById('progress-fill').style.width = `${pct}%`;
  document.getElementById('progress-detail').textContent = `${progress.currentKg} kg of ${progress.goalKg} kg monthly goal`;
  document.getElementById('progress-streak').textContent = `${progress.streakDays}-day streak`;
}

function renderHistoryTable(entries) {
  const tbody = document.getElementById('compost-table-body');
  if (!tbody) return;
  if (!entries.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted">No compost entries logged yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = entries
    .map(
      (e) => `
      <tr>
        <td>${escapeHtml(e.description)}</td>
        <td>${escapeHtml(e.quantity)}</td>
        <td>${escapeHtml(e.date)}</td>
        <td class="table-actions">
          <button class="btn-icon" title="Delete entry" onclick="handleDeleteEntry('${e.id}')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 7h16M9 7V5a1 1 0 011-1h4a1 1 0 011 1v2m2 0v13a1 1 0 01-1 1H8a1 1 0 01-1-1V7h10z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
        </td>
      </tr>`
    )
    .join('');
}

function renderCalendar(entries) {
  const grid = document.getElementById('calendar-grid');
  if (!grid) return;
  const loggedDates = new Set(entries.map((e) => e.date));
  const today = new Date();
  const days = [];
  for (let i = 27; i >= 0; i--) {
    const d = new Date(today);
    d.setDate(d.getDate() - i);
    days.push(d);
  }
  grid.innerHTML = days
    .map((d) => {
      const iso = d.toISOString().slice(0, 10);
      const isToday = iso === today.toISOString().slice(0, 10);
      const logged = loggedDates.has(iso);
      return `<div class="calendar-cell ${logged ? 'logged' : ''} ${isToday ? 'today' : ''}" title="${iso}">${d.getDate()}</div>`;
    })
    .join('');
}

async function handleDeleteEntry(id) {
  await deleteCompostEntry(id);
  showToast('Entry removed', 'success');
  loadCompostData();
}

function initAddEntryForm() {
  const form = document.getElementById('add-compost-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const description = document.getElementById('entry-description').value;
    const quantity = document.getElementById('entry-quantity').value;
    const date = document.getElementById('entry-date').value || new Date().toISOString().slice(0, 10);
    if (!description || !quantity) {
      showToast('Fill in description and quantity', 'error');
      return;
    }
    await addCompostEntry({ description, quantity, date });
    showToast('Compost entry added', 'success');
    form.reset();
    closeModal('modal-add-compost');
    loadCompostData();
  });
}
