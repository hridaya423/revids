(() => {
  const PAPER = [323.9, 655.3, 362.6, -0.0022], BLACK = [317, 661, 355.7, 0.005], PITCH = 364, INK = "#111";
  const BOX = [[383, 428, 433, 669], [471, 478, 627, 669], [737, 418, 915, 669], [935, 418, 1134, 674], [1155, 419, 1333, 669], [1357, 421, 1537, 674]];
  const WARP = [-0.00055, -0.00085, -0.02585, 0.10253, 0.72841, -0.54295, 0.32229, 0.00103, -0.01334, -0.09257, -0.03018, 0.71818, -0.39222, 1.1376, 0.00119, -0.00812, -0.00661, 0.14801, 0.13679, -0.0013];
  const TYPED = [[13, "In 202"], [11, "In 202"], [9, "In 20"], [8, "In 2"], [4, "In"], [2, "I"], [1, ""]];
  const LAST_Y = { 20: 586, 21: 546, 22: 512, 23: 486, 24: 464, 25: 448, 26: 436, 27: 428, 28: 423 };
  const DIGIT = { 13: 3, 14: 4.042, 15: 4.53, 16: 4.824, 17: 5.074, 18: 5.272, 19: 5.436 };
  const digit = (n) => DIGIT[n] ?? 6 - ((LAST_Y[n] ?? 421) - 421) / PITCH;
  const type = (c, n, fill, hard) => {
    const [SIZE, BASE, X, ls] = hard ? BLACK : PAPER, o = { w: 500, size: SIZE, ls, fill };
    K.text(c, TYPED.find(([k]) => n >= k)[1], X, BASE, o);
    if (n < 13) return;
    if (hard) {
      c.save();
      c.beginPath();
      c.rect(1200, 395, 720, 317);
      c.clip();
      K.text(c, "6", X + c.measureText("In 202").width, BASE + (6 - digit(n)) * PITCH, o);
      c.restore();
      return;
    }
    const p = digit(n), g = K.layer("roll"), f = g.createLinearGradient(0, 550 - 480, 0, 550 + 480);
    K.font(g, "g", 500, SIZE, ls);
    const x = X + g.measureText("In 202").width + 14;
    for (let d = Math.floor(p) - 1; d <= Math.ceil(p) + 1; d++) if (d >= 2 && d <= 6) {
      const y = BASE + (d - p) * 385.1, lean = hard ? 0 : 0.22 * Math.max(0, d - p) ** 2;
      g.save();
      g.transform(1, 0, lean, 1, -lean * (y - 150) + 110 * lean, 0);
      K.text(g, String(d), x, y, o);
      g.restore();
    }
    for (const [s, a] of [[0, 0], [0.17, 0.12], [0.33, 0.62], [0.46, 0.96], [0.54, 0.96], [0.67, 0.72], [0.83, 0.18], [1, 0]]) f.addColorStop(s, `rgba(0,0,0,${a})`);
    g.globalCompositeOperation = "destination-in";
    g.fillStyle = f;
    g.fillRect(0, 0, 1920, 1080);
    c.drawImage(g.canvas, 0, 0);
    if (n >= 17 && n < 20) K.text(c, "_", x + 0.602 * SIZE - 17.2, BASE - 7.7, o);
  };
  const GRID = [18.98, 969.6, 545.4];
  // Cubic screen-to-type map with terms 1, y, y2, y3, x, xy, xy2, x2, x2y, x3, fitted to the glyph outlines; the shot creeps in by z.
  const BULGE = [-0.00181, -0.00355, 0.05911, 0.60673, 0.99859, 0.0011, 0.5167, 0.0048, -0.00701, -0.01774, 0.00075, 0.98616, -0.02002, 0.50955, 0.00088, -0.01705, -0.02543, -0.00381, 0.09491, -0.00743];
  const DEGREE = [0, 1, 2, 3, 1, 2, 3, 2, 3, 3];
  // Paper brightness as a sixth-order polynomial of screen position, terms ordered x^i y^j.
  const SHADE = [233.9, 1.8, -14.0, -4.0, 5.9, 2.8, -17.0, -1.3, 3.2, 9.6, -4.6, -9.9, -1.5, -9.7, -1.4, 29.7, 7.2, -14.8, 2.7, -8.0, -12.3, -2.8, 29.6, 8.8, -29.5, 4.7, -4.4, -33.0];
  let paper;
  const shade = () => {
    if (paper) return paper;
    paper = K.canvas(96, 54);
    const c = paper.getContext("2d"), id = c.createImageData(96, 54);
    for (let v = 0; v < 54; v++) for (let u = 0; u < 96; u++) {
      const x = (u - 47.5) / 48, y = (v - 26.5) / 27;
      let s = 0, k = 0;
      for (let i = 0; i < 7; i++) for (let j = 0; j < 7 - i; j++) s += SHADE[k++] * x ** i * y ** j;
      s /= 0.905;
      id.data.set([s, s, s, 255], (v * 96 + u) * 4);
    }
    c.putImageData(id, 0, 0);
    return paper;
  };
  K.scene(1, 19, (c, n) => {
    c.reset();
    type(c, n, INK);
    const z = 0.96096 + 0.0042 * (n - 12);
    const type3 = G.run("poly", G.up("stage", c.canvas), { q: BULGE.map((k, i) => k * z ** -DEGREE[i % 10]), ba: 0 });
    const net = G.run("net", G.up("paper", shade()), { cell: [GRID[0], GRID[0]], org: GRID.slice(1), lens: LOOK.CURVE, lw: 1.9, k: 0.75, flipd: 0 });
    return LOOK.scan(G.run("over", [net, type3]));
  });

  // Traced overlay graphics, one outline set per ink, back to front.
  K.scene(20, 37, (c, n) => {
    const q = typeof SHAPES[n] === "number" ? SHAPES[SHAPES[n]] : SHAPES[n];
    [[1, "#dc2b4a"], [0, "#fff"], [1, "#dc2b4a"], [2, "#1f1"]].forEach(([i, ink]) => {
      c.fillStyle = ink;
      c.fill(LOOK.unpack(q[i]), "evenodd");
    });
  });
})();
