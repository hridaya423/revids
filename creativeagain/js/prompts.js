(() => {
  const S = 1920 / 1817, KL = LOOK.ELLIPSE, PAD = [240, 135], Z = [960, 540];
  const LINE = "Everyone can build an app";
  const zoom = (n) => Math.min(1.0005, 1 + (n - 93) * 0.00304);
  // Positions below are read off the finished picture; `src` converts them to the flat screen under the lens.
  const src = (x, y) => {
    const u = (x * S - 960) / 960, v = (y * S - 540) / 960, a = u * u, b = v * v, q = [a, b, a * a, a * b, b * b];
    const [gx, gy] = [0, 5].map((o) => q.reduce((t, w, i) => t + w * LOOK.CURVE[i + o], 1));
    return [u * gx * 960 + 960, v * gy * 960 + 540, (gx + gy) / 2];
  };
  let LIT = false, turn = 0, fix = [], ink = [];
  const lift = (hex, k) => (/^#\w{6}$/.test(hex) ? `rgb(${[1, 3, 5].map((i) => Math.min(255, parseInt(hex.slice(i, i + 2), 16) * k))})` : hex);
  // Per-element corrections measured against the original, in call order.
  const nudge = (v) => { const d = fix[turn++] || []; return v.map((q, i) => q + (d[i] || 0)); };
  const T = (c, s, x0, x1, y, o) => {
    if (LOOK.LOG) LOOK.LOG.push(["T", s, x0, x1, y]);
    const k = ink[turn + 1] ?? 1;
    [x0, x1, y] = nudge([x0, x1, y]);
    const [a, b] = src(x0, y), [d] = src(x1, y);
    c.save();
    c.globalAlpha = Math.min(1, k);
    K.fitText(c, s, a, d, b, k > 1 ? { ...o, fill: lift(o.fill, k) } : o);
    c.restore();
  };
  const R = (c, x0, y0, x1, y1, r, fill, stroke, lw = 2) => {
    if (LOOK.LOG) LOOK.LOG.push(["R", x0, y0, x1, y1]);
    [x0, y0, x1, y1] = nudge([x0, y0, x1, y1]);
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, a = src(x0, cy)[0], b = src(cx, y0)[1], d = src(x1, cy)[0], e = src(cx, y1)[1];
    c.beginPath();
    c.roundRect(a, b, d - a, e - b, r * S);
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (x1 === 2600 && !LIT) {
      const g = c.createLinearGradient(1050, 0, 1950, 0);
      g.addColorStop(0, "rgba(0,0,0,0)");
      g.addColorStop(1, "rgba(0,0,0,.26)");
      c.fillStyle = g;
      c.fill();
    }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); }
  };
  const P = (c, x, y, k, draw) => {
    if (LOOK.LOG) LOOK.LOG.push(["P", x, y, k]);
    [x, y] = nudge([x, y]);
    const [a, b, s] = src(x, y);
    c.save();
    c.translate(a, b);
    c.scale(k * S * s, k * S * s);
    draw(c);
    c.restore();
  };
  const plus = (r) => (c) => { c.lineWidth = r * 0.24; c.beginPath(); c.moveTo(-r, 0); c.lineTo(r, 0); c.moveTo(0, -r); c.lineTo(0, r); c.stroke(); };
  const stroke = (color, w, d) => (c) => { c.strokeStyle = color; c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.stroke(new Path2D(d)); };
  LOOK.burst = (c, r, color) => {
    c.strokeStyle = color;
    c.lineCap = "round";
    c.lineWidth = r * 0.14;
    [1, 0.93, 1, 0.9, 0.98, 0.95, 1, 0.9, 1, 0.94, 0.97, 0.92].forEach((q, i) => {
      const a = (i / 12) * Math.PI * 2 + 0.1;
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(Math.cos(a) * r * q, Math.sin(a) * r * q);
      c.stroke();
    });
  };
  LOOK.crab = (c, u, color, eye = "#111") => {
    c.fillStyle = color;
    for (const [x, y, w, h] of [[1.3, 0, 8.4, 6], [0, 2, 11, 2], [1, 6, 1, 2], [3, 6, 1, 2], [7, 6, 1, 2], [9, 6, 1, 2]]) c.fillRect(x * u, y * u, w * u + 0.5, h * u + 0.5);
    c.fillStyle = eye;
    c.fillRect(2.2 * u, 2 * u, 0.9 * u, 0.9 * u);
    c.fillRect(8 * u, 2 * u, 0.9 * u, 0.9 * u);
  };
  const sky = K.image("assets/sky.webp");
  const chip = (c, x0, y0, x1, y1, r, fill, line, label, lx, ly, color, o = {}) => {
    R(c, x0, y0, x1, y1, r, fill, line);
    T(c, label, lx, x1 - (o.trail ?? 32), ly, { f: "i", w: 500, fill: color, ...o });
  };
  const ICON = {
    code: "M-13 -8L-22 0L-13 8M13 -8L22 0L13 8M5 -14L-5 14",
    cap: "M-26 -6L0 -18L26 -6L0 6ZM-16 0V14Q0 24 16 14V0",
    cup: "M-18 -8H16V8Q16 18 6 18H-8Q-18 18 -18 8ZM16 -2H22V8H16M-8 -18V-13M4 -18V-13",
    pen: "M-18 18L-14 4L10 -20L20 -10L-4 14Z",
    bulb: "M-8 12Q-9 6 -14 0A17 17 0 1 1 14 0Q9 6 8 12ZM-7 20H7",
    globe: "M-20 0A20 20 0 1 0 20 0A20 20 0 1 0 -20 0M-20 0H20M0 -20Q14 0 0 20Q-14 0 0 -20",
    chev: "M-10 -5L0 5L10 -5",
    up: "M-10 5L0 -5L10 5",
    list: "M-20 -12H-10V-3H-20ZM-20 6L-15 11L-8 3M0 -8H20M0 8H20",
    grid: "M-17 -20H17V20H-17ZM-17 -7H17M-6 2H-4M6 2H8M-6 11H-4M6 11H8",
    note: "M-18 -18H18V18H-18ZM-8 -5H8M-8 6H4",
  };
  const UI = {
    sky: { m: 90, ink: "#1b1c1c", draw: (c) => {
      c.drawImage(sky.im, 0, 0, 2400, 1350);
      c.shadowBlur = 0;
      T(c, "Anything", 1010, 1770, -95, { f: "r", w: 400, fill: "rgba(240,240,240,.7)" });
      T(c, "Turn your words into mobile apps, sites, tools, and products", 548, 2010, 136, { f: "g", w: 400, fill: "rgba(232,238,240,.92)" });
      T(c, "with code. Add GPT-5 and 40+ integrations", 668, 1865, 232, { f: "g", w: 400, fill: "rgba(232,238,240,.92)" });
      R(c, 353, 393, 2600, 733, 18, "#ececec");
    } },
    base: { m: 73, ink: "#19191b", draw: (c) => {
      K.mesh(c, FIELDS.base, 2400, 1350);
      T(c, "Turn your ideas into", 332, 1897, 71, { f: "g", w: 400, ls: -0.02, fill: "#141619" });
      T(c, "Base44 lets you build fully-functional apps in minutes with just your words.", 235, 1990, 238, { f: "i", w: 400, fill: "#5b5f63" });
      R(c, 381, 410, 2600, 822, 44, "rgba(255,255,255,.4)");
      T(c, "NOT SURE WHERE TO START? TRY ONE OF THESE:", 930, 1745, 995, { f: "i", w: 500, fill: "#8d8d8d" });
    } },
    claude: { m: 75, ink: "#c6c4c1", draw: (c) => {
      K.mesh(c, FIELDS.claude, 2400, 1350);
      P(c, 1034, 221, 1, (q) => LOOK.burst(q, 46, "#cf5d49"));
      T(c, "cuh returns!", 1114, 1728, 268, { f: "r", w: 350, ls: -0.02, fill: "#b9b7ac" });
      R(c, 372, 408, 2600, 768, 62, "#292929", "#303030");
      c.strokeStyle = "#8f8f8f";
      P(c, 480, 675, 1, plus(20));
      P(c, 588, 677, 1, stroke("#2e6fb5", 5, "M-20 20L-12 -8Q-6 -20 20 -20Q14 -2 -8 0M-14 22H20"));
      T(c, "Sonnet 4.6", 1715, 1900, 675, { f: "i", w: 500, fill: "#8a8a8a" });
      for (const [x0, x1, s, lx, i] of [[603, 828, "Code", 698, "code"], [853, 1084, "Learn", 950, "cap"], [1108, 1400, "Life stuff", 1203, "cup"], [1424, 1650, "Write", 1518, "pen"], [1676, 1940, "Claude's choice", 1765, "bulb"]]) {
        const cx = (x0 + x1) / 2;
        chip(c, x0, 822, x1, 918, 18, null, "#303030", s, lx, 890, "#8d8d8d");
        P(c, lx - 45, 873, 1, stroke("#8d8d8d", 4, ICON[i]));
      }
    } },
    gemini: { m: 78, ink: "#cfcfcf", draw: (c) => {
      K.mesh(c, FIELDS.gemini, 2400, 1350);
      T(c, "Build your ideas with Gemini", 842, 1990, 264, { f: "i", w: 300, ls: -0.02, fill: "#c4c4c4" });
      const [x0] = src(390, 600), [, y0] = src(960, 414), [, y1] = src(960, 777), g = c.createLinearGradient(x0, 0, x0 + 1900, 0);
      for (const [s, v] of [[0, "#3a3672"], [0.35, "#4a47a4"], [0.6, "#2d3468"], [0.72, "#1f3a26"], [0.85, "#241e1e"], [1, "#4c1d18"]]) g.addColorStop(s, v);
      c.beginPath();
      c.roundRect(x0, y0, 2300, y1 - y0, 70);
      c.fillStyle = "#1a1a1a";
      c.fill();
      c.strokeStyle = g;
      c.lineWidth = 4.5;
      c.shadowColor = "#3b388a";
      c.shadowBlur = 16;
      c.stroke();
      c.shadowBlur = 0;
      for (const x of [480, 583]) R(c, x - 38, 638, x + 38, 718, 40, "#1f1f1f");
      P(c, 480, 677, 1, (q) => { stroke("#8b8b8b", 5, "M-15 0Q-15 15 0 15Q15 15 15 0M0 15V22")(q); q.fillStyle = "#8b8b8b"; q.beginPath(); q.roundRect(-8, -20, 16, 30, 8); q.fill(); });
      P(c, 583, 680, 1, (q) => { stroke("#a0a0a0", 5, "M-20 0A20 20 0 1 0 20 0A20 20 0 1 0 -20 0")(q); q.strokeStyle = "#a0a0a0"; plus(9)(q); });
      for (const [a, b, s, l] of [[430, 938, "Add database and auth", 527], [960, 1332, "Nano Banana 2", 1053], [1357, 2010, "Create conversational voice apps", 1448]]) {
        chip(c, a, 855, b, 955, 50, "#212121", null, s, l, 924, "#a8a8a8", { trail: 40 });
        P(c, l - 37, 908, 1, (q) => { q.fillStyle = "#413aa8"; q.beginPath(); q.roundRect(-17, -17, 34, 34, 10); q.fill(); });
      }
    } },
    code: { m: 82, ink: "#a9a9a6", draw: (c) => {
      K.mesh(c, FIELDS.code, 2400, 1350);
      R(c, 392, 560, 2600, 888, 40, "#1c1c1b");
      R(c, 392, 403, 2600, 724, 40, "#272726", "#393937");
      P(c, 447, 242, 1, (q) => LOOK.crab(q, 18.6, "#c0503f"));
      c.strokeStyle = "#777";
      P(c, 466, 655, 1, plus(20));
      P(c, 567, 656, 1, stroke("#8a8a88", 8, "M-14 0A14 14 0 1 0 14 0A14 14 0 1 0 -14 0M-8 -2L4 6"));
      T(c, "Ask", 602, 664, 670, { f: "i", w: 500, fill: "#8a8a88" });
      P(c, 697, 657, 1, stroke("#8a8a88", 3.5, ICON.chev));
      R(c, 441, 754, 773, 858, 16, null, "#363636");
      P(c, 496, 802, 1, stroke("#777", 4, "M-22 -14H-6L-1 -18H12M-22 -14V16H20V-8"));
      T(c, "Select folder", 527, 740, 823, { f: "i", w: 500, fill: "#8d8d8b" });
    } },
    lovable: { m: 84, ink: "#b9b9b9", draw: (c) => {
      K.mesh(c, FIELDS.lovable, 2400, 1350);
      R(c, 1000, -40, 1660, 24, 30, "rgba(20,24,60,.45)");
      R(c, 966, -64, 1046, -7, 26, "#5a62dc");
      T(c, "Go beyond making apps with Lovable", 1062, 1590, -26, { f: "i", w: 500, fill: "#9094ae" });
      T(c, "Build something Lovable", 731, 1905, 178, { f: "t", w: 640, ls: -0.01, fill: "#dfe0ee" });
      T(c, "Create apps and websites by chatting with AI", 864, 1885, 274, { f: "g", w: 400, fill: "#9a9ed4" });
      R(c, 373, 410, 2600, 792, 74, "#1e1d1e");
      R(c, 420, 665, 497, 745, 40, "#242124");
      c.strokeStyle = "#5c585c";
      P(c, 459, 709, 1, plus(17));
      P(c, 1708, 862, 1, (q) => { q.fillStyle = "rgba(90,40,130,.8)"; q.beginPath(); q.arc(0, 0, 11, 0, 7); q.fill(); });
    } },
    gpt: { m: 87, ink: "#c9c9c9", draw: (c) => {
      K.mesh(c, FIELDS.gpt, 2400, 1350);
      T(c, "What can I help with?", 1086, 1920, 318, { f: "i", w: 640, ls: -0.01, fill: "#cfcfcf" });
      R(c, 336, 402, 2600, 758, 80, "#2a2a2a");
      for (const [a, b, s, l] of [[385, 628, "Attach", 465], [650, 912, "Search", 744], [933, 1202, "Reason", 1027]]) chip(c, a, 608, b, 720, 56, null, "#474747", s, l, s === "Attach" ? 676 : 680, "#a2a2a2", { trail: 39 });
      c.strokeStyle = "#a2a2a2";
      P(c, 436, 659, 1, plus(12));
      P(c, 703, 664, 1, stroke("#a2a2a2", 4, ICON.globe));
      P(c, 986, 664, 1.05, stroke("#a2a2a2", 4, ICON.bulb));
      for (const [a, b, s, l, col, i] of [[487, 890, "Summarize text", 590, "#a2592c", "note"], [918, 1243, "Brainstorm", 1021, "#a08a2a", "bulb"], [1266, 1500, "Code", 1370, "#443a9a", "note"], [1525, 1880, "Surprise me", 1622, "#2f7f96", "note"]]) {
        chip(c, a, 840, b, 975, 66, null, "#3a3a3a", s, l, 924, "#7d7d7d", { trail: 33 });
        P(c, l - 42, 906, 1, (q) => {
          if (i === "bulb") return stroke(col, 7, ICON.bulb)(q);
          q.fillStyle = col;
          q.beginPath();
          q.roundRect(-23, -26, 46, 52, 9);
          q.fill();
          stroke("#1c1c1c", 5, "M-9 -8H9M-9 5H9")(q);
        });
      }
    } },
    emergent: { m: 93, ink: "#cbcbcb", draw: (c) => {
      K.mesh(c, FIELDS.emergent, 2400, 1350);
      T(c, "Bring your ideas to life", 783, 2040, 35, { f: "i", w: 660, ls: -0.02, fill: "#dadada" });
      T(c, "Describe what you want to build and watch it happen", 708, 2100, 160, { f: "i", w: 400, fill: "#939393" });
      T(c, "Mobile app", 1206, 1436, 338, { f: "i", w: 600, fill: "#b5b5b5" });
      R(c, 1470, 290, 1645, 368, 40, "#1d1d1d");
      P(c, 1507, 328, 1, (q) => { q.fillStyle = "#e6e6e6"; q.beginPath(); q.arc(0, 0, 31, 0, 7); q.fill(); });
      P(c, 1613, 330, 1, (q) => { q.fillStyle = "#4a4a4a"; q.beginPath(); q.arc(0, 0, 12, 0, 7); q.fill(); });
      T(c, "Web app", 1680, 1870, 350, { f: "i", w: 600, fill: "#5a5a5a" });
      R(c, 344, 405, 2600, 728, 34, "#1c1c1c");
      R(c, 372, 602, 954, 703, 18, "#2b2b2b");
      T(c, "Claude Opus 4.6 (Medium)", 394, 868, 666, { f: "i", w: 500, fill: "#a5a5a5" });
      P(c, 913, 655, 1, stroke("#a5a5a5", 4, ICON.up));
      for (const [a, b, y0, y1, s, l, i] of [[977, 1352, 770, 912, "AI Tracker", 1098, "list"], [1370, 1752, 762, 900, "Calculator", 1490, "grid"], [1770, 2150, 755, 890, "Generate", 1890, "note"], [1135, 1465, 925, 1066, "Expense", 1252, "note"], [1472, 1830, 915, 1052, "Checklist", 1588, "note"]]) {
        const y = (y0 + y1) / 2;
        chip(c, a, y0, b, y1, 70, "#1e1e1e", null, s, l, y + 17, "#8e8e8e", { trail: 50, w: 600 });
        P(c, l - 48, y, 1, stroke("#8e8e8e", 4.5, ICON[i]));
      }
    } },
  };
  const CUTS = [[95, "emergent"], [92, "emergent"], [89, "sky"], [86, "gpt"], [83, "lovable"], [80, "code"], [77, "gemini"], [74, "claude"], [70, "base"], [67, "emergent"], [64, "sky"], [61, "gpt"], [58, "lovable"], [54, "code"], [51, "gemini"], [48, "claude"], [45, "base"], [42, "emergent"], [38, "sky"]];
  const typed = (n) => LINE.slice(0, n < 39 ? 0 : Math.floor(1 + (n - 39) * 0.636 + 0.16));
  const SCAN = { sky: 0.037, base: 0.027, claude: 0.034, code: 0.036, lovable: 0.05 };
  LOOK.SCAN = 1;
  LOOK.TYPED = 0.9;
  LOOK.FOCUS = { c: [931, 566], m: [1.73, 8.95, 1.35, 0.97] };
  LOOK.prompt = (n, name) => {
    const u = UI[name], c = K.layer("ui", 2400, 1350), far = K.layer("far", 2400, 1350), z = zoom(n) / zoom(u.m);
    for (const g of [c, far]) {
      g.save();
      g.translate(PAD[0] + Z[0], PAD[1] + Z[1]);
      g.scale(z, z);
      g.translate(-Z[0], -Z[1]);
    }
    const blit = c.drawImage.bind(c);
    c.drawImage = (im, ...a) => {
      const k = a.length === 4 ? 0 : 4;
      if (a[k + 2] !== 2400) return blit(im, ...a);
      const crop = k ? a.slice(0, 4) : [0, 0, im.width, im.height];
      for (const [mx, my] of [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1], [0, 0]]) {
        far.save();
        far.translate(960 + mx * 2400, 540 + my * 1350);
        far.scale(mx ? -1 : 1, my ? -1 : 1);
        far.drawImage(im, ...crop, -1200, -675, 2400, 1350);
        far.restore();
      }
    };
    LIT = name === "base" || name === "sky";
    turn = 0;
    fix = NUDGE[name] || [];
    ink = INK[name] || [];
    u.draw(c);
    delete c.drawImage;
    for (const g of [far, c]) {
      g.restore();
    }
    let x = G.run("over", [G.run("lens", G.up("far", far.canvas), { k: KL, pad: PAD }), G.run("curve", G.up("ui", c.canvas), { lens: LOOK.CURVE, pad: PAD })]);
    x = G.run("defocus", x, { c: LOOK.FOCUS.c, m: LOOK.FOCUS.m });
    x = G.run("light", x, { g: LIGHT[name] });
    const k = K.layer("typed"), w = 1005.4 * zoom(n), mid = 960.5 - 18 * zoom(n);
    const q = K.fit(k, LINE, mid - w / 2, mid + w / 2, { f: "g", w: 500 });
    k.globalAlpha = Math.min(1, INK[name]?.[0] ?? 1);
    K.text(k, typed(n), q.x, 564, { f: "g", w: 500, size: q.size, fill: u.ink });
    return G.run("crt", G.run("over", [x, G.run("defocus", G.up("typed", k.canvas), { c: [960, 540], m: [LOOK.TYPED, 0, 1, 1], off: [0, 24 * (zoom(n) - 1)] })]), { amp: (SCAN[name] ?? 0.034) * LOOK.SCAN, lens: LOOK.CURVE });
  };
  const cell = [33.04, 33.04];
  LOOK.glyph = (x, o = {}) => G.run("glyph", x, { cell, org: [0, 0], lw: 3.2, gain: 1, base: 0.02, flipd: 0, th: LOOK.STEPS, ...o });
  K.scene(38, 96, (c, n) => {
    if ((n < 45 && n !== 39) || n === 95) return LOOK.cells("a", n);
    return LOOK.prompt(n, n === 96 ? "base" : CUTS.find(([k]) => n >= k)[1]);
  });
  K.scene(97, 97, (c, n) => LOOK.cells("a", n));
})();
