/* ============================================================
   WASTE SEGREGATION GUIDE PAGE
   ============================================================ */

let allCategories = [];
let activeFilter = 'all';

document.addEventListener('DOMContentLoaded', async () => {
  allCategories = await fetchGuideCategories();
  renderCategories(allCategories);
  initSearch();
  initFilterPills();
});

function renderCategories(categories) {
  const grid = document.getElementById('category-grid');
  if (!grid) return;
  if (!categories.length) {
    grid.innerHTML = `<div class="empty-state"><p>No matching categories. Try a different search term.</p></div>`;
    return;
  }
  grid.innerHTML = categories
    .map(
      (c) => `
      <div class="category-card ${c.type}">
        <h3><span class="chip chip-${c.type}">${escapeHtml(c.name)}</span></h3>
        <p>${escapeHtml(c.description)}</p>
        <div class="category-examples">
          ${c.examples.map((ex) => `<span class="example-tag">${escapeHtml(ex)}</span>`).join('')}
        </div>
        <p class="text-sm"><strong>How to dispose:</strong> ${escapeHtml(c.instructions)}</p>
      </div>`
    )
    .join('');
}

function applyFilters() {
  const query = (document.getElementById('guide-search').value || '').toLowerCase();
  let filtered = allCategories;
  if (activeFilter !== 'all') {
    filtered = filtered.filter((c) => c.type === activeFilter);
  }
  if (query) {
    filtered = filtered.filter(
      (c) =>
        c.name.toLowerCase().includes(query) ||
        c.examples.some((ex) => ex.toLowerCase().includes(query))
    );
  }
  renderCategories(filtered);
}

function initSearch() {
  const input = document.getElementById('guide-search');
  if (!input) return;
  input.addEventListener('input', applyFilters);
}

function initFilterPills() {
  document.querySelectorAll('.pill[data-filter]').forEach((pill) => {
    pill.addEventListener('click', () => {
      document.querySelectorAll('.pill[data-filter]').forEach((p) => p.classList.remove('active'));
      pill.classList.add('active');
      activeFilter = pill.dataset.filter;
      applyFilters();
    });
  });
}
