const p=require('puppeteer-core'),fs=require('fs');const [,,port,out,...fr]=process.argv;
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await p.launch({executablePath:process.env.HOME+'/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-158.0.8127.107/chrome-headless-shell-mac-arm64/chrome-headless-shell'});
const g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));g.on('console',m=>{if(m.type()=='error')console.log('CON',m.text())});await g.setViewport({width:1920,height:1080});await g.goto(`http://127.0.0.1:${port}/index.html`);
await g.evaluate(async()=>{await window.__hf?.buildReady?.film;for(const f of ['SF Display','Source Code'])await document.fonts.load('400 20px "'+f+'"')});
if(process.env.HIDE)await g.addStyleTag({content:process.env.HIDE+'{display:none!important}'});const L=[];for(const a of fr){const [r,s]=a.split(':');const [x,y]=r.split('-').map(Number);for(let n=x;n<=(y||x);n+=+(s||1))L.push(n)}
for(const n of L){await g.evaluate(n=>new Promise(r=>{const t=(n-1)/30;window.__timelines.velotile.seek(t);document.querySelectorAll('.clip').forEach(c=>{const s=+c.dataset.start,d=+c.dataset.duration;c.style.visibility=t>=s-.002&&t<s+d-.002?'visible':'hidden'});requestAnimationFrame(()=>requestAnimationFrame(r))}),n);
await g.screenshot({type:'jpeg',quality:93,path:`${out}/${String(n).padStart(4,'0')}.jpg`})}
await b.close()})()
