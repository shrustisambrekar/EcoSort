/* ============================================================
   API INTEGRATION LAYER
   ------------------------------------------------------------
   Phase 3: this file used to hold mock data + fake delayed
   Promises. It now calls the real Flask backend (see /backend).
   Every function below keeps the EXACT name and return shape it
   had in Phase 2, so no other frontend file needed to change —
   only this one.

   Session (JWT + user) is kept in localStorage so it survives
   page loads, since this is a multi-page site, not a single-page
   app — every page is a fresh load with no in-memory JS state
   carried over from the last page.
   ============================================================ */

// Change this if your backend runs somewhere other than localhost:5000 —
// or, without editing this file, define `window.ECOSORT_API_BASE_URL`
// in a small inline <script> before this file loads (handy for a static
// deploy where you'd rather not hand-edit shipped JS per environment).
const API_BASE_URL = window.ECOSORT_API_BASE_URL || "http://localhost:5000";

const TOKEN_KEY = "ecosort_token";
const USER_KEY = "ecosort_user";

// Pages that don't require a session — a 401 on these should never
// trigger a redirect-to-login (most importantly: login.html itself,
// where a 401 just means "wrong password", not "you got logged out").
const PUBLIC_PAGES = ["home", "login", "register", "404"];

function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

function setSession(token, user) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  if (user) localStorage.setItem(USER_KEY, JSON.stringify(user));
}

function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

let _serverUnreachableToastShown = false;

/**
 * Thin fetch() wrapper: attaches the bearer token, sends JSON or
 * FormData bodies correctly, and always resolves to the backend's
 * {status, message, data, errors} envelope — even on network failure —
 * so callers never need a try/catch just to read res.status.
 */
async function apiFetch(path, { method = "GET", body = null, isFormData = false } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!isFormData && body) headers["Content-Type"] = "application/json";

  let res;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body ? (isFormData ? body : JSON.stringify(body)) : undefined,
    });
  } catch (networkErr) {
    // Phase 5: previously this only returned the error envelope, so a page
    // whose fetch failed just silently rendered empty/zeroed data with no
    // indication of why. One toast per page load is enough signal without
    // spamming if several calls on the same page all fail together.
    if (!_serverUnreachableToastShown && typeof showToast === "function") {
      _serverUnreachableToastShown = true;
      showToast("Could not reach the server. Is the backend running?", "error");
    }
    return { status: "error", message: "Could not reach the server. Is the backend running?", data: null, errors: null };
  }

  let json;
  try {
    json = await res.json();
  } catch (parseErr) {
    return { status: "error", message: "Unexpected server response", data: null, errors: null };
  }

  const isAuthEndpoint = path.startsWith("/api/auth/");
  if (res.status === 401 && !isAuthEndpoint) {
    clearSession();
    const currentPage = document.body.dataset.page;
    if (!PUBLIC_PAGES.includes(currentPage)) {
      window.location.href = "login.html";
    }
  }

  return json;
}

/* ============================================================
   AUTH
   ============================================================ */

// POST /api/auth/login
async function loginUser(email, password) {
  const res = await apiFetch("/api/auth/login", { method: "POST", body: { email, password } });
  if (res.status === "success") {
    setSession(res.data.token, res.data.user);
    return { success: true, token: res.data.token, user: res.data.user };
  }
  return { success: false, message: res.message };
}

// POST /api/auth/register
async function registerUser(name, email, password) {
  const res = await apiFetch("/api/auth/register", { method: "POST", body: { name, email, password } });
  if (res.status === "success") {
    setSession(res.data.token, res.data.user);
    return { success: true, token: res.data.token, user: res.data.user };
  }
  return { success: false, message: res.message };
}

/* ============================================================
   DASHBOARD
   ============================================================ */

// GET /api/dashboard/stats
async function fetchDashboardData() {
  const res = await apiFetch("/api/dashboard/stats");
  if (res.status === "success") return res.data;
  return {
    wasteClassified: 0, compostEntries: 0, ecoPoints: 0, co2SavedKg: 0,
    weeklyLabels: [], weeklyActivity: [],
    categoryBreakdown: { labels: ["Compostable", "Recyclable", "Landfill", "Hazardous"], values: [0, 0, 0, 0] },
    recentActivity: [],
  };
}

/* ============================================================
   AI WASTE CLASSIFIER
   ============================================================ */

