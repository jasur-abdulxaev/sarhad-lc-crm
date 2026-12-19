// Square avatar crop (GitHub-style): pan + zoom on a canvas, upload a 512px JPEG. Server re-crops anyway.
(function () {
  const form = document.querySelector('[data-avatar-form]');
  if (!form) return;
  const input = form.querySelector('[data-avatar-input]');
  const panel = form.querySelector('[data-avatar-crop]');
  const canvas = form.querySelector('[data-avatar-canvas]');
  const zoom = form.querySelector('[data-avatar-zoom]');
  const preview = form.querySelector('[data-avatar-preview]');
  const fallback = form.querySelector('[data-avatar-preview-fallback]');
  const ctx = canvas.getContext('2d');
  const S = canvas.width;
  let img = null, scale = 1, base = 1, x = 0, y = 0, drag = null, ready = false;

  function clamp() {
    const w = img.width * base * scale, h = img.height * base * scale;
    x = Math.min(0, Math.max(S - w, x));
    y = Math.min(0, Math.max(S - h, y));
  }
  function draw() {
    ctx.clearRect(0, 0, S, S);
    ctx.drawImage(img, x, y, img.width * base * scale, img.height * base * scale);
    ctx.save();
    ctx.fillStyle = 'rgba(10,14,20,.55)';
    ctx.beginPath(); ctx.rect(0, 0, S, S); ctx.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2, true); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }
  function zoomTo(next) {
    const cx = S / 2, cy = S / 2;
    x = cx - (cx - x) * (next / scale);
    y = cy - (cy - y) * (next / scale);
    scale = next; clamp(); draw();
  }
  input.addEventListener('change', () => {
    const file = input.files && input.files[0];
    ready = false;
    if (!file || !file.type.startsWith('image/')) { panel.hidden = true; return; }
    const url = URL.createObjectURL(file);
    img = new Image();
    img.onload = () => {
      base = S / Math.min(img.width, img.height);
      scale = 1; zoom.value = 1;
      x = (S - img.width * base) / 2; y = (S - img.height * base) / 2;
      panel.hidden = false; ready = true; draw();
    };
    img.src = url;
  });
  zoom.addEventListener('input', () => img && zoomTo(parseFloat(zoom.value)));
  canvas.addEventListener('pointerdown', (e) => { if (!img) return; drag = [e.clientX, e.clientY, x, y]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const k = S / canvas.getBoundingClientRect().width;
    x = drag[2] + (e.clientX - drag[0]) * k; y = drag[3] + (e.clientY - drag[1]) * k; clamp(); draw();
  });
  canvas.addEventListener('pointerup', () => { drag = null; });
  canvas.addEventListener('wheel', (e) => {
    if (!img) return; e.preventDefault();
    const next = Math.min(4, Math.max(1, scale * (e.deltaY < 0 ? 1.08 : 1 / 1.08)));
    zoom.value = next; zoomTo(next);
  }, { passive: false });
  form.querySelector('[data-avatar-cancel]').addEventListener('click', () => { input.value = ''; panel.hidden = true; ready = false; });

  form.addEventListener('submit', (e) => {
    if (!ready || !window.DataTransfer) return;
    e.preventDefault();
    const out = document.createElement('canvas');
    out.width = out.height = 512;
    const k = 512 / S;
    out.getContext('2d').drawImage(img, x * k, y * k, img.width * base * scale * k, img.height * base * scale * k);
    out.toBlob((blob) => {
      const dt = new DataTransfer();
      dt.items.add(new File([blob], 'avatar.jpg', { type: 'image/jpeg' }));
      input.files = dt.files;
      if (preview) { preview.src = URL.createObjectURL(blob); preview.hidden = false; if (fallback) fallback.hidden = true; }
      ready = false;
      form.submit();
    }, 'image/jpeg', 0.9);
  });
})();
