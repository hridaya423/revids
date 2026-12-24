// node tools/shot.mjs <outdir> <frames...>   frames: n | a-b | a-b:step    renders with all scene files, or just --only s03[,s04]
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import puppeteer from "puppeteer-core";
const args = process.argv.slice(2), oi = args.indexOf('--only'), only = oi >= 0 ? args.splice(oi, 2)[1].split(',') : null; const [out, ...spec] = args, root = path.resolve(import.meta.dirname, ".."); fs.mkdirSync(out, { recursive: true });
const frames = spec.flatMap((s) => { const m = /^(\d+)(?:-(\d+)(?::(\d+))?)?$/.exec(s); if (!m) throw new Error("bad frame spec " + s); const r = []; for (let i = +m[1]; i <= +(m[2] ?? m[1]); i += +(m[3] ?? 1)) r.push(i); return r; });
const T = { ".html": "text/html", ".js": "text/javascript", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".ttf": "font/ttf", ".m4a": "audio/mp4", ".json": "application/json" };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname)); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } if (only && p.endsWith('index.html')) { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(fs.readFileSync(p, 'utf8').replace(/ *<script src="js\/(s\d\d)\.js"><\/script>\n/g, (m, id) => (only.includes(id) ? m : ''))); } r.writeHead(200, { "content-type": T[path.extname(p)] ?? "application/octet-stream" }); fs.createReadStream(p).pipe(r); }).listen(0, "127.0.0.1"); await new Promise((r) => srv.once("listening", r));
// At most 3 browsers at once across parallel sessions.
const slots = path.join(root, 'out', '.slots'); fs.mkdirSync(slots, { recursive: true }); let slot;
while (!slot) { for (const i of [0, 1, 2]) { const f = path.join(slots, String(i)); try { fs.writeFileSync(f, String(process.pid), { flag: 'wx' }); slot = f; break; } catch { try { process.kill(+fs.readFileSync(f, 'utf8'), 0); } catch (e) { if (e.code === 'ESRCH') fs.rmSync(f, { force: true }); } } } if (!slot) await new Promise((r) => setTimeout(r, 250)); }
process.on('exit', () => fs.rmSync(slot, { force: true }));
const exe = fs.globSync(os.homedir() + "/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell")[0];
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--enable-gpu", "--use-angle=metal", "--ignore-gpu-blocklist"] });
let bad = 0;
await Promise.all(Array.from({ length: Math.min(3, frames.length) }, async () => {
  const p = await b.newPage(); p.on("pageerror", (e) => { console.error("PAGE ERROR", e.message); bad = 1; }); p.on("response", (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) { console.error("404", r.url()); bad = 1; } });
  await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  while (frames.length) { const n = frames.shift(); try { const d = await p.evaluate(async (n) => { await window.drawFilmFrame(n); return document.getElementById("film").toDataURL("image/png"); }, n); fs.writeFileSync(path.join(out, String(n).padStart(4, "0") + ".png"), Buffer.from(d.slice(22), "base64")); } catch (e) { console.error("FRAME", n, e.message.split("\n")[0]); bad = 1; } }
}));
await b.close(); srv.close(); process.exit(bad);
