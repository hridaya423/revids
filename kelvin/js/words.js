window.TYPE = (() => {
  const {lin,ss,out,inn,mix} = M;
  const x=layer(), list=[];
  function add(t,a,b,size,px=960,py=540,opts={}) {
    list.push({t,a,b,size,x:px,y:py,shade:1.7,ink:'#fffdf5',...opts});
  }
  const black={ink:'#16181a',shade:0};
  const leading=LEADING.map(w=>({t:w.text,a:w.in,b:w.out,keys:w.keys}));
  leading[4].a=175;
  leading[6].shade=3.21;
  leading[8].b=274;
  list.push(...leading);
  add('See',289,296,144);
  add('through',297,307,158);
  add('solid',308,319,170,960,540,{fx:'scan',shade:2.4});
  add('matter?',320,344,202,960,540,{shade:2.35});
  add('Teach',345,353,152,1310,376,black);
  add('a hand',354,365,152,1310,376,black);
  add('to',366,373,152,1310,376,black);
  add('feel?',374,393,168,1310,376,{...black,fx:'touch'});
  add('Map',394,432,146,445,249,{shade:2.65});
  add('every',402,432,146,1396,525,{shade:2.8});
  add('synapse',415,432,146,984,818,{shade:2.6});
  add('in your brain?',444,469,139,425,564,{shade:1.36});
  add('Hear',480,500,166,960,531,{shade:3.08});
  add('a whale',501,525,152,930,292,{shade:2.62});
  add('an ocean away?',526,555,148,960,308,{shade:3.1});
  add('Find',556,572,203,574,416,{shade:2.12});
  add('the',573,590,169,1227,546,{shade:1.91});
  add('first stars?',591,611,164,960,627,{shade:2.34});
  add('Fix',624,643,152,749,223,{shade:.2});
  add('a rover',644,661,152,749,223,{shade:.2});
  add('on Mars?',662,690,153,502,480,black);
  add('Let kids',691,705,140,974,486,{shade:2.21});
  add('build',706,720,144,974,486,{shade:2.1});
  add('the next one?',721,740,147,960,525,{shade:2.65});
  add('Make it',741,750,144,951,414,{shade:3.15});
  add('last a',751,758,144,951,414,{shade:3.15});
  add('century?',759,771,158,951,414,{shade:3.15});
  add('Fit a lab',772,790,140,960,499,{shade:1.1,fx:'lab'});
  add('on a',793,801,147,960,540,{shade:2.5});
  add('chip?',802,819,169,960,540,{fx:'micro',shade:2.76});
  add('Trade',820,829,146,960,335);
  add('late nights',830,844,146,960,335);
  add('for',845,852,133,960,867,{shade:1.4});
  add('first light?',853,867,145,960,867,{shade:1.4});
  add('Predict',868,879,162,960,530,{shade:3.31});
  add('the',880,887,172,960,530,{shade:3.31});
  add('unpredictable?',888,916,163,960,305,{shade:3.04,fx:'eruption'});

  const old='incurable?', target=leading[4].t, from=PRESS.layout(old), to=PRESS.layout(target);
  const settle=i=>to.at[i]-to.width/2;
  function flying(n){
    const [a,,...letters]=FLIGHT.find(([a,b])=>a<=n&&n<=b);
    const trail=ss(a,179,186);
    for(const [c,X,Y,size,alpha] of letters) {
      const i=old.indexOf(c), j=i+(i>=5?1:0);
      const dx=(settle(j)-(from.at[i]-from.width/2))*trail*size;
      PRESS.text(x,target[j],{x:X+dx,y:Y,size,alpha,seed:a,rough:.5*size,blur:.8,op:'lighter',align:'left'});
    }
    const extra={
      177:[1090,229,.31,.68],179:[1080,245,.89,.75],181:[1079,263,1,.8],
      183:[1058,374,1,.75],185:[989,529,1,.66],187:[968.8,567.9,.9925,.63],189:[968.8,568,.9925,.68],
    }[a];
    if(extra){
      const [px,y,size,alpha]=extra;
      PRESS.text(x,target[5],{x:px,y,size,alpha,seed:a,rough:.5*size,blur:.8,op:'lighter',align:'left'});
    }
  }
  function first(q,n){
    if(q===leading[4]&&n<191)return flying(n);
    if(n>=248){
      const exposure=GIANT.find(([a,b])=>a<=n&&n<=b);
      if(exposure){
        const [a,,px,y,size,tilt,alpha,blur]=exposure;
        PRESS.text(x,q.t,{x:px,y,size,tilt,alpha,blur,rough:0,seed:a});
      }else{
        const [px,y,stack]=REFRACTED[n];
        x.save();x.translate(px,y);x.scale(.125,-.125);
        x.globalAlpha=.42;x.fillStyle='#fff';
        for(const path of stack)x.fill(new Path2D(path));
        x.restore();
      }
      return;
    }
    const [seed,px,y,size,alpha,weight,blur]=q.keys.findLast(([at])=>at<=n);
    const sensor=n<=140;
    PRESS.text(x,q.t,{x:sensor?px-267-150*ss(n,135,141):px,y:sensor?y+66:y,size:size*(sensor?1.1:1),alpha,weight,blur,seed,op:'lighter'});
  }
  function word(q,n){
    const p=lin(n,q.a-.5,q.b+.5);
    let s=(.992+.016*p)*q.size/135;
    if(q.fx==='scan')s*=1+.11*p;
    if(q.fx==='touch')s*=1+.05*Math.sin(ss(n,374,386)*Math.PI);
    if(q.fx==='micro')s*=1-.31*inn(n,805,820,2.4);
    if(q.fx==='eruption')s*=1+.05*p;
    if(q.fx==='lab')s=q.size/135;
    const seed=q.a+2*Math.floor((n-q.a)/2);
    PRESS.text(x,q.t,{x:q.x,y:q.y+29*s,size:s,fill:q.ink,weight:-.11,rough:.42,blur:.74,seed});
  }
  function label(shot,n) {
    const s=1+.0068*(n-(shot.a+shot.b)*.5);
    const name=shot.label.replaceAll(' ','-');
    const ink=[20,22,26].includes(shot.montage)?INK:WHITE;
    x.translate(960,540);
    x.scale(s,s);x.textBaseline='alphabetic';x.textAlign='center';
    x.font='58px Departure';x.letterSpacing='-1.5px';
    x.globalAlpha=.79+.21*ss(n,shot.a,shot.a+2)-.095*ss(n,shot.b-2,shot.b);
    if(shot.montage===27)x.globalAlpha*=1-ss(n,1497,1502);
    x.fillStyle=ink;
    if(ink===INK){
      x.strokeStyle=ink;x.lineWidth=1.05;x.strokeText(name,0,19);
    }
    x.fillText(name,0,19);
    const side=x.measureText(name).width*.5+41;
    x.lineWidth=4.3;x.strokeStyle=ink;
    for(const i of [-1,1]){
      x.beginPath(); x.moveTo(i*side-10,-25); x.lineTo(i*side+10,24); x.stroke();
    }
    return ink===INK?[0,2,1,0]:[s*side,0,1.71,3.84*(1-ss(n,1497,1502))];
  }
  function draw(n,shot,mask) {
    const active=list.filter(q=>n>=q.a&&n<=q.b);
    if(!active.length&&!shot.label)return null;
    x.reset();
    if(shot.label&&n>=1502)return null;
    if(shot.label) {
      return {cv:x.canvas,ty:label(shot,n)};
    }
    for(const w of active)w.keys?first(w,n):word(w,n);
    if(mask){
      x.globalCompositeOperation='destination-out';
      x.drawImage(mask,0,0,1920,1080);
    }
    const q=active[0],shade=q.shade??(n>=141&&n<=158?4.1:n>=248?.49:n>=158&&n<=201?2.85:2.34);
    return {cv:x.canvas,ty:[0,q.ink==='#16181a'?2:0,n>=248&&n<=274?1.2:1.62,shade]};
  }
  return {draw,list};
})();
