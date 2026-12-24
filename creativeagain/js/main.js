(() => {
  const FPS = 30, LAST = 545;
  const ready = Promise.all([
    ...["Geist VF", "Inter Tight VF", "Inter VF", "Inter Text VF", "Arimo VF", "Source Serif VF"].map((f) => document.fonts.load(`500 40px '${f}'`)),
    ...Object.values(K.images).map((a) => a.ok),
  ]);
  let built = false;
  ready.then(() => { built = true; });
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
  function drawFrame(n) {
    const s = SCENES.find((q) => n >= q.from && n <= q.to);
    G.begin();
    G.n = n;
    const c = K.layer("stage");
    c.fillStyle = (s && s.bg) || "#000";
    c.fillRect(0, 0, 1920, 1080);
    G.show((s && s.draw(c, n)) || G.up("stage", c.canvas));
  }
  window.drawFilmFrame = async (n) => { await ready; drawFrame(n); };
  const at = (t) => Math.min(LAST, Math.max(1, Math.floor(t * FPS + 0.02) + 1));
  let wanted = 1;
  window.addEventListener("hf-seek", (e) => {
    const n = (wanted = at(e.detail.time));
    if (built) return drawFrame(n);
    const job = ready.then(() => { if (wanted === n) drawFrame(n); });
    if (e.detail.waitUntil) e.detail.waitUntil(job);
  });
  ready.then(() => drawFrame(wanted));
  const tl = gsap.timeline({ paused: true });
  tl.to({}, { duration: LAST / FPS });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
})();
