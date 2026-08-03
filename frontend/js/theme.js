/* ============================================================
   ECOSORT AI — THEME SYSTEM (theme.js)
   Full Light/Dark Mode Theme Engine
   ============================================================ */

console.log("Theme JS loaded");

/**
 * Get current theme preference from localStorage or OS settings.
 */
function getPreferredTheme() {
  try {
    const saved = localStorage.getItem("theme") || localStorage.getItem("ecosort_theme");
    if (saved === "light" || saved === "dark") {
      return saved;
    }
  } catch (e) {}

  if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    return "dark";
  }
  return "light";
}

/**
 * Save theme preference to localStorage.
 */
function saveTheme(theme) {
  try {
    localStorage.setItem("theme", theme);
    localStorage.setItem("ecosort_theme", theme);
  } catch (e) {}
}

/**
 * Apply theme to document root, dataset, update UI buttons, and notify charts.
 */
function applyTheme(theme) {
  const activeTheme = theme === "dark" ? "dark" : "light";
  
  // Set both dataset and attribute for 100% CSS selector compatibility
  document.documentElement.dataset.theme = activeTheme;
  document.documentElement.setAttribute("data-theme", activeTheme);

  if (activeTheme === "dark") {
    document.documentElement.classList.add("dark");
  } else {
    document.documentElement.classList.remove("dark");
  }

  updateToggleButtons(activeTheme);

  if (typeof updateChartThemes === "function") {
    updateChartThemes(activeTheme);
  }
}

/**
 * Toggle theme between light and dark.
 */
function toggleTheme() {
  const currentAttr = document.documentElement.dataset.theme || document.documentElement.getAttribute("data-theme") || getPreferredTheme();
  const nextTheme = currentAttr === "dark" ? "light" : "dark";
  saveTheme(nextTheme);
  applyTheme(nextTheme);
}

/**
 * Update button text and icon on all theme toggle elements.
 */
function updateToggleButtons(theme) {
  const isDark = theme === "dark";
  const buttons = document.querySelectorAll("#theme-toggle, .theme-toggle-btn, [data-theme-toggle]");

  if (buttons.length > 0) {
    console.log("Theme button found");
  }
  
  buttons.forEach((btn) => {
    btn.setAttribute("aria-label", isDark ? "Switch to Light Mode" : "Switch to Dark Mode");
    btn.setAttribute("title", isDark ? "Switch to Light Mode" : "Switch to Dark Mode");
    btn.innerHTML = isDark
      ? `<span class="theme-toggle-icon">🌞</span><span class="theme-toggle-label">Light</span>`
      : `<span class="theme-toggle-icon">🌙</span><span class="theme-toggle-label">Dark</span>`;
  });
}

/**
 * Initialize theme system on load.
 */
function initializeTheme() {
  const theme = getPreferredTheme();
  applyTheme(theme);
}

// Expose functions globally on window object
window.applyTheme = applyTheme;
window.toggleTheme = toggleTheme;
window.initializeTheme = initializeTheme;

// Immediate anti-flash initialization before render
(function () {
  const theme = getPreferredTheme();
  document.documentElement.dataset.theme = theme;
  document.documentElement.setAttribute("data-theme", theme);
  if (theme === "dark") {
    document.documentElement.classList.add("dark");
  }
})();

// Bind click listeners when DOM is ready + Event Delegation fallback
document.addEventListener("DOMContentLoaded", () => {
  initializeTheme();

  const buttons = document.querySelectorAll("#theme-toggle, .theme-toggle-btn, [data-theme-toggle]");
  if (buttons.length > 0) {
    console.log("Theme button found");
    buttons.forEach((btn) => {
      btn.removeEventListener("click", toggleTheme);
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        toggleTheme();
      });
    });
  }
});

// Document-wide event delegation fallback for dynamic buttons
document.addEventListener("click", (e) => {
  const toggleBtn = e.target.closest("#theme-toggle, .theme-toggle-btn, [data-theme-toggle]");
  if (toggleBtn) {
    e.preventDefault();
    toggleTheme();
  }
});
