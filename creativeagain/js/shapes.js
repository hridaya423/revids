(() => {
  const field = K.image("assets/fields.webp");
  const DEAR = [238, 240, 242, 244, 246, 248, 250, 252, 254, 256, 258, 260, 262];
  const POSTS = [411, 413, 417, 421, 425, 429, 433, 437, 441, 445, 449, 453];
  const card = Object.fromEntries([...DEAR, ...POSTS, 461, 510].map((n) => [n, K.image(`assets/cards/${n}.webp`)]));
  const unpack = LOOK.unpack = (code) => {
    const s = atob(code), p = new Path2D(), b = (i) => s.charCodeAt(i), d = (i) => (b(i) << 24) >> 24;
    let i = 0;
    while (i < s.length) {
      const n = (b(i) << 8) | b(i + 1);
      let x = ((b(i + 2) << 8) | b(i + 3)) - 64, y = ((b(i + 4) << 8) | b(i + 5)) - 64;
      p.moveTo(x / 2 + 0.5, y / 2 + 0.5);
      i += 6;
      for (let j = 0; j < n; j++, i += 2) {
        x += d(i);
        y += d(i + 1);
        p.lineTo(x / 2 + 0.5, y / 2 + 0.5);
      }
      p.closePath();
    }
    return p;
  };
  const shape = (n) => {
    const q = typeof SHAPES[n] === "number" ? SHAPES[SHAPES[n]] : SHAPES[n];
    const m = K.layer("mask");
    m.globalCompositeOperation = "lighter";
    ["#f00", "#0f0", "#00f"].forEach((ink, i) => {
      m.fillStyle = q.length > 3 ? ink : "#fff";
      if (q[2 + i]) m.fill(unpack(q[2 + i]), "evenodd");
    });
    const tex = [G.up("mask", m.canvas), G.still(field.im)];
    if (BARS[n]) {
      const v = atob(BARS[n]), k = K.layer("bars", 1, 540), id = k.createImageData(1, 540);
      for (let y = 0; y < 540; y++) id.data.set([v.charCodeAt(y), v.charCodeAt(y), v.charCodeAt(y), 255], y * 4);
      k.putImageData(id, 0, 0);
      tex.push(G.up("bars", k.canvas));
    }
    return G.run("paint", tex, { at: [q[0], q[1]], rows: BARS[n] ? 1 : 0 });
  };
  const label = LOOK.label;
  K.scene(223, 236, (c, n) => {
    if (n !== 226) return shape(n);
    const k = K.layer("letters");
    LOOK.trace(k, 226, "#e8e8e8");
    return LOOK.lines(G.run("over", [LOOK.cells("b", 226), G.up("letters", k.canvas)]));
  });
  K.scene(237, 262, (c, n) => label(G.still(card[n + (n % 2)].im), "every great product", { w: 575, size: 83.98, tall: 0.9762, x: 969.6, y: 562.6, soft: 0.6, blend: "difference", fill: "#d6d6d6" }));
  K.scene(263, 293, (c, n) => shape(n));
  K.scene(294, 352, (c, n) => {
    if (n === 316 || n === 317 || n === 320 || n === 321 || n === 324 || n === 325 || n === 351) return shape(n);
    return n < 320 ? label(LOOK.cells("d", n, { flipd: 1 }), "Good", { w: 560, size: 123.4, tall: 0.991, x: 484.8, y: 584.5, soft: 0.25 }) : label(LOOK.cells("d", n), "Launch", { w: 560, size: 124, tall: 0.986, x: 1180.2, y: 583.1, soft: 0.38 });
  });
  K.scene(353, 353, () => null);
  K.scene(354, 390, (c, n) => (n < 372 || n === 373 ? shape(n) : label(shape(n), "and every great launch", { w: 550, size: 106.48, tall: 1.0302, x: 387.5, y: 570.4, soft: 1.2, fill: "#d3d3d6", dx: [2.9, 0.9, 0.1, 0, 0, -0.2, -0.6, -0.8, -0.8, 0, 0.1, 0, 0.1, 0.4, 0, 0, 0.4, 0.5, 0.1, -0.1, -1.2, -3.1] })));
  const STARTS = [0, 1, 2, 4.6, 6, 8, 9, 9.99, 10.4];
  K.scene(391, 407, (c, n) => label(LOOK.cells("d", n), "starts with", { count: STARTS[n - 391] ?? 11, w: 535, size: 106.9, tall: 1.024, x: 994.2, y: 570.3, soft: 1.24, fill: "#d0d0d0", dx: [1, 0.8, 0.8, 0.5, 0.2, 0.1, 0, 0.2, -0.9, -1.9, -3.5] }));
  const VIDEO = { 409: 1, 410: 1, 411: 5, 412: 7, 413: 10, 414: 11, 415: 11.8, 416: 12, 417: 12.8 };
  K.scene(408, 459, (c, n) => {
    if (n === 456 || n === 458) return shape(456);
    const post = n > 456 ? 449 : POSTS[Math.floor((n - 408) / 4)];
    return label(G.still(card[post].im), "a great video", { count: n === 408 ? 0 : VIDEO[n] ?? 13, w: 525, size: 106.43, tall: 1.0233, x: 241.7, y: 570.1, soft: 1.42, fill: "#d6d6d6", dx: [8.9, 0, 3, 0.5, -1.1, -1.9, -2.7, 0, -2.2, -2.2, -1.9, -1.5, -0.9] });
  });
  K.scene(460, 545, (c, n) => {
    if (n !== 461 && (n < 495 || n > 524)) return shape(n);
    const q = SHAPES[n], m = K.layer("logo");
    m.fillStyle = n === 461 ? "#fff" : "#000";
    m.fill(unpack(q[2]), "evenodd");
    return G.run("over", [G.still(card[n === 461 ? 461 : 510].im), G.up("logo", m.canvas)]);
  });
})();
