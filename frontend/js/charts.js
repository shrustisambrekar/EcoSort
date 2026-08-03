/* ============================================================
   CHART HELPERS — thin wrappers around Chart.js so page scripts
   just pass data in. Colors are pulled from design tokens.
   ============================================================ */

function cssVar(name) {
  const val = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return val || '#3A6B35';
}

const chartPalette = {
  moss: () => cssVar('--color-moss') || '#3A6B35',
  sprout: () => cssVar('--color-sprout') || '#7FB069',
  amber: () => '#D97706',
  sky: () => '#2563EB',
  purple: () => '#8B5CF6',
  teal: () => '#0D9488',
  rose: () => '#E11D48',
  ash: () => '#64748B',
  rust: () => '#DC2626',
  border: () => 'rgba(148, 163, 184, 0.15)',
};

if (window.Chart) {
  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = '#94A3B8';
}

const chartInstances = {};

function updateChartThemes(theme) {
  if (!window.Chart) return;
  const isDark = theme === 'dark';
  const textColor = isDark ? '#f8fafc' : '#2B2B24';
  const mutedColor = isDark ? '#cbd5e1' : '#6B6858';
  const gridColor = isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.06)';

  Chart.defaults.color = mutedColor;

  Object.values(chartInstances).forEach((chart) => {
    if (!chart) return;
    if (chart.options.scales) {
      Object.values(chart.options.scales).forEach((scale) => {
        if (scale.ticks) scale.ticks.color = mutedColor;
        if (scale.grid) scale.grid.color = gridColor;
      });
    }
    if (chart.options.plugins) {
      if (chart.options.plugins.legend) {
        chart.options.plugins.legend.labels = chart.options.plugins.legend.labels || {};
        chart.options.plugins.legend.labels.color = textColor;
      }
      if (chart.options.plugins.tooltip) {
        chart.options.plugins.tooltip.backgroundColor = isDark ? '#1e293b' : '#ffffff';
        chart.options.plugins.tooltip.titleColor = textColor;
        chart.options.plugins.tooltip.bodyColor = mutedColor;
        chart.options.plugins.tooltip.borderColor = isDark ? '#334155' : '#E4DFD0';
        chart.options.plugins.tooltip.borderWidth = 1;
      }
    }
    chart.update();
  });
}

function getOrCreateChart(canvasId, config) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  if (chartInstances[canvasId]) {
    chartInstances[canvasId].destroy();
  }
  const isDark = (document.documentElement.getAttribute('data-theme') || '').includes('dark');
  if (config.options && config.options.scales) {
    Object.values(config.options.scales).forEach((scale) => {
      if (scale.ticks && !scale.ticks.color) scale.ticks.color = isDark ? '#CBD5E1' : '#6B6858';
      if (scale.grid && !scale.grid.color) scale.grid.color = isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.06)';
    });
  }
  chartInstances[canvasId] = new Chart(ctx, config);
  return chartInstances[canvasId];
}

/* 1. Growth Line Chart */
function renderGrowthLineChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Users',
        data: values,
        borderColor: chartPalette.sprout(),
        backgroundColor: 'rgba(127, 176, 105, 0.15)',
        fill: true,
        tension: 0.4,
        pointBackgroundColor: chartPalette.sprout(),
        pointRadius: 4,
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

/* 2. Daily Activity Chart */
function renderDailyActivityChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Items Classified',
        data: values,
        backgroundColor: chartPalette.sky(),
        borderRadius: 6,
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

/* 3. Weekly Activity Chart */
function renderWeeklyActivityChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Classifications',
        data: values,
        backgroundColor: chartPalette.sprout(),
        borderRadius: 6,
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

/* 4. Monthly Activity Chart */
function renderMonthlyActivityChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Activity',
        data: values,
        borderColor: chartPalette.teal(),
        backgroundColor: 'rgba(13, 148, 136, 0.15)',
        fill: true,
        tension: 0.35,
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

/* 5. Waste Category Distribution Doughnut */
function renderWasteDistributionChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: [
          '#10B981', '#3B82F6', '#F59E0B', '#6366F1', '#EC4899', '#8B5CF6', '#64748B'
        ],
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: {
        legend: { position: 'right', labels: { boxWidth: 12, padding: 12 } },
      },
    },
  });
}

/* 6. Classification Trends Line */
function renderClassificationTrendsChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Classifications Trend',
        data: values,
        borderColor: chartPalette.amber(),
        backgroundColor: 'rgba(217, 119, 6, 0.15)',
        fill: true,
        tension: 0.4,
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

/* 7. Rewards Distribution Doughnut */
function renderRewardsDistributionChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: ['#8B5CF6', '#F59E0B', '#10B981'],
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '65%',
      plugins: { legend: { position: 'bottom' } },
    },
  });
}

/* 8. Compost Trends Bar */
function renderCompostTrendsChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Compost Logged (kg)',
        data: values,
        backgroundColor: '#059669',
        borderRadius: 6,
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

/* 9. Most Active Users Horizontal Bar */
function renderMostActiveUsersChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Classifications',
        data: values,
        backgroundColor: '#3B82F6',
        borderRadius: 6,
      }],
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { beginAtZero: true, grid: { color: chartPalette.border() } },
        y: { grid: { display: false } },
      },
    },
  });
}

/* 10. Top Waste Categories Bar */
function renderTopWasteCategoriesChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Items Sorted',
        data: values,
        backgroundColor: ['#10B981', '#3B82F6', '#F59E0B', '#8B5CF6', '#EC4899'],
        borderRadius: 6,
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

/* 11. Leaderboard Chart */
function renderLeaderboardChart(canvasId, labels, values) {
  return getOrCreateChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Eco Points',
        data: values,
        backgroundColor: '#F59E0B',
        borderRadius: 6,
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

/* 12. Accuracy Gauge Chart */
function renderAccuracyGaugeChart(canvasId, accuracy) {
  const remaining = Math.max(0, 100 - accuracy);
  return getOrCreateChart(canvasId, {
    type: 'doughnut',
    data: {
      labels: ['Accuracy', 'Margin'],
      datasets: [{
        data: [accuracy, remaining],
        backgroundColor: ['#10B981', 'rgba(148, 163, 184, 0.15)'],
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '80%',
      plugins: {
        legend: { display: false },
        tooltip: { enabled: false },
      },
    },
  });
}
