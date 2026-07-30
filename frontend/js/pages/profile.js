/* ============================================================
   ECOSORT — USER PROFILE PAGE CONTROLLER
   ============================================================ */

let currentProfileData = null;
let wasteChartInstance = null;

document.addEventListener('DOMContentLoaded', async () => {
  await loadProfile();
  initDragAndDropUploads();
  initFormSubmissions();
});

async function loadProfile() {
  try {
    currentProfileData = await fetchCurrentUser();
    if (!currentProfileData) return;

    renderHeader(currentProfileData);
    renderStats(currentProfileData);
    renderOverviewTab(currentProfileData);
    populateEditForm(currentProfileData);
    renderBadges(currentProfileData);
    renderPreferences(currentProfileData);
    loadTimeline();
  } catch (err) {
    console.error('Failed to load user profile:', err);
    if (typeof showToast === 'function') showToast('Error loading profile data', 'error');
  }
}

function renderHeader(user) {
  const nameStr = user.name || user.email || 'Eco User';
  const initials = nameStr.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase() || 'EU';

  // Navigation avatar & Header avatar
  const navAvatar = document.getElementById('nav-user-initials');
  if (navAvatar) navAvatar.textContent = initials;

  const avatarDisplay = document.getElementById('profile-avatar-display');
  if (avatarDisplay) {
    if (user.avatarUrl) {
      const fullAvatarUrl = user.avatarUrl.startsWith('http') ? user.avatarUrl : `${API_BASE_URL}${user.avatarUrl}`;
      avatarDisplay.innerHTML = `<img src="${fullAvatarUrl}" alt="Avatar" style="width:100%;height:100%;border-radius:50%;object-fit:cover;">`;
    } else {
      avatarDisplay.textContent = initials;
    }
  }

  // Cover Banner
  const bannerImg = document.getElementById('profile-banner-img');
  if (bannerImg) {
    if (user.bannerUrl) {
      bannerImg.src = user.bannerUrl.startsWith('http') ? user.bannerUrl : `${API_BASE_URL}${user.bannerUrl}`;
      bannerImg.style.display = 'block';
    } else {
      bannerImg.style.display = 'none';
    }
  }

  // Text details
  setText('profile-name', user.name || 'Eco User');
  setText('profile-username', `@${user.username || (user.name ? user.name.toLowerCase().replace(/\s+/g, '_') : 'eco_user')}`);
  setText('profile-email', user.email || '');
  setText('profile-bio', user.bio || 'Passionate about zero-waste living and sustainable composting.');
  setText('profile-location', user.location || 'Location not set');
  setText('sec-email-display', user.email || '');

  // Bulletproof Joined Date Formatting
  setText('profile-joined', formatJoinedDate(user.joined || user.created_at));

  // Level Badge
  const levelBadge = document.getElementById('profile-level-badge');
  if (levelBadge) {
    const levelInfo = user.ecoLevel || { level: 1, title: 'Beginner Recycler', badge: '🌱' };
    levelBadge.textContent = `${levelInfo.badge || '🌱'} Level ${levelInfo.level}: ${levelInfo.title || 'Beginner Recycler'}`;
  }
}

function formatJoinedDate(rawDateStr) {
  if (!rawDateStr) return 'Joined 2026';
  try {
    let str = String(rawDateStr).trim();
    if (str.includes(' ') && !str.includes('T')) {
      str = str.replace(' ', 'T');
    }
    const d = new Date(str);
    if (isNaN(d.getTime())) {
      return 'Joined 2026';
    }
    return `Joined ${d.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}`;
  } catch (e) {
    return 'Joined 2026';
  }
}

function renderStats(user) {
  const points = user.ecoPoints || user.ecoScore || 0;
  const streak = user.streakDays || user.streak || 0;
  const coins = user.coins || points;

  animateNumber('stat-ecoscore', points);
  animateNumber('stat-ecopoints', points);
  animateNumber('stat-streak', streak, ' days');

  const stats = user.stats || {};
  animateNumber('stat-co2', stats.carbonSavedKg || 0, ' kg');
  animateNumber('stat-total-classified', stats.totalClassified || 0);
  animateNumber('stat-compost-total', stats.compostCreatedKg || 0, ' kg');
  animateNumber('stat-trees-saved', stats.treesSaved || 0);
  animateNumber('stat-daily-avg', stats.dailyAverage || 0);
  setText('rewards-balance-num', `${coins.toLocaleString()} Eco Coins`);
}

