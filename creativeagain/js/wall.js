(() => {
  const LINE = "Thousands of products are built every day.";
  const { track: T } = K;
  const ORDER = "NABCDEFGHIJQKLM".split("");
  const art = Object.fromEntries(ORDER.map((c) => [c, K.image(`assets/wall/${c}.webp`)]));
  LOOK.lines = (x, o = {}) => G.run("lines", x, { per: 7.051, at: 3.4, amp: 0.088, a: 0.08, b: 0.35, ...o });
  LOOK.through = (c, [x0, y0], [ax, ay], [x1, y1], o = {}) => {
    const cx = 2 * ax - (x0 + x1) / 2, cy = 2 * ay - (y0 + y1) / 2, r = o.head || 16;
    c.save();
    c.strokeStyle = o.color || "rgba(255,255,255,.85)";
    c.lineWidth = o.lw || 2;
    c.setLineDash(o.dash || [10, 9]);
    c.beginPath();
    c.moveTo(x0, y0);
    c.quadraticCurveTo(cx, cy, x1, y1);
    c.stroke();
    if (o.arrow !== false) {
      const t = Math.atan2(y1 - y0, x1 - x0);
      c.setLineDash([]);
      c.beginPath();
      c.moveTo(ax - r * Math.cos(t - 0.5), ay - r * Math.sin(t - 0.5));
      c.lineTo(ax, ay);
      c.lineTo(ax - r * Math.cos(t + 0.5), ay - r * Math.sin(t + 0.5));
      c.stroke();
    }
    c.restore();
  };
  const dot = (c, [x, y], r = 6) => { c.fillStyle = "#fff"; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const CYAN = "#5fe0dc";
  const box = (c, [x0, y0, x1, y1], label, color = CYAN) => {
    LOOK.box(c, [x0, y0, x1, y1], color, null, { corners: 0.35, label: false, lw: 2 });
    dot(c, [(x0 + x1) / 2, (y0 + y1) / 2]);
    if (label) LOOK.tag(c, x0, y0 - 10, `x: ${label[0]}  y: ${label[1]}`, 22.4);
  };
  const at = (rows, n) => { for (let i = 0; i < rows.length; i++) if (n <= rows[i][0]) { if (i === 0 || n === rows[i][0]) return rows[i].slice(1); const a = rows[i - 1], b = rows[i], t = (n - a[0]) / (b[0] - a[0]); return a.slice(1).map((v, j) => K.lerp(v, b[j + 1], t)); } return rows[rows.length - 1].slice(1); };
  const D = [[135, 772, 45], [136, 813, 57], [137, 832, 64], [138, 846, 70], [139, 857, 75], [140, 866, 80], [141, 873, 85], [142, 880, 89], [143, 885, 93], [144, 890, 97], [145, 893, 101], [146, 897, 104], [147, 899, 108], [148, 902, 111], [149, 903, 114], [150, 905, 117], [151, 906, 120], [152, 907, 123], [153, 908, 126], [154, 909, 129], [155, 909, 131], [156, 909, 134], [157, 910, 136], [158, 911, 139], [159, 912, 142], [160, 913, 144], [161, 913, 147], [162, 914, 150], [163, 1108, 153], [165, 1123, 157], [167, 1129, 163]];
  const DS = [[135, 745, 284], [139, 715, 270], [146, 689, 254], [152, 667, 242], [158, 640, 234], [159, 632, 210], [160, 619, 118], [161, 617, 129], [162, 616, 137], [163, 418, 141], [165, 396, 146], [167, 386, 143]];
  const GB = [[142, 1866, 636], [143, 1809, 672], [144, 1780, 685], [145, 1758, 696], [146, 1739, 703], [147, 1723, 709], [148, 1709, 714], [149, 1696, 718], [150, 1685, 721], [151, 1675, 724], [152, 1665, 725], [153, 1656, 727], [154, 1648, 728], [155, 1640, 729], [156, 1633, 729], [157, 1627, 729], [158, 1621, 729], [159, 1615, 728], [160, 1610, 727], [161, 1623, 726], [162, 1641, 727]];
  const L1 = [[157, 307, 718, 164, 29], [158, 359, 678, 164, 26], [159, 390, 662, 163, 22], [160, 411, 648, 163, 14], [161, 430, 635, 162, 15], [162, 445, 627, 160, 16], [163, 462, 620, 158, 16], [164, 471, 613, 157, 16], [165, 482, 607, 156, 16], [166, 492, 601, 156, 16], [167, 501, 599, 156, 17]];
  const L2 = [[157, 672, 723, 180, 34], [158, 722, 678, 182, 33], [159, 743, 657, 182, 33]];
  const mid = ([x, y, w, h]) => [x + w / 2, y + h / 2];
  const trackers = (c, n) => {
    if (n < 135) return;
    const d = at(D, n), ds = at(DS, n), db = [d[0] + 1, d[1] - 2, ds[0], ds[1]], dm = mid(db);
    box(c, [db[0], db[1], db[0] + db[2], db[1] + db[3]], n === 163 ? null : d.map(Math.round));
    let gm = null;
    if (n >= 142 && n <= 162) {
      const g = at(GB, n), w = T([[142, 70], [152, 65], [160, 63], [161, 40], [162, 22]], n), x = g[0] + (n > 160 ? 6 : 8);
      gm = [x + w / 2, g[1] + 10];
      LOOK.box(c, [x, g[1], x + w, g[1] + 20], CYAN, null, { corners: 0.3, label: false, lw: 2 });
      dot(c, gm);
      LOOK.tag(c, x, g[1] - 11, `x: ${g[0]}  y: ${g[1]}`, 22.4);
    }
    if (n >= 142 && n <= 156) LOOK.through(c, dm, [K.lerp(dm[0], gm[0], 0.24), K.lerp(dm[1], gm[1], 0.725)], gm, { color: n < 144 ? "rgba(255,255,255,.35)" : undefined });
    if (n < 157) return;
    const a = at(L1, n), b = n < 160 ? at(L2, n) : null, am = mid([a[0] - 3, a[1], a[2], a[3]]), bm = b && mid([b[0] - 3, b[1], b[2], b[3]]);
    box(c, [a[0] - 3, a[1], a[0] - 3 + a[2], a[1] + a[3]], a.slice(0, 2));
    if (b) box(c, [b[0] - 3, b[1], b[0] - 3 + b[2], b[1] + b[3]], b.slice(0, 2));
    if (n >= 166) { gm = [1916, 748]; dot(c, gm); LOOK.tag(c, 1907, 727, "x: 1909  y: 739"); }
    if (n === 163) {
      LOOK.box(c, [1131, 242, 1172, 263], CYAN, null, { corners: 0.3, label: false, lw: 2 });
      LOOK.tag(c, 1131, 247, "x: 1128  y: 263");
      LOOK.through(c, am, [806, 262], [1150, 250], { arrow: false });
      LOOK.through(c, dm, [1190, 206], [1150, 250]);
      LOOK.through(c, dm, [1031, 632], am);
      return;
    }
    if (n === 162) {
      for (const x of [1105, 1113, 1126]) LOOK.tag(c, x, 247, `x: ${x + 59}  y: 261`);
      LOOK.box(c, [1119, 256, 1163, 274], CYAN, null, { corners: 0.3, label: false, lw: 2 });
      dot(c, [1132, 266]);
      LOOK.through(c, dm, [1125, 211], [1140, 262]);
    }
    if (n === 165) { LOOK.through(c, dm, [860, 230], am); return; }
    gm = gm || [1935, 748];
    const da = { 157: [697, 275], 158: [730, 266], 159: [929, 331], 160: [744, 245], 161: [635, 243], 162: [700, 290], 164: [962, 263] }[n] || [860, 230];
    LOOK.through(c, dm, da, n === 159 ? bm : am);
    if (n < 159) LOOK.through(c, am, n < 158 ? [575, 828] : [614, 790], bm);
    if (n === 159) LOOK.through(c, bm, [655, 573], am);
    LOOK.through(c, n < 159 ? bm : am, { 157: [1190, 960], 158: [1214, 926], 159: [1075, 1000], 160: [1046, 995], 161: [1043, 974] }[n] || [1200, 1006], gm);
    LOOK.through(c, gm, n < 164 ? [1570, n < 160 ? 390 : 370] : [1810, 300], dm, { arrow: n < 164 });
  };
  const GLYPH = new Set([98, 100, 101, 103, 104, 105, 106, 107]);
  const WARPED = new Set([128, 130, 132, 134]);
  K.scene(98, 167, (c, n) => {
    if (GLYPH.has(n)) return LOOK.cells("a", n);
    if (WARPED.has(n)) return LOOK.cells("c", n);
    c.fillStyle = "#e2e2e2";
    c.fillRect(0, 0, 1920, 1080);
    {
      const w = n < 115 ? T([[99, 1838], [102, 1812], [108, 1759], [115, 1705]], n) : T([[115, 1705], [127, 1618], [129, 1604], [133, 1570], [140, 1520], [150, 1470], [167, 1400]], n);
      const count = n < 102 ? [3, 6, 8][n - 99] : 9 + (n - 102) * 2.62;
      const q = K.fit(c, LINE, 960 - w / 2, 960 + w / 2, { f: "g", w: 500 });
      K.font(c, "g", 500, q.size);
      const y = 540 + (25 * w) / 1660, full = Math.floor(count);
      c.fillStyle = "#1f1f1f";
      c.fillText(LINE.slice(0, full), q.x, y);
      if (full < LINE.length) {
        c.globalAlpha = count - full;
        c.fillText(LINE[full], q.x + c.measureText(LINE.slice(0, full + 1)).width - c.measureText(LINE[full]).width, y);
        c.globalAlpha = 1;
      }
    }
    let x = G.run("defocus", G.up("stage", c.canvas), { c: [960, 540], m: [0.8, 0, 1, 1] });
    for (const k of ORDER) {
      const w = WALL[k], q = w.q[n - w.from];
      if (n >= w.from && q) x = G.run("card", [x, G.still(art[k].im)], { q, size: w.rect.slice(2), shade: 0.34 });
    }
    const t = K.layer("trackers");
    trackers(t, n);
    return G.run("over", [LOOK.lines(x), G.up("trackers", t.canvas)]);
  });
})();
