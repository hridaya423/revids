(() => {
  const FAM = { g: "'Geist VF'", t: "'Inter Tight VF'", i: "'Inter VF'", s: "'Inter Text VF'" };
  const K = {};
  K.lerp = (a, b, t) => a + (b - a) * t;
  K.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  K.track = (pts, n) => {
    if (n <= pts[0][0]) return pts[0][1];
    for (let i = 1; i < pts.length; i++) if (n <= pts[i][0]) return K.lerp(pts[i - 1][1], pts[i][1], (n - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]));
    return pts[pts.length - 1][1];
  };
  K.rgb = (r, g, b, a = 1) => `rgba(${r},${g},${b},${a})`;
  K.rand = (i, j = 0, k = 0) => {
    let x = Math.imul(i + 4096, 374761393) ^ Math.imul(j + 77, 668265263) ^ Math.imul(k + 13, 2147483647);
    x = Math.imul(x ^ (x >>> 13), 1274126177);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  };
  K.font = (c, f, w, size, ls = 0) => {
    c.font = `${w} ${size}px ${FAM[f]}`;
    c.letterSpacing = `${ls * size}px`;
    c.textBaseline = "alphabetic";
    c.textAlign = "left";
    c.fontKerning = "normal";
  };
  K.text = (c, s, x, y, o) => {
    K.font(c, o.f || "g", o.w || 500, o.size, o.ls || 0);
    if (o.right) x -= c.measureText(s).width - (o.ls || 0) * o.size;
    if (o.center) x -= (c.measureText(s).width - (o.ls || 0) * o.size) / 2;
    if (o.fill !== null) { c.fillStyle = o.fill || "#ebe8e3"; c.fillText(s, x, y); }
    if (o.stroke) { c.strokeStyle = o.stroke; c.lineWidth = o.lw || 2; c.lineJoin = "round"; c.strokeText(s, x, y); }
    return c.measureText(s).width;
  };
  K.fit = (c, s, x0, x1, o) => {
    K.font(c, o.f || "g", o.w || 500, 100, o.ls || 0);
    const m = c.measureText(s);
    const size = (100 * (x1 - x0)) / (m.actualBoundingBoxRight + m.actualBoundingBoxLeft);
    return { size, x: x0 + (m.actualBoundingBoxLeft * size) / 100 };
  };
  K.fitText = (c, s, x0, x1, y, o) => {
    const q = K.fit(c, s, x0, x1, o);
    K.text(c, s, q.x, y, { ...o, size: q.size });
    return q;
  };
  K.poly = (c, pts, close) => {
    c.beginPath();
    pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
    if (close) c.closePath();
  };
  K.smooth = (pts, step = 6) => {
    const n = pts.length, d = [], m = [];
    for (let i = 0; i < n - 1; i++) d.push((pts[i + 1][1] - pts[i][1]) / (pts[i + 1][0] - pts[i][0]));
    for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : (d[i - 1] + d[i]) / 2);
    const o = [];
    for (let i = 0; i < n - 1; i++) {
      const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], h = x1 - x0, k = Math.max(1, Math.ceil(h / step));
      for (let j = 0; j < k; j++) {
        const t = j / k, a = t * t * t, b = t * t;
        o.push([x0 + h * t, (2 * a - 3 * b + 1) * y0 + (a - 2 * b + t) * h * m[i] + (-2 * a + 3 * b) * y1 + (a - b) * h * m[i + 1]]);
      }
    }
    o.push(pts[n - 1]);
    return o;
  };
  K.cut = (pts, xe) => {
    const o = [];
    for (let i = 0; i < pts.length; i++) {
      if (pts[i][0] <= xe) o.push(pts[i]);
      else {
        if (i) { const a = pts[i - 1], b = pts[i], t = (xe - a[0]) / (b[0] - a[0]); o.push([xe, K.lerp(a[1], b[1], t)]); }
        break;
      }
    }
    return o;
  };
  K.line = (c, pts, color, w, cap = "butt") => {
    if (pts.length < 2) return;
    c.strokeStyle = color;
    c.lineWidth = w;
    c.lineCap = cap;
    c.lineJoin = "round";
    K.poly(c, pts);
    c.stroke();
  };
  K.canvas = (w = 1920, h = 1080) => {
    const k = document.createElement("canvas");
    k.width = w;
    k.height = h;
    return k;
  };
  const pool = {};
  K.layer = (name, w = 1920, h = 1080) => {
    const k = (pool[name] = pool[name] || K.canvas(w, h));
    const c = k.getContext("2d");
    c.reset();
    return c;
  };
  K.mesh = (c, hex, gx = 16, gy = 9) => {
    const g = K.layer("mesh" + gx, gx * 8 + 16, gy * 8 + 16), P = [];
    for (let i = 0; i < gx * gy; i++) P.push([0, 2, 4].map((k) => parseInt(hex.substr(i * 6 + k, 2), 16)));
    const id = g.createImageData(gx * 8, gy * 8);
    for (let y = 0; y < gy * 8; y++)
      for (let x = 0; x < gx * 8; x++) {
        const u = K.clamp((x + 0.5) / 8 - 0.5, 0, gx - 1), v = K.clamp((y + 0.5) / 8 - 0.5, 0, gy - 1);
        const i = Math.min(gx - 2, Math.floor(u)), j = Math.min(gy - 2, Math.floor(v)), a = u - i, b = v - j;
        for (let k = 0; k < 3; k++)
          id.data[(y * gx * 8 + x) * 4 + k] = K.lerp(K.lerp(P[j * gx + i][k], P[j * gx + i + 1][k], a), K.lerp(P[(j + 1) * gx + i][k], P[(j + 1) * gx + i + 1][k], a), b);
        id.data[(y * gx * 8 + x) * 4 + 3] = 255;
      }
    g.putImageData(id, 0, 0);
    c.imageSmoothingQuality = "high";
    c.drawImage(g.canvas, 0, 0, gx * 8, gy * 8, -8, -8, 1936, 1096);
  };
  window.SCENE_ASSETS = [];
  window.SCENES = [];
  K.scene = (from, to, draw, o = {}) => SCENES.push({ from, to, draw, ...o });
  const imgs = {};
  K.image = (src) => {
    if (!imgs[src]) {
      const im = new Image();
      im.src = src;
      imgs[src] = { im, ok: im.decode() };
    }
    return imgs[src];
  };
  K.needs = [];
  K.dep = {};
  K.need = (n, src) => (K.dep[n] = K.dep[n] || []).push(src);
  window.K = K;
})();
