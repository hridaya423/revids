(() => {
  const FPS = 60, LAST = 4028;
  const c = document.getElementById("film").getContext("2d");
  const fonts = ["400 20px InterT", "500 20px InterT", "600 20px InterT", "400 20px InterD", "300 20px InterD", "400 20px GMono"].map((f) => document.fonts.load(f));
  const ready = Promise.all([...fonts, ...K.pending]);
  let built = false;
  ready.then(() => { built = true; });
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.film = ready;
  function drawFrame(n) {
    const s = SCENES.find((q) => n >= q.from && n <= q.to);
    c.reset(); c.fillStyle = K.PAPER; c.fillRect(0, 0, 1920, 1080);
    if (s) s.draw(c, n);
  }
  window.drawFilmFrame = async (n) => { await ready; drawFrame(n); };
  const at = (t) => Math.min(LAST, Math.max(0, Math.floor(t * FPS + 0.01)));
  let wanted = 0;
  window.addEventListener("hf-seek", (e) => {
    const n = (wanted = at(e.detail.time));
    if (built) return drawFrame(n);
    const job = ready.then(() => { if (wanted === n) drawFrame(n); });
    if (e.detail.waitUntil) e.detail.waitUntil(job);
  });
  ready.then(() => drawFrame(wanted));
  const tl = gsap.timeline({ paused: true });
  tl.to({}, { duration: 67.15 });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
})();
