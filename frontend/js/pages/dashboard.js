/* ============================================================
   DASHBOARD PAGE
   ============================================================ */

document.addEventListener('DOMContentLoaded', async () => {
  const data = await fetchDashboardData();
  renderStatCards(data);
  renderWeeklyActivityChart('weeklyChart', data.weeklyLabels, data.weeklyActivity);
  renderWasteDistributionChart('categoryChart', data.categoryBreakdown.labels, data.categoryBreakdown.values);
  renderRecentActivity(data.recentActivity);
});

function renderStatCards(data) {
  const map = {
    'stat-classified': data.wasteClassified,
    'stat-compost': data.compostEntries,
    'stat-points': data.ecoPoints.toLocaleString(),
    'stat-impact': `${data.co2SavedKg} kg`,
    'delta-classified': `+${data.classifiedThisWeek} this week`,
    'delta-compost': `+${data.compostThisWeek} this week`,
    'delta-level': `Level ${data.level}`,
  };
  Object.entries(map).forEach(([id, value]) => {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  });

  const nameEl = document.getElementById('welcome-name');
  if (nameEl && data.userName) nameEl.textContent = `, ${data.userName.split(' ')[0]}`;

  const streakEl = document.getElementById('welcome-streak');
  if (streakEl) {
    streakEl.textContent = data.streakDays > 0
      ? `You're on a ${data.streakDays}-day streak — keep it going today.`
      : `Log some compost today to start a streak.`;
  }
}

const activityIcons = {
  classify: { bg: 'var(--color-recyclable-bg)', color: 'var(--color-recyclable)', icon: 'scan' },
  compost: { bg: 'var(--color-compostable-bg)', color: 'var(--color-compostable)', icon: 'seedling' },
  reward: { bg: 'var(--color-amber-pale)', color: 'var(--color-amber-dark)', icon: 'award' },
  learn: { bg: 'var(--color-hazardous-bg)', color: 'var(--color-hazardous)', icon: 'book' },
};

function renderRecentActivity(items) {
  const list = document.getElementById('activity-list');
  if (!list) return;
  if (!items.length) {
    list.innerHTML = `
      <li class="empty-state" style="padding:var(--sp-5)">
        <svg viewBox="0 0 24 24" fill="none"><path d="M12 21V12M12 12c0-4 3-7 7-7 0 4-3 7-7 7zM12 12C12 8 9 5 5 5c0 4 3 7 7 7z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>
        <p class="text-sm">No activity yet — classify your first item or log some compost to get started.</p>
      </li>`;
    return;
  }
  list.innerHTML = items
    .map((item) => {
      const style = activityIcons[item.type] || activityIcons.classify;
      return `
        <li class="activity-item">
          <span class="activity-icon" style="background:${style.bg};color:${style.color}">${iconSvg(style.icon)}</span>
          <span>${escapeHtml(item.label)}</span>
          <span class="activity-time">${escapeHtml(item.time)}</span>
        </li>`;
    })
    .join('');
}

/* Minimal inline icon set used across dashboard activity rows */
function iconSvg(name) {
  const icons = {
    scan: '<svg viewBox="0 0 24 24" fill="none" width="18" height="18"><path d="M4 7V5a1 1 0 011-1h2M4 17v2a1 1 0 001 1h2M20 7V5a1 1 0 00-1-1h-2M20 17v2a1 1 0 01-1 1h-2M4 12h16" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    seedling: '<svg viewBox="0 0 24 24" fill="none" width="18" height="18"><path d="M12 21V12M12 12c0-4 3-7 7-7 0 4-3 7-7 7zM12 12C12 8 9 5 5 5c0 4 3 7 7 7z" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    award: '<svg viewBox="0 0 24 24" fill="none" width="18" height="18"><circle cx="12" cy="8" r="5" stroke="currentColor" stroke-width="1.8"/><path d="M8.5 12.5L7 21l5-2.5L17 21l-1.5-8.5" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    book: '<svg viewBox="0 0 24 24" fill="none" width="18" height="18"><path d="M4 5.5A2.5 2.5 0 016.5 3H20v15.5H6.5A2.5 2.5 0 004 21V5.5z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M4 18.5A2.5 2.5 0 016.5 16H20" stroke="currentColor" stroke-width="1.8"/></svg>',
  };
  return icons[name] || icons.scan;
}
