/* ============================================================
   AI WASTE CLASSIFIER & INTELLIGENT DISPOSAL ASSISTANT PAGE
   ============================================================ */

let selectedFile = null;
let currentResult = null;

document.addEventListener('DOMContentLoaded', () => {
  const dropZone = document.getElementById('upload-zone');
  const fileInput = document.getElementById('file-input');
  const analyzeBtn = document.getElementById('analyze-btn');

  if (!dropZone) return;

  dropZone.addEventListener('click', () => fileInput.click());
  dropZone.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') fileInput.click();
  });

  ['dragenter', 'dragover'].forEach((evt) =>
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.add('drag-over');
    })
  );
  ['dragleave', 'drop'].forEach((evt) =>
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.remove('drag-over');
    })
  );
  dropZone.addEventListener('drop', (e) => {
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });
  fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) handleFile(file);
  });

  if (analyzeBtn) {
    analyzeBtn.addEventListener('click', runAnalysis);
  }
});

function handleFile(file) {
  if (!file.type.startsWith('image/')) {
    if (typeof showToast === 'function') showToast('Please upload an image file', 'error');
    return;
  }
  selectedFile = file;
  const preview = document.getElementById('upload-preview');
  const img = document.getElementById('preview-img');
  const reader = new FileReader();
  reader.onload = (e) => {
    img.src = e.target.result;
    preview.classList.add('has-image');
    document.getElementById('analyze-btn').disabled = false;
  };
  reader.readAsDataURL(file);
}

async function runAnalysis() {
  if (!selectedFile) {
    if (typeof showToast === 'function') showToast('Upload a photo first', 'error');
    return;
  }

  const analyzeBtn = document.getElementById('analyze-btn');
  if (analyzeBtn) {
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = `
      <span class="btn-spinner"></span>
      Analyzing Waste Item…
    `;
  }

  const resultCard = document.getElementById('result-card');
  resultCard.innerHTML = `
    <div class="loading-state card-fade-in">
      <svg class="leaf-spinner" viewBox="0 0 24 24" fill="none">
        <path d="M12 21V10M12 10c0-4.4 3.6-8 8-8 0 4.4-3.6 8-8 8zM12 10C12 5.6 8.4 2 4 2c0 4.4 3.6 8 8 8z" fill="var(--color-sprout)"/>
      </svg>
      <h4>Scanning waste image with AI...</h4>
      <p class="text-sm text-muted">Identifying item material, compostability, and exact disposal instructions</p>
    </div>`;

  try {
    const result = await uploadWasteImage(selectedFile);
    currentResult = result;
    renderResult(result);
  } catch (err) {
    resultCard.innerHTML = `
      <div class="result-placeholder card-fade-in">
        <span style="font-size: 3rem">⚠️</span>
        <h4>Analysis Error</h4>
        <p class="text-sm text-muted">Could not analyze the image. Please try again.</p>
      </div>`;
  } finally {
    if (analyzeBtn) {
      analyzeBtn.disabled = false;
      analyzeBtn.innerHTML = `Analyze Image`;
    }
  }
}

