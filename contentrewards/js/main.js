(() => {
  const FPS = 24, LAST = 617;
  const stage = document.createElement("canvas");
  stage.width = 1920;
  stage.height = 1080;
  const c = stage.getContext("2d", { willReadFrequently: false });
  const ready = Promise.all([
    ...["500 40px 'Geist VF'", "600 40px 'Inter Tight VF'", "500 40px 'Inter VF'", "400 40px 'Inter Text VF'"].map((f) => document.fonts.load(f)),
    ...SCENE_ASSETS.map((a) => a.load),
    ...[...new Set(Object.values(K.dep).flat())].map((src) => K.image(src).ok),
  ]);
  let built = false;
  ready.then(() => { built = true; });
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
  function drawFrame(n) {
    const s = SCENES.find((q) => n >= q.from && n <= q.to);
    c.reset();
    c.fillStyle = (s && s.bg) || "#020201";
    c.fillRect(0, 0, 1920, 1080);
    const fx = (s && s.draw(c, n)) || [];
    runFx(stage, n, [...fx, ["grain", (s && s.grain) ?? 0.5, (s && s.chroma) ?? 0.3]]);
  }
  window.drawFilmFrame = async (n) => { await ready; drawFrame(n); };
  // The HyperFrames 0.8 runtime floors seek times to a 1/30 s grid, which puts a 24 fps frame up to 0.6 frames early.
  const at = (t) => Math.min(LAST, Math.max(1, Math.floor(t * FPS + 0.61) + 1));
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
