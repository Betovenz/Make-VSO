with open('web/app.js', 'r', encoding='utf-8') as f:
    content = f.read()

target = """  const useFrame = (state.template.useFrame !== false);
  const isFullBleed = !useFrame || ['slide-zoom', 'cinematic-letterbox'].includes(style.id);

  if (backdrop) {
    backdrop.innerHTML = '';
    if (activeMedia?.src || activeMedia?.previewUrl || activeMedia?.url) {
      const src = activeMedia.src || activeMedia.previewUrl || activeMedia.url;
      const isVideo = activeMedia.type === 'video' || (activeMedia.videos && !activeMedia.type);

      if (isFullBleed) {
        // Full-bleed templates (Slide Zoom Classic, Cinematic Letterbox):
        // Main media fills the background without blur
        if (isChroma) {
          const ctrl = registerChromaController(
            isVideo ?
              createChromaVideoCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' }) :
              createChromaImageCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' })
          );
          backdrop.append(ctrl.element);
        } else {
          const el = document.createElement(isVideo ? 'video' : 'img');
          el.src = src;
          el.className = 'live-canvas-media live-canvas-media-item';
          if (isVideo) {
            el.autoplay = true;
            el.loop = true;
            el.muted = true;
            el.playsInline = true;
          }
          backdrop.append(el);
          if (isVideo) el.play?.().catch(() => {});
        }
      } else {
        // Windowed / HUD / Scene templates (Cyberpunk, Podcast, Breaking News, Creator Pop, etc.):
        // Background video MUST ALWAYS BE BLURRED behind the template HUD/scene window!
        let backdropEl;
        if (isChroma) {
          const ctrl = registerChromaController(
            isVideo ?
              createChromaVideoCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' }) :
              createChromaImageCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' })
          );
          backdropEl = ctrl.element;
        } else {
          const el = document.createElement(isVideo ? 'video' : 'img');
          el.src = src;
          el.className = 'live-canvas-media live-canvas-media-item';
          if (isVideo) {
            el.autoplay = true;
            el.loop = true;
            el.muted = true;
            el.playsInline = true;
          }
          backdropEl = el;
          if (isVideo) el.play?.().catch(() => {});
        }
        backdropEl.style.filter = 'blur(18px) opacity(0.35)';
        backdropEl.style.transform = 'scale(1.12)';
        backdropEl.style.transformOrigin = 'center center';
        backdrop.append(backdropEl);
      }
    }
  }"""

replacement = """  const useFrame = (state.template.useFrame !== false);
  const isFullBleed = !useFrame || ['slide-zoom', 'cinematic-letterbox'].includes(style.id);
  screen.dataset.useFrame = useFrame ? 'true' : 'false';

  if (backdrop) {
    backdrop.innerHTML = '';
    // Only inject media into backdrop for full-bleed templates (e.g. slide-zoom, cinematic-letterbox)
    // For card-frame templates, media belongs strictly inside the card frame in overlays.
    // Putting media in backdrop for card templates caused giant background images to flash/appear during slide transitions.
    if (isFullBleed && (activeMedia?.src || activeMedia?.previewUrl || activeMedia?.url)) {
      const src = activeMedia.src || activeMedia.previewUrl || activeMedia.url;
      const isVideo = activeMedia.type === 'video' || (activeMedia.videos && !activeMedia.type);

      if (isChroma) {
        const ctrl = registerChromaController(
          isVideo ?
            createChromaVideoCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' }) :
            createChromaImageCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' })
        );
        backdrop.append(ctrl.element);
      } else {
        const el = document.createElement(isVideo ? 'video' : 'img');
        el.src = src;
        el.className = 'live-canvas-media live-canvas-media-item';
        if (isVideo) {
          el.autoplay = true;
          el.loop = true;
          el.muted = true;
          el.playsInline = true;
        }
        backdrop.append(el);
        if (isVideo) el.play?.().catch(() => {});
      }
    }
  }"""

norm_content = content.replace('\r\n', '\n')
norm_target = target.replace('\r\n', '\n')
norm_replacement = replacement.replace('\r\n', '\n')

if norm_target in norm_content:
    norm_content = norm_content.replace(norm_target, norm_replacement, 1)
    with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(norm_content.replace('\n', '\r\n'))
    print('Successfully patched web/app.js!')
else:
    print('Error: Target not found in web/app.js')
