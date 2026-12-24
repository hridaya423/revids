// What is on screen when, how the camera moves, and how each cut hands over. Times are film frames at 25 fps.
window.M = (() => {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
  const lin = (t, a, b) => clamp((t - a) / (b - a)), ss = (t, a, b) => { const x = lin(t, a, b); return x * x * x * (x * (6 * x - 15) + 10); };
  const out = (t, a, b, p = 4) => 1 - Math.pow(1 - lin(t, a, b), p), inn = (t, a, b, p = 4) => Math.pow(lin(t, a, b), p);
  const rnd = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const spring = (t, a, f = 0.16, d = 0.2) => { const x = t - a; return x <= 0 ? 0 : 1 - Math.exp(-d * x) * (Math.cos(f * 6.2832 * x * 0.5) + 0.3 * Math.sin(f * 6.2832 * x * 0.5)); };
  // A steady operator's hands: slow, smooth, never repeating within a shot.
  const hand = (t, s, k = 1) => [k * (Math.sin(t * 0.071 + s) * 0.0011 + Math.sin(t * 0.173 + s * 2.1) * 0.0004), k * (Math.sin(t * 0.063 + s * 3.3) * 0.0012 + Math.sin(t * 0.149 + s) * 0.0004), k * Math.sin(t * 0.052 + s * 1.7) * 0.0012];
  return { clamp, mix, lin, ss, out, inn, rnd, spring, hand };
})();

