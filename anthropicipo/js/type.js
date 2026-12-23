// Type and shape drawing: turns outlines into points so weight, ragged ink, tilt and lens bend all work on live text.
window.TYPE = (() => {
  const TOK = /[MmLlHhVvCcZz]|-?\d*\.?\d+/g, cache = new Map();

  function outline(d, step = 1.2, unit = 1) {
    const key = d + step + unit;
    if (cache.has(key)) return cache.get(key);
    const t = d.match(TOK), out = [];
    let i = 0, cmd = "", x = 0, y = 0, sx = 0, sy = 0, cur = null;
    const num = () => +t[i++];
    const line = (X, Y) => {
      const n = Math.max(1, Math.ceil((Math.hypot(X - x, Y - y) * unit) / step));
      for (let k = 1; k <= n; k++) cur.push([x + ((X - x) * k) / n, y + ((Y - y) * k) / n]);
      x = X; y = Y;
    };
    while (i < t.length) {
      if (/[A-Za-z]/.test(t[i])) cmd = t[i++];
      const up = cmd.toUpperCase(), rel = cmd !== up, bx = rel ? x : 0, by = rel ? y : 0;
      if (up === "Z") { if (cur) { line(sx, sy); out.push(cur); cur = null; } continue; }
      if (up === "M") { x = sx = bx + num(); y = sy = by + num(); cur = [[x, y]]; cmd = rel ? "l" : "L"; continue; }
      if (!cur) { sx = x; sy = y; cur = [[x, y]]; }
      if (up === "L") line(bx + num(), by + num());
      else if (up === "H") line(bx + num(), y);
      else if (up === "V") line(x, by + num());
      else {
        const p = [[x, y], [bx + num(), by + num()], [bx + num(), by + num()], [bx + num(), by + num()]];
        const len = [0, 1, 2].reduce((s, k) => s + Math.hypot(p[k + 1][0] - p[k][0], p[k + 1][1] - p[k][1]), 0) * unit, n = Math.max(2, Math.ceil(len / step));
        for (let k = 1; k <= n; k++) { const u = k / n, v = 1 - u; cur.push([0, 1].map((a) => v ** 3 * p[0][a] + 3 * v * v * u * p[1][a] + 3 * v * u * u * p[2][a] + u ** 3 * p[3][a])); }
        [x, y] = p[3];
      }
    }
    if (cur) out.push(cur);
    cache.set(key, out);
    return out;
  }
  const ellipse = (cx, cy, rx, ry, rot = 0, a = 0, b = Math.PI * 2, n = 64) => Array.from({ length: n + 1 }, (_, i) => {
    const t = a + ((b - a) * i) / n, u = rx * Math.cos(t), v = ry * Math.sin(t);
    return [cx + u * Math.cos(rot) - v * Math.sin(rot), cy + u * Math.sin(rot) + v * Math.cos(rot)];
  });

  // Seeded value noise in [-1, 1]: ink edges look torn but every render is identical.
  const hash = (x, y, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1; };
  function noise(x, y, s) {
    const X = Math.floor(x), Y = Math.floor(y), f = x - X, g = y - Y, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g);
    return (hash(X, Y, s) * (1 - u) + hash(X + 1, Y, s) * u) * (1 - v) + (hash(X, Y + 1, s) * (1 - u) + hash(X + 1, Y + 1, s) * u) * v;
  }

  function path(loops, map, rough = 0, seed = 0, grain = 2.6) {
    const p = new Path2D();
    for (const loop of loops) {
      loop.forEach(([x, y], i) => {
        let [X, Y] = map(x, y);
        if (rough) { const u = X / grain, v = Y / grain; X += rough * noise(u, v, seed); Y += rough * noise(u + 91, v + 37, seed + 7); }
        i ? p.lineTo(X, Y) : p.moveTo(X, Y);
      });
      p.closePath();
    }
    return p;
  }

  // Positions of each letter's left ink edge, in px at size 1, plus the total width.
  function layout(text) {
    let x = 0, prev = null;
    const at = [...text].map((ch) => {
      if (ch === " ") { x += prev === "f" ? 9.9 : 17.9; prev = null; return x; }
      const g = SERIF[ch];
      if (prev) x += SERIF[prev][2] + g[1] + (KERN[prev + ch] || 0);
      const left = x;
      x += g[0];
      prev = ch;
      return left;
    });
    return { at, width: x };
  }

  const pad = document.createElement("canvas"), pg = pad.getContext("2d");
  pad.width = 1920; pad.height = 1080;

  // Fill, optionally heavier (weight > 0) or lighter (weight < 0), with a soft optical edge.
  function ink(g, p, { fill = "#fff", alpha = 1, weight = 0, blur = 0.55, hollow = 0, op = "source-over" } = {}) {
    pg.reset();
    pg.fillStyle = pg.strokeStyle = "#000";
    pg.lineJoin = "round";
    pg.globalAlpha = 1 - hollow;
    pg.fill(p, "evenodd");
    pg.globalAlpha = 1;
    if (weight) { pg.lineWidth = Math.abs(weight); if (weight < 0) pg.globalCompositeOperation = "destination-out"; pg.stroke(p); }
    pg.globalCompositeOperation = "source-in";
    pg.fillStyle = fill;
    pg.fillRect(0, 0, 1920, 1080);
    g.save();
    g.globalCompositeOperation = op;
    g.globalAlpha = alpha;
    if (blur) g.filter = `blur(${blur}px)`;
    g.drawImage(pad, 0, 0);
    g.restore();
  }

  // One letter's loops, placed with its left ink edge at x and baseline at y.
  function letter(ch, x, y, size, turn = [1, 0, x, y]) {
    const g = SERIF[ch], [c, s, px, py] = turn;
    return { loops: outline(g[5], 1.2, size / 32), map: (u, v) => { const X = x + ((u + g[3]) / 32) * size - px, Y = y - ((v + g[4]) / 32) * size - py; return [px + X * c - Y * s, py + X * s + Y * c]; } };
  }
  function text(g, str, { x, y, size = 1, align = "center", tilt = 0, weight = 0, rough = 0.5, seed = 0, ...style }) {
    const { at, width } = layout(str), left = align === "center" ? x - (width * size) / 2 : x, a = (tilt * Math.PI) / 180, p = new Path2D();
    [...str].forEach((ch, i) => { if (ch === " ") return; const l = letter(ch, left + at[i] * size, y, size, [Math.cos(a), Math.sin(a), x, y]); p.addPath(path(l.loops, l.map, rough, seed)); });
    ink(g, p, { ...style, weight });
  }
  // Monospaced line centred on x; `scale` scales the 24.24 px cell.
  function mono(g, str, { x, y, scale, ...style }) {
    const p = new Path2D(), n = str.length;
    [...str].forEach((ch, i) => { if (ch !== " ") p.addPath(path(outline(MONO[ch], 1.2, scale / 32), (u, v) => [x + ((i - (n - 1) / 2) * 24.24 + u / 32 - 20) * scale, y + (40 - v / 32) * scale])); });
    ink(g, p, style);
  }
  return { outline, ellipse, path, ink, text, letter, mono, layout };
})();
