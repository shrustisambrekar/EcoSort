/* ============================================================
   REWARDS & ACHIEVEMENTS PAGE
   ============================================================ */

document.addEventListener('DOMContentLoaded', async () => {
  const { rewards, leaderboard } = await fetchRewards();
  renderPointsBanner(rewards);
  renderBadges(rewards.badges);
  renderLeaderboard(leaderboard);
});

function renderPointsBanner(rewards) {
  document.getElementById('points-total').textContent = rewards.points.toLocaleString();
  const pct = Math.round((rewards.points / rewards.nextRewardAt) * 100);
  document.getElementById('points-progress-fill').style.width = `${pct}%`;
  document.getElementById('points-next-label').textContent = `${rewards.nextRewardAt - rewards.points} points to next milestone`;
}

const badgeIcons = {
  flame: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 2s-5 5.5-5 10a5 5 0 0010 0c0-1.5-.7-2.7-1.3-3.6.2 1.5-.6 2.4-1.2 2.1-.8-.4-.3-1.8-.3-1.8S12 10 12 2z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  leaf: '<svg viewBox="0 0 24 24" fill="none"><path d="M5 19c8 1 14-5 14-14C10 5 5 11 5 19z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  seedling: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 21V12M12 12c0-4 3-7 7-7 0 4-3 7-7 7zM12 12C12 8 9 5 5 5c0 4 3 7 7 7z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  book: '<svg viewBox="0 0 24 24" fill="none"><path d="M4 5.5A2.5 2.5 0 016.5 3H20v15.5H6.5A2.5 2.5 0 004 21V5.5z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  star: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 3l2.6 5.6 6.1.6-4.6 4.1 1.3 6-5.4-3.2-5.4 3.2 1.3-6-4.6-4.1 6.1-.6L12 3z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
};

function renderBadges(badges) {
  const grid = document.getElementById('badge-grid');
  if (!grid) return;
  grid.innerHTML = badges
    .map(
      (b) => `
      <div class="badge-card ${b.earned ? '' : 'locked'}">
        <div class="badge-icon">${badgeIcons[b.icon] || badgeIcons.star}</div>
        <h4>${escapeHtml(b.name)}</h4>
        <p class="text-sm text-muted">${b.earned ? 'Unlocked' : 'Locked'}</p>
      </div>`
    )
    .join('');
}

function renderLeaderboard(rows) {
  const list = document.getElementById('leaderboard-list');
  if (!list) return;
  list.innerHTML = rows
    .map(
      (r) => `
      <div class="leaderboard-row ${r.me ? 'me' : ''}">
        <span class="leaderboard-rank">#${r.rank}</span>
        <span class="avatar" style="width:34px;height:34px;font-size:0.8rem">${escapeHtml(r.name.split(' ').map((n) => n[0]).join(''))}</span>
        <span style="flex:1">${escapeHtml(r.name)}${r.me ? ' <span class=\"text-sm text-muted\">(you)</span>' : ''}</span>
        <span class="mono">${r.points.toLocaleString()} pts</span>
      </div>`
    )
    .join('');
}