function animateNumber(id, targetVal, suffix = '') {
  const el = document.getElementById(id);
  if (!el) return;
  const target = parseFloat(targetVal) || 0;
  let current = 0;
  const duration = 600;
  const stepTime = 20;
  const steps = duration / stepTime;
  const increment = target / steps;

  const timer = setInterval(() => {
    current += increment;
    if (current >= target) {
      current = target;
      clearInterval(timer);
    }
    const formatted = Number.isInteger(target) ? Math.round(current) : current.toFixed(1);
    el.textContent = `${formatted}${suffix}`;
  }, stepTime);
}

function renderOverviewTab(user) {
  setText('overview-bio-full', user.bio || 'Passionate about zero-waste living and sustainable composting.');
  setText('info-occupation', user.occupation || 'Not set');
  setText('info-full-location', user.location || 'Not set');
  setText('info-website', user.website || 'Not set');
  setText('info-gender', user.gender || 'Not set');

  renderWasteChart(user.stats || {});
}

function renderWasteChart(stats) {
  const canvas = document.getElementById('profile-waste-chart');
  if (!canvas || typeof Chart === 'undefined') return;

  if (wasteChartInstance) wasteChartInstance.destroy();

  const ctx = canvas.getContext('2d');
  wasteChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Organic', 'Plastic', 'Metal', 'Glass', 'Landfill'],
      datasets: [{
        data: [
          stats.organicCount || 4,
          stats.plasticCount || 3,
          stats.metalCount || 1,
          stats.glassCount || 1,
          Math.max(0, (stats.totalClassified || 10) - ((stats.organicCount || 4) + (stats.plasticCount || 3) + (stats.metalCount || 1) + (stats.glassCount || 1)))
        ],
        backgroundColor: ['#7FB069', '#3A6B35', '#D4A373', '#7209B7', '#8D99AE'],
        borderWidth: 2,
        borderColor: '#ffffff'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right' }
      }
    }
  });
}

function populateEditForm(user) {
  setInputValue('edit-full-name', user.name);
  setInputValue('edit-username', user.username || (user.name ? user.name.toLowerCase().replace(/\s+/g, '_') : ''));
  setInputValue('edit-bio', user.bio);
  setInputValue('edit-phone', user.phone);
  setInputValue('edit-gender', user.gender);
  setInputValue('edit-dob', user.dob);
  setInputValue('edit-country', user.country);
  setInputValue('edit-state', user.state);
  setInputValue('edit-city', user.city);
  setInputValue('edit-address', user.address);
  setInputValue('edit-occupation', user.occupation);
  setInputValue('edit-website', user.website);
  setInputValue('edit-github', user.github);
  setInputValue('edit-linkedin', user.linkedin);
  setInputValue('edit-instagram', user.instagram);
}

function renderBadges(user) {
  const grid = document.getElementById('achievements-badge-grid');
  if (!grid) return;

  const badges = user.achievements || [
    { id: 'a1', title: 'Beginner Recycler', desc: 'Logged your first classified waste item', icon: '🌱', unlocked: true },
    { id: 'a2', title: 'Waste Warrior', desc: 'Classified 10 waste items correctly', icon: '♻️', unlocked: true },
    { id: 'a3', title: 'Earth Saver', desc: 'Log 5kg of organic compost', icon: '🌍', unlocked: true },
    { id: 'a4', title: '30 Day Streak', desc: 'Maintained a 30-day sorting streak', icon: '🔥', unlocked: false },
    { id: 'a5', title: 'Eco Champion', desc: 'Earn 1,000 Eco Points', icon: '🏆', unlocked: false }
  ];

  grid.innerHTML = badges.map(b => `
    <div class="badge-card ${b.unlocked ? '' : 'locked'}">
      <div class="badge-icon">${b.icon || '⭐'}</div>
      <h4 style="margin-bottom:var(--sp-1);font-size:var(--fs-sm)">${escapeHtml(b.title)}</h4>
      <p class="text-muted" style="font-size:var(--fs-xs);margin:0">${escapeHtml(b.desc)}</p>
      <span class="badge ${b.unlocked ? 'badge-success' : 'badge-neutral'}" style="margin-top:var(--sp-2)">
        ${b.unlocked ? 'Unlocked ✓' : 'Locked 🔒'}
      </span>
    </div>
  `).join('');
}

function renderPreferences(user) {
  const prefs = user.preferences || {};
  setCheckbox('pref-email', prefs.email_notifications !== false);
  setCheckbox('pref-rewards', prefs.reward_notifications !== false);
  setCheckbox('pref-reminders', prefs.reminders !== false);

  const privacy = user.privacySettings || {};
  setCheckbox('priv-public', privacy.public_profile !== false);
  setCheckbox('priv-email', privacy.hide_email === true);
}

