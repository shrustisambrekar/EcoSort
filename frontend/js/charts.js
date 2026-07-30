/* ============================================================
   CHART HELPERS — thin wrappers around Chart.js so page scripts
   just pass data in. Colors are pulled from the CSS custom
   properties so charts always match the design tokens.
   ============================================================ */

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

const chartPalette = {
  moss: () => cssVar('--color-moss'),
  sprout: () => cssVar('--color-sprout'),
  soil: () => cssVar('--color-soil'),
  amber: () => cssVar('--color-amber'),
  sky: () => cssVar('--color-recyclable'),
  ash: () => cssVar('--color-landfill'),
  rust: () => cssVar('--color-hazardous'),
  charMuted: () => cssVar('--color-char-muted'),
  border: () => cssVar('--color-border'),
};

Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = '#6B6858';

/* Weekly activity — bar chart */
function renderWeeklyActivityChart(canvasId, labels, values) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Items sorted',
        data: values,
        backgroundColor: chartPalette.sprout(),
        borderRadius: 6,
        maxBarThickness: 34,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, grid: { color: chartPalette.border() } },
        x: { grid: { display: false } },
      },
    },
  });
}

/* Category breakdown — doughnut chart */
function renderCategoryDoughnut(canvasId, labels, values) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: [chartPalette.moss(), chartPalette.sky(), chartPalette.ash(), chartPalette.rust()],
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '68%',
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 10, padding: 16 } } },
    },
  });
}

/* Growth over time — line chart (used on admin analytics) */
function renderGrowthLineChart(canvasId, labels, values) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Total users',
        data: values,
        borderColor: chartPalette.moss(),
        backgroundColor: 'rgba(58,107,53,0.1)',
        fill: true,
        tension: 0.35,
        pointBackgroundColor: chartPalette.moss(),
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: false, grid: { color: chartPalette.border() } },
        x: { grid: { display: false } },
      },
    },
  });
}
