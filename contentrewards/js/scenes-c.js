(() => {
  const CREAM = "#e8e5de", DARK = "#030302";
  const GEIST = { f: "g", w: 500, ls: -0.03 };

  const grids = {};
  const backdrop = (c, n, gain = 1) => {
    const b = BACKDROPS[n], S = 8;
    if (!grids[n]) {
      const raw = atob(b.d), k = K.canvas(b.w * S, b.h * S), g = k.getContext("2d"), id = g.createImageData(k.width, k.height);
      for (let y = 0; y < k.height; y++)
        for (let x = 0; x < k.width; x++) {
          const u = K.clamp((x + 0.5) / S - 0.5, 0, b.w - 1), v = K.clamp((y + 0.5) / S - 0.5, 0, b.h - 1);
          const i = Math.min(b.w - 2, u | 0), j = Math.min(b.h - 2, v | 0), p = u - i, q = v - j, o = (j * b.w + i) * 3, r = b.w * 3, d = (y * k.width + x) * 4;
          for (let e = 0; e < 3; e++) {
            const a = raw.charCodeAt(o + e) * (1 - p) + raw.charCodeAt(o + 3 + e) * p, z = raw.charCodeAt(o + r + e) * (1 - p) + raw.charCodeAt(o + r + 3 + e) * p;
            id.data[d + e] = (a * (1 - q) + z * q) / b.g * gain + K.rand(x, y, n + e) - 0.5;
          }
          id.data[d + 3] = 255;
        }
      g.putImageData(id, 0, 0);
      grids[n] = k;
    }
    c.imageSmoothingQuality = "high";
    c.drawImage(grids[n], 0, 0, 1920, 1080);
  };

  const ICON = {
    heart: (c) => { c.moveTo(63.5, 105); c.bezierCurveTo(50, 95, 5.5, 66, 5.5, 37); c.bezierCurveTo(5.5, 17, 20, 5.5, 35, 5.5); c.bezierCurveTo(48, 5.5, 57, 13, 63.5, 22); c.bezierCurveTo(70, 13, 79, 5.5, 92, 5.5); c.bezierCurveTo(107, 5.5, 121.5, 17, 121.5, 37); c.bezierCurveTo(121.5, 66, 77, 95, 63.5, 105); c.closePath(); },
    comment: (c) => { c.arc(54, 54, 48.5, 0.62, 5.93 + 0.0, false); c.arc(54, 54, 48.5, 5.93, 6.9, false); c.moveTo(93.5, 82); c.lineTo(104, 104.5); c.lineTo(80, 95.2); c.arc(54, 54, 48.5, 1.0, 1.2, false); },
    bookmark: (c) => { c.moveTo(5.5, 14); c.quadraticCurveTo(5.5, 5.5, 14, 5.5); c.lineTo(78, 5.5); c.quadraticCurveTo(86.5, 5.5, 86.5, 14); c.lineTo(86.5, 104.5); c.lineTo(46, 72); c.lineTo(5.5, 104.5); c.closePath(); },
    send: (c) => { c.moveTo(9, 5.5); c.lineTo(115, 5.5); c.quadraticCurveTo(119, 5.5, 117, 9); c.lineTo(64, 102); c.quadraticCurveTo(61, 106, 59.5, 101); c.lineTo(46, 47); c.lineTo(6.5, 10); c.quadraticCurveTo(4, 5.5, 9, 5.5); c.moveTo(46, 47); c.lineTo(114, 8); },
  };
  const NAMES = ["heart", "comment", "bookmark", "send"], WIDTH = [127, 110, 92, 124];
  const X = [273.5, 641, 1010, 1353.5];
  // per frame: icon top y x4, then [label, x0, x1, baseline] x4, optional icon x overrides
  const ROWS = {
    303: [[206, 206, 206, 160], [["59K", 440, 586, 243]]],
    304: [[318, 290, 291, 244], [["71K", 452, 573, 331], ["35K", 791, 937, 326]]],
    305: [[364, 353, 325, 279], [["82K", 438, 586, 407], ["47K", 793, 931, 367], ["59K", 1153, 1298, 361]]],
    306: [[396, 389, 377, 303], [["94K", 439, 585, 462], ["59K", 791, 936, 431], ["71K", 1163, 1285, 391], ["35K", 1512, 1659, 385]]],
    307: [[420, 414, 407, 370], [["106K", 422, 603, 496], ["71K", 801, 923, 479], ["82K", 1151, 1298, 449], ["47K", 1515, 1654, 409]]],
    308: [[438, 434, 428, 404], [["118K", 434, 590, 519], ["82K", 789, 936, 510], ["94K", 1152, 1298, 494], ["59K", 1514, 1659, 463]]],
    309: [[452, 449, 445, 428], [["130K", 421, 604, 536], ["94K", 790, 935, 530], ["106K", 1134, 1315, 522], ["71K", 1523, 1646, 505]]],
    310: [[465, 463, 460, 448], [["141K", 434, 591, 549], ["106K", 772, 953, 547], ["118K", 1147, 1303, 541], ["82K", 1512, 1659, 532]]],
    311: [[477, 476, 474, 466], [["153K", 422, 602, 563], ["118K", 785, 941, 561], ["130K", 1133, 1316, 558], ["94K", 1513, 1658, 552]]],
    312: [[489, 489, 487, 482], [["165K", 423, 601, 575], ["130K", 771, 954, 574], ["141K", 1146, 1303, 572], ["106K", 1495, 1676, 569]]],
    313: [[538, 538, 538, 536], [["188K", 403, 581, 623], ["153K", 752, 930, 623], ["165K", 1116, 1293, 623], ["130K", 1474, 1654, 622]], [256, 620, 990, 1333]],
    315: [[596, 595, 595, 594], [["200K", 352, 559, 680], ["165K", 717, 895, 680], ["177K", 1087, 1250, 679], ["141K", 1452, 1607, 680]], [217, 584, 954.5, 1297]],
  };
  const row = (c, n, ink) => {
    const [ys, labels, xs = X] = ROWS[n];
    NAMES.forEach((k, i) => {
      c.save();
      c.translate(xs[i], ys[i]);
      c.beginPath();
      ICON[k](c);
      c.strokeStyle = ink;
      c.lineWidth = 11;
      c.lineJoin = c.lineCap = "round";
      c.stroke();
      c.restore();
    });
    labels.forEach(([s, a, b, y]) => K.fitText(c, s, a, b, y, { ...GEIST, fill: ink }));
  };
  K.scene(303, 315, (c, n) => {
    const k = n === 314 ? 313 : n;
    backdrop(c, k);
    if (k === 313) {
      const g = K.layer("icons");
      row(g, 313, CREAM);
      c.globalAlpha = 0.2;
      c.drawImage(g.canvas, -42, 0);
      c.globalAlpha = 0.12;
      c.drawImage(g.canvas, 46, 0);
      c.globalAlpha = 1;
      c.drawImage(g.canvas, 0, 0);
      return [["mottle", 0.5, 14, 0.2, 0.2], ["dash", 0.1, 8, 50, 12, 1]];
    }
    row(c, n, n === 304 || n === 315 ? DARK : CREAM);
  }, { grain: 0.8 });

  const upto = (p, x) => p.filter((q) => q[0] <= x), from = (p, x) => p.filter((q) => q[0] >= x - 8);
  const RED = "#a71f03", CREAMY = "#ebc49c";
  const END = { 320: 0, 321: 93, 322: 130, 323: 190, 324: 310, 325: 462, 327: 690, 329: 530, 330: 690, 331: 886, 332: 1054, 333: 1202, 334: 9999, 335: 9999, 336: 1258, 337: 1273, 338: 1273, 339: 1340, 340: 1565, 345: 1740, 347: 1470, 350: 1480, 351: 1280, 356: 9999 };
  const curve = (c, n, o = {}) => {
    const p = CURVES[n], e = END[n] ?? -99, w = o.w || 15;
    if (o.blur) c.filter = `blur(${o.blur}px)`;
    K.line(c, from(p, e), o.thin || RED, w);
    c.filter = "none";
    if (e < 1) return;
    const t = K.cut(p, e);
    c.save();
    c.globalCompositeOperation = "lighter";
    c.filter = "blur(9px)";
    K.line(c, t, o.halo || "rgba(150,82,40,.5)", 60);
    c.restore();
    c.save();
    c.filter = "blur(1.2px)";
    K.line(c, t, o.tube || CREAMY, o.tw || 44);
    if (o.core !== null) K.line(c, t, o.core || RED, o.cw || 17);
    c.restore();
  };
  // label, x0, x1, baseline
  const LABEL = {
    316: [["100", 426, 606, 389]], 317: [["100", 118, 296, 825], ["140", 1804, 1980, 568]], 318: [["100", -4, 174, 1003], ["210", 920, 1080, 3], ["140", 1690, 1858, 746]],
    319: [], 320: [], 321: [], 322: [], 323: [], 324: [], 325: [],
    326: [["210", 437, 638, 322]], 327: [["210", 279, 479, 239], ["140", 1184, 1390, 1099]], 328: [["210", -30, 146, 23]], 329: [["140", 680, 888, 795]],
  };
  const labels = (c, n, ink, o = {}) => (LABEL[n] || []).forEach(([s, a, b, y]) => K.fitText(c, s, a, b, y, { ...GEIST, fill: ink, ...o }));
  Object.assign(LABEL, window.LABELS || {});
  const vhs = (amt = 0.4) => [["mottle", amt, 13, 0.14, 0.9], ["tone", -0.1, 0, 1.12, 0]];

  K.need(326, "assets/flashC.webp");
  K.scene(316, 340, (c, n) => {
    const k = n === 338 ? 337 : n;
    if (n === 326) {
      c.drawImage(K.image("assets/flashC.webp").im, 0, 0, 1920, 1080);
      K.line(c, CURVES[326], "rgba(196,52,12,.92)", 17);
      K.line(c, K.cut(CURVES[326], 620), "rgba(240,150,90,.35)", 34);
      labels(c, 326, CREAM);
      return [["mottle", 0.2, 9, 0.12, 0.2]];
    }
    if (n === 328) {
      c.fillStyle = "#edebe2";
      c.fillRect(0, 0, 1920, 1080);
      ["#a3a19a", "#55534f", "#040403"].forEach((ink, i) => {
        c.beginPath();
        INKBLOT[i].forEach((q) => { for (let j = 0; j < q.length; j += 2) j ? c.lineTo(q[j], q[j + 1]) : c.moveTo(q[0], q[1]); c.closePath(); });
        c.fillStyle = ink;
        c.fill("evenodd");
      });
      return;
    }
    backdrop(c, k);
    if (n === 316) { curve(c, n, { thin: "#e5e2da", w: 15 }); labels(c, n, DARK); return; }
    if (n === 327 || n === 340) {
      curve(c, n, { thin: "#e7e2da", w: n === 340 ? 21 : 17, blur: n === 340 ? 4 : 0, tube: "#e8e3d7", tw: n === 340 ? 47 : 43, core: null, halo: "rgba(120,112,106,.35)" });
      if (n === 327) return labels(c, n, DARK) && undefined;
      LABEL[340].forEach(([s, a, b, y]) => {
        c.save();
        c.filter = "blur(5px)";
        K.fitText(c, s, a + 5, b + 5, y + 2, { ...GEIST, fill: null, stroke: "rgba(215,208,200,.75)", lw: 9 });
        c.restore();
        K.fitText(c, s, a, b, y, { ...GEIST, fill: "#080806" });
      });
      return;
    }
    if (n === 317) {
      const g = c.createLinearGradient(0, 0, 1920, 0);
      [[0, "#e6d4d0"], [0.06, "#c2300c"], [0.14, "#ece8e2"], [0.26, "#ece8e2"], [0.3, "#c8481a"], [0.36, "#c8481a"], [0.4, "#e8ddd6"], [0.72, "#ece2de"], [0.8, "#c04a18"], [0.86, "#c2380e"], [0.94, "#e6c8a8"], [1, "#b02a08"]].forEach(([q, s]) => g.addColorStop(q, s));
      K.line(c, CURVES[317], g, 12);
      labels(c, n, CREAM);
      return vhs();
    }
    curve(c, k);
    labels(c, k, CREAM);
    if ([329, 337, 338, 339].includes(n)) {
      if (n === 329) { c.globalAlpha = 0.25; c.translate(-28, 0); labels(c, 329, CREAM); c.translate(48, 0); labels(c, 329, CREAM); }
      if (n === 339) { c.globalAlpha = 0.18; c.translate(48, 0); c.beginPath(); c.rect(1300, 100, 400, 200); c.clip(); labels(c, 339, CREAM); }
      return vhs(0.4);
    }
  }, { grain: 0.9 });

  K.scene(341, 344, (c, n) => {
    if (n === 341) return;
    const [s, a, b] = { 342: ["13B", 842, 1131], 343: ["23B", 815, 1155], 344: ["29B", 804, 1155] }[n], o = { ...GEIST, ls: -0.045 };
    const q = K.fit(c, s, a, b, o);
    c.save();
    c.beginPath();
    c.rect(b + 4, 400, 600, 300);
    c.clip();
    [[122, 0.2], [234, 0.1]].forEach(([d, h]) => K.text(c, s, q.x + d, 611, { ...o, size: q.size, fill: "#010101", stroke: `rgba(150,160,152,${h})`, lw: 5 }));
    c.restore();
    K.text(c, s, q.x, 611, { ...o, size: q.size, fill: "#e3ded5" });
    return [["mottle", 0.22, 16, 0.12, 0.1], ["vhs", 1, 0, 0, 0, 0.05, 0.2, 0, 0.08, 0.05, 0, 0.6, 0.97]];
  }, { grain: 0.4 });

  const COUNT = { 345: ["47K", 379, 1530], 347: ["71K", 443, 1459], 349: ["94K", 342, 1572], 351: ["118K", 320, 1595], 353: ["141K", 313, 1598], 355: ["165K", 213, 1700] };
  const PLATE = { 346: ["A", 0, 28], 348: ["A", 396, 0], 349: ["A", 620, 120], 352: ["B", 864, 4], 353: ["B", 580, 0], 354: ["B", 292, 0], 355: ["B", 0, 4] }, SIZE = { A: [2540, 1200], B: [2784, 1084] };
  Object.entries(PLATE).forEach(([n, [p]]) => K.need(n, `assets/flash${p}.webp`));
  [166, 169, 170].forEach((n) => K.need(n, "assets/flashB.webp"));
  const big = (c, n, fill) => {
    const [s, a, b] = COUNT[n % 2 ? n : n - 1];
    const o = { f: "g", w: 500, size: 747, ls: { "47K": -0.1, "71K": -0.096, "94K": -0.092, "165K": -0.084 }[s] ?? -0.09, fill };
    K.font(c, "g", 500, 747, o.ls);
    K.text(c, s, a + c.measureText(s).actualBoundingBoxLeft, 802, o);
  };
  K.count = big;
  const soft = (c, n) => {
    if (!CURVES[n]) return;
    const p = CURVES[n];
    c.save();
    c.globalCompositeOperation = "screen";
    c.filter = "blur(34px)";
    K.line(c, p, "rgba(130,134,126,.62)", 120);
    c.restore();
    c.save();
    c.filter = "blur(4px)";
    K.line(c, p, "rgba(208,201,193,.9)", 58);
    K.line(c, p, "rgba(152,146,141,.85)", 18);
    c.restore();
  };
  const flash = (c, n) => {
    const [p, x, y] = PLATE[n], [w, h] = SIZE[p];
    c.imageSmoothingQuality = "high";
    const im = K.image(`assets/flash${p}.webp`).im, d = DRIFT[n], k = im.width / w;
    c.drawImage(im, -x, -y, w, h);
    for (let j = 0; j < 7; j++)
      for (let i = 0; i < 12; i++) {
        const dx = d[(j * 12 + i) * 2], dy = d[(j * 12 + i) * 2 + 1];
        if (dx || dy) c.drawImage(im, (x + dx + i * 160) * k, (y + dy + j * 160) * k, 160 * k, 160 * k, i * 160, j * 160, 160, 160);
      }
    c.save();
    c.globalCompositeOperation = "multiply";
    c.fillStyle = "#fff6ee";
    c.fillRect(0, 0, 1920, 1080);
    c.restore();
    soft(c, n);
    c.save();
    c.filter = "blur(3px)";
    labels(c, n, "#d8d2c9");
    c.restore();
  };
  K.scene(345, 356, (c, n) => {
    if (PLATE[n]) { flash(c, n); big(c, n, "#e6e0d5"); return; }
    backdrop(c, n);
    if (n === 356) {
      c.save();
      c.globalCompositeOperation = "soft-light";
      c.globalAlpha = 0.4;
      c.transform(0.945, 0.326, -0.326, 0.945, 0, 0);
      for (let i = -14; i < 22; i++) { const b = c.createLinearGradient(0, i * 64, 0, i * 64 + 64); ["255,40,60", "255,190,40", "40,230,70", "40,120,255", "190,40,230", "255,40,60"].forEach((h, j) => b.addColorStop(j / 5, `rgb(${h})`)); c.fillStyle = b; c.fillRect(-400, i * 64, 2800, 65); }
      c.restore();
      c.save();
      c.globalCompositeOperation = "screen";
      c.filter = "blur(26px)";
      K.line(c, CURVES[356], "rgba(190,176,168,.8)", 100);
      c.filter = "blur(4px)";
      K.line(c, CURVES[356], "#e1dbd0", 56);
      c.restore();
      c.save();
      c.filter = "blur(2px)";
      labels(c, n, CREAM);
      c.restore();
      c.save();
      c.translate(-26, 0);
      big(c, 355, "#ece8e0");
      c.restore();
      const q = K.layer("digits");
      big(q, 355, "#040404");
      q.globalCompositeOperation = "source-atop";
      q.filter = "blur(9px)";
      for (let i = 0; i < 90; i++) {
        const v = 40 + 150 * K.rand(i, 1);
        q.fillStyle = `rgba(${v},${v * 0.92},${v},${0.55 * K.rand(i, 7) ** 2})`;
        q.fillRect(210 + 1500 * K.rand(i, 2), 260 + 540 * K.rand(i, 3), 30 + 90 * K.rand(i, 4), 20 + 70 * K.rand(i, 5));
      }
      c.drawImage(q.canvas, 0, 0);
      return [["mottle", 0.08, 14, 0, 0.1]];
    }
    curve(c, n, { thin: n === 350 || n === 351 ? "rgba(150,152,146,.75)" : "#dedad2", w: 17, blur: 4, tube: "#d9d3ca", tw: 53, core: "#a29d97", cw: 22, halo: "rgba(120,118,112,.45)" });
    c.save();
    c.filter = "blur(2.5px)";
    labels(c, n, "#dcd8d0");
    c.restore();
    big(c, n, "#e6e0d5");
  }, { grain: 1.2 });

  K.scene(357, 357, (c) => {
    c.fillStyle = "#0c0c09";
    c.fillRect(0, 0, 1920, 1080);
    const box = (x, y, w, h, s) => { c.fillStyle = s; c.fillRect(x, y, w, h); };
    box(1594, 504, 98, 126, "#030302");
    [[1322, 537, 50, 36], [1594, 535, 98, 65], [1622, 740, 40, 40], [1662, 734, 26, 58], [1328, 650, 30, 22], [1380, 1040, 94, 40], [1484, 1066, 90, 14]].forEach((r) => box(...r, "#d8d4cb"));
    box(1622, 780, 40, 11, "#020202"); box(1635, 556, 14, 5, "#111"); box(1345, 550, 5, 2, "#222");
    [[1445, 540, 46, 30], [1712, 535, 100, 64], [1838, 535, 82, 64], [1748, 745, 48, 32], [1450, 650, 40, 22], [1620, 1045, 180, 35]].forEach((r) => box(...r, "rgba(130,142,132,.17)"));
    c.strokeStyle = "#cfcac0"; c.lineWidth = 3; c.strokeRect(1715, 572, 34, 15);
    K.fitText(c, "x: 1076 y: 564", 1718, 1834, 474, { f: "g", w: 600, fill: "#d8d4cb" });
    K.fitText(c, "x: 1073 y: 1058", 1444, 1552, 1041, { f: "g", w: 700, fill: "#d8d4cb" });
    return [["dash", 0.12, 4, 20, 10, 2], ["vhs", 2, 0, 0, 0, 0.22, 0.3, 0.12, 0.03, 0.06, 0, 0.6, 0.85]];
  }, { grain: 1.6 });

  K.scene(169, 170, (c) => {
    flash(c, 355);
    c.save();
    c.globalCompositeOperation = "source-over";
    big(c, 355, "#e0d9cf");
    c.strokeStyle = "rgba(236,232,224,.7)";
    c.lineWidth = 6;
    K.poly(c, [[291, 690], [291, 813], [800, 813]]);
    c.stroke();
    c.globalAlpha = 0.42;
    K.fitText(c, "with content rewards", 508, 1500, 580, { f: "g", w: 600, ls: -0.03, fill: "#ee6a2c" });
    c.restore();
    return [["map", 0.01, 0.01, 0.01, 0.9, 0.9, 0.9]];
  }, { grain: 1.4 });

  K.scene(455, 455, (c) => { c.fillStyle = "#fff"; c.fillRect(0, 0, 1920, 1080); }, { grain: 0, chroma: 0 });

  const CARD = { grain: 0, chroma: 0, bg: "rgb(10,10,12)" }, INK = [249, 249, 245], END_T = { f: "s", w: 700, ls: -0.04 };
  const AGE = [0.25, 0.38, 0.47, 0.54, 0.61, 0.66, 0.71, 0.75, 0.79, 0.82, 0.85, 0.88, 0.9, 0.92, 0.94, 0.96, 0.97, 0.98, 0.99, 1], DROP = [11.5, 8.5, 6.5, 5, 4, 3.4, 2.8, 2.3, 1.9, 1.6, 1.3, 1, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0];
  const line = (c, str, x0, x1, y, n, first) => {
    const q = K.fit(c, str, x0, x1, END_T);
    let pre = "";
    str.split(" ").forEach((w, i) => {
      K.font(c, "s", END_T.w, q.size, END_T.ls);
      const x = q.x + c.measureText(pre).width, k = n - first[i];
      pre += w + " ";
      if (k < 0) return;
      const a = AGE[Math.min(k, 19)];
      K.text(c, w, x, y + (DROP[k] || 0), { ...END_T, size: q.size, fill: `rgba(${INK},${a})` });
    });
  };
  const M0 = [[456, 334], [457, 351], [458, 356], [460, 362], [463, 370], [467, 376], [472, 382], [480, 387], [490, 384], [496, 376], [499, 369], [502, 357]];
  const M1 = [[456, 1582], [457, 1563], [458, 1558], [460, 1552], [463, 1545], [467, 1539], [472, 1533], [480, 1527], [490, 1519], [496, 1510], [499, 1504], [502, 1491]];
  K.scene(456, 502, (c, n) => line(c, "The magic button for marketing", K.track(M0, n), K.track(M1, n), K.track([[456, 565.5], [480, 563]], n), n, [445, 448, 451, 454, 457]), CARD);
  const V0 = [[503, 793], [504, 785], [505, 776], [508, 769], [514, 761], [520, 755], [530, 749], [540, 746], [551, 745]], V1 = [[503, 1219], [504, 1210], [505, 1200], [508, 1194], [514, 1185], [520, 1180], [530, 1174], [540, 1171], [551, 1170]];
  K.scene(503, 551, (c, n) => line(c, "V2 out now.", K.track(V0, n), K.track(V1, n), 562.5, n, [500, 503, 505]), CARD);
  K.scene(552, 552, (c) => { c.fillStyle = "rgb(243,244,237)"; c.fillRect(0, 0, 1920, 1080); }, { grain: 0, chroma: 0 });
  K.scene(553, 617, (c, n) => K.logo(c, K.track([[553, 735], [556, 737], [560, 739], [570, 742], [590, 744], [617, 745]], n), K.track([[553, 1186], [556, 1183], [560, 1182], [570, 1179], [590, 1176], [617, 1175]], n), "#fbfbf7") , CARD);
})();