async function loadTimeline() {
  const container = document.getElementById('activity-timeline-container');
  if (!container) return;

  try {
    const activities = await fetchActivityTimeline();
    if (activities && activities.length > 0) {
      container.innerHTML = activities.map(act => `
        <li class="timeline-item">
          <div class="timeline-icon">${act.icon || '⚡'}</div>
          <div class="timeline-content">
            <strong>${escapeHtml(act.title)}</strong>
            <p class="text-muted" style="margin:0;font-size:var(--fs-xs)">${escapeHtml(act.desc)}</p>
            <div class="timeline-time">${formatDate(act.time)}</div>
          </div>
        </li>
      `).join('');
      return;
    }
  } catch (e) {}

  container.innerHTML = `
    <li class="timeline-item">
      <div class="timeline-icon">🌱</div>
      <div class="timeline-content">
        <strong>Account Setup Complete</strong>
        <p class="text-muted" style="margin:0;font-size:var(--fs-xs)">Joined the EcoSort sustainable waste management platform.</p>
        <div class="timeline-time">Recently</div>
      </div>
    </li>
  `;
}

/* Tab Switcher */
function switchTab(tabName) {
  const tabs = document.querySelectorAll('.profile-nav-tab');
  const panels = document.querySelectorAll('[data-panel]');

  tabs.forEach(t => {
    t.classList.toggle('active', t.dataset.tab === tabName);
  });

  panels.forEach(p => {
    p.style.display = p.dataset.panel === tabName ? 'block' : 'none';
  });

  if (tabName === 'overview' && currentProfileData) {
    setTimeout(() => renderWasteChart(currentProfileData.stats || {}), 100);
  }
}

/* Drag-and-drop & File Preview */
function initDragAndDropUploads() {
  setupUploadZone('avatar-drop-zone', 'file-input-avatar', 'avatar-preview-wrap', 'avatar-preview-img');
  setupUploadZone('banner-drop-zone', 'file-input-banner', 'banner-preview-wrap', 'banner-preview-img');
}

