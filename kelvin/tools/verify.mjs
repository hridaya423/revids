import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'

export async function verify(page, root) {
  const read = name => JSON.parse(fs.readFileSync(path.join(root,'design',name+'.json'),'utf8'))
  const report = await page.evaluate(async () => {
    const need = (q,why) => {if(!q)throw Error(why)}
    await window.__film(0)
    const {list,camera,url} = SHOTS
    need(!document.querySelector('video'),'Embedded video')
    need(document.querySelector('audio').getAttribute('src')==='assets/kelvin.m4a','Original soundtrack')
    need(window.__timelines.main.duration()===72,'Timing')
    const words = TYPE.list.map(x=>x.t).join(' ').match(/[^?]+\?/g).map(x=>x.trim())
    const cues = TYPE.list.filter(x=>x.a<=239 && x.b>=208).map(x=>[x.t,x.a,x.b])
    const files = new Set(['print/day.jpg','print/cloud.jpg','print/night.jpg','brand/kelvin.svg','kelvin.m4a','still/paperA.jpg','still/paperB.jpg'])
    let count=0
    for(const e of list) {
      const s=e.s
      if(s.name==='ledwall') need(s.draw==='pulse' && !url(s,s.a),'Filmed LED shot')
      if(s.name==='sprint') need(s.plate==='check','Missing inspection')
      if(s.name==='board') need(s.plate==='link','Missing N1')
      if(s.name==='pour') need(s.plate==='bank' && s.matte==='caps-matte','Wrong foreground')
      for(let n=s.a;n<=s.b;n++) {
        need(n===count++,'Edit gap '+n)
        const image=url(s,n)
        if(image)files.add(image)
        if(s.matte)files.add('print/'+s.matte+'/'+String(n).padStart(4,'0')+'.png')
        const photo=BOOK.overlay(n)
        if(photo)files.add(photo)
        if(!image)continue
        for (const sub of [-.26,0,.26]) {
          const [scale,x,y,roll]=camera(e,n+sub)
          const sin=Math.abs(Math.sin(roll)),cos=Math.abs(Math.cos(roll))
          need(2*Math.abs(x)+(cos+sin*9/16)/scale<=1.000001 && 2*Math.abs(y)+(cos+sin*16/9)/scale<=1.000001,'Camera coverage '+n)
        }
      }
    }
    need(count===1800,'Frame count')
    need(![...files].some(f=>/(^|\/)(vials|pour|ledwall|macropad)(\/|$)/i.test(f)),'Retired plate')
    const r=document.createElement('canvas')
    r.width=1920;r.height=1080
    const g=r.getContext('2d',{willReadFrequently:true})
    const svg=new Image()
    svg.src='assets/brand/kelvin.svg'
    await svg.decode()
    g.drawImage(svg,960-640*1.17,540-130*1.17,1280*1.17,260*1.17)
    const ideal=g.getImageData(0,0,1920,1080).data
    const logos={}
    for(const n of [43,97,1720,1799]){
      g.drawImage(BOOK.draw(n),0,0)
      const q=g.getImageData(0,0,1920,1080).data
      let both=0,either=0
      for(let i=0;i<q.length;i+=4){
        const a=ideal[i+3]>=128,b=q[i]<128
        both+=Number(a&&b);either+=Number(a||b)
      }
      logos[n]=+(both/either).toFixed(6)
      need(logos[n]>.99,'Wordmark '+n+' coverage '+logos[n])
    }
    const carets=[0,1677].map(n=>{
      g.drawImage(BOOK.draw(n),0,0)
      const row=g.getImageData(794,540,44,1).data
      let width=0
      for(let i=0;i<row.length;i+=4)width+=Number(row[i]<128)
      need(width>=10&&width<=13,'Caret width '+width+' at '+n)
      return width
    })
    const power=canvas=>{
      g.clearRect(0,0,r.width,r.height);g.drawImage(canvas,0,0)
      const d=g.getImageData(550,300,800,400).data
      let k=0;for(let j=3;j<d.length;j+=4)k+=d[j]
      return k
    }
    const coverage=[]
    const bank=list.find(e=>e.s.name==='pour').s
    for(let n=772;n<=790;n++) {
      const unmasked=power(TYPE.draw(n,bank).cv)
      const matte=await ENGINE.image('assets/print/caps-matte/0'+n+'.png')
      const exposed=power(TYPE.draw(n,bank,matte).cv)
      coverage.push(+(exposed/unmasked).toFixed(4))
    }
    need(coverage.slice(0,15).every(x=>x>.99) && coverage.at(-1)<.01,'Title occlusion '+coverage)
    need(coverage.slice(15).every((x,i)=>x<coverage[14+i]),'Foreground passes backwards')
    const rings=[203,206,208,211,214,217,220,223].map(f=>{
      let sum=0,area=0
      for(const [x,y,b,g,r] of PULSE.drive(f)){
        const e=r+g+b
        sum+=Math.hypot(x,y)*e;area+=e
      }
      return [f,+(sum/area).toFixed(2)]
    })
    need(rings.every((v,i)=>!i||v[1]>rings[i-1][1]),'Pulse reversal '+rings)
    need(THREADS.length===5 && THREADS.every(t=>t.length===13 && t.every(line=>line.length===65 && line.every(Number.isFinite))),'Thread projections')
    const samples = [0,187,214,228,453,479,481,772,789,975,1511]
    const render=async n=>{
      await window.__film(n/25)
      g.drawImage(document.getElementById('film'),0,0,192,108)
      return g.getImageData(0,0,192,108).data
    }
    const reference=new Map()
    for(const n of samples) reference.set(n,await render(n))
    for(const n of samples.reverse()){
      const image=await render(n)
      need(reference.get(n).every((v,i)=>v===image[i]),'Unstable seek '+n)
    }
    return {words,cues,logos,carets,coverage,rings,stable:samples,count,files:[...files],edl:EDL}
  })
  assert.deepEqual(report.words,read('questions'))
  assert.deepEqual(report.cues,[['Do',208,219],['a million checks',220,231],['in a',232,239]])
  assert.deepEqual(report.edl,read('original'))
  for(const file of report.files) assert(fs.existsSync(path.join(root,'assets',file)),file)
  const {files,edl,...proof}=report
  proof.sourceFiles=files.length
  proof.shots=edl.length
  return proof
}
