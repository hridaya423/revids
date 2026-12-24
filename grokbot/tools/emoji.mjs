import {createRequire} from 'module';import fs from 'fs';import path from 'path';import os from 'os';
const root=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');const pp=createRequire(fs.realpathSync(root+'/ref')+'/../node/x.js')('puppeteer-core');
const d=os.homedir()+'/.cache/hyperframes/chrome/chrome-headless-shell/',exe=d+fs.readdirSync(d)[0]+'/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const b=await pp.launch({executablePath:exe,headless:'shell'}),p=await b.newPage();await p.setViewport({width:400,height:400});
for(const [n,e] of Object.entries({heart:'❤️',phones:'🎧',thumb:'👍',rocket:'🚀',hundred:'💯',goat:'🐐'})){await p.setContent(`<body style="margin:0;background:transparent"><div style="font:256px/400px 'Apple Color Emoji';width:400px;text-align:center">${e}</div>`);await p.screenshot({path:`${root}/assets/emoji/${n}.png`,omitBackground:true})}
await b.close();
