(() => {
  const CREAM = "#ebe8e3";
  K.logo = (c, x0, x1, color = "#e9e5e0") => {
    const s = (x1 - x0) / 430;
    c.save();
    c.translate((x0 + x1) / 2, 540);
    c.scale(s, s);
    c.translate(-960, -540);
    c.fillStyle = color;
    LOGO_STARS.forEach((q) => { K.poly(c, q, true); c.fill(); });
    K.fitText(c, "Content", 894, 1154, 531, { f: "g", w: 560, ls: -0.036, fill: color });
    K.fitText(c, "Rewards", 897, 1175, 602, { f: "g", w: 560, ls: -0.036, fill: color });
    c.restore();
  };
  K.scene(1, 17, (c, n) => {
    if ([1, 2, 4, 15, 17].includes(n)) return;
    K.logo(c, 744, 1177);
    if (n === 5) {
      c.fillStyle = "#010101";
      c.fillRect(700, 440, 520, 32);
      c.globalAlpha = 0.86;
      c.fillRect(700, 472, 520, 24);
      c.globalAlpha = 1;
      return [["dash", 0.3, 3, 60, 40, 6]];
    }
    if (n === 14) return [["dash", 0.12, 3, 60, 14, 2]];
  });

  const button = (c, n, o = {}) => {
    const im = K.image(`assets/button/${String(n).padStart(4, "0")}.webp`).im;
    if (o.glow) {
      const g = K.layer("glow", 480, 270);
      g.filter = `blur(${o.r1 || 5}px)`;
      g.drawImage(im, 0, 0, 480, 270);
      c.save();
      c.globalCompositeOperation = "lighter";
      c.globalAlpha = o.glow;
      c.drawImage(g.canvas, 0, 0, 1920, 1080);
      const h = K.layer("glow2", 240, 135);
      h.filter = `blur(${o.r2 || 9}px)`;
      h.drawImage(im, 0, 0, 240, 135);
      c.globalAlpha = o.glow * 0.7;
      c.drawImage(h.canvas, 0, 0, 1920, 1080);
      c.restore();
    }
    c.drawImage(im, 0, 0);
    if (o.halo) {
      c.save();
      c.globalCompositeOperation = "screen";
      c.globalAlpha = o.halo;
      const g = K.layer("halo", 960, 540);
      g.filter = "blur(5px)";
      g.drawImage(im, 0, 0, 960, 540);
      c.drawImage(g.canvas, 0, 0, 1920, 1080);
      c.restore();
    }
  };
  for (let n = 18; n <= 168; n++) if (n <= 44 || n >= 105) K.need(n, `assets/button/${String(n).padStart(4, "0")}.webp`);

  const L1 = [[49, 643, 1278], [56, 639, 1283], [66, 631, 1290], [78, 622, 1299], [90, 613, 1309], [95, 610, 1312], [100, 606, 1316]];
  const L2 = [[41, 595, 1327], [44, 593, 1330], [49, 589, 1334], [60, 580, 1343], [72, 570, 1354], [84, 559, 1364], [95, 550, 1374], [100, 546, 1378]];
  const col = (t, i) => t.map((r) => [r[0], r[i]]);
  const WA = [0.47, 0.76, 0.86, 0.91, 0.94, 0.965, 0.985, 1], WO = [24, 13.5, 8.5, 5.5, 3.5, 2, 1, 0];
  const START = { grows: 40, marketing: 41, traditional: 42, with: 43, brand: 45, a: 46, how: 47, is: 48, this: 49 };
  const row = (c, words, t, n, y0, y1, fade) => {
    const x0 = K.track(col(t, 1), n), x1 = K.track(col(t, 2), n), str = words.join(" ");
    const o = { f: "g", w: 500, ls: -0.028 }, q = K.fit(c, str, x0, x1, o);
    let pre = "";
    words.forEach((w) => {
      K.font(c, "g", 500, q.size, o.ls);
      const x = q.x + c.measureText(pre).width, k = n - START[w];
      pre += w + " ";
      if (k < 0) return;
      c.save();
      c.globalAlpha = (WA[k] ?? 1) * fade;
      K.text(c, w, x, K.lerp(y0, y1, (n - 49) / 46) + (WO[k] || 0), { ...o, size: q.size, fill: CREAM });
      c.restore();
    });
  };
  const words = (c, n) => {
    if (n < 40 || n > 99) return;
    const f = n < 96 ? 1 : [0.72, 0.42, 0.2, 0.06][n - 96];
    row(c, ["this", "is", "how", "a", "brand", "with"], L1, n, 530.5, 529.5, f);
    row(c, ["traditional", "marketing", "grows"], L2, n, 584.5, 587.5, f);
  };

  const FLAT = K.smooth([[316, 770], [370, 768.5], [442, 766.6], [514, 764.8], [538, 765.7], [562, 768.7], [580, 774], [596, 777], [610, 776.7], [634, 771.9], [658, 767.9], [682, 764.7], [706, 762.5], [754, 759.6], [850, 754.7], [970, 748.7], [1300, 732], [1601, 716]]);
  const GX = [[51, 0.05], [52, 0.168], [53, 0.286], [54, 0.409], [55, 0.497], [56, 0.565], [58, 0.669], [60, 0.746], [64, 0.852], [70, 0.943], [76, 0.987], [82, 1]];
  const GY = [[51, 0], [52, 0.096], [53, 0.224], [54, 0.35], [55, 0.45], [56, 0.52], [58, 0.64], [60, 0.725], [64, 0.9], [70, 0.94], [76, 0.985], [82, 1]];
  const END = [[52, 316], [53, 431], [56, 458], [60, 494], [64, 531], [68, 570], [72, 610], [76, 650], [80, 692], [84, 735], [88, 780], [92, 827], [96, 875], [100, 923], [104, 974], [110, 1040]];
  K.flatChart = (c, n, o = {}) => {
    const s = o.s ?? 1 - (104 - n) * 0.00311, q = Math.min(n, 104), ink = o.ink || "#e8e5df", lw = o.lw || 3.6;
    const sx = (x) => 965 + (x - 965) * s, sy = (y) => 542 + (y - 542) * s;
    const X = sx(316) + 1.2, Y = sy(799) + 1.2;
    c.save();
    c.fillStyle = c.strokeStyle = ink;
    c.fillRect(X - lw / 2, Y - lw / 2, 1285 * s * K.track(GX, q), lw);
    const h = 521 * s * K.track(GY, q);
    c.fillRect(X - lw / 2, Y - h, lw, h);
    [707, 581.5, 456, 330.5].forEach((y, i) => {
      const k = q - [54.2, 56.5, 58.5, 61.5][i], a = K.clamp(k * 0.2);
      if (q > 52 + i * 2.2) c.fillRect(X - 13 * s, sy(y) - lw / 2, 13 * s, lw);
      c.globalAlpha = a;
      K.text(c, `${i + 1}M`, X - 20 * s, sy(y) + 9 * s, { f: "g", w: 500, size: 25.5 * s, ls: -0.03, right: true, fill: ink });
      c.globalAlpha = 1;
    });
    const s0 = 1 - (104 - q) * 0.00311, xe = o.full ? 1601 : 965 + (K.track(END, q) - 965) / s0;
    K.line(c, K.cut(FLAT, xe).map(([x, y]) => [sx(x), sy(y)]), ink, lw);
    c.restore();
  };
  const ghost = (c, n, s, alpha, blur, end) => {
    const g = K.layer("ghost");
    g.filter = `blur(${blur}px)`;
    const h = K.layer("ghostsrc");
    K.flatChart(h, 104, { s, lw: 7 });
    g.drawImage(h.canvas, 0, 0);
    c.save();
    c.globalCompositeOperation = "screen";
    c.globalAlpha = alpha;
    c.drawImage(g.canvas, 0, 0);
    c.restore();
  };
  K.scene(18, 44, (c, n) => {
    button(c, n, { glow: 0.55, r1: 4, r2: 7 });
    words(c, n);
    if (n === 20) {
      K.poly(c, [[1010, 443], [1317, 443], [1317, 508]], true);
      c.fillStyle = "#e6e2d8";
      c.fill();
      return [["dash", 0.25, 4, 70, 30, 3]];
    }
  }, { grain: 1.0 });
  K.scene(45, 104, (c, n) => {
    words(c, n);
    if (n >= 52) K.flatChart(c, n);
  });
  K.close = (c, n) => {
    button(c, n, { glow: 0.14, r1: 4 });
    ghost(c, n, 1.313 + 0.0071 * (n - 105), 0.42, 3 + (n - 105) * 0.12);
    if (n === 133) return [["tone", -0.2, 0.78, 1.22, 0], ["dash", 0.1, 4, 60, 16, 5]];
  };
  K.scene(105, 133, K.close, { grain: 1.2 });

  const andThis = (c, cut) => {
    c.save();
    if (cut) { c.beginPath(); c.rect(0, 0, 1920, cut); c.clip(); }
    K.fitText(c, "and this...", 752, 1166, 577, { f: "g", w: 500, ls: -0.028, fill: "#f0e6dc" });
    c.restore();
  };
  K.scene(134, 142, (c, n) => {
    K.mesh(c, GRIDS[n]);
    button(c, n === 142 ? 141 : n, { glow: 0.1, r1: 4 });
    andThis(c);
    if (n === 134) return [["dash", 0.3, 4, 60, 22, 3]];
    if (n === 142) {
      c.fillStyle = "#86040f";
      K.poly(c, [[0, 652], [430, 664], [430, 700], [80, 676]], true);
      c.fill();
      return [["dash", 0.12, 5, 40, 14, 3]];
    }
  }, { grain: 2.2 });
  K.scene(143, 147, (c, n) => {
    K.mesh(c, GRIDS[n]);
    button(c, n, { glow: 0.16, r1: 4 });
    andThis(c, 571);
    if (n === 143) return [["dash", 0.3, 4, 60, 22, 3]];
  }, { grain: 3 });

  const TAIL = K.smooth([[0, 1052], [40, 1058], [80, 1063], [120, 1064], [170, 1057], [230, 1045], [340, 1032], [520, 1021], [700, 1012], [1100, 991], [1600, 965], [2000, 944]]);
  const RING = { 158: [1074, 1190], 159: [1048, 1166], 160: [1014, 1134], 161: [972, 1093], 162: [917, 1039], 163: [852, 987], 164: [766, 925], 165: [663, 848], 166: [540, 743], 167: [371, 597], 168: [0, 307] };
  const BACK = { 155: 76, 156: 103, 157: 126, 159: 201, 160: 226, 161: 171, 162: 252, 163: 277, 164: 302, 165: 327, 166: 355 };
  K.need(157, "assets/button/0126.webp");
  // brightness of the inverted echo for source levels 0, 14, 32, 62, 105, 155, 198, 235
  const LEVELS = [0, 14, 32, 62, 105, 155, 198, 235, 255];
  const CURVE = {
    155: [218, 214, 196, 172, 148, 74, 28, 12, 2], 156: [198, 206, 190, 168, 144, 72, 27, 12, 2], 157: [195, 186, 184, 173, 124, 57, 15, 2, 0], 159: [194, 204, 189, 167, 144, 71, 27, 12, 2],
    160: [167, 179, 163, 139, 98, 64, 27, 12, 2], 161: [192, 194, 185, 172, 119, 60, 20, 2, 0], 162: [191, 194, 182, 158, 103, 48, 30, 12, 2], 163: [183, 199, 189, 150, 112, 54, 20, 4, 0],
    164: [222, 200, 160, 108, 54, 14, 4, 0, 0], 165: [194, 186, 175, 156, 114, 63, 18, 3, 0], 166: [219, 214, 202, 185, 147, 65, 9, 5, 2],
  };
  const HORIZON = K.smooth([[-40, 1000], [0, 1019], [44, 1040], [132, 1033], [220, 1007], [352, 966], [499, 931], [675, 901], [969, 851], [1321, 799], [1729, 746]]);
  const inverted = (c, n) => {
    if (n === 158) {
      const g = c.createLinearGradient(0, 0, 0, 1080);
      [[0, "#0e1010"], [0.18, "#262a29"], [0.42, "#666b68"], [0.62, "#8f928d"], [0.8, "#aeada6"], [1, "#bdb9b1"]].forEach(([p, q]) => g.addColorStop(p, q));
      c.fillStyle = g;
      c.fillRect(0, 0, 1920, 1080);
      K.line(c, HORIZON, "#050505", 11);
      return;
    }
    const k = BACK[n], g = K.layer("back0");
    if (!k) return K.cardField && K.cardField(c, n);
    const s = SCENES.find((q) => k >= q.from && k <= q.to);
    g.fillStyle = "#020201";
    g.fillRect(0, 0, 1920, 1080);
    const fx = (n === 162 ? K.dashEcho(g) : s.draw(g, k)) || [];
    if (fx.length) { runFx(g.canvas, k, fx); g.drawImage(document.getElementById("film"), 0, 0); }
    const id = g.getImageData(0, 0, 1920, 1080), d = id.data, pts = (CURVE[n] || CURVE[159]).map((v, i) => [LEVELS[i], v]), lut = new Uint8ClampedArray(256);
    for (let i = 0; i < 256; i++) lut[i] = K.track(pts, i);
    for (let i = 0; i < d.length; i += 4) {
      const v = lut[(d[i] * 77 + d[i + 1] * 150 + d[i + 2] * 29) >> 8];
      d[i] = v * 1.025; d[i + 1] = v * 0.995; d[i + 2] = v * 0.955;
    }
    g.putImageData(id, 0, 0);
    c.drawImage(g.canvas, 0, 0);
  };
  K.scene(148, 168, (c, n) => {
    if (n <= 154) K.mesh(c, GRIDS[n]);
    else inverted(c, n);
    if (RING[n]) {
      c.save();
      c.filter = `blur(${n >= 167 ? 22 : 7}px)`;
      c.globalAlpha = n === 167 ? 0.6 : n === 168 ? 0.5 : 1;
      c.strokeStyle = n === 164 ? "#ec9478" : n === 167 ? "#f0a878" : n === 168 ? "#f0ac80" : ["#b04409", "#b24206", "#ac3605", "#b34006", "#b54506", "#ba4c06", "", "#bd5107", "#c86a06"][n - 158];
      c.lineWidth = RING[n][1] - RING[n][0];
      c.beginPath();
      c.arc(960, 540, (RING[n][0] + RING[n][1]) / 2, 0, 7);
      c.stroke();
      c.restore();
    }
    ghost(c, n, 1.219 + 0.0075 * (n - 148), 0.3, 3);
    button(c, n, { glow: n < 152 ? 0.14 : 0, r1: 4 });
    c.save();
    c.globalAlpha = n < 152 ? 1 : 0.6;
    K.line(c, K.cut(TAIL, 1586 + (n - 148) * 34).map(([x, y]) => [x, y]), "#ebe7e0", 8);
    c.restore();
    if (n === 153 || n === 154) return [["dash", 0.22, 4, 90, 30, 4]];
    if (n === 164) return [["mosaic", 5, 5], ["dash", 0.12, 5, 40, 14, 6]];
    if (n === 167) {
      c.fillStyle = "#8a0610";
      K.poly(c, [[245, 434], [650, 434], [560, 500], [470, 492]], true);
      c.fill();
      return [["dash", 0.12, 5, 30, 14, 6]];
    }
  }, { grain: 2.6 });
})();
