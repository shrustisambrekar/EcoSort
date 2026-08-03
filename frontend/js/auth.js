/* ============================================================
   CENTRALIZED AUTHENTICATION & ROUTE PROTECTION MODULE (auth.js)
   ============================================================ */

const TOKEN_KEYS = ["ecosort_token", "accessToken", "refreshToken"];
const USER_KEYS = ["ecosort_user", "user", "role"];

/**
 * Retrieve the active authentication token.
 */
function getToken() {
  for (const key of TOKEN_KEYS) {
    const t = localStorage.getItem(key) || sessionStorage.getItem(key);
    if (t) return t;
  }
  return null;
}

/**
 * Parse JWT payload without external libraries.
 */
function parseJwt(token) {
  if (!token) return null;
  try {
    const base64Url = token.split(".")[1];
    if (!base64Url) return null;
    const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split("")
        .map((c) => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
        .join("")
    );
    return JSON.parse(jsonPayload);
  } catch (e) {
    return null;
  }
}

/**
 * Retrieve current user object.
 */
function getCurrentUser() {
  for (const key of USER_KEYS) {
    const raw = localStorage.getItem(key) || sessionStorage.getItem(key);
    if (raw) {
      try {
        if (raw.startsWith("{")) return JSON.parse(raw);
        if (key === "role") return { role: raw };
      } catch (e) {}
    }
  }
  const payload = parseJwt(getToken());
  if (payload) {
    return {
      id: payload.user_id || payload.id,
      email: payload.email,
      role: payload.role || "user",
    };
  }
  return null;
}

/**
 * Check if the user is authenticated with a non-expired token.
 */
function isLoggedIn() {
  const token = getToken();
  if (!token) return false;

  const payload = parseJwt(token);
  if (!payload) return false;

  // Verify expiration
  if (payload.exp && payload.exp * 1000 <= Date.now()) {
    clearSession();
    return false;
  }

  const user = getCurrentUser();
  return Boolean(user);
}

/**
 * Check if the current user has the admin role.
 */
function isAdmin() {
  if (!isLoggedIn()) return false;
  const user = getCurrentUser();
  const payload = parseJwt(getToken());
  const role = (user && user.role) || (payload && payload.role);
  return role === "admin";
}

/**
 * Store session token and user info.
 */
function setSession(token, user) {
  if (token) {
    localStorage.setItem("ecosort_token", token);
    sessionStorage.setItem("ecosort_token", token);
    localStorage.setItem("accessToken", token);
  }
  if (user) {
    localStorage.setItem("ecosort_user", JSON.stringify(user));
    sessionStorage.setItem("ecosort_user", JSON.stringify(user));
    localStorage.setItem("user", JSON.stringify(user));
    localStorage.setItem("role", user.role || "user");
  }
}

/**
 * Clear all auth data from storage.
 */
function clearSession() {
  TOKEN_KEYS.forEach((key) => {
    localStorage.removeItem(key);
    sessionStorage.removeItem(key);
  });
  USER_KEYS.forEach((key) => {
    localStorage.removeItem(key);
    sessionStorage.removeItem(key);
  });
  localStorage.clear();
  sessionStorage.clear();
}

/**
 * Centralized Logout.
 */
function logout() {
  clearSession();
  if (window.history && window.history.replaceState) {
    window.history.replaceState(null, "", "login.html");
  }
  window.location.replace("login.html");
}

/**
 * Route guard: Require logged-in user.
 */
function requireLogin() {
  if (!isLoggedIn()) {
    clearSession();
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "login.html");
    }
    window.location.replace("login.html");
    return false;
  }
  return true;
}

/**
 * Route guard: Require admin role.
 */
function requireAdmin() {
  if (!isLoggedIn()) {
    clearSession();
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "login.html");
    }
    window.location.replace("login.html");
    return false;
  }
  if (!isAdmin()) {
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "dashboard.html");
    }
    window.location.replace("dashboard.html");
    return false;
  }
  return true;
}

/**
 * Navigation Guard: Dynamically update Navbar links based on auth state & role.
 */
function updateNavigation() {
  const loggedIn = isLoggedIn();
  const admin = isAdmin();
  const user = getCurrentUser();

  // Show/Hide admin links
  document.querySelectorAll(".admin-only, [data-admin-only]").forEach((el) => {
    el.style.display = admin ? "" : "none";
  });

  // Show/Hide guest-only links (e.g. Login, Register)
  document.querySelectorAll(".guest-only, [data-guest-only]").forEach((el) => {
    el.style.display = loggedIn ? "none" : "";
  });

  // Show/Hide auth-only links
  document.querySelectorAll(".auth-only, [data-auth-only]").forEach((el) => {
    el.style.display = loggedIn ? "" : "none";
  });

  // Update dynamic admin nav link if present
  const adminNavLink = document.getElementById("admin-nav-link");
  if (adminNavLink) {
    adminNavLink.style.display = admin ? "" : "none";
  }

  // Update avatar and name
  const avatarEl = document.querySelector(".nav-avatar");
  if (avatarEl) {
    if (loggedIn && user && user.name) {
      const initials = user.name
        .trim()
        .split(/\s+/)
        .map((n) => n[0])
        .join("")
        .slice(0, 2)
        .toUpperCase();
      avatarEl.textContent = initials || "US";
      avatarEl.title = user.name;
      avatarEl.style.display = "";
    } else if (!loggedIn) {
      avatarEl.style.display = "none";
    }
  }

  // Update auth button text/visibility if exists
  const authBtn = document.getElementById("nav-auth-btn");
  if (authBtn) {
    if (loggedIn) {
      authBtn.textContent = "Logout";
      authBtn.href = "#";
      authBtn.onclick = (e) => {
        e.preventDefault();
        logout();
      };
    } else {
      authBtn.textContent = "Log In";
      authBtn.href = "login.html";
      authBtn.onclick = null;
    }
  }
}

/**
 * Browser Back Protection: Catch pageshow event when navigated via back/forward cache.
 */
function initBrowserBackProtection() {
  window.addEventListener("pageshow", (event) => {
    const page = document.body ? document.body.dataset.page : "";
    const protectedPages = [
      "dashboard",
      "profile",
      "classifier",
      "rewards",
      "guide",
      "learn",
      "compost",
      "admin",
    ];

    if (page === "admin") {
      requireAdmin();
    } else if (protectedPages.includes(page)) {
      requireLogin();
    }
  });
}

// Initialize browser back protection immediately
initBrowserBackProtection();
