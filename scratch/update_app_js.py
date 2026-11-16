import os

app_path = r'web/app.js'
with open(app_path, 'r', encoding='utf-8') as f:
    code = f.read()

target = '''function initDropClipStudio() {
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  renderDropClipTemplateGrid();
  bindDropClipEvents();
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);
}'''

replacement = '''let currentDropClipLayout = '1';

function initDropClipLayoutSystem() {
  const saved = localStorage.getItem('dropclip_layout_pref') || '1';
  setDropClipLayout(saved);

  // Switcher buttons
  $$('.dropclip-layout-btn').forEach(btn => {
    btn.onclick = () => {
      const mode = btn.dataset.layout;
      if (mode) setDropClipLayout(mode);
    };
  });

  // Layout 2 Step Tabs
  $$('.dropclip-step-tab').forEach(tab => {
    tab.onclick = () => {
      const step = tab.dataset.stepTab;
      $$('.dropclip-step-tab').forEach(t => t.classList.toggle('active', t === tab));
      const p1 = $('#dropclip-l2-tab1');
      const p2 = $('#dropclip-l2-tab2');
      const p3 = $('#dropclip-l2-tab3');
      if (p1) p1.style.display = (step === '1') ? 'flex' : 'none';
      if (p2) p2.style.display = (step === '2') ? 'flex' : 'none';
      if (p3) p3.style.display = (step === '3') ? 'flex' : 'none';
    };
  });

  // Demo sample video button
  const demoBtn = $('#btn-dropclip-demo');
  if (demoBtn) {
    demoBtn.onclick = async () => {
      try {
        demoBtn.textContent = '⏳ กำลังโหลดคลิป Demo...';
        const resp = await fetch('/demo_sample.mp4');
        const blob = await resp.blob();
        const file = new File([blob], 'demo_sample.mp4', { type: 'video/mp4' });
        handleDropClipVideo(file);
        demoBtn.textContent = '🎬 ทดลองด้วยคลิป Demo';
      } catch (err) {
        console.warn('Demo load error:', err);
        demoBtn.textContent = '🎬 ทดลองด้วยคลิป Demo';
        toast('ไม่สามารถโหลดคลิป Demo ได้');
      }
    };
  }
}

function setDropClipLayout(layoutNum) {
  currentDropClipLayout = String(layoutNum);
  localStorage.setItem('dropclip_layout_pref', currentDropClipLayout);

  const workspace = $('#dropclip-workspace');
  if (workspace) workspace.dataset.currentLayout = currentDropClipLayout;

  // Update switcher buttons
  $$('.dropclip-layout-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.layout === currentDropClipLayout);
  });

  // Toggle layout mode containers
  for (let i = 1; i <= 4; i++) {
    const el = $(`#dropclip-layout-mode-${i}`);
    if (el) el.style.display = (String(i) === currentDropClipLayout) ? '' : 'none';
  }

  // Cards elements
  const cardVideo = $('#dropclip-card-video');
  const cardConfig = $('#dropclip-card-config');
  const cardKeywords = $('#dropclip-card-keywords');
  const cardVoices = $('#dropclip-card-voices');
  const cardGenerate = $('#dropclip-card-generate');
  const cardTemplates = $('#dropclip-card-templates');
  const cardDashboard = $('#dropclip-card-dashboard');

  if (!cardVideo || !cardConfig) return;

  const player = $('#dropclip-video-player');
  const wasPlaying = (player && !player.paused);

  if (currentDropClipLayout === '1') {
    // Layout 1: Studio Center Stage (3 Columns)
    // Left: Config, Keywords, Voices
    const l1Left = $('#dropclip-l1-left');
    if (l1Left) {
      l1Left.appendChild(cardConfig);
      l1Left.appendChild(cardKeywords);
      l1Left.appendChild(cardVoices);
    }
    // Center: Video, Generate
    const l1Center = $('#dropclip-l1-center');
    if (l1Center) {
      l1Center.appendChild(cardVideo);
      l1Center.appendChild(cardGenerate);
    }
    // Right: Templates, Dashboard
    const l1Right = $('#dropclip-l1-right');
    if (l1Right) {
      l1Right.appendChild(cardTemplates);
      l1Right.appendChild(cardDashboard);
    }
  } else if (currentDropClipLayout === '2') {
    // Layout 2: Step-by-Step Tabs (2 Columns)
    // Left Stage: Video, Generate
    const l2Stage = $('#dropclip-l2-stage');
    if (l2Stage) {
      l2Stage.appendChild(cardVideo);
      l2Stage.appendChild(cardGenerate);
    }
    // Tab 1: Templates
    const l2Tab1 = $('#dropclip-l2-tab1');
    if (l2Tab1) l2Tab1.appendChild(cardTemplates);
    // Tab 2: Config, Keywords
    const l2Tab2 = $('#dropclip-l2-tab2');
    if (l2Tab2) {
      l2Tab2.appendChild(cardConfig);
      l2Tab2.appendChild(cardKeywords);
    }
    // Tab 3: Voices, Dashboard
    const l2Tab3 = $('#dropclip-l2-tab3');
    if (l2Tab3) {
      l2Tab3.appendChild(cardVoices);
      l2Tab3.appendChild(cardDashboard);
    }
  } else if (currentDropClipLayout === '3') {
    // Layout 3: Top Studio + Bottom Template Shelf
    // Top Left: Video
    const l3TopLeft = $('#dropclip-l3-top-left');
    if (l3TopLeft) l3TopLeft.appendChild(cardVideo);
    // Top Right: Config, Keywords, Voices, Generate
    const l3TopRight = $('#dropclip-l3-top-right');
    if (l3TopRight) {
      l3TopRight.appendChild(cardConfig);
      l3TopRight.appendChild(cardKeywords);
      l3TopRight.appendChild(cardVoices);
      l3TopRight.appendChild(cardGenerate);
    }
    // Shelf: Templates
    const l3Shelf = $('#dropclip-l3-shelf');
    if (l3Shelf) l3Shelf.appendChild(cardTemplates);
    // Bottom: Dashboard
    const l3Bottom = $('#dropclip-l3-bottom');
    if (l3Bottom) l3Bottom.appendChild(cardDashboard);
  } else if (currentDropClipLayout === '4') {
    // Layout 4: Compact Dock & Wide Hero
    // Left Dock: Config, Keywords, Voices, Templates, Generate
    const l4Dock = $('#dropclip-l4-dock');
    if (l4Dock) {
      l4Dock.appendChild(cardConfig);
      l4Dock.appendChild(cardKeywords);
      l4Dock.appendChild(cardVoices);
      l4Dock.appendChild(cardTemplates);
      l4Dock.appendChild(cardGenerate);
    }
    // Right Stage: Video, Dashboard
    const l4Stage = $('#dropclip-l4-stage');
    if (l4Stage) {
      l4Stage.appendChild(cardVideo);
      l4Stage.appendChild(cardDashboard);
    }
  }

  if (wasPlaying && player) {
    player.play().catch(() => {});
  }
}

function initDropClipStudio() {
  initDropClipLayoutSystem();
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  renderDropClipTemplateGrid();
  bindDropClipEvents();
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);
  window.setDropClipLayout = setDropClipLayout;
}'''

if target not in code:
    print("Error: target not found in app.js")
    exit(1)

new_code = code.replace(target, replacement, 1)
with open(app_path, 'w', encoding='utf-8') as f:
    f.write(new_code)

print("web/app.js updated successfully!")
