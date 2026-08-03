/* ============================================================
   AUTH PAGES — login.html & register.html
   No real authentication yet — calls the mock loginUser() /
   registerUser() placeholders and simulates a redirect.
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  initPasswordToggles();
  initLoginForm();
  initRegisterForm();
});

function initPasswordToggles() {
  document.querySelectorAll('.toggle-visibility').forEach((btn) => {
    btn.addEventListener('click', () => {
      const input = btn.parentElement.querySelector('input');
      if (!input) return;
      input.type = input.type === 'password' ? 'text' : 'password';
      btn.setAttribute('aria-label', input.type === 'password' ? 'Show password' : 'Hide password');
    });
  });
}

function initLoginForm() {
  const form = document.getElementById('login-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    if (!email || !password) {
      showToast('Enter your email and password to continue', 'error');
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Signing in…';
    const res = await loginUser(email, password);
    if (res.success) {
      showToast('Welcome back! Redirecting…', 'success');
      const targetPage = res.user && res.user.role === 'admin' ? 'admin.html' : 'dashboard.html';
      setTimeout(() => window.location.replace(targetPage), 500);
    } else {
      btn.disabled = false;
      btn.textContent = 'Log In';
      showToast(res.message || 'Could not sign in. Check your details.', 'error');
    }
  });
}

function initRegisterForm() {
  const form = document.getElementById('register-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    const name = document.getElementById('register-name').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const confirm = document.getElementById('register-confirm').value;

    if (!name || !email || !password) {
      showToast('Fill in every field to create your account', 'error');
      return;
    }
    if (password !== confirm) {
      showToast('Passwords do not match', 'error');
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Creating account…';
    const res = await registerUser(name, email, password);
    if (res.success) {
      showToast('Account created! Redirecting…', 'success');
      setTimeout(() => window.location.replace('dashboard.html'), 500);
    } else {
      btn.disabled = false;
      btn.textContent = 'Create Account';
      showToast(res.message || 'Something went wrong. Try again.', 'error');
    }
  });
}
