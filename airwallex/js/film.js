/* Drives one SVG scene from its measured motion tracks.
 *
 * Track formats (frame numbers count from the scene's first frame, values hold until the next key):
 *   move: { elementId: [[frame, x, y, scaleX, scaleY?, rotationDeg?] | [frame, null], ...] }
 *   attr: { elementId: { attribute: [[frame, value | null], ...] } }
 *   cels: { pathId: [[frame, "path data" | null], ...] }
 *   lens: { pathId: [[frame, x, y, scale, k], ...] }   the path is placed, then bent by the lens
 *   dash: { pathId: [[frame, axis, position, width, period, dash, phase, k], ...] }   a full-frame dashed line, bent by the lens
 * A null key hides the element. */
window.Film = (() => {
  const FPS = 25;
  const scenes = {};
  const held = (keys, f) => {
    let lo = 0, hi = keys.length - 1, k = -1;
    while (lo <= hi) {
      const m = (lo + hi) >> 1;
      if (keys[m][0] <= f) { k = m; lo = m + 1; } else hi = m - 1;
    }
    return k;
  };
  // Bulge lens centred on the frame: a point at radius r lands at atan(k r) / k.
  const bend = (x, y, k) => {
    const dx = x - 960, dy = y - 540, r = Math.hypot(dx, dy);
    const m = r < 1e-6 || !k ? 1 : Math.atan(r * k) / (k * r);
    return `${(960 + dx * m).toFixed(2)} ${(540 + dy * m).toFixed(2)}`;
  };
  const bentPath = (d, [, x, y, s, k]) => d.replace(/(-?[\d.]+) (-?[\d.]+)/g, (_, a, b) => bend(x + a * s, y + b * s, k));
  const bentDashes = ([, axis, pos, , period, dash, phase, k]) => {
    const from = -400, to = axis ? 1480 : 2320, at = (t) => (axis ? bend(pos, t, k) : bend(t, pos, k));
    let d = "";
    for (let t = phase + Math.ceil((from - phase) / period) * period; t < to; t += period) d += `M${at(t)}L${at(t + dash / 2)}L${at(t + dash)}`;
    return d;
  };
  function scene(id, frames, { move = {}, attr = {}, cels = {}, lens = {}, dash = {} }) {
    const root = [...document.querySelectorAll("svg[data-scene]")].find((svg) => svg.dataset.scene === id);
    const el = (name) => root.querySelector("#" + name);
    const ops = [];
    const op = (name, keys, apply) => {
      const node = el(name);
      let last = -2;
      ops.push((f) => {
        const k = held(keys, f);
        if (k === last) return;
        last = k;
        const v = k < 0 ? null : keys[k];
        apply(node, v && v[1] !== null ? v : null);
      });
    };
    const show = (node, on) => node.setAttribute("display", on ? "inline" : "none");
    for (const [name, keys] of Object.entries(move)) op(name, keys, (node, v) => {
      show(node, v);
      if (v) node.setAttribute("transform", `translate(${v[1]} ${v[2]})${v[5] ? ` rotate(${v[5]})` : ""} scale(${v[3] ?? 1} ${v[4] ?? v[3] ?? 1})`);
    });
    for (const [name, keys] of Object.entries(cels)) op(name, keys, (node, v) => {
      show(node, v);
      if (v) node.setAttribute("d", v[1]);
    });
    for (const [name, keys] of Object.entries(lens)) {
      const flat = el(name).getAttribute("d");
      op(name, keys, (node, v) => { show(node, v); if (v) node.setAttribute("d", bentPath(flat, v)); });
    }
    for (const [name, keys] of Object.entries(dash)) op(name, keys, (node, v) => {
      show(node, v);
      if (v) { node.setAttribute("d", bentDashes(v)); node.setAttribute("stroke-width", v[3]); }
    });
    for (const [name, set] of Object.entries(attr)) for (const [key, keys] of Object.entries(set)) op(name, keys, (node, v) => {
      if (v) node.setAttribute(key, v[1]); else node.removeAttribute(key);
    });
    const draw = (f) => { for (const o of ops) o(f); };
    scenes[id] = draw;
    const lead = Number(document.getElementById(id)?.dataset.lead ?? 0);
    const clock = { t: 0 };
    const tl = gsap.timeline({ paused: true });
    tl.to(clock, {
      t: frames / FPS, duration: frames / FPS, ease: "none",
      onUpdate: () => draw(Math.min(frames - 1, Math.max(0, Math.ceil((clock.t - lead) * FPS - 0.05)))),
    });
    draw(0);
    window.__timelines = window.__timelines || {};
    window.__timelines[id] = tl;
  }
  return { scene, scenes };
})();