function renderResult(result) {
  const resultCard = document.getElementById('result-card');
  if (!resultCard) return;

  const confidenceVal = Math.min(100, Math.max(0, Math.round(result.confidence || 80)));
  const itemLabel = result.label || result.detailedCategory || result.category || 'Unknown Item';
  const categoryName = result.category || 'General';
  const badgeIcon = result.badge_icon || getBadgeIcon(categoryName);
  const badgeColor = result.badge_color || '#3b82f6';
  const binIcon = result.disposal_icon || '🗑️';
  const binName = result.disposal_bin || 'General Waste Bin';
  const compostable = !!result.compostable;
  const decompTime = result.decomposition_time || result.estimatedCompostTime || 'Unknown';
  const envTip = result.environmental_tip || 'Proper waste disposal keeps toxic pollutants out of water and soil systems.';
  const instructions = Array.isArray(result.instructions) && result.instructions.length ? result.instructions : [result.disposalRecommendation || 'Place item into designated bin.'];
  const warnings = Array.isArray(result.avoid) && result.avoid.length ? result.avoid : ['Do not litter outdoors', 'Do not dump in water bodies'];
  const recyclingTips = Array.isArray(result.recycling_tips) ? result.recycling_tips : [];
  const ecoFact = result.eco_fact || 'Recycling conserves natural resources for future generations.';
  const factsPool = Array.isArray(result.facts_pool) && result.facts_pool.length ? result.facts_pool : [ecoFact];

  // Dynamic Disposal Mapping lookup using disposalGuide
  const dynamicGuide = typeof getDisposalGuide === 'function' ? getDisposalGuide(categoryName, itemLabel) : {};
  const disposalObj = result.disposal || {};
  const dispIcon = dynamicGuide.icon || result.badge_icon || '🌱';
  const dispWhere = dynamicGuide.where || disposalObj.where || binName;
  const dispDo = dynamicGuide.do || disposalObj.do || (instructions.length ? instructions[0] : 'Rinse and recycle after removing leftover contents.');
  const dispAvoid = dynamicGuide.avoid || disposalObj.avoid || (warnings.length ? warnings[0] : 'Do not mix with compost or burn it.');
  const dispImpact = dynamicGuide.impact || disposalObj.impact || envTip || 'Reduces landfill waste and saves natural resources.';

  resultCard.innerHTML = `
    <div class="intelligent-result-card card-fade-in">
      <!-- Top Header & Category Badge -->
      <div class="result-card-header">
        <div class="badge-and-title">
          <span class="category-badge-large" style="background-color: ${badgeColor}15; color: ${badgeColor}; border: 1px solid ${badgeColor}40">
            <span class="badge-emoji">${badgeIcon}</span>
            <span>${escapeHtml(categoryName)}</span>
          </span>
          <h3 class="detected-item-title">${escapeHtml(itemLabel)}</h3>
        </div>

        <!-- Animated Confidence Indicator -->
        <div class="confidence-indicator-box">
          <div class="confidence-ring-container">
            <svg class="confidence-circle" viewBox="0 0 36 36">
              <path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
              <path class="circle-bar" id="confidence-circle-bar" stroke-dasharray="0, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
            </svg>
            <span class="confidence-number" id="confidence-number-text">0%</span>
          </div>
          <span class="confidence-lbl">AI Confidence</span>
        </div>
      </div>

      <!-- Compostability Status Pill -->
      <div class="compostability-banner ${compostable ? 'is-compostable' : 'not-compostable'}">
        <div class="compost-status-left">
          <span class="compost-icon">${compostable ? '✅' : '❌'}</span>
          <div>
            <div class="compost-title">${compostable ? 'Compostable Material' : 'Not Compostable'}</div>
            <div class="compost-desc">${compostable ? 'This organic item can safely break down in a garden compost pile.' : 'Do not place in organic compost heaps. Use designated recycling or trash.'}</div>
          </div>
        </div>
        <span class="compost-tag-badge">${compostable ? 'Organic / Green Waste' : 'Non-Compostable'}</span>
      </div>

      <!-- NEW STRUCTURED DISPOSAL RECOMMENDATION CARD -->
      <div class="disposal-card">
        <h3>${dispIcon} Disposal Recommendation</h3>

        <div>
          🗑️ <b>Where:</b>
          <p>${escapeHtml(dispWhere)}</p>
        </div>

        <div>
          ✅ <b>Do This:</b>
          <p>${escapeHtml(dispDo)}</p>
        </div>

        <div>
          ⚠️ <b>Avoid:</b>
          <p>${escapeHtml(dispAvoid)}</p>
        </div>

        <div>
          🌍 <b>Impact:</b>
          <p>${escapeHtml(dispImpact)}</p>
        </div>
      </div>

      <!-- 2-COLUMN GRID: Instructions & Warnings -->
      <div class="guidance-grid">
        <!-- What You Should Do -->
        <div class="guidance-card do-card">
          <div class="guidance-card-title text-success">
            <span>✓</span> What You Should Do
          </div>
          <ul class="checklist do-checklist">
            ${instructions.map(item => `<li><span class="check-mark">✓</span> <span>${escapeHtml(item)}</span></li>`).join('')}
          </ul>
        </div>

        <!-- Avoid Doing This -->
        <div class="guidance-card avoid-card">
          <div class="guidance-card-title text-danger">
            <span>✗</span> Avoid Doing This
          </div>
          <ul class="checklist avoid-checklist">
            ${warnings.map(item => `<li><span class="cross-mark">✗</span> <span>${escapeHtml(item)}</span></li>`).join('')}
          </ul>
        </div>
      </div>

      <!-- METRICS GRID: Decomposition Time & Recycling Tips -->
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-icon">⏳</div>
          <div class="metric-info">
            <span class="metric-lbl">Est. Decomposition Time</span>
            <span class="metric-val">${escapeHtml(decompTime)}</span>
          </div>
        </div>

        ${recyclingTips.length ? `
        <div class="metric-card">
          <div class="metric-icon">💡</div>
          <div class="metric-info">
            <span class="metric-lbl">Recycling Tips</span>
            <span class="metric-val text-sm">${escapeHtml(recyclingTips.join(' • '))}</span>
          </div>
        </div>
        ` : ''}
      </div>

      <!-- Environmental Impact Callout -->
      <div class="impact-callout-card">
        <div class="impact-title">
          <span>🌍</span> Environmental Impact
        </div>
        <p class="impact-text">${escapeHtml(envTip)}</p>
      </div>

      <!-- Educational Eco Fact Section (Rotating) -->
      <div class="eco-fact-box">
        <div class="fact-head">
          <span>Did You Know? 💡</span>
          <button type="button" class="fact-refresh-btn" id="rotate-fact-btn" title="Cycle another eco fact">New Fact 🔄</button>
        </div>
        <p class="fact-body" id="fact-body-text">${escapeHtml(ecoFact)}</p>
      </div>

      <!-- Action Buttons -->
      <div class="result-action-bar">
        ${compostable ? `
          <button type="button" class="btn btn-primary btn-sm" id="log-compost-btn">
            🌱 Log as Compost
          </button>
        ` : ''}
        <a href="guide.html" class="btn btn-secondary btn-sm">📖 View Full Guide</a>
        <button type="button" class="btn btn-ghost btn-sm" id="share-summary-btn">📋 Copy Summary</button>
        <button type="button" class="btn btn-ghost btn-sm" id="reset-classifier-btn">🔄 Classify Next</button>
      </div>
    </div>
  `;

  // Animate confidence ring & number from 0 to value
  animateConfidence(confidenceVal);

  // Bind Fact Rotation button
  const rotateBtn = document.getElementById('rotate-fact-btn');
  if (rotateBtn) {
    let factIdx = 0;
    rotateBtn.addEventListener('click', () => {
      factIdx = (factIdx + 1) % factsPool.length;
      const factBody = document.getElementById('fact-body-text');
      if (factBody) {
        factBody.style.opacity = '0';
        setTimeout(() => {
          factBody.textContent = factsPool[factIdx];
          factBody.style.opacity = '1';
        }, 150);
      }
    });
  }

  // Bind Log Compost button
  const logBtn = document.getElementById('log-compost-btn');
  if (logBtn) {
    logBtn.addEventListener('click', async () => {
      logBtn.disabled = true;
      logBtn.innerHTML = `Logging...`;
      try {
        if (typeof addCompostEntry === 'function') {
          await addCompostEntry({ description: itemLabel, quantity: '0.3 kg', date: new Date().toISOString().slice(0, 10) });
        }
        if (typeof showToast === 'function') showToast('Logged to your Compost Tracker (+15 points!)', 'success');
        logBtn.innerHTML = `✓ Logged to Compost`;
        logBtn.classList.remove('btn-primary');
        logBtn.classList.add('btn-secondary');
      } catch (err) {
        logBtn.disabled = false;
        logBtn.innerHTML = `🌱 Log as Compost`;
      }
    });
  }

  // Bind Share Summary button
  const shareBtn = document.getElementById('share-summary-btn');
  if (shareBtn) {
    shareBtn.addEventListener('click', () => {
      const summaryText = `EcoSort Waste Classification:\nItem: ${itemLabel}\nCategory: ${categoryName}\nDisposal: ${binName}\nCompostable: ${compostable ? 'Yes' : 'No'}\nDecomposition: ${decompTime}`;
      navigator.clipboard.writeText(summaryText).then(() => {
        if (typeof showToast === 'function') showToast('Summary copied to clipboard!', 'success');
      }).catch(() => {
        if (typeof showToast === 'function') showToast('Summary ready: ' + itemLabel, 'info');
      });
    });
  }

  // Bind Reset button
  const resetBtn = document.getElementById('reset-classifier-btn');
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      selectedFile = null;
      const preview = document.getElementById('upload-preview');
      const analyzeBtn = document.getElementById('analyze-btn');
      const fileInput = document.getElementById('file-input');

      if (preview) preview.classList.remove('has-image');
      if (analyzeBtn) analyzeBtn.disabled = true;
      if (fileInput) fileInput.value = '';

      resultCard.innerHTML = `
        <div class="result-placeholder card-fade-in">
          <svg viewBox="0 0 24 24" fill="none"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="1.6"/><path d="M20 20l-3.5-3.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
          <h4>No image analyzed yet</h4>
          <p class="text-sm">Your result — category, confidence, and disposal guidance — will appear here.</p>
        </div>`;
    });
  }
}

