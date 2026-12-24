// Small cuts of ink on the same base line as the rotating noun.
window.VIGNETTES = (() => {
  const figures = {
    prototype(g) {
      g.black('M-34-42H34Q42-42 42-34V34Q42 42 34 42H-34Q-42 42-42 34V-34Q-42-42-34-42Z');
      for(const u of [-34,34])for(const v of [-34,34])g.disc(u,v,4.8,true);
      g.rect(-23,-14,27,28,true);g.rect(-20,-11,21,22);
      g.rect(28,-23,8,46,true);g.rect(30,-21,4,42);
      g.rect(-9,23,22,11,true);g.rect(-7,25,18,7);
      for(let i=0;i<4;i++){
        g.rect(-21+i*7,-20,3,4,true);g.rect(-21+i*7,16,3,4,true);
        g.rect(-29,-12+i*7,4,3,true);g.rect(6,-12+i*7,4,3,true);
      }
      g.line([[15,-32],[15,-15],[20,-10],[20,18],[16,22],[16,32]],2.6,true);
      g.line([[8,-29],[-6,-29],[-10,-25],[-27,-25]],2.6,true);
      g.disc(15,-32,3.5,true);g.disc(-18,28,4,true);
    },
    camera(g) {
      g.black('M-46-18H-34L-29-28H-15L-11-34H13L20-22H34V-26H42V-21H47V30H-46Z');
      g.disc(3,5,23,true);g.disc(3,5,19);
      g.disc(3,5,11,true);g.disc(0,7,8);g.disc(8,-2,4,true);
      g.rect(-39,-12,9,4,true);g.rect(-10,-28,19,5,true);
      for(let i=0;i<6;i++)g.rect(31+i*2,-12,1,34,true);
    },
    rover(g) {
      g.line([[-39,24],[-25,4],[10,7],[32,23]],5);
      g.line([[-8,23],[-24,0]],4);g.line([[18,22],[-9,16],[28,2]],3);
      g.black('M-46-11L-21-18 47-8 36 8-33 5Z');
      g.line([[9,-9],[9,-32],[-1,-32]],6);
      g.rect(-4,-41,27,13);g.rect(21,-37,6,9);
      g.disc(2,-35,3,true);g.disc(15,-35,3,true);
      g.line([[-24,-8],[-28,-29]],2.5);g.disc(-28,-29,4);
      for(let j=0;j<4;j++)g.line([[-32+j*16,-6],[-21+j*16,-5]],2,true);
      for(const u of [-37,-8,30]){g.disc(u,24,12);g.disc(u,24,5,true);g.disc(u,24,2);}
    },
    synth(g) {
      g.black('M-42-27H49L43 31H-49Z');
      for(let i=0;i<7;i++)g.disc(-33+i*11,-17,i===0?5:2.4,true);
      g.rect(-38,-7,77,3,true);
      for(let j=0;j<11;j++)g.rect(-41+j*7.3,1,6,24,true);
      for(const j of [0,1,3,4,5,7,8])g.rect(-37+j*7.3,1,4,13);
    },
    radio(g) {
      g.line([[-31,-18],[22,-43]],2.6);g.disc(22,-43,2);
      g.black('M-44-22H43Q48-22 48-15V28Q48 35 41 35H-42Q-48 35-48 28V-16Q-48-22-44-22Z');
      g.rect(-40,-14,80,10,true);
      for(let j=0;j<18;j++)g.rect(-37+j*4,-13,1.3,j%3?4:7);
      g.rect(21,-14,2,10);
      for(let j=0;j<7;j++)g.rect(-40,2+j*4,45,1.8,true);
      for(let j=0;j<2;j++){g.disc(17+j*17,13,7,true);g.disc(18+j*17,14,4.3);}
    },
    satellite(g) {
      g.c.rotate(-.47);
      for(const x of [-49,19]){
        g.rect(x,-14,30,29);
        g.rect(x,0,30,1.6,true);
        for(let i=1;i<=2;i++)g.rect(x+10*i,-14,1.6,29,true);
      }
      g.rect(-26,-3,52,6); g.rect(-13,-20,26,42);
      g.rect(-9,-16,18,8,true);g.disc(1,6,5,true);
      g.black('M-20 24H20Q14 37 0 37Q-14 37-20 24Z');
      g.line([[0,-20],[0,-36]],3);
      g.disc(0,-36,4);
    },
    telescope(g) {
      g.line([[0,0],[-24,41]],4.5);g.line([[0,0],[27,41]],4.5);g.line([[0,0],[0,35]],3);
      g.disc(0,3,8);g.disc(0,3,3,true);
      g.c.rotate(-.46);
      g.black('M-48-14H-37V-18H-15V-23H39V-26H47V4H39V1H-15V-4H-37V-8H-48Z');
      g.rect(33,-22,2,23,true);g.rect(27,-22,1,23,true);
      g.rect(-10,-19,33,2,true);g.rect(-31,-15,16,2,true);
    },
    pacemaker(g) {
      g.path('M-12-25C-47-49-58 14-33 15C-7 19-30-52 6-40S34-31 32-18',3.1);
      g.path('M-5-24C-40-49-46 6-36 7C-24 8-26-53 14-36',1.4);
      g.black('M-18-18Q-23 1-19 20C-16 44 27 45 33 22Q38 8 31-18Z');
      g.rect(-15,-24,40,5);
      g.line([[-16,9],[-5,9],[-1,1],[3,18],[8,-3],[12,9],[29,9]],2.8,true);
      g.rect(-12,-12,36,2,true);
    },
    moonshot(g,t) {
      g.c.rotate(.63);
      g.black('M-13 21L-15-6Q-15-31 0-47Q15-31 15-6L13 21Z');
      g.black('M-16 0Q-27 4-26 32L-14 20ZM16 0Q27 4 26 32L14 20Z');
      g.disc(0,-13,8,true);g.disc(0,-13,4);
      g.rect(-12,13,24,2.1,true);g.rect(-11,24,22,4);
      g.black('M-8 31Q-8 37 0 '+(44+Math.sin(t*1.2)*3)+'Q8 37 8 31Z');
      g.line([[-31,-11],[-25,-11]],2);g.line([[-28,-14],[-28,-8]],2);
      g.line([[21,-32],[34,-32]],2.5);g.line([[27.5,-38],[27.5,-26]],2.5);
    }
  };
  function draw(c,name,x,y,n) {
    c.save();
    c.translate(x,y);c.scale(.93,.93);
    c.lineJoin='round'; c.lineCap='round';
    const cut = w=>w?'#e6e3d6':'#191814';
    const fill=(s,col)=> {c.fillStyle=col;c.fill(new Path2D(s));};
    const path=(s,width,w=false)=>{c.lineWidth=width;c.strokeStyle=cut(w);c.stroke(new Path2D(s));};
    const line=(pts,width,w)=>path('M'+pts.map(a=>a.join(' ')).join('L'),width,w);
    const rect=(x,y,width,height,w=false)=>{c.fillStyle=cut(w);c.fillRect(x,y,width,height);};
    const disc=(x,y,r,w=false)=>dot(c,x,y,r,cut(w));
    figures[name]({c,black:s=>fill(s,cut(false)),white:s=>fill(s,cut(true)),path,line,rect,disc},n);
    c.restore();
  }
  return {draw};
})();
