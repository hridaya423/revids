(() => {
  const LINE = "Most of them will fail.";
  const paths = (c, code) => {
    c.beginPath();
    if (code) for (const part of code.split(";")) {
      const d = part.split(",");
      let x = 0, y = 0;
      for (let i = 0; i < d.length; i += 2) {
        x += +d[i] / 2;
        y += +d[i + 1] / 2;
        i ? c.lineTo(x + 0.5, y + 0.5) : c.moveTo(x + 0.5, y + 0.5);
      }
      c.closePath();
    }
  };
  LOOK.label = (x, line, o) => {
    const c = K.layer("label"), count = o.count ?? line.length;
    K.font(c, "g", o.w, 100);
    const at = [...line].map((g, i) => c.measureText(line.slice(0, i + 1)).width - c.measureText(g).width);
    c.fillStyle = o.fill || "#fff";
    [...line].forEach((g, i) => {
      if (i >= count) return;
      c.globalAlpha = Math.min(1, count - i);
      c.setTransform(o.size / 100, 0, 0, (o.size * o.tall) / 100, o.x + (at[i] * o.size) / 100 + (o.dx ? o.dx[i] : 0), o.y);
      c.fillText(g, 0, 0);
    });
    return G.run(o.blend || "over", [x, G.run("defocus", G.up("label", c.canvas), { c: [960, 540], m: [o.soft, 0, 1, 1] })]);
  };
  LOOK.trace = (c, n, ink = "#e2e1e2") => {
    const [white, teal, dash] = TRACE[n];
    paths(c, white);
    c.fillStyle = ink;
    c.fill("evenodd");
    paths(c, dash);
    c.fillStyle = "#6f6f6f";
    c.fill();
    paths(c, teal);
    c.fillStyle = "#2fb7a6";
    c.fill("evenodd");
  };
  const atlas = Object.fromEntries(Object.keys(CELLS).map((k) => [k, [K.image(`assets/cells/${k}.webp`), K.image(`assets/cells/${k}-g.png`)]]));
  const eye = Object.fromEntries([200, 202, 204, 205, 206, 207, 208, 209, 210, 212, 214].map((n) => [n, K.image(`assets/eye/${n}.webp`)]));
  LOOK.FLAT = Array(10).fill(0);
  LOOK.cells = (key, n, o = {}) => {
    const q = CELLS[key], v = q.lens && q.lens[n];
    if (v) o = { cell: [v[0], v[0]], org: [v[1], v[2]], lens: v.length > 5 ? v.slice(3) : LOOK.FLAT, ...o };
    return G.run("cells", atlas[key].map((a) => G.exact(a.im)), { cell: [q.cell, q.cell], org: [0, 0], lens: LOOK.FLAT, grid: q.grid, at: q.at[n], lw: q.lw, gain: 1, base: 0.03, flipd: 0, soft: 0, ...o });
  };
  const DOTS = { 168: [[961, 489]], 169: [[946, 478]], 170: [[92, 364], [954, 508], [193, 681]], 171: [[954, 577]], 172: [[38, 392], [954, 508], [233, 722], [1642, 1036], [1915, 1038]], 173: [[186, 447], [954, 555]], 174: [[5, 444], [954, 508], [212, 728]], 178: [[954, 508], [191, 734]], 179: [[954, 508], [169, 740]], 180: [[954, 508], [196, 763]] };
  K.scene(168, 180, (c, n) => {
    c.fillStyle = "#020202";
    c.fillRect(0, 0, 1920, 1080);
    LOOK.trace(c, n);
    c.fillStyle = "#c41fc4";
    for (const [x, y] of DOTS[n] || [[954, 508], [212, 728]]) { c.beginPath(); c.ellipse(x, y, x === 954 || x === 961 ? 7 : 6, x === 954 || x === 961 ? 7 : 4.6, 0, 0, 7); c.fill(); }
    return LOOK.lines(G.up("stage", c.canvas), { amp: 0.07 });
  });
  const TYPED = { 192: 2, 194: 4, 196: 7, 198: 10, 199: 11, 200: 12, 201: 14, 202: 15, 203: 17, 204: 17, 205: 19, 206: 20.5, 207: 22 };
  K.scene(181, 222, (c, n) => {
    let x = eye[n] ? G.still(eye[n].im) : LOOK.cells("b", n);
    if (n >= 219 && n <= 221) {
      const k = K.layer("typed");
      LOOK.trace(k, n, n === 221 ? "#a9a9a9" : "#dedede");
      x = G.run("over", [x, G.up("typed", k.canvas)]);
    }
    const count = TYPED[n] || (n >= 208 && n <= 216 ? LINE.length : 0);
    if (count) x = LOOK.label(x, LINE, { count, w: 580, size: 102.2, tall: 0.995, x: 434.1, y: 575.7, soft: 0.5, fill: "#d4d5d9" });
    return LOOK.lines(x);
  });
})();
