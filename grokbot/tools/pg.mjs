import {createRequire} from 'module';import fs from 'fs';import path from 'path';
const root=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
const req=createRequire(fs.realpathSync(root+'/ref')+'/../node/x.js');const pp=req('puppeteer-core');
const [,,file,out,w=1500,h=1000]=process.argv;
const b=await pp.launch({executablePath:process.env.CHROME,headless:'shell',args:['--allow-file-access-from-files']});
const p=await b.newPage();await p.setViewport({width:+w,height:+h});await p.goto('file://'+path.resolve(file));await new Promise(r=>setTimeout(r,700));await p.screenshot({path:out});await b.close();
