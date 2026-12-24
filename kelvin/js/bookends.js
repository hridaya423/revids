window.BOOK = (() => {
  const print = layer(), exposure = layer(), hole = layer();
  const paths = [];
  const ink = '#191814', cx = 960, cy = 540, scale = 1.17;
  const dotCenter = [423.66, 16.03];
  const marks = [
    [0, 'k|'], [13, 'k@|'], [19, 'k@~|'], [22, 'ke~|'], [25, 'ke~*|'],
    [28, 'kel*|'], [30,'kel#|'], [32,'kelv|'], [33,'kelv+'], [35,'kelv%'],
    [38,'kelvn'], [40,'kelvn:'], [43,'full']
  ];
  const nouns = [
    [1511,'prototype'], [1542,'camera'], [1550,'rover'], [1559,'synth'],
    [1567,'radio'], [1575,'satellite'], [1584,'telescope'], [1592,'pacemaker'], [1600,'moonshot']
  ];
  let paperA, paperB;
  async function init() {
    const [svg,a,b] = await Promise.all([
      fetch('assets/brand/kelvin.svg').then(r=>r.text()),
      ENGINE.image('assets/still/paperA.jpg',true), ENGINE.image('assets/still/paperB.jpg',true)
    ]);
    paperA=a; paperB=b;
    const path = new DOMParser().parseFromString(svg,'image/svg+xml').querySelector('path');
    const original = path.getAttribute('d');
    const contours=original.match(/M[^M]+/g);
    if(contours.length!==8) throw Error('Check the Kelvin artwork before building the reveal');
    const [tx,ty,k]=path.getAttribute('transform').match(/-?[0-9.]+/g).map(Number);
    const transform = new DOMMatrix([k,0,0,k,tx-360,ty-72]);
    function glyph(data) {
      const shape=new Path2D();
      shape.addPath(new Path2D(data),transform);
      return shape;
    }
    for(const group of [[1,7],[5,6],[0],[3],[4],[2]])
      paths.push(glyph(group.map(i=>contours[i]).join(' ')));
    paths.push(glyph(original));
  }
  function orbit(c,n,rad,rx,ry,twist=0) {
    for(let i=0;i<n;i++){
      const a=i*Math.PI*2/n;
      c.beginPath();
      c.ellipse(Math.cos(a)*rad,Math.sin(a)*rad,rx,ry,a+twist,0,2*Math.PI);
      c.fill();
    }
  }
  function ornament(c,key) {
    c.save();
    switch(key) {
      case '@':
        c.translate(163,73); c.transform(1,0,-.218,1,0,0);
        for(let i=0;i<7;i++){
          c.rotate(Math.PI*2/7);
          c.fill(new Path2D('M-15 -10 Q-8 -31 14 -41 Q33 -35 41 -9 L15 -22 Z'));
        }
        break;
      case '~':
        c.translate(254,58); c.transform(1,0,-.216,1,0,0);
        for(let i=-3;i<=3;i++) {
          c.beginPath(); c.ellipse(0,i*14,22,5.2,-.13,0,Math.PI*2); c.fill();
        }
        break;
      case '*':
        c.translate(332,73); orbit(c,12,28,14,5.5,.53); dot(c,0,0,9,ink);
        break;
      case '#':
        c.translate(333,73);
        for(let y=-2;y<=2;y++)for(let x=-2;x<=2;x++)
          dot(c,15*x-y*3,15*y,6.8-.6*Math.abs(x-y),ink);
        break;
      case '+':
        c.translate(432,71); orbit(c,5,26,17,9.5,.55); dot(c,0,0,7,ink);
        break;
      case '%':
        c.translate(472,74);c.transform(1,0,-.221,1,0,0);
        for(let j=0;j<13;j++){
          const h=[8,13,19,39,22,9,15,31,44,30,13,6,4][j];
          c.beginPath(); c.roundRect((j-6)*11-4,-h,8,h*2,4); c.fill();
        }
        break;
      case ':':
        c.translate(...dotCenter); orbit(c,6,10,4.5,4.5);
        break;
    }
    c.restore();
  }
  function mark(c,n) {
    c.fillStyle=ink;
    const state=marks.findLast(([a])=>a<=n)[1];
    if(state==='full') { c.fill(paths[6],'evenodd'); return; }
    for(const [i,ch] of [...state].entries()){
      if(ch==='|') {
        const x=[0,137,235,295,407][i];
        poly(c,[[x+27.5,2],[x+37.5,2],[x+12.5,114],[x+2.5,114]],ink);
      } else if('kelvn'.includes(ch)) c.fill(paths['kelvn'.indexOf(ch)],'evenodd');
      else ornament(c,ch);
    }
  }
  function image(c,n) {
    c.drawImage(paperA,0,0,WIDTH,HEIGHT);
    c.globalAlpha=.22+.078*Math.sin(n*.083)+.032*Math.sin(n*.33);
    c.drawImage(paperB,0,0,WIDTH,HEIGHT);
    c.globalAlpha=1;
  }
  function lock(c,n) {
    c.save(); c.translate(cx,cy); c.scale(scale,scale); c.translate(-280,-58);
    mark(c,n); c.restore();
  }
  function aperture(c,t) {
    const u=ramp(t,97,120), aim=ease(t,97,118);
    const z=scale*Math.exp(4.53*Math.pow(u,2.28));
    const [x,y]=dotCenter;
    c.translate(cx+(x-280)*scale*(1-aim),cy+(y-58)*scale*(1-aim));
    c.rotate(-.116*aim);
    c.scale(z,z);c.translate(-x,-y);
  }
  function open(n) {
    image(print,n);
    if(n<98){lock(print,n);return;}
    const count=17;
    exposure.reset();hole.reset();
    for(const g of [exposure,hole]){
      g.globalCompositeOperation='lighter';
      g.fillStyle='#fff';
    }
    for(let j=0;j<count;j++){
      const t=n+((j+.5)/count-.5)*.49;
      const fade=ease(t,99,104);
      for(const g of [exposure,hole]){
        g.save();
        aperture(g,t);
        if(g===exposure){
          g.globalAlpha=1/count;
          for(let i=0;i<5;i++)g.fill(paths[i],'evenodd');
        }
        g.globalAlpha=(g===exposure?1-fade:fade)/count;
        g.fill(paths[5],'evenodd');
        g.restore();
      }
    }
    exposure.globalCompositeOperation='source-in';
    fill(exposure,ink);
    print.drawImage(exposure.canvas,0,0);
    print.globalCompositeOperation='destination-out';
    print.drawImage(hole.canvas,0,0);
    print.globalCompositeOperation='source-over';
  }
  function ending(n) {
    print.globalAlpha=ease(n,1510,1515);
    if(n>=1677) { lock(print,n-1677);return; }
    print.fillStyle=ink;
    print.textAlign='left';print.textBaseline='alphabetic';
    if(n>=1631) {
      print.textAlign='center';print.font='120px R0'; print.letterSpacing='-4.5px';
      print.fillText('Make yours.',cx,cy+31);
      return;
    }
    const [,noun]=nouns.findLast(([f])=>f<=n);
    print.font='113px R0'; print.letterSpacing='-4.1px';
    const sentence='starts with a board.';
    const left=cx-print.measureText(sentence).width*.5;
    print.fillText('Every',left,514);
    print.fillText(sentence,left,628);
    const x=left+print.measureText('Every').width+25;
    print.save();
    if(noun==='prototype') print.globalAlpha=ease(n,1511,1515);
    VIGNETTES.draw(print,noun,x+49,472,n);
    print.restore();
    print.font='113px Italic';
    print.fillText(noun,x+123,514);
  }
  const overlay=n=>n>=1502&&n<=1514?'print/stamp/'+n+'.png':null;
  function draw(n,board) {
    if(n>=120&&n<1502)return null;
    print.reset();
    if(n<120) open(n);
    else {
      image(print,n);
      if(board){
        const shadow=1-ease(n,1503,1511);
        print.save();
        print.globalAlpha=1-ease(n,1511,1515);
        print.shadowColor='rgba(46,31,14,'+(.24*shadow)+')';
        print.shadowOffsetY=12*shadow;
        print.shadowBlur=34*shadow;
        print.imageSmoothingQuality='high';
        print.drawImage(board,0,0,1920,1080);
        print.restore();
        if(n===1502){
          print.globalCompositeOperation='destination-in';
          fill(print,'rgba(255,255,255,.54)');
          print.globalCompositeOperation='source-over';
        }
      }
      if(n>=1511)ending(n);
    }
    return print.canvas;
  }
  return {init,draw,overlay,marks,nouns};
})();
