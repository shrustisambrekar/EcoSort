/* ============================================================
   ADMIN DASHBOARD PAGE
   ============================================================ */

document.addEventListener('DOMContentLoaded', async () => {
  initAdminSidebar();
  const analytics = await fetchAdminAnalytics();
  renderAdminStats(analytics);
  renderGrowthLineChart('growthChart', analytics.monthlyLabels, analytics.monthlyGrowth);
  const users = await fetchAdminUsers();
  renderUsersTable(users);
  renderCategoriesTable(await fetchGuideCategories());
  renderContentTable(await fetchAdminArticles());
});

function initAdminSidebar() {
  const links = document.querySelectorAll('.admin-sidebar a[data-section]');
  const sections = document.querySelectorAll('.admin-section');
  links.forEach((link) => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      links.forEach((l) => l.classList.remove('active'));
      link.classList.add('active');
      sections.forEach((s) => s.classList.toggle('active', s.id === link.dataset.section));
    });
  });
}

function renderAdminStats(a) {
  const map = {
    'admin-total-users': a.totalUsers.toLocaleString(),
    'admin-total-classifications': a.totalClassifications.toLocaleString(),
    'admin-total-compost': `${a.totalCompostKg.toLocaleString()} kg`,
    'admin-top-category': a.topCategory,
  };
  Object.entries(map).forEach(([id, val]) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  });
}

function renderUsersTable(users) {
  const tbody = document.getElementById('admin-users-body');
  if (!tbody) return;
  tbody.innerHTML = users
    .map(
      (u) => `
      <tr>
        <td>${escapeHtml(u.name)}</td>
        <td>${escapeHtml(u.email)}</td>
        <td>${u.joined}</td>
        <td class="mono">${u.points.toLocaleString()}</td>
        <td><span class="chip ${u.status === 'active' ? 'chip-compostable' : 'chip-hazardous'}">${u.status}</span></td>
        <td class="table-actions">
          <button class="btn btn-secondary btn-sm" onclick="toggleUserStatus('${u.id}', '${u.status}')">
            ${u.status === 'active' ? 'Suspend' : 'Activate'}
          </button>
        </td>
      </tr>`
    )
    .join('');
}

async function toggleUserStatus(id, currentStatus) {
  const newStatus = currentStatus === 'active' ? 'suspended' : 'active';
  await updateUserStatus(id, newStatus);
  showToast(`User ${newStatus}`, 'success');
  renderUsersTable(await fetchAdminUsers());
}

function renderCategoriesTable(categories) {
  const tbody = document.getElementById('admin-categories-body');
  if (!tbody) return;
  tbody.innerHTML = categories
    .map(
      (c) => `
      <tr>
        <td><span class="chip chip-${c.type}">${escapeHtml(c.name)}</span></td>
        <td class="text-sm">${escapeHtml(c.description)}</td>
        <td>${c.examples.length} examples</td>
        <td class="table-actions">
          <button class="btn-icon" title="Edit category">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 20h4L18.5 9.5a2 2 0 000-2.8l-1.2-1.2a2 2 0 00-2.8 0L4 15.5V20z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
        </td>
      </tr>`
    )
    .join('');
}

function renderContentTable(articles) {
  const tbody = document.getElementById('admin-content-body');
  if (!tbody) return;
  if (!articles.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted">No articles yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = articles
    .map((c) => {
      const isPublished = c.status === 'published';
      return `
      <tr>
        <td>${escapeHtml(c.title)}</td>
        <td>${escapeHtml(c.category)}</td>
        <td><span class="chip ${isPublished ? 'chip-compostable' : 'chip-landfill'}">${isPublished ? 'Published' : 'Draft'}</span></td>
        <td class="table-actions">
          <button class="btn-icon" title="Edit article" onclick="showToast('Article editor is a placeholder in this demo', 'success')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 20h4L18.5 9.5a2 2 0 000-2.8l-1.2-1.2a2 2 0 00-2.8 0L4 15.5V20z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
          <button class="btn-icon" title="Delete article" onclick="showToast('Article deletion is a placeholder in this demo', 'success')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 7h16M9 7V5a1 1 0 011-1h4a1 1 0 011 1v2m2 0v13a1 1 0 01-1 1H8a1 1 0 01-1-1V7h10z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
        </td>
      </tr>`;
    })
    .join('');
}