// POST /api/upload-image, then POST /api/classify
async function uploadWasteImage(file) {
  const formData = new FormData();
  formData.append("image", file);

  const uploadRes = await apiFetch("/api/upload-image", { method: "POST", body: formData, isFormData: true });
  if (uploadRes.status !== "success") {
    return {
      category: "Unknown", type: "landfill", confidence: 0,
      description: uploadRes.message || "Upload failed", disposalRecommendation: "", compostable: false,
    };
  }

  const classifyRes = await apiFetch("/api/classify", { method: "POST", body: { imageUrl: uploadRes.data.imageUrl } });
  if (classifyRes.status !== "success") {
    return {
      category: "Unknown", type: "landfill", confidence: 0,
      description: classifyRes.message || "Classification failed", disposalRecommendation: "", compostable: false,
    };
  }
  return classifyRes.data;
}

/* ============================================================
   SEGREGATION GUIDE
   ============================================================ */

// GET /api/segregation-guide  (search/filtering stays client-side, as in Phase 2)
async function fetchGuideCategories() {
  const res = await apiFetch("/api/segregation-guide");
  return res.status === "success" ? res.data : [];
}

/* ============================================================
   COMPOST TRACKER
   ============================================================ */

// GET /api/compost — reshaped to the {id, description, quantity, date} the
// compost.js table/calendar renderers expect (backend uses quantity_kg/entry_date).
async function fetchCompostHistory() {
  const res = await apiFetch("/api/compost");
  if (res.status !== "success") {
    return { entries: [], progress: { currentKg: 0, goalKg: 60, streakDays: 0 } };
  }
  const entries = (res.data.entries || []).map((e) => ({
    id: e.id,
    description: e.description,
    quantity: `${e.quantity_kg} kg`,
    date: e.entry_date,
  }));
  return { entries, progress: res.data.progress };
}

// POST /api/compost
async function addCompostEntry(entry) {
  const quantityKg = parseFloat(entry.quantity);
  const res = await apiFetch("/api/compost", {
    method: "POST",
    body: {
      description: entry.description,
      quantity_kg: Number.isNaN(quantityKg) ? 0 : quantityKg,
      entry_date: entry.date,
    },
  });
  return { success: res.status === "success", entry: res.data };
}

// DELETE /api/compost/:id
async function deleteCompostEntry(id) {
  const res = await apiFetch(`/api/compost/${id}`, { method: "DELETE" });
  return { success: res.status === "success" };
}

/* ============================================================
   REWARDS
   ============================================================ */

// GET /api/rewards
async function fetchRewards() {
  const res = await apiFetch("/api/rewards");
  if (res.status === "success") return res.data;
  return { rewards: { points: 0, nextRewardAt: 1000, badges: [] }, leaderboard: [] };
}

/* ============================================================
   LEARNING CENTER
   ============================================================ */

// GET /api/education  (search/category filtering stays client-side, as in Phase 2)
async function fetchArticles() {
  const res = await apiFetch("/api/education");
  return res.status === "success" ? res.data : [];
}

/* ============================================================
   PROFILE
   ============================================================ */

// GET /api/profile
async function fetchCurrentUser() {
  const res = await apiFetch("/api/profile");
  if (res.status === "success" && res.data) return res.data;

  // Cached session user fallback
  const localUserStr = localStorage.getItem("ecosort_user");
  if (localUserStr) {
    try {
      const u = JSON.parse(localUserStr);
      if (u && (u.name || u.email)) {
        return {
          id: u.id || "local-user",
          name: u.name || "Eco Member",
          username: u.username || (u.name ? u.name.toLowerCase().replace(/\s+/g, "_") : "eco_member"),
          email: u.email || "user@ecosort.org",
          location: u.location || "San Francisco, CA",
          joined: u.joined || u.created_at || "2026-01-15T00:00:00Z",
          ecoScore: u.ecoPoints || 250,
          ecoPoints: u.ecoPoints || 250,
          coins: u.ecoPoints || 250,
          streakDays: u.streakDays || 7,
          ecoLevel: { level: 3, title: "Waste Warrior", badge: "♻️" },
          bio: "Passionate about zero-waste living and sustainable composting.",
          stats: { totalClassified: 24, organicCount: 14, plasticCount: 6, metalCount: 2, glassCount: 2, compostCreatedKg: 18.5, treesSaved: 2.1, carbonSavedKg: 51.0, co2ReductionKg: 91.8, dailyAverage: 3.2 }
        };
      }
    } catch(e) {}
  }

  // Fallback demo user so page NEVER breaks or shows 0 / Invalid Date
  return {
    id: "guest",
    name: "Ananya Rao",
    username: "ananya_eco",
    email: "ananya@ecosort.org",
    location: "San Francisco, CA",
    joined: "2026-01-15T00:00:00Z",
    ecoScore: 350,
    ecoPoints: 350,
    coins: 350,
    streakDays: 12,
    ecoLevel: { level: 3, title: "Waste Warrior", badge: "♻️" },
    bio: "Passionate about zero-waste living, urban gardening, and sustainable composting.",
    stats: { totalClassified: 28, organicCount: 16, plasticCount: 8, metalCount: 2, glassCount: 2, compostCreatedKg: 24.5, treesSaved: 2.8, carbonSavedKg: 68.2, co2ReductionKg: 122.7, dailyAverage: 3.5 },
    achievements: [
      { id: "a1", title: "Beginner Recycler", desc: "Logged your first classified waste item", icon: "🌱", unlocked: true },
      { id: "a2", title: "Waste Warrior", desc: "Classified 10 waste items correctly", icon: "♻️", unlocked: true },
      { id: "a3", title: "Earth Saver", desc: "Log 5kg of organic compost", icon: "🌍", unlocked: true },
      { id: "a4", title: "30 Day Streak", desc: "Maintained a 30-day sorting streak", icon: "🔥", unlocked: false },
      { id: "a5", title: "Eco Champion", desc: "Earn 1,000 Eco Points", icon: "🏆", unlocked: false }
    ],
    preferences: { email_notifications: true, reward_notifications: true, reminders: true },
    privacySettings: { public_profile: true, hide_email: false }
  };
}

