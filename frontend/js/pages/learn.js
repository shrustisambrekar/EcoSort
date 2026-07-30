/* ============================================================
   LEARNING CENTER PAGE
   ============================================================ */

let allArticles = [];
let activeCategory = 'all';

document.addEventListener('DOMContentLoaded', async () => {
  allArticles = await fetchArticles();
  renderArticles(allArticles);
  initLearnSearch();
  initCategoryPills();
});

function renderArticles(articles) {
  const grid = document.getElementById('article-grid');
  if (!grid) return;
  if (!articles.length) {
    grid.innerHTML = `<div class="empty-state"><p>No articles match your search.</p></div>`;
    return;
  }
  grid.innerHTML = articles
    .map(
      (a) => `
      <article class="article-card">
        <div class="article-thumb">
          <svg viewBox="0 0 24 24" fill="none"><path d="M4 5.5A2.5 2.5 0 016.5 3H20v15.5H6.5A2.5 2.5 0 004 21V5.5z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>
        </div>
        <div class="article-body">
          <span class="article-meta">${escapeHtml(a.category)} · ${a.minutes} min read</span>
          <h3>${escapeHtml(a.title)}</h3>
          <p class="text-sm text-muted">${escapeHtml(a.excerpt)}</p>
          <button class="btn btn-secondary btn-sm" onclick="showToast('Article view is a placeholder in this demo', 'success')">Read More</button>
        </div>
      </article>`
    )
    .join('');
}

function applyLearnFilters() {
  const query = (document.getElementById('learn-search').value || '').toLowerCase();
  let filtered = allArticles;
  if (activeCategory !== 'all') {
    filtered = filtered.filter((a) => a.category === activeCategory);
  }
  if (query) {
    filtered = filtered.filter((a) => a.title.toLowerCase().includes(query) || a.excerpt.toLowerCase().includes(query));
  }
  renderArticles(filtered);
}

function initLearnSearch() {
  const input = document.getElementById('learn-search');
  if (!input) return;
  input.addEventListener('input', applyLearnFilters);
}

function initCategoryPills() {
  document.querySelectorAll('.pill[data-category]').forEach((pill) => {
    pill.addEventListener('click', () => {
      document.querySelectorAll('.pill[data-category]').forEach((p) => p.classList.remove('active'));
      pill.classList.add('active');
      activeCategory = pill.dataset.category;
      applyLearnFilters();
    });
  });
}
