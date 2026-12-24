/* Shared drawing kit. All drawing is a pure function of the frame number (60 fps, 0-based). Canvas is 1920x1080. */
const SCENES = [], WORDS = {};
const SCENE = (s) => { SCENES.push(s); };
const K = {
  W: 1920, H: 1080, PAPER: "#f4f3ef", INK: "#000000", pending: [],
  clamp: (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)),
  lerp: (a, b, t) => a + (b - a) * t,
  /** 0..1 progress of frame f between a and b, optionally eased. */
  p: (f, a, b, e) => { const t = K.clamp((f - a) / (b - a)); return e ? e(t) : t; },
  /** CSS cubic-bezier easing: K.bez(.16,1,.3,1)(t) */
  bez(x1, y1, x2, y2) {
    const B = (t, a, b) => ((1 - 3 * b + 3 * a) * t + (3 * b - 6 * a)) * t * t + 3 * a * t;
    return (x) => { if (x <= 0) return 0; if (x >= 1) return 1; let l = 0, h = 1, t = x; for (let i = 0; i < 30; i++) { if (B(t, x1, x2) < x) l = t; else h = t; t = (l + h) / 2; } return B(t, y1, y2); };
  },
  /** Measured keyframe track: keys = [[frame, value|[values]], ...]. Monotone cubic by default, "linear" or "hold" otherwise. Clamps at the ends. */
  track(keys, mode = "mono") {
    const X = keys.map((k) => k[0]), multi = Array.isArray(keys[0][1]);
    const V = multi ? keys[0][1].map((_, j) => keys.map((k) => k[1][j])) : [keys.map((k) => k[1])];
    const n = X.length;
    const M = V.map((Y) => {
      const d = [], m = new Array(n).fill(0);
      for (let i = 0; i < n - 1; i++) d.push((Y[i + 1] - Y[i]) / (X[i + 1] - X[i]));
      if (n > 1) { m[0] = d[0]; m[n - 1] = d[n - 2]; }
      for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
      return m;
    });
    return (f) => {
      let i = 0;
      if (f <= X[0]) { const r = V.map((Y) => Y[0]); return multi ? r : r[0]; }
      if (f >= X[n - 1]) { const r = V.map((Y) => Y[n - 1]); return multi ? r : r[0]; }
      while (f >= X[i + 1]) i++;
      const h = X[i + 1] - X[i], t = (f - X[i]) / h;
      const r = V.map((Y, j) => {
        if (mode === "hold") return Y[i];
        if (mode === "linear") return Y[i] + (Y[i + 1] - Y[i]) * t;
        const t2 = t * t, t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * Y[i] + (t3 - 2 * t2 + t) * h * M[j][i] + (-2 * t3 + 3 * t2) * Y[i + 1] + (t3 - t2) * h * M[j][i + 1];
      });
      return multi ? r : r[0];
    };
  },
  _img: {},
  /** Load an image at script time: const im = K.image("assets/s09/photo.webp"); it is decoded before any frame draws. */
  image(src) {
    if (K._img[src]) return K._img[src];
    const im = new Image(); im.src = src; K._img[src] = im;
    K.pending.push(im.decode().catch((e) => { throw new Error("image " + src + ": " + e); }));
    return im;
  },
  /** Font string. fam: T = Inter text (UI), D = Inter Display (opsz 32), M = Geist Mono. */
  font: (fam, wt, px) => `${wt} ${px}px ${{ T: "InterT", D: "InterD", M: "GMono" }[fam]}`,
  /** Draw text on its alphabetic baseline. o: {fam, wt, px, ls (letter-spacing px), fill, align, a}. Returns the advance width. */
  text(c, s, x, y, o = {}) {
    c.save(); c.font = K.font(o.fam || "T", o.wt || 400, o.px || 24); c.letterSpacing = (o.ls || 0) + "px"; c.textRendering = "geometricPrecision"; c.fontKerning = "normal";
    c.textAlign = o.align || "left"; c.textBaseline = "alphabetic"; if (o.a != null) c.globalAlpha *= o.a; c.fillStyle = o.fill || "#000"; c.fillText(s, x, y);
    const w = c.measureText(s).width; c.restore(); return w;
  },
  measure(c, s, o = {}) { c.save(); c.font = K.font(o.fam || "T", o.wt || 400, o.px || 24); c.letterSpacing = (o.ls || 0) + "px"; c.textRendering = "geometricPrecision"; const w = c.measureText(s).width; c.restore(); return w; },
  rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); },
  box(c, x, y, w, h, r, fill, stroke, lw = 1) { K.rr(c, x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } },
  hex(h) { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; },
  mix(a, b, t) { const A = K.hex(a), B = K.hex(b); return `rgb(${A.map((v, i) => K.lerp(v, B[i], K.clamp(t)).toFixed(1)).join(",")})`; },
  /** Horizontal linear gradient fill. stops = [[0..1, css], ...] */
  grad(c, x0, y0, x1, y1, stops) { const g = c.createLinearGradient(x0, y0, x1, y1); for (const [o, s] of stops) g.addColorStop(K.clamp(o), s); return g; },
  _layers: {},
  /** Named offscreen canvas, cleared on every call. */
  layer(name, w = 1920, h = 1080) { let l = K._layers[name]; if (!l || l.width !== w || l.height !== h) { l = K._layers[name] = document.createElement("canvas"); l.width = w; l.height = h; } const c = l.getContext("2d"); c.reset(); return c; },
  /** Colour field baked by tools/bake_field.py: K.field("assets/s02/bg", manifest) -> draw(c, f, x, y, w, h). Lerps between baked keys. */
  field(m) {
    const im = K.image(m.src), a = document.createElement("canvas"); a.width = m.w; a.height = m.h; const q = a.getContext("2d");
    return (c, f, x = 0, y = 0, w = 1920, h = 1080) => {
      let i = 0; while (i < m.keys.length - 1 && m.keys[i + 1] <= f) i++;
      const j = Math.min(i + 1, m.keys.length - 1), t = j === i ? 0 : K.clamp((f - m.keys[i]) / (m.keys[j] - m.keys[i]));
      const cell = (k) => [(k % m.cols) * m.w, Math.floor(k / m.cols) * m.h, m.w, m.h];
      q.globalAlpha = 1; q.drawImage(im, ...cell(i), 0, 0, m.w, m.h); if (t > 0) { q.globalAlpha = t; q.drawImage(im, ...cell(j), 0, 0, m.w, m.h); }
      c.save(); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high";
      // Baked cells cover the rect edge to edge with half-texel insets, so inset the source to avoid edge clamping.
      c.drawImage(a, 0.5, 0.5, m.w - 1, m.h - 1, x, y, w, h); c.restore();
    };
  },
  /** Words traced from the reference: K.word(c, WORDS.name, x, y, scale, fill, letters?) draws at the source-pixel origin. letters = [from,to) range. */
  word(c, w, x, y, s = 1, fill = "#000", from = 0, to = Infinity) {
    c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = fill;
    w.l.forEach((g, i) => { if (i >= from && i < to) { g.path ||= new Path2D(g.d); c.fill(g.path, "evenodd"); } }); c.restore();
  },
  /** Interpolated measured grid state: {p, cx, cy, r: ring curves, c: per-ring BGR line deficit}. In each quadrant ring k is x+y as a function of x-y, both in pitch units, sampled every 0.1. */
  ringState(seg, f) {
    const G = GRID[seg], F = G.f; let i = 0; f = K.clamp(f, F[0], F[F.length - 1]); while (i < F.length - 2 && F[i + 1] <= f) i++;
    const j = Math.min(i + 1, F.length - 1), t = j === i ? 0 : (f - F[i]) / (F[j] - F[i]), [p, cx, cy] = G.v[i].map((a, q) => K.lerp(a, G.v[j][q], t));
    const mid = (a, b) => { if (t === 0) return a; const n = Math.min(a.length, b.length), oa = (a.length - n) / 2, ob = (b.length - n) / 2; return Array.from({ length: n }, (_, q) => K.lerp(a[q + oa], b[q + ob], t)); };
    return { p, cx, cy, r: G.r[i].map((a, k) => mid(a, G.r[j][k])), c: G.c[i].map((a, k) => { const b = G.c[j][k]; if (t === 0) return a; return a && b ? a.map((z, q) => K.lerp(z, b[q], t)) : a || b; }) };
  },
  ringPath(c, S, k) {
    const r = S.r[k], n = (r.length - 1) / 2, Q = r.map((s, i) => { const w = (i - n) * 0.1; return [((s + w) / 2) * S.p, ((s - w) / 2) * S.p]; });
    const P = []; const push = (q, sx, sy, rev) => { for (const [x, y] of rev ? [...q].reverse() : q) P.push([S.cx + sx * x, S.cy + sy * y]); };
    push(Q, 1, 1, true); push(Q, -1, 1, false); push(Q, -1, -1, true); push(Q, 1, -1, false);
    const m = P.length; c.beginPath(); c.moveTo(...P[0]);
    for (let i = 0; i < m; i++) { const a = P[(i + m - 1) % m], b = P[i], d = P[(i + 1) % m], e = P[(i + 2) % m]; c.bezierCurveTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1]); }
    c.closePath();
  },
  /** Stepped-diamond line grid measured from the source (js/grid-data.js). seg: a = 280-438, c = 2005-2119, d = 2912-3032, z = 3710-4026.
   * o: {rings: max ring index, a: alpha or (k)=>alpha, w: line width, bg: "#hex" background the lines sit on, skip0, scale: extra scale about the centre} */
  rings(c, seg, f, o = {}) {
    const S = K.ringState(seg, f), bg = K.hex(o.bg || "#f4f3ef"), w = o.w || 1.4; S.p *= o.scale || 1; c.save(); c.lineWidth = w; c.lineJoin = "round";
    for (let k = o.skip0 ? 1 : 0; k < Math.min(S.c.length, (o.rings ?? 11) + 1); k++) { const d = S.c[k]; if (!d || Math.max(...d.map(Math.abs)) < 2) continue; const al = typeof o.a === "function" ? o.a(k) : o.a ?? 1; if (al <= 0) continue; c.globalAlpha = al; c.strokeStyle = `rgb(${[2, 1, 0].map((q, i) => K.clamp(bg[i] - d[q] / w, 0, 255).toFixed(1)).join(",")})`; K.ringPath(c, S, k); c.stroke(); }
    c.restore(); return S;
  },
  _noise: null,
  /** Per-frame luminance grain over a rect. amt is the peak deviation in 0-255 levels. */
  grain(c, f, amt, x = 0, y = 0, w = 1920, h = 1080, cell = 1) {
    if (!K._noise) { const n = K._noise = [document.createElement("canvas"), document.createElement("canvas")]; let s = 1234567; const R = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) >>> 16) / 65535; n.forEach((cv, k) => { cv.width = cv.height = 512; const q = cv.getContext("2d"), d = q.createImageData(512, 512); for (let i = 0; i < d.data.length; i += 4) { const v = (R() + R() + R() - 1.5) / 1.5; const on = k ? v > 0 : v < 0; d.data[i] = d.data[i + 1] = d.data[i + 2] = k ? 255 : 0; d.data[i + 3] = on ? Math.abs(v) * 255 : 0; } q.putImageData(d, 0, 0); }); }
    const ox = (f * 197) % 512, oy = (f * 331) % 512; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.globalAlpha *= amt / 255;
    for (const n of K._noise) { const p = c.createPattern(n, "repeat"); p.setTransform(new DOMMatrix([cell, 0, 0, cell, -ox, -oy])); c.fillStyle = p; c.fillRect(x, y, w, h); } c.restore();
  },
  _gl: null,
  /** Full-frame WebGL2 pass. body is GLSL that sets `o` from sampler `t` and uv `v` (0..1, y down); u = {name: number|[..4]}. Reads src canvas, draws result over c. */
  glsl(c, src, body, u = {}) {
    const G = (K._gl ||= (() => { const cv = document.createElement("canvas"); cv.width = 1920; cv.height = 1080; const g = cv.getContext("webgl2", { premultipliedAlpha: true, preserveDrawingBuffer: true }); const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); return { cv, g, tex: g.createTexture(), P: {} }; })());
    const g = G.g, key = body + Object.keys(u); let P = G.P[key];
    if (!P) {
      const dec = Object.entries(u).map(([k, v]) => `uniform ${Array.isArray(v) ? "vec" + v.length : "float"} ${k};`).join("\n");
      const mk = (ty, s) => { const h = g.createShader(ty); g.shaderSource(h, s); g.compileShader(h); if (!g.getShaderParameter(h, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(h)); return h; };
      P = G.P[key] = g.createProgram(); g.attachShader(P, mk(g.VERTEX_SHADER, "#version 300 es\nlayout(location=0) in vec2 a;out vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0,1);}")); g.attachShader(P, mk(g.FRAGMENT_SHADER, `#version 300 es\nprecision highp float;uniform sampler2D t;in vec2 v;out vec4 o;\n${dec}\nvoid main(){${body}}`)); g.linkProgram(P);
    }
    g.useProgram(P); g.bindTexture(g.TEXTURE_2D, G.tex); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src.canvas || src);
    for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v);
    for (const [k, v] of Object.entries(u)) { const l = g.getUniformLocation(P, k); Array.isArray(v) ? g["uniform" + v.length + "f"](l, ...v) : g.uniform1f(l, v); }
    g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); g.drawArrays(g.TRIANGLES, 0, 3); c.drawImage(G.cv, 0, 0);
  },
};
