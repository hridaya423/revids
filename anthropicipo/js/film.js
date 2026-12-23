(() => {
  const FPS = 25, LAST = 1799, W = 1920, H = 1080;
  const cv = document.getElementById("film"), c = cv.getContext("2d");
  const type = document.getElementById("type").getContext("2d");
  const mk = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  const imgs = {};
  const loads = [];
  const load = (n, ext = "jpg") => { const im = new Image(); im.src = `assets/still/${n}.${ext}`; imgs[n] = im; loads.push(im.decode()); };
  ["paperA", "paperB", "space", ...MONTAGE.names].forEach((n) => load(n));
  ["grain-up", "grain-down"].forEach((n) => load(n, "png"));
  const ready = Promise.all(loads);
  const bytes = (s) => Uint8Array.from(atob(s), (x) => x.charCodeAt(0));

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

  const { outline, ellipse, path, ink, text, letter, mono } = TYPE;
  const DARK = "rgb(29,27,22)", LOGO_INK = "rgb(47,46,45)";
  const at = (table, n) => { let r = null; for (const k of table) { if (k[0] > n) break; r = k; } return r; };

  // ---- ANTHROPIC wordmark
  function mark(ch) {
    if (ch === "O") { const [x, y, a, b, c, d] = LOGO_O; return [ellipse(x, y, a, b), ellipse(x, y, c, d)]; }
    if (ch === "C") {
      const [x, y, a, b, c, d, h] = LOGO_C, o = Math.asin(h / b), i = Math.asin(h / d), T = Math.PI * 2;
      return [[...ellipse(x, y, a, b, 0, -o, o - T), ...ellipse(x, y, c, d, 0, i - T, -i)]];
    }
    return outline(LOGO[ch]);
  }
  function slash(x, extra = 0) {
    const top = 485.7, bottom = 576.2, row = (a, b, y) => Array.from({ length: 41 }, (_, i) => [a + ((b - a) * i) / 40, y]);
    const side = (a, b) => Array.from({ length: 21 }, (_, i) => [a + ((b - a) * i) / 20, top + ((bottom - top) * i) / 20]);
    return [[...row(x, x + 19.4 + extra, top), ...side(x + 19.4 + extra, x + 55 + extra), ...row(x + 55 + extra, x + 35.3, bottom), ...side(x, x + 35.3).reverse()]];
  }
  const still_ = (x, y) => [x, y];
  function logo(g, n, start, col) {
    const [state] = REVEAL.reduce((r, k) => (start + k[col] <= n ? k : r)), rough = 0.35, seed = 3 + col;
    const letters = state.replace(/\\.*/, "").length;
    inkMixed(g, state, letters, still_, { fill: LOGO_INK, weight: 0.5, blur: 0.55 }, rough, seed);
  }
  function inkMixed(g, state, letters, map, style, rough, seed) {
    const solid = new Path2D();
    for (const ch of state) {
      if (MOTIF[ch]) MOTIF[ch].forEach((e) => ink(g, path([ellipse(...e)], map, rough, seed), style));
      else solid.addPath(path(ch === "\\" ? slash(SLASH_X[letters - 1]) : mark(ch), map, rough, seed));
    }
    ink(g, solid, style);
  }

  // ---- The slash widens, then the camera pushes through it
  function opening(g, n) {
    const [, extra, shift, zoom, bend, blur, rise] = at(OPENING, n);
    const lens = (x, y) => {
      const u = (x - 960 + shift) * zoom, v = (y - 540 + rise) * zoom;
      let X = u, Y = v;
      for (let i = 0; i < 14; i++) { const k = 1 + bend * Math.min(1.7, (X * X + Y * Y) / 921600); X = (X + u / k) / 2; Y = (Y + v / k) / 2; }
      return [960 + X, 540 + Y];
    };
    const letters = new Path2D(), soft = Math.max(0.55, blur), rough = n < 112 ? 0.5 : 0;
    for (const ch of "ANTHROP") letters.addPath(path(mark(ch), lens, rough, 5));
    letters.addPath(path(mark("C"), (x, y) => lens(x + extra, y), rough, 5));
    const gap = path(slash(1235.6, extra), lens, rough, 5);
    ink(g, letters, { fill: LOGO_INK, weight: 0.5, blur: soft });
    ink(g, gap, n < 104 ? { fill: LOGO_INK, weight: 0.5, blur: soft } : { blur: soft, op: "destination-out" });
  }

  // ---- "What we make of this moment, will make this moment." Partner marks take the place of "we".
  function closing(g, n) {
    for (const w of LINES) if (n >= w.in && n <= w.out) word(g, w, n, { fill: DARK, align: "left", rough: 0.6 });
    const partner = PARTNERS.find(([a, b]) => n >= a && n <= b);
    if (partner) ink(g, path(outline(partner[3], 1, 1 / 32), (x, y) => [576 + x / 32, 590 - y / 32]), { fill: DARK, blur: 0.8 });
  }

  function paper(g, n) {
    const m = PAPER.mix[n] || PAPER.mix[1518];
    g.globalAlpha = 1;
    g.drawImage(imgs.paperA, 0, 0);
    if (m[0] > 0.01) { g.globalAlpha = Math.min(1, m[0]); g.drawImage(imgs.paperB, 0, 0); }
    g.globalAlpha = 1;
    if (PAPER.light[n]) light(g, PAPER.light[n]);
    grain(g, n, PAPER_GRAIN.find(([end]) => n < end)[1]);
    if (n < 98) logo(g, n, 0, 1);
    else if (n < 124) opening(g, n);
    else if (n < 1677) closing(g, n);
    else logo(g, n, 1677, 2);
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

  // ---- Welding robot
  function robotScene(g, n) {
    const R = ROBOT, U = 0.65306, PITCH = 11.824, [f, state, top, low, pulse, bugs, loose, sparks] = at(R.poses, n), dx = at(R.steps, n)[1];
    const box = (rgb, [a, b, c, d]) => { g.fillStyle = `rgb(${rgb})`; g.fillRect(700 + dx + a * U, 640 + b * U, (c - a) * U, (d - b) * U); };
    const dot = (i, j, v, r = 5.05) => { g.fillStyle = `rgb(${v},${v},${v - 3})`; g.beginPath(); g.arc(910.11 + i * PITCH, 882.6 + j * PITCH, r, 0, 7); g.fill(); };
    g.fillStyle = "rgb(12,13,17)";
    g.fillRect(0, 0, W, H);
    for (const [j, v] of R.rails) {
      const phase = j === 7 ? pulse[0] : j === 10 ? pulse[1] : null, every = j === 7 ? 36.5 : 37;
      const lit = (i) => phase !== null && [0, 1, 2, 3, 4, 5].some((k) => { const a = Math.round(phase + k * every); return i >= a && i < a + 3; });
      for (let i = -77; i <= (j < 3 ? top : low); i++) dot(i, j, lit(i) ? 232 : v);
      dot(34, j, 165, 6.6); dot(35, j, 165, 6.6);
      for (let i = 36; i < 87; i++) dot(i, j, v);
    }
    for (const [i, j, pose, v] of bugs) R.bug[pose].forEach((row, b) => [...row].forEach((c, a) => c === "#" && dot(i + a, j + b, v)));
    for (const [i, j, v] of loose) dot(i, j, v);
    for (const [rgb, ...r] of R.state[state].glow) box(rgb, r);
    for (const [rgb, list] of Object.entries(R.body)) list.forEach((r) => box(rgb, r));
    R.tm.forEach((r) => box("216,120,74", r));
    R.state[state].eyes.forEach((r) => box("226,232,232", r));
    for (const [x, y, w, h, k] of sparks) { g.fillStyle = `rgb(${R.sparks[k]})`; g.fillRect(x, y, w, h); }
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
  // ---- Montage labels: one fade, one slow push, thirty names
  const FADE_IN = { "-9": 0.43, "-8": 0.76, "-7": 0.88, "-6": 0.93, 4: 0.7, 5: 0.21, 6: 0.05 };
  function labels(g, n) {
    for (const l of LABELS) {
      const k = n - l.mid;
      if (k < -9 || k > 6) continue;
      const s = 1 + l.zoom * k;
      mono(g, `\\ ${l.name} \\`, { x: 958.95 + (l.x - 958.95) * s, y: 540, scale: (s * l.advance) / 24.24, alpha: FADE_IN[k] ?? 0.96, blur: 0.5 });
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
    if (n >= 624 && n <= 661) return robotScene(c, n);
    if (n >= 934 && n <= 1016) return spaceScene(c, n);
    if (n >= 1037) {
      montage(c, n);
      labels(c, n);
      if (n >= 1511) fadeToPaper(c, n);
    }
  }
  // ---- The questions. The film adds its white type as light, so it burns out over pale footage.
  const LIGHT = { op: "lighter", blur: 0.8 };
  function word(g, w, n, style) {
    const [f, x, y, size, alpha, weight, blur] = at(w.keys, n) || w.keys[0];
    text(g, w.type ? w.text.slice(0, at(w.type, n)[1]) : w.text, { rough: w.rough ?? 0.5, align: w.align, ...style, x, y, size, alpha, weight, blur, seed: f });
  }
  // The braille alphabet: a dolly past two depths. The near line grows 1.3 times as fast as the far one.
  function braille(g, n) {
    const k = at(PUSH, n);
    if (!k || n > 393) return;
    const far = k[1], near = 1 / (1 - 1.3 * (1 - 1.0297 / far));
    ALPHABET.forEach((l, i) => {
      const zoom = i ? far : near, [cx, cy] = l.centre, dots = new Path2D();
      if (zoom > 1.75 && !i) return;
      [...l.text].forEach((ch, c) => {
        for (let d = 0; d < 6; d++) {
          if (!((ch.charCodeAt(0) - 0x2800 >> d) & 1)) continue;
          const x = l.x + c * l.cell + (d > 2) * l.dot[0], y = l.y + (d % 3) * l.dot[1], r = Math.min(40.5, l.r * zoom);
          dots.addPath(path([ellipse(cx + (x - cx) * zoom, cy + (y - cy) * zoom, r, r)], still_));
        }
      });
      ink(g, dots, { blur: k[2 + 2 * i], alpha: k[3 + 2 * i] });
    });
  }
  function words(g, n) {
    braille(c, n);
    for (const w of WORDS) if (n >= w.in && n <= w.out) word(g, w, n, LIGHT);
    for (const [a, b, ...list] of LETTERS) if (n >= a && n <= b) for (const [ch, x, y, size, alpha] of list) text(g, ch, { ...LIGHT, x, y, size, alpha, align: "left", seed: a, rough: 0.5 * size });
    for (const [a, b, ...list] of EXPOSURES) if (n >= a && n <= b) for (const [size, x, y, tilt, alpha] of list) text(g, "unreachable?", { ...LIGHT, x, y, size, tilt, alpha, seed: a, weight: 0.6, blur: 1 });
    for (const [a, b, ...gaps] of CAPS) if (n >= a && n <= b) {
      sg.reset();
      text(sg, "allergies?", { x: 961.2, y: 573.3, size: 0.997, seed: a, alpha: 0.84, blur: 0.8 });
      const mask = sg.createLinearGradient(0, 0, W, 0);
      mask.addColorStop(0, "transparent");
      for (const [x0, x1] of gaps) { mask.addColorStop((x0 - 4) / W, "transparent"); mask.addColorStop((x0 + 4) / W, "#000"); mask.addColorStop((x1 - 4) / W, "#000"); mask.addColorStop((x1 + 4) / W, "transparent"); }
      sg.globalCompositeOperation = "destination-in";
      sg.fillStyle = mask;
      sg.fillRect(0, 0, W, H);
      g.globalCompositeOperation = "lighter";
      g.drawImage(sheet, 0, 0);
      g.globalCompositeOperation = "source-over";
    }
    for (const [a, b, dots] of BRAILLE) if (n >= a && n <= b) for (const [x, y, alpha] of dots) ink(g, path([ellipse(x, y, 5.6, 5.6)], still_), { ...LIGHT, alpha });
    for (const [a, b, x, y, size, tilt, alpha, blur] of GIANT) if (n >= a && n <= b) text(g, "second?", { ...LIGHT, x, y, size, tilt, alpha, blur, rough: 0 });
    if (REFRACTED[n]) refracted(c, REFRACTED[n]);
  }
  // Nine frames of "second?" are bent through moving glass. Those shapes are optical, so they stay as measured outlines.
  function refracted(g, [x, y, layers]) {
    layers.forEach((d) => { g.save(); g.translate(x, y); g.scale(1 / 8, -1 / 8); g.globalAlpha = 0.42; g.fillStyle = "#fff"; g.fill(new Path2D(d)); g.restore(); });
  }
  function drawAll(n) { drawFrame(n); type.reset(); words(type, n); }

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
