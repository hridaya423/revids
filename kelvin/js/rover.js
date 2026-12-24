window.ROVER = (() => {
  const width=384, height=216;
  const frame=layer(width,height,false);
  const {sin,cos,PI,round,abs,floor,sqrt}=Math;
  const midnight='#070e20', deep='#101831', steel='#384664', glint='#bbebdc', amber='#ffb449', fire='#fff6bc';
  let c=frame;
  function box(x,y,w,h,col) {c.fillStyle=col;c.fillRect(round(x),round(y),round(w),round(h));}
  function px(x,y,col) {box(x,y,1,1,col);}
  function stroke(x,y,u,v,col,t=1) {
    x=round(x);y=round(y);u=round(u);v=round(v);
    const dx=abs(u-x),dy=-abs(v-y),sx=x<u?1:-1,sy=y<v?1:-1;
    let e=dx+dy;
    c.fillStyle=col;
    for(;;) {
      c.fillRect(x-(t>>1),y-(t>>1),t,t);
      if(x===u&&y===v)break;
      const k=2*e;
      if(k>=dy){e+=dy;x+=sx;}
      if(k<=dx){e+=dx;y+=sy;}
    }
  }
  function disk(x,y,w,h,color) {
    x=round(x);y=round(y);w=round(w);h=round(h);
    for(let i=-h;i<=h;i++){
      const l=round(w*sqrt(1-(i/(h+.27))**2));
      box(x-l,y+i,l*2+1,1,color);
    }
  }
  function haze(x,y,w,h,rgb,power) {
    if(power>0)field(c,round(x),round(y),w,h,rgb,power);
  }
  function star(x,y,r,col) {
    stroke(x-r,y,x+r,y,col);stroke(x,y-r-1,x,y+r+1,col);
    px(x,y,fire);
  }
  function curve(x0,y0,x1,y1,bend,color,weight=1) {
    const len=Math.hypot(x1-x0,y1-y0);
    for(let i=0;i<len;i++){
      const t=i/len;
      box(mix(x0,x1,t),mix(y0,y1,t)+4*bend*t*(1-t),weight,weight,color);
    }
  }
  function rampColor(stops,y) {
    let i=1;
    while(i<stops.length-1&&y>stops[i][0])i++;
    let [a,s]=stops[i-1], [b,e]=stops[i];
    const bytes=v=>v.match(/../g).map(h=>parseInt(h,16));
    const dest=bytes(e);
    return 'rgb('+bytes(s).map((x,j)=>round(mix(x,dest[j],ramp(y,a,b)))).join(',')+')';
  }
  function boot(x,y,knee,hip,back) {
    const shadow=back?'#122039':'#1c2b48',lit=back?'#314361':'#416682';
    stroke(hip,144,knee,y-11,midnight,10);stroke(knee,y-11,x,y-5,midnight,10);
    stroke(hip,144,knee,y-11,shadow,8);stroke(knee,y-11,x,y-5,shadow,8);
    box(knee-3,y-13,7,5,lit);box(knee-1,y-13,5,1,'#96b0ac');
    box(x-5,y-7,10,7,midnight);box(x-4,y-6,8,4,'#854433');
    box(x-4,y-5,8,1,'#d2783d');box(x+2,y-6,2,2,glint);
    box(x-4,y-3,13,4,midnight);box(x-3,y-3,10,2,'#bc6439');box(x+3,y-3,4,1,'#f3b06b');
    box(x-3,y,11,1,'#485c73');box(x,y,1,1,midnight);
  }
  function scarf(x,y,t) {
    for(let i=1;i<36;i++){
      const sy=y+round(2.4*sin(t*.23-i*.21)+1.8*sin(i*.42+t*.1)-i*.09);
      const h=i>23?5-floor((i-23)*.34):5;
      box(x-i,sy-1,1,h+2,'#331832');
      box(x-i,sy,1,h,i<13?'#bd3637':'#e34d39');
      px(x-i,sy,i<12?'#ff793e':'#ff934b');
      if(i>17&&i<30)box(x-i+3,sy+6,1,2,'#9b2d3f');
    }
  }
  function helmet(x,y,t,down,sparkle) {
    const col='#3a2334';
    disk(x,y-1,16,15,midnight);
    disk(x-1,y-2,15,13,'#a3452b');
    disk(x+1,y-4,13,11,'#ef7c2c');disk(x+3,y-6,11,9,'#ffb23e');
    disk(x+4,y-9,8,6,'#ffd561');
    box(x-4,y-14,8,1,'#ffef9a');stroke(x+4,y-13,x+9,y-11,'#fff8bf',2);
    stroke(x-4,y-14,x-8,y-10,'#734232');
    stroke(x-8,y-10,x-10,y-4,'#734232');
    stroke(x-3,y-13,x-6,y-9,'#ffcf67');
    box(x-13,y-7,3,2,'#ffb338');
    box(x-16,y-1,4,6,'#ca522e');
    box(x-8,y-6,22,18,col);
    disk(x+5,y+2,13,10,midnight);
    disk(x+6,y+1,12,9,'#995537');
    disk(x+6,y+1,11,8,'#080f24');
    box(x-3,y-5,17,3,'#255075');box(x-2,y-5,15,1,'#4ea8ab');
    box(x-4,y-3,4,2,'#4886a0');px(x-3,y-2,glint);
    stroke(x-2,y-2,x+1,y-5,'#ccf7e7');
    box(x-4,y-6,21,1,'#141124');
    const eyesY=round(y+1+down*2);
    for (const dx of [5,13]){
      const blink=t===28||t===29||t===102;
      box(x+dx-1,eyesY+(blink?1:-1),2,blink?1:4,'#50d7df');
      if(!blink)box(x+dx,eyesY-1,1,3,'#efffff');
    }
    box(x+8,y+8,5,1,'#41677b');
    if(sparkle>.08){
      box(x+2,y+6,11,1,'#eaa254');box(x+11,y+5,4,1,fire);
      haze(x+12,y+5,10,6,'255,178,78',sparkle*.54);
    }
    box(x-11,y-9,27,3,col);
    box(x-10,y-10,25,3,'#ffb643');
    box(x-9,y-8,27,2,'#e76f25');box(x+12,y-8,6,1,'#fff1a2');
    disk(x-9,y,6,7,midnight);disk(x-9,y,5,6,'#8e4533');
    disk(x-9,y-1,5,5,'#e77b32');disk(x-9,y-1,3,4,'#512936');
    disk(x-8,y-1,2,3,'#29607b');box(x-8,y-3,1,2,'#8ff6de');
    box(x-11,y+3,5,1,'#ffb44b');
    box(x-14,y-1,2,3,'#8c5035');
    box(x+8,y-13,7,7,midnight);box(x+9,y-12,5,5,'#5693a2');
    box(x+11,y-12,3,4,fire);box(x+11,y-12,2,3,'#fffffa');
    px(x+15,y-10,fire);
    haze(x+14,y-10,10,8,'255,230,111',.46);
  }
  function step(distance,phase) {
    const stride=16.5;
    const time=(distance/(stride*2)+phase)%1;
    const u=2*time-1;
    const lift=4.5*Math.max(0,sin(PI*u));
    const travel=stride*(.5-2*time+2*smooth(u,0,1));
    return [round(travel),round(lift)];
  }
  function maker(t,cam,gap) {
    const walk=1-smooth(t,32,56), reach=ease(t,43,77)*(1-ease(t,96,124));
    const contact=smooth(t,71,81)*(1-smooth(t,91,102));
    const distance=t<38?t*1.5:66-9*(1-ramp(t,38,50))**2;
    const [back,high]=step(distance,0), [front,low]=step(distance,.5);
    const swing=sin(distance*PI/16.5)*walk;
    const sway=round(abs(swing)*2+sin(t*.16));
    const foot=round(112+distance-cam);
    const x=foot+round(7*reach), y=142-sway+round(4*reach);
    const tx=round(mix(x+39+2*swing,gap-5+10*smooth(t,75,94),reach));
    const ty=round(mix(y+3+4*swing,166,reach));
    const handX=tx-17,handY=ty-13;
    const hx=x+round(4*reach),hy=y-25+round(3*reach);
    disk(foot+7,166,23,2,'#612644');disk(foot+9,166,15,1,'#371930');
    boot(foot+back,165-high,foot+round(.72*back+high+2+4*reach),x+4,true);
    boot(foot+front,165-low,foot+round(.68*front+low-2),x-5,false);
    stroke(x+5,y-11,handX,handY-4,midnight,10);
    stroke(x+6,y-11,handX,handY-4,'#254262',7);
    box(x-19,y-17,11,22,midnight);box(x-18,y-16,8,18,'#546780');
    box(x-17,y-14,6,15,'#243658');box(x-18,y-11,2,6,'#91b6bc');
    box(x-17,y-5,5,3,'#cc4b38');box(x-17,y-4,4,1,amber);
    box(x-16,y-18,4,2,midnight);stroke(x-16,y-18,x-19,y-30,midnight);
    px(x-19,y-31,'#fe7259');
    box(x-10,y-18,21,25,midnight);box(x-9,y-16,18,21,'#214260');
    box(x-1,y-13,9,16,'#387691');box(x+8,y-11,1,11,'#80bebc');
    box(x+5,y-10,2,13,'#ffb84b');box(x-9,y+1,19,3,midnight);
    box(x+2,y+1,4,3,'#81949a');box(x-6,y+1,5,3,'#ad5734');
    box(x-8,y-4,9,2,'#d97b3c');
    scarf(hx-8,hy+12,t);
    helmet(hx,hy,t,reach,contact);
    box(hx-9,hy+11,18,4,'#771d36');box(hx-8,hy+11,17,2,'#ed5132');
    box(hx-5,hy+11,10,1,'#ff9f54');
    curve(x-17,y-5,handX,handY,13,midnight,2);
    curve(x-17,y-5,handX,handY,12,'#574858');
    const elbowX=round(x-2+reach*5),elbowY=y-1;
    stroke(hx-7,hy+16,elbowX,elbowY,midnight,10);
    stroke(hx-7,hy+16,elbowX,elbowY,'#2d5071',8);
    stroke(hx-9,hy+14,elbowX-3,elbowY-2,'#4a899c',2);
    stroke(elbowX,elbowY,handX-1,handY,midnight,9);
    stroke(elbowX,elbowY,handX-1,handY,'#387391',7);
    stroke(elbowX-1,elbowY-3,handX-1,handY-3,'#6db1b3',1);
    stroke(handX-8,handY-7,tx,ty,midnight,4);
    stroke(handX-7,handY-7,handX+7,handY+5,midnight,7);
    stroke(handX-6,handY-6,handX+7,handY+5,'#a25832',5);
    stroke(handX+5,handY+2,tx-3,ty-2,'#638193',3);
    stroke(handX+8,handY+4,tx-2,ty-2,'#cbdcce');
    stroke(tx-3,ty-2,tx,ty,'#ffa432',2);
    px(tx,ty,fire);
    disk(handX-2,handY,6,5,midnight);disk(handX-2,handY,5,4,'#b15529');
    box(handX-5,handY-3,7,4,'#fc9636');box(handX-3,handY-3,4,1,'#ffcd60');
    box(handX-5,handY+1,6,1,'#e27832');box(handX-7,handY,2,3,'#ffdf78');
    haze(tx,ty,10,9,'255,90,22',.38);
    return [tx,ty,contact];
  }
  function weld(t,x,y,level) {
    haze(x,y,37+4*sin(t),25,'255,135,28',level*.77);
    haze(x,y,15,16,'255,226,113',level*.79);
    if(level>.02) {
      const k=round(level*(4+2*cos(t*1.9)));
      star(x,y,k,fire); disk(x,y,round(k/2),round(k/2),'#fffefa');
    }
    const r=seeded(891);
    for(let j=0;j<42;j++) {
      const dt=t-75-r()*18, dx=(r()-.38)*2.24, speed=r()*2.89+.8, life=7+r()*19;
      if(dt<0||dt>life)continue;
      const bx=x+dt*dx,by=166-dt*speed+dt*dt*.094;
      if(by>182)continue;
      const col=dt/life>.75?'#ec683a':(j%3?amber:fire);
      stroke(bx,by,bx+dx,by+dt*.188-speed,col);
      if(j%7===0)px(bx,by+1,fire);
    }
    for(let j=0;j<14;j++) {
      const dt=t-81-j*1.32;
      if(dt<0||dt>32)continue;
      c.save();c.globalAlpha=.45*(1-dt/32);
      disk(x+4+4*sin(dt*.23)+dt*.29,165-dt*.85,1+dt*.07,1+dt*.02,'#95d9e4');
      c.restore();
    }
  }
  function terrain(x,y,w,h,tint,seed){
    const rnd=seeded(seed);
    for(let i=0;i<w;i++){
      const u=i/w, taper=Math.min(1,u*3,(1-u)*2);
      const m=taper*(.85+.15*sin(i*.22));
      box(x+i,y-h*m,1,1+h*m,tint[0]);
      if(rnd()<.45)box(x+i,y-h*m,1,m*(rnd()*h*.52+1),i<w*.43?tint[1]:tint[2]);
      px(x+i,y-round(h*m),i<w*.36?tint[3]:tint[1]);
    }
    box(x+w*.36,y+1,w*.96,1,tint[2]);
  }
  function mesa(profile,dx,palette,key) {
    const rand=seeded(key);
    let q=1,p=0,feature=0;
    for(let i=-8;i<485;i++){
      while(q<profile.length-1&&i>profile[q][0])q++;
      const [xa,ya]=profile[q-1],[xb,yb]=profile[q];
      const ripple=sin(i*.53)*.88+sin(i*.23)*.73+.4*sin(i*.91);
      const height=mix(ya,yb,ramp(i,xa,xb));
      const edge=round(height+ripple);
      const x=i-round(dx);
      box(x,edge,1,191-edge,palette[0]);
      if(!p){
        p=round(rand()*9)+1;
        feature=rand()*.82+.16;
      }
      const h=round(feature*Math.min(27,171-height));
      const warm=ya>=yb;
      box(x,edge,1,h*(warm?.81:.42),warm?palette[1]:palette[2]);
      const shelf=2+floor(1.35*sin(i*.18)+1);
      for(let j=0;j<4;j++){
        const ly=round((edge+j*5+4)/5)*5;
        if(ly<edge||ly>145)continue;
        box(x,ly+shelf,1,1,j%3===0?palette[1]:palette[0]);
        if(warm&&j===0)box(x,ly+shelf-1,1,1,palette[3]);
      }
      if(p===2&&feature>.45)box(x,edge+1,1,h*.59,palette[2]);
      if(warm)px(x,edge,palette[3]);
      p--;
      for(let j=1;j<=3;j++)if(rand()<.47)
        box(x,edge+h*rand()+j*2,rand()*4,1,j===1?palette[3]:palette[2]);
    }
  }
  const dust=['#63304b','#a14748','#371e39','#f58b57'];
  const near=['#2a1c38','#803147','#180f27','#d56343'];
  const front=['#180f23','#301933','#0d1022','#683045'];
  const rim=['#af4e48','#e57543','#843549','#ffbb63'];
  const rock=['#341934','#632745','#1a122e','#b55249'];
  const background=layer(width,height,false);
  function horizon(){
    c=background;
    const random=seeded(515821);
    const stops=[[0,'0c1029'],[22,'171937'],[49,'372449'],[66,'663054'],[81,'b9494e'],[95,'ff8550'],[118,'ffbf66'],[155,'f89d53']];
    for(let y=0;y<=180;y++){
      const i=2*floor(y/2);
      box(0,y,width,1,rampColor(stops,i));
      for(let j=0;j<53;j++)px(random()*384,y,rampColor(stops,i+2));
    }
    for(let i=0;i<295;i++){
      const x=random()*384,y=(random()**1.44)*87;
      px(x,y,random()>.91?'#ffecd5':y>59?'#d37565':random()>.6?'#d2a796':'#636085');
    }
    const sun=73;
    haze(sun,102,160,90,'255,128,49',.62);
    haze(sun,101,86,64,'255,205,79',.87);
    disk(sun,101,25,25,'#ffcb58');
    disk(sun,100,24,24,'#ffe189');
    disk(sun,100,23,23,'#fffab8');
    for(let i=0;i<49;i++){
      const x=random()*420-30;
      const y=78+random()*33;
      const color=random()>.5?'#f57449':'#ffd473';
      c.globalAlpha=.35+random()*.33;
      box(x,y,random()**2*92+4,1,color);
    }
    c.globalAlpha=1;
    for(let j=0;j<9;j++){
      const x=188+random()*203, y=50+random()*33;
      for(let i=0;i<11;i++)box(x-3*i,y+2*sin(.39*i)+random(),i*4,1,i%4===1?'#a64b57':'#86405a');
    }
    for(const [x,y,r] of [[326,34,9],[306,22,2]]){
      disk(x,y,r,r,'#99625e');
      disk(x+1,y-1,r-1,r-1,'#472c4a');
      stroke(x-r+2,y+r-4,x-1,y+r-1,'#df8867',1);
      if(r>4)haze(x-5,y+6,15,11,'255,127,67',.26);
    }
    c=frame;
  }
  horizon();
  function sky(t,cam){
    c.drawImage(background.canvas,0,0);
    for(const [x,y,k] of [[32,48,1],[106,19,4],[285,51,3],[364,18,7],[66,57,6],[138,73,2]]){
      if(sin(t*.066+k)>.3)star(x,y,1,'#ffbc8e');
      else px(x,y,'#f4dbc1');
    }
    const shooting=(t-12)*2.74;
    if(shooting>=0&&shooting<=172) {
      const x=386-shooting,y=8+shooting*.165;
      stroke(x,y,x+10,y-2,'#ffd18c');stroke(x+11,y-2,x+24,y-5,'#b6606b');
      px(x,y,fire);
    }
    mesa([[-8,91],[14,99],[30,92],[36,90],[40,96],[71,111],[93,104],[117,96],[140,100],[159,92],[174,91],[181,101],[195,107],[209,102],[212,85],[236,88],[244,96],[276,101],[311,93],[321,77],[342,74],[349,89],[391,95],[440,78],[489,96]],cam*.21,rim,12);
    for(let j=0;j<33;j++){
      const x=((j*91.6-t*.13)%434)-21;
      c.globalAlpha=.27;
      box(x,98+(j*19)%15,10+(j*27)%93,1,'#ffad63');
    }
    c.globalAlpha=1;
    mesa([[-9,93],[8,84],[21,84],[23,99],[29,107],[85,126],[125,119],[151,110],[172,110],[192,122],[228,107],[241,118],[321,124],[366,95],[373,82],[376,74],[404,69],[411,85],[424,98],[461,107],[483,116]],cam*.45,dust,77);
    mesa([[-8,91],[5,84],[15,85],[18,101],[23,107],[48,121],[95,140],[111,141],[149,128],[170,125],[202,136],[232,143],[301,130],[357,117],[398,105],[413,103],[424,87],[442,86],[448,99],[484,120]],cam*.64,near,71);
    haze(69,102,92,46,'255,166,62',.56);
    haze(76,131,215,22,'255,131,53',.46);
  }
  function ground(t,cam){
    const rnd=seeded(233);
    const pal=[[140,'d36d48'],[152,'b84f40'],[168,'cc5841'],[187,'92363b'],[216,'472039']];
    for(let y=142;y<216;y++)box(0,y,384,1,rampColor(pal,3*floor(y/3)));
    for(let j=0;j<351;j++){
      const x=rnd()*457-cam,y=142+rnd()*77;
      const col=['#763143','#e97a49','#ff9852','#883744'][floor(rnd()*4)];
      box(x,y,round(.8+rnd()**3*19),1,col);
    }
    for(let i=0;i<48;i++){
      const x=round(rnd()*447-cam),y=round(142+rnd()*39);
      const w=2+rnd()**2*17;
      terrain(x,y,w,w*(.13+.4*rnd()),rnd()>.56?dust:rock,i*39+8);
    }
    for(let j=0;j<2;j++){
      const x=274-cam,y=161+j*7;
      for(let i=0;i<36;i++){
        stroke(x+i*5,y,x+i*5+2,y+2,'#702939',2);
        stroke(x+i*5+1,y,x+i*5+3,y+2,'#f38345');
      }
    }
    disk(279-cam,169,76,6,'#8f3441');
    disk(280-cam,168,63,4,'#3c1c34');
    const tip=222-cam;
    for(let j=0;j<2;j++){
      const x=tip-36;
      curve(x,167+j,tip+19,166+j,3+j,'#42162c',2);
      curve(x,166+j,tip+19,165+j,3+j,'#e4924a');
    }
    stroke(tip-12,166,tip+17,166,midnight,5);
    stroke(tip-12,165,tip+17,165,'#f88b3c',2);
    box(tip-7,164,13,2,'#ffe18d');
    return tip;
  }
  function wheel(x,y,roll,bg){
    const edge=bg?'#442238':'#926157';
    disk(x,y,13,13,midnight);
    disk(x,y,12,12,'#402439');
    for(let j=0;j<18;j++){
      const a=roll+j*PI/9,ax=cos(a),ay=sin(a);
      stroke(x+12*ax,y+12*ay,x+13*ax+ay,y+13*ay-ax,ay>.26?'#351d37':edge,2);
    }
    disk(x,y,10,10,midnight);
    disk(x,y,8,8,edge);
    disk(x,y,7,7,'#171935');
    for(let i=0;i<8;i++){
      const a=roll+i*PI/4;
      stroke(x,y,x+7*cos(a),y+7*sin(a),edge,1);
      px(x+9*cos(a),y+9*sin(a),'#e9bd82');
    }
    disk(x,y,4,4,midnight);
    disk(x-1,y-1,3,3,bg?'#915955':'#e0884b');
    px(x-2,y-2,'#ffdd81');box(x,y,2,2,midnight);
  }
  function rover(t,cam){
    const ready=smooth(t,91,106),awake=ease(t,101,126);
    const extend=ease(t,97,120);
    const travel=13*ease(t,117,149), dx=round(287-cam+travel),y=115+round(sin(travel*.64)*1.27);
    const lit=ready>.38;
    const bright='#fff6be',white='#ffdc93',shade='#86433e',grey='#65718a',blue='#263352',black=midnight;
    function str(x0,y0,x1,y1,col,w=1){stroke(dx+x0,y+y0,dx+x1,y+y1,col,w)}
    function rect(x0,y0,w,h,col){box(dx+x0,y+y0,w,h,col)}
    function bead(x0,y0,r,col){disk(dx+x0,y+y0,r,r,col)}
    function link(ax,ay,bx,by){
      str(ax,ay,bx,by,black,6);
      str(ax,ay,bx,by,grey,4);
      str(ax,ay-2,bx,by-2,white);
      for(const [u,v] of [[ax,ay],[bx,by]]){
        bead(u,v,4,black);bead(u,v-1,3,'#a26551');bead(u,v-1,1,white);
      }
    }
    for(let i=0;i<3;i++)wheel(dx-39+40*i,149,travel*.094,true);
    str(-42,3,-31,26,black,8);str(41,3,28,25,black,7);
    str(-41,25,34,24,black,8);
    link(-13,16,-30,32);link(11,16,30,35);
    curve(dx-35,y+7,dx-60-travel,165,28,black,3);
    curve(dx-35,y+7,dx-60-travel,165,28,'#ce6034');
    link(36,3,52,-12);link(52,-12,46,-22);
    rect(43,-31,8,12,black);rect(43,-30,5,10,'#ea8040');
    for(let j=0;j<4;j++)rect(41,-29+3*j,10,1,white);
    str(37,-3,37,-32,black,3);str(37,-29,37,-49,black);
    rect(35,-33,5,4,black);rect(36,-33,3,2,grey);rect(36,-49,3,2,lit?fire:'#9c5852');
    if(lit)haze(dx+37,y-49,8,8,'255,89,48',.92);
    str(13,1,18,-17,black,5);str(13,1,18,-17,grey,2);
    const up=round(extend*8);
    str(18,-17,23+up,-25,black,3);
    for(let k=-12;k<=12;k++){
      const bowl=k*k*.035;
      const x=23+up+round(.83*k+.5*bowl);
      const z=-24+round(.5*k-.84*bowl);
      str(x,z,x,z+4,black,2);str(x,z,x,z+2,k<-4?white:grey);
      if(k%4===0)str(x,z,x-5,-32-up*.25,'#7b4352');
    }
    str(23+up,-22,28+up,-33,white);bead(28+up,-34,1,fire);
    const mx=-32+round(4*awake),my=-29-round(23*extend);
    rect(-35,-18,11,23,black);rect(-34,-18,7,21,'#867b75');rect(-33,-17,3,17,white);
    str(-30,-14,mx,my+7,black,9);str(-30,-14,mx,my+7,grey,5);
    str(-32,-14,mx-2,my+7,white,2);
    for(let i=0;i<5;i++){
      const v=-15-i*round((my*-1-17)/4.4);
      rect(mx-4,v,7,1,black);
    }
    curve(dx+mx-5,y+my,dx-21,y-6,14,black,2);
    curve(dx+mx-5,y+my,dx-22,y-7,14,'#e6a058');
    bead(mx,my+6,6,black);bead(mx,my+6,4,'#ad6653');bead(mx,my+6,1,glint);
    const tilt=round(4*(1-awake));
    const head=mx-7;
    rect(head-14,my-9+tilt,31,17,black);rect(head-12,my-11+tilt,23,3,black);
    rect(head-12,my-7+tilt,27,13,shade);rect(head-12,my-9+tilt,23,12,white);
    rect(head-11,my-9+tilt,15,2,bright);rect(head+10,my-6+tilt,3,8,'#dda254');
    rect(head-14,my-5+tilt,21,11,black);rect(head-13,my-4+tilt,20,9,blue);
    for(const [k,r] of [[-9,4],[2,3]]){
      bead(head+k,my+tilt,r+1,black);bead(head+k,my+tilt,r,'#75859a');
      bead(head+k,my+tilt,r-1,lit?'#41dded':'#192544');
      bead(head+k-1,my-1+tilt,1,lit?'#eeffff':'#7b9bae');
      if(lit)haze(dx+head+k,y+my+tilt,13,10,'75,221,251',.52);
    }
    rect(-43,-7,86,29,black);rect(-41,-6,82,21,'#8c5139');
    rect(-41,-2,80,17,'#d47a38');rect(-40,-5,79,2,bright);
    rect(-44,-8,86,3,black);rect(-42,-9,81,2,white);
    for(let j=0;j<8;j++){
      rect(-39+j*10,-11,8,2,'#af643f');
      rect(-39+j*10,-11,6,1,'#ffdb8b');
    }
    rect(-25,-18,28,9,black);rect(-24,-17,26,7,'#965439');rect(-22,-17,22,2,white);
    rect(-5,-21,6,3,black);rect(-4,-21,2,2,bright);
    for(let i=0;i<4;i++){
      const x=-37+i*19;
      rect(x-2,-1,18,14,black);
      rect(x,-1,15,12,white);
      rect(x+1,0,12,10,'#e89748');
      for(let j=0;j<4;j++)rect(x+2,2+j*2,9,1,'#643B40');
      rect(x+13,1,1,6,shade);
      rect(x,9,1,1,bright);
    }
    rect(-19,1,16,9,deep);
    rect(-17,3,10,4,grey);rect(-16,3,10,2,'#f7d59d');rect(-15,4,1,3,midnight);
    for(let i=0;i<3;i++)rect(4+i*5,5,3,2,lit?glint:'#c46d37');
    rect(-52,-4,12,13,black);rect(-50,-3,8,9,grey);rect(-50,-3,9,3,bright);
    str(-48,0,-57,17,black,6);str(-48,0,-57,17,grey,3);
    str(-57,17,-53,26,black,6);str(-57,17,-53,26,'#9c6c61',3);
    bead(-58,16,4,black);bead(-58,16,2,'#da7940');
    for(let j=0;j<3;j++)rect(-57,24+j*2,9,1,white);
    curve(dx+33,y-5,dx-33,y+7,18,black,2);
    curve(dx+33,y-6,dx-33,y+6,18,'#ffb85b');
    for(const [x,z] of [[-19,23],[21,23]])bead(x,z,5,black);
    link(-20,21,-31,29);link(-31,29,-44,39);
    link(-31,29,1,42);link(21,21,1,42);
    link(21,21,41,42);
    for(let j=0;j<3;j++){
      const anchor=dx-43+43*j;
      disk(anchor+5,169,15,2,'#47192d');disk(anchor+1,168,9,1,midnight);
      wheel(anchor,155+round(sin(travel*.45+j)),travel*.11,false);
    }
    if(ready>0){
      rect(-41,12,5,3,fire);
      haze(dx-39,y+13,24,15,'255,176,46',.79*ready);
      const ray=smooth(t,98,114);
      for(let k=0;k<4;k++){
        c.save();c.globalAlpha=.115*ray;
        poly(c,[[dx-40,y+12],[dx-109,y+31-k*2],[dx-102,y+52-k*3],[dx-40,y+14]],'#ffe29c');
        c.restore();
      }
    }
  }
  function foreground(t,cam){
    const r=seeded(710);
    for(let k=0;k<30;k++){
      const x=k*20-cam*1.58;
      terrain(x,186+9*r(),r()*30+6,1+6*r(),rock,k*119);
      const w=28+r()*56;
      const h=round(11+17*r()+13*abs(x-192)/186);
      terrain(x,215,w,h,front,k*15);
    }
    for(let i=0;i<51;i++){
      const x=(r()*600-t*.46)%467-10;
      const y=r()*72+111+2*sin(t*.06+i);
      c.globalAlpha=.21+.48*r();
      box(x,y,1+r()*2,1,i%2?amber:'#ffc477');
    }
    c.globalAlpha=1;
  }
  function aperture(t){
    if(t>624)return;
    const push=ease(t,610,625),k=1+8*push;
    const tile=27*k,cx=192+62*(1-push),cy=109-33*(1-push);
    const colors=['#e7a93f','#ffaa47','#ffe486','#dc762c','#8b4332','#d6883d','#efbf57'];
    const width=tile*1.5, height=tile*1.731;
    for(let j=-6;j<=6;j++)for(let i=-8;i<=8;i++){
      if(i===0&&j===0)continue;
      const x=cx+i*width,y=cy+(j+(i&1)*.5)*height;
      if(x+tile<0||y+tile<0||x-tile>384||y-tile>216)continue;
      const dist=Math.hypot(i*1.5,(j+(i&1)*.5)*1.73);
      const bright=dist<3.7;
      const a=bright?colors[(311+i*3+j*2)%7]:'#101c33';
      const scale=(1-ease(t,617,624))*(bright?1:1.036);
      if(scale<.06)continue;
      const r=tile*scale;
      for(let g=-floor(r*.866);g<=floor(r*.866);g++){
        const w=round(r-abs(g)*.57735);
        box(x-w,y+g,2*w+1,1,midnight);
        if(abs(g)<r*.866-1.16){
          box(x-w+1,y+g,2*w-1,1,a);
          if(bright){
            box(x-w+1,y+g,round((w-1)*(.41+.25*sin(i)+g/(2*r))),1,colors[(33+i*3+j*2)%7]);
            px(x+w-1,y+g,'#ffda89');
          }
        }
      }
    }
  }
  function draw(n){
    const t=(n-613)*2.92,cam=round(3+39*ease(n,612,658)-6*ease(n,651,667));
    sky(t,cam);
    const gap=ground(t,cam);
    rover(t,cam);
    const pose=maker(t,cam,gap);
    weld(t,...pose);
    foreground(t,cam);
    aperture(n);
    return frame.canvas;
  }
  return {draw};
})();
