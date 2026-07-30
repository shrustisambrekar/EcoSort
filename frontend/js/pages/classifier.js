/* ============================================================
   AI WASTE CLASSIFIER PAGE
   ============================================================ */

let selectedFile = null;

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

  analyzeBtn.addEventListener('click', runAnalysis);
}, { once: false });

function handleFile(file) {
  if (!file.type.startsWith('image/')) {
    showToast('Please upload an image file', 'error');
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
    showToast('Upload a photo first', 'error');
    return;
  }
  const resultCard = document.getElementById('result-card');
  resultCard.innerHTML = `
    <div class="loading-state">
      <svg class="leaf-spinner" viewBox="0 0 24 24" fill="none"><path d="M12 21V10M12 10c0-4.4 3.6-8 8-8 0 4.4-3.6 8-8 8zM12 10C12 5.6 8.4 2 4 2c0 4.4 3.6 8 8 8z" fill="var(--color-sprout)"/></svg>
      <span>Analyzing image…</span>
    </div>`;

  const result = await uploadWasteImage(selectedFile);
  renderResult(result);
}

function renderResult(result) {
  const resultCard = document.getElementById('result-card');
  const chipClass = `chip-${result.type}`;
  resultCard.innerHTML = `
    <div class="result-head">
      <div>
        <span class="chip ${chipClass}">${escapeHtml(result.category)}</span>
        <h3 style="margin-top:0.6rem">${escapeHtml(result.category)} detected</h3>
      </div>
      <div class="confidence-ring">
        <span class="ring-value">${result.confidence}%</span>
        <span class="text-sm text-muted">confidence</span>
      </div>
    </div>
    <p class="text-muted">${escapeHtml(result.description)}</p>
    <div class="result-row"><span class="text-muted">Compostable</span><strong>${result.compostable ? 'Yes' : 'No'}</strong></div>
    <div class="result-row"><span class="text-muted">Disposal recommendation</span></div>
    <p class="text-sm">${escapeHtml(result.disposalRecommendation)}</p>
    <div class="flex gap-3" style="margin-top:1.25rem">
      <a href="guide.html" class="btn btn-secondary btn-sm">View Full Guidance</a>
      ${result.compostable ? '<button class="btn btn-primary btn-sm" id="log-compost-btn">Log as Compost</button>' : ''}
    </div>
  `;
  const logBtn = document.getElementById('log-compost-btn');
  if (logBtn) {
    logBtn.addEventListener('click', async () => {
      await addCompostEntry({ description: result.category, quantity: '0.3 kg', date: new Date().toISOString().slice(0, 10) });
      showToast('Logged to your Compost Tracker', 'success');
    });
  }
}
