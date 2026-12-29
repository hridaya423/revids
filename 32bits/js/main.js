(() => {
  const FPS = 12, LAST = 366, c = document.getElementById("film").getContext("2d");
  const ready = (async () => { let k = 0; while (k < K.pending.length) { k = K.pending.length; await Promise.all(K.pending); } })();
  let built = false, wanted = 1;
  ready.then(() => { built = true; });
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
  window.drawFilmFrame = async (n) => { await ready; K.drawFrame(c, n); };
  // HyperFrames floors seek times to a 1/30 s grid, which can land a 12 fps frame up to 0.4 frames early.
  const at = (t) => Math.min(LAST, Math.max(1, Math.floor(t * FPS + 0.45) + 1));
  window.addEventListener("hf-seek", (e) => {
    const n = (wanted = at(e.detail.time));
    if (built) return K.drawFrame(c, n);
    const job = ready.then(() => { if (wanted === n) K.drawFrame(c, n); });
    if (e.detail.waitUntil) e.detail.waitUntil(job);
  });
  ready.then(() => K.drawFrame(c, wanted));
  const tl = gsap.timeline({ paused: true });
  tl.to({}, { duration: LAST / FPS });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
})();
