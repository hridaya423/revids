const WIDTH = 1920, HEIGHT = 1080, INK = '#1a1815', PAPER = '#efede6', WHITE = '#fffdf5';
const mix = (a, b, t) => a + (b - a) * t;
const clamp = v => Math.min(1, Math.max(0, v));
const ramp = (t, a, z) => clamp((t - a) / (z - a));
const smooth = (t, a, z) => { const q = ramp(t, a, z); return q * q * (3 - 2 * q); };
const ease = (t, a, z) => { const q = ramp(t, a, z); return q * q * q * (10 + q * (-15 + 6 * q)); };
const out = (t, a, z) => 1 - (1 - ramp(t, a, z)) ** 3;
function layer(w = WIDTH, h = HEIGHT, alpha = true) {
  const surface = document.createElement('canvas');
  surface.width = w; surface.height = h;
  return surface.getContext('2d', { alpha });
}
function fill(ctx, color) {
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
}
function field(ctx, x, y, w, h, rgb, alpha, core = 0) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.translate(x, y); ctx.scale(w, h);
  const shade = ctx.createRadialGradient(0, 0, core, 0, 0, 1);
  shade.addColorStop(0, 'rgba(' + rgb + ',' + alpha + ')');
  shade.addColorStop(.59, 'rgba(' + rgb + ',' + alpha * .39 + ')');
  shade.addColorStop(1, 'rgba(' + rgb + ',0)');
  ctx.fillStyle = shade;
  ctx.fillRect(-1, -1, 2, 2);
  ctx.restore();
}
function poly(ctx, points, color) {
  ctx.beginPath();
  for (const [x, y] of points) ctx.lineTo(x, y);
  ctx.closePath();
  if (color) { ctx.fillStyle = color; ctx.fill(); }
}
function dot(ctx, x, y, r, color) {
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
}
function seeded(seed) {
  return () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}
