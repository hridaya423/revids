(() => {
  K.fontFace("Hand", "ReenieBeanie.ttf", {});
  K.fontFace("Marker", "CoveredByYourGrace.ttf", {});
  const portrait = K.image("assets/desk/portrait.webp"), sketch = K.image("assets/desk/sketch.webp");
  const RAD = Math.PI / 180, INK = "#2b292b";
  // Camera per frame: [scale, rotation deg, x, y] where desk point (960, 540) lands on screen. Desk units are frame 296 pixels.
  const CAM = {277:[0.5779,13.31,824.2,358.4],278:[0.5931,12.27,842.8,368.9],279:[0.6254,10.24,864.3,389.3],280:[0.6477,8.91,875.6,404.3],281:[0.6809,7.15,891.2,426.3],282:[0.7004,6.18,900.6,439.1],283:[0.7265,4.94,913.7,456.2],284:[0.7415,4.26,921.5,466.0],285:[0.7619,3.39,931.7,479.0],286:[0.7738,2.90,937.6,486.7],287:[0.7898,2.26,945.0,496.9],288:[0.7991,1.88,949.1,502.9],289:[0.8117,1.41,954.0,510.9],290:[0.8198,1.14,956.4,515.7],291:[0.8310,0.80,958.9,522.1],292:[0.8394,0.61,959.6,525.8],293:[0.8513,0.37,959.9,530.7],294:[0.8641,0.24,959.9,533.6],295:[0.8878,0.08,959.9,537.6],296:[1.0000,-0.00,960.0,540.0],297:[1.0222,-0.09,960.0,543.5],298:[1.0327,-0.13,960.1,545.5],299:[1.0403,-0.16,960.1,547.9],300:[1.0462,-0.16,960.0,549.2],301:[1.0548,-0.14,959.9,551.0],302:[1.0626,-0.12,959.9,552.0],303:[1.0775,-0.06,959.7,553.6],304:[1.0916,-0.01,959.2,554.4],305:[1.1212,0.10,958.7,555.7],306:[1.1514,0.12,958.9,557.7],307:[1.2139,0.13,958.9,561.9],308:[1.2717,0.45,955.9,562.4],309:[1.3702,0.89,950.8,562.8],310:[1.4306,0.70,947.7,570.9],311:[1.5139,0.87,944.2,574.4],312:[1.5615,0.31,943.9,578.0],313:[1.6251,-0.56,943.0,584.1],314:[1.6574,-1.12,942.8,588.1],315:[1.7005,-1.92,942.3,594.0],316:[1.7179,-2.39,942.2,597.3],317:[1.7404,-3.00,942.1,601.2],318:[1.7429,-3.33,942.2,602.9],319:[1.7484,-3.75,941.8,604.9],320:[1.7331,-3.66,942.1,604.6],321:[1.7264,-3.59,942.1,603.4],322:[1.7119,-3.53,941.5,601.8],323:[1.6953,-3.43,942.1,598.7],324:[1.6753,-3.58,941.5,598.4],325:[1.6497,-3.54,942.3,590.8],326:[1.6210,-3.50,943.1,583.4],327:[1.5720,-3.50,943.1,565.5],328:[1.5210,-3.48,942.8,547.1],329:[1.4494,-3.44,942.5,518.1],330:[1.4160,-3.42,941.7,505.7],331:[1.3854,-3.36,940.4,493.9],332:[1.3698,-3.32,939.7,488.7],333:[1.3548,-3.26,939.3,482.8],334:[1.3470,-3.23,938.7,480.3],335:[1.3395,-3.18,938.0,476.9],336:[1.3354,-3.14,937.7,475.3],337:[1.3328,-3.11,937.8,473.5],338:[1.3313,-3.09,938.1,472.5],339:[1.3313,-3.07,938.6,471.6],340:[1.3314,-3.05,939.2,471.0],341:[1.3320,-3.03,939.8,470.6],342:[1.3326,-3.00,940.2,470.3],343:[1.3350,-3.01,941.8,470.0],344:[1.3364,-2.99,942.7,469.9],345:[1.3378,-2.96,943.5,469.8],346:[1.3385,-2.94,944.0,469.8],347:[1.3395,-2.90,944.4,469.7],348:[1.3396,-2.87,944.6,469.6],349:[1.3403,-2.83,944.6,469.5],350:[1.3406,-2.80,944.4,469.6],351:[1.3412,-2.74,943.6,469.9],352:[1.3415,-2.69,942.8,469.9],353:[1.3422,-2.62,941.8,470.0],354:[1.3432,-2.57,940.7,470.1],355:[1.3445,-2.50,939.2,470.4],356:[1.3460,-2.46,938.4,470.5],357:[1.3481,-2.39,937.0,470.5],358:[1.3495,-2.35,936.3,470.5],359:[1.3514,-2.29,935.3,470.4],360:[1.3527,-2.26,934.7,470.4],361:[1.3539,-2.23,934.5,470.2],362:[1.3545,-2.22,934.5,470.0],363:[1.3556,-2.21,934.7,469.8],364:[1.3563,-2.20,934.7,469.4],365:[1.3572,-2.18,935.0,468.9],366:[1.3575,-2.18,935.1,468.6]};
  // Open notebook per frame, relative to frame 322.
  const PAGE = {313:[0.9491,-1.16,937.3,533.7],314:[0.9682,-1.00,944.6,535.1],315:[0.9957,-0.90,952.2,537.8],316:[1.0065,-0.73,955.1,538.6],317:[1.0350,-0.63,957.8,541.1],318:[1.0334,-0.71,958.1,540.5],319:[1.0284,-0.32,958.6,541.0],320:[1.0194,-0.22,958.9,541.4],321:[1.0121,-0.08,959.7,541.0],322:[1.0000,0.00,960.0,540.0],323:[0.9881,0.08,960.1,536.9],324:[0.9747,0.12,960.1,533.5],325:[0.9564,0.18,960.1,525.2],326:[0.9375,0.22,960.2,516.9],327:[0.9024,0.27,960.2,496.3],328:[0.8669,0.25,960.3,475.2],329:[0.8166,0.28,960.4,443.3],330:[0.7931,0.33,960.4,429.5],331:[0.7724,0.39,960.7,417.0],332:[0.7616,0.37,960.8,411.0],333:[0.7511,0.41,961.0,404.7],334:[0.7454,0.45,961.1,401.5],335:[0.7402,0.52,961.2,398.2],336:[0.7373,0.49,961.2,396.3],337:[0.7343,0.58,961.4,394.1],338:[0.7329,0.59,961.6,392.9],339:[0.7316,0.63,961.7,391.5],340:[0.7317,0.67,961.7,391.0],341:[0.7321,0.70,961.9,390.2],342:[0.7331,0.73,962.0,389.9],343:[0.7340,0.79,962.0,389.7],344:[0.7354,0.85,962.2,389.7],345:[0.7362,0.86,962.3,389.3],346:[0.7371,0.89,962.4,389.0],347:[0.7377,1.13,962.1,389.8],348:[0.7391,0.95,962.6,388.7],349:[0.7402,1.00,962.7,388.4],350:[0.7411,1.01,962.8,388.2],351:[0.7421,1.07,962.8,388.0],352:[0.7425,1.16,962.4,387.9],353:[0.7439,1.33,961.9,388.3],354:[0.7448,1.22,962.1,387.3],355:[0.7465,1.28,961.7,387.1],356:[0.7474,1.39,961.3,387.5],357:[0.7490,1.34,960.7,386.9],358:[0.7498,1.38,960.4,386.7],359:[0.7501,1.46,959.6,386.5],360:[0.7515,1.44,959.3,386.6],361:[0.7522,1.46,958.5,386.6],362:[0.7525,1.41,957.7,386.5],363:[0.7527,1.48,957.1,386.6],364:[0.7533,1.46,956.5,386.7],365:[0.7527,1.59,955.2,387.0],366:[0.7539,1.52,954.9,387.0]};
  const view = (c, [s, r, x, y]) => { c.translate(x, y); c.rotate(r * RAD); c.scale(s, s); c.translate(-960, -540); };

  const hand = (c, s, x, y, size, o = {}) => K.at(c, x, y, (o.rot || 0) * RAD, 1, () => {
    K.text(c, s, 0, 0, { f: "Hand", size, fill: o.color || INK, stroke: o.color || INK, lw: o.lw ?? size * 0.03, ls: o.ls || 0, stretch: o.stretch, align: o.align, alpha: o.alpha });
  });
  const inkPath = Object.fromEntries(Object.entries(window.DESK_INK).map(([k, d]) => [k, new Path2D(d)]));
  const ink = (c, k, color = INK) => { c.fillStyle = color; c.fill(inkPath[k], "evenodd"); };
  const line = (c, pts, w = 2, color = INK, alpha = 1) => {
    c.save(); c.globalAlpha *= alpha; c.strokeStyle = color; c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.beginPath();
    c.moveTo(...pts[0]);
    if (pts.length === 3 && pts.curve) c.quadraticCurveTo(...pts[1], ...pts[2]); else if (pts.length === 4 && pts.curve) c.bezierCurveTo(...pts[1], ...pts[2], ...pts[3]); else pts.slice(1).forEach((p) => c.lineTo(...p));
    c.stroke(); c.restore();
  };
  const curve = (...p) => Object.assign(p, { curve: true });
  const box = (c, pts, w = 2.2, color = INK, alpha = 1) => {
    c.save(); c.globalAlpha *= alpha; c.strokeStyle = color; c.lineWidth = w; K.poly(c, pts); c.stroke(); c.restore();
  };
  const fill = (c, pts, color) => { K.poly(c, pts); c.fillStyle = color; c.fill(); };
  const shadow = (c, pts, dx, dy, blur = 6, a = 0.3) => {
    c.save(); c.filter = `blur(${blur * c.zoom}px)`; c.fillStyle = `rgba(50,44,62,${a})`; K.poly(c, pts.map(([x, y]) => [x + dx, y + dy])); c.fill(); c.restore();
  };

  function mat(c) {
    const O = [372, 836], ang = 6.0 * RAD, w = 1102, h = 742;
    c.save(); c.translate(...O); c.rotate(ang);
    c.save(); c.filter = `blur(${5 * c.zoom}px)`; c.fillStyle = "rgba(60,54,72,.38)"; K.rr(c, -12, -h + 6, w, h, 26); c.fill(); c.restore();
    K.rr(c, 0, -h, w, h, 26); c.fillStyle = "#44aa75"; c.fill(); c.clip();
    const L = 72, B = 66, gw = 960, gh = 600, u = 30;
    c.strokeStyle = "rgba(196,248,220,.5)"; c.lineWidth = 1.1; c.beginPath();
    for (let i = 0; i * u <= gw; i++) if (i % 2) { c.moveTo(L + i * u, -B); c.lineTo(L + i * u, -B - gh); }
    for (let i = 0; i * u <= gh; i++) if (i % 2) { c.moveTo(L, -B - i * u); c.lineTo(L + gw, -B - i * u); }
    c.stroke();
    c.strokeStyle = "rgba(205,250,226,.85)"; c.lineWidth = 1.9; c.beginPath();
    for (let i = 0; i * u <= gw; i += 2) { c.moveTo(L + i * u, -B); c.lineTo(L + i * u, -B - gh); }
    for (let i = 0; i * u <= gh; i += 2) { c.moveTo(L, -B - i * u); c.lineTo(L + gw, -B - i * u); }
    c.stroke();
    c.lineWidth = 1.4; c.beginPath();
    c.moveTo(L, -B); c.lineTo(L + gh, -B - gh); c.moveTo(L, -B); c.lineTo(L + gh / 1.732, -B - gh);
    c.moveTo(L + gw - 270, -B); c.arc(L + gw, -B, 270, Math.PI, Math.PI * 1.5); c.moveTo(L + gw - 150, -B); c.arc(L + gw, -B, 150, Math.PI, Math.PI * 1.5);
    c.stroke();
    c.lineWidth = 1.8; c.strokeRect(L - 11, -B - gh - 11, gw + 22, gh + 22);
    c.lineWidth = 1.1; c.beginPath();
    for (let i = 0; i * 7.5 <= gw; i++) { const t = i % 8 ? (i % 4 ? 5 : 8) : 12; for (const [y, d] of [[-B + 11, 1], [-B - gh - 11, -1]]) { c.moveTo(L + i * 7.5, y); c.lineTo(L + i * 7.5, y + t * d); } }
    for (let i = 0; i * 7.5 <= gh; i++) { const t = i % 8 ? (i % 4 ? 5 : 8) : 12; for (const [x, d] of [[L - 11, -1], [L + gw + 11, 1]]) { c.moveTo(x, -B - i * 7.5); c.lineTo(x + t * d, -B - i * 7.5); } }
    c.stroke();
    const num = { f: "Inter Text", w: 500, size: 17, fill: "rgba(214,252,232,.92)", align: "center" };
    for (let i = 1; i <= 15; i++) { K.text(c, String(i), L + i * 60, -B + 41, num); K.text(c, String(i), L + gw - i * 60, -B - gh - 26, num); }
    for (let i = 1; i <= 9; i++) { K.text(c, String(i), L + gw + 33, -B - i * 60 + 6, num); K.text(c, String(i), L - 31, -B - i * 60 + 6, num); }
    K.text(c, "inch", 32, -20, { ...num, size: 13 });
    c.restore();
  }

  function note(c, q, text, o = {}) {
    box(c, q, 2.4, "#3a383b", 0.9);
    const [a, b, d, e] = q, ang = Math.atan2(b[1] - a[1], b[0] - a[0]) / RAD, m = [(a[0] + b[0] + d[0] + e[0]) / 4, (a[1] + b[1] + d[1] + e[1]) / 4];
    for (let i = 1; i < 6; i++) line(c, [[K.lerp(d[0], e[0], i * 0.045), K.lerp(d[1], e[1], i * 0.045)], [K.lerp(d[0], b[0], i * 0.055), K.lerp(d[1], b[1], i * 0.055)]], 1, "#666", 0.6);
    const t = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    c.save(); c.translate(...t); c.rotate(ang * RAD); c.fillStyle = "rgba(120,118,122,.55)"; c.fillRect(-15, -5, 30, 5); c.restore();
    text.split("|").forEach((s, i, l) => K.at(c, m[0], m[1], ang * RAD, 1, () => hand(c, s, 0, 5 + (i - (l.length - 1) / 2) * 15, 17, { align: "center", lw: 0.7, stretch: 1.12, color: "#444246" })));
  }
  function leftPaper(c, lift) {
    const back = [[-263, 388], [-180, 372], [-170, 800], [-212, 806]];
    fill(c, back, "#c4c2c9");
    const P = [[-188, 371], [446, 322], [452, 400], [453, 500], [449, 600], [432, 738], [310, 757], [-195, 796]];
    shadow(c, [[-188, 371], [446, 322], [449, 600], [400, 760], [-195, 796]], -14, 14, 9, 0.35);
    fill(c, P, "#fbfafb");
    c.save(); K.poly(c, P); c.clip();
    for (let i = 0; i < 11; i++) for (let j = 0; j < 2; j++) line(c, [[-160 + j * 62, 412 + i * 33], [-160 + j * 62 + 24 + K.rand(i, j) * 24, 410 + i * 33]], 4, "#eed4da", 0.6);
    line(c, [[-60, 372], [-46, 790]], 1.5, "#e8dde0", 0.8);
    
    note(c, [[-42, 403], [50, 380], [68, 457], [-27, 480]], "what if the edit|was ONE shot?");
    note(c, [[70, 372], [168, 370], [170, 450], [71, 449]], "cut on|the beat|ALWAYS");
    note(c, [[177, 376], [273, 359], [286, 437], [190, 452]], "less text,|more feeling");
    note(c, [[316, 372], [414, 378], [410, 457], [314, 454]], "halftone|everything");
    note(c, [[-43, 527], [52, 499], [71, 577], [-20, 603]], "sound = 50%|of the edit");
    note(c, [[7, 632], [103, 640], [100, 716], [4, 713]], "make it feel|like paper");
    note(c, [[108, 623], [205, 608], [216, 686], [118, 702]], "hook them in|3 seconds");
    note(c, [[224, 622], [322, 624], [318, 704], [224, 704]], "one more|keyframe.");
    note(c, [[334, 592], [421, 570], [425, 643], [347, 668]], "what would|32Bits do?");
    c.save(); c.translate(202, 484); c.rotate(-3 * RAD); K.rr(c, -54, -12, 108, 24, 12); c.strokeStyle = INK; c.lineWidth = 2; c.stroke(); hand(c, "brainstorm", 0, 6, 20, { align: "center", lw: 0.7, stretch: 1.15 }); c.restore();
    ink(c, "ideas"); ink(c, "thinking");
    line(c, curve([84, 588], [160, 592], [180, 572], [336, 571]), 2.6);
    line(c, curve([102, 498], [82, 488], [73, 472]), 2); line(c, [[70, 484], [73, 471], [84, 478]], 2);
    line(c, curve([330, 526], [340, 560], [375, 566]), 2); line(c, [[366, 558], [377, 567], [366, 573]], 2);
    if (lift) { c.save(); c.filter = `blur(${3 * c.zoom}px)`; c.fillStyle = 'rgba(80,78,88,.26)'; K.poly(c, [[300, 762], [322, 722], [368, 665], [424, 602], [460, 540], [470, 770]]); c.fill(); c.restore(); }
    c.beginPath(); c.ellipse(381, 621, 58, 57, 0, 0, 7); c.strokeStyle = "#c2395f"; c.lineWidth = 2; c.stroke();
    c.restore();
  }
  // Handwritten word whose ink spans x0..x1 along a baseline starting at y with the given slope.
  function word(c, s, x0, x1, y, rot, lw = 1.4, o = {}) {
    const r = rot * RAD, w = (x1 - x0) / Math.cos(r), f = o.f || "Hand", st = o.stretch || 1.12, q = K.fit(c, s, 0, w / st, { f, ls: o.ls || 0 });
    K.at(c, x0, y, r, 1, () => K.text(c, s, q.x * st, 0, { f, size: q.size, fill: o.color || INK, stroke: o.color || INK, lw, stretch: st, ls: o.ls || 0 }));
  }

  function timeline(c) {
    const P = [[600, -320], [1335, -380], [1368, 98], [632, 168]];
    shadow(c, P, -20, 8, 9, 0.34); fill(c, P, "#f9f8fa");
    c.save(); K.poly(c, P); c.clip();
    c.translate(640, 148); c.rotate(-5.2 * RAD);
    line(c, [[0, 0], [160, 0]], 1.4, "#77747a"); line(c, [[160, 0], [160, -420]], 1.4, "#77747a"); line(c, [[0, 0], [-6, -420]], 1.4, "#77747a");
    dots(c, 6, -90, 150, 86, 12, 1.8, "rgba(120,118,126,.45)");
    [["todo", -196], ["outro", -164], ["more glue", -132]].forEach(([s, y]) => { line(c, [[24, y - 14], [36, y - 14], [36, y - 2], [24, y - 2], [24, y - 14]], 1.3, "#77747a"); hand(c, s, 46, y, 19, { stretch: 1.15, lw: 0.5, color: "#666" }); });
    [["V2", -176], ["V1", -128], ["A1", -76], ["A2", -26]].forEach(([s, y]) => hand(c, s, 176, y, 22, { stretch: 1.1, lw: 0.7, color: "#555257" }));
    const clip = (x, y, w, s) => { c.strokeStyle = "#77747a"; c.lineWidth = 1.5; K.rr(c, x, y, w, 40, 3); c.stroke(); hand(c, s, x + 12, y + 26, 18, { stretch: 1.15, lw: 0.5, color: "#666" }); };
    clip(222, -204, 118, "flowers"); clip(400, -204, 100, "desk"); clip(530, -204, 120, "32Bits");
    clip(216, -155, 128, "hands"); clip(352, -155, 134, "editor?"); clip(494, -155, 150, "planet"); clip(650, -155, 100, "GO!");
    dots(c, 496, -152, 146, 34, 9, 1.4, "rgba(120,118,126,.35)");
    c.strokeStyle = "#a3a1a6"; c.lineWidth = 1.3; c.beginPath();
    for (let i = 0; i < 168; i++) { const a = 2 + 10 * Math.abs(Math.sin(i * 0.31) * Math.sin(i * 0.083 + 1)) + K.rand(i, 3) * 5; c.moveTo(222 + i * 3.1, -82 - a); c.lineTo(222 + i * 3.1, -82 + a); }
    for (let i = 0; i < 112; i++) { const a = 1 + 6 * Math.abs(Math.sin(i * 0.4)) + K.rand(i, 5) * 4; c.moveTo(262 + i * 3.1, -32 - a); c.lineTo(262 + i * 3.1, -32 + a); }
    c.stroke();
    line(c, [[222, -56], [742, -56]], 1.2, "#aaa7ad"); line(c, [[222, -8], [742, -8]], 1.2, "#aaa7ad"); line(c, [[0, 14], [742, 14]], 1.6, "#8a878d");
    line(c, [[536, -300], [538, 0]], 2.4, "#c2395f");
    c.restore();
  }
  const dots = (c, x, y, w, h, p, r, color) => {
    c.fillStyle = color; c.beginPath();
    for (let j = 0; j * p * 0.5 < h; j++) for (let i = 0; i * p < w; i++) { const a = x + i * p + (j % 2) * p * 0.5, b = y + j * p * 0.5; c.moveTo(a + r, b); c.arc(a, b, r, 0, 7); }
    c.fill();
  };

  // The storyboard thumbnails: nine 190x110 pencil drawings, built once at 2x.
  let thumbs;
  const SKETCH = (() => {
    const stroke = (c, d, w = 1.6, a = 0.9) => { c.strokeStyle = `rgba(25,24,28,${a})`; c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.stroke(new Path2D(d)); };
    const tone = (c, d, a) => { c.fillStyle = `rgba(30,30,34,${a})`; c.fill(new Path2D(d)); };
    const smudge = (c, x, y, rx, ry, a) => K.at(c, x, y, 0, 1, () => {
      c.scale(rx, ry);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, `rgba(40,40,44,${a})`); g.addColorStop(1, "rgba(40,40,44,0)");
      c.fillStyle = g; c.fillRect(-1, -1, 2, 2);
    });
    const hatch = (c, seed, x, y, w, h, n, len, angle, a, lw = 0.8) => {
      for (let i = 0; i < n; i++) {
        const px = x + K.rand(seed, i) * w, py = y + K.rand(seed, i, 1) * h, t = angle + (K.rand(seed, i, 2) - 0.5) * 0.5, l = len * (0.4 + K.rand(seed, i, 3));
        stroke(c, `M${px} ${py} l${Math.cos(t) * l} ${Math.sin(t) * l}`, lw, a * (0.4 + K.rand(seed, i, 4) * 0.6));
      }
    };
    const frame = (c) => stroke(c, "M2 2 L188 3 L187 108 L3 107 Z", 2.6, 0.95);
    return [
      (c) => {
        tone(c, "M0 0 L190 0 L190 80 L120 90 L60 108 L0 108 Z", 0.2); smudge(c, 115, 10, 100, 65, 0.95); smudge(c, 55, 45, 70, 55, 0.6);
        tone(c, "M108 34 L124 62 L134 58 L122 30 Z M128 26 L148 68 L158 64 L140 22 Z M150 18 L174 74 L184 68 L164 14 Z M172 6 L190 58 L190 16 Z", 0.62);
        hatch(c, 1, -5, 10, 75, 95, 150, 14, -1.1, 0.7);
        hatch(c, 2, 40, 20, 80, 70, 90, 9, 0.7, 0.45);
        hatch(c, 3, 70, 75, 110, 28, 80, 10, -0.3, 0.55);
        stroke(c, "M0 40 Q20 8 42 14 Q74 24 96 52 Q112 70 106 96 M14 104 Q22 74 6 56 M38 106 Q44 86 32 70", 1.6, 0.7);
      },
      (c) => {
        tone(c, "M100 0 L190 0 L190 12 L150 52 L132 42 Z", 0.66); tone(c, "M0 0 L190 0 L190 108 L0 108 Z", 0.16); smudge(c, 150, 12, 75, 55, 0.95); smudge(c, 55, 55, 90, 60, 0.55); smudge(c, 95, 100, 130, 40, 0.55);
        hatch(c, 4, 0, 55, 180, 50, 200, 11, -0.45, 0.45);
        hatch(c, 5, 55, 20, 70, 50, 50, 5, 1.2, 0.75, 2);
        for (let i = 0; i < 16; i++) smudge(c, 45 + K.rand(6, i) * 100, 30 + K.rand(6, i, 1) * 55, 6, 5, 0.55);
      },
      (c) => {
        tone(c, "M66 0 L190 0 L190 74 L158 66 L122 44 L98 14 Z", 0.66); smudge(c, 145, 30, 45, 32, 0.6);
        stroke(c, "M66 45 Q64 40 70 40 L124 46 Q134 52 130 66 Q128 70 122 70 L72 67 Q64 66 65 58 Z", 2.4, 0.6);
        stroke(c, "M72 61 L122 64", 1, 0.45);
        hatch(c, 7, 0, 75, 170, 30, 30, 9, -0.2, 0.18);
      },
      (c) => {
        frame(c);
        tone(c, "M22 24 L60 22 L62 30 L134 30 L152 40 L146 82 L108 78 L104 88 L74 80 L40 76 L36 62 L20 66 Z", 0.4);
        tone(c, "M6 46 L36 44 L38 66 L8 68 Z M142 38 L170 42 L166 62 L140 62 Z", 0.2);
        stroke(c, "M6 46 L36 44 L38 66 L8 68 Z M142 38 L170 42 L166 62 L140 62 Z M22 24 L60 22 M134 30 L152 40 L146 82 L108 78 M40 76 L36 24", 2);
        c.fillStyle = "#d8d8da"; c.beginPath(); c.ellipse(84, 30, 27, 18, 0, 0, 7); c.fill(); c.strokeStyle = "rgba(25,24,28,.7)"; c.lineWidth = 1.5; c.stroke();
        c.fillStyle = "#f3f3f4"; c.fillRect(62, 42, 80, 20); stroke(c, "M62 42 L142 42 L142 62 L62 62 Z", 1.4);
        stroke(c, "M70 48 L90 48 M96 48 L126 49 M76 55 L134 55", 3, 0.75);
        stroke(c, "M64 68 Q58 82 46 90 Q40 98 48 106 M70 70 Q86 92 100 92 Q112 96 108 106 M82 98 L98 82", 2.6);
        hatch(c, 8, 20, 24, 40, 50, 60, 7, 0.9, 0.7); hatch(c, 9, 96, 64, 40, 18, 30, 7, -0.8, 0.7);
      },
      (c) => {
        frame(c); smudge(c, 85, 40, 48, 40, 0.35);
        stroke(c, "M58 44 Q62 30 74 36 Q70 16 84 18 Q92 20 90 36 Q94 16 106 20 Q118 28 106 42 Q116 62 96 70 Q76 76 70 62 Q56 56 58 44 Z", 4, 0.7);
        tone(c, "M82 38 Q94 34 96 44 Q92 54 82 48 Z M66 58 Q74 56 90 66 Q76 70 66 62 Z", 0.85);
        stroke(c, "M72 36 l3 5 M100 32 l2 6", 3.4);
        stroke(c, "M134 12 Q150 10 146 30 Q140 54 128 52 Q122 40 126 26 Q128 14 134 12 Z", 3, 0.5);
        for (const [x, y] of [[46, 17], [46, 89], [139, 90]]) smudge(c, x, y, 5, 5, 0.9);
        smudge(c, 93, 103, 10, 10, 0.6); hatch(c, 10, 60, 72, 60, 20, 14, 6, 1.4, 0.2);
      },
      (c) => {
        frame(c); smudge(c, 165, 78, 38, 28, 0.6); smudge(c, 90, 62, 34, 38, 0.3); smudge(c, 95, 102, 100, 12, 0.6);
        stroke(c, "M0 74 Q34 58 66 54 M0 85 Q36 68 68 62 M122 56 Q160 58 190 70 M118 68 Q156 74 190 86", 3, 0.6);
        stroke(c, "M66 40 L76 30 L86 40 L112 38 L118 34 L122 48 L116 68 L96 72 L98 88 L74 90 L72 66 L62 56 Z", 1.6, 0.45);
        tone(c, "M62 52 Q74 46 90 62 L100 68 L84 72 Q66 68 62 52 Z", 0.45);
        stroke(c, "M4 98 Q95 112 188 92", 3.5, 0.8); tone(c, "M78 96 L100 96 L96 106 L82 106 Z", 0.75);
        hatch(c, 11, 110, 66, 70, 26, 50, 8, 0.4, 0.3);
      },
      (c) => {
        frame(c);
        const g = c.createLinearGradient(42, 22, 146, 76);
        g.addColorStop(0, "#3c3c40"); g.addColorStop(0.5, "#8c8c90"); g.addColorStop(1, "#66666a");
        c.fillStyle = g; c.fillRect(43, 22, 103, 55);
        hatch(c, 12, 43, 22, 95, 50, 120, 7, -0.8, 0.45); hatch(c, 13, 100, 40, 40, 34, 40, 10, 0.8, 0.3);
        stroke(c, "M43 22 L146 22 L146 77 L43 77 Z", 2.4);
        tone(c, "M44 76 L48 58 L58 66 L62 76 Z", 0.75);
        c.fillStyle = "#f6f6f8"; K.poly(c, [[66, 41], [122, 39], [126, 58], [112, 60], [108, 77], [98, 77], [104, 62], [70, 60]]); c.fill();
        c.strokeStyle = "#f6f6f8"; c.lineWidth = 3; c.stroke(new Path2D("M112 52 L148 24"));
        K.text(c, "RIC", 93, 59, { f: "Garamond", w: 800, size: 22, fill: "#2a2a2e", align: "center" });
      },
      (c) => {
        frame(c);
        tone(c, "M10 108 L32 20 L46 26 L34 108 Z M140 108 L164 16 L186 10 L172 70 Z", 0.2);
        hatch(c, 14, 8, 20, 34, 84, 80, 9, -1.3, 0.45); hatch(c, 15, 138, 12, 46, 80, 80, 10, 1.2, 0.35);
        stroke(c, "M60 17 L128 16 L128 86 L60 87 Z", 1.8, 0.6); stroke(c, "M100 4 L142 6 L160 100", 1.4, 0.4);
        for (let i = 0; i < 4; i++) K.at(c, 94, 52, (i * Math.PI) / 2 + 0.25, 1, () => {
          tone(c, "M1 -3 C-4 -22 10 -34 22 -28 C30 -23 30 -14 25 -10 C24 -20 14 -23 10 -15 C8 -9 8 -4 1 -3 Z", i % 2 ? 0.9 : 0.72);
          stroke(c, "M1 -3 C-4 -22 10 -34 22 -28 C30 -23 30 -14 25 -10", 1.4);
        });
      },
      (c) => {
        frame(c); smudge(c, 20, 105, 30, 14, 0.9); smudge(c, 150, 100, 60, 18, 0.45);
        stroke(c, "M42 38 L142 32 L152 42 L151 56 L142 64 L42 73 L34 64 L34 48 Z", 3, 0.75);
        stroke(c, "M49 45 L136 40 L137 57 L50 65 Z", 1.2, 0.5);
        tone(c, "M42 40 L68 38 L72 70 L43 72 Z", 0.4); smudge(c, 58, 56, 15, 18, 0.8);
        for (const [x, y, r] of [[30, 57, 6], [132, 48, 5]]) smudge(c, x, y, r, r, 1);
        stroke(c, "M72 52 L86 51", 3.5, 0.8); stroke(c, "M0 92 Q90 108 190 86", 2.2, 0.6);
      },
    ];
  })();
  const thumbSheet = () => {
    if (thumbs) return thumbs;
    thumbs = K.canvas(1140, 660);
    const c = thumbs.getContext("2d");
    c.scale(2, 2);
    SKETCH.forEach((draw, i) => {
      c.save(); c.translate((i % 3) * 190, Math.floor(i / 3) * 110);
      c.beginPath(); c.rect(0, 0, 190, 110); c.clip();
      c.fillStyle = "#f1f0f2"; c.fillRect(0, 0, 190, 110);
      draw(c);
      grain(c, i);
      c.restore();
    });
    return thumbs;
  };
  const grain = (c, i) => {
    c.fillStyle = "rgba(60,60,66,.16)";
    for (let k = 0; k < 900; k++) c.fillRect(K.rand(i, k, 50) * 190, K.rand(i, k, 51) * 110, 0.9, 0.9);
  };

  const CELLS = [[1488, -80, 1677, -62, 1668, 45, 1480, 27], [1708, -55, 1893, -38, 1885, 70, 1695, 50], [1915, -35, 2100, -15, 2095, 95, 1912, 75], [1475, 50, 1664, 70, 1653, 177, 1463, 157], [1692, 75, 1882, 93, 1870, 200, 1680, 180], [1905, 95, 2095, 115, 2087, 225, 1895, 205], [1461, 181, 1650, 203, 1637, 306, 1452, 288], [1677, 204, 1866, 224, 1855, 332, 1665, 312], [1890, 225, 2080, 245, 2078, 350, 1878, 330]];
  const CAPS = ["1. the hands", "2. flower field", "3. do you need an editor", "4. you found one", "5. halftone flower", "6. planet + phone", "7. \"insanely rich\"", "8. zoom tunnel", "9. let's make it move"];
  function storyboard(c) {
    const P = [[1467, -175], [2140, -118], [2124, 130], [2118, 361], [1960, 362], [1417, 312], [1442, 60]];
    shadow(c, P, -28, 14, 12, 0.36); fill(c, P, "#f8f7f9");
    c.save(); K.poly(c, P); c.clip();
    word(c, "SHOWREEL 2026", 1492, 1768, -112, 4, 1.8); word(c, "storyboard  v4", 1790, 1920, -80, 4, 0.6);
    line(c, [[1490, -98], [1760, -76]], 1.8); 
    CELLS.forEach((q, i) => {
      const p = [[q[0], q[1]], [q[2], q[3]], [q[4], q[5]], [q[6], q[7]]];
      c.save(); c.transform((q[2] - q[0]) / 190, (q[3] - q[1]) / 190, (q[6] - q[0]) / 110, (q[7] - q[1]) / 110, q[0], q[1]);
      c.globalCompositeOperation = "multiply"; c.globalAlpha = 0.62; c.drawImage(thumbSheet(), (i % 3) * 380 + 4, Math.floor(i / 3) * 220 + 4, 372, 212, 0, 0, 190, 110); c.restore();
      box(c, p, 2.4, "#413f43", 0.85);
      word(c, CAPS[i], q[6] + 4, q[6] + 4 + [62, 92, 150, 116, 124, 128, 118, 108, 132][i], q[7] + 17, 5.8, 0.6);
      if (i % 3 < 2) { const y = (q[3] + q[5]) / 2 + 2; line(c, [[q[2] + 7, y], [q[2] + 26, y + 1]], 1.8); line(c, [[q[2] + 20, y - 4], [q[2] + 27, y + 1], [q[2] + 19, y + 5]], 1.8); }
    });
    c.strokeStyle = "#e05580"; c.lineWidth = 3; c.beginPath(); c.moveTo(1890, 218); c.bezierCurveTo(1990, 218, 2060, 222, 2108, 240); c.bezierCurveTo(2116, 280, 2112, 330, 2085, 356); c.bezierCurveTo(1990, 352, 1910, 345, 1874, 322); c.bezierCurveTo(1868, 280, 1876, 230, 1892, 216); c.stroke();
    c.restore();
  }

  function graph(c, n) {
    const P = [[1493, 490], [2016, 540], [1972, 890], [1478, 853]];
    shadow(c, P, -4, 5, 5, 0.14); fill(c, P, "#f6f6f4");
    c.save(); K.poly(c, P); c.clip(); c.save(); c.translate(1493, 490); c.rotate(5 * RAD);
    for (const [k, w, a] of [[1, 0.9, 0.35], [7, 1.3, 0.5]]) { c.strokeStyle = `rgba(150,170,158,${a})`; c.lineWidth = w; c.beginPath(); for (let i = 0; i < 40; i += k) { c.moveTo(i * 14.6 + 6, -60); c.lineTo(i * 14.6 + 6, 420); c.moveTo(-60, i * 14.6 - 20); c.lineTo(560, i * 14.6 - 20); } c.stroke(); }
    c.restore();
    ink(c, "graph");
    line(c, [[1553, 562], [1533, 798]], 3); line(c, [[1533, 798], [1940, 831]], 3); line(c, [[1543, 576], [1553, 560], [1559, 578]], 3); line(c, [[1928, 822], [1941, 831], [1926, 836]], 3);
    K.at(c, 1530, 695, -86 * RAD, 1, () => hand(c, "speed", 0, 0, 30, { stretch: 1.1, lw: 0.9 })); hand(c, "time", 1894, 852, 20, { rot: 4, lw: 0.7 });
    ink(c, "go", "#2c3b9a"); ink(c, "prepare", "#4a538e"); word(c, "settle", 1862, 1920, 598, 3, 0.9, { color: "#3a4384" });
    c.save(); c.beginPath(); c.rect(1500, 500, K.track([[287, 90], [288, 150], [289, 290], [290, 312], [291, 385], [292, 500]], n), 400); c.clip(); line(c, curve([1582, 783], [1720, 790], [1700, 610], [1905, 630]), 7, "#d9285f"); c.restore();
    for (const [x, y] of n < 291 ? [[1577, 781]] : [[1577, 781], [1905, 631]]) K.at(c, x, y, 50 * RAD, 1, () => { c.fillStyle = "#e8829c"; c.fillRect(-11, -11, 22, 22); c.strokeStyle = "#d02058"; c.lineWidth = 3; c.strokeRect(-11, -11, 22, 22); });
    ink(c, "two");
    c.restore();
  }

  function workflow(c) {
    const P = [[482, 1030], [1082, 987], [1112, 1412], [537, 1462]];
    shadow(c, P, -10, 8, 8, 0.25); fill(c, P, "#d2f2df");
    ink(c, "workflow"); line(c, curve([680, 1082], [760, 1086], [800, 1066], [900, 1067]), 2.4);
    const cell = (x, y, label, icon) => K.at(c, x, y, -3.6 * RAD, 1, () => {
      c.strokeStyle = "#3a4a42"; c.lineWidth = 3; K.rr(c, -57, -48, 114, 96, 10); c.stroke(); c.lineWidth = 2.2; c.lineCap = c.lineJoin = "round"; c.beginPath(); icon(c); c.stroke();
      hand(c, label, 0, 72, 24, { align: "center", lw: 0.8, stretch: 1.15, color: "#3a4a42" });
    });
    const arrow = (x0, y0, x1, y1) => { line(c, [[x0, y0], [x1, y1]], 2, "#3a4a42"); line(c, [[x1 - 7, y1 - 5], [x1, y1], [x1 - 7, y1 + 5]], 2, "#3a4a42"); };
    cell(574, 1163, "idea", (c) => { c.arc(0, -12, 18, 2.2, 0.94); c.lineTo(8, 16); c.lineTo(-8, 16); c.closePath(); for (let i = 0; i < 5; i++) { const a = Math.PI + i * Math.PI / 4; c.moveTo(Math.cos(a) * 25, -12 + Math.sin(a) * 25); c.lineTo(Math.cos(a) * 33, -12 + Math.sin(a) * 33); } });
    cell(715, 1151, "storyboard", (c) => { c.moveTo(-28, -6); c.quadraticCurveTo(0, -36, 28, -6); c.quadraticCurveTo(0, 24, -28, -6); c.moveTo(9, -6); c.arc(0, -6, 9, 0, 7); });
    cell(860, 1141, "animate", (c) => { c.moveTo(-28, -34); c.lineTo(-28, 14); c.lineTo(30, 14); c.moveTo(-20, 13); c.bezierCurveTo(12, 13, -4, -30, 30, -30); });
    cell(1005, 1127, "go 3D", (c) => { c.moveTo(0, -26); c.lineTo(20, -15); c.lineTo(20, 8); c.lineTo(0, 19); c.lineTo(-20, 8); c.lineTo(-20, -15); c.closePath(); c.moveTo(-20, -15); c.lineTo(0, -4); c.lineTo(20, -15); c.moveTo(0, -4); c.lineTo(0, 19); });
    arrow(633, 1157, 653, 1156); arrow(776, 1145, 797, 1144); arrow(920, 1134, 942, 1132);
    line(c, [[1064, 1206], [616, 1238], [616, 1256]], 2.2, "#3a4a42"); line(c, [[1056, 1200], [1064, 1206]], 2.2, "#3a4a42");
    cell(620, 1308, "sound", (c) => { for (let i = -7; i <= 7; i++) { const h = 4 + K.rand(i + 9, 2) * 12; c.moveTo(i * 4, -h - 4); c.lineTo(i * 4, h - 4); } });
    cell(805, 1294, "edit", (c) => { c.rect(-28, -22, 56, 38); c.moveTo(-28, -10); c.lineTo(28, -10); });
    cell(984, 1280, "render", (c) => { c.rect(-34, -28, 68, 50); c.moveTo(-9, -14); c.lineTo(11, -3); c.lineTo(-9, 8); c.closePath(); });
    arrow(681, 1304, 742, 1299); arrow(867, 1289, 918, 1284);
    c.beginPath(); c.ellipse(984, 1284, 76, 72, 0, 0, 7); c.strokeStyle = "#c0506a"; c.lineWidth = 2.4; c.stroke();
    word(c, "coffee, cigarette, coffee, repeat", 690, 1000, 1412, -4, 0.9, { color: "#3a4a42" });
  }

  function sticky(c, q, top, bottom, draw) {
    shadow(c, q, -14, 12, 6, 0.32); shadow(c, [q[0], q[3], [q[3][0] - 34, q[3][1] + 4]], -6, 3, 5, 0.3);
    const g = c.createLinearGradient(...q[0], ...q[3]); g.addColorStop(0, top); g.addColorStop(1, bottom); fill(c, q, g); draw(c);
  }
  const green = (c) => sticky(c, [[1231, 288], [1405, 306], [1391, 471], [1216, 453]], "#a9f24d", "#b4fa5c", () => {
    c.fillStyle = "rgba(60,120,20,.35)"; K.poly(c, [[1386, 304], [1405, 306], [1404, 318]]); c.fill();
    ink(c, "ctrl");
    for (const [i, y] of [[0, 402], [1, 412], [2, 421]]) line(c, curve([1246, y], [1290, y + 9], [1310, y + 8], [1367, y + 8]), 2.2);
  });
  const orange = (c) => sticky(c, [[517, 591], [690, 613], [667, 783], [490, 762]], "#f79a4d", "#f7a259", () => {
    c.save(); K.poly(c, [[517, 591], [690, 613], [667, 783], [490, 762]]); c.clip();
    for (let j = 0; j < 9; j++) for (let i = 0; i < 24; i++) { c.fillStyle = `rgba(214,110,40,${0.06 + j * 0.045})`; c.beginPath(); c.arc(492 + i * 9 + (j % 2) * 4.5, 708 + j * 9 + i * 1.1, 3.6, 0, 7); c.fill(); }
    c.restore();
    ink(c, "call"); ink(c, "bits");
    c.beginPath(); for (let i = 0; i < 11; i++) { const a = -Math.PI / 2 + 0.05 + i * Math.PI / 5, r = i % 2 ? 7 : 16; c.lineTo(654 + Math.cos(a) * r, 646 + Math.sin(a) * r); } c.closePath(); c.strokeStyle = INK; c.lineWidth = 1.8; c.stroke();
  });

  // Pencil from eraser end (x0, y0) to tip (x1, y1); w is the barrel width.
  function pencil(c, x0, y0, x1, y1, w, [base, light, dark], sh = [14, 14, 5, 0.38]) {
    const len = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0), h = w / 2;
    const body = (dx, dy, t = 0) => { c.beginPath(); c.moveTo(x0 + dx, y0 + dy); c.lineTo(x1 + dx, y1 + dy); };
    c.save(); c.filter = `blur(${sh[2] * c.zoom}px)`; c.strokeStyle = `rgba(46,40,58,${sh[3]})`; c.lineWidth = w; body(-sh[0], sh[1]); c.stroke(); c.restore();
    c.save(); c.translate(x0, y0); c.rotate(a);
    const flip = Math.cos(a) < 0 ? -1 : 1;
    const g = c.createLinearGradient(0, -h * flip, 0, h * flip); g.addColorStop(0, light); g.addColorStop(0.32, light); g.addColorStop(0.36, base); g.addColorStop(0.7, base); g.addColorStop(0.74, dark); g.addColorStop(1, dark);
    const tip = w * 2.05, fer = w * 1.05, er = w * 0.95;
    c.fillStyle = "#f07fa6"; K.rr(c, 0, -h * 0.95, er + 4, w * 0.95, [h * 0.7, 0, 0, h * 0.7]); c.fill();
    const m = c.createLinearGradient(0, -h * flip, 0, h * flip); m.addColorStop(0, "#d9d7e2"); m.addColorStop(0.35, "#f4f2fa"); m.addColorStop(0.6, "#9d9aa8"); m.addColorStop(1, "#77747f");
    c.fillStyle = m; c.fillRect(er, -h, fer, w); c.strokeStyle = "rgba(70,66,80,.5)"; c.lineWidth = 1; c.beginPath(); for (const k of [0.3, 0.5, 0.8]) { c.moveTo(er + fer * k, -h); c.lineTo(er + fer * k, h); } c.stroke();
    c.fillStyle = g; c.fillRect(er + fer, -h, len - er - fer - tip, w);
    const e = len - tip, wood = c.createLinearGradient(0, -h * flip, 0, h * flip); wood.addColorStop(0, "#f3d3a0"); wood.addColorStop(0.6, "#e3b982"); wood.addColorStop(1, "#bf9560");
    c.fillStyle = wood; c.beginPath(); c.moveTo(e, -h); c.quadraticCurveTo(e - 3, -h * 0.6, e + 1, -h * 0.33); c.quadraticCurveTo(e - 4, 0, e + 1, h * 0.33); c.quadraticCurveTo(e - 3, h * 0.6, e, h); c.lineTo(len, 0); c.closePath(); c.fill();
    c.fillStyle = "#35323a"; c.beginPath(); c.moveTo(len - tip * 0.27, -h * 0.27); c.lineTo(len, 0); c.lineTo(len - tip * 0.27, h * 0.27); c.closePath(); c.fill();
    c.restore();
  }
  const COL = { pink: ["#c81c69", "#dd2f7d", "#a01553"], orange: ["#ea6a35", "#f58a55", "#c24f22"], yellow: ["#f0b821", "#fbd04a", "#c98f10"], green: ["#1f9d68", "#35b47c", "#147a4e"] };

  function clip(c, x0, y0, x1, y1, w, color, lw) {
    const len = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0);
    const path = () => { c.beginPath(); const r = w / 2; c.moveTo(len * 0.22, r * 0.55); c.lineTo(len - r, r * 0.55); c.arc(len - r, 0, r * 0.55, Math.PI / 2, -Math.PI / 2, true); c.lineTo(r, -r * 0.55 - 1); c.arc(r, r * 0.22, r * 0.8, -Math.PI / 2, Math.PI / 2, true); c.lineTo(len - r * 0.4, r); c.arc(len - r * 0.4, 0, r, Math.PI / 2, -Math.PI / 2, true); c.lineTo(len * 0.3, -r); };
    c.save(); c.translate(x0 - 7, y0 + 7); c.rotate(a); c.strokeStyle = "rgba(60,54,74,.4)"; c.lineWidth = lw; path(); c.stroke(); c.restore();
    c.save(); c.translate(x0, y0); c.rotate(a); c.strokeStyle = color; c.lineWidth = lw; c.lineCap = "round"; path(); c.stroke(); c.strokeStyle = "rgba(255,255,255,.4)"; c.lineWidth = lw * 0.3; path(); c.stroke(); c.restore();
  }
  function shaving(c, x, y, r, a0, a1, rim) {
    c.save(); c.translate(x - 12, y + 14); c.fillStyle = "rgba(60,54,74,.35)"; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r, a0, a1); c.fill(); c.restore();
    c.save(); c.translate(x, y); c.beginPath(); c.moveTo(0, 0);
    const N = 16; for (let i = 0; i <= N; i++) { const a = K.lerp(a0, a1, i / N), q = r * (i % 2 ? 0.92 : 1.05); c.lineTo(Math.cos(a) * q, Math.sin(a) * q); }
    c.closePath(); c.fillStyle = "#e9c493"; c.fill(); c.strokeStyle = rim; c.lineWidth = 3; c.stroke();
    c.strokeStyle = "rgba(160,110,60,.5)"; c.lineWidth = 1.2; c.beginPath(); for (let i = 1; i < N; i += 2) { const a = K.lerp(a0, a1, i / N); c.moveTo(Math.cos(a) * r * 0.25, Math.sin(a) * r * 0.25); c.lineTo(Math.cos(a) * r * 0.85, Math.sin(a) * r * 0.85); } c.stroke();
    c.restore();
  }

  function cup(c, body = 1) {
    if (body > 0) { c.save(); c.globalAlpha *= body; c.filter = `blur(${8 * c.zoom}px)`; c.fillStyle = "rgba(56,50,68,.45)"; c.beginPath(); c.ellipse(395, 190, 130, 92, 0.5, 0, 7); c.fill(); c.filter = "none";
    const g = c.createLinearGradient(330, 60, 545, 260); g.addColorStop(0, "#dcdae0"); g.addColorStop(0.6, "#e9e8ec"); g.addColorStop(1, "#c9ccd0");
    c.fillStyle = g; c.beginPath(); c.ellipse(450, 158, 106, 104, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(424, 142, 110, 111, 0, 0, 7); c.fill(); c.restore(); }
    c.fillStyle = "#222026"; c.beginPath(); c.arc(421, 137, 103, 0, 7); c.fill();
    const g2 = c.createRadialGradient(440, 100, 10, 421, 137, 103); g2.addColorStop(0, "rgba(70,66,78,.7)"); g2.addColorStop(1, "rgba(20,18,24,0)"); c.fillStyle = g2; c.beginPath(); c.arc(421, 137, 102, 0, 7); c.fill();
    const stub = (x0, y0, x1, y1, w, col) => {
      const len = Math.hypot(x1 - x0, y1 - y0), h = w / 2; c.save(); c.translate(x0, y0); c.rotate(Math.atan2(y1 - y0, x1 - x0));
      const q = c.createLinearGradient(0, -h, 0, h); q.addColorStop(0, col[1]); q.addColorStop(0.45, col[0]); q.addColorStop(1, col[2]); c.fillStyle = q; c.beginPath(); c.moveTo(0, -h * 0.55); c.lineTo(len - w * 1.9, -h); c.lineTo(len - w * 1.9, h); c.lineTo(0, h * 0.55); c.fill();
      c.fillStyle = "#e6c190"; c.beginPath(); c.moveTo(len - w * 1.9, -h); c.lineTo(len, 0); c.lineTo(len - w * 1.9, h); c.fill(); c.fillStyle = "#34313a"; c.beginPath(); c.moveTo(len - w * 0.5, -h * 0.27); c.lineTo(len, 0); c.lineTo(len - w * 0.5, h * 0.27); c.fill(); c.restore();
    };
    stub(434, 150, 404, -32, 27, COL.orange); stub(440, 150, 255, 74, 27, COL.pink); stub(438, 158, 362, 68, 25, ["#c9c7ce", "#e6e4ea", "#a3a1aa"]); stub(436, 158, 314, 178, 26, COL.green); stub(440, 158, 503, 178, 26, ["#5a45b8", "#7360cf", "#43339a"]); stub(440, 168, 402, 276, 28, COL.yellow);
    c.fillStyle = "#e0bb8a"; c.beginPath(); c.arc(455, 96, 13, 0, 7); c.fill(); c.fillStyle = "#4a4650"; c.beginPath(); c.arc(455, 96, 3, 0, 7); c.fill();
  }
  function smalls(c) {
    c.save(); c.filter = `blur(${5 * c.zoom}px)`; c.fillStyle = "rgba(56,50,68,.35)"; K.poly(c, [[45, 262], [205, 205], [225, 262], [70, 322]]); c.fill(); K.poly(c, [[140, 40], [250, 40], [250, 90], [150, 80]]); c.fill(); c.restore();
    fill(c, [[148, 218], [208, 200], [220, 204], [232, 252], [228, 262], [170, 284]], "#d8d6da"); fill(c, [[57, 254], [148, 218], [170, 284], [84, 314], [77, 308]], "#5b42bd"); fill(c, [[57, 254], [148, 218], [151, 226], [60, 262]], "#6d55cd");
    fill(c, [[152, 30], [203, 9], [264, 38], [258, 64], [212, 77], [158, 54]], "#8f929b"); fill(c, [[203, 9], [264, 38], [214, 52], [158, 34]], "#a9acb5"); c.fillStyle = "#3b3d45"; c.beginPath(); c.arc(220, 36, 7, 0, 7); c.fill();
    shaving(c, 140, 84, 29, -0.6, 4.3, "#d2446a"); shaving(c, 184, 118, 27, 0.2, 3.6, "#d2446a"); shaving(c, 270, 108, 29, -0.4, 5.6, "#d2446a");
    const spots = [[-140, -52, 11, "#c04f7c"], [-40, -42, 9, "#c04f7c"], [384, -60, 7, "#e0457a"], [250, -48, 6, "#cfd84c"], [120, 187, 6, "#b4d234"], [248, 185, 5, "#5a45b8"], [-5, 291, 6, "#c5304f"], [68, 860, 4, "#e0457a"], [756, 904, 4, "#1f8f73"], [1596, 918, 4, "#2b7a62"], [1353, 1037, 7, "#ee6a2a"], [-160, 940, 6, "#55525c"], [1190, 550, 3, "#ee6a2a"]];
    for (const [x, y, r, k] of spots) { c.fillStyle = "rgba(60,54,74,.35)"; c.beginPath(); c.arc(x - 11, y + 5, r, 0, 7); c.fill(); c.fillStyle = k; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  }
  const matSpots = (c) => { for (const [x, y, r, k] of [[533, 470, 6.5, "#f0642a"], [508, 283, 4, "#17734f"], [1407, 648, 4, "#ee5a2a"], [1406, 861, 4, "#c9352f"]]) { c.fillStyle = "rgba(20,70,50,.5)"; c.beginPath(); c.arc(x - 19, y + 4, r, 0, 7); c.fill(); c.fillStyle = k; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } };
  function tape(c) {
    c.save(); c.filter = `blur(${7 * c.zoom}px)`; c.fillStyle = "rgba(56,50,68,.42)"; c.beginPath(); c.ellipse(1995, 450, 72, 52, 0.2, 0, 7); c.fill(); c.restore();
    c.lineWidth = 27; c.strokeStyle = "#c01f63"; c.beginPath(); c.arc(2050, 436, 51, 0, 7); c.stroke(); c.strokeStyle = "#f0398a"; c.beginPath(); c.arc(2056, 430, 51, 0, 7); c.stroke(); c.lineWidth = 3; c.strokeStyle = "rgba(255,190,220,.6)"; c.beginPath(); c.arc(2056, 430, 58, 3.4, 5.6); c.stroke();
  }
  function ruler(c) {
    const P = [[2205, 220], [2278, 228], [2208, 1005], [2140, 992]];
    shadow(c, P, -12, 8, 7, 0.3); const g = c.createLinearGradient(2205, 0, 2278, 8); g.addColorStop(0, "#a5a3ab"); g.addColorStop(0.5, "#c6c4cb"); g.addColorStop(1, "#aeacb4"); fill(c, P, g);
    c.strokeStyle = "rgba(50,46,58,.8)"; c.lineWidth = 2; c.beginPath(); for (let i = 0; i < 96; i++) { const t = (i + 0.5) / 96, l = i % 10 ? (i % 5 ? 0.28 : 0.4) : 0.55, a = [K.lerp(2205, 2140, t), K.lerp(220, 992, t)], b = [K.lerp(2278, 2208, t), K.lerp(228, 1005, t)]; c.moveTo(...a); c.lineTo(K.lerp(a[0], b[0], l), K.lerp(a[1], b[1], l)); } c.stroke();
  }
  function scissors(c) {
    const blades = [[[1262, 985], [1455, 726], [1452, 742], [1318, 960]], [[1250, 990], [1310, 962], [1520, 778], [1500, 800], [1300, 1000]]];
    for (const b of blades) shadow(c, b, -22, 16, 6, 0.4);
    fill(c, blades[0], "#a3a4ad"); fill(c, blades[1], "#8d8e98"); line(c, [[1318, 960], [1452, 740]], 1.5, "#d6d7de"); line(c, [[1300, 1000], [1508, 792]], 1.5, "#c4c5cd");
    c.fillStyle = "#b9bac2"; c.beginPath(); c.arc(1308, 963, 10, 0, 7); c.fill(); c.strokeStyle = "#6f707a"; c.lineWidth = 1.5; c.stroke();
    const loops = [(c) => { c.moveTo(1262, 1000); c.bezierCurveTo(1190, 960, 1100, 985, 1080, 1030); c.bezierCurveTo(1062, 1075, 1095, 1090, 1130, 1086); c.bezierCurveTo(1200, 1075, 1225, 1020, 1285, 995); }, (c) => { c.moveTo(1285, 1000); c.bezierCurveTo(1262, 1060, 1215, 1110, 1222, 1150); c.bezierCurveTo(1230, 1215, 1285, 1218, 1308, 1175); c.bezierCurveTo(1330, 1110, 1330, 1060, 1290, 1005); }];
    c.lineCap = "round";
    for (const l of loops) { c.save(); c.translate(-30, 14); c.filter = `blur(${4 * c.zoom}px)`; c.strokeStyle = "rgba(60,54,74,.38)"; c.lineWidth = 30; c.beginPath(); l(c); c.stroke(); c.restore(); }
    for (const l of loops) {
      c.strokeStyle = "#c81466"; c.lineWidth = 27; c.beginPath(); l(c); c.stroke(); c.save(); c.translate(1.5, -2); c.strokeStyle = "#f0288a"; c.lineWidth = 21; c.beginPath(); l(c); c.stroke(); c.restore();
      c.strokeStyle = "#fff"; c.lineWidth = 9; for (const k of [0, 1]) { c.save(); c.translate(k ? 4 : -4, k ? 6 : -6); c.setLineDash([0, 44]); c.lineDashOffset = k * 22; c.beginPath(); l(c); c.stroke(); c.restore(); }
    }
  }
  function plant(c) {
    const leaf = (x0, y0, x1, y1, w, a, b) => { const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy), nx = -dy / l * w, ny = dx / l * w, g = c.createLinearGradient(x0 - nx, y0 - ny, x0 + nx, y0 + ny); g.addColorStop(0, a); g.addColorStop(0.5, a); g.addColorStop(0.52, b); g.addColorStop(1, b); c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(x0 + dx * 0.45 + nx, y0 + dy * 0.45 + ny, x1, y1); c.quadraticCurveTo(x0 + dx * 0.45 - nx, y0 + dy * 0.45 - ny, x0, y0); c.fillStyle = g; c.fill(); };
    c.save(); c.filter = `blur(${20 * c.zoom}px)`; c.globalAlpha = 0.4; c.fillStyle = "#3a3646"; K.poly(c, [[1960, -180], [2300, -40], [2230, 60], [2090, 50], [2010, 40], [1940, -60]]); c.fill(); c.restore();
    [[2240, -230, 1870, -260, 90, "#2b7a4c", "#46a86a"], [2240, -240, 1965, -118, 85, "#23683f", "#3b965c"], [2250, -240, 2230, 8, 80, "#1f6a3b", "#2f8a50"], [2240, -240, 2095, -55, 95, "#2f8d52", "#4db873"], [2270, -240, 2325, 6, 80, "#2a8a4e", "#48b36c"], [2280, -240, 2425, -115, 85, "#35915a", "#4fbb76"], [2270, -250, 2480, -230, 80, "#2f8450", "#43a566"]].forEach((l) => leaf(...l));
  }
  function farPapers(c) {
    const P = [[1545, 1390], [1660, 1310], [2130, 1240], [2180, 1500], [1560, 1720]]; shadow(c, P, -12, 8, 10, 0.25); fill(c, P, "#f2f1f3");
    word(c, "SHOWREEL 2026", 1570, 1840, 1375, -10, 2.4); for (const [x, y] of [[1570, 1400], [1790, 1370]]) K.at(c, x, y, -9 * RAD, 1, () => { c.globalAlpha = 0.7; c.drawImage(thumbSheet(), 0, 0, 380, 220, 0, 0, 200, 116); c.globalAlpha = 1; c.strokeStyle = "#555"; c.lineWidth = 2; c.strokeRect(0, 0, 200, 116); });
    const Q = [[2300, 760], [2900, 620], [3000, 1300], [2440, 1420]]; shadow(c, Q, -12, 8, 10, 0.25); fill(c, Q, "#efeef0");
    K.at(c, 2330, 800, -12 * RAD, 1, () => { for (let j = 0; j < 5; j++) for (let i = 0; i < 3; i++) { c.globalAlpha = 0.6; c.strokeStyle = "#777"; c.lineWidth = 2; c.strokeRect(i * 170, j * 110, 150, 84); c.drawImage(thumbSheet(), (i % 3) * 380, (j % 3) * 220, 380, 220, i * 170, j * 110, 150, 84); } c.globalAlpha = 1; });
    c.fillStyle = "#e9e7e9"; c.beginPath(); c.arc(-420, 1290, 120, 0, 7); c.fill(); c.fillStyle = "#c9c6cc"; c.beginPath(); c.arc(-425, 1285, 95, 0, 7); c.fill();
  }

  // Cover space: origin at the top-left corner of the cover, 404 x 563.
  const COVER = [728, 267, -5.35];
  const coverFace = (c, light = "#fbee92", dark = "#fff8a2") => {
    const g = c.createLinearGradient(0, 0, 60, 563); g.addColorStop(0, light); g.addColorStop(1, dark); K.rr(c, 0, 0, 404, 563, 5); c.fillStyle = g; c.fill();
    const q = K.fit(c, "32Bits", 47, 363, { f: "Inter Text", w: 800, ls: -0.045 }); K.text(c, "32Bits", q.x, 106, { f: "Inter Text", w: 800, ls: -0.045, size: q.size, fill: "#38302f" });
    c.save(); c.rotate(-COVER[2] * RAD); c.translate(-COVER[0], -COVER[1]); ink(c, "cover", "#dd2f63"); c.restore();
    c.save(); K.rr(c, 28, 178, 350, 351, 20); c.clip(); c.drawImage(portrait, 26, 175, 354, 356); c.restore();
  };
  function spiral(c, h = 563, n = 18) {
    for (let i = 0; i < n; i++) { const y = 28 + i * (h - 50) / (n - 1); for (const d of [-3.5, 3.5]) { c.strokeStyle = "rgba(70,68,80,.75)"; c.lineWidth = 4; c.lineCap = "round"; c.beginPath(); c.moveTo(8, y + d); c.quadraticCurveTo(-16, y - 7 + d, -34, y + d); c.stroke(); c.strokeStyle = "#ececf2"; c.lineWidth = 2.6; c.beginPath(); c.moveTo(6, y + d - 1); c.quadraticCurveTo(-16, y - 8 + d, -33, y + d - 1); c.stroke(); } }
  }
  function closedBook(c, lift = 0) {
    c.save(); c.translate(COVER[0], COVER[1]); c.rotate(COVER[2] * RAD);
    c.save(); c.filter = `blur(${7 * c.zoom}px)`; c.fillStyle = "rgba(20,46,42,.6)"; K.rr(c, -66 - 62 * lift, 4 + 10 * lift, 450, 580 + 26 * lift, 6); c.fill(); c.restore();
    K.rr(c, 6, 4, 402, 563, 5); c.fillStyle = "#c9b25a"; c.fill(); coverFace(c);
    c.strokeStyle = "rgba(255,252,200,.8)"; c.lineWidth = 3; c.strokeRect(2, 2, 400, 559); const e = c.createLinearGradient(0, 545, 0, 563); e.addColorStop(0, "rgba(200,170,70,0)"); e.addColorStop(1, "rgba(190,160,70,.7)"); c.fillStyle = e; c.fillRect(0, 545, 404, 18);
    spiral(c); c.restore();
  }

  // Moving pencils in desk space: eraser end by frame, plus the constant eraser-to-tip vector.
  const MOVE = {
    orange: { w: 30, v: [148, -368], k: [[277, [470, 470]], [278, [425, 466]], [279, [310, 474]], [280, [239, 463]], [281, [179, 430]], [282, [132, 412]], [283, [79, 388]], [284, [50, 377]], [285, [12, 362]], [286, [-5, 346]], [287, [-24, 336]], [288, [-43, 328]], [289, [-63, 324]], [290, [-74, 320]], [292, [-90, 312]], [296, [-98, 310]]] },
    green: { w: 26, v: [430, 29], k: [[279, [760, -125]], [280, [790, -50]], [281, [786, 21]], [282, [784, 52]], [283, [784, 97]], [284, [783, 117]], [285, [782, 151]], [286, [782, 158]], [287, [782, 174]], [289, [782, 183]], [296, [782, 186]]] },
    yellow: { w: 28, v: [388, -188], k: [[279, [1090, 12]], [280, [1118, 88]], [281, [1148, 168]], [282, [1194, 224]], [283, [1230, 280]], [284, [1244, 322]], [285, [1255, 372]], [286, [1281, 400]], [287, [1303, 428]], [288, [1316, 452]], [289, [1329, 472]], [290, [1334, 486]], [292, [1348, 510]], [296, [1350, 530]]] },
    pink: { w: 28, v: [-405, 85], k: [[280, [1964, 688]], [286, [1964, 688]], [287, [1996, 694]], [288, [2056, 712]], [289, [2175, 608]], [290, [2205, 562]], [291, [2290, 548]], [292, [2312, 546]], [294, [2330, 560]]] },
  };

  const unview = ([k, r, x, y], [px, py]) => { const a = -r * RAD, dx = (px - x) / k, dy = (py - y) / k; return [960 + Math.cos(a) * dx - Math.sin(a) * dy, 540 + Math.sin(a) * dx + Math.cos(a) * dy]; };
  // From frame 305 the wind and the lens push the loose things apart: desk anchor, then [frame, screen x, y, extra rotation, scale].
  const DRIFT = {
    story: [[1417, 312], [309, 1570, 262, 1, 0.82], [313, 1764, 163, 3.3, 0.74], [322, 1773, 168, 5.6, 0.72], [338, 1591, 131, 12, 0.72]],
    graph: [[1493, 490], [308, 1665, 493, 3, 0.9], [322, 1880, 567, 8, 0.75], [338, 1651, 448, 7, 0.73]],
    mat: [[1546, 213], [306, 1596, 235, 0, 0.99], [308, 1625, 185, 1, 0.92], [311, 1663, 170, 2, 0.88], [313, 1712, 150, 3, 0.84], [322, 1755, 170, 3.3, 0.83], [338, 1580, 147, 3, 0.86]],
    cup: [[421, 137], [309, 175, 40, 0, 0.9], [313, 65, -10, 0, 0.84], [322, 66, 6, 0, 0.84], [338, 285, -6, 0, 0.84]],
    left: [[298, 397], [338, 111, 252, 3, 0.865]],
    yellow: [[1350, 530], [308, 1496, 554, -4, 0.95], [309, 1549, 560, -6, 0.92], [310, 1568, 570, -10, 0.9], [311, 1619, 580, -14, 0.88], [312, 1641, 558, -15, 0.86], [313, 1697, 565, -19, 0.84], [314, 1710, 565, -20, 0.82], [316, 1755, 560, -21, 0.81], [322, 1750, 573, -23, 0.8], [338, 1549, 458, -22, 0.8]],
    green: [[1212, 215], [309, 1290, 165, 3, 0.92], [313, 1296, 47, 9, 0.84], [322, 1344, 49, 17, 0.8], [338, 1238, 36, 19, 0.8]],
  };
  const DRIFTK = Object.fromEntries(Object.entries(DRIFT).map(([k, [a, ...q]]) => [k, [[305, [0, 0, 0, 1]], ...q.map(([n, x, y, r, s]) => { const d = unview(CAM[n], [x, y]); return [n, [d[0] - a[0], d[1] - a[1], r, s]]; })]]));
  const drift = (c, n, k, fn) => { if (n <= 305) return fn(); const [ax, ay] = DRIFT[k][0], [dx, dy, r, s] = K.track(DRIFTK[k], n); c.save(); c.translate(ax + dx, ay + dy); c.rotate(r * RAD); c.scale(s, s); c.translate(-ax, -ay); fn(); c.restore(); };
  function desk(c, n, o = {}) {
    c.fillStyle = "#f9f8f7"; c.fillRect(-1200, -900, 4800, 3600);
    farPapers(c); ruler(c); drift(c, n, "graph", () => graph(c, n)); drift(c, n, "mat", () => { mat(c); matSpots(c); }); drift(c, n, "story", () => storyboard(c)); timeline(c); workflow(c); drift(c, n, "left", () => { shadow(c, [[380, 270], [424, 262], [446, 600], [392, 640]], 14, 10, 14, 0.42); leftPaper(c, true); });
    clip(c, 628, 206, 736, 192, 26, "#1c8f5c", 5); clip(c, 486, 938, 532, 846, 30, "#6a57cf", 6); clip(c, 541, 938, 628, 894, 30, "#d4245f", 6); clip(c, 1842, 408, 1908, 330, 32, "#ee6a45", 7);
    shaving(c, 1745, 432, 30, -1.8, 2.6, "#d2446a"); green(c); orange(c); tape(c); scissors(c);
    const P = (k) => {
      const m = MOVE[k], [x, y] = K.track(m.k, n), [px, py] = K.track(m.k, n - 1), sp = Math.min(7, Math.hypot(x - px, y - py) * 0.09);
      if (sp > 0.8) { c.save(); c.filter = `blur(${sp * c.zoom}px)`; const g = K.layer("pencil"); g.zoom = c.zoom; g.setTransform(c.getTransform()); pencil(g, x, y, x + m.v[0], y + m.v[1], m.w, COL[k]); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(g.canvas, 0, 0); c.restore(); }
      else pencil(c, x, y, x + m.v[0], y + m.v[1], m.w, COL[k]);
    };
    P("orange"); drift(c, n, "left", () => smalls(c));
    pencil(c, 28, 966, 440, 848, 27, COL.pink, [10, 14, 6, 0.4]); drift(c, n, "green", () => P("green")); P("pink"); if (o.book !== false) closedBook(c, K.track([[296, 0], [303, 1]], n)); drift(c, n, "yellow", () => P("yellow"));
  }
  Object.assign(K, { deskWorld: desk });

  // Window light: soft-edged shadow shapes in desk space, broken into halftone dots where light and shadow meet.
  const SHADE = [
    [[-1400, -900], [40, -900], [50, -20], [90, 110], [300, 140], [560, 230], [440, 268], [60, 335], [-1400, 372]],
    [[-1400, 905], [-100, 925], [100, 885], [350, 818], [620, 830], [715, 960], [745, 1440], [60, 1700], [50, 1330], [-60, 1270], [-1400, 1240]],
    [[1440, 890], [1600, 830], [1900, 800], [2400, 720], [3600, 560], [3600, 2600], [-1400, 2600], [-1400, 1680], [600, 1480], [1300, 1440], [1480, 1300], [1470, 1000]],
    [[1370, -900], [1410, -110], [1700, -75], [2050, -10], [2200, 40], [2500, -60], [3200, -300], [3200, -900]],
  ];
  const LIGHT = `uniform sampler2D m;uniform mat3 inv;uniform float amp;uniform float pitch;uniform vec3 col;
void main(){float v=texture(m,uv).a;vec2 w=(inv*vec3(uv*R,1)).xy/pitch;w=mat2(.7071,.7071,-.7071,.7071)*w;vec2 q=fract(w)-.5;float d=(cos(q.x*6.2832)+cos(q.y*6.2832))*.25+.5;
float e=v*(1.-v)*4.;float t=smoothstep(.0,1.,v+(d-.5)*amp*e);o=vec4(mix(vec3(1),col,t),1);}`;
  function light(c, cam, shapes = SHADE, o = {}) {
    const g = K.layer("desk-mask", 480, 270), [s, r, x, y] = cam;
    g.filter = `blur(${(o.blur || 28) * s / 4}px)`; g.scale(0.25, 0.25); view(g, cam); g.fillStyle = "#000"; shapes.forEach((p) => { K.poly(g, p); g.fill(); });
    const a = r * RAD, k = 1 / s, ca = Math.cos(a) * k, sa = Math.sin(a) * k;
    const inv = [ca, -sa, 0, sa, ca, 0, 960 - ca * x - sa * y, 540 + sa * x - ca * y, 1];
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = "multiply"; c.drawImage(K.gl(LIGHT, { m: g.canvas, inv, amp: o.amp ?? 0.85, pitch: o.pitch || 11.5, col: o.col || [0.618, 0.614, 0.65] }), 0, 0); c.restore();
  }
  // Defocus towards the frame edges: a blurred copy faded in outside radius r0.
  function defocus(c, src, center, edge, r0 = 420, r1 = 1050) {
    if (center > 0.3) c.filter = `blur(${center}px)`;
    c.drawImage(src, 0, 0); c.filter = "none";
    if (edge <= center) return;
    const g = K.layer("desk-dof"); g.filter = `blur(${edge}px)`; g.drawImage(src, 0, 0); g.filter = "none"; g.globalCompositeOperation = "destination-in";
    const q = g.createRadialGradient(960, 540, r0, 960, 540, r1); q.addColorStop(0, "rgba(0,0,0,0)"); q.addColorStop(1, "#000"); g.fillStyle = q; g.fillRect(0, 0, 1920, 1080); c.drawImage(g.canvas, 0, 0);
  }
  const lift = (c, a = 30) => { c.save(); c.globalCompositeOperation = "screen"; c.fillStyle = `rgb(${a},${a - 2},${a + 2})`; c.fillRect(0, 0, 1920, 1080); c.restore(); };

  // ---- Notebook pages. Texture space 718 x 1000; the open spread uses the pixels of frame 322 ("page space").
  const PW = 718, PH = 1000, SH = [0.5, 0.496, 0.506], LP = [[192, 61], [938, 58], [936, 1090], [209, 1092]], RP = [[978, 58], [1741, 54], [1728, 1090], [980, 1092]];
  const PINK = "#ee3a80", tex = {};
  const page = (name, draw) => {
    if (tex[name]) return tex[name];
    const k = K.canvas(PW, PH), c = k.getContext("2d"); c.zoom = 1; k.isStatic = true;
    c.fillStyle = "#fbfafa"; c.fillRect(0, 0, PW, PH);
    if (name !== "inside" && name !== "cover") { c.fillStyle = "rgba(70,66,80,.4)"; for (let y = 45; y < PH; y += 43.5) for (let x = 68; x < PW - 20; x += 42) c.fillRect(x - 1.6, y - 1.6, 3.2, 3.2); }
    draw(c); return (tex[name] = k);
  };
  const ITEMS = ["camera from above", "pencils rolling", "papers in the wind", "notebook opens", "ribbons everywhere", "grey card, slide up"];
  const PAGES = {
    list: () => page("list", (c) => {
      hand(c, "shot list", 74, 104, 74, { lw: 3.5 });
      ITEMS.forEach((s, i) => {
        const y = 225 + i * 122; box(c, [[86, y - 24], [138, y - 27], [140, y + 26], [88, y + 28]], 4.5);
        if (i < 4) line(c, [[96, y - 6], [110, y + 14], [140, y - 34]], 5, "#d8255f");
        hand(c, s, 170, y + 16, 56, { lw: 2.4 });
      });
    }),
    next: () => page("next", (c) => {
      hand(c, "next up", 36, 118, 72, { lw: 3.5 });
      const g = "#8f8c93", gl = "rgba(120,116,126,.55)";
      for (const [y0, y1] of [[158, 508], [556, 902]]) box(c, [[42, y0 + 8], [574, y0], [578, y1], [48, y1 + 6]], 5, "#55525a");
      box(c, [[118, 262], [466, 240], [474, 412], [128, 426]], 4, g); fill(c, [[340, 270], [448, 262], [452, 318], [344, 326]], "rgba(120,116,126,.28)");
      for (let i = 0; i < 6; i++) line(c, [[140, 285 + i * 17], [140 + 90 + K.rand(i, 4) * 80, 281 + i * 17]], 5, gl);
      line(c, curve([60, 470], [150, 440], [230, 490]), 4, g); line(c, curve([570, 330], [500, 400], [480, 470]), 4, g); line(c, curve([200, 430], [170, 470], [180, 500]), 4, g);
      fill(c, [[118, 690], [260, 664], [264, 780], [122, 800]], "rgba(120,116,126,.3)"); fill(c, [[360, 676], [500, 654], [506, 752], [366, 774]], "rgba(120,116,126,.3)"); box(c, [[100, 694], [520, 650], [526, 762], [108, 806]], 4, g);
      hand(c, "You found one.", 190, 742, 46, { lw: 2, color: "#5c5962", rot: -4 }); for (let i = 0; i < 14; i++) line(c, curve([190 + i * 16, 610 + K.rand(i, 1) * 60], [220 + i * 14, 660], [200 + i * 18, 700 + K.rand(i, 2) * 150]), 3, gl);
      line(c, curve([200, 890], [260, 770], [380, 880]), 4, g);
    }),
    easing: () => page("easing", (c) => {
      hand(c, "easing", 30, 132, 80, { lw: 3.5 });
      [["in", PINK], ["out", "#ee6a35"], ["both", "#128a5c"]].forEach(([s, k], i) => {
        const y = 205 + i * 256, x0 = 44, x1 = 352; box(c, [[x0, y + 8], [x1, y], [x1 + 4, y + 212], [x0 + 4, y + 220]], 5);
        line(c, i === 0 ? curve([x0 + 4, y + 214], [x0 + 30, y + 40], [x1, y + 2]) : i === 1 ? curve([x0 + 4, y + 216], [x1 - 40, y + 200], [x1, y + 6]) : curve([x0 + 4, y + 214], [x0 + 220, y + 220], [x0 + 110, y + 10], [x1, y + 4]), 6, k);
        hand(c, s, 424, y + 122, 62, { lw: 2.6 });
      });
    }),
    blank: () => page("blank", () => {}),
    inside: () => page("inside", (c) => { c.fillStyle = "#fdf6c6"; c.fillRect(0, 0, PW, PH); }),
    cover: () => page("cover", (c) => { c.scale(PW / 404, PH / 563); coverFace(c, "#eddc80", "#efe28c"); }),
    dont: () => page("dont", (c) => { c.setTransform(PW / 736, 0, 0, PH / 1032, -200 * PW / 736, -60 * PH / 1032); leftInk(c); }),
    lets: () => page("lets", (c) => { c.setTransform(PW / 755, 0, 0, PH / 1035, -979 * PW / 755, -56 * PH / 1035); ink(c, "ps", "#3a3f9e"); }),
  };
  const leftInk = (c) => { c.save(); c.globalCompositeOperation = "multiply"; c.drawImage(sketch, 440, 400, 510, 500); c.restore(); ink(c, "dont", "#110f11"); ink(c, "yy", "#110f11"); ink(c, "sig", "#3a3f9e"); };
  const bez = (p, t) => { if (p.length === 2) return [K.lerp(p[0][0], p[1][0], t), K.lerp(p[0][1], p[1][1], t)]; const u = 1 - t; return [0, 1].map((i) => u * u * p[0][i] + 2 * u * t * p[1][i] + t * t * p[2][i]); };
  // One paper sheet between two edge curves, drawn as thin vertical strips. o.sh: [[across, light]...]; o.b: blur [left, right]; o.dia: halftone shadow [y at left, y at right].
  function sheet(c, name, top, bot, U, o = {}) {
    top = top.map((p) => p.map((v) => v * U)); bot = bot.map((p) => p.map((v) => v * U));
    const src = PAGES[name](), g = K.layer("sheet"), N = 40, [u0, u1] = o.u || [0, 1];
    for (let i = 0; i < N; i++) {
      const a = i / N, b = (i + 1) / N, p = bez(top, a), q = bez(top, b), r = bez(bot, a), sx = (u0 + (u1 - u0) * a) * PW, sw = (u1 - u0) * PW / N, e = i < N - 1 ? 1 + 2 / Math.max(0.6, Math.hypot(q[0] - p[0], q[1] - p[1])) : 1;
      g.setTransform((q[0] - p[0]) / sw, (q[1] - p[1]) / sw, (r[0] - p[0]) / PH, (r[1] - p[1]) / PH, p[0], p[1]);
      g.drawImage(src, Math.max(0, sx), 0, Math.min(sw * e, PW - sx), PH, 0, 0, sw * e, PH);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    const mid = (k) => [(bez(top, k)[0] + bez(bot, k)[0]) / 2, (bez(top, k)[1] + bez(bot, k)[1]) / 2], [ax, ay] = mid(0), [bx] = mid(1), slope = (bot[0][0] - top[0][0]) / (bot[0][1] - top[0][1]);
    const grad = (stops, col) => { const w = bx - ax, d = 1 / (1 + slope * slope), k = g.createLinearGradient(ax, ay, ax + w * d, ay - w * slope * d); stops.forEach(([t, v]) => k.addColorStop(K.clamp(t), col(v))); return k; };
    if (o.sh || o.dia) {
      const m = K.layer("sheet-lit"); m.drawImage(g.canvas, 0, 0);
      if (o.sh) { m.globalCompositeOperation = "multiply"; m.fillStyle = grad(o.sh, (v) => `rgb(${(name === "inside" ? [0.72, 0.68, 0.55] : SH).map((s) => Math.round(255 * K.lerp(s, 1, v))).join()})`); m.fillRect(0, 0, 1920, 1080); }
      if (o.dia) { m.globalCompositeOperation = "source-over"; light(m, [1, 0, 960, 540], [[[ax - 200, o.dia[0] * U], [bx + 100, o.dia[1] * U], [bx + 100, 1400], [ax - 200, 1400]]], { pitch: o.pitch || 17, blur: 60, amp: 0.8, col: [0.556, 0.552, 0.565] }); }
      m.globalCompositeOperation = "destination-in"; m.drawImage(g.canvas, 0, 0); g.globalCompositeOperation = "copy"; g.drawImage(m.canvas, 0, 0); g.globalCompositeOperation = "source-over";
    }
    if (o.sd) { c.save(); c.filter = `blur(${o.sd[2] || 18}px) brightness(0)`; c.globalAlpha = o.sd[3] || 0.4; c.drawImage(g.canvas, o.sd[0], o.sd[1]); c.restore(); }
    const [b0, b1] = o.b || [0, 0];
    if (b0 === b1) { c.save(); if (b0) c.filter = `blur(${b0}px)`; c.drawImage(g.canvas, 0, 0); c.restore(); return; }
    const lo = Math.min(b0, b1), hi = Math.max(b0, b1), m = K.layer("sheet-lit");
    c.save(); c.filter = `blur(${hi}px)`; c.drawImage(g.canvas, 0, 0); c.restore();
    if (lo) m.filter = `blur(${lo}px)`; m.drawImage(g.canvas, 0, 0); m.filter = "none"; m.globalCompositeOperation = "destination-in";
    m.fillStyle = grad(b0 < b1 ? [[0, 1], [0.35, 1], [0.85, 0]] : [[0.15, 0], [0.65, 1], [1, 1]], (v) => `rgba(0,0,0,${v})`); m.fillRect(0, 0, 1920, 1080); c.drawImage(m.canvas, 0, 0);
  }
  const edge = (c, U, pts, color = "#f3eda0") => { c.save(); c.filter = "blur(1.2px)"; fill(c, pts.map((p) => p.map((v) => v * U)), color); c.restore(); };
  const ringRow = (c, U, x0, y0, x1, y1, n = 18, w = 14) => { for (let i = 0; i < n; i++) { const t = i / (n - 1), x = K.lerp(x0, x1, t) * U, y = K.lerp(y0, y1, t) * U; for (const d of [-5, 5]) { c.strokeStyle = "rgba(70,68,80,.7)"; c.lineWidth = 5; c.beginPath(); c.moveTo(x - w, y + d + 2); c.lineTo(x + w, y + d); c.stroke(); c.strokeStyle = "#f2f2f6"; c.lineWidth = 3; c.beginPath(); c.moveTo(x - w, y + d); c.lineTo(x + w, y + d - 2); c.stroke(); } } };
  const A = 2.1429, B = 2.2326;
  const OPEN = {
    304(c) {
      sheet(c, "list", [[330, 115], [548, 97]], [[352, 408], [573, 390]], A, { sd: [-34, 26, 16, 0.45] }); edge(c, A, [[546, 97], [552, 98], [576, 390], [570, 391]]);
      sheet(c, "cover", [[328, 112], [420, 99], [512, 87]], [[352, 410], [440, 411], [530, 404]], A, { b: [0.5, 4], sh: [[0, 0.62], [0.9, 0.66], [1, 0.9]] }); ringRow(c, A, 330, 160, 349, 400, 14, 11);
    },
    305(c) {
      edge(c, A, [[560, 88], [571, 90], [593, 396], [580, 399]]); sheet(c, "list", [[332, 108], [565, 90]], [[356, 414], [587, 399]], A, { sd: [-34, 26, 16, 0.45], sh: [[0, 0.4], [0.3, 0.9], [0.8, 0.95], [1, 0.8]], b: [1, 0.6] });
      sheet(c, "cover", [[326, 102], [350, 86], [378, 82]], [[350, 415], [385, 432], [424, 430]], A, { b: [2, 9], sh: [[0, 0.3], [1, 0.75]] });
    },
    306(c) {
      edge(c, A, [[550, 80], [588, 82], [607, 402], [574, 406]], "#f1ecac"); edge(c, A, [[550, 82], [580, 84], [600, 402], [574, 406]], "#efeeee");
      sheet(c, "list", [[335, 100], [440, 82], [552, 78]], [[358, 424], [470, 417], [575, 405]], A, { sd: [-70, 30, 20, 0.5], sh: [[0, 0.55], [0.3, 0.95], [1, 0.9]], b: [0.8, 2.4], dia: [400, 330] });
      sheet(c, "inside", [[248, 82], [290, 88], [332, 100]], [[302, 454], [335, 444], [355, 425]], A, { b: [8, 1.5], sh: [[0, 0.75], [0.3, 1], [0.6, 0.8], [1, 0.35]] }); ringRow(c, A, 336, 118, 356, 410, 17, 9);
    },
    307(c) {
      edge(c, A, [[600, 76], [632, 78], [648, 412], [620, 418]]); sheet(c, "next", [[350, 88], [480, 78], [622, 75]], [[385, 440], [520, 430], [636, 415]], A, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.6], [0.5, 0.92], [1, 0.95]], b: [0.6, 1], dia: [330, 330] });
      sheet(c, "inside", [[145, 84], [250, 85], [350, 92]], [[177, 474], [270, 460], [367, 432]], A, { b: [7, 1], sh: [[0, 0.8], [0.2, 1], [0.5, 1], [0.62, 0.45], [1, 0.3]] });
      sheet(c, "list", [[349, 86], [400, 60], [462, 68]], [[367, 440], [430, 458], [500, 454]], A, { u: [0, 1], b: [2, 9], sh: [[0, 0.35], [0.5, 0.55], [1, 0.15]] });
    },
    308(c) {
      edge(c, A, [[628, 66], [652, 68], [666, 424], [640, 430]]); edge(c, A, [[620, 66], [640, 68], [654, 428], [640, 430]], "#eceaec"); sheet(c, "next", [[362, 84], [500, 70], [632, 65]], [[395, 448], [520, 438], [640, 430]], A, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.5], [0.3, 0.8], [1, 0.75]], b: [0.6, 1.2], dia: [430, 330] });
      sheet(c, "inside", [[118, 82], [220, 78], [330, 92]], [[147, 480], [250, 468], [348, 444]], A, { b: [6, 1], sh: [[0, 1], [0.14, 1], [0.24, 0.2], [1, 0.02]] });
      ringRow(c, A, 370, 100, 392, 436, 18, 9); sheet(c, "list", [[330, 72], [346, 70], [364, 82]], [[350, 474], [370, 472], [387, 452]], A, { u: [0, 0.5], b: [6, 3], sh: [[0, 0.35], [1, 0.7]] });
    },
    309(c) {
      edge(c, A, [[680, 54], [694, 55], [706, 438], [694, 442]]); sheet(c, "easing", [[383, 75], [530, 56], [688, 55]], [[400, 455], [560, 447], [700, 440]], A, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.5], [0.45, 0.95], [1, 0.97]], b: [1, 0.8], dia: [330, 300] });
      sheet(c, "inside", [[98, 72], [160, 74], [218, 80]], [[122, 486], [180, 486], [238, 478]], A, { b: [2, 1], sh: [[0, 0.7], [0.08, 0.25], [1, 0.25]] });
      sheet(c, "easing", [[210, 62], [310, 60], [381, 78]], [[238, 484], [330, 468], [398, 436]], A, { b: [9, 1], sh: [[0, 0.95], [0.42, 1], [0.52, 0.35], [1, 0.12]] });
      sheet(c, "next", [[383, 72], [450, 42], [530, 46]], [[398, 466], [480, 484], [555, 472]], A, { u: [0, 1], b: [2.5, 9], sh: [[0, 0.1], [0.45, 0.65], [0.9, 0.25], [1, 0.3]] });
    },
    310(c) {
      edge(c, A, [[690, 44], [722, 46], [732, 452], [700, 460]]); edge(c, A, [[680, 42], [708, 44], [718, 458], [690, 462]], "#e2e0e4"); sheet(c, "easing", [[402, 60], [540, 44], [692, 42]], [[428, 470], [570, 462], [704, 455]], A, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.3], [0.3, 0.8], [1, 0.97]], b: [1.5, 1.5], dia: [395, 330] });
      sheet(c, "inside", [[92, 66], [120, 60], [155, 62]], [[112, 490], [140, 488], [172, 480]], A, { b: [2, 1], sh: [[0, 0.7], [0.15, 0.3], [1, 0.3]] });
      sheet(c, "easing", [[146, 56], [260, 48], [360, 66]], [[172, 474], [280, 462], [382, 436]], A, { b: [9, 0.8], sh: [[0, 1], [0.1, 1], [0.22, 0.35], [0.8, 0.3], [1, 0.05]] });
      sheet(c, "next", [[357, 50], [380, 34], [413, 40]], [[372, 466], [400, 482], [428, 478]], A, { u: [0, 0.6], b: [5, 9], sh: [[0, 0.1], [0.5, 0.45], [1, 0.05]] });
    },
    311(c) {
      edge(c, B, [[706, 36], [717, 38], [723, 470], [712, 472]]); sheet(c, "blank", [[392, 42], [540, 36], [710, 38]], [[408, 474], [560, 468], [718, 466]], B, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.5], [0.5, 0.95], [1, 0.97]], dia: [380, 300] });
      sheet(c, "inside", [[84, 56], [94, 54], [104, 53]], [[104, 484], [112, 484], [124, 482]], B, { b: [2, 1], sh: [[0, 0.7], [1, 0.3]] });
      sheet(c, "easing", [[94, 62], [250, 38], [386, 48]], [[120, 484], [260, 474], [400, 450]], B, { b: [0.6, 0.6], sh: [[0, 0.35], [0.5, 0.3], [1, 0.1]] });
      sheet(c, "list", [[226, 30], [310, 34], [386, 52]], [[245, 484], [330, 474], [398, 446]], B, { b: [9, 0.8], u: [0, 0.88], sh: [[0, 1], [0.45, 1], [0.58, 0.35], [1, 0.12]] }); ringRow(c, B, 390, 62, 400, 438, 19, 6);
      sheet(c, "easing", [[394, 48], [490, 22], [588, 26]], [[405, 462], [500, 488], [602, 476]], B, { u: [0, 1], b: [3, 9], sh: [[0, 0.3], [0.35, 0.75], [1, 0.45]] });
    },
    312(c) {
      edge(c, B, [[722, 30], [733, 32], [736, 462], [726, 464]]); sheet(c, "lets", [[392, 34], [560, 34], [727, 32]], [[405, 474], [570, 468], [731, 460]], B, { sd: [-26, 24, 16, 0.4], sh: [[0, 0.4], [0.35, 1], [1, 0.97]], dia: [415, 310], lets: 1 });
      K.at(c, 0, 0, 0, 1, () => { writeRight(c, 312, [0.925, -1.3, 933, 531]); });
      sheet(c, "inside", [[84, 58], [90, 56], [98, 54]], [[104, 482], [112, 482], [122, 481]], B, { b: [2, 1], sh: [[0, 0.5], [1, 0.2]] });
      sheet(c, "easing", [[92, 56], [240, 34], [380, 48]], [[118, 484], [260, 474], [392, 456]], B, { b: [0.6, 0.6], sh: [[0, 0.3], [1, 0.1]] });
      sheet(c, "list", [[155, 26], [270, 34], [374, 50]], [[180, 488], [290, 476], [384, 460]], B, { b: [9, 0.8], u: [0, 0.88], sh: [[0, 1], [0.24, 1], [0.38, 0.32], [1, 0.14]] });
      sheet(c, "easing", [[372, 28], [420, 14], [462, 22]], [[375, 466], [420, 482], [470, 476]], B, { u: [0, 0.8], b: [2, 9], sh: [[0, 0.35], [0.5, 0.4], [1, 0]] });
    },
  };
  const wipe = (c, name, x, draw, soft = 34, horiz = true) => {
    const g = K.layer(name); g.setTransform(c.getTransform()); draw(g); g.globalCompositeOperation = "destination-in";
    const k = horiz ? g.createLinearGradient(x - soft, 0, x + soft * 0.3, 0) : g.createLinearGradient(0, x - soft, 0, x + soft * 0.3); k.addColorStop(0, "#000"); k.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = k; g.fillRect(-3000, -3000, 8000, 8000);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(g.canvas, 0, 0); c.restore();
  };
  // Tapered marker stroke through pts, drawn up to fraction t.
  const spline = (pts, n = 24) => { const out = []; for (let i = 0; i < pts.length - 1; i++) { const p = pts[Math.max(0, i - 1)], a = pts[i], b = pts[i + 1], q = pts[Math.min(pts.length - 1, i + 2)]; for (let j = 0; j < n; j++) { const t = j / n, t2 = t * t, t3 = t2 * t; out.push(a.map((_, k) => 0.5 * (2 * a[k] + (b[k] - p[k]) * t + (2 * p[k] - 5 * a[k] + 4 * b[k] - q[k]) * t2 + (3 * a[k] - p[k] - 3 * b[k] + q[k]) * t3))); } } out.push(pts[pts.length - 1]); return out; };
  const marker = (c, pts, t, color) => { const s = spline(pts, 16), m = Math.max(2, Math.round(s.length * K.clamp(t))); c.strokeStyle = color; c.lineCap = "round"; for (let i = 1; i < m; i++) { c.lineWidth = s[i][2]; c.beginPath(); c.moveTo(s[i - 1][0], s[i - 1][1]); c.lineTo(s[i][0], s[i][1]); c.stroke(); } };
  const UNDER = [[[1050, 699, 4], [1130, 690, 9], [1300, 679, 9], [1480, 672, 8], [1620, 666, 9], [1666, 668, 11], [1630, 686, 10], [1450, 708, 10], [1270, 726, 11], [1164, 740, 11]], [[1164, 741, 10], [1300, 733, 9], [1440, 729, 8], [1576, 729, 4]]];
  const ARROW = [[[1250, 787, 4], [1320, 795, 7], [1382, 828, 9], [1408, 880, 9], [1396, 940, 8], [1358, 994, 6]], [[1355, 974, 5], [1357, 996, 6], [1376, 988, 4]]];
  function writeRight(c, n, cam) {
    c.save(); view(c, cam);
    if (n >= 315) ink(c, "lets", "#110f11"); else wipe(c, "wipe", { 312: 1262, 313: 1478, 314: 1573 }[n], (g) => ink(g, "lets", "#110f11"));
    if (n >= 318) { ink(c, "together", "#110f11"); ink(c, "bang", "#110f11"); } else if (n >= 315) wipe(c, "wipe", { 315: 1180, 316: 1383, 317: 1591 }[n], (g) => ink(g, "together", "#110f11"), 26);
    if (n >= 318) { marker(c, UNDER[0], { 318: 0.36, 319: 0.86 }[n] || 1, PINK); if (n >= 320) marker(c, UNDER[1], 1, PINK); }
    if (n >= 321) { marker(c, ARROW[0], n === 321 ? 0.62 : 1, PINK); if (n >= 322) marker(c, ARROW[1], n === 322 ? 0.5 : 1, PINK); }
    c.restore();
  }
  function rings(c, back) {
    for (let i = 0; i < 18; i++) {
      const y = 99 + i * 56.9;
      if (back) { c.save(); c.filter = `blur(${2.2 * c.zoom}px)`; c.strokeStyle = "rgba(88,84,98,.3)"; c.lineWidth = 5; for (const d of [0, 18]) { c.beginPath(); c.moveTo(916, y - 2 + d); c.quadraticCurveTo(850, y + 8 + d, 826, y + 18 + d * 0.8); c.stroke(); } c.restore(); continue; }
      for (const d of [0, 13.4]) { c.lineCap = "round"; c.strokeStyle = "rgba(92,90,104,.75)"; c.lineWidth = 7; c.beginPath(); c.moveTo(917, y + d + 3); c.quadraticCurveTo(950, y + d - 3, 986, y + d + 2); c.stroke(); c.strokeStyle = "#f4f3f8"; c.lineWidth = 4; c.beginPath(); c.moveTo(917, y + d + 1); c.quadraticCurveTo(950, y + d - 5, 986, y + d); c.stroke(); c.strokeStyle = "rgba(150,146,160,.7)"; c.lineWidth = 2; c.beginPath(); c.moveTo(986, y + d + 1); c.lineTo(1000, y + d + 4); c.stroke(); }
    }
  }
  const BAND = [[313, [1160, 990, 905, 720]], [315, [1160, 985, 905, 740]], [316, [1140, 970, 905, 740]], [319, [1040, 960, 895, 750]], [322, [980, 945, 880, 755]], [328, [960, 950, 900, 785]], [333, [985, 985, 940, 830]], [340, [1040, 1040, 1000, 900]]];
  const TOPL = [[315, [-90, -90, -60, 960]], [317, [10, 0, 10, 960]], [319, [70, 40, 45, 970]], [322, [130, 60, 70, 1010]], [330, [150, 80, 95, 1060]], [338, [165, 100, 120, 1090]]];
  function spread(c, n) {
    const cam = PAGE[n], g = K.layer("spread"); g.zoom = cam[0]; g.save(); view(g, cam);
    const paper = (q, dx) => { fill(g, q, "#fbfafa"); g.fillStyle = "rgba(70,66,80,.42)"; for (let y = 107; y < 1085; y += 45) for (let x = dx; x < q[1][0] - 12; x += 44) if (x > q[0][0] + 22) { g.beginPath(); g.arc(x, y, 2.3, 0, 7); g.fill(); } };
    fill(g, [[RP[0][0], 52], [1749, 49], [1737, 1098], [980, 1098]], "#f6f1a4"); paper(RP, 1048.6); ink(g, "ps", "#3a3f9e");
    if (n >= 316) { fill(g, [[176, 58], [938, 52], [936, 1098], [196, 1098]], "#e9dd9c"); paper(LP, 235); fill(g, LP, "rgba(60,54,70,.045)"); leftInk(g); const q = g.createLinearGradient(900, 0, 938, 0); q.addColorStop(0, "rgba(60,54,70,0)"); q.addColorStop(0.35, "rgba(60,54,70,.0)"); q.addColorStop(0.42, "rgba(60,54,70,.42)"); q.addColorStop(1, "rgba(60,54,70,.42)"); g.fillStyle = q; g.fillRect(900, 72, 38, 1030); rings(g, true); }
    g.restore();
    writeRight(g, n, cam);
    const m = K.layer("spread-mask"); m.drawImage(g.canvas, 0, 0);
    const b = K.track(BAND, n), t = K.track(TOPL, n);
    light(g, cam, [[[-200, b[0] + 60], [190, b[0]], [936, b[1]], [980, b[2]], [1745, b[3]], [2200, b[3] - 60], [2200, 2000], [-200, 2000]], [[-200, -300], [2200, -300], [2200, 0], [t[3] + 60, 30], [t[3], 60], [980, t[2] - 20], [938, t[2]], [600, t[1]], [190, t[0]], [-200, t[0] + 60]]], { pitch: 19.7, blur: 80, amp: 0.8, col: [0.556, 0.552, 0.565] });
    g.globalCompositeOperation = "destination-in"; g.drawImage(m.canvas, 0, 0); g.globalCompositeOperation = "source-over";
    c.save(); c.filter = "blur(16px) brightness(0)"; c.globalAlpha = 0.38; c.drawImage(g.canvas, -22, 14); c.restore(); c.drawImage(g.canvas, 0, 0);
    if (n < 316) FLIP[n](c);
    c.save(); view(c, cam); c.zoom = cam[0]; rings(c, false); c.restore();
  }
  const FLIP = {
    313(c) {
      sheet(c, "list", [[84, 42], [246, 32], [408, 34]], [[104, 492], [258, 484], [414, 478]], B, { b: [0.8, 0.8], sh: [[0, 0.5], [0.05, 0.25], [1, 0.12]] });
      sheet(c, "dont", [[262, 14], [330, 24], [406, 32]], [[276, 474], [345, 474], [414, 476]], B, { b: [9, 0.8], sh: [[0, 0.6], [0.15, 1], [0.9, 1], [1, 0.4]], dia: [440, 380] });
    },
    314(c) {
      sheet(c, "list", [[82, 44], [246, 34], [408, 34]], [[102, 494], [258, 486], [414, 480]], B, { b: [0.8, 0.8], sh: [[0, 0.5], [0.05, 0.25], [1, 0.12]] });
      sheet(c, "dont", [[178, 10], [290, 26], [408, 30]], [[190, 480], [300, 478], [416, 478]], B, { b: [8, 0.6], sh: [[0, 0.6], [0.1, 1], [0.92, 1], [1, 0.45]], dia: [470, 385] });
    },
    315(c) {
      sheet(c, "blank", [[66, 30], [90, 26], [130, 24]], [[84, 486], [100, 486], [150, 486]], B, { b: [1, 1], sh: [[0, 0.5], [0.3, 0.25], [1, 0.12]] });
      sheet(c, "dont", [[92, 12], [240, 24], [413, 25]], [[112, 484], [260, 484], [418, 484]], B, { b: [5, 0.5], sh: [[0, 0.6], [0.05, 1], [0.94, 1], [1, 0.5]], dia: [482, 400] });
    },
  };

  // ---- Ribbons: coverage in alpha, light-to-main tone in red, both cut into halftone dots.
  const RIB = `uniform sampler2D m;uniform vec3 a;uniform vec3 b;uniform float pitch;uniform float amp;
void main(){vec4 k=texture(m,uv);vec2 w=mat2(.7071,.7071,-.7071,.7071)*(uv*R/pitch);vec2 q=fract(w)-.5;float d=(cos(q.x*6.2832)+cos(q.y*6.2832))*.25+.5;float v=k.a*1.14,t=k.r*1.14;
float fw=.09;float al=smoothstep(.5-fw,.5+fw,v+(d-.5)*amp);float tn=smoothstep(.5-fw,.5+fw,t+(d-.5)*amp);o=vec4(mix(b,a,tn),al*smoothstep(.02,.06,v));}`;
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const dotted = (c, mask, color, pale, o = {}) => c.drawImage(K.gl(RIB, { m: mask, a: hex(color), b: hex(pale), pitch: o.pitch || 15, amp: o.amp ?? 0.98 }), 0, 0);
  // pts: [x, y, half width]; visible t0..t1 with dotted tails; side: +1/-1 puts the pale halftone on that side; tone(t) 0..1 sets how far it reaches.
  function ribbon(c, pts, t0, t1, color, pale, o = {}) {
    const s = spline(pts, 20), g = K.layer("rib", 960, 540), tail = o.tail ?? 0.08, N = s.length - 1, L = 7;
    g.filter = `blur(${o.soft ?? 0.7}px)`; const h = K.layer("rib2", 960, 540); h.scale(0.5, 0.5);
    for (let i = 0; i < N; i++) {
      const t = i / N; if (t < t0 - 1e-6 || t > t1) continue;
      const al = K.clamp(Math.min(o.solid0 ? 1 : (t - t0) / tail + 0.18, o.solid1 ? 1 : (t1 - t) / tail + 0.18)), f = (p, q) => { const d = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [-(q[1] - p[1]) / d, (q[0] - p[0]) / d]; };
      const p = s[i], q = s[i + 1], n0 = f(s[Math.max(0, i - 1)], q), n1 = f(p, s[Math.min(N, i + 2)]), reach = o.tone ? o.tone(t) : 0;
      for (let k = 0; k < L; k++) {
        const u = -1 + 2 * k / L, v = -1 + 2 * (k + 1) / L, x = ((u + v) / 2) * (o.side || 1), tone = reach ? K.clamp(1 - (x * 0.5 + 0.5 - (1 - reach)) / reach * 1.05, 0.08) : 1;
        h.fillStyle = `rgba(${Math.round(255 * tone)},0,0,${al})`; h.beginPath(); h.moveTo(p[0] + n0[0] * p[2] * u, p[1] + n0[1] * p[2] * u); h.lineTo(q[0] + n1[0] * q[2] * u + (q[0] - p[0]) * 0.15, q[1] + n1[1] * q[2] * u + (q[1] - p[1]) * 0.15); h.lineTo(q[0] + n1[0] * q[2] * v * 1.04 + (q[0] - p[0]) * 0.15, q[1] + n1[1] * q[2] * v * 1.04 + (q[1] - p[1]) * 0.15); h.lineTo(p[0] + n0[0] * p[2] * v * 1.04, p[1] + n0[1] * p[2] * v * 1.04); h.fill();
      }
    }
    g.drawImage(h.canvas, 0, 0); dotted(c, g.canvas, color, pale, { pitch: o.pitch, amp: o.amp });
  }
  const PK = "#ec008c", PALE = "#ffa3d8", OR = "#ea6428", PEACH = "#ffc39a";
  const scl = (pts, k) => pts.map(([x, y, w]) => [x * k, y * k, w * k]);
  const RINGP = scl([[125, 500, 6], [45, 410, 12], [11, 300, 15], [28, 180, 26], [110, 66, 30], [220, 4, 22], [400, -28, 18], [600, -18, 18], [735, 30, 20], [822, 120, 25], [850, 230, 25], [840, 330, 36], [785, 440, 64], [690, 550, 84]], B);
  const DARKP = scl([[190, 8, 3], [300, 6, 8], [430, 14, 9], [600, 30, 6], [700, 72, 5], [760, 118, 6], [850, 214, 7], [900, 310, 8]], B);
  const ORP = scl([[885, 150, 8], [858, 320, 14], [795, 430, 20], [715, 520, 24]], B), ORL = scl([[-20, 370, 8], [20, 430, 14], [80, 500, 18]], B);
  const LATE = scl([[78, 185, 4], [55, 115, 6], [70, 60, 9], [112, 18, 11], [185, -14, 10], [320, -32, 10], [470, -2, 8], [542, 46, 10], [587, 108, 10], [590, 150, 8], [572, 190, 8]], 3);
  // Points measured in frame `ref`, carried by the desk camera to frame n.
  const carry = (pts, ref, n) => { const p = CAM[ref], q = CAM[n], k = q[0] / p[0], a = (q[1] - p[1]) * RAD, ca = Math.cos(a) * k, sa = Math.sin(a) * k; return pts.map(([x, y, w]) => { const dx = x - p[2], dy = y - p[3]; return [q[2] + ca * dx - sa * dy, q[3] + sa * dx + ca * dy, w * k]; }); };
  function ribbonsBehind(c, n) {
    const R = { 307: [0.0, 0.075], 308: [0, 0.27], 309: [0, 0.56], 310: [0, 0.74], 311: [0, 0.95], 312: [0, 1], 313: [0.02, 1], 314: [0.1, 1], 315: [0.2, 1], 316: [0.27, 1], 317: [0.42, 1], 318: [0.66, 1], 319: [0.8, 1], 320: [0.93, 1], 321: [0.97, 1] }[n];
    const O = { 309: [0, 0.6], 310: [0, 1], 311: [0, 1], 312: [0, 1], 313: [0.25, 1], 314: [0.4, 1], 315: [0.5, 1], 316: [0.6, 1] }[n];
    if (O) ribbon(c, carry(ORP, 311, n), O[0], O[1], OR, PEACH, { side: -1, tone: () => (n > 311 ? 0.9 : 0.5), tail: n === 309 ? 1 : 0.2, solid1: n > 309 });
    if (n >= 312 && n <= 315) ribbon(c, carry(ORL, 312, n), n > 313 ? 0.3 : 0, 1, OR, PEACH, { solid1: 1 });
    if (R) { const k = n < 311 ? 1 - (311 - n) * 0.012 : 1, p = carry(RINGP, 311, n).map(([x, y, w]) => [x, y, w * k]); ribbon(c, p, R[0], R[1], PK, PALE, { side: n < 311 ? -1 : -1, tone: (t) => (t > 0.12 && t < 0.42 ? 0.8 * Math.sin((t - 0.12) / 0.3 * 3.1416) : t > 0.86 ? 0.45 : 0), tail: n < 309 ? 0.06 : 0.1, solid1: n >= 312 }); }
    if (n >= 312 && n <= 320) ribbon(c, carry(DARKP, 313, n), { 312: 0.62, 318: 0.45, 319: 0.68, 320: 0.86 }[n] || 0, 1, "#c4006f", "#c4006f", { tail: 0.12, solid1: 1 });
    const L = { 349: [0, 0.09], 350: [0, 0.33], 351: [0, 0.56], 352: [0, 0.62], 353: [0.05, 0.79], 354: [0.13, 0.9], 355: [0.35, 0.99], 356: [0.45, 1], 357: [0.5, 1], 358: [0.7, 1], 359: [0.87, 1] }[n];
    if (L) ribbon(c, LATE, L[0], L[1], PK, PALE, { side: -1, tone: (t) => t > 0.15 && t < 0.37 ? 0.8 * Math.sin((t - 0.15) / 0.22 * 3.1416) : t > 0.7 && t < 0.92 ? 0.8 * Math.sin((t - 0.7) / 0.22 * 3.1416) : 0, tail: 0.1, solid1: n >= 356 });
  }
  function sweep(c, n) {
    const dx = { 276: -430, 277: 0, 278: 224, 279: 469 }[n], F = 2.7429; if (dx === undefined) return;
    const at = (a) => scl(a.map(([x, y, w]) => [x + dx, y, w]), F);
    if (n > 276) {
      ribbon(c, at([[172, -20, 10], [180, 10, 10], [199, 60, 8], [200, 125, 9], [172, 210, 16], [158, 290, 18], [164, 360, 21], [166, 420, 21]]), 0, 1, "#e8622c", "#e8622c", { solid0: 1, solid1: 1, soft: 3 });
      ribbon(c, at([[226, -20, 14], [234, 10, 19], [262, 60, 27], [288, 130, 36], [290, 170, 33], [281, 250, 19], [273, 330, 10], [273, 420, 10]]), 0, 1, PK, PK, { solid0: 1, solid1: 1, soft: 3 });
    }
    const g = K.layer("rib", 960, 540); g.filter = "blur(26px)"; g.scale(0.5, 0.5); g.fillStyle = "#f00"; g.beginPath(); const e = spline(at([[345, -60, 0], [368, 0, 0], [410, 60, 0], [438, 140, 0], [405, 250, 0], [374, 340, 0], [365, 460, 0]]), 10); g.moveTo(4000, -300); e.forEach((p) => g.lineTo(p[0], p[1])); g.lineTo(4000, 1500); g.fill(); dotted(c, g.canvas, PK, PK, { pitch: 24 });
  }

  // ---- Titles over the desk.
  function hud(c, n) {
    if (n < 281 || n > 303) return;
    const s = K.track([[290, 1], [294, 1.022], [295, 1.045], [296, 1.178], [297, 1.2], [298, 1.214], [299, 1.224], [303, 1.25]], n), out = K.track([[281, 44], [283, 20], [285, 10], [287, 3], [288, 0]], n), a = (...k) => K.track(k, n);
    const o = { f: "Inter Text", w: 480, size: 19.9, fill: "#fff", ls: 0.005 };
    c.save(); c.translate(960, 540); c.scale(s, s); c.translate(-960, -540);
    const r = (t, x, y, al, w) => al > 0 && K.text(c, t, x + out, y, { ...o, align: "right", w, alpha: al }), l = (t, x, y, al) => al > 0 && K.text(c, t, x - out, y, { ...o, alpha: al });
    r("Tools used", 1857, 960, a([280, 0], [281, 0.4], [282, 0.75], [283, 1]), 650); r("After Effects, Blender and Premiere Pro", 1861, 997, a([282, 0], [283, 0.5], [284, 0.75], [285, 1]), 500); r("Fluent in After Effects", 1868, 1034, a([283, 0], [284, 0.15], [285, 0.6], [287, 1]), 500);
    l("32Bits is a video editor and motion designer", 56, 997, a([282, 0], [283, 0.12], [284, 0.35], [285, 0.65], [287, 1])); l("turning raw ideas into visuals people remember.", 47, 1034, a([284, 0], [285, 0.25], [286, 0.5], [288, 1])); c.restore();
  }
  const BLENDER = new Path2D("M12.51 13.214c.046-.8.438-1.506 1.03-2.006a3.424 3.424 0 0 1 2.212-.79c.85 0 1.631.3 2.211.79.592.5.983 1.206 1.028 2.005.045.823-.285 1.586-.865 2.153a3.389 3.389 0 0 1-2.374.938 3.393 3.393 0 0 1-2.376-.938c-.58-.567-.91-1.33-.865-2.152M7.35 14.831c.006.314.106.922.256 1.398a7.372 7.372 0 0 0 1.593 2.757 8.227 8.227 0 0 0 2.787 2.001 8.947 8.947 0 0 0 3.66.76 8.964 8.964 0 0 0 3.657-.772 8.285 8.285 0 0 0 2.785-2.01 7.428 7.428 0 0 0 1.592-2.762 6.964 6.964 0 0 0 .25-3.074 7.123 7.123 0 0 0-1.016-2.779 7.764 7.764 0 0 0-1.852-2.043h.002L13.566 2.55l-.02-.015c-.492-.378-1.319-.376-1.86.002-.547.382-.609 1.015-.123 1.415l-.001.001 3.126 2.543-9.53.01h-.013c-.788.001-1.545.518-1.695 1.172-.154.665.38 1.217 1.2 1.22V8.9l4.83-.01-8.62 6.617-.034.025c-.813.622-1.075 1.658-.563 2.313.52.667 1.625.668 2.447.004L7.414 14s-.069.52-.063.831zm12.09 1.741c-.97.988-2.326 1.548-3.795 1.55-1.47.004-2.827-.552-3.797-1.538a4.51 4.51 0 0 1-1.036-1.622 4.282 4.282 0 0 1 .282-3.519 4.702 4.702 0 0 1 1.153-1.371c.942-.768 2.141-1.183 3.396-1.185 1.256-.002 2.455.41 3.398 1.175.48.391.87.854 1.152 1.367a4.28 4.28 0 0 1 .522 1.706 4.236 4.236 0 0 1-.239 1.811 4.54 4.54 0 0 1-1.035 1.626");
  const SCRIB = [[792, 748, 9], [840, 731, 8], [910, 720, 6], [990, 720, 5], [1070, 734, 6], [1122, 762, 6], [1100, 787, 5], [1030, 806, 5], [945, 812, 6], [860, 804, 6], [806, 786, 6], [786, 763, 6], [815, 737, 5], [880, 720, 5], [960, 717, 5], [1050, 725, 5], [1110, 748, 5], [1140, 778, 7], [1115, 800, 9], [1070, 812, 9], [1010, 819, 8]];
  function footer(c, n) {
    if (n < 327) return;
    const T = (...k) => K.track(k, n), y = T([327, 985], [328, 890], [329, 760], [330, 708], [331, 654], [332, 628], [333, 593], [334, 580], [335, 564], [336, 556], [337, 545], [338, 539], [339, 535], [341, 532], [345, 530], [356, 525], [366, 524]), extra = T([329, 34], [330, 28], [331, 15], [332, 12], [334, 6], [337, 0]), G = "#6f6d70";
    c.save(); if (n < 332) c.filter = `blur(${T([327, 7], [329, 5], [331, 2.5], [332, 1])}px)`; c.fillStyle = "#fff"; c.fillRect(-40, y, 2000, 1200 - y + 60); c.fillStyle = "#dfdde0"; c.fillRect(-40, y + 6.5, 2000, 1200); c.restore();
    if (n >= 329) {
      const m = K.layer("rib", 960, 540); for (const [x0, x1] of [[0, 210], [960, 750]]) { const g = m.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, "rgba(255,0,0,.36)"); g.addColorStop(1, "rgba(255,0,0,0)"); m.fillStyle = g; m.fillRect(Math.min(x0, x1), (y + 9) / 2, 210, 540); }
      c.save(); c.globalAlpha = 0.4 * T([329, 0.3], [334, 1]); dotted(c, m.canvas, "#c9c6cc", "#c9c6cc", { pitch: 15, amp: 0.98 }); c.restore();
    }
    const Y = y + 85 + extra, icon = (al, blur, fn) => { if (al <= 0) return; c.save(); c.globalAlpha = al; if (blur > 0.3) c.filter = `blur(${blur}px)`; c.fillStyle = G; fn(); c.restore(); }, mb = T([329, 6], [330, 4], [331, 2], [332, 0]);
    icon(T([327, 0], [328, 0.12], [329, 0.4], [330, 0.8], [331, 1]), mb, () => { c.translate(794, Y - 41); c.scale(3.66, 3.36); c.fill(BLENDER, "evenodd"); });
    const app = (s, cx, al, d) => icon(al, mb, () => { K.rr(c, cx - 33.3, Y - 40 + d, 66.6, 66, 11); c.fill(); K.text(c, s, cx, Y + 6 + d, { f: "Inter Text", w: 800, size: 39, ls: -0.03, fill: "#e3e1e4", align: "center" }); });
    app("Ae", 960, T([328, 0], [329, 0.12], [330, 0.5], [331, 0.9], [332, 1]), T([330, 6], [332, 0])); app("Pr", 1077.7, T([329, 0], [330, 0.06], [331, 0.45], [332, 0.8], [333, 1]), T([330, 14], [333, 3], [335, 0]));
    const w = T([330, 0], [331, 52], [332, 162], [333, 259], [334, 308], [335, 360], [336, 382], [337, 415], [338, 428], [339, 444], [340, 453], [342, 459]), by = y + 142 + extra * 0.4;
    if (w > 0) { c.save(); c.globalAlpha = T([331, 0.6], [333, 1]); if (n < 335) c.filter = `blur(${T([331, 6], [334, 1.5])}px)`; c.fillStyle = "#d1cfd2"; c.fillRect(960 - w / 2, by, w, 156); c.restore(); }
    const line_ = (s, W, dy, al, wt, fill, sl = 0) => { if (al <= 0) return; const o = { f: "Inter Text", w: wt, ls: 0.01 }, k = K.width(c, s, { ...o, size: 100 }); K.text(c, s, 960, y + dy + sl * (1 - al), { ...o, size: (100 * W) / k, fill, align: "center", alpha: al }); };
    line_("made by 32Bits", 184, 182, T([332, 0], [333, 0.2], [334, 0.6], [335, 0.9], [336, 1]), 400, "#7a787c", 14); line_("@32Bitsxz", 206, 258, T([333, 0], [334, 0.25], [335, 0.6], [336, 0.85], [338, 1]), 650, "#5b595d", 14);
    line_("Video editor and motion designer specialized in creativity,", 595, 354, T([336, 0], [337, 0.2], [338, 0.8], [339, 1]), 400, "#89878b", 12); line_("taking your project from the first sketch", 408, 393, T([337, 0], [338, 0.1], [339, 0.5], [340, 0.85], [341, 1]), 400, "#89878b", 12); line_("to the final render.", 189, 432, T([338, 0], [339, 0.15], [340, 0.45], [341, 0.8], [342, 1]), 400, "#89878b", 12);
    const bw = T([338, 0], [339, 123], [340, 314], [341, 502], [342, 586], [343, 677], [344, 719], [345, 769], [346, 795], [347, 810], [349, 821]);
    if (bw > 0) { const b0 = T([339, 24], [341, 10], [343, 3], [345, 0.01]), g = c.createLinearGradient(960 - bw / 2 - b0, 0, 960 + bw / 2 + b0, 0), e = b0 / (bw / 2 + b0); [[0, 0], [e, 1], [1 - e, 1], [1, 0]].forEach(([t, v]) => g.addColorStop(t, `rgba(76,73,77,${v})`)); c.fillStyle = g; c.fillRect(960 - bw / 2 - b0, y + 462, bw + 2 * b0, 60); line_("2D + 3D Animation  \u00b7  Sound Design  \u00b7  Final Edit", 545, 502, T([343, 0], [344, 0.35], [345, 0.9], [346, 1]), 500, "#f1eff2", 12); }
    if (n >= 350) ribbon(c, SCRIB.map(([x, q, h]) => [x, q + y - 525, h]), 0, T([350, 0.02], [351, 0.29], [352, 0.46], [353, 0.62], [354, 0.8], [355, 0.98], [356, 1]), PK, PK, { tail: n === 350 ? 0.02 : 0.09, pitch: 7.5, soft: 0.6 });
  }

  const LEFTSHADE = [[-1400, 95], [400, 120], [470, 420], [440, 640], [-1400, 830]];
  const LATESHADE = [
    [[1035, -90], [1255, -90], [1240, 105], [1500, 170], [1900, 250], [1900, 330], [1500, 262], [1207, 170], [1207, 30], [1000, 25]],
    [[-500, -90], [330, -90], [330, 75], [150, 125], [-500, 175]], [[-500, 190], [170, 165], [205, 240], [200, 262], [330, 272], [330, 900], [-500, 900]], [[1190, 360], [1290, 340], [1330, 440], [1800, 520], [1800, 1200], [1100, 1200]],
  ].map((q) => q.map(([x, y]) => unview(CAM[338], [x * 1.28, y * 1.28])));
  function scene(c, n) {
    if (n === 276) { c.fillStyle = "#fff"; c.fillRect(0, 0, 1920, 1080); sweep(c, n); return; }
    const g = K.layer("desk-main"); g.zoom = CAM[n][0];
    g.save(); view(g, CAM[n]); desk(g, n, { book: n < 304 }); g.restore();
    light(g, CAM[n], n >= 313 ? LATESHADE : n >= 305 ? [...SHADE, LEFTSHADE] : SHADE, n >= 305 ? { col: [0.565, 0.57, 0.575], amp: 0.75, blur: n >= 313 ? 18 : 28 } : {});
    g.save(); view(g, CAM[n]); drift(g, n, "cup", () => cup(g, K.track([[279, 0.9], [284, 0.5], [290, 0.12], [296, 0]], n))); plant(g); g.restore();
    defocus(c, g.canvas, K.track([[277, 1.6], [281, 1.2], [286, 0.6], [292, 0], [305, 0], [312, 3], [318, 4], [330, 2.5]], n), K.track([[277, 6], [283, 5], [288, 3], [296, 1.4], [304, 1.6], [312, 5]], n));
    lift(c); ribbonsBehind(c, n);
    if (n >= 304) {
      const p = K.layer("papers"), m = K.layer("papers-mask"); if (n >= 313) spread(p, n); else OPEN[n](p);
      m.drawImage(p.canvas, 0, 0); lift(p); p.globalCompositeOperation = "destination-in"; p.drawImage(m.canvas, 0, 0); c.drawImage(p.canvas, 0, 0);
    }
    hud(c, n); sweep(c, n); footer(c, n);
  }
  K.scene(276, 366, scene, "#ec008c");
})();
