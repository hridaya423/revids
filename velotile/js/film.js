(function () {
  const M = window.MOTION;
  const tl = gsap.timeline({ paused: true });
  const $ = (q) => document.querySelector(q);
  // Frame n (1-based) shows from (n-1)/30; the small lead keeps a seek to exactly that time on the new value.
  const at = (n) => Math.max(0, (n - 1) / 30 - 0.004);
  const init = (el, vars) => gsap.set(el, vars);
  const put = (el, n, vars) => (at(+n) ? tl.set(el, vars, at(+n)) : init(el, vars));
  const track = (el, table, vars) => Object.keys(table).map(Number).sort((a, b) => a - b).forEach((n) => put(el, n, vars(table[n], n)));
  const show = (el, a, b, opacity = 1) => {
    if (a > 1) init(el, { autoAlpha: 0 });
    put(el, a, { autoAlpha: opacity });
    if (b) put(el, b + 1, { autoAlpha: 0 });
  };
  const reveal = (id, frames) => [...$(id).getElementsByTagName("i")].forEach((el, k) => show(el, frames[k]));
  const fades = (el, table) => track(el, table, (v) => ({ opacity: v }));
  const lerp = (a, b, t) => a + (b - a) * t;
  // Piecewise-linear knots [[frame, value], ...] sampled on every frame.
  const curve = (knots) => {
    const out = {};
    for (let k = 0; k + 1 < knots.length; k++) {
      const [a, x] = knots[k], [b, y] = knots[k + 1];
      for (let n = a; n <= b; n++) out[n] = lerp(x, y, (n - a) / (b - a));
    }
    return out;
  };
  const sweep = (id, knots) => track(`${id} > span`, curve(knots), (v) => ({ "--c": `${v.toFixed(1)}px` }));

  /* 1-56: glow, arrow, prompt */
  (function waves() {
    const c = $("#waves"), g = c.getContext("2d"), W = c.width, H = c.height;
    const h = [386, 395, 441, 514, 555, 564, 533, 490, 485, 502, 509, 494, 470, 463, 475, 493, 499];
    const erf = (x) => { const t = 1 / (1 + 0.3275911 * Math.abs(x)); const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x < 0 ? -y : y; };
    const im = g.createImageData(W, H);
    for (let x = 0; x < W; x++) {
      const u = (x / W) * 16, i = Math.min(15, Math.floor(u)), f = u - i;
      const p = [h[Math.max(0, i - 1)], h[i], h[i + 1], h[Math.min(16, i + 2)]];
      const mid = p[1] + 0.5 * f * (p[2] - p[0] + f * (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3] + f * (3 * (p[1] - p[2]) + p[3] - p[0])));
      for (let y = 0; y < H; y++) {
        const a = 0.5 * (1 + erf((y * 4 - mid) / (93 * 1.414)));
        const o = (y * W + x) * 4;
        im.data[o] = 8; im.data[o + 1] = 124; im.data[o + 2] = 255;
        im.data[o + 3] = 255 * a * 0.352;
      }
    }
    g.putImageData(im, 0, 0);
    const fall = [0, 45, 65, 75, 92, 100, 108, 118, 132, 135, 138, 138, 142, 146, 146];
    const gain = [1, 1, .926, .849, .769, .72, .647, .59, .527, .452, .358, .284, .215, .148, .04];
    fall.forEach((y, k) => put(c, k + 1, { y: y - 320 + 320, opacity: gain[k] }));
    put(c, 16, { opacity: 0 });
  })();

  show("#arrow-big", 1, 14);
  track("#arrow-big", M.bigArrowX, (r) => ({ x: r - 5.5, y: 360 }));
  init("#arrow-big .low", { strokeDasharray: "90 200", strokeDashoffset: 90 });
  track("#arrow-big .low", M.bigArrowLow, (v, n) => ({ strokeDashoffset: 90 - 88.9 * v, opacity: n === 1 ? 0 : 1 }));

  init("#cursor", { opacity: 0 });
  track("#cursor", M.cursorX, (x, n) => ({ x, opacity: 1, backgroundColor: `rgb(${M.cursorC[n]})` }));
  put("#cursor", 8, { opacity: 0 });
  put("#cursor", 15, { opacity: 0 });

  show("#arrow-small", 15, 51);
  track("#arrow-small", M.smallArrow, ([x, y, rotation], n) => ({ x: n < 47 ? x - 1.6 : x, y, rotation, scale: n < 47 ? 0.296 : n === 47 ? 0.303 : 0.289 }));
  show("#prompt", 16, 47);
  put("#prompt", 47, { opacity: 0.5 });
  track("#prompt", M.promptX, (x) => ({ x, y: 376.1 }));
  reveal("#prompt", [16, 23, 30]);
  [["#mark-1", 1, 31, 32], ["#mark-2", 2, 33, 37], ["#mark-3", 3, 38, 45]].forEach(([id, k, a, b]) => {
    show(id, a, b);
    put(`#prompt i:nth-child(${k})`, a, { color: "#fca82c" });
    if (k < 3) put(`#prompt i:nth-child(${k})`, b + 1, { color: "#fff" });
  });
  show("#caret", 15, 32);
  track("#caret", M.caretX, (x) => ({ x }));

  show("#prompt-box", 22, 50);
  track("#prompt-box", M.box, ([l, d, r]) => ({ x: l, width: r - l + 1 }));
  track("#prompt-box u", M.box, ([l, d]) => (d ? { x: d - l - 1, opacity: 1 } : { opacity: 0 }));

  for (const [p, shift] of [["a", -250], ["b", 0]]) for (const [k, table] of Object.entries(M.snip)) {
    const el = `#${p}-${k}`, b = $(el).firstElementChild, full = b.textContent;
    const frames = Object.keys(table).map(Number).sort((x, y) => x - y);
    b.textContent = "";
    const cuts = [...new Set([...Object.values(table).map((r) => r[0]), full.length, ...(k === "console" ? [11, 22] : [])])].sort((x, y) => x - y);
    let from = 0;
    const parts = cuts.map((c) => { const s = document.createElement("span"); s.textContent = full.slice(from, c); from = c; b.appendChild(s); return [c, s]; });
    // While half typed, the console line ends in ";" where its "(" will be.
    const semi = k === "console" ? [12, 23].map((c) => { const s = document.createElement("s"); s.textContent = ";"; parts.find((q) => q[0] === c)[1].before(s); return [c, s]; }) : [];
    show(el, frames[0] + shift, M.snipEnd[k] + shift - 1);
    let prev = -1;
    for (const f of frames) {
      const [n, cx, y] = table[f];
      put(el, f + shift, { x: cx - n * 4.5, y: y + 11 });
      if (n !== prev) parts.forEach(([c, s]) => put(s, f + shift, { opacity: c <= n && !semi.some(([q]) => q === n && c === n) ? 1 : 0 }));
      if (n !== prev) semi.forEach(([c, s]) => put(s, f + shift, { opacity: c === n ? 1 : 0 }));
      prev = n;
    }
  }

  const halo = { 53: [100, 12, 38], 54: [140, 25, 36], 55: [232, 41, 37], 56: [238, 38, 39], 57: [246, 34.5, 39], 58: [251, 31.5, 39], 59: [256, 28, 39], 60: [262, 23, 40], 61: [266, 18.5, 40], };
  const halo2 = { 269: [90, 19, 34], 270: [118, 28, 35], 271: [152, 32.5, 34], 272: [232, 41, 36], 273: [238, 38, 38], 274: [245, 35, 40], 275: [252, 31, 40], 276: [257, 27.5, 40], 277: [262, 22.5, 40], 278: [264, 19.5, 40], 279: [267, 15, 40], 280: [270, 10.5, 40], 281: [272, 6, 40] };
  const ring = ([r, b, s]) => {
    const stops = [];
    for (let k = -3; k <= 3; k += 0.5) if (r + k * s > 0) stops.push(`rgba(0,96,255,${((b / 255) * Math.exp((-k * k) / 2)).toFixed(4)}) ${(r + k * s).toFixed(1)}px`);
    return { opacity: 1, backgroundImage: `radial-gradient(circle at 639.5px 359.5px, rgba(0,96,255,0) ${Math.max(0, r - 3.2 * s).toFixed(1)}px, ${stops.join(",")}, rgba(0,96,255,0) ${(r + 3.2 * s).toFixed(1)}px)` };
  };
  init(["#halo1", "#halo2"], { opacity: 0 });
  track("#halo1", halo, ring);
  put("#halo1", 62, { opacity: 0 });
  track("#halo2", halo2, ring);
  put("#halo2", 282, { opacity: 0 });

  /* 52-83: up arrow, dot mosaic, pixel map */
  show("#arrow-up", 52, 69);
  track("#arrow-up", { 52: [313.5, 0.75], 55: [276.4, 1.391], 66: [276.8, 1.38], 67: [279, 1.34], 68: [283, 1.26], 69: [290, 1.14] }, ([y, scale]) => ({ x: 639.4, y, scale, rotation: -90 }));
  track("#arrow-up", { 52: [148, 206, 255], 64: [197, 229, 255], 65: [212, 237, 255], 66: [219, 241, 255], 67: [226, 243, 255], 68: [232, 247, 255], 69: [238, 251, 255] }, (c) => ({ stroke: `rgb(${c})` }));
  track("#arrow-up", { 52: 0, 55: 0.05, 63: 0.12, 64: 0.6, 65: 0.9, 66: 1 }, (v) => ({ filter: v ? `drop-shadow(0 0 4px rgba(160,208,255,${v}))` : "none" }));
  fades("#arrow-glow", { 1: 0, 55: 0.06, 60: 0.03, 63: 0.05, 64: 0.62, 65: 0.9, 66: 1, 70: 0 });
  Object.entries(buildMosaic($("#mosaic"))).forEach(([n, c]) => show(c, +n, +n));
  show("#pin-glow", 70, 73);
  track("#pin-glow", { 70: [25, 18.5, "150,255,246"], 71: [21, 15.5, "135,240,248"], 72: [18, 13, "120,228,250"], 73: [15, 10.6, "105,214,250"] }, ([r, core, c]) => ({
    x: 639.5, y: 367.5,
    backgroundImage: `radial-gradient(circle, rgb(${c}) ${core - 2}px, #fff ${core + 1.5}px, #fff ${r - 2}px, rgba(209,221,255,.55) ${r + 1}px, rgba(146,190,255,.25) ${r + 7}px, transparent ${r + 20}px)`,
  }));
  const rv = buildReveal($("#reveal-frames"), M.mosaic);
  Object.entries(rv.frames).forEach(([n, d]) => show(d, +n, +n === 83 ? 0 : +n));

  /* 84-97: map card over the sky */
  show("#haze", 84, 84);
  track("#map-zoom", { 84: 0.9825, 85: 0.9839, 86: 0.9859, 87: 0.9881, 88: 0.9912, 89: 0.9951, 90: 1, 91: 1.0061, 92: 1.0136, 93: 1.0236, 94: 1.0371, 95: 1.0548, 96: 1.0822, 97: 1.1349 }, (scale) => ({ scale }));
  fades("#card-late", { 1: 0, 94: 0.3, 95: 0.8, 96: 1, 97: 1 });

  /* 98-181: garage */
  track("#room", M.garage, ([scale, x, y]) => ({ scale, x, y }));
  const route = $("#route-line").getTotalLength();
  init("#route path", { strokeDasharray: `${route} ${route}` });
  const ends = { 98: 377, 99: 416, 100: 451, 101: 489, 102: 530, 103: 569, 104: 609, 105: 655 };
  track("#route path", ends, (qx) => {
    let l = 0;
    while (l < route && $("#route-line").getPointAtLength(l).x < qx) l += 1;
    return { strokeDashoffset: route - l };
  });
  show("#route-dot", 104);
  track("#route-dot", M.dot, (w, n) => ({ scale: w / 81, y: n < 106 ? [1.5, 1][n - 104] : 0 }));
  const bump = (rgb, peak, r, spread) => {
    const stops = [];
    for (let k = -3; k <= 3; k += 0.375) stops.push([r + k * spread, `rgba(${rgb},${(peak * Math.exp((-k * k) / 2)).toFixed(4)})`]);
    return stops;
  };
  const shock = { 105: [40, .1], 106: [85, .17], 107: [119, .2], 108: [142, .21], 109: [162, .22], 110: [181, .24], 111: [198, .25], 112: [207, .24], 113: [215, .235], 114: [223, .22], 115: [231, .205], 116: [234, .18], 117: [237, .155], 118: [226, .2], 119: [230, .16], 120: [234, .11], 121: [238, .06] };
  init("#floor-glow", { scaleY: 0.45 });
  show("#floor-glow", 105, 121);
  track("#floor-glow", shock, ([r, peak], n) => ({
    backgroundImage: `radial-gradient(circle at 50% 50%, rgba(0,110,252,${(peak * 0.16).toFixed(3)}) 0px, ${bump("0,110,252", peak, r, n < 107 ? 34 : n < 118 ? 54 : 46).filter((q) => q[0] > 0).map(([d, c]) => `${c} ${d.toFixed(1)}px`).join(",")}, transparent)`,
  }));

  init("#wash", { autoAlpha: 0 });
  const band = { y: curve([[122, 1240], [125, 930], [128, 760], [131, 500], [134, 345], [137, 140], [140, -90], [143, -270]]), a: curve([[122, .5], [125, .45], [128, .39], [131, .24], [134, .24], [137, .27], [140, .44], [143, .5]]), s: curve([[122, 190], [128, 190], [131, 165], [137, 155], [143, 190]]) };
  for (let n = 122; n <= 143; n++) put("#wash", n, {
    autoAlpha: 1,
    backgroundImage: `linear-gradient(180deg, transparent -900px, ${bump("3,107,252", band.a[n], band.y[n], band.s[n]).map(([d, c]) => `${c} ${d.toFixed(1)}px`).join(",")}, transparent 1900px)`,
  });
  put("#wash", 144, { autoAlpha: 0 });

  show("#pill", 105);
  const longRim = "linear-gradient(90deg,#609bff,#70abff 90px,#82b0ff 210px,#96bfff 330px,#a7d1ff 450px,#bad6ff 570px,#c6daff 690px)";
  put("#pill", 118, { backgroundImage: longRim });
  put("#pill", 145, { backgroundImage: "linear-gradient(100deg,#86b4ff,#a8ceff 50%,#cbddff)" });
  track("#pill", M.pill, ([l, r, t, b, e, q]) => ({ x: l - e, y: t - e, width: r - l + 2 * e, height: b - t + 2 * e, borderRadius: q + e }));
  track("#pill div", M.pill, ([l, r, t, b, e, q]) => ({ x: e, y: e, width: r - l, height: b - t, borderRadius: q }));
  show("#someone", 105, 117);
  track("#someone", M.someone, ([x]) => ({ x, y: 370.77 }));
  reveal("#someone", [105, 107, 109, 110, 114, 115]);
  show("#changing", 118, 144);
  track("#changing", M.changing, ([x]) => ({ x, y: 378.67 }));
  reveal("#changing", [118, 119, 120, 122, 124, 125, 127, 129, 130, 134, 137, 140, 144]);
  show("#everything", 145);
  track("#everything", M.everything, ([x, y, scale]) => ({ x, y, scale }));
  reveal("#everything", [145, 146, 150, 153, 157]);
  sweep("#changing", [[118, -6], [119, 6], [120, 16], [121, 34], [122, 55], [123, 82], [124, 111], [125, 146], [126, 182], [127, 215], [128, 252], [129, 290], [130, 329], [131, 363], [132, 398], [133, 437], [134, 472], [135, 503], [136, 536], [137, 563], [138, 594], [139, 617], [140, 635], [141, 648], [142, 663], [144, 1200]]);
  track("#changing > span", { 141: "#006de6", 142: "#005ec7", 143: "#00489d", 144: "#000" }, (c) => ({ "--b": c }));
  sweep("#everything", [[145, 22], [146, 24], [147, 43], [148, 63], [149, 87], [150, 109], [151, 136], [152, 173], [153, 205], [154, 228], [155, 260], [156, 289], [157, 325], [158, 346], [159, 358], [160, 368], [161, 380], [162, 385], [163, 390], [171, 461]]);
  show("#edge-blur", 118, 144);

  const pillBox = ([l, r, t, b]) => ({ x: l, y: t, width: r - l, height: b - t, borderRadius: (b - t) / 2 });
  show("#glass-inner", 162);
  show("#glass-outer", 166, 178);
  for (const [n, [inner, outer]] of Object.entries(M.rings)) {
    const [scale, x, y] = M.garage[n];
    put("#glass-inner", n, pillBox(inner));
    put("#glass-inner .room", n, { scale, x: x - inner[0], y: y - inner[2] });
    if (!outer) continue;
    put("#glass-outer", n, pillBox(outer));
    put("#glass-outer .room", n, { scale, x: x - outer[0], y: y - outer[2] });
  }
  show("#white-out", 175);

  /* 182-225: squares, AND NOBODY KNOWS IT */
  M.grid.forEach((row, j) => row.forEach((c, i) => c && show(`#cell-${j}${i}`, c[0], c[1])));
  const size = [52, 44, 40, 38, 36, 34, 32, 32, 30, 30, 28];
  size.forEach((s, k) => put("#square", 182 + k, { scale: s / 52 }));
  const blue = [36, 71, 103, 141, 177, 213, 246, 212, 176, 141, 103, 68, 35, 0];
  blue.forEach((b, k) => put("#square", 206 + k, { backgroundColor: `rgb(${Math.round(b * 0.004)},${Math.round(b * 0.490)},${Math.round(b * 1.027)})` }));
  const drop = { 218: -0.25, 219: -0.75, 220: -1.75, 221: -2.75, 222: -4.25, 223: -6.25, 224: -8.25, 225: -11.25 };
  track("#square", drop, (y) => ({ y }));
  Object.entries({ and: 204, nobody: 205, knows: 206, it: 207 }).forEach(([id, n]) => { show(`#${id}`, n); track(`#${id}`, M.words[id], ([x, y]) => ({ x, y })); });
  sweep("#knows", [[206, -400], [211, -200], [212, -42], [213, -40], [214, -37], [215, -20], [216, -3], [217, 13], [218, 35], [219, 50], [220, 74], [221, 99], [222, 126], [223, 143], [224, 164], [225, 189], [233, 373]]);

  /* 226-303: photo strip, the ones who won */
  track("#strip", M.strip, ([x, y]) => ({ x, y }));
  show("#the", 236); show("#who", 248);
  track("#the", M.the, ([x, y]) => ({ x, y })); reveal("#the", [236, 243]);
  track("#who", M.who, ([x, y]) => ({ x, y })); reveal("#who", [248, 255]);
  track("#won", M.ww, ([x, y]) => ({ x, y })); reveal("#won", [268, 277, 283, 290]);
  sweep("#won", [[268, -400], [276, -200], [277, 47], [278, 49], [279, 57], [280, 74], [281, 95], [282, 119], [283, 204], [284, 236], [285, 270], [286, 310], [287, 343], [288, 381], [289, 425], [290, 508], [291, 539], [292, 566], [300, 921]]);

  /* 304-333: collage */
  for (const [id, [cx, cy, w, h, rotation, n]] of Object.entries(M.collage)) {
    init(`#c-${id}`, { x: cx - w / 2, y: cy - h / 2, width: w, height: h, rotation });
    show(`#c-${id}`, n);
  }
  track("#stack", M.stack, (x) => ({ x }));

  /* 334-400: they made the world */
  [["apple", 334, 349], ["laptop", 350, 365], ["floor", 366, 381], ["recline", 382, 0]].forEach(([k, a, b]) => show(`#full-${k}`, a, b));
  [3.3, 3.1, 2.9, 2.5, 2.2, 1.7, 1.2, .6, 0, -.7, -1.7, -2.6, -3.8, -5.4, -7, -9.1, -11.6, -15.1, -22.7].forEach((y, k) => put("#full-recline", 382 + k, { y }));
  const row = [0, 119.4, 247.2, 371.5];
  ["they", "made", "the", "world"].forEach((id, k) => {
    const el = `#w-${id}`, start = 334 + 16 * k;
    init(el, { x: [483.38, 466.5, 522.13, 420.38][k], y: row[k], opacity: 0.485 });
    put(el, start, { opacity: 1 });
    if (k < 3) put(el, start + 16, { opacity: 0.485 });
    track("#world", M.world[id], ([, y]) => ({ y: y - row[k] }));
  });

  /* 401-516: believe, sell your story */
  const ember = { 408: .02, 409: .055, 410: .15, 411: .28, 412: .38, 413: .48, 414: .58, 415: .68, 416: .75, 417: .81, 418: .865, 419: .91, 420: .95, 421: .97, 422: .985, 424: 1, 496: 1, 498: .92, 500: .83, 503: .7, 506: .6, 509: .49, 512: .37, 514: .3, 516: .22 };
  init("#ember", { opacity: 0 });
  fades("#ember", ember);
  show("#believe", 401, 445);
  track("#believe", M.believe, ([x, y]) => ({ x, y }));
  reveal("#believe", [401, 403, 407, 411, 415]);
  [[1.5, .72, .8], [1.1, .76, .75], [.7, .79, .7], [.5, .82, .62], [.4, .85, .55], [.3, .88, .47], [.2, .91, .4], [.1, .93, .32], [0, .95, .24], [0, .98, .12]].forEach(([b, o, h], k) => put("#believe", 401 + k, { filter: `blur(${b}px) drop-shadow(0 0 2.2px rgba(255,255,255,${h})) drop-shadow(0 0 3px rgba(255,255,255,${(h * 0.7).toFixed(2)}))`, opacity: o }));
  put("#believe", 411, { filter: "none", opacity: 1 });
  [.88, .73, .59, .45, .3, .16].forEach((o, k) => put("#believe", 440 + k, { opacity: o }));
  sweep("#believe", [[401, -400], [411, -200], [412, -37], [413, -29], [414, -19], [415, -9], [416, 7], [417, 26], [418, 42], [419, 55], [420, 77], [421, 101], [422, 124], [423, 140], [424, 165], [425, 191], [426, 226], [434, 426]]);
  show("#sell", 449);
  track("#sell", M.sell, ([x, y]) => ({ x, y }));
  reveal("#sell", [449, 454, 460, 465, 470, 476]);
  sweep("#sell", [[449, -400], [450, -200], [451, -48], [452, -40], [453, -26], [454, -14], [455, -8], [456, 15], [457, 33], [458, 42], [459, 59], [460, 86], [461, 110], [462, 131], [463, 148], [464, 176], [465, 202], [466, 228], [467, 252], [468, 278], [469, 306], [470, 333], [471, 356], [472, 381], [473, 409], [474, 430], [475, 460], [476, 479], [477, 501], [478, 517], [479, 534], [480, 553], [481, 574], [482, 591], [490, 735]]);

  /* 517-603: logo */
  track("#logo", M.logo, (x) => ({ x: x - 0.25, y: 0.26 }));
  show("#velo", 545);
  track("#velo", M.velo, (x) => ({ x, y: 390.07 }));
  fades("#velo", { 545: .2, 546: .4, 547: .6, 548: .8, 549: 1 });

  window.__timelines = window.__timelines || {};
  window.__timelines["velotile"] = tl;
  const ready = Promise.all([rv.ready, document.fonts.ready, ...[...document.images].map((i) => i.decode().catch(() => {}))]);
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
})();