window.SHOTS = (() => {
  const { mix, lin, ss, out, inn, hand } = M, f4 = (n) => String(n).padStart(4, "0");
  const T = {};
  const style = {
    tweezers:{print:true,stock:true,gain:1.1,handles:[96,146]},
    route:{geo:"route"},
    face:{print:true,z:[1.03,1.14],x:[.002,-.047],y:[.01,-.012],gain:.81,sat:.79},
    ledwall:{draw:'pulse'},
    sprint:{print:true,plate:'check',stock:true,handles:[221,238],gain:1.08,sat:.94},
    tunnel:{z:[1.02,1.19],gain:.96},
    tunnel2:{z:[1.045,1.37],gain:.89},
    scope:{z:[1.16,1.21],x:[.021,.021],gain:1.08,frame:288},
    bench:{print:true,z:[1.05,1.24],x:[.012,.034],gain:1.12},
    xray:{draw:'xray'},
    fingertip:{print:true,z:[1.05,1.22],x:[-.006,-.049],y:[.02,-.008],gain:1.13,sat:.76},
    leaf:{flip:1,z:[1.15,1.21],x:[-.031,.048],gain:.59,sat:.83},
    lava:{z:[1.17,1.24],x:[.031,.04],y:[.02,.03],gain:.96},
    city:{z:[1.04,1.28],gain:.85},
    board:{print:true,plate:'link',stock:true,gain:1.06,handles:[427,484]},
    meander:{geo:"meander"},
    caps:{print:true,z:[1.018,1.069],gain:.78,sat:.86},
    bin:{print:true,z:[1.084,1.03],y:[.024,-.004],gain:.8,sat:.97},
    launch:{z:[1.09,1.136],y:[.026,-.02],gain:.74,sat:1.07},
    pad:{z:[1.125,1.04],y:[.03,-.014],gain:1.03},
    webb:{z:[1.106,1.053],y:[-.03,-.013],gain:1.42},
    code:{draw:'boot'},
    robot:{draw:'rover'},
    line:{stock:true,still:'print/line.jpg',z:[1.148,1.025],x:[.049,.008],y:[.009,.004],gain:.92,sat:.98},
    solder:{print:true,z:[1.05,1.13],x:[-.014,-.018],gain:.93},
    joint:{print:true,z:[1.04,1.09],x:[0,.026],gain:.95},
    radio:{print:true,z:[1.03,1.22],y:[.004,.067],x:[.011,.055],gain:.94},
    pour:{print:true,plate:'bank',stock:true,matte:'caps-matte',gain:1.06,sat:.96},
    hole:{print:true,stock:true,gain:1.12},
    desk:{print:true,z:[1.08,1.15],x:[.011,.017],gain:.85},
    firstlight:{print:true,stock:true,gain:1.03},
    buoy:{z:[1.155,1.059],x:[-.026,.003],gain:.76,sat:.83,r:[.02,-.013]},
    volcano:{z:[1.02,1.155],y:[-.003,.021],x:[.009,.023],gain:.74,sat:.87},
    dot:{draw:'earth'},
  };
  const montage=[
    ['plasma globe',.84],['bionic hand',.89],['space telescope',.83],['hard drive',.91],
    ['toroid',1.04],['Ferris wheel',1.16],['MRI scanner',1.04],['lighthouse',.83],
    ['hearing aid',1.02],['wind turbine',.94],['reef survey',.81],['aperture',1.13],
    ['hive monitor',.84],['stage light',.49],['loudspeaker',.96],['survey drone',.97],
    ['wristwatch',.91],['solar farm',.85],['FM tuner',1.08],['fibre optics',.82],
    ['turntable',.89],['MIDI controller',.78],['pulse oximeter',.85],['propeller',.85],
    ['weather buoy',.73],['silicon wafer',1.1],['moonshot',1.29],['your first board',1.03]
  ];
  const newPlates=new Set([4,7,8,10,11,12,13,14,16,17,18,20,21,22,23,25,26,27]);
  const rendered=new Set([4,8,25,26,27]);
  const S=EDL.map(({name,a,b,label})=>{
    const s={name,a,b,z:[1,1],x:[0,0],y:[0,0],r:[0,0],gain:1,sat:1,flip:0,stock:false,...style[name]};
    if(label) {
      const i=Number(name.slice(1));
      s.montage=i;
      [s.label,s.gain]=montage[i];
      s.stock=rendered.has(i);
      s.print=newPlates.has(i);
      if(!s.stock){
        s.z=[1.027,1.085];
        if(i===5)s.z=[1.072,1.139];
        if(i===6)s.z=[1.091,1.195];
        if(i===9)s.y=[.012,.025];
        if(i===14)s.x=[-.012,-.03];
        if(i===16){s.z=[1.34,1.42];s.x=[-.12,-.124];s.y=[.108,.124];}
        if(i===18){s.z=[1.266,1.362];s.y=[.103,.103];}
        if(i===20){s.z=[1.347,1.427];s.y=[-.145,-.145];}
        if(i===23){s.z=[1.19,1.23];s.x=[-.072,-.085];}
      }
      if(i===27)s.handles=[1480,1514];
    }
    s.off=s.geo||s.draw||['logo','closing','end'].includes(name);
    s.handles??=[a-(s.print?2:5),b+(s.print?2:5)];
    return s;
  });
  const cut=(at,d=0,mode=0,k=0,h=5,exit=0,entry=0,roll=0)=>{
    T[at]={at,d,mode,mk:k,h,exit,entry,roll};
  };
  cut(142,3,1);
  cut(158,1.3,1,0,5,0,.025);
  cut(208,0,0,0,5,.091,.045);
  cut(224,0,0,0,3,.044,.024);
  cut(235,2.5,0,0,4,.129,.018);
  cut(249,2.2,0,0,4,.098,.03);
  cut(269,1.4,1,0,4,.195,.058);
  cut(289,0,0,0,5,0,.022);
  cut(313,3,1,0,4,.19);
  cut(345,2,3);
  cut(394,3,1,0,6,.119,.055);
  cut(409,3,2,.8,4,.096,.046);
  cut(421,2.4,2,.48,4,.079,.03);
  cut(433,5,2,.73,5,.145);
  cut(480,6.2,1);
  cut(501,1.4,1);
  cut(526);
  cut(556,0,0,0,4,.075,.024);
  cut(573);cut(591,1.2,0,0,4,.047,.031);
  cut(612,0,0,0,5,.126);
  cut(624);cut(662);
  cut(691,0,0,0,4,.019,.019);
  cut(724,0,0,0,4,.131,.021);
  cut(741,0,0,0,4,.04,.012);
  cut(772,0,0,0,4,.056);
  cut(793);
  cut(820,1.2,1);
  cut(845,0);
  cut(868,1.8,1,0,4,0,.064);
  cut(888,1.8,1,0,4,.07,.013);
  cut(936,9.5,1,0,9,.15);
  cut(1037,2.3,1,0,5,0,.012);
  const list=S.map((s,i)=>({s,i:T[s.a],o:T[S[i+1]?.a]}));
  function camera(e,t) {
    const {s,i,o}=e;
    if(s.stock||s.off) {
      if(!s.still) return [1,0,0,0];
    }
    const k=lin(t,s.a-.5,s.b+.5);
    const handMove=s.label||s.still?[0,0,0]:hand(t,s.a,.64);
    const a=i?inn(i.at+.5-t,1-i.h,1,3):0;
    const b=o?inn(t,o.at-.5-o.h,o.at-.5,3):0;
    const r=mix(...s.r,k)+handMove[2]+(o?.roll||0)*b-(i?.roll||0)*a;
    const x=mix(...s.x,k)+handMove[0],y=mix(...s.y,k)+handMove[1];
    const ux=Math.abs(Math.cos(r))+Math.abs(Math.sin(r))*9/16;
    const uy=Math.abs(Math.cos(r))+Math.abs(Math.sin(r))*16/9;
    const z=Math.exp(mix(Math.log(s.z[0]),Math.log(s.z[1]),k)-(i?.entry||0)*a+(o?.exit||0)*b);
    const safe=Math.max(z,ux+.006,uy+.006);
    const clampCoord=(offset,span)=>Math.sign(offset)*Math.min(Math.abs(offset),.5-.5*span/safe-.0006);
    return [safe,clampCoord(x,ux),clampCoord(y,uy),r];
  }
  function url(s,n) {
    if(s.off)return null;
    if(s.still)return s.still;
    const frame=s.frame??M.clamp(n,...s.handles);
    return (s.print?'print/':'p/')+(s.plate??s.name)+'/'+f4(frame)+'.jpg';
  }
  const busy=n=>list.some(e=>e.i&&Math.abs(n+.5-e.i.at)<e.i.h);
  return {busy,list,T,camera,url};
})();