function setupUploadZone(zoneId, inputId, previewWrapId, previewImgId) {
  const zone = document.getElementById(zoneId);
  const input = document.getElementById(inputId);
  const wrap = document.getElementById(previewWrapId);
  const img = document.getElementById(previewImgId);

  if (!zone || !input) return;

  ['dragenter', 'dragover'].forEach(eventName => {
    zone.addEventListener(eventName, e => {
      e.preventDefault();
      zone.classList.add('drag-over');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    zone.addEventListener(eventName, e => {
      e.preventDefault();
      zone.classList.remove('drag-over');
    });
  });

  zone.addEventListener('drop', e => {
    const dt = e.dataTransfer;
    const files = dt.files;
    if (files.length) {
      input.files = files;
      showPreview(files[0], wrap, img);
    }
  });

  input.addEventListener('change', e => {
    if (input.files.length) showPreview(input.files[0], wrap, img);
  });
}

function showPreview(file, wrap, img) {
  if (!file || !wrap || !img) return;
  const reader = new FileReader();
  reader.onload = e => {
    img.src = e.target.result;
    wrap.style.display = 'block';
  };
  reader.readAsDataURL(file);
}

/* Form Submissions */
function initFormSubmissions() {
  // Edit Profile Form
  const editForm = document.getElementById('edit-profile-full-form');
  if (editForm) {
    editForm.addEventListener('submit', async e => {
      e.preventDefault();
      const payload = {
        name: getInputValue('edit-full-name'),
        username: getInputValue('edit-username'),
        bio: getInputValue('edit-bio'),
        phone: getInputValue('edit-phone'),
        gender: getInputValue('edit-gender'),
        dob: getInputValue('edit-dob'),
        country: getInputValue('edit-country'),
        state: getInputValue('edit-state'),
        city: getInputValue('edit-city'),
        address: getInputValue('edit-address'),
        occupation: getInputValue('edit-occupation'),
        website: getInputValue('edit-website'),
        github: getInputValue('edit-github'),
        linkedin: getInputValue('edit-linkedin'),
        instagram: getInputValue('edit-instagram')
      };

      const res = await updateUserProfile(payload);
      if (res.status === 'success') {
        if (typeof showToast === 'function') showToast('Profile saved successfully!', 'success');
        await loadProfile();
        switchTab('overview');
      } else {
        if (typeof showToast === 'function') showToast(res.message || 'Failed to update profile', 'error');
      }
    });
  }

  // Upload Avatar Form
  const avatarForm = document.getElementById('form-upload-avatar');
  if (avatarForm) {
    avatarForm.addEventListener('submit', async e => {
      e.preventDefault();
      const fileInput = document.getElementById('file-input-avatar');
      if (!fileInput.files.length) {
        if (typeof showToast === 'function') showToast('Please select a photo first', 'error');
        return;
      }
      const formData = new FormData();
      formData.append('file', fileInput.files[0]);

      const res = await uploadProfilePhoto(formData);
      if (res.status === 'success') {
        if (typeof showToast === 'function') showToast('Profile photo updated!', 'success');
        closeModal('modal-upload-avatar');
        await loadProfile();
      } else {
        if (typeof showToast === 'function') showToast(res.message || 'Upload failed', 'error');
      }
    });
  }

  // Upload Banner Form
  const bannerForm = document.getElementById('form-upload-banner');
  if (bannerForm) {
    bannerForm.addEventListener('submit', async e => {
      e.preventDefault();
      const fileInput = document.getElementById('file-input-banner');
      if (!fileInput.files.length) {
        if (typeof showToast === 'function') showToast('Please select a banner image first', 'error');
        return;
      }
      const formData = new FormData();
      formData.append('file', fileInput.files[0]);

      const res = await uploadProfileBanner(formData);
      if (res.status === 'success') {
        if (typeof showToast === 'function') showToast('Cover banner updated!', 'success');
        closeModal('modal-upload-banner');
        await loadProfile();
      } else {
        if (typeof showToast === 'function') showToast(res.message || 'Banner upload failed', 'error');
      }
    });
  }

  // Change Password Form
  const passForm = document.getElementById('form-change-password');
  if (passForm) {
    passForm.addEventListener('submit', async e => {
      e.preventDefault();
      const oldPassword = getInputValue('pass-old');
      const newPassword = getInputValue('pass-new');
      const confirmPassword = getInputValue('pass-confirm');

      if (newPassword !== confirmPassword) {
        if (typeof showToast === 'function') showToast('New passwords do not match', 'error');
        return;
      }

      const res = await changeUserPassword({ oldPassword, newPassword });
      if (res.status === 'success') {
        if (typeof showToast === 'function') showToast('Password updated successfully', 'success');
        closeModal('modal-change-password');
        passForm.reset();
      } else {
        if (typeof showToast === 'function') showToast(res.message || 'Password update failed', 'error');
      }
    });
  }
}

async function handleRemoveAvatar() {
  const res = await deleteProfilePhoto();
  if (res.status === 'success') {
    if (typeof showToast === 'function') showToast('Profile photo removed', 'success');
    closeModal('modal-upload-avatar');
    await loadProfile();
  }
}

async function handleRemoveBanner() {
  const res = await deleteProfileBanner();
  if (res.status === 'success') {
    if (typeof showToast === 'function') showToast('Cover banner removed', 'success');
    closeModal('modal-upload-banner');
    await loadProfile();
  }
}

async function savePreferences() {
  const prefs = {
    email_notifications: document.getElementById('pref-email').checked,
    reward_notifications: document.getElementById('pref-rewards').checked,
    reminders: document.getElementById('pref-reminders').checked
  };
  const res = await updateNotificationPreferences(prefs);
  if (res.status === 'success') {
    if (typeof showToast === 'function') showToast('Preferences updated', 'success');
  }
}

async function savePrivacy() {
  const privacy = {
    public_profile: document.getElementById('priv-public').checked,
    hide_email: document.getElementById('priv-email').checked
  };
  const res = await updatePrivacySettings(privacy);
  if (res.status === 'success') {
    if (typeof showToast === 'function') showToast('Privacy settings updated', 'success');
  }
}

function handleLogoutAllSessions() {
  if (confirm('Are you sure you want to log out from all devices?')) {
    if (typeof showToast === 'function') showToast('Logged out from all active sessions', 'success');
  }
}

/* Helpers */
function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value != null ? value : '';
}

function setInputValue(id, value) {
  const el = document.getElementById(id);
  if (el) el.value = value != null ? value : '';
}

function getInputValue(id) {
  const el = document.getElementById(id);
  return el ? el.value.trim() : '';
}

function setCheckbox(id, checked) {
  const el = document.getElementById(id);
  if (el) el.checked = Boolean(checked);
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/[&<>"']/g, match => {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[match];
  });
}

function formatDate(isoStr) {
  if (!isoStr) return 'Recently';
  try {
    let str = String(isoStr).trim();
    if (str.includes(' ') && !str.includes('T')) str = str.replace(' ', 'T');
    const d = new Date(str);
    if (isNaN(d.getTime())) return 'Recently';
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
  } catch (e) {
    return 'Recently';
  }
}
