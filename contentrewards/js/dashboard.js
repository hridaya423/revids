(() => {
  const RISE = [26, 17, 10, 6, 3.5, 2, 1, 0], SHOW = [0.35, 0.7, 0.85, 0.93, 0.97, 1];
  const INK = "#e6e2da", DIM = "#8f8f8a", MID = "#b9b7b1";
  const rounded = (c, pts, r, color, w) => {
    c.beginPath();
    c.moveTo(...pts[0]);
    for (let i = 1; i < pts.length - 1; i++) c.arcTo(...pts[i], ...pts[i + 1], r);
    c.lineTo(...pts[pts.length - 1]);
    c.strokeStyle = color;
    c.lineWidth = w;
    c.lineJoin = "round";
    c.stroke();
  };
  const box = (c, x, y, w, h, r, fill, stroke, lw = 2) => {
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); }
  };
  const edge = (c, x0, x1) => {
    const g = c.createLinearGradient(x0, 0, x1, 0);
    g.addColorStop(0, "#2a2c26"); g.addColorStop(0.4, "#3a3c36"); g.addColorStop(1, "#1e1f1b");
    return g;
  };
  const inter = (c, s, x, y, size, fill, o = {}) => K.text(c, s, x, y, { f: "s", w: 400, size, ls: 0, fill, ...o });
  const rise = (c, u, at, fn) => {
    const k = Math.floor(u - at);
    if (k < 0) return;
    c.save();
    c.globalAlpha *= SHOW[k] ?? 1;
    fn(RISE[k] || 0);
    c.restore();
  };
  const tick = (c, x, y, r, color) => {
    c.fillStyle = color;
    c.beginPath();
    c.arc(x, y, r, 0, 7);
    c.fill();
    c.strokeStyle = "#1a1512";
    c.lineWidth = r * 0.2;
    c.lineCap = c.lineJoin = "round";
    K.poly(c, [[x - r * 0.36, y + r * 0.04], [x - r * 0.08, y + r * 0.3], [x + r * 0.38, y - r * 0.28]]);
    c.stroke();
  };
  const SWEEP = [[0, 8], [1, 28], [2, 95], [3, 165], [4, 205], [5, 231], [6, 250], [7, 264], [9, 281], [12, 297], [16, 306]];
  const RAD = [[0, 185], [1, 193], [3, 209], [5, 217], [9, 228], [12, 229.5]];
  const page = (c, u, lx = 1) => {
    c.fillStyle = "#060604";
    c.fillRect(-200, -900, 762, 3600);
    c.fillStyle = "#1b1b18";
    c.fillRect(561, -900, 2, 3600);
    box(c, -60, -34, 586, 106, 26, "#131411");
    [["Dashboard", 149, -84], ["Campaigns", 156, 23, INK], ["Submissions", 183, 222], ["Creators", 108, 330], ["Payouts", 94, 438], ["Balances", 112, 546], ["Analytics", 114, 654], ["Messages", 136, 852], ["Community", 160, 960], ["Notifications", 183, 1068]].forEach(([s, x, y, k]) => inter(c, s, x, y + 14, 41, k || "#b4b2ac", { right: true }));
    inter(c, "Communication", 88, 776, 31, DIM, { right: true });
    box(c, 624, -230, 804, 257, 44, "#0e0f0c", "#23241f");
    box(c, 1451, -230, 804, 257, 44, "#0e0f0c", "#23241f");
    inter(c, "95%", 661, -79, 40, INK);
    inter(c, "36.9%", 1486, -79, 40, INK);
    inter(c, "1,936 filled", 1387, -79, 35.5, "#12a271", { right: true });
    inter(c, "Fill rate", 661, -18, 35, "#a5a49e");
    inter(c, "Approval rate", 1485, -18, 35, "#a5a49e");
    inter(c, "3,000 total", 1386, -18, 35.5, "#a5a49e", { right: true });
    box(c, 624, -420, 90, 90, 20, "#131411");
    inter(c, "Clipping campaigns", 640, -300, 44, INK);
    inter(c, "Content Rewards", 60, -300, 44, INK);
    box(c, 624, 78, 3000, 694, 44, "#0b0b09", edge(c, 624, 1900));
    K.text(c, "Health", 673, 154, { f: "s", w: 400, size: 34, ls: K.track([[0, 0.32], [1, 0.26], [3, 0.09], [5, 0.045], [9, 0.015], [12, 0]], u), fill: "#a8a7a1" });
    const r = K.track(RAD, u), sw = (K.track(SWEEP, u) * Math.PI) / 180, cy = 455 + (r - 217) * 0.02;
    c.lineCap = "round";
    c.lineWidth = 12;
    c.strokeStyle = "#11241b";
    c.beginPath(); c.arc(896, cy, r - 6, 0, 7); c.stroke();
    c.strokeStyle = "#11ad80";
    c.beginPath(); c.arc(896, cy, r - 6, -Math.PI / 2, -Math.PI / 2 + sw); c.stroke();
    if (u >= 0.5) K.text(c, "76", 896, cy + 46 + K.track([[0.6, 48], [1, 38], [2, 14], [3, 3], [4, 0]], u), { f: "g", w: 500, size: 148, ls: -0.04, center: true, fill: "#ebe5db" });
    rise(c, u, 1.5, (d) => inter(c, "Healthy", 896, cy + 106 + d, 36, "#11a87c", { center: true }));
    const gap = K.track([[0, 86], [3, 92], [5, 94.6], [12, 98.4]], u);
    ["Fill rate", "Engagement", "Approval rate", "CPM efficiency", "Creator quality"].forEach((s, i) => {
      const y = 492 + (i - 2) * gap + K.track([[0, 45], [0.6, 34], [1, 27], [2, 10], [3, 2], [4, 0]], u);
      if (i < 4) { c.fillStyle = "#171814"; c.fillRect(1190, y + 32, 2400, 2); }
      if (u >= 3 - i - 0.6) inter(c, s, 1187, y, 42, INK);
    });
    ["40%", "15%", "20%", "10%", "15%"].forEach((s, i) => inter(c, s, 2118, 484 + (i - 2) * gap + 50, 40, "#7d7c77"));
    box(c, 624, 822, 3000, 1130, 44, "#0b0b09", edge(c, 624, 1900));
    box(c, 676, 868, 656, 96, 24, "#12130f");
    box(c, 676, 868, 380, 96, 24, "#191a16");
    if (u > 0.3) inter(c, "Daily performance", 716, 931 + K.track([[0.6, 36], [1, 23], [2, 8], [3, 2], [5, 0]], u), 36, INK);
    inter(c, "Cumulative", 1106, 930, 36, MID);
    const pill = (x0, x1, bg, cx, dot) => { box(c, x0, 1015, x1 - x0, 72, 36, bg); tick(c, cx, 1051, 21, dot); };
    pill(671, 960, "#0d1a20", 706, "#4ba4c6");
    pill(986, 1320, "#211a1b", 1021, "#e4c1cb");
    pill(1345, 1706, "#1b1624", 1380, "#c9a3dc");
    pill(1735, 2115, "#27170b", 1766, "#e0913e");
    const pair = (at, a, xa, b, xb, col) => {
      rise(c, u, at, (d) => inter(c, a, xa, 1064 + d, 35, "#dcd9d1"));
      rise(c, u, at - 1.2, (d) => inter(c, b, xb, 1064 + d, 35, col));
    };
    pair(8, "Clicks", 746, "1,2M", 860, "#3f9cc4");
    pair(5, "Visitors", 1057, "48,2K", 1194, "#e2b3c3");
    pair(3, "Conv. rate", 1417, "4.8%", 1597, "#ad8ac6");
    pair(2.6, "Conversions", 1802, "3,1K", 2022, "#c97324");
    ["100k", "75k", "50k", "25k", "10k", "0"].forEach((s, i) => inter(c, s, 729, 1186 + 120.5 * i, 29.5, "#8a8984", { right: true }));
    ["Jan 9", "Jan 12", "Jan 15", "Jan 18", "Jan 21", "Jan 24"].forEach((s, i) => inter(c, s, 800 + 300 * i, 1826, 30, "#8a8984", { center: true }));
    const L = {
      "#dd9026": [[600, 1106], [831, 930], [1052, 990], [1283, 1180], [1511, 896], [1734, 1088], [1960, 780], [2180, 900]],
      "#1f80b0": [[600, 1125], [831, 1036], [1052, 1082], [1283, 1118], [1511, 852], [1734, 1066], [1960, 890], [2180, 960]],
      "#d98bab": [[600, 1175], [831, 1130], [1052, 1165], [1283, 904], [1511, 725], [1734, 938], [1960, 800], [2180, 960]],
      "#b78fd6": [[600, 893], [831, 1000], [1052, 1012], [1283, 1182], [1511, 892], [1734, 970], [1960, 1075], [2180, 960]],
    };
    const g = K.layer("dashlines", 2400, 1400);
    for (const k in L) rounded(g, L[k].map(([x, y]) => [x, y - 0]), 60, k, 3);
    g.globalCompositeOperation = "destination-in";
    const f = g.createLinearGradient(610, 0, 740, 0);
    f.addColorStop(0, "rgba(0,0,0,0)"); f.addColorStop(1, "#000");
    g.fillStyle = f;
    g.fillRect(0, 0, 2400, 1400);
    c.drawImage(g.canvas, 301, 588, 2400 * lx, 1400);
  };
  const back = (c) => {
    K.panelBg(c);
    const g = c.createLinearGradient(0, 0, 1920, 0);
    g.addColorStop(0, "rgba(0,0,0,.35)"); g.addColorStop(0.3, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, 1920, 1080);
  };
  const cam = (c, s, tx, ty, fn) => { c.save(); c.setTransform(s, 0, 0, s, tx, ty); fn(); c.restore(); };
  const AT = [[251, -447], [252, -190], [253, -113.5], [254, -68.9], [255, -38.8], [256, -15.7], [257, 0], [258, 13.6], [259, 29], [260, 44.3], [261, 62.3], [262, 85], [263, 115.1], [264, 156.9], [265, 315]];
  const BT = { 268: [1, 0, 0], 269: [1.0191, 27.5, 24.4], 270: [1.0588, 5, 25.8], 271: [1.117, -58.2, 13.8], 272: [1.1939, -157.5, -7.8], 273: [1.2801, -274.8, -33.9], 274: [1.3619, -385.5, -58.5], 275: [1.4289, -471.1, -77.8], 276: [1.4789, -526.4, -89.3], 277: [1.5134, -552.1, -91.2], 278: [1.5354, -549.1, -79.9], 279: [1.5469, -512.2, -45.8] };
  K.dashEcho = (c) => { back(c); cam(c, 1, 0, -190, () => { page(c, 3); c.fillStyle = "#0b0b09"; c.beginPath(); c.arc(896, 455, 150, 0, 7); c.fill(); }); return [["max", 0, 31]]; };
  K.scene(251, 265, (c, n) => {
    back(c);
    cam(c, 1, 0, K.track(AT, n), () => page(c, n - 252));
    if (n <= 252 || n === 265) return [["max", 0, 31]];
  }, { grain: 0.8 });
  K.scene(266, 267, (c, n) => {
    back(c);
    cam(c, 1, n === 266 ? 0 : -460, n === 266 ? 312 : -756, () => page(c, n === 266 ? 14 : -0.5, n === 266 ? 1 : 0.97));
    return [["max", 0, 31]];
  }, { grain: 0.8 });
  K.scene(268, 279, (c, n) => {
    back(c);
    const [s, x, y] = BT[n];
    cam(c, s, -301 * s + x, -588 * s + y + K.track([[268, 0], [271, 30], [274, 49], [277, 60], [279, 66]], n), () => page(c, n - 267.4));
  }, { grain: 0.8 });

  K.scene(280, 280, (c) => {
    back(c);
    c.fillStyle = "#11120f";
    c.fillRect(0, 382, 1708, 4);
    const t = (s, x, w, fill = INK) => inter(c, s, x + w / 2, 527, 48, fill, { center: true });
    box(c, -160, 428, 355, 165, 70, "#171814");
    t("Edit", 30, 100);
    box(c, 235, 428, 356, 165, 70, "#171814");
    t("Top up", 235, 356);
    box(c, 632, 428, 540, 165, 70, "#ebe6dc");
    box(c, 1208, 428, 412, 165, 70, "#9a6fd0");
    t("Boost", 1300, 320);
    c.fillStyle = INK;
    K.poly(c, [[1300, 482], [1274, 516], [1296, 516], [1290, 540], [1320, 504], [1298, 504]], true);
    c.fill();
    return [["max", 0, 31]];
  }, { grain: 0.8 });

  const inv = (s, tx, ty) => ([x, y]) => [(x - tx) / s, (y - ty) / s];
  const T288 = inv(1.0436, -9.3, 447.3), T290 = inv(1.0546, 3.9, 649.4);
  const join = (a, b) => K.smooth([...a.map(T288), ...b.map(T290)], 5);
  const LINES = [
    ["#dd9026", join([[-120, 460], [0, 591], [30, 624], [60, 657], [90, 689], [120, 721], [150, 743], [180, 755], [210, 755], [240, 749], [270, 732], [300, 697], [330, 657], [390, 575], [450, 494], [480, 452], [510, 417], [540, 399], [570, 391], [600, 392], [630, 401], [660, 423], [690, 462], [720, 504], [750, 546], [780, 590], [810, 630]], [[925, 948], [965, 981], [1005, 993], [1045, 988], [1100, 962], [1160, 920]])],
    ["#1f80b0", join([[-120, 795], [0, 819], [60, 833], [120, 849], [150, 855], [180, 857], [210, 850], [240, 833], [270, 802], [300, 767], [360, 696], [420, 628], [480, 558], [510, 524], [540, 501], [570, 491], [600, 489], [630, 496], [660, 513], [690, 540], [750, 596], [810, 654]], [[930, 935], [965, 958], [1005, 966], [1045, 960], [1100, 930], [1160, 885]])],
    ["#d98bab", join([[-120, 830], [0, 880], [60, 908], [120, 936], [150, 951], [180, 962], [210, 963], [240, 956], [270, 941], [330, 903], [390, 865], [450, 824], [510, 787], [570, 747], [600, 731], [630, 719], [690, 694], [750, 669], [810, 644], [870, 620]], [[1005, 789], [1050, 766], [1110, 730], [1170, 700]])],
    ["#a784c4", join([[-120, 985], [0, 948], [60, 931], [120, 913], [150, 904], [180, 893], [210, 894], [240, 897], [330, 935], [390, 958], [450, 984], [510, 1009], [540, 1019], [570, 1020], [600, 1013], [630, 994], [660, 972], [690, 941], [750, 884], [810, 832]], [[930, 964], [975, 922], [1005, 905], [1050, 885], [1110, 850], [1170, 820]])],
  ];
  const CT = { 281: [1, -18, -233], 282: [1, 0, 0], 283: [1.0007, 11.5, 136.8], 284: [1.0006, 20.9, 229.5], 285: [1.0006, 29.3, 298.7], 286: [1.018, 10.7, 342.8], 287: [1.0344, -5.5, 388.9], 288: [1.0436, -9.3, 447.3], 289: [1.0546, 3.9, 530], 290: [1.0546, 3.9, 649.4], 291: [1.0546, 30, 858] };
  const CE = [[282, -100], [283, 20], [284, 179], [285, 400], [286, 602], [287, 745], [288, 863], [289, 955], [290, 1032], [291, 1100]];
  K.scene(281, 291, (c, n) => {
    back(c);
    const [s, tx, ty] = CT[n];
    cam(c, s, tx, ty, () => {
      box(c, -1400, -780, 3090, 1610, 62, "#0d0e0b", edge(c, 200, 2600), 3);
      box(c, 1041, -670, 575, 121, 60, "#151612", "#20211d");
      inter(c, "Last 30 days", 1166, -590, 55, INK);
      c.strokeStyle = INK; c.lineWidth = 4;
      c.strokeRect(1092, -632, 38, 40);
      K.poly(c, [[1520, -618], [1534, -604], [1548, -618]]); c.stroke();
      box(c, 1280, 680, 217, 110, 55, "#141511");
      c.fillStyle = "#4b4b46";
      c.fillRect(1386, -305, 3.5, 985);
      [["Jan 27", 56], ["Jan 30", 525], ["Feb 2", 979], ["Feb 5", 1444]].forEach(([q, x]) => inter(c, q, x, 746, 45, "#b0afa9", { right: true }));
      ["0.0%", "1.0%", "2.0%", "4.0%", "6.0%", "8.0%"].forEach((q, i) => inter(c, q, 1614, (n < 283 ? 699 - 181 * i : 679 - 178 * i), 44.5, "#bd9bd0", { right: true }));
      const sh = K.track([[283, -130], [284, -100], [285, -75], [286, -50], [287, -22], [288, 0], [289, 6], [290, 12]], n), e = K.track(CE, n) - sh, g = K.layer("clines", 1920, 1500);
      g.translate(200, 700);
      LINES.forEach(([col, p]) => K.line(g, K.cut(p, e), col, 5));
      g.globalCompositeOperation = "destination-in";
      const f = g.createLinearGradient(e - 60, 0, e, 0);
      f.addColorStop(0, "#000"); f.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = f;
      g.fillRect(-200, -700, 1920, 1500);
      c.drawImage(g.canvas, -200 + sh, -700);
    });
    if (n === 281 || n === 291) return [["max", 0, 31]];
  }, { grain: 0.8 });
})();
