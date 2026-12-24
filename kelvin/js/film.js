(() => {
  const {N}=ENGINE, {ss,lin,mix}=M;
  const load=(name)=>ENGINE.image('assets/'+name);
  const reel=SHOTS.list, fps=25;
  const gain={
    scope:t=>.42+2.5*ss(t,272,276)*(1+.74*Math.exp(-((t-279)**2)/6)),
    volcano:t=>1-.73*ss(t,916,937),
    desk:t=>1-.68*ss(t,841,845)
  };
  function sides(n){
    if(n>=98&&n<104)return [reel[1]];
    if(n>=202&&n<=223)return [reel[4]];
    const i=reel.findIndex(({s})=>n<=s.b),clip=reel[i];
    for(const [cut,index] of [[clip.i,i-1],[clip.o,i]]) {
      if(cut?.d>0&&Math.abs(n+.5-cut.at)<cut.d/2+.27)
        return [reel[index],reel[index+1],cut];
    }
    return [clip];
  }
  function share(cut,t){
    if(!cut)return 0;
    return ss(t+.5,cut.at-cut.d/2,cut.at+cut.d/2);
  }
  function grade(e,n) {
    if(!e)return [0,1,0,0];
    const {s}=e;
    return [(s.geo?0:s.gain)*(gain[s.name]?.(n)??1),s.sat,s.print||s.off||s.still?0:1,0];
  }
  function geometry(a,b,cut,shutter) {
    const wave=a.s.geo==='meander'||b?.s.geo==='meander';
    const layers=[],samples=wave?53:cut?31:17;
    for(const [incident,e] of [a,b].entries()){
      if(!e)continue;
      const steps=Array.from({length:samples},(_,i)=>SCENES.draw(e.s,shutter(i,samples)));
      const count=Math.max(...steps.map(s=>s.length));
      for(let k=0;k<count;k++){
        layers.push({keep:steps.find(s=>s[k])[k].keep,steps:steps.map((s,i)=>{
          if(!s[k])return null;
          const q=s[k], t=shutter(i,samples),m=share(cut,t);
          return {...q.cam,data:q.data,head:q.head||[0,1,1,0],c2:SHOTS.camera(e,t),w:(q.w??1)*(incident?m:1-m)};
        })});
      }
    }
    return layers;
  }
  const ready=Promise.all([
    ...['R0','Italic','Departure'].map(f=>document.fonts.load('42px '+f,'abc?')),
    fetch('assets/traces.json').then(r=>r.json()).then(SCENES.build),
    BOOK.init()
  ]);
  async function plate(e,n){
    if(!e)return null;
    if(e.s.draw&&e.s.draw!=='pulse')return INSERTS.draw(e.s.draw,n);
    const path=SHOTS.url(e.s,n);
    return path?load(path):null;
  }
  async function frame(time){
    await ready;
    const n=M.clamp(Math.round(time*fps),0,1799);
    const shutter=(i,k)=>n+((i+.5)/k-.5)*.52;
    const [a,b,cut]=sides(n);
    const current=b&&n>=cut.at?b.s:a.s;
    const pulse=current.draw==='pulse';
    const mat=current.matte?'print/'+current.matte+'/'+String(n).padStart(4,'0')+'.png':null;
    const stamp=BOOK.overlay(n);
    const [A,B,mask,board]=await Promise.all([plate(a,n),plate(b,n),mat&&load(mat),stamp&&load(stamp)]);
    for(let k=1;k<=3&&n+k<=1799;k++){
      const [first,second]=sides(n+k);
      for(const e of [first,second]){
        const path=e&&SHOTS.url(e.s,n+k);
        if(path)load(path).catch(()=>{});
      }
    }
    const title=TYPE.draw(n,current,mask);
    const paper=pulse?PULSE.draw(n,title?.cv):BOOK.draw(n,board);
    const cams=e=>Array.from({length:N},(_,i)=>e?SHOTS.camera(e,shutter(i,N)):[1,0,0,0]).flat();
    const props=e=>[0,0,0,e?.s.flip??0],none=[0,0,1,0],white=[1,1,1];
    ENGINE.render({
      n,A,B,T:paper||title?.cv,paper,ty:paper?[0,3,1,0]:title?.ty||[0,0,1,0],
      geo:geometry(a,b,cut,shutter),
      ca:cams(a),cb:cams(b),mx:Array.from({length:N},(_,i)=>share(cut,shutter(i,N))),
      mode:cut?.mode??0,mk:cut?.mk??0,pa:props(a),pb:props(b),ga:grade(a,n),gb:grade(b,n),
      la:none,lb:none,lac:white,lbc:white,expo:1,bloom:current.geo?.6:current.draw==="rover"?.11:current.name==="firstlight"?1.72:.73,
      fade:1,burn:0,abr:.0022,vig:.32,grainAmt:pulse?.72:paper?.36:.46,tint:white
    });
  }
  let chain=Promise.resolve();
  const seek=time=>(chain=chain.catch(()=>{}).then(()=>frame(time)));
  window.addEventListener('hf-seek',e=>{
    const p=seek(e.detail.time);
    e.detail.waitUntil?.(p);
  });
  window.__film=seek;
})();
