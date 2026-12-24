// node tools/shot.mjs <outdir> f1 f2-f3:step ...   (render frames of the project through the same scene files)
import {createRequire} from 'module';import fs from 'fs';import path from 'path';import http from 'http';import os from 'os';
const root=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
const pp=createRequire(fs.realpathSync(root+'/ref')+'/../node/x.js')('puppeteer-core');
const [,,out,...a]=process.argv;let fr=[];for(const p of a){const m=p.match(/^(\d+)-(\d+)(?::(\d+))?$/);if(m)for(let i=+m[1];i<=+m[2];i+=+(m[3]||1))fr.push(i);else fr.push(+p)}
fs.mkdirSync(out,{recursive:true});
const mt={html:'text/html',js:'text/javascript',otf:'font/otf',ttf:'font/ttf',png:'image/png',webp:'image/webp',jpg:'image/jpeg',mp4:'video/mp4',svg:'image/svg+xml'};
const srv=http.createServer((q,s)=>{const f=root+decodeURIComponent(q.url.split('?')[0]);if(!fs.existsSync(f)){s.writeHead(404);return s.end()}const st=fs.statSync(f),r=/bytes=(\d+)-(\d*)/.exec(q.headers.range||''),h={'content-type':mt[f.split('.').pop()]||'',"accept-ranges":"bytes"};if(r){const b=+r[1],e=r[2]?+r[2]:st.size-1;s.writeHead(206,{...h,'content-range':`bytes ${b}-${e}/${st.size}`,'content-length':e-b+1});fs.createReadStream(f,{start:b,end:e}).pipe(s)}else{s.writeHead(200,{...h,'content-length':st.size});fs.createReadStream(f).pipe(s)}}).listen(0);
const port=srv.address().port,exe=fs.readdirSync(os.homedir()+'/.cache/hyperframes/chrome/chrome-headless-shell').map(d=>`${os.homedir()}/.cache/hyperframes/chrome/chrome-headless-shell/${d}/chrome-headless-shell-mac-arm64/chrome-headless-shell`)[0];
const b=await pp.launch({executablePath:exe,headless:'shell',args:['--force-color-profile=srgb','--font-render-hinting=none']});
const N=Math.min(5,Math.ceil(fr.length/4)),q=[...fr];
await Promise.all([...Array(N)].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&!/404/.test(m.text())&&console.log(m.text()));
await p.setViewport({width:1920,height:1080});await p.goto(`http://localhost:${port}/index.html`);
await p.evaluate(async()=>{ // stand-in for the HyperFrames mount: inline each scene, run its script, seek its timeline
  window.H=[];for(const h of document.querySelectorAll('[data-composition-src]')){const t=await(await fetch('/'+h.dataset.compositionSrc)).text();const d=new DOMParser().parseFromString(t,'text/html').querySelector('template');h.style.cssText='position:absolute;inset:0;overflow:hidden';const ss=[...d.content.querySelectorAll('script')].map(s=>(s.remove(),s.textContent));h.append(document.importNode(d.content,true));for(const s of ss){const n=document.createElement('script');n.textContent=s;h.append(n)}H.push(h)}
  await document.fonts.ready;for(const f of document.fonts)try{await f.load()}catch{}
  await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));
  window.seek=async f=>{const t=f/30;for(const h of H){const s=+h.dataset.start,d=+h.dataset.duration,on=t>=s-1e-4&&t<s+d-1e-4;h.style.display=on?'':'none';if(!on)continue;const tl=window.__timelines[h.dataset.compositionId];tl.time(0,true);tl.time(t-s+1e-5,true);
    for(const v of h.querySelectorAll('video')){if(v.readyState<1)await new Promise(r=>{v.onloadedmetadata=r;setTimeout(r,9000)});const vs=+v.dataset.start,vd=+v.dataset.duration,o=t-s>=vs-1e-4&&t-s<vs+vd-1e-4;v.style.visibility=o?'':'hidden';if(o){const T=t-s-vs+(+v.dataset.mediaStart||0)+.012;if(Math.abs(v.currentTime-T)>.001){await new Promise(r=>{let n=0;const k=()=>++n==2&&r();v.onseeked=k;v.requestVideoFrameCallback(k);v.currentTime=T;setTimeout(r,4000)});if(v.seeking||v.readyState<2)console.error("video not ready "+f+" "+v.readyState+" "+v.src)}}}}
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}});
while(q.length){const f=q.shift();await p.evaluate(f=>seek(f),f);await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.png`})}}));
await b.close();srv.close();
