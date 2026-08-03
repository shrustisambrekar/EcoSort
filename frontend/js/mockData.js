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

const PUBLIC_PAGES = ["home", "login", "register", "404"];

let _serverUnreachableToastShown = false;

/**
 * Thin fetch() wrapper: attaches the bearer token, sends JSON or
 * FormData bodies correctly, and resolves to the backend's response envelope.
 */
async function apiFetch(path, { method = "GET", body = null, isFormData = false } = {}) {
  const headers = {};
  const token = typeof getToken === "function" ? getToken() : localStorage.getItem("ecosort_token");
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
    if (typeof clearSession === "function") clearSession();
    const currentPage = document.body ? document.body.dataset.page : "";
    if (!PUBLIC_PAGES.includes(currentPage)) {
      if (window.history && window.history.replaceState) {
        window.history.replaceState(null, "", "login.html");
      }
      window.location.replace("login.html");
    }
  }

  if (res.status === 403) {
    const currentPage = document.body ? document.body.dataset.page : "";
    if (currentPage === "admin") {
      if (window.history && window.history.replaceState) {
        window.history.replaceState(null, "", "dashboard.html");
      }
      window.location.replace("dashboard.html");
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
  let data = classifyRes.data || {};
  const recFallback = typeof getClientRecommendation === "function" ? getClientRecommendation(data.label || data.detailedCategory || data.category) : {};

  return {
    id: data.id || null,
    label: data.label || data.detailedCategory || recFallback.label || "Unknown Item",
    category: data.category || recFallback.category || "Unknown",
    type: data.type || recFallback.coarse_type || "landfill",
    confidence: data.confidence !== undefined ? data.confidence : 75,
    compostable: data.compostable !== undefined ? data.compostable : (recFallback.compostable || false),
    disposal_bin: data.disposal_bin || recFallback.disposal_bin || "General Waste Bin",
    disposal_summary: data.disposal_summary || recFallback.disposal_summary || "Dispose of item properly according to local rules.",
    disposal_icon: data.disposal_icon || recFallback.disposal_icon || "⚫",
    badge_icon: data.badge_icon || recFallback.badge_icon || "♻",
    badge_color: data.badge_color || recFallback.badge_color || "#3b82f6",
    instructions: (data.instructions && data.instructions.length) ? data.instructions : (recFallback.instructions || ["Dispose of in designated waste bin"]),
    avoid: (data.avoid && data.avoid.length) ? data.avoid : (recFallback.avoid || ["Do not litter"]),
    environmental_tip: data.environmental_tip || recFallback.environmental_tip || "Proper waste management protects local ecosystems.",
    decomposition_time: data.decomposition_time || data.estimatedCompostTime || recFallback.decomposition_time || "Varies",
    recycling_tips: (data.recycling_tips && data.recycling_tips.length) ? data.recycling_tips : (recFallback.recycling_tips || []),
    eco_fact: data.eco_fact || recFallback.eco_fact || "Recycling helps reduce greenhouse gas emissions.",
    facts_pool: data.facts_pool || recFallback.facts_pool || [],
    disposal: (function() {
      if (data.disposal && data.disposal.where) return data.disposal;
      if (typeof getDisposalGuide === 'function') {
        const cat = data.category || recFallback.category || "Unknown";
        const lbl = data.label || data.detailedCategory || recFallback.label || "Unknown Item";
        const guide = getDisposalGuide(cat, lbl);
        return {
          where: guide.where || data.disposal_bin || "General Waste Bin",
          do: guide.do || "Rinse and place into designated bin.",
          avoid: guide.avoid || "Do not litter or burn.",
          impact: guide.impact || "Proper disposal conserves resources and reduces pollution."
        };
      }
      return data.disposal || recFallback.disposal || {
        where: data.disposal_bin || "General Waste Bin",
        do: "Rinse and place into designated bin.",
        avoid: "Do not litter or burn.",
        impact: "Proper disposal conserves resources and reduces pollution."
      };
    })(),
    imageUrl: data.imageUrl || ""
  };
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
  if (res.status === "success") return res.data;
  return { name: "", email: "", location: "", joined: "", ecoScore: 0, ecoPoints: 0, streakDays: 0 };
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

// POST /api/admin/education (Phase 5: wires up the admin "Add Article"
// button, which previously just showed a placeholder toast)
async function createArticle(fields) {
  const res = await apiFetch("/api/admin/education", { method: "POST", body: fields });
  return { success: res.status === "success", article: res.data, message: res.message };
}

// PUT /api/admin/education/:id
async function updateArticle(id, fields) {
  const res = await apiFetch(`/api/admin/education/${id}`, { method: "PUT", body: fields });
  return { success: res.status === "success", article: res.data, message: res.message };
}

// DELETE /api/admin/education/:id
async function deleteArticle(id) {
  const res = await apiFetch(`/api/admin/education/${id}`, { method: "DELETE" });
  return { success: res.status === "success", message: res.message };
}

// POST /api/admin/categories (Phase 5: wires up the admin "Add Category"
// button; the backend rejects a type that's already in use, since the
// four waste-category types are a fixed set)
async function createCategory(fields) {
  const res = await apiFetch("/api/admin/categories", { method: "POST", body: fields });
  return { success: res.status === "success", category: res.data, message: res.message };
}

// PUT /api/admin/categories/:id — name/description/instructions/examples
// only; `type` is immutable once created (see admin_controller.py).
async function updateCategory(id, fields) {
  const res = await apiFetch(`/api/admin/categories/${id}`, { method: "PUT", body: fields });
  return { success: res.status === "success", category: res.data, message: res.message };
}
