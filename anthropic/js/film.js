(() => {
  const FPS = 25, LAST = 1799, W = 1920, H = 1080;
  const cv = document.getElementById("film"), c = cv.getContext("2d");
  const mk = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  const imgs = {};
  const loads = [];
  const load = (n, ext = "jpg") => { const im = new Image(); im.src = `assets/still/${n}.${ext}`; imgs[n] = im; loads.push(im.decode()); };
  ["paperA", "paperB", "space", ...MONTAGE.names].forEach((n) => load(n));
  ["grain-up", "grain-down"].forEach((n) => load(n, "png"));
  const ready = Promise.all(loads);
  const bytes = (s) => Uint8Array.from(atob(s), (x) => x.charCodeAt(0));

  // A traced shape is a stack of nested outlines, each one a coverage step.
  const cache = new Map();
  const P2 = (d) => { let p = cache.get(d); if (!p) { if (cache.size > 400) cache.clear(); cache.set(d, (p = new Path2D(d))); } return p; };
  function shape(g, t, fill, unit = 1 / 12, alpha = 1) {
    const [x, y, peak, paths] = t, steps = paths.length;
    let prev = 0;
    g.save();
    g.translate(x, y);
    g.scale(unit, -unit);
    g.fillStyle = fill;
    paths.forEach((d, i) => {
      const a = Math.min(1, ((i + 1) / steps) * peak * alpha);
      g.globalAlpha = prev >= 1 ? 0 : (a - prev) / (1 - prev);
      prev = a;
      if (d) g.fill(P2(d));
    });
    g.restore();
  }
  const held = (table, n) => { while (table[n] === null) n--; return table[n]; };

  // Coarse light map: a tiny RGB grid of signed offsets, stretched over the frame.
  function light(g, code, w = 48, h = 27) {
    const raw = bytes(code), lo = mk(w, h), lg = lo.getContext("2d");
    for (const [sign, op] of [[-1, "difference"], [1, "lighter"]]) {
      const id = lg.createImageData(w, h);
      for (let i = 0, j = 0; i < raw.length; i += 3, j += 4) { for (let k = 0; k < 3; k++) id.data[j + k] = Math.max(0, sign * (raw[i + k] - 32)); id.data[j + 3] = 255; }
      lg.putImageData(id, 0, 0);
      g.globalCompositeOperation = op;
      g.drawImage(lo, 0, 0, W, H);
    }
    g.globalCompositeOperation = "source-over";
  }

  // Film grain as signed noise: one tile adds light, the other removes it. `sigma` is in 8-bit levels.
  function grain(g, n, sigma) {
    if (!sigma) return;
    const ox = (n * 397) % 512, oy = (n * 211) % 512;
    g.save();
    g.globalAlpha = sigma / 8;
    for (const [name, op] of [["grain-up", "lighter"], ["grain-down", "difference"]]) {
      g.globalCompositeOperation = op;
      for (let y = -oy; y < H; y += 512) for (let x = -ox; x < W; x += 512) g.drawImage(imgs[name], x, y);
    }
    g.restore();
  }
  const PAPER_GRAIN = [[45, 1.9], [72, 0.9], [98, 0.4], [124, 0.2], [1677, 0], [1800, 2]];

  function paper(g, n) {
    const m = INK.mix[n] || INK.mix[1518];
    g.globalAlpha = 1;
    g.drawImage(imgs.paperA, 0, 0);
    if (m[0] > 0.01) { g.globalAlpha = Math.min(1, m[0]); g.drawImage(imgs.paperB, 0, 0); }
    g.globalAlpha = 1;
    if (INK.light[n]) light(g, INK.light[n]);
    grain(g, n, PAPER_GRAIN.find(([end]) => n < end)[1]);
    const w = WIN[n];
    if (w) { g.globalCompositeOperation = "destination-out"; shape(g, w, "#000"); g.globalCompositeOperation = "source-over"; }
    const t = held(INK.ink, Math.max(n, n > 1000 ? 1518 : 0));
    if (t) shape(g, t, n > 1000 && n < 1677 ? INK.dark : INK.logo);
  }

  // LED wall: hex lattice of red, green and blue blobs. Each colour has its own scale and barrel bend, like the lens.
  const led = new ImageData(W, H);
  function ledScene(g, n) {
    const f = LED.f[n], px = led.data, buf = new Float32Array(W * H), R = 17;
    for (let ch = 0; ch < 3; ch++) {
      const amp = bytes(f.a[ch]), [da, k1, k2, bx, by, soft, ox, oy] = LED.p[ch];
      const a = (19.7267 + 0.0333 * (n - 206)) * LED.rat[ch] * (1 + da);
      buf.fill(f.b[ch]);
      let q = 0;
      for (let j = -LED.nj; j <= LED.nj; j++) for (let i = -LED.ni; i <= LED.ni; i++, q++) {
        const v = amp[q] * 2;
        if (!v) continue;
        const u = a * (i + (j & 1 ? 0.5 : 0)), w = a * 0.8655 * j, r2 = (u * u + w * w) / 921600;
        const bend = 1 + k1 * r2 + k2 * r2 * r2, blur = 1 + Math.max(soft, 0) * r2 * r2, sx = bx * blur, sy = by * blur;
        const x = 960 + ox + u * bend, y = 540 + oy + w * bend, x0 = Math.floor(x), y0 = Math.floor(y);
        for (let Y = Math.max(0, y0 - R); Y <= Math.min(H - 1, y0 + R); Y++) {
          const wy = v * Math.exp(-0.5 * ((Y + 0.5 - y) / sy) ** 2);
          if (wy < 0.2) continue;
          for (let X = Math.max(0, x0 - R); X <= Math.min(W - 1, x0 + R); X++) buf[Y * W + X] += wy * Math.exp(-0.5 * ((X + 0.5 - x) / sx) ** 2);
        }
      }
      for (let i = 0; i < buf.length; i++) px[i * 4 + 2 - ch] = buf[i];
    }
    for (let i = 3; i < px.length; i += 4) px[i] = 255;
    g.putImageData(led, 0, 0);
    light(g, f.l, 96, 54);
    grain(g, n, 2.5);
  }

  function pixelScene(g, n) {
    const s = PIXEL.scene[n], rgb = (v) => `rgb(${v})`;
    g.fillStyle = rgb(s.bg);
    g.fillRect(0, 0, W, H);
    for (const [x, y, r, gr, b] of s.dots) { g.fillStyle = `rgb(${r},${gr},${b})`; g.beginPath(); g.arc(x, y, 5.05, 0, 7); g.fill(); }
    for (const [x, y, col, d] of s.shapes) { g.save(); g.translate(x, y); g.scale(1 / 12, -1 / 12); g.fillStyle = g.strokeStyle = rgb(col); g.lineWidth = 5; const p = P2(d); g.fill(p); g.stroke(p); g.restore(); }
    PIXEL.text[n].forEach((t) => shape(g, t, "#fff"));
    grain(g, n, 0.4);
  }

  function still(g, name, m, alpha = 1) {
    g.save();
    g.globalAlpha = alpha;
    g.imageSmoothingQuality = "high";
    g.setTransform(...m);
    g.drawImage(imgs[name], 0, 0);
    g.restore();
  }
  function spaceScene(g, n) {
    still(g, "space", SPACE.m[n]);
    light(g, SPACE.f[n]);
    grain(g, n, 1.2);
  }

  function montage(g, n) {
    const shot = MONTAGE.f[n];
    if (!shot) return;
    const [layers, glow] = shot;
    g.fillStyle = "#000";
    g.fillRect(0, 0, W, H);
    g.globalCompositeOperation = "lighter";
    for (const [i, m, a] of layers) { still(g, MONTAGE.names[i], m, a); }
    g.globalCompositeOperation = "source-over";
    if (glow) light(g, glow);
    grain(g, n, layers.reduce((v, [i, , a]) => v + MONTAGE.grain[i] * a, 0));
  }
  function labels(g, n) {
    for (const l of LABELS) {
      const o = l.op[n];
      if (!o || o < 0.03) continue;
      const s = 1 + l.sl * (n - l.mid);
      g.save();
      g.translate(958.95, 540);
      g.scale(s, s);
      g.translate(420 - 958.95, 500 - 540);
      g.scale(1 / 3, 1 / 3);
      shape(g, l.t, "#fff", 1 / 12, o);
      g.restore();
    }
  }

  const sheet = mk(W, H), sg = sheet.getContext("2d");
  // The last dissolve mixes in linear light, so it runs per pixel instead of through globalAlpha.
  const FADE = { 1511: 0.018, 1512: 0.142, 1513: 0.323, 1514: 0.526, 1515: 0.718, 1516: 0.884, 1517: 0.985 };
  const LIN = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2);
  const ENC = Uint8Array.from({ length: 4097 }, (_, i) => Math.round(255 * (i / 4096) ** (1 / 2.2)));
  function fadeToPaper(g, n) {
    sg.reset();
    paper(sg, n);
    const from = g.getImageData(0, 0, W, H), to = sg.getImageData(0, 0, W, H).data, d = from.data, k = FADE[n];
    for (let i = 0; i < d.length; i++) if ((i & 3) < 3) d[i] = ENC[((1 - k) * LIN[d[i]] + k * LIN[to[i]]) * 4096 | 0];
    g.putImageData(from, 0, 0);
  }

  function drawFrame(n) {
    c.reset();
    if (n <= 123 || n >= 1518) return paper(c, n);
    if (n >= 202 && n <= 223) ledScene(c, n);
    if (n >= 624 && n <= 661) return pixelScene(c, n);
    if (n >= 934 && n <= 1016) return spaceScene(c, n);
    if (n >= 1037) {
      montage(c, n);
      labels(c, n);
      if (n >= 1511) fadeToPaper(c, n);
    }
  }
  function words(g, n) {
    if (n > 1000 || !(n in WORDS)) return;
    const t = held(WORDS, n);
    (Array.isArray(t[0]) ? t : [t]).forEach((s) => shape(g, s, "#fff"));
  }
  function drawAll(n) { drawFrame(n); words(c, n); }

  let built = false, wanted = 0;
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
  ready.then(() => { built = true; drawAll(wanted); });
  window.addEventListener("hf-seek", (e) => {
    const n = (wanted = Math.min(LAST, Math.max(0, Math.round(e.detail.time * FPS))));
    if (built) return drawAll(n);
    const job = ready.then(() => { if (wanted === n) drawAll(n); });
    if (e.detail.waitUntil) e.detail.waitUntil(job);
  });
  const tl = gsap.timeline({ paused: true });
  tl.to({}, { duration: (LAST + 1) / FPS });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
})();
