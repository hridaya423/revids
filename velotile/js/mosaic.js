/* Paints the dot-mosaic reveal (frames 57-73) and the pixel map (74-83) once, at load. */
(function () {
  const RADII = [0, 0.13, 0.22, 0.31, 0.4, 0.5, 0.62];
  const bytes = (b64) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const rgb = (c, o) => `rgb(${c[o]},${c[o + 1]},${c[o + 2]})`;

  function backdrop(g, rows) {
    const c = document.createElement("canvas");
    c.width = rows[0].length;
    c.height = rows.length;
    const x = c.getContext("2d"), im = x.createImageData(c.width, c.height);
    rows.flat().forEach((q, i) => im.data.set([q[0], q[1], q[2], 255], i * 4));
    x.putImageData(im, 0, 0);
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = "high";
    g.drawImage(c, 0, 0, 1280, 720);
  }

  // The location pin is drawn as its own element, so the cells beneath it go back to plain water blue.
  const PIN = { 70: 52, 71: 46, 72: 40, 73: 32 };
  function layer(g, name, L, frame) {
    const cap = { 70: 0.64, 71: 0.7, 72: 0.76, 73: 0.82 }[frame] || 0.58;
    const ij = bytes(L.ij), col = bytes(L.c), p = L.p, n = ij.length / 2;
    if (PIN[frame] && name === "main") for (let k = 0; k < n; k++) {
      const x = (ij[2 * k] - 4) * p + L.x - 639.5, y = (ij[2 * k + 1] - 4) * p + L.y - 367.5;
      const road = col[k * 21 + 1] < 128 && col[k * 21] > 80;
      if (Math.hypot(x, y) < PIN[frame] && !road) for (let s = 0; s < 7; s++) col.set([62, 148, 253], k * 21 + s * 3);
    }
    const joined = name === "main" && L.r > 0.5;
    const have = new Set();
    for (let k = 0; k < n; k++) have.add(ij[2 * k] * 256 + ij[2 * k + 1]);
    const each = (fn) => {
      for (let k = 0; k < n; k++) {
        const i = ij[2 * k] - 4, j = ij[2 * k + 1] - 4;
        fn(i * p + L.x, j * p + L.y, k * 21, have.has(ij[2 * k] * 256 + ij[2 * k + 1] - 1));
      }
    };
    if (joined) each((x, y, o, above) => {
      g.fillStyle = rgb(col, o + 18);
      if (above && L.r > 0.55) g.fillRect(x - p / 2 - 0.2, y - p / 2 - 0.2, p + 0.4, p + 0.4);
      else if (!above) { g.beginPath(); g.arc(x, y, p * cap, 0, 7); g.fill(); }
    });
    each((x, y, o) => {
      const r = L.r * p, f = g.createRadialGradient(x, y, 0, x, y, r);
      RADII.forEach((q, s) => { if (q < L.r) f.addColorStop(q / L.r, rgb(col, o + s * 3)); });
      g.save();
      g.beginPath();
      if (joined) { g.rect(x - p / 2, y - p / 2, p, p); g.clip(); g.beginPath(); }
      g.arc(x, y, r, 0, 7);
      g.fillStyle = f;
      g.fill();
      g.restore();
    });
  }

  window.buildMosaic = function (host) {
    const out = {};
    for (const [n, F] of Object.entries(window.DOTS)) {
      const c = document.createElement("canvas");
      c.width = 1920;
      c.height = 1080;
      const g = c.getContext("2d");
      g.scale(1.5, 1.5);
      backdrop(g, F.bg);
      for (const e of F.edges || []) e.c.forEach((q, k) => { g.fillStyle = `rgb(${q})`; g.fillRect(e.x, k * 20, e.w, 20.5); });
      if (n >= 69) {
        const L = F.main, ij = bytes(L.ij), top = {};
        for (let k = 0; k < ij.length; k += 2) top[ij[k]] = Math.min(top[ij[k]] ?? 99, ij[k + 1]);
        g.fillStyle = "#000";
        for (const [i, j] of Object.entries(top)) if (Math.abs((i - 4) * L.p + L.x - 640) < 608) g.fillRect((i - 4.5) * L.p + L.x - 0.2, 0, L.p + 0.4, (j - 4) * L.p + L.y);
      }
      for (const name of ["white", "main", "panel", "btn"]) if (F[name]) layer(g, name, F[name], n);
      c.id = "mosaic-" + n;
      host.appendChild(c);
      out[n] = c;
    }
    return out;
  };

  window.buildReveal = function (host, M) {
    const out = {}, waits = [];
    const img = (parent, src, css, cls) => {
      const i = new Image();
      i.src = src;
      i.className = cls || "";
      i.style.cssText = css;
      parent.appendChild(i);
      waits.push(i.decode().catch(() => {}));
      return i;
    };
    for (let n = 74; n <= 83; n++) {
      const d = document.createElement("div");
      d.id = "reveal-" + n;
      img(d, `assets/mosaic/sky-${n}.webp`, "", "soft");
      const m = M[n];
      img(d, `assets/mosaic/card-${n}.webp`, `left:${m[0]}px;top:${m[1]}px;width:${m[2]}px;height:${m[3]}px`, n > 80 ? "smooth" : "");
      host.appendChild(d);
      out[n] = d;
    }
    return { frames: out, ready: Promise.all(waits) };
  };
})();
