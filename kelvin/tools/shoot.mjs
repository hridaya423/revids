// Shoot film frames on the GPU: node shoot.mjs outDir "100,120-140/5" [pages]
import {verify} from "./verify.mjs";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import pp from "puppeteer-core";
const [, , out, spec, pages = "1", size = "1920"] = process.argv;
const root = path.resolve(import.meta.dirname, "..");
const frames = spec.split(",").flatMap((s) => { const m = s.match(/^(\d+)(?:-(\d+))?(?:\/(\d+))?$/), r = []; for (let i = +m[1]; i <= +(m[2] || m[1]); i += +(m[3] || 1)) r.push(i); return r; });
const mime = { html: "text/html", js: "text/javascript", json: "application/json", svg: "image/svg+xml", png: "image/png", jpg: "image/jpeg", woff2: "font/woff2", m4a: "audio/mp4" };
const srv = http.createServer((request, response) => {
  const file = request.url.split("?")[0];
  if (!/^\/(index\.html|(?:assets|js)\/[a-zA-Z0-9_./-]+)$/.test(file) || file.includes("..")) {
    response.writeHead(404).end();
    return;
  }
  fs.readFile(path.join(root, file), (error, data) => {
    response.writeHead(error ? 404 : 200, {"Content-Type": mime[file.split(".").pop()] || "application/octet-stream"});
    response.end(error ? "" : data);
  });
}).listen(0, "127.0.0.1");
await new Promise((ready)=>srv.once("listening", ready));
const port = srv.address().port, exe = process.env.CHROME || ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find((f) => fs.existsSync(f));
fs.mkdirSync(out, { recursive: true });
const br = await pp.launch({ executablePath: exe, headless: true, args: [`--use-angle=${process.env.ANGLE || "d3d11"}`, "--enable-gpu","--disable-background-timer-throttling","--disable-renderer-backgrounding","--disable-backgrounding-occluded-windows", "--force_high_performance_gpu", "--ignore-gpu-blocklist", "--force-color-profile=srgb"], protocolTimeout: 600000 });
const t0 = Date.now(), jpg = !process.env.PNG; let k = 0;
await Promise.all(Array.from({ length: +pages }, async (_, w) => {
  const p = await br.newPage(); p.on("console", (m) => { if (m.type() === "error" || m.type() === "warn") console.log("page:", m.text()); }); p.on("pageerror", (e) => console.log("ERR", e.message));
  await p.setViewport({ width: 1920, height: 1080 }); await p.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
  if (!w) console.log(await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2", { powerPreference: "high-performance" }), e = g.getExtension("WEBGL_debug_renderer_info"); return g.getParameter(e.UNMASKED_RENDERER_WEBGL); }));
  if (!w && process.env.VERIFY) {
    const report = await verify(p,root);
    fs.writeFileSync(process.env.VERIFY,JSON.stringify(report,null,2)+"\n");
    console.log(JSON.stringify(report).slice(-636));
  }
  const part = frames.filter((_, i) => Math.floor(i / Math.ceil(frames.length / +pages)) === w);
  for (const n of part) {
    const d = await p.evaluate(async (n, jpg, size) => { await window.__film(n / 25); let c = document.getElementById("film"); if (size !== 1920) { const s = new OffscreenCanvas(size, size * 9 / 16), x = s.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(c, 0, 0, s.width, s.height); const b = new Uint8Array(await (await s.convertToBlob({ type: jpg ? "image/jpeg" : "image/png", quality: 0.94 })).arrayBuffer()); let o = ""; for (let i = 0; i < b.length; i += 32768) o += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(o); } return c.toDataURL(jpg ? "image/jpeg" : "image/png", 0.96).split(",")[1]; }, n, jpg, +size).catch((e) => (console.log("FAIL", n, e.message.split("\n")[0]), null));
    if (d) { fs.writeFileSync(`${out}/${String(n).padStart(4, "0")}.${jpg ? "jpg" : "png"}`, Buffer.from(d, "base64")); k++; }
  }
}));
console.log(k, "frames", ((Date.now() - t0) / 1000).toFixed(1) + "s"); await br.close(); srv.close();
if(k!==frames.length)throw Error("Incomplete frame set");
