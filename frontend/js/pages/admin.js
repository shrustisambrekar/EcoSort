/* ============================================================
   ADMIN DASHBOARD PAGE
   ============================================================ */

const CATEGORY_TYPES = ["compostable", "recyclable", "landfill", "hazardous"];

// Kept in memory so the edit modals can look up a row by id without a
// refetch — refreshed every time their table re-renders.
let _articlesCache = [];
let _categoriesCache = [];

document.addEventListener('DOMContentLoaded', async () => {
  if (!guardAdminAccess()) return;

  initAdminSidebar();
  const analytics = await fetchAdminAnalytics();
  renderAdminStats(analytics);
  renderGrowthLineChart('growthChart', analytics.monthlyLabels, analytics.monthlyGrowth);
  const users = await fetchAdminUsers();
  renderUsersTable(users);
  await loadCategories();
  await loadArticles();
  initArticleForm();
  initCategoryForm();
});

/* ---- Access control ----
   The backend already rejects non-admins on every /api/admin/* call, but
   without this check a logged-in non-admin landing on admin.html would
   just sit on an empty shell (every card/table stuck on zeroed fallback
   data) instead of being sent somewhere useful. */
function guardAdminAccess() {
  if (typeof requireAdmin === 'function') {
    return requireAdmin();
  }
  let user = null;
  try {
    user = JSON.parse(localStorage.getItem('ecosort_user') || 'null');
  } catch (e) {
    user = null;
  }
  if (!localStorage.getItem('ecosort_token')) {
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, '', 'login.html');
    }
    window.location.replace('login.html');
    return false;
  }
  if (!user || user.role !== 'admin') {
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, '', 'dashboard.html');
    }
    window.location.replace('dashboard.html');
    return false;
  }
  return true;
}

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
  if (!users.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No users yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = users
    .map(
      (u) => `
      <tr>
        <td>${escapeHtml(u.name)}</td>
        <td>${escapeHtml(u.email)}</td>
        <td>${escapeHtml(u.joined)}</td>
        <td class="mono">${u.points.toLocaleString()}</td>
        <td><span class="chip ${u.status === 'active' ? 'chip-compostable' : 'chip-hazardous'}">${escapeHtml(u.status)}</span></td>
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
  const res = await updateUserStatus(id, newStatus);
  if (!res.success) {
    showToast('Could not update user status', 'error');
    return;
  }
  showToast(`User ${newStatus}`, 'success');
  renderUsersTable(await fetchAdminUsers());
}

/* ============================================================
   WASTE CATEGORIES
   ============================================================ */

async function loadCategories() {
  _categoriesCache = await fetchGuideCategories();
  renderCategoriesTable(_categoriesCache);
}

function renderCategoriesTable(categories) {
  const tbody = document.getElementById('admin-categories-body');
  if (!tbody) return;
  if (!categories.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted">No categories yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = categories
    .map(
      (c) => `
      <tr>
        <td><span class="chip chip-${c.type}">${escapeHtml(c.name)}</span></td>
        <td class="text-sm">${escapeHtml(c.description)}</td>
        <td>${(c.examples || []).length} examples</td>
        <td class="table-actions">
          <button class="btn-icon" title="Edit category" onclick="openCategoryModal('${c.id}')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 20h4L18.5 9.5a2 2 0 000-2.8l-1.2-1.2a2 2 0 00-2.8 0L4 15.5V20z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
        </td>
      </tr>`
    )
    .join('');
}

// Category `type` is a fixed 4-value enum enforced by the database and
// relied on elsewhere (chip colors, AI classifier mapping, dashboard
// breakdown chart) — so it can only be picked on create, from whichever
// types don't have a category yet, and is locked on edit.
function populateCategoryTypeSelect(currentType) {
  const select = document.getElementById('category-type');
  const usedTypes = new Set(_categoriesCache.map((c) => c.type));
  const options = currentType
    ? [currentType]
    : CATEGORY_TYPES.filter((t) => !usedTypes.has(t));
  select.innerHTML = options
    .map((t) => `<option value="${t}">${t[0].toUpperCase()}${t.slice(1)}</option>`)
    .join('') || `<option value="" disabled selected>All types already in use</option>`;
  select.disabled = Boolean(currentType);
}

function openCategoryModal(id) {
  const form = document.getElementById('category-form');
  form.reset();
  document.getElementById('category-id').value = '';

  if (id) {
    const category = _categoriesCache.find((c) => String(c.id) === String(id));
    if (!category) return;
    document.getElementById('category-modal-title').textContent = 'Edit Category';
    document.getElementById('category-id').value = category.id;
    document.getElementById('category-name').value = category.name || '';
    document.getElementById('category-description').value = category.description || '';
    document.getElementById('category-instructions').value = category.instructions || '';
    document.getElementById('category-examples').value = (category.examples || []).join(', ');
    populateCategoryTypeSelect(category.type);
  } else {
    document.getElementById('category-modal-title').textContent = 'Add Category';
    populateCategoryTypeSelect(null);
  }
  openModal('modal-category');
}

function initCategoryForm() {
  const form = document.getElementById('category-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('category-id').value;
    const name = document.getElementById('category-name').value.trim();
    const description = document.getElementById('category-description').value.trim();
    const instructions = document.getElementById('category-instructions').value.trim();
    const examples = document.getElementById('category-examples').value
      .split(',').map((s) => s.trim()).filter(Boolean);

    if (!name || !description || !instructions) {
      showToast('Fill in name, description, and instructions', 'error');
      return;
    }

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;

    let res;
    if (id) {
      res = await updateCategory(id, { name, description, instructions, examples });
    } else {
      const type = document.getElementById('category-type').value;
      if (!type) {
        showToast('No unused category type is available', 'error');
        submitBtn.disabled = false;
        return;
      }
      res = await createCategory({ name, type, description, instructions, examples });
    }

    submitBtn.disabled = false;
    if (!res.success) {
      showToast(res.message || 'Could not save category', 'error');
      return;
    }
    showToast(id ? 'Category updated' : 'Category created', 'success');
    closeModal('modal-category');
    await loadCategories();
  });
}

/* ============================================================
   EDUCATIONAL CONTENT (ARTICLES)
   ============================================================ */

async function loadArticles() {
  _articlesCache = await fetchAdminArticles();
  renderContentTable(_articlesCache);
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
          <button class="btn-icon" title="Edit article" onclick="openArticleModal('${c.id}')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 20h4L18.5 9.5a2 2 0 000-2.8l-1.2-1.2a2 2 0 00-2.8 0L4 15.5V20z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </button>
          <button class="btn-icon" title="Delete article" onclick="handleDeleteArticle('${c.id}')">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 7h16M9 7V5a1 1 0 011-1h4a1 1 0 011 1v2m2 0v13a1 1 0 01-1 1H8a1 1 0 01-1-1V7h10z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
        </td>
      </tr>`;
    })
    .join('');
}

