/* ============================================================
   SHARED UI BEHAVIOR — runs on every page
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  initNavToggle();
  initActiveNavLink();
  initScrollReveal();
  initFooterYear();
  initModalDismiss();
  initLogout();
  initNavAvatar();
});

/* ---- Mobile nav toggle ---- */
function initNavToggle() {
  const toggle = document.querySelector('.nav-toggle');
  const links = document.querySelector('.nav-links');
  if (!toggle || !links) return;
  toggle.addEventListener('click', () => {
    const isOpen = links.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  });
  links.querySelectorAll('a').forEach((a) => {
    a.addEventListener('click', () => links.classList.remove('is-open'));
  });
}

/* ---- Highlight the current page in the nav ---- */
function initActiveNavLink() {
  const current = document.body.dataset.page;
  if (!current) return;
  document.querySelectorAll('.nav-links a[data-page]').forEach((a) => {
    if (a.dataset.page === current) a.classList.add('active');
  });
}

/* ---- Fade/slide sections in as they enter the viewport ---- */
function initScrollReveal() {
  const items = document.querySelectorAll('.reveal');
  if (!items.length) return;
  if (!('IntersectionObserver' in window)) {
    items.forEach((el) => el.classList.add('is-visible'));
    return;
  }
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.15 }
  );
  items.forEach((el) => observer.observe(el));
}

function initFooterYear() {
  document.querySelectorAll('[data-year]').forEach((el) => {
    el.textContent = new Date().getFullYear();
  });
}

/* ---- Toast notifications ----
   Usage: showToast('Compost entry added', 'success') */
function showToast(message, kind = 'success') {
  let stack = document.querySelector('.toast-stack');
  if (!stack) {
    stack = document.createElement('div');
    stack.className = 'toast-stack';
    document.body.appendChild(stack);
  }
  const toast = document.createElement('div');
  toast.className = `toast ${kind}`;
  toast.innerHTML = `<span>${message}</span>`;
  stack.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'opacity 300ms ease, transform 300ms ease';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    setTimeout(() => toast.remove(), 300);
  }, 3200);
}

/* ---- Modal helpers ----
   Usage: openModal('modal-add-compost') / closeModal('modal-add-compost') */
function openModal(id) {
  const overlay = document.getElementById(id);
  if (overlay) overlay.classList.add('is-open');
}
function closeModal(id) {
  const overlay = document.getElementById(id);
  if (overlay) overlay.classList.remove('is-open');
}
function initModalDismiss() {
  document.querySelectorAll('.modal-overlay').forEach((overlay) => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) overlay.classList.remove('is-open');
    });
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      document.querySelectorAll('.modal-overlay.is-open').forEach((o) => o.classList.remove('is-open'));
    }
  });
}

/* ---- Small helper: simple HTML escaping for injected mock text ---- */
function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

/* ---- Logout ---- */
function initLogout() {
  document.querySelectorAll('#logout-link, .btn-logout, [data-logout]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.preventDefault();
      if (typeof logout === 'function') {
        logout();
      } else {
        localStorage.clear();
        sessionStorage.clear();
        window.location.replace('login.html');
      }
    });
  });
}

/* ---- Navbar & Nav Avatar ---- */
function initNavAvatar() {
  if (typeof updateNavigation === 'function') {
    updateNavigation();
  }
}