function animateConfidence(targetVal) {
  const circleBar = document.getElementById('confidence-circle-bar');
  const numberText = document.getElementById('confidence-number-text');
  if (!circleBar || !numberText) return;

  let current = 0;
  const duration = 800; // ms
  const startTime = performance.now();

  function step(timestamp) {
    const elapsed = timestamp - startTime;
    const progress = Math.min(1, elapsed / duration);
    current = Math.round(progress * targetVal);

    circleBar.setAttribute('stroke-dasharray', `${current}, 100`);
    numberText.textContent = `${current}%`;

    if (progress < 1) {
      requestAnimationFrame(step);
    }
  }
  requestAnimationFrame(step);
}

function getBadgeIcon(category) {
  const cat = String(category).toLowerCase();
  if (cat.includes('plastic')) return '🧴';
  if (cat.includes('organic') || cat.includes('compost')) return '🌱';
  if (cat.includes('paper')) return '📄';
  if (cat.includes('glass')) return '🍾';
  if (cat.includes('metal')) return '🥫';
  if (cat.includes('battery')) return '🔋';
  if (cat.includes('electronic') || cat.includes('e-waste')) return '💻';
  if (cat.includes('hazardous')) return '⚠';
  if (cat.includes('textile')) return '🧵';
  return '♻';
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