function openArticleModal(id) {
  const form = document.getElementById('article-form');
  form.reset();
  document.getElementById('article-id').value = '';

  if (id) {
    const article = _articlesCache.find((a) => String(a.id) === String(id));
    if (!article) return;
    document.getElementById('article-modal-title').textContent = 'Edit Article';
    document.getElementById('article-id').value = article.id;
    document.getElementById('article-title').value = article.title || '';
    document.getElementById('article-category').value = article.category || '';
    document.getElementById('article-minutes').value = article.minutes || 3;
    document.getElementById('article-excerpt').value = article.excerpt || '';
    document.getElementById('article-body').value = article.body || '';
    document.getElementById('article-status').value = article.status || 'draft';
  } else {
    document.getElementById('article-modal-title').textContent = 'Add Article';
    document.getElementById('article-minutes').value = 3;
  }
  openModal('modal-article');
}

async function handleDeleteArticle(id) {
  if (!window.confirm('Delete this article? This cannot be undone.')) return;
  const res = await deleteArticle(id);
  if (!res.success) {
    showToast(res.message || 'Could not delete article', 'error');
    return;
  }
  showToast('Article deleted', 'success');
  await loadArticles();
}

function initArticleForm() {
  const form = document.getElementById('article-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('article-id').value;
    const title = document.getElementById('article-title').value.trim();
    const category = document.getElementById('article-category').value.trim();
    const minutes = parseInt(document.getElementById('article-minutes').value, 10);
    const excerpt = document.getElementById('article-excerpt').value.trim();
    const body = document.getElementById('article-body').value.trim();
    const status = document.getElementById('article-status').value;

    if (!title || !category) {
      showToast('Fill in title and category', 'error');
      return;
    }

    const fields = {
      title,
      category,
      minutes: Number.isNaN(minutes) ? 3 : minutes,
      excerpt,
      body,
      status,
    };

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    const res = id ? await updateArticle(id, fields) : await createArticle(fields);
    submitBtn.disabled = false;

    if (!res.success) {
      showToast(res.message || 'Could not save article', 'error');
      return;
    }
    showToast(id ? 'Article updated' : 'Article created', 'success');
    closeModal('modal-article');
    await loadArticles();
  });
}
