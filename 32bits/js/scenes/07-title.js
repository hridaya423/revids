(() => {
  // Title letterforms traced from the measured outlines, in 1920x1080 units times 2.
  const GLYPHS = "2461,969 2466,982 2477,998 2479,1006 2559,1155 2560,1161 2454,1347 2455,1350 2590,1350 2652,1230 2656,1233 2715,1346 2719,1350 3181,1350 3184,1348 3183,1246 3030,1246 3027,1244 3027,1240 3177,1053 3178,969 2856,969 2856,1071 3013,1072 3015,1076 2850,1272 2850,1329 2847,1337 2835,1320 2746,1159 2793,1068 2840,984 2847,969 2711,969 2657,1079 2653,1083 2649,1080 2597,969;1317,843 1317,1347 1319,1350 1584,1350 1629,1341 1653,1331 1688,1310 1714,1281 1726,1260 1734,1239 1736,1247 1737,1350 1871,1350 1872,1071 1875,1068 1914,1069 1915,1255 1918,1276 1925,1296 1933,1311 1949,1329 1966,1340 1986,1348 2022,1356 2051,1356 2090,1353 2122,1344 2124,1341 2111,1278 2112,1271 2122,1287 2136,1305 2162,1326 2185,1338 2231,1352 2275,1357 2310,1357 2351,1352 2388,1341 2428,1319 2459,1288 2472,1263 2478,1233 2476,1203 2465,1176 2444,1152 2414,1135 2388,1126 2272,1104 2258,1098 2247,1086 2247,1074 2256,1062 2271,1056 2297,1055 2314,1058 2327,1066 2337,1078 2343,1092 2467,1091 2466,1075 2459,1048 2452,1034 2439,1017 2426,1004 2406,990 2374,975 2335,966 2294,963 2252,964 2215,970 2189,978 2163,991 2139,1011 2120,1037 2118,1035 2118,970 2112,968 2054,968 2052,966 2051,877 1918,876 1914,880 1915,966 1913,968 1746,968 1735,970 1736,1168 1734,1173 1725,1153 1712,1130 1691,1110 1662,1094 1645,1088 1620,1085 1617,1083 1620,1078 1641,1073 1653,1064 1664,1061 1683,1047 1702,1023 1714,993 1716,964 1710,926 1694,897 1668,873 1648,861 1618,850 1557,840 1319,841;1455,1134 1458,1131 1527,1131 1548,1134 1563,1140 1581,1155 1587,1170 1590,1189 1589,1203 1584,1215 1566,1231 1541,1239 1457,1239 1455,1237;2052,1070 2055,1068 2109,1068 2111,1070 2111,1104 2118,1131 2131,1153 2148,1169 2162,1179 2187,1190 2211,1197 2301,1212 2322,1219 2329,1224 2337,1233 2338,1244 2335,1251 2330,1256 2310,1264 2275,1263 2263,1260 2249,1251 2242,1243 2237,1229 2232,1227 2104,1227 2101,1230 2104,1243 2101,1248 2073,1251 2061,1247 2056,1242 2052,1231;1455,951 1460,948 1527,949 1554,959 1566,969 1573,985 1574,1010 1569,1022 1552,1038 1536,1044 1516,1047 1458,1047 1455,1041;658,835 628,841 603,849 573,864 545,885 529,902 508,937 500,965 498,989 502,992 528,993 628,992 633,975 640,963 649,954 667,944 699,939 720,943 737,953 751,972 755,992 751,1012 735,1030 719,1038 694,1044 633,1046 633,1137 636,1139 701,1140 723,1144 734,1149 751,1163 759,1176 761,1184 761,1203 756,1215 743,1231 730,1239 711,1245 686,1246 660,1239 645,1230 632,1216 626,1195 491,1195 488,1198 491,1227 498,1251 519,1284 545,1311 580,1333 616,1347 662,1356 724,1356 756,1352 804,1338 837,1321 855,1309 882,1281 899,1251 906,1225 906,1185 894,1149 888,1139 868,1118 852,1108 822,1095 790,1090 784,1087 787,1083 808,1080 838,1068 856,1055 870,1041 882,1020 888,998 888,972 886,956 879,931 861,902 833,874 810,859 781,846 743,837 706,834;973,870 955,885 939,902 922,930 909,972 907,991 909,1006 1035,1007 1038,1005 1043,976 1057,956 1081,942 1110,940 1133,945 1149,956 1162,973 1167,991 1167,1016 1164,1029 1152,1050 1122,1080 918,1249 917,1347 919,1350 1306,1350 1306,1240 1110,1239 1110,1236 1200,1159 1234,1127 1264,1092 1290,1052 1302,1007 1302,969 1293,936 1275,904 1245,873 1229,863 1194,847 1149,837 1101,833 1052,837 1006,851;1800,802 1773,809 1757,820 1746,832 1736,859 1737,875 1746,899 1761,915 1785,926 1812,928 1836,921 1856,906 1869,884 1871,857 1863,834 1843,814 1825,805";
  const LIME = "#abff0a";
  const img = (n) => K.image(`assets/title/${n}.webp`);
  const A = {};
  for (const n of ["spring", "cafe", "girl", "manga", "fort", "d-hood", "d-pink", "d-blond", "d-badge"]) A[n] = img(n);

  const word = () => {
    const p = new Path2D();
    GLYPHS.split(";").forEach((s) => {
      const q = s.split(" ").map((v) => v.split(",").map((u) => u / 2));
      const xs = q.map((v) => v[0]), ys = q.map((v) => v[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      if (y0 < 410 && x0 > 860 && x1 < 940) return p.moveTo((x0 + x1) / 2 + (x1 - x0) / 2, (y0 + y1) / 2), p.ellipse((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0, 0, 7);
      const N = q.length, sharp = q.map((b, i) => {
        const a = q[(i + N - 1) % N], c = q[(i + 1) % N];
        const t = Math.abs(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]));
        return Math.min(t, 2 * Math.PI - t) > 0.55 || Math.hypot(c[0] - b[0], c[1] - b[1]) > 40 || Math.hypot(a[0] - b[0], a[1] - b[1]) > 40;
      });
      const mid = (i) => [(q[i][0] + q[(i + 1) % N][0]) / 2, (q[i][1] + q[(i + 1) % N][1]) / 2];
      p.moveTo(...mid(N - 1));
      q.forEach((b, i) => {
        if (sharp[i]) p.lineTo(...b), p.lineTo(...mid(i));
        else p.quadraticCurveTo(...b, ...mid(i));
      });
      p.closePath();
    });
    return p;
  };
  let WORD;

  const EDGE = [[144, 0], [145, 34], [146, 63.5], [147, 82], [148, 96], [149, 108], [150, 115], [151, 121], [152, 126], [153, 130], [154, 132], [155, 133]];
  const DX = [[145, 203], [146, 145], [147, 107], [148, 77], [149, 55], [150, 37], [151, 22], [152, 14], [153, 6], [154, 2], [155, 0]];
  const ZOOM = [[151, 0.978], [152, 0.984], [153, 0.991], [154, 0.996], [155, 1]];
  const FRONT = [[145, 0], [146, 180], [147, 340], [148, 500], [149, 750], [150, 900], [151, 1050], [152, 1140], [153, 1220], [154, 1500]];
  const BOXX = [[150, 866, 1024, 262, 794], [151, 896, 987, 252, 784], [152, 918, 964, 252, 784], [153, 933, 949, 252, 784], [154, 943, 939, 252, 784], [155, 949, 933, 252, 784], [156, 952, 930, 252, 784], [157, 953, 929, 252, 784]];
  const LABY = [[150, 192], [151, 189], [152, 186.5], [153, 185], [154, 184.5], [155, 183.5]];
  const BADGE = [[150, 130], [151, 108], [152, 92], [153, 80], [154, 66], [155, 55], [156, 47], [157, 41], [158, 37], [161, 33]];

  const CW = 261.5, CH = 147;
  const rect = (c, col, x, y, w, h) => { c.fillStyle = col; c.fillRect(x, y, w, h); };
  const txt = (c, s, x, y, size, fill, o = {}) => K.text(c, s, x, y, { size, fill, w: 600, ...o });
  const disc = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const fill = (c, pts, col) => { K.poly(c, pts); c.fillStyle = col; c.fill(); };
  const glow = (c, x, y, r, col, to = "rgba(255,255,255,0)") => {
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, col); g.addColorStop(1, to);
    rect(c, g, x - r, y - r, 2 * r, 2 * r);
  };

  // Checkered square tunnel; [dark, mid, light] palette.
  const tunnel = (c, n, [d, m, l], cx, cy, turn) => {
    rect(c, d, 0, 0, CW, CH);
    glow(c, cx + 40, cy, 150, l);
    for (let i = 0; i < 8; i++) {
      const h = 120 / Math.pow(1.38, i), a = turn + i * 0.035;
      K.at(c, K.lerp(cx + 22, cx, i / 7), K.lerp(cy - 6, cy, i / 7), a, 1, () => {
        const sq = () => c.strokeRect(-h, -h * 0.72, h * 2, h * 1.44);
        c.strokeStyle = m; c.globalAlpha = 0.5; c.lineWidth = 0.8; c.strokeRect(-h * 1.17, -h * 0.86, h * 2.34, h * 1.72); c.globalAlpha = 0.85;
        c.lineWidth = h * 0.11; sq(); c.globalAlpha = 1;
        c.strokeStyle = "#f4ffff"; c.setLineDash([h * 0.17, h * 0.17]); c.lineDashOffset = -n * h * 0.09; sq(); c.setLineDash([]);
      });
    }
    glow(c, cx, cy, 34, "rgba(255,255,255,0.9)");
  };
  const BLUE = ["#183a63", "#2f8fd6", "rgba(200,235,255,0.95)"], TEAL = ["#215c68", "#48b7b4", "rgba(220,255,250,0.95)"], GREEN = ["#3f7a35", "#79c64a", "rgba(245,255,225,0.95)"];

  const tunnelTop = (c, n) => {
    const p = n < 156 ? BLUE : n < 157 ? TEAL : GREEN;
    tunnel(c, n, p, 52 + (n - 150) * 5, 88 - (n - 150) * 2, 1.15 - (n - 145) * 0.055);
    glow(c, 225, 108, 55, "rgba(255,255,255,0.9)");
    fill(c, [[185, 15], [262, 40], [262, 110]], "rgba(90,150,215,0.35)");
  };

  const octagon = (x, y, w, h) => [[-0.34, -0.5], [0.34, -0.5], [0.5, -0.2], [0.5, 0.2], [0.34, 0.5], [-0.34, 0.5], [-0.5, 0.2], [-0.5, -0.2]].map(([a, b]) => [x + a * w, y + b * h]);
  const fortnite = (c, n) => {
    rect(c, "#24260c", 0, 0, CW, CH);
    rect(c, "#353a08", 0, 0, CW, 34);
    fill(c, [[0, 42], [261, 12], [261, 96], [0, 116]], "#2d2d31");
    fill(c, [[0, 45], [58, 40], [58, 47], [0, 54]], "#f4fb19");
    fill(c, [[95, 115], [261, 94], [261, 107]], "#f4fb19");
    fill(c, [[232, 0], [260, 0], [262, 9], [234, 9]], "#19b4a0");
    c.drawImage(A.fort, -5, 26);
    txt(c, "FORTNITE", 48, 58, 13, "#e9ee55", { f: "Inter Italic", italic: true, w: 500, stretch: 0.95 });
    rect(c, "#e9ee55", 48, 59.5, 34, 1);
    if (n < 154) {
      txt(c, "So this time I\u2019m going for Unreal", 61, 74, 7.4, "#f1f26a", { f: "Inter Italic", italic: true, w: 700 });
      txt(c, "in every build ranked mode.", 62, 83, 7.4, "rgba(230,232,110,0.6)", { f: "Inter Italic", italic: true, w: 700 });
    }
    if (n < 150) {
      fill(c, [[150, 132], [176, 100], [200, 100], [190, 114], [215, 112], [206, 134]], "#f4fb19");
      txt(c, "RANKED", 185, 147, 13, "#f4fb19", { f: "Inter Italic", italic: true, w: 900 });
    } else {
      const y = K.track(BADGE, n) + 19, x = 176;
      fill(c, octagon(x, y, 128, 74), "#f6fb14");
      fill(c, octagon(x, y, 108, 56), "#2b2d0b");
      for (const s of [-1, 1]) {
        fill(c, [[x - 17, y + s * 39], [x - 7, y + s * 26], [x + 7, y + s * 26], [x + 17, y + s * 39]], "#2b2d0b");
        fill(c, [[x - 7, y + s * 37], [x, y + s * 28], [x + 7, y + s * 37]], "#f6fb14");
        rect(c, "#2b2d0b", x + s * 54 - 9, y - 4, 18, 8);
      }
      txt(c, "RANKED", x + 1, y + 2, 17.5, "#f6fb14", { f: "Inter Italic", italic: true, w: 900, align: "center", stroke: "#f6fb14", lw: 0.7 });
      txt(c, "BATTLE ROYALE", x, y + 11.5, 7, "#fff", { f: "Inter Italic", italic: true, w: 800, align: "center" });
    }
  };

  const splat = (c, seed, x, y, rx, ry, col, count) => {
    c.fillStyle = col;
    for (let i = 0; i < count; i++) {
      const a = K.rand(seed, i) * 7, r = Math.pow(K.rand(seed, i, 1), 0.6), s = 1.6 + K.rand(seed, i, 2) * 3.4;
      c.fillRect(x + Math.cos(a) * r * rx, y + Math.sin(a) * r * ry, s, s);
    }
  };
  const blocks = (c, seed, x, y, w, h, s, cols, p) => {
    for (let j = 0; j * s < h; j++) for (let i = 0; i * s < w; i++) if (K.rand(seed, i, j) < p) rect(c, cols[Math.floor(K.rand(seed, j, i) * cols.length)], x + i * s, y + j * s, Math.min(s * (1 + K.rand(seed, i + 9, j)), w - i * s), Math.min(s, h - j * s));
  };
  const anime = (c, n) => {
    if (n >= 156) {
      rect(c, "#030303", 0, 0, CW, CH);
      c.drawImage(A.manga, 54, 36);
      txt(c, "right?", 128, 144, 7.5, "#99a", { align: "center" });
      return;
    }
    rect(c, "#dcdcda", 0, 0, CW, CH);
    c.strokeStyle = "#bdbdbd"; c.lineWidth = 3;
    for (const [x, y] of [[8, 40], [6, 70], [10, 108]]) { c.beginPath(); c.ellipse(x + 14, y + 12, 16, 17, 0, 0, 7); c.stroke(); }
    splat(c, 3, 228, 40, 60, 62, "#1d22b8", 900);
    splat(c, 4, 80, 8, 70, 18, "#2028b0", 220);
    splat(c, 5, 228, 45, 45, 60, "#8ff01a", 700);
    splat(c, 6, 110, 130, 40, 24, "#8ff01a", 260);
    splat(c, 7, 125, 20, 80, 18, "#86e818", 260);
    for (const [x, y, w, h] of [[45, 8, 50, 48], [40, 68, 57, 55], [205, 85, 45, 56]]) { c.fillStyle = "#38383a"; K.rr(c, x, y, w, h, 6); c.fill(); }
    rect(c, "#8cf018", 211, 24, 50, 47);
    fill(c, [[222, 106], [240, 104], [234, 116], [218, 116]], "#bbb");
    c.fillStyle = "#111"; K.rr(c, 76, 30, 103, 102, 9); c.fill();
    c.save(); K.rr(c, 79, 34, 95, 94, 8); c.clip(); c.drawImage(A.girl, 79, 34); c.restore();
    rect(c, "#8cf018", 91, 129, 32, 14);
    rect(c, "#2b3ca8", 136, 134, 34, 13);
    txt(c, "right?", 153, 143, 7.2, "#fff", { align: "center", w: 800 });
    if (n === 154) blocks(c, 11, 56, 20, 162, 108, 9, ["#2a10e8", "#08d8e8", "#ffe81a", "#f018c8", "#9018f0", "#ffffff", "#18b048"], 0.88);
    if (n === 155) {
      c.globalAlpha = 0.72; blocks(c, 17, 30, 8, 231, 139, 12, ["#777", "#999", "#1a8a8a", "#a01878", "#555", "#b8c8c8"], 0.62); c.globalAlpha = 1;
    }
  };

  const ln = (c, col, w, d) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.stroke(new Path2D(d)); };
  const area = (c, col, d) => { c.fillStyle = col; c.fill(new Path2D(d)); };
  // Orbiting app icons, each drawn in a 100x100 square around its centre.
  const card = (c, col) => { c.fillStyle = col; K.rr(c, -50, -50, 100, 100, 20); c.fill(); };
  const ICON = {
    bag: (c) => {
      card(c, "#0c0b0c");
      const g = c.createRadialGradient(-6, 2, 4, 0, 10, 44);
      g.addColorStop(0, "#a3a39c"); g.addColorStop(1, "#3c3c38");
      c.fillStyle = g; c.fill(new Path2D("M-14 -20 C-36 -4 -40 30 -26 40 C-8 48 20 46 30 38 C40 24 32 -4 14 -20 Z"));
      area(c, "#77776f", "M-12 -20 L-24 -40 L-6 -34 L2 -44 L8 -33 L24 -38 L14 -20 Z");
      ln(c, "#2a2a28", 6, "M-14 -20 L15 -20"); ln(c, "rgba(255,255,255,0.3)", 4, "M-24 8 Q0 18 24 6");
    },
    ye: (c, tint) => {
      card(c, tint[0]);
      area(c, tint[1], "M-50 -30 Q-50 -50 -30 -50 L30 -50 Q50 -50 50 -30 L50 -22 L-50 -22 Z");
      c.strokeStyle = "#f4f1ff"; c.lineWidth = 8; c.beginPath(); c.arc(16, 10, 27, 0.5, 6); c.stroke();
      ln(c, "#f4f1ff", 8, "M-42 -12 L-26 6 L-8 -12 M-26 6 L-32 38 L-12 32 M2 8 L30 4 M8 -4 L9 -2 M24 -6 L25 -4");
    },
    goose: (c) => {
      card(c, "#0b0b0d");
      area(c, "#fdfdfd", "M0 50 L0 4 L-24 1 Q-22 -6 -4 -8 C-2 -30 36 -34 38 -6 L40 50 Z");
      c.fillStyle = "#111"; c.beginPath(); c.arc(14, -12, 4, 0, 7); c.fill();
    },
    hair: (c) => {
      area(c, "#fdfdfd", "M-30 -2 L30 -2 L34 44 L-34 44 Z");
      area(c, "#0a0a0b", "M-50 8 L-34 -10 L-46 -20 L-24 -24 L-28 -44 L-8 -34 L2 -52 L14 -36 L36 -44 L32 -24 L52 -22 L38 -6 L50 12 L30 8 L28 28 L18 10 L4 18 L0 4 L-16 18 L-20 4 L-34 22 L-32 6 Z");
      ln(c, "#111", 3.5, "M-18 24 L-6 22 M8 22 L20 24 M-8 38 Q0 34 8 38 M-28 34 L-34 48 M26 34 L32 46");
    },
    globe: (c, tint) => {
      card(c, "#fdfcff");
      const e = new Path2D();
      e.ellipse(-12, 0, 36, 28, 0, 0, 7); e.ellipse(14, 0, 36, 28, 0, 0, 7);
      c.save(); c.fillStyle = tint[0]; c.fill(e); c.clip(e);
      c.strokeStyle = "#fff"; c.lineWidth = 3.5;
      for (let i = -40; i <= 40; i += 12) { c.beginPath(); c.moveTo(i, -30); c.lineTo(i, 30); c.moveTo(-52, i * 0.7); c.lineTo(52, i * 0.7); c.stroke(); }
      c.restore();
    },
    smiley: (c) => {
      card(c, "#0b0b0d");
      c.strokeStyle = "#fff"; c.lineWidth = 6; c.beginPath(); c.arc(0, -4, 34, 0, 7); c.stroke();
      c.fillStyle = "#fff";
      for (const x of [-12, 11]) { c.beginPath(); c.ellipse(x, -12, 4, 7, 0, 0, 7); c.fill(); }
      ln(c, "#fff", 6, "M-15 8 Q0 22 15 8 M-14 30 L-18 46 M14 30 L18 46");
    },
    star: (c) => {
      card(c, "#fdfcff");
      area(c, "#0c0c10", "M-44 6 Q-10 2 14 -34 Q14 -6 34 2 Q10 8 2 36 Q-10 10 -44 6 Z");
      area(c, "#0c0c10", "M30 -32 Q32 -20 42 -18 Q32 -16 30 -4 Q28 -16 18 -18 Q28 -20 30 -32 Z");
    },
    ghost: (c, tint) => {
      card(c, "rgba(250,249,255,0.85)");
      ln(c, tint[2], 7, "M-34 6 Q-12 -30 24 -26 L36 -10 M-30 10 Q-8 2 4 26 M10 -6 L30 14 Q22 34 -4 34");
    },
    hand: (c) => {
      const d = "M-14 -34 Q-5 -40 -2 -30 L3 -6 Q11 -12 15 -3 Q24 -8 27 2 Q37 -2 38 10 L34 28 L26 42 L0 42 L-20 16 Q-26 4 -15 5 L-8 12 Z";
      area(c, "#fff", d); ln(c, "#141418", 6, d); ln(c, "#141418", 5, "M6 16 L8 30 M17 16 L18 30 M28 18 L27 30");
    },
  };
  const LILAC = ["#a99cf5", "#8f7cf2", "#cfc7fa"], PINKISH = ["#f46a9c", "#e83d7c", "#f6a9c6"];
  const icon = (c, k, x, y, size = 31, tint = LILAC) => K.at(c, x, y, 0, size / 100, () => ICON[k](c, tint));
  // Icon centres per frame, measured in 4x panel crops (2.83 px per panel unit): bag ye goose hair globe smiley star ghost hand.
  const ORBIT = {
    152: "62,230 97,137 190,95 283,130 328,213 293,312 190,350 100,325 285,368",
    153: "70,207 121,118 215,97 299,147 325,240 271,325 170,345 95,300 280,370",
    154: "75,179 145,106 240,105 310,164 318,265 248,338 140,340 70,268 275,372",
    155: "86,156 170,97 265,115 317,195 304,292 219,352 119,332 64,255 278,378",
    156: "102,134 196,95 285,133 322,222 292,315 192,355 95,310 67,225 272,380",
    157: "123,117 224,98 302,153 321,245 268,332 159,350 80,290 73,196 274,382",
    158: "145,103 247,106 313,179 312,267 242,343 133,340 65,267 76,168 268,375",
    159: "172,96 272,119 321,206 302,290 214,350 118,328 62,240 92,148 262,377",
    160: "197,96 291,136 320,232 282,308 188,355 97,310 60,214 108,118 252,378",
    161: "224,99 306,162 318,262 264,320 162,350 81,290 64,187 134,105 239,375",
  };
  const NAMES = ["bag", "ye", "goose", "hair", "globe", "smiley", "star", "ghost", "hand"];
  const orbit = (c, n) => {
    const at = ORBIT[Math.min(161, Math.max(152, n))].split(" ").map((p) => p.split(",").map((v) => v * 0.353));
    for (const i of [7, 6, 1, 0, 2, 3, 5, 4, 8]) icon(c, NAMES[i], ...at[i], i === 8 ? 26 : i === 4 ? 36 : 32);
  };

  const tile = (c, x, y, s, bg) => { c.fillStyle = bg; K.rr(c, x, y, s, s, s * 0.22); c.fill(); };
  const look = (c, n) => {
    if (n === 150) {
      rect(c, "#e4fbf2", 0, 0, CW, CH);
      blocks(c, 21, 18, 14, 120, 96, 10, ["#111", "#0b7d62", "#20c890", "#154a8a", "#c8ffe8", "#fff"], 0.55);
      for (let i = 0; i < 12; i++) rect(c, "#222", 50 + K.rand(i, 4) * 40, 90 + i * 2, 20 + K.rand(i, 5) * 40, 1.2);
      return;
    }
    if (n === 151) {
      rect(c, "#fff", 0, 0, CW, CH);
      icon(c, "bag", 7, 90); icon(c, "goose", 46, 34); icon(c, "smiley", 106, 101);
      icon(c, "star", 66, 123); icon(c, "hand", 95, 132, 24);
      icon(c, "hair", 87, 39);
      return;
    }
    if (n < 150) {
      const g = c.createLinearGradient(0, 0, CW, 0);
      g.addColorStop(0, "#f7c3da"); g.addColorStop(0.45, "#fde3ef"); g.addColorStop(1, "#fbd3e6");
      rect(c, g, 0, 0, CW, CH);
      fill(c, [[120, 30], [200, 147], [225, 30]], "rgba(255,255,255,0.45)");
      for (const [k, x, y, size] of [["goose", 55, 44, 32], ["hair", 88, 36, 30], ["globe", 118, 49, 32], ["ye", 37, 67, 32], ["smiley", 126, 80, 33], ["bag", 46, 106, 32], ["ghost", 74, 113, 32], ["star", 108, 113, 55], ["hand", 119, 127, 24]]) icon(c, k, x, y, size, PINKISH);
      return;
    }
    rect(c, "#f3f1fd", 0, 0, CW, CH);
    c.strokeStyle = "#d3cdf5"; c.lineWidth = 0.8;
    for (const [x, y, w, h] of [[10, -5, 90, 45], [45, 30, 75, 30], [8, 60, 60, 70], [130, -10, 80, 32], [130, 66, 70, 36]]) c.strokeRect(x, y, w, h);
    orbit(c, n);
    const said = n < 154 ? "Look" : n < 156 ? "Look   for" : n < 161 ? "Lookfor what\u2019s" : "Look for what\u2019s";
    txt(c, said, 141, n < 158 ? 63 : 66, 10, "#8c7ee8", { w: 700, ls: -0.01 });
    if (n >= 156) txt(c, n < 161 ? "best" : "bestfor you.", 144, n < 158 ? 74 : 79, n < 161 ? 10 : 11, "#8c7ee8", { w: 700 });
    if (n >= 158 && n < 161) txt(c, n < 160 ? "for" : "you", 236, 76, 10, "#8c7ee8", { w: 700 });
  };

  // Pencil profile, traced on a 7x panel crop.
  const boyArt = (c) => {
    c.save(); c.scale(1 / 7, 1 / 7);
    const ink = "rgba(105,105,112,0.72)", soft = "rgba(150,150,158,0.4)";
    ln(c, ink, 7, "M1058 548 C1030 540 1005 505 985 470 C955 420 955 340 995 285 C1050 180 1140 120 1260 103 C1300 95 1400 100 1450 110 C1560 145 1615 250 1640 340 C1665 420 1660 560 1650 650 C1645 700 1625 725 1600 760 L1580 775 L1545 815");
    ln(c, soft, 6, "M970 455 C950 360 990 280 1060 195 C1110 140 1200 108 1270 108 M1622 300 C1662 390 1668 540 1655 690");
    ln(c, ink, 6, "M1058 548 L1085 470 L1075 392 M1075 392 L1120 470 L1106 402 L1165 462 L1150 415 L1212 470 L1225 440 L1262 500 L1290 470 L1312 505 L1350 482 C1362 420 1390 395 1435 395 C1475 400 1495 460 1480 530 C1470 570 1450 585 1432 592 C1438 650 1445 690 1455 715 L1430 740 L1470 725 L1500 775 L1515 760 L1550 825 L1565 850");
    ln(c, ink, 5, "M1080 545 C1095 580 1095 600 1062 660 L1092 668 M1085 685 L1112 700 L1105 712 M1100 710 C1110 730 1118 740 1125 745 L1165 738 M1125 745 C1140 775 1160 800 1175 832 C1200 850 1250 842 1305 815 L1325 850 C1345 880 1355 920 1350 960");
    ln(c, ink, 9, "M1068 505 L1150 465 M1105 520 L1190 512 M1125 535 L1150 560 L1140 578");
    ln(c, soft, 5, "M1390 470 C1420 455 1450 475 1445 510 C1440 540 1420 550 1405 548 M1400 500 L1420 520 M1340 1010 C1390 930 1440 870 1540 850 C1630 860 1690 925 1725 1000 M1385 1010 C1420 940 1470 885 1545 880 C1620 885 1665 940 1695 1000 M1700 955 L1750 940");
    ln(c, soft, 6, "M118 520 L128 1005 M70 515 L200 512 M65 620 L210 615 M75 722 L205 718 M118 540 L165 600 M122 640 L80 700 M120 630 L170 560");
    ln(c, "rgba(150,150,158,0.3)", 6, "M405 1000 C395 930 380 860 340 815 M385 880 L430 800 M392 920 L345 870 M400 950 L440 880 M402 975 L360 935 M10 830 L50 835 M10 865 L45 862 M210 1012 L630 1012");
    for (const [x, y] of [[195, 478], [735, 268], [468, 382], [548, 408], [605, 430]]) disc(c, x, y, 9, soft);
    c.restore();
  };
  const boy = (c, n) => {
    rect(c, "#fdfdfd", 0, 0, CW, CH);
    c.save();
    if (n < 157) { c.beginPath(); c.rect(76, 14, 183, 131); c.clip(); }
    boyArt(c);
    c.restore();
    if (n < 154) txt(c, "Now they\u2019ll", 54, 70, 12.5, n < 153 ? "#555" : "rgba(90,90,90,0.45)", { f: "NoteHand", w: 400 });
    if (n >= 153 && n < 157) for (let i = 0; i < 26; i++) { c.globalAlpha = (n === 153 ? 0.3 : 0.1); disc(c, 8 + K.rand(i, n) * 110, 40 + K.rand(i, 2) * 95, 1 + K.rand(i, 3) * 4, "#999"); c.globalAlpha = 1; }
  };
  const ring = (c) => {
    rect(c, "#f7f4f4", 0, 0, CW, CH);
    c.strokeStyle = "#cfc9c9"; c.lineWidth = 5; c.beginPath(); c.arc(95, 78, 62, 0, 7); c.stroke();
    glow(c, 14, 70, 45, "rgba(255,110,130,0.55)");
    txt(c, "[", 36, 84, 26, "#333", { w: 400 });
    txt(c, "and I didn\u2019t", 54, 60, 10, "#222");
    rect(c, "#c81438", 52, 66, 80, 18);
    txt(c, "mess with the", 58, 79, 11, "#fff", { w: 800 });
  };

  const side = (c, n) => {
    rect(c, { 152: "#1b2be0", 154: "#f5640f", 156: "#f9a8c4", 157: "#f9c4d8", 158: "#f9c4d8" }[n] || (n > 158 ? "#f9d4e0" : "#fbd11c"), 0, 0, CW, CH);
    if (n >= 156) return;
    c.strokeStyle = "rgba(255,255,255,0.7)"; c.lineWidth = 1.5;
    for (const r of [70, 100]) { c.beginPath(); c.arc(180, 120, r, 3.6, 5.9); c.stroke(); }
    if (n < 147) {
      K.at(c, 205, 30, -0.1, 1, () => { rect(c, "#b0121c", -38, -12, 60, 24); rect(c, "#19191d", 0, -8, 46, 24); disc(c, -2, -2, 9, "#111"); });
    } else {
      c.fillStyle = "#8d8a8c"; K.rr(c, 200, 30, 56, 34, 6); c.fill();
      rect(c, "#e6b416", 208, 60, 53, 30);
      txt(c, "FIXOS", 226, 51, 9, "#fff", { w: 900, align: "center", stroke: "#8a0d18", lw: 3 });
      rect(c, "#17151c", 196, 96, 34, 18); rect(c, "#4c2a8c", 214, 86, 30, 9);
      if (n < 148) rect(c, "#fff", 210, 6, 25, 32);
    }
  };
  const cafe = (c, n) => {
    if (n >= 156) {
      rect(c, "#fefefe", 0, 0, CW, CH);
      txt(c, n < 158 ? "\u2020" : "e", n < 158 ? 60 : 108, n < 158 ? 68 : 56, 14, "#999", { w: 400 });
      txt(c, "subbed", 176, 108, 7, "#e4e4e4");
      return;
    }
    c.drawImage(A.cafe, 0, 0, 260, 132, 0, 1, CW, 133);
    rect(c, "#d86a9a", 0, 133, CW, 14);
    if (n > 154) { c.globalAlpha = 0.16; rect(c, "#fff", 0, 0, CW, CH); c.globalAlpha = 1; }
  };
  const base = (c, n) => {
    if (n >= 158) {
      rect(c, "#f7f5f4", 0, 0, CW, CH);
      const k = Math.min(1, (n - 157) / 3), p = new Path2D(n === 158 ? "M80 33 C92 45 90 58 99 63 L92 65 C86 55 84 44 74 37 Z" : "M88 40 C110 38 120 62 142 60 L139 71 C116 72 108 50 85 52 Z");
      c.save(); c.translate(k * 4, 0); c.fillStyle = "#dc0f3c"; c.fill(p); c.restore();
      return;
    }
    if (n === 157) {
      rect(c, "#fbf7f7", 0, 0, CW, CH);
      for (let i = 0; i < 26; i++) for (let j = 0; j < 15; j++) {
        const d = K.clamp(1 - Math.hypot(i - 19, j - 6) / 14);
        if (K.rand(i, j, 31) < d * 0.95) { c.globalAlpha = K.clamp(d * 1.5 - 0.2); rect(c, "#dd2a58", i * 10, j * 10, 10, 10); c.globalAlpha = 1; }
      }
      return;
    }
    rect(c, "#2a1c22", 0, 0, CW, CH);
    glow(c, 6, 60, 60, "rgba(230,10,70,0.95)", "rgba(230,10,70,0)");
    fill(c, [[0, 147], [8, 40], [40, 20], [66, 60], [52, 147]], "#1d1318");
    const dim = n < 154 ? 1 : n === 154 ? 0.75 : 0.3;
    c.globalAlpha = dim;
    const s = n < 154 ? 1 : 1.02;
    K.at(c, 130, 78, n < 154 ? 0 : 0.07 * (n - 153), s, () => {
      glow(c, 0, -6, 70, "rgba(255,40,90,0.35)", "rgba(255,40,90,0)");
      fill(c, [[-33, 27], [-33, -18], [-24, -18], [-24, -27], [-15, -27], [-15, -35], [15, -35], [15, -27], [24, -27], [24, -18], [33, -18], [33, 27], [13, 27], [13, 5], [8, -2], [-8, -2], [-13, 5], [-13, 27]], "#f0305a");
      for (const x of [-43, 37]) rect(c, "#e82a55", x, -5, 7, 32);
      for (const x of [-15, 8]) rect(c, "#2a1c22", x, -18, 7, 7);
      rect(c, "#fff", 0, -51, 13, 9); rect(c, "#fff", 0, -51, 1.5, 17);
      rect(c, "#d80f30", -3, 14, 8, 8);
    });
    if (n < 154) {
      txt(c, "raiding", 80, 121, 8.5, "#f0305a", { w: 800, f: "Inter Italic", italic: true });
      txt(c, "my neighbor\u2019s", 114, 120, 9, "#fff", { w: 500 });
      txt(c, "BASE", 133, 137, 19, "#fff", { w: 900, align: "center" });
    }
    if (n === 154) for (const [a, b, d, e] of [[180, 0, 250, 90], [200, 110, 250, 135], [115, 112, 150, 112]]) { c.strokeStyle = "#f0183c"; c.lineWidth = 4; c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.stroke(); }
    c.globalAlpha = 1;
    if (n >= 155) fill(c, [[118, 67], [124, 61], [130, 67], [124, 73]], "#d80f30");
  };

  const coin = (c, col) => { c.fillStyle = col; c.beginPath(); c.arc(0, 0, 50, 0, 7); c.fill(); };
  const BADGES = {
    "d-boar": (c) => {
      coin(c, "#bdf582");
      area(c, "#1c2a14", "M-37 20 L-32 4 L-22 -7 L-6 -11 L9 -25 L19 -17 L24 -2 L37 2 L39 11 L28 20 L19 13 L13 20 L0 17 L-9 23 L-17 19 Z");
      area(c, "#3c5228", "M-20 -4 L8 -20 L14 -12 L-10 0 Z");
      area(c, "#e4f5c8", "M22 7 L32 9 L26 13 Z");
    },
    "d-crate": (c) => {
      coin(c, "#fbf81c");
      const edge = (d, col) => { area(c, col, d); ln(c, "#3b2a1c", 2.5, d); };
      edge("M-42 -2 L-42 12 L2 34 L40 8 L40 -5 L2 17 Z", "#5d5560");
      edge("M-42 -2 L-14 -18 L40 -5 L2 17 Z", "#8b8290");
      edge("M-27 -8 L-27 1 L-1 16 L30 -3 L30 -11 L-1 5 Z", "#e8a018");
      edge("M-33 -22 L-33 -12 L-1 7 L30 -11 L30 -19 L-1 -3 Z", "#a85a1c");
      edge("M-33 -22 L3 -34 L30 -19 L-1 -3 Z", "#d98a30");
      ln(c, "#8a4a16", 2.5, "M-22 -26 L11 -8 M-10 -30 L21 -14");
    },
  };
  // Profile picture above the tweet: a pale-haired character, mostly off the top of the panel.
  const author = (c) => K.at(c, 51, 3.5, 0, 0.43, () => {
    coin(c, "#f7f3f4");
    c.save(); c.beginPath(); c.arc(0, 0, 50, 0, 7); c.clip();
    area(c, "#d9f21e", "M-50 -10 L-38 -4 L-33 30 L-50 32 Z M50 -12 L34 0 L36 26 L50 20 Z");
    area(c, "#fbf8f8", "M-38 -50 L36 -50 L40 30 L12 44 L-30 40 Z");
    area(c, "#f5d9da", "M-18 -6 L16 -4 L6 12 L-6 14 Z M-22 30 Q-14 14 -2 22 L2 44 L-18 50 Z");
    area(c, "#3a1c20", "M-20 16 L-4 12 L-12 30 Z M2 12 L22 8 L16 30 L0 40 Z");
    area(c, "#4d7f70", "M-24 -22 L-10 -26 L-6 -14 L-18 -10 Z");
    area(c, "#b01c2c", "M20 -24 L34 -22 L26 -12 Z");
    ln(c, "#cbbfc4", 2.5, "M-30 -20 L-34 24 M26 -20 L30 24 M-8 -6 L6 8");
    c.restore();
  });
  const star = (c, x, y, r) => fill(c, Array.from({ length: 10 }, (_, i) => { const a = (i * Math.PI) / 5 - Math.PI / 2, q = i % 2 ? r * 0.48 : r; return [x + Math.cos(a) * q, y + Math.sin(a) * q]; }), "#b8f02a");
  const DISCS = [
    [150, [["d-hood", 122, 50, 17], ["d-pink", 148, 46, 17], ["d-blond", 112, 84, 17]]],
    [151, [["d-blond", 121, 58, 18], ["d-pink", 160, 52, 17], ["d-hood", 196, 82, 20], ["d-crate", 101, 90, 18]]],
    [152, [["d-blond", 84, 92, 24], ["d-pink", 90, 45, 18], ["d-hood", 137, 52, 19], ["d-crate", 120, 128, 18]]],
    [153, [["d-crate", 77, 124, 24], ["d-blond", 163, 79, 24], ["d-pink", 180, 110, 25]]],
    [154, [["d-hood", 53, 78, 23], ["d-pink", 104, 56, 23], ["d-blond", 151, 80, 24], ["d-crate", 178, 122, 24], ["d-pink", 26, 116, 24]]],
    [155, [["d-hood", 33, 112, 25], ["d-pink", 75, 68, 23], ["d-blond", 135, 66, 25], ["d-crate", 176, 100, 26]]],
    [156, [["d-hood", 45, 135, 22], ["d-pink", 85, 101, 25], ["d-blond", 127, 80, 26], ["d-crate", 185, 98, 26]]],
    [157, [["d-pink", 107, 118, 27], ["d-blond", 154, 74, 27], ["d-crate", 217, 79, 28]]],
    [158, [["d-pink", 64, 108, 27], ["d-blond", 94, 60, 27], ["d-crate", 139, 55, 27], ["d-boar", 182, 80, 26]]],
    [159, [["d-blond", 94, 80, 28], ["d-crate", 156, 55, 27], ["d-boar", 209, 92, 25]]],
  ];
  const board = (c, n) => {
    if (n < 149) return tunnel(c, n, n < 147 ? BLUE : n < 148 ? TEAL : GREEN, 128 + (n - 147) * 6, 90 - (n - 147) * 6, n < 148 ? 0 : (n - 147) * 0.2);
    if (n === 149) return tunnel(c, n, GREEN, 130, 100, 0.42);
    rect(c, "#4c6e10", 0, 0, CW, CH);
    glow(c, 130, 70, 140, "rgba(150,200,30,0.55)", "rgba(150,200,30,0)");
    glow(c, 20, 20, 90, "rgba(20,40,0,0.7)", "rgba(20,40,0,0)"); glow(c, 80, 140, 80, "rgba(20,40,0,0.6)", "rgba(20,40,0,0)"); glow(c, 225, 40, 90, "rgba(25,45,0,0.65)", "rgba(25,45,0,0)");
    if (n === 150) { c.globalAlpha = 0.75; tunnel(c, n, GREEN, 130, 90, 0.75); c.globalAlpha = 0.45; rect(c, "#eaffd8", 0, 0, CW, CH); c.globalAlpha = 1; }
    for (const [x, y, r] of [[16, 25, 22], [78, 14, 22], [235, 60, 16]]) { c.globalAlpha = 0.55; disc(c, x, y, r, "#8cc820"); disc(c, x, y + 3, r * 0.55, "#1c3004"); c.globalAlpha = 1; }
    const set = DISCS.filter((d) => d[0] <= n).pop();
    set[1].forEach(([k, x, y, r]) => {
      if (BADGES[k]) K.at(c, x, y, 0, r / 50, () => BADGES[k](c));
      else c.drawImage(A[k], x - r, y - r, 2 * r, 2 * r);
    });
    const stars = n >= 157 ? 5 : Math.max(0, n - 152);
    for (let i = 0; i < stars; i++) star(c, 172 + i * 16.3 + (5 - stars) * 7, 13, 8);
  };
  const springfield = (c) => { c.drawImage(A.spring, 0, 0, 260, 132, 0, 1, CW, 133); rect(c, "#8c1428", 0, 133, CW, 14); };
  const tweet = (c, n) => {
    rect(c, "#3b3f48", 0, 0, CW, CH);
    for (let i = 0; i < 60; i++) { c.globalAlpha = 0.07; disc(c, K.rand(i, 41) * 100, 60 + K.rand(i, 42) * 80, 3 + K.rand(i, 43) * 12, i % 3 ? "#000" : "#fff"); c.globalAlpha = 1; }
    const up = n < 161 ? 0 : 20;
    c.save(); c.translate(0, -up); author(c); c.restore();
    rect(c, "#4d46b8", 92, 5 - up, 66, 13);
    txt(c, "@32Bitsxz", 93, 15 - up, 11, "#b9b2ff", { w: 800 });
    ["I haven\u2019t told", "you yet\u2026", "but we have a"].forEach((s, i) => txt(c, s, 90, 39 - up + i * 13.1, 10.2, "#fff", { w: 700, f: "Inter Tight", ls: 0.01 }));
    if (n >= 158) {
      c.drawImage(A["d-badge"], 24.5, 41);
      rect(c, "rgba(171,255,10,0.45)", 80, 72, 46, 8);
      txt(c, "32Bitsxz", 103, 80, 9, "#d8ff3a", { w: 900, align: "center" });
    }
  };

  const TOP = [[-97.3, tunnelTop], [173, fortnite], [443, anime], [711.5, look], [981.5, boy], [1251, ring]];
  const BOT = [[-231, side], [39, cafe], [309, base], [578.5, board], [848, springfield], [1117.5, tweet]];
  const strips = (c, n) => {
    const e = K.track(EDGE, n), dx = K.track(DX, n);
    if (e <= 0) return;
    const row = (cards, y, shift) => cards.forEach(([x, draw]) => {
      const px = x + shift;
      if (px > 1280 || px + CW < 0) return;
      c.save(); c.scale(1.5, 1.5); c.translate(px, y); c.beginPath(); c.roundRect(0, 0, CW, CH, 2); c.clip(); draw(c, n); c.restore();
    });
    row(TOP, e - CH - 0.5, -dx);
    row(BOT, 720 - e, dx);
  };

  // Crumpled paper: lit facets of a jittered Voronoi field.
  const PAPER = `uniform vec3 col;uniform float amp;
float height(vec2 p){float d1=9.,d2=9.;vec2 i=floor(p),f=fract(p);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),q=g+vec2(rnd(i+g),rnd(i+g+71.))-f;float d=length(q);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return d2-d1;}
float sh(vec2 p){p+=vec2(fbm(p*.8),fbm(p*.8+9.))*1.2;return height(p)+.5*height(p*2.3+5.)+.25*fbm(p*6.);}
void main(){vec2 p=uv*vec2(16,9)/2.4;float l=sh(p+vec2(.05,.07))-sh(p-vec2(.05,.07));o=vec4(col+l*amp/255.+(rnd(uv*R/2.)-.5)*.006,1);}`;
  const paper = (c, n) => {
    const dark = n >= 149;
    c.drawImage(K.gl(PAPER, { col: dark ? [0.062, 0.062, 0.062] : [0.679, 0.999, 0.04], amp: dark ? 9 : n < 148 ? 5 : 9 }, 960, 540), 0, 0, 1920, 1080);
  };

  const title = (c, n) => {
    const f = K.track(FRONT, n);
    if (f <= 0) return;
    WORD = WORD || word();
    const s = K.track(ZOOM, n);
    c.save();
    c.translate(918, 547.5); c.scale(s, s); c.translate(-918, -547.5);
    if (n < 154) {
      const at = f * 1.5, x0 = at - 540;
      const g = c.createLinearGradient(x0, 547.5, x0 + 270, 547.5 - 270);
      const stops = n < 149
        ? [[0, "#ffffff"], [0.42, "#d6ff86"], [0.63, "rgba(171,255,10,1)"], [0.79, "rgba(105,160,13,1)"], [0.9, "rgba(100,150,12,0.95)"], [1, "rgba(171,255,10,0)"]]
        : [[0, "#ffffff"], [0.24, "#f1ffd0"], [0.46, "#c3d2a5"], [0.69, "#788f46"], [0.84, "rgba(60,72,35,0.85)"], [1, "rgba(17,17,17,0)"]];
      stops.forEach((q) => g.addColorStop(q[0], q[1]));
      c.fillStyle = g;
    } else c.fillStyle = "#fbfbf6";
    c.fill(WORD, "evenodd");
    c.restore();
  };

  const labels = (c, n) => {
    if (n < 150) return;
    const y = K.track(LABY, n), o = { f: "JetBrains Mono", size: 24, w: 400, fill: "#ececec" };
    const put = (s, x, cy, align) => K.text(c, s, x * 1.5, (cy + 6) * 1.5, { ...o, align });
    put("SHOWREEL", 74.5, y); put("2026", 1205.5, y, "right"); put("VIDEO EDITOR", 74.5, 720 - y); put("MOTION DESIGNER", 1205.5, 720 - y, "right");
  };

  const chevron = (c, x, y, a, s = 9) => K.at(c, x, y, a, 1, () => { c.beginPath(); c.moveTo(-s, -s * 0.7); c.lineTo(0, 0); c.lineTo(-s, s * 0.7); c.strokeStyle = "#abff0a"; c.lineWidth = 2; c.stroke(); });
  const dash = (c, pts) => K.dash(c, (q) => {
    q.moveTo(pts[0] * 1.5, pts[1] * 1.5);
    for (let i = 2; i < pts.length; i += 6) q.bezierCurveTo(...pts.slice(i, i + 6).map((v) => v * 1.5));
  }, { color: "#abff0a", lw: 1.7, dash: [10, 9] });
  const coord = (c, x, y, tx = x, ty = y) => K.text(c, `x: ${Math.round(tx)}  y: ${Math.round(ty)}`, x, y - 13, { f: "Inter Text", size: 22.5, ls: 0.035, w: 500, fill: "#b9fb16" });
  const arrow = (c, x, y, dir) => {
    c.strokeStyle = LIME; c.lineWidth = 3; c.strokeRect(x + 1.5, y + 1.5, 33, 41);
    K.at(c, x + 17.5, y + 22, 0, 1, () => {
      c.scale(dir, 1);
      c.fillStyle = LIME; c.fillRect(-38, -4, 62, 8);
      fill(c, [[-6, -23], [6, -23], [32, 0], [6, 23], [-6, 23], [18, 0]], LIME);
    });
  };
  const overlay = (c, n) => {
    if (n < 150) return;
    const [bx, qx, by, qy] = K.track(BOXX.map((r) => [r[0], r.slice(1)]), n);
    const P = [(bx + 14) / 1.5, (by + 24) / 1.5], Q = [(qx + 18) / 1.5, (qy + 16) / 1.5];
    dash(c, [...P, P[0] - 65, P[1] + 80, K.lerp(546, 550, (n - 150) / 7), 290, 549, 370, 551, 450, Q[0] - 70, Q[1] - 45, ...Q]);
    if (n <= 153) {
      const k = (n - 150) * 9;
      dash(c, [509 + k * 0.6, 112, 520 + k * 0.6, 170, P[0] - 70, 190, P[0] - 12, 184]);
      chevron(c, (531 + k) * 1.5, 170 * 1.5, 0.75);
      dash(c, [Q[0] + 12, Q[1] - 8, 765 + k * 0.4, 420, 772, 340, 772, 272, 770, 200, 730, 120, 690 + k * 0.4, 90]);
      chevron(c, 771 * 1.5, 270 * 1.5, -1.57);
      if (n === 150) chevron(c, 549 * 1.5, 385 * 1.5, 1.6);
    }
    if (n === 158) {
      dash(c, [...P, 760, 190, 845, 330, 839, 390, 835, 500, 800, 640, 730, 700]);
      chevron(c, 830 * 1.5, 382 * 1.5, -1.75);
      dash(c, [Q[0], Q[1], 645, 620, 660, 640, 690, 650]); chevron(c, 683 * 1.5, 646 * 1.5, 0.5);
      coord(c, 1167, 957); c.strokeStyle = LIME; c.lineWidth = 2; c.strokeRect(1167, 958, 30, 34);
    }
    if (n >= 159) {
      const end = n < 161 ? [1185, 690] : [1181, 640];
      dash(c, [...P, 900, 176, 1150, 250, 1180, end[1]]);
      chevron(c, 1040 * 1.5, 290 * 1.5, -2.45);
      dash(c, [Q[0], Q[1], 630, 610, 670, 650, 715, 655]);
      dash(c, [...end, 1150, 700, 1100, 725, 1040, 750]);
      if (n >= 161) {
        dash(c, [1150, 645, 1070, 540, 900, 510, 790, 600, 750, 630, 720, 680, 700, 730]);
        chevron(c, 955 * 1.5, 553 * 1.5, Math.PI);
        chevron(c, 660 * 1.5, 643 * 1.5, 0.4);
      }
    }
    for (const [x, y, dir] of [[bx, by, 1], [qx, qy, -1]]) { arrow(c, x, y, dir); coord(c, x, y); }
    const DET = { 159: [[1705, 1005], [1758, 1020]], 160: [[1703, 992], [1738, 1003]], 161: [[1709, 966], [1745, 975]], 162: [[1715, 949], [1748, 955]] };
    (DET[n] || (n > 162 ? DET[162] : [])).concat(n === 160 ? [] : n >= 161 ? [[1091, 967], [1113, 970]] : []).forEach(([x, y]) => {
      coord(c, x, y); c.strokeStyle = LIME; c.lineWidth = 2; c.strokeRect(x, y + 2, 28, 34);
    });
  };

  K.titleLayer = (c, n) => {
    paper(c, n);
    strips(c, n);
    title(c, n);
    overlay(c, n);
    labels(c, n);
  };
  K.scene(144, 157, (c, n) => K.titleLayer(c, n));
  K.fontFace("NoteHand", "PatrickHand.ttf", {});
})();
