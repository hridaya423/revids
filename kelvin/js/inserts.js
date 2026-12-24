window.INSERTS=(()=>{
  const B=STARLIGHT, sideLength=39, center=19.5;
  const whole=layer(1920,1080,false), exposure=layer(1920,1080,false);
  function line(c,arr,color,width) {
    c.strokeStyle=color; c.lineWidth=width;
    c.beginPath(); for(const point of arr)c.lineTo(...point);
    c.stroke();
  }
  function ring(c,x,y,r,color,width) {
    c.beginPath(); c.arc(x,y,r,0,Math.PI*2);
    c.lineWidth=width; c.strokeStyle=color; c.stroke();
  }
  const textureCache=new Map();
  function radiograph(side) {
    if(textureCache.has(side))return textureCache.get(side);
    const resolution=2496,c=layer(resolution,resolution);
    const bright=side==='F', pads=bright?'#a2d8e0':'#598ba2', edge=bright?'#edffef':'#b1e0e8';
    c.scale(resolution/sideLength,resolution/sideLength);
    c.lineJoin='round';c.lineCap='round';
    c.beginPath(); c.roundRect(.03,.03,38.94,38.94,2.13);
    c.fillStyle=bright?'rgba(22,71,95,.20)':'rgba(16,69,91,.28)';
    c.fill(); c.lineWidth=.056; c.strokeStyle=bright?'#90bbc3':'#6396ac'; c.stroke();
    c.clip();
    for(const [x,y,X,Y,w,s,net,mx,my] of B.tracks) {
      if(s!==side)continue;
      c.strokeStyle=bright?'#8bcad1':'#5a9ec2';
      c.lineWidth=w;
      c.beginPath();c.moveTo(x,y);
      if(mx!=null)c.quadraticCurveTo(2*mx-(x+X)*.5,2*my-(y+Y)*.5,X,Y);
      else c.lineTo(X,Y);
      c.stroke();
    }
    for(const p of B.parts) {
      if(p.side!==side||p.id.startsWith('H'))continue;
      for(const [x,y,w,h,net,kind] of p.pads) {
        c.lineWidth=.029;c.strokeStyle=edge;c.fillStyle=pads;
        c.beginPath();
        if(kind==='circle')c.arc(x,y,w*.468,0,Math.PI*2);
        else c.roundRect(x-w/2,y-h/2,w,h,Math.min(w,h)*.16);
        c.fill();c.stroke();
        if(kind==='circle' && w>.6) {
          const r=w*.454;
          const attenuation=c.createRadialGradient(x,y,r*.09,x,y,r);
          attenuation.addColorStop(0,'#27455b');
          attenuation.addColorStop(.78,'#588594');
          attenuation.addColorStop(1,'#9bd1d1');
          dot(c,x,y,r,attenuation);
          ring(c,x,y,w*.531,edge,.022);
        }
        if(w*h>.17) {
          c.save();c.globalAlpha=.35;
          line(c,[[x-w*.21,y-h*.19],[x+w*.21,y-h*.19]],edge,.03);
          c.restore();
        }
      }
    }
    for(const [x,y,w,d] of B.vias){
      dot(c,x,y,w*.51,bright?'#bde4e4':'#93cedc');
      dot(c,x,y,d*.56,'#142b3b');
      ring(c,x,y,w*.5,'#e4f6ef',.017);
    }
    for(const x of [2.5,36.5])for(const y of [2.5,36.5]){
      ring(c,x,y,1.73,pads,.91);ring(c,x,y,2.15,edge,.05);
      ring(c,x,y,1.102,edge,.043);
    }
    textureCache.set(side,c.canvas);
    return c.canvas;
  }
  function xray(n,c){
    const show=ease(n,310,330),split=ease(n,323,348);
    const pitch=-.018-.22*show-.73*split;
    const yaw=.014+.17*show+.488*split;
    const roll=.084-.094*show-.51*split;
    const span=.38+1.44*show+6.59*split;
    const ratio=(868+194*show+648*split)/sideLength;
    const ox=960+166*split,oy=540-15*split;
    const ca=Math.cos(yaw),sa=Math.sin(yaw),cb=Math.cos(pitch),sb=Math.sin(pitch);
    function vector(x,y,z) {
      const u=x*ca+z*sa,v=y*cb+(x*sa-z*ca)*sb;
      return [(u*Math.cos(roll)-v*Math.sin(roll))*ratio,(u*Math.sin(roll)+v*Math.cos(roll))*ratio];
    }
    const X=vector(1,0,0),Y=vector(0,1,0),Z=vector(0,0,span*.5);
    function location(x,y,s) {
      return [ox+X[0]*(x-center)+Y[0]*(y-center)+Z[0]*s,oy+X[1]*(x-center)+Y[1]*(y-center)+Z[1]*s];
    }
    function plate(side,s,a) {
      c.save(); c.globalAlpha=a;
      c.transform(X[0],X[1],Y[0],Y[1],...location(0,0,s));
      c.drawImage(radiograph(side),0,0,39,39); c.restore();
    }
    fill(c,'#050c15');
    field(c,921,510,1490,1020,'29,69,89',.56);
    field(c,1719,779,829,714,'32,64,109',.23);
    c.save();
    c.globalCompositeOperation='lighter';
    plate('B',-1,.46+.25*split);
    if(span>.12) {
      c.beginPath();
      for(const [x,y,w] of B.vias) {
        c.moveTo(...location(x,y,-1));c.lineTo(...location(x,y,1));
      }
      c.lineWidth=1; c.strokeStyle='rgba(114,199,234,.24)';c.stroke();
    }
    plate('F',1,.69);
    c.restore();
    const sweep=mix(-124,1536,ramp(n,310,327));
    const band=c.createLinearGradient(0,sweep-169,0,sweep+56);
    band.addColorStop(0,'rgba(132,233,255,0)');
    band.addColorStop(.73,'rgba(132,233,255,.15)');
    band.addColorStop(.77,'rgba(132,233,255,.21)');
    band.addColorStop(1,'rgba(132,233,255,0)');
    c.save();c.globalCompositeOperation='lighter';fill(c,band);c.restore();
    field(c,960,532,644,297,'7,25,36',.81,.2);
    field(c,960,548,390,132,'7,23,34',.71,.22);
    field(c,1363,959,1470,384,'18,47,67',.42);
  }
  function draw(name,n){
    const c=whole;c.reset();
    if(name==='xray'){
      const count=n>326?9:3;
      for(let i=0;i<count;i++){
        xray(n+((i+.5)/count-.5)*.48,exposure);
        c.globalAlpha=1/(i+1);c.drawImage(exposure.canvas,0,0);
      }
      return c.canvas;
    }
    if(name==='rover'||name==='boot'){
      c.imageSmoothingEnabled=false;
      c.drawImage(ROVER.draw(n),0,0,1920,1080);
      return c.canvas;
    }
    if(name==='earth')return ORBIT.draw(n);
    throw Error('Unknown insert '+name);
  }
  return {draw};
})();
