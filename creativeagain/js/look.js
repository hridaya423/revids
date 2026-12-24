(() => {
  const LOOK = {};
  LOOK.ELLIPSE = [0.0922, 0.0595];
  // Screen curvature: x and y gains over x2, y2, x4, x2y2, y4 (units of 960 px from the centre), measured on the symbol grid.
  LOOK.CURVE = [-0.0096, 0.3214, 0.0058, 0.2236, 0.4097, 0.0985, -0.0312, 0.0436, 0.2385, 0.0569];
  LOOK.scan = (x, dark = 0.09, o = {}) => G.run("scan", x, { per: 7, duty: 2, dark, lift: 0, off: 0, wob: 0, ...o });
  LOOK.STEPS = [1, 2, 3, 4, 5, 6, 7, 8].map((i) => i / 9);
  LOOK.tag = (c, x, y, s, size = 21, fill = "#fff") => K.text(c, s, x, y, { f: "a", w: 400, size, ls: 0.09, fill });
  LOOK.box = (c, [x0, y0, x1, y1], color, dot, o = {}) => {
    c.strokeStyle = color;
    c.lineWidth = o.lw || 2;
    if (o.corners) {
      const w = (x1 - x0) * o.corners, h = (y1 - y0) * o.corners;
      c.beginPath();
      for (const [x, y, a, b] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x1, y1, -1, -1], [x0, y1, 1, -1]]) {
        c.moveTo(x + a * w, y);
        c.lineTo(x, y);
        c.lineTo(x, y + b * h);
      }
      c.stroke();
    } else c.strokeRect(x0, y0, x1 - x0, y1 - y0);
    if (dot) {
      c.fillStyle = dot;
      c.beginPath();
      c.arc((x0 + x1) / 2, (y0 + y1) / 2, o.r || 5, 0, 7);
      c.fill();
    }
    if (o.label !== false) LOOK.tag(c, x0 + (o.lx || 0), y0 - (o.gap || 8), `x: ${Math.round(o.tx ?? x0)}  y: ${Math.round(o.ty ?? y0)}`, o.size);
  };
  // Dashed connector between two points; sag is the control offset in px, the arrow sits at the middle.
  LOOK.arc = (c, [x0, y0], [x1, y1], sag, o = {}) => {
    const mx = (x0 + x1) / 2 + (o.sx || 0), my = (y0 + y1) / 2 + sag * 2;
    c.save();
    c.strokeStyle = o.color || "rgba(255,255,255,.8)";
    c.lineWidth = o.lw || 2;
    c.setLineDash(o.dash || [10, 9]);
    c.beginPath();
    c.moveTo(x0, y0);
    c.quadraticCurveTo(mx, my, x1, y1);
    c.stroke();
    if (o.arrow !== false) {
      const ax = (x0 + x1) / 4 + mx / 2, ay = (y0 + y1) / 4 + my / 2, t = Math.atan2(y1 - y0, x1 - x0), r = o.head || 14;
      c.setLineDash([]);
      c.beginPath();
      c.moveTo(ax - r * Math.cos(t - 0.45), ay - r * Math.sin(t - 0.45));
      c.lineTo(ax, ay);
      c.lineTo(ax - r * Math.cos(t + 0.45), ay - r * Math.sin(t + 0.45));
      c.stroke();
    }
    c.restore();
  };
  window.LOOK = LOOK;
})();