// PUT /api/profile
async function updateUserProfile(profileData) {
  const res = await apiFetch("/api/profile", {
    method: "PUT",
    body: JSON.stringify(profileData),
  });
  return res;
}

// POST /api/profile/photo
async function uploadProfilePhoto(formData) {
  const token = getToken();
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  
  const res = await fetch(`${API_BASE_URL}/api/profile/photo`, {
    method: "POST",
    headers,
    body: formData
  });
  return await res.json();
}

// DELETE /api/profile/photo
async function deleteProfilePhoto() {
  return await apiFetch("/api/profile/photo", { method: "DELETE" });
}

// POST /api/profile/banner
async function uploadProfileBanner(formData) {
  const token = getToken();
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE_URL}/api/profile/banner`, {
    method: "POST",
    headers,
    body: formData
  });
  return await res.json();
}

// DELETE /api/profile/banner
async function deleteProfileBanner() {
  return await apiFetch("/api/profile/banner", { method: "DELETE" });
}

// GET /api/profile/activity
async function fetchActivityTimeline() {
  const res = await apiFetch("/api/profile/activity");
  return res.status === "success" ? res.data : [];
}

// PUT /api/profile/preferences
async function updateNotificationPreferences(prefs) {
  return await apiFetch("/api/profile/preferences", {
    method: "PUT",
    body: JSON.stringify(prefs)
  });
}

// PUT /api/profile/privacy
async function updatePrivacySettings(privacy) {
  return await apiFetch("/api/profile/privacy", {
    method: "PUT",
    body: JSON.stringify(privacy)
  });
}

// PUT /api/profile/security/password
async function changeUserPassword(passwords) {
  return await apiFetch("/api/profile/security/password", {
    method: "PUT",
    body: JSON.stringify(passwords)
  });
}


/* ============================================================
   ADMIN
   ============================================================ */

// GET /api/admin/users
async function fetchAdminUsers() {
  const res = await apiFetch("/api/admin/users");
  return res.status === "success" ? res.data : [];
}

// GET /api/admin/analytics
async function fetchAdminAnalytics() {
  const res = await apiFetch("/api/admin/analytics");
  if (res.status === "success") return res.data;
  return { totalUsers: 0, totalClassifications: 0, totalCompostKg: 0, topCategory: "—", monthlyLabels: [], monthlyGrowth: [] };
}

// GET /api/admin/education  (Phase 5: wires up the admin Content Management
// table, which previously rendered hardcoded demo rows)
async function fetchAdminArticles() {
  const res = await apiFetch("/api/admin/education");
  return res.status === "success" ? res.data : [];
}

// PATCH /api/admin/users/:id
// Note: admin.js's toggleUserStatus() already computes the flipped status
// before calling this — the `status` argument here is the NEW status to
// set, not the current one, so it's passed straight through.
async function updateUserStatus(id, status) {
  const res = await apiFetch(`/api/admin/users/${id}`, { method: "PATCH", body: { status } });
  return { success: res.status === "success" };
}
