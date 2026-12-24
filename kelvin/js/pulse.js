window.PULSE = (() => {
  const width=1920, height=1080, ctx=layer(width,height,false);
  const film=ctx.createImageData(width,height), signal=new Float32Array(width*height);
  const glass=[
    [1.019283,-.012806,-.00896,6.0963,4.1131,.68738,.653,.575],
    [1.003790,-.008908,-.00646,5.5586,4.0989,.82182,-.181,.872],
    [.997932,-.020714,-.01208,6.3975,4.6748,.49277,-.555,.553]
  ];
  const diodes=[];
  for(let j=-36;j<=36;j++)for(let i=-54;i<=54;i++){
    const x=i+(j&1)*.5, y=.8655*j, theta=Math.atan2(y,x);
    const harmonics=[1];
    for(let m=1;m<=16;m++)harmonics.push(Math.sin(m*theta),Math.cos(m*theta));
    diodes.push({x,y,r:Math.hypot(x,y),harmonics});
  }
  function waveAt(n) {
    const k=Math.min(WAVE.findLastIndex(key=>key[0]<=n),WAVE.length-2);
    const t=(n-WAVE[k][0])/(WAVE[k+1][0]-WAVE[k][0]);
    const weights=[-.5*t*(1-t)**2,1-2.5*t*t+1.5*t*t*t,t*(.5+2*t-1.5*t*t),-.5*t*t*(1-t)];
    return WAVE[k].slice(1).map((field,i)=>field.map((_,h)=>weights.reduce((s,w,j)=>
      s+w*WAVE[M.clamp(k-1+j,0,WAVE.length-1)][i+1][h],0)));
  }
  function drive(n){
    const shape=waveAt(n), light=[];
    const ignition=.052+.948*smooth(n,202,203.12);
    const cooling=smooth(n,211,223);
    const emission=(radius,top,current,tail,edge)=>{
      const width=Math.max(.88,radius<0?tail:edge);
      const v=Math.max(0,current)*Math.exp(-.5*(radius/width)**2);
      return v/(1+(v/top)**5)**.2;
    };
    for(const d of diodes){
      const [r1,i1,w1,e1,r2,i2,w2,e2]=shape.map(c=>c.reduce((s,v,i)=>s+v*d.harmonics[i],0));
      const base=emission(d.r-r1,186,i1,w1,e1);
      const warm=emission(d.r-r2,228,i2,w2,e2);
      if(base+warm<.25)continue;
      const g=Math.max(base*(.97+.11*smooth(base,75,133)),warm*(.705-.056*cooling));
      const hot=warm*(.12+.98*smooth(warm,48,137))*(.71+.29*smooth(base,10,56));
      const b=(134-60*cooling)*(1-Math.exp(-g*.027))+23*(g/61)*Math.exp(1-g/61)-hot*(.228-.064*cooling);
      const r=hot+17*(1-Math.exp(-g*.022))*(1-hot/228);
      const lamp=ignition*(.965+.07*M.rnd(d.y*87+d.x));
      light.push([d.x,d.y,Math.max(0,b)*lamp,g*lamp,r*lamp]);
    }
    return light;
  }
  const kernel=new Float32Array(39);
  function expose(n,active,ch) {
    const [scale,k1,k2,wx,wy,field,dx,dy]=glass[ch];
    const pitch=(19.7267+.0333*(n-206))*scale;
    const haze=Math.exp(-(((n-216)*.225)**2));
    signal.fill([10+3*haze,6+haze,8+haze][ch]);
    for(const row of active){
      const u=pitch*row[0],v=pitch*row[1],current=row[ch+2],r2=(u*u+v*v)/921600;
      const bend=1+k1*r2+k2*r2*r2, blur=1+field*r2*r2;
      const xx=960+dx+u*bend, yy=540+dy+v*bend;
      const l=Math.max(0,Math.floor(xx)-19),r=Math.min(width-1,Math.floor(xx)+19);
      const a=Math.max(0,Math.floor(yy)-19),b=Math.min(height-1,Math.floor(yy)+19);
      if(r<l||b<a)continue;
      for(let x=l;x<=r;x++)kernel[x-l]=Math.exp(-.5*((x+.5-xx)/(wx*blur))**2);
      for(let y=a;y<=b;y++){
        const level=current*Math.exp(-.5*((y+.5-yy)/(wy*blur))**2);
        if(level<.18)continue;
        const offset=y*width;
        for(let x=l;x<=r;x++)signal[offset+x]+=level*kernel[x-l];
      }
    }
    const px=film.data;
    for(let i=0;i<signal.length;i++)px[4*i+2-ch]=signal[i];
  }
  function draw(n,type){
    const active=drive(n);
    for(let c=0;c<3;c++)expose(n,active,c);
    for(let i=3;i<film.data.length;i+=4)film.data[i]=255;
    ctx.putImageData(film,0,0);
    if(type){
      ctx.globalCompositeOperation='lighter';
      ctx.drawImage(type,0,0);
      ctx.globalCompositeOperation='source-over';
    }
    return ctx.canvas;
  }
  return {draw,drive,waveAt};
})();
