(() => {
  const T = window.TRACKS || {}, B = window.BOTS || {};
  const at = (t, f) => t.v[Math.max(0, Math.min(t.v.length - 1, f - t.a))];
  const NS = "http://www.w3.org/2000/svg";
  const RT = (window.RT = {
    T, B, at,
    has: (t, f) => f >= t.a && f < t.a + t.v.length,
    /* place a layer authored in reference-frame pixels at its measured position */
    cam(el, name, f) { const [s, x, y] = at(T[name], f); el.style.transform = `translate(${x}px,${y}px) scale(${s})`; },
    show(el, on) { el.style.display = on ? "" : "none"; },
    val(k, f) { // keyframes [[frame,value],...], linear
      if (f <= k[0][0]) return k[0][1];
      for (let i = 1; i < k.length; i++) if (f <= k[i][0]) { const [a, u] = k[i - 1], [b, v] = k[i]; return u + ((v - u) * (f - a)) / (b - a); }
      return k[k.length - 1][1];
    },
    /* <g data-bot="name" data-fill data-eye data-ring> inside an svg */
    bot(g, f, name = g.dataset.bot) {
      const b = B[name]; let i = f - b.a, r = 0;
      if (i >= 0 && i < b.v.length) { while (b.v[i] === 1) i--; r = b.v[i]; }
      if (!g.firstChild) for (let n = 0; n < 2; n++) g.appendChild(document.createElementNS(NS, "path"));
      const [o, h] = g.children;
      g.setAttribute("transform", "scale(.1)");
      if (g._r === r) return; g._r = r;
      const ev = "even" in g.dataset; o.setAttribute("d", r ? r[0] + (ev ? r[1] || "" : "") : ""); h.setAttribute("d", (!ev && r && r[1]) || ""); if (ev) o.setAttribute("fill-rule", "evenodd");
      o.setAttribute("fill", g.dataset.fill); h.setAttribute("fill", g.dataset.eye || "#fdfdfd");
      if (g.dataset.ring) { o.setAttribute("stroke", "#fff"); o.setAttribute("stroke-width", 10 * g.dataset.ring); o.setAttribute("paint-order", "stroke"); o.setAttribute("stroke-linejoin", "round"); }
    },
    /* the call widget: card, bot, waveform, buttons and chat bubbles placed from measured boxes */
    widget(svg, name, f) {
      const o = at(T[name], f), q = (c) => svg.querySelector("." + c), set = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); };
      const [x, y, w] = o.card, h = o.card[3] || 238.6, r = svg.dataset.radius ? Math.max(+svg.dataset.radius, Math.min(h / 2, 118 - (h - 236))) : h / 2;
      const g = (d) => ({ x: x - d, y: y - d, width: w + 2 * d, height: h + 2 * d, rx: r + d }); set(q("card"), g(.8)); set(q("edge"), g(1.8));
      set(q("shade"), { x: x + 2, y: y + 28, width: w, height: h, rx: r }); q("shade").parentNode.style.clipPath = `inset(${y}px 0 0 ${x}px) view-box`; const c = q("clip"); if (c) set(c, { x, y, width: w, height: h, rx: r });
      const p = (c, d, m) => { if (m) q(c).setAttribute("transform", `translate(${m[0]} ${m[1]}) scale(.1)`); const e = q(c); if (e._d !== d) { e._d = d; e.setAttribute("d", d || ""); } };
      p("body", o.bot && o.bot[0]); p("eyes", o.bot && o.bot[1]); p("wave", o.wave); p("x", o.x, o.red);
      for (let i = 0; i < 3; i++) { const b = o.btn[i], e = q("b" + i); RT.show(e, b); if (b) set(e, { cx: b[0], cy: b[1], r: b[2] }); p("i" + i, b && o.ic[i], b); }
      RT.show(q("red"), o.red); if (o.red) set(q("red"), { cx: o.red[0], cy: o.red[1], r: o.red[2] });
      for (const k of ["bub", "gb"]) { const e = q(k); if (!e) continue; RT.show(e, o[k]); if (o[k]) e.setAttribute("transform", `translate(${o[k][0]} ${o[k][1]})`); }
    },
    /* dotted canvas drawn as round-capped dashes: track holds [pitch, x, y] */
    dots(el, name, f) {
      const [p, x, y] = at(T[name], f); let d = "";
      for (let v = y - Math.ceil(y / p) * p; v < 1086; v += p) d += `M${x - Math.ceil(x / p) * p} ${v}H1930`;
      el.setAttribute("stroke-dasharray", `0 ${p}`); el.setAttribute("d", d);
    },
    /* scene whose layers carry their own data: data-on="a-b[,c-d]" frames shown, data-cam="track", data-bot */
    auto(id, from, to, extra) {
      const root = document.getElementById(id), L = [...root.querySelectorAll("[data-on],[data-cam],[data-bot]")].map((e) => ({ e, on: e.dataset.on && e.dataset.on.split(",").map((r) => { const [a, b] = r.split("-"); return [+a, +(b || a)]; }), cam: e.dataset.cam, bot: e.dataset.bot }));
      for (const l of L) if (l.cam) { l.e.style.transformOrigin = "0 0"; l.e.style.transformBox = "view-box"; }
      RT.scene(id, from, to, (f) => {
        for (const l of L) {
          const on = !l.on || l.on.some(([a, b]) => f >= a && f <= b); if (l.on) RT.show(l.e, on);
          if (on && l.cam) RT.cam(l.e, l.cam, f); if (on && l.bot) RT.bot(l.e, f);
        }
        if (extra) extra(f);
      });
    },
    /* one paused timeline per scene; every seek redraws the exact source frame */
    scene(id, from, to, draw) {
      /* Skia snaps upright baselines to whole pixels; an invisible tilt keeps text on its measured sub-pixel line */
      document.getElementById(id).querySelectorAll("text[x][y]:not([transform])").forEach((e) => { e.setAttribute("transform", `rotate(.016 ${+e.getAttribute("x") + e.textContent.length * e.getAttribute("font-size") * .24} ${e.getAttribute("y")})`); });
      const tl = gsap.timeline({ paused: true }), n = to - from + 1; let last = -1;
      const p = { _f: 0, get f() { return this._f; }, set f(v) { this._f = v; const k = Math.min(to, from + Math.round(v)); if (k !== last) { last = k; draw(k); } } };
      tl.fromTo(p, { f: 0 }, { f: n, duration: n / 30, ease: "none", immediateRender: false }, 0);
      draw(from);
      (window.__timelines = window.__timelines || {})[id] = tl;
    },
  });
})();
