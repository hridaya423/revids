(() => {
  const A = "assets/typing/";
  K.fontFace("Roboto Mono", "RobotoMono.ttf");
  let D, polys;
  const coinSprite = {}, tileSprite = { pr: {}, ae: {} };
  for (let n = 190; n <= 200; n++) coinSprite[n] = K.image(`${A}coin${n}.webp`);
  for (let n = 190; n <= 220; n++) { tileSprite.pr[n] = K.image(`${A}pr${n}.webp`); if (n <= 216) tileSprite.ae[n] = K.image(`${A}ae${n}.webp`); }
  const ring = K.image(`${A}ring.png`), portrait = K.image(`${A}portrait.webp`);
  const PLANTS = ["t", "tl", "tr", "br", "b", "bl"];
  const leafArt = Object.fromEntries(["back", "p", ...PLANTS].map((k) => [k, K.image(`${A}leaf-${k}.webp`)]));
  let sway;
  K.pending.push(fetch(`${A}leaves.json`).then((r) => r.json()).then((d) => { sway = d; }));
  K.pending.push(fetch(`${A}data.json`).then((r) => r.json()).then((d) => { D = d; polys = d.polys; }));

  const BG = `uniform vec3 g[198],waves[600],pl[5];uniform vec2 ph[5];uniform float shift;uniform sampler2D ring;
uniform vec3 T;uniform float rad,full;
vec4 bs(float t,float n){t=clamp(t,0.,1.)*(n-3.);float i=min(floor(t),n-4.),f=t-i;return vec4(i,f,0,0);}
vec4 wt(float f){return vec4((1.-f)*(1.-f)*(1.-f),3.*f*f*f-6.*f*f+4.,-3.*f*f*f+3.*f*f+3.*f+1.,f*f*f)/6.;}
void main(){
  vec2 sp=uv*vec2(1280,720),p=(sp-T.xy)/T.z;
  vec4 bx=bs(p.x/1280.,18.),by=bs(p.y/720.,11.),wx=wt(bx.y),wy=wt(by.y);
  vec3 col=vec3(0);
  for(int l=0;l<4;l++)for(int k=0;k<4;k++)col+=g[(int(by.x)+l)*18+int(bx.x)+k]*wy[l]*wx[k];
  vec2 e=texture(ring,(clamp(p/4.,vec2(0),vec2(320,180))+.5)/vec2(321,181)).rg*255.;
  float turn=6.2831853*((e.x*256.+e.y)/1000.-20.-shift);
  vec2 q=clamp(p/vec2(1280,720),0.,1.)*vec2(9,5),c=min(floor(q),vec2(8,4)),f=q-c;
  ivec4 at=(int(c.y)*10+int(c.x)+ivec4(0,1,10,11))*10;
  vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y);
  for(int k=0;k<10;k++){
    float a=turn*float(k/2+1);
    col+=(waves[at.x+k]*w.x+waves[at.y+k]*w.y+waves[at.z+k]*w.z+waves[at.w+k]*w.w)*(k%2==0?cos(a):sin(a));
  }
  col/=255.;
  const float lat[5]=float[5](20.3,20.4,9.25,9.25,9.25);
  const float K4[5]=float[5](.22,.19,.26,.26,.24);
  const vec4 reg[5]=vec4[5](vec4(0,0,330,200),vec4(860,420,1280,720),vec4(0,0,230,720),vec4(1080,200,1280,620),vec4(960,0,1280,200));
  for(int i=0;i<5;i++){
    float P=lat[i];vec2 o1=ph[i],d=p-o1;
    vec2 ab=floor(vec2(d.x+d.y,d.x-d.y)/P+.5),node=o1+P*vec2(ab.x+ab.y,ab.x-ab.y)*.5;
    if(node.x<reg[i].x||node.y<reg[i].y||node.x>=reg[i].z||node.y>=reg[i].w)continue;
    vec2 X=(node-vec2(640,360))/640.;
    float f=clamp(pl[i].x+pl[i].y*X.x+pl[i].z*X.y,0.,.75);
    f*=(reg[i].x<=0.?1.:smoothstep(reg[i].x,reg[i].x+60.,node.x))*(reg[i].z>=1280.?1.:smoothstep(reg[i].z,reg[i].z-90.,node.x))*(reg[i].w>=720.?1.:smoothstep(reg[i].w,reg[i].w-90.,node.y));
    if(f<=0.)continue;
    float r=P*K4[i]*sqrt(min(f/.55,1.)),cov=smoothstep(r+1.1,r-.9,length(p-node));
    col=mix(col,vec3(.97,1.,.98),cov*min(.85,f*1.5));
  }
  float alpha=1.;
  if(full<.5){
    vec2 h=vec2(640,360)*T.z,c=T.xy+h,k=abs(sp-c)-h+rad;
    alpha=clamp(.5-(length(max(k,0.))+min(max(k.x,k.y),0.)-rad)*1.5,0.,1.);
  }
  o=vec4(col,alpha);
}`;

  const hash = (i, j, k) => {
    let h = (Math.imul(i, 0x27d4eb2d) + Math.imul(j, 0x165667b1) + Math.imul(k, 0x9e3779b1)) | 0;
    h = Math.imul(h ^ (h >>> 16), 0x85ebca6b);
    h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };
  const cardGeom = (n) => {
    if (n < 202) return { x: 0, y: 0, s: 1, rad: 0 };
    const [x0, y0] = D.card[Math.min(n, 221)];
    const s = n <= 215 ? ((640 - x0) / 640 + (360 - y0) / 360) / 2 : (360 - y0) / 360;
    return { x: n <= 215 ? 640 - 640 * s : x0, y: y0, s: Math.min(1, s), rad: n < 206 ? 3 : n < 209 ? 4 + (n - 206) * 2.5 : 32 };
  };

  const DOTS_AT = ["tl", "br", "l", "r", "tr"];

  function background(c, n, g) {
    const b = D.bg, m = Math.min(n, 221);
    c.drawImage(K.gl(BG, {
      g: b.grid.flat(), waves: b.waves.flat(), ring, shift: 0.105 * (m - 200), T: [g.x, g.y, g.s], rad: g.rad, full: n < 202 ? 1 : 0,
      pl: DOTS_AT.flatMap((k) => D.dots[k][m].slice(0, 3)), ph: DOTS_AT.flatMap((k) => D.dots[k][m].slice(3)),
    }), 0, 0);
  }

  const jag = (q) => q.flatMap((a, i) => {
    const b = q[(i + 1) % q.length], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy), steps = Math.max(1, Math.round(len / 9));
    return Array.from({ length: steps }, (_, k) => {
      const w = k ? (hash(a[0] + k, a[1], b[0]) - 0.5) * Math.min(9, len * 0.12) : 0;
      return [a[0] + (dx * k) / steps - (dy / len) * w, a[1] + (dy * k) / steps + (dx / len) * w];
    });
  });
  const tracePolys = (c, list) => {
    c.beginPath();
    for (const q of list) { q.forEach((p, i) => (i ? c.lineTo(p[0] * 1.5, p[1] * 1.5) : c.moveTo(p[0] * 1.5, p[1] * 1.5))); c.closePath(); }
  };

  const soften = (q) => q.map((p, i) => [0, 1].map((k) => (q[(i + q.length - 1) % q.length][k] + 2 * p[k] + q[(i + 1) % q.length][k]) / 4));
  const fibres = (c, list, k) => {
    c.lineCap = "round";
    for (const q of list) q.forEach((a, i) => {
      const b = q[(i + 1) % q.length], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
      if (!len) return;
      const steps = Math.ceil(len / 3.5), nx = -dy / len, ny = dx / len;
      for (let j = 0; j < steps; j++) {
        const u = (j + 0.5) / steps, x = a[0] + dx * u, y = a[1] + dy * u;
        const h = (m) => hash(Math.round(x * 3), Math.round(y * 3), m);
        const swell = hash(Math.round(x / 17), Math.round(y / 17), 31);
        const wide = k * (0.6 + 8 * swell * swell * (0.3 + h(32)));
        c.strokeStyle = `rgba(236,252,255,${0.6 + 0.4 * h(33)})`;
        c.lineWidth = wide;
        c.beginPath();
        c.moveTo((x - dx / steps / 2 + (h(34) - 0.5) * 3) * 1.5, (y - dy / steps / 2 + (h(35) - 0.5) * 3) * 1.5);
        c.lineTo((x + dx / steps / 2 + (h(36) - 0.5) * 3) * 1.5, (y + dy / steps / 2 + (h(37) - 0.5) * 3) * 1.5);
        c.stroke();
        for (let m = 0; m < 3; m++) {
          if (h(50 + m) > 0.25 + 0.6 * swell) continue;
          const reach = (h(53 + m) - 0.5) * (6 + 18 * swell * swell), along = (h(56 + m) - 0.5) * 8;
          const px = x + nx * reach + (dx / len) * along, py = y + ny * reach + (dy / len) * along;
          c.lineWidth = 0.7 + 2.2 * h(59 + m) * h(59 + m);
          c.beginPath(); c.moveTo(px * 1.5, py * 1.5);
          c.lineTo((px + (h(62 + m) - 0.5) * 5) * 1.5, (py + (h(65 + m) - 0.5) * 5) * 1.5); c.stroke();
        }
      }
    });
  };
  const extent = (q) => Math.max(...q.map((p) => p[0])) - Math.min(...q.map((p) => p[0])) + Math.max(...q.map((p) => p[1])) - Math.min(...q.map((p) => p[1]));

  function plant(l, img, [a, b, c, d, e, f]) {
    l.setTransform(1.5, 0, 0, 1.5, 0, 0);
    l.transform(a, b, c, d, e, f);
    l.drawImage(img, -160, -90, 1600, 900);
    l.resetTransform();
  }

  function foliage(c, n) {
    const l = K.layer("ty-fol");
    const drift = [0, 0, 0];
    for (const k of PLANTS) {
      const [a, b, q, d, e, f] = sway[k][n];
      drift[0] += Math.hypot(a, b) / 6; drift[1] += (a * 640 + q * 360 + e - 640) / 6; drift[2] += (b * 640 + d * 360 + f - 360) / 6;
    }
    const s = Math.max(0.98, drift[0]), far = K.clamp(drift[1] / 2, -60, 60), low = K.clamp(drift[2] / 2, -40, 40);
    l.filter = "blur(1.2px)";
    plant(l, leafArt.back, [s, 0, 0, s, 640 * (1 - s) + far, 360 * (1 - s) + low]);
    l.filter = "none";
    l.globalCompositeOperation = "screen";
    for (const [x, y, r, a] of [[720, -120, 900, 0.7], [640, 40, 430, 0.35]]) {
      const glow = l.createRadialGradient(x, y, 0, x, y, r);
      glow.addColorStop(0, `rgba(235,255,255,${a})`); glow.addColorStop(0.5, `rgba(170,245,250,${a * 0.4})`); glow.addColorStop(1, "rgba(170,245,250,0)");
      l.fillStyle = glow; l.fillRect(0, 0, 1920, 1080);
    }
    l.globalCompositeOperation = "source-over";
    for (const k of PLANTS) plant(l, leafArt[k], sway[k][n]);
    if (n >= 220) {
      const z = 1 + (n - 220) * 0.12;
      plant(l, leafArt.p, [z, 0, 0, z, 640 * (1 - z), 300 * (1 - z)]);
    }
    l.globalCompositeOperation = "lighten"; l.fillStyle = "rgb(24,34,44)"; l.fillRect(0, 0, 1920, 1080);
    l.globalCompositeOperation = "screen"; l.fillStyle = "rgba(190,235,245,.07)"; l.fillRect(0, 0, 1920, 1080);
    l.globalCompositeOperation = "source-over";
    const sun = l.createRadialGradient(90, -60, 0, 90, -60, 460);
    sun.addColorStop(0, "rgba(255,255,255,.7)"); sun.addColorStop(0.45, "rgba(220,250,255,.14)"); sun.addColorStop(1, "rgba(220,250,255,0)");
    l.fillStyle = sun; l.fillRect(0, 0, 1920, 1080);
    if (n === 222) {
      const g = l.createLinearGradient(0, 850, 0, 1080);
      g.addColorStop(0, "rgb(120,218,228)"); g.addColorStop(1, "rgb(58,150,178)");
      l.globalAlpha = 0.93; l.fillStyle = g; l.fillRect(0, 0, 1920, 1080); l.globalAlpha = 1;
    }
    const list = polys[n] && (n >= 220 ? polys[n].map(soften).map(jag) : polys[n].filter((q) => n >= 214 || extent(q) > 40).map(soften));
    if (list) {
      const pieces = n >= 220;
      l.save();
      l.fillStyle = "#000";
      l.globalCompositeOperation = pieces ? "destination-in" : "destination-out";
      tracePolys(l, list);
      l.fill("evenodd");
      l.globalCompositeOperation = "source-atop";
      fibres(l, pieces ? list : list.filter((q) => extent(q) > 60), pieces ? 1.15 : 1);
      l.restore();
      if (!pieces) {
        l.save();
        l.globalCompositeOperation = "destination-over";
        l.fillStyle = "#2a2837";
        if (n < 220) l.fillRect(0, 0, 1920, 1080);
        l.restore();
        for (let k = 0; k < 40 && n < 220; k++) {
          const x = K.rand(k, 3) * 1920, y = K.rand(k, 4) * 1080;
          l.save(); tracePolys(l, list); l.clip("evenodd"); l.fillStyle = "rgba(190,210,230,.45)"; l.fillRect(x, y, 2.5, 2.5); l.restore();
        }
      }
    }
    c.drawImage(l.canvas, 0, 0);
  }

  function tile(c, key, n, m = n, dx = 0, pixel = 0) {
    const [cx, cy, s] = D.tiles[key][m], img = tileSprite[key][m];
    const size = Math.ceil((s * 1.5 * 3.4) / 2) * 2, x = cx * 1.5 - size / 2 + dx, y = cy * 1.5 - size / 2;
    const l = K.layer("ty-tile", size, size);
    l.drawImage(img, 0, 0, size, size);
    const [a, b] = D.lift[key][m] || [0, 0];
    if (a || b) {
      l.globalCompositeOperation = "screen";
      const g = l.createLinearGradient(0, size * 0.2, 0, size * 0.8);
      g.addColorStop(0, `rgba(150,138,140,${a})`); g.addColorStop(1, `rgba(140,128,130,${b})`);
      l.fillStyle = g; l.fillRect(0, 0, size, size);
      l.globalCompositeOperation = "destination-in";
      l.drawImage(img, 0, 0, size, size);
    }
    if (!pixel) return c.drawImage(l.canvas, x, y);
    const k = Math.ceil(size / pixel), p = K.layer("ty-pix", k, k);
    p.drawImage(l.canvas, 0, 0, k, k);
    c.save(); c.imageSmoothingEnabled = false; c.drawImage(p.canvas, x, y, k * pixel, k * pixel); c.restore();
  }

  function faceQuad([cx, cy, s, rx, ry, rz]) {
    return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => {
      let X = x, Y = y * Math.cos(rx), Z = y * Math.sin(rx);
      [X, Z] = [X * Math.cos(ry) + Z * Math.sin(ry), -X * Math.sin(ry) + Z * Math.cos(ry)];
      [X, Y] = [X * Math.cos(rz) - Y * Math.sin(rz), X * Math.sin(rz) + Y * Math.cos(rz)];
      const k = 9 / (9 + Z);
      return [(cx + s * X * k) * 1.5, (cy + s * Y * k) * 1.5];
    });
  }

  const SWEEP = { 195: [[-0.68, 0.34, 0.85]], 196: [[-0.05, 0.3, 0.9], [0.48, 0.17, 0.75]], 197: [[0.72, 0.18, 0.7]] };
  function coin(c, n) {
    const pose = D.coin[n], q = faceQuad(pose);
    K.quad(c, portrait, q, { rad: portrait.width / 2 });
    const H = K.homography(q), disc = () => {
      c.beginPath();
      for (let i = 0; i < 64; i++) { const a = (i / 64) * Math.PI * 2; c[i ? "lineTo" : "moveTo"](...K.map(H, 0.5 + Math.cos(a) / 2, 0.5 + Math.sin(a) / 2)); }
      c.closePath();
    };
    const s = pose[2] * 1.5, x = pose[0] * 1.5, y = pose[1] * 1.5;
    if (n >= 195) {
      c.save(); disc(); c.clip();
      c.fillStyle = `rgba(255,250,240,${n <= 197 ? 0.07 : 0.05})`; c.fillRect(x - 2 * s, y - 2 * s, 4 * s, 4 * s);
      c.translate(x, y); c.rotate(Math.PI / 4);
      for (const [o, w, a] of SWEEP[n] || []) {
        const g = c.createLinearGradient(0, -(o + w) * s, 0, -(o - w) * s);
        g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.5, `rgba(255,255,255,${a})`); g.addColorStop(1, "rgba(255,255,255,0)");
        c.fillStyle = g; c.fillRect(-2 * s, -(o + w) * s, 4 * s, 2 * w * s);
      }
      c.restore();
    }
    const size = Math.ceil((s * 2.7) / 2) * 2;
    c.drawImage(coinSprite[n], x - size / 2, y - size / 2, size, size);
  }

  const BADGE = { 194: [725.9, 273.6, 7.7], 195: [726.2, 218.1, 37], 196: [724.4, 191.1, 44], 197: [719.6, 177.5, 43], 198: [711, 172.6, 36.5], 199: [694.9, 173.9, 24.4] };
  function badge(c, [x, y, r]) {
    K.at(c, x * 1.5, y * 1.5, 0, (r * 1.5) / 60, (c) => {
      c.shadowColor = "rgba(40,60,20,.3)"; c.shadowBlur = 8; c.shadowOffsetY = 3;
      c.fillStyle = "#fbfdf6"; c.beginPath(); c.arc(0, 0, 71, 0, 7); c.fill();
      c.shadowColor = "transparent";
      const g = c.createRadialGradient(0, 0, 5, 0, 0, 60);
      g.addColorStop(0, "#353335"); g.addColorStop(1, "#2a292b");
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, 59.5, 0, 7); c.fill();
      K.text(c, "1", 1, 24, { f: "Inter Text", w: 800, size: 70, align: "center" });
    });
  }

  const TRACK = {
    190: { r: [[219, 0, 1059, 655], [355, 610, 370, 618], [374, 621, 394, 639], [393, 637, 410, 645], [404, 643, 420, 652], [485, 638, 527, 720], [533, 635, 561, 652], [563, 642, 582, 652], [970, 0, 985, 4]],
      d: [[363, 614], [385, 630], [401, 641], [412, 648], [506, 679], [548, 642], [572, 647], [639, 328], [977, 2]],
      t: [[355, 601, 532, 915], [374, 613, 560, 932], [392, 627, 587, 956], [410, 633, 605, 964], [504, 632, 726, 944], [534, 624, 806, 950], [561, 632, 844, 961]],
      p: [[977, 2, 700, 0, 480, 80, 410, 325], [410, 325, 370, 430, 360, 560, 363, 614], [639, 328, 850, 330, 970, 220, 977, 2], [639, 328, 660, 450, 620, 590, 520, 610], [363, 614, 380, 690, 450, 700, 506, 679], [412, 648, 450, 610, 520, 640, 572, 647]],
      a: [[520, 151, 2.4], [886, 253, -0.6], [603, 548, -1.5], [480, 606, 3.1], [455, 685, 0.2], [540, 682, -0.4]] },
    191: { r: [[289, 223, 431, 481], [311, 437, 365, 508], [403, 163, 491, 360], [519, 92, 621, 298], [664, 1, 795, 229], [810, 0, 957, 68], [803, 1, 815, 12]],
      d: [[338, 473], [360, 353], [447, 262], [570, 195], [730, 115], [883, 35], [808, 6]],
      t: [[289, 214, 431, 334], [311, 427, 464, 654], [403, 154, 602, 244], [519, 83, 777, 137]],
      p: [[808, 6, 690, 0, 600, 50, 570, 195], [570, 195, 500, 175, 460, 220, 447, 262], [447, 262, 380, 275, 355, 310, 360, 353], [360, 353, 310, 395, 310, 430, 338, 473], [338, 473, 600, 505, 840, 340, 883, 35], [883, 35, 800, 10, 750, 60, 730, 115], [730, 115, 775, 110, 800, 80, 808, 6]],
      a: [[645, 40, 2.6], [495, 197, 2.8], [383, 282, 2.5], [320, 402, 1.9], [715, 393, -0.6], [790, 35, 2.6]] },
    192: { r: [[334, 293, 408, 397], [400, 205, 472, 343], [519, 134, 586, 279], [664, 44, 749, 205], [828, 0, 923, 46], [821, 0, 835, 4]],
      d: [[371, 346], [437, 272], [552, 206], [707, 124], [875, 23]],
      t: [[334, 279, 503, 442], [400, 191, 601, 309], [519, 119, 782, 200], [664, 28, 1001, 65]],
      p: [[875, 23, 770, 10, 710, 60, 707, 124], [707, 124, 620, 100, 575, 140, 552, 206], [552, 206, 480, 190, 440, 225, 437, 272], [437, 272, 390, 280, 368, 310, 371, 346], [371, 346, 560, 370, 800, 280, 875, 23]],
      a: [[760, 30, 2.7], [640, 120, 2.8], [478, 207, 2.7], [395, 292, 2.4], [680, 301, -0.7]] },
    193: { r: [[424, 297, 441, 312]], d: [[432, 304]], t: [[422, 283, 636, 447]], p: [], a: [] },
  };
  function overlays(c, n) {
    const o = TRACK[n];
    if (!o) return;
    c.save(); c.scale(1.5, 1.5);
    for (const p of o.p) K.dash(c, (c) => { c.moveTo(p[0], p[1]); c.bezierCurveTo(...p.slice(2)); }, { lw: 1, dash: [4, 4], alpha: 0.75 });
    c.strokeStyle = "rgba(255,255,255,.8)"; c.lineWidth = 1;
    for (const [x, y, a] of o.a) K.at(c, x, y, a, 1, (c) => { K.poly(c, [[-6, -5], [3, 0], [-6, 5]], false); c.stroke(); });
    c.strokeStyle = "#f4231c"; c.lineWidth = 1.1;
    for (const [x0, y0, x1, y1] of o.r) c.strokeRect(x0, y0, x1 - x0, y1 - y0);
    c.fillStyle = "#12f52a";
    for (const [x, y] of o.d) { c.beginPath(); c.arc(x, y, 3, 0, 7); c.fill(); }
    for (const [x, y, tx, ty] of o.t) K.text(c, `x: ${tx}  y: ${ty}`, x, y, { f: "Inter Text", size: 13.5, ls: 0.05, fill: "rgba(255,255,255,.95)" });
    c.restore();
    if (n === 193) { c.fillStyle = "#333"; c.beginPath(); c.arc(1083, 663, 3, 0, 7); c.fill(); }
  }

  const BAR = [[201, [326, 249, 969, 460]], [202, [280, 243, 1020, 465]], [203, [258, 238, 1041, 465]], [204, [252, 240, 1059, 470]], [205, [245, 241, 1064, 470]], [207, [235.5, 247, 1066, 474]]];
  const AVATAR = [[201, [387, 327, 54]], [202, [345, 325, 49]], [203, [326, 322, 46]], [204, [315, 320, 46]], [205, [309, 320, 45]], [207, [302.5, 321, 47]]];
  const TYPED = { 202: "mak", 203: "making", 204: "making you", 205: "making your v", 206: "making your vid" };
  const CARET = new Set([201, 202, 203, 204, 205, 206, 207, 208, 211, 212, 213, 217, 218]);
  const DOTS = { 202: [-7, -3, 0], 203: [-1, -4, -1], 204: [1, -2, -7], 208: [-1.5, 0, 0], 209: [-7, -4, 0], 210: [-1.5, -7, -7], 211: [0, -0.5, -5], 215: [-6, -1, 0], 216: [-9, -9, -4], 217: [-3, -8, -12], 218: [-2, -2, -2], 219: [-6, -1, 0] };
  const SHOWREEL = { 202: [288, 0.6], 203: [283, 0.8], 204: [284, 0.82], 205: [277, 0.9] };
  const MOTION = { 202: [440, 0.411], 203: [424, 0.74], 204: [409, 0.773], 205: [400, 0.9] };
  const TEXT_X = { 202: 618, 203: 605, 204: 601 };
  const SEND = { 203: [991, 421, 11], 204: [1006, 421, 18], 205: [1009, 423, 22] };

  const DY = [[201, 14], [202, 14], [203, 10], [204, 7], [205, 3], [206, 1], [207, -1], [208, -2], [209, -5], [213, -5], [214, -4], [215, -3]];
  const CHIP_D = { 201: [0, 0], 202: [8, -6], 203: [-2, -4], 204: [0, -3], 205: [0, -3], 206: [1, -1], 207: [1, 0], 208: [-1, 0], 215: [-2, 1] };
  const BAR_DY = { 202: 5, 203: 8, 204: 4, 205: 3 };

  function glass(c, pts, r, blurFrom) {
    const path = () => {
      c.beginPath();
      pts.forEach((p, i) => {
        const a = pts[(i + 3) % 4];
        if (!i) c.moveTo((a[0] + p[0]) / 2, (a[1] + p[1]) / 2);
        c.arcTo(p[0], p[1], pts[(i + 1) % 4][0], pts[(i + 1) % 4][1], r);
      });
      c.closePath();
    };
    const [tl, , br] = pts, h = br[1] - tl[1];
    c.save();
    c.shadowColor = "rgba(70,110,10,.2)"; c.shadowBlur = 45; c.shadowOffsetY = 18;
    path(); c.fillStyle = "rgba(225,240,150,.12)"; c.fill();
    c.restore();
    c.save(); path(); c.clip();
    if (blurFrom) { c.filter = "blur(7px)"; c.drawImage(blurFrom, 0, 0); c.filter = "none"; }
    c.fillStyle = "rgba(226,236,190,.34)"; c.fillRect(0, 0, 1920, 1080);
    const g = c.createLinearGradient(0, tl[1], 0, br[1]);
    g.addColorStop(0, "rgba(255,255,255,.16)"); g.addColorStop(0.2, "rgba(255,255,255,0)"); g.addColorStop(0.85, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(255,255,255,.14)");
    c.fillStyle = g; c.fillRect(0, tl[1], 1920, h);
    path(); c.lineWidth = 22; c.strokeStyle = "rgba(255,255,255,.13)"; c.filter = "blur(5px)"; c.stroke(); c.filter = "none";
    c.restore();
    const e = c.createLinearGradient(0, tl[1], 0, br[1]);
    e.addColorStop(0, "rgba(255,255,255,.98)"); e.addColorStop(0.5, "rgba(245,252,220,.55)"); e.addColorStop(1, "rgba(168,190,140,.75)");
    path(); c.lineWidth = 4; c.strokeStyle = e; c.stroke();
    c.save(); c.lineCap = "round"; c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 5; c.filter = "blur(2px)";
    c.beginPath(); c.arc(pts[1][0] - r, pts[1][1] + r, r - 12, -1.25, -0.15); c.stroke();
    c.restore();
  }

  function chip(c, x, y, w, label, icon, k) {
    K.at(c, x, y, 0, k, (c) => {
      c.fillStyle = "rgba(248,255,250,.96)"; K.rr(c, 0, -25.5, w, 51, 25.5); c.fill();
      c.fillStyle = "#15191f";
      if (icon === "play") K.poly(c, [[22, -10], [40, 0], [22, 10]]); else K.poly(c, [[21, 0], [33, -12], [45, 0], [33, 12]]);
      c.fill();
      K.text(c, label, 54, 6.5, { f: "Inter Text", w: 450, size: 18.5, fill: "#20262c" });
    });
  }

  function content(c, n, blurFrom) {
    if (n < 201) return;
    const m = Math.min(n, 221), at = (v) => v * 1.5, unit = 1.5 / cardGeom(n).s;
    const [x0, y0, x1, y1] = K.track(BAR, m).map((v, i) => at(v) + (i % 2 ? (BAR_DY[n] || 0) * unit : 0));
    const shift = (dx, dy, fn) => { c.save(); c.translate(dx * unit, dy * unit); fn(); c.restore(); };
    const [chipX, chipY] = CHIP_D[n] || [-5, 0];
    glass(c, [[x0, y0 + 3], [x1, y0 - 4], [x1 - 2, y1 + 4], [x0 + 6, y1 - 3]], 92, blurFrom);
    const [ax, ay, ar] = K.track(AVATAR, m).map(at), size = (ar / 1.05) * 2.7;
    c.save(); c.translate(n === 201 ? 0 : -3.5 * unit, -1.5 * unit);
    c.save(); c.beginPath(); c.arc(ax, ay, ar / 1.05, 0, 7); c.clip(); c.drawImage(portrait, ax - ar, ay - ar, 2 * ar, 2 * ar); c.restore();
    c.drawImage(coinSprite[194], ax - size / 2, ay - size / 2, size, size);
    c.restore();

    c.save(); c.translate((n === 201 ? 3 : -2) * unit, -3 * unit);
    const full = "making your video", str = n === 201 ? "" : TYPED[n] ?? full;
    const style = { f: "Inter Text", w: 510, ls: -0.019 };
    const fit = K.fit(c, full, TEXT_X[n] || 599.5, (TEXT_X[n] || 599.5) + 764.5, style), ink = n === 213 ? "#3d4147" : "#10141f";
    const type = (t, x, fill) => (t ? K.text(c, t, x, 517, { ...style, size: fit.size, fill }) : 0);
    const sweep = n >= 211 && n <= 213;
    let w = 0;
    (sweep ? ["making ", "your ", "video"] : [str]).forEach((word, i) => {
      if (word) w += K.text(c, word, fit.x + w, 517, { ...style, size: fit.size, fill: sweep && i === n - 211 ? "#3d4147" : "#10141f" });
    });
    if (CARET.has(n)) {
      c.fillStyle = ink;
      if (n === 201) K.at(c, 736, 481, -0.04, 1, (c) => c.fillRect(-3.5, -47, 7, 94));
      else c.fillRect(fit.x + w + 9, 424, 5.5, 108);
    }

    c.restore();
    if (n >= 202) shift(chipX, chipY, () => {
      const [sx, sk] = SHOWREEL[n] || [267, 1], [mx, mk] = MOTION[n] || [393, 1];
      chip(c, sx * 1.5, 636.5, 169, "Showreel", "play", sk);
      chip(c, mx * 1.5, 636.5, 146, "Motion", "diamond", mk);
    });
    c.save(); c.translate(2 * unit, -3 * unit);
    if (n >= 203) {
      K.at(c, n < 205 ? 1402 + (n - 203) * 6 : 1415, n < 205 ? 632 : 637, 0, 1, (c) => {
        c.strokeStyle = "#1b1f24"; c.lineWidth = n === 203 ? 3.5 : 4.6; c.lineCap = "round";
        const k = n === 203 ? 0.75 : n === 204 ? 0.85 : 1;
        c.scale(k, k);
        c.beginPath();
        c.moveTo(8, -14); c.lineTo(8, 17); c.arc(0, 17, 8, 0, Math.PI); c.lineTo(-8, -18); c.arc(4, -18, 12, Math.PI, 0); c.lineTo(16, 17); c.arc(0, 17, 16, 0, Math.PI); c.lineTo(-16, -10);
        c.translate(-2, 0); c.stroke();
      });
      const [bx, by, br] = SEND[n] || [1009.3, 424.7, 28.7];
      c.fillStyle = n >= 209 ? "#fff" : "rgba(240,240,205,.75)";
      c.beginPath(); c.arc(bx * 1.5, by * 1.5, br * 1.5, 0, 7); c.fill();
      K.at(c, bx * 1.5, by * 1.5, 0, br / 28.7, (c) => {
        c.strokeStyle = "#1b1f24"; c.lineWidth = 4.6; c.lineCap = "round"; c.lineJoin = "round";
        c.beginPath(); c.moveTo(0, 15); c.lineTo(0, -15); c.moveTo(-13, -2); c.lineTo(0, -15); c.lineTo(13, -2); c.stroke();
      });
    }

    c.restore();
    const alpha = n === 201 ? 0.08 : n === 202 ? 0.45 : 1;
    c.save(); c.translate(0, (n >= 216 ? -3 : K.track(DY, n)) * unit); c.globalAlpha *= alpha; c.fillStyle = "#12161c";
    (DOTS[n] || [0, 0, 0]).forEach((dy, i) => { c.beginPath(); c.arc(at(493.3 + i * 19.3), at(541.2 + dy), 7.6, 0, 7); c.fill(); });
    const mono = { f: "Roboto Mono", w: 400 }, label = "32Bits is typing", m2 = K.fit(c, label, at(556.5), at(790.5), mono);
    K.text(c, label, m2.x, 832, { ...mono, size: m2.size, fill: "#12161c" });
    c.restore();
  }

  // Leading edge of the break-up: x at each y, in half film pixels.
  const FRONT = {
    217: [[104, 792], [140, 778], [190, 748], [250, 694], [300, 684], [350, 664], [380, 596], [430, 548]],
    218: [[115, 690], [150, 640], [200, 566], [250, 596], [300, 505], [350, 474], [420, 486]],
    219: [[125, 450], [160, 520], [200, 496], [250, 452], [300, 424], [350, 404], [396, 380], [412, 250]],
    220: [[115, 430], [160, 372], [200, 326], [260, 330], [300, 345], [380, 372]],
    221: [[115, 345], [170, 300], [230, 288], [300, 276], [380, 270]],
    222: [[100, 120], [400, 120]],
  };
  const LOOSE = [[784, 224], [746, 290], [774, 281], [789, 298], [802, 304], [774, 413], [803, 403], [632, 422], [670, 432], [686, 450], [705, 450], [727, 441], [671, 443], [789, 288]];
  const SPREAD = { 217: 150, 218: 210, 219: 270, 220: 300, 221: 330, 222: 560 };
  const STEM = { 217: [[704, 440], [742, 330], [764, 230]], 218: [[700, 420], [738, 325], [762, 230]], 219: [[706, 392], [752, 300], [792, 190]] };

  function behind(c, n) {
    if (!STEM[n]) return;
    const l = K.layer("ty-behind"), edge = FRONT[n];
    l.save(); l.scale(2, 2);
    l.filter = "blur(5px)";
    l.fillStyle = "#4cc4dc"; K.poly(l, [...edge.map(([y, x]) => [x - 50, y]), [735, 424], [752, 330], [770, 220], [744, 112]]); l.fill();
    l.globalCompositeOperation = "source-atop";
    l.filter = "blur(7px)";
    for (let k = 0; k < 60; k++) {
      const x = 400 + 380 * hash(k, 3, 1), y = 110 + 320 * hash(k, 3, 2);
      l.fillStyle = hash(k, 3, 3) < 0.5 ? "rgba(120,228,240,.5)" : "rgba(38,140,170,.35)";
      l.beginPath(); l.ellipse(x, y, 6 + 10 * hash(k, 3, 4), 22 + 30 * hash(k, 3, 5), 0.15, 0, 7); l.fill();
    }
    l.globalCompositeOperation = "source-over";
    const [s0, s1, s2] = STEM[n];
    l.filter = "blur(.6px)";
    for (let k = 0; k < 90; k++) {
      const u = hash(k, 5, 1), v = hash(k, 5, 2) - 0.5;
      l.fillStyle = ["#3f4676", "#2c2f55", "#6f79a8", "#a8b4d8"][(hash(k, 5, 3) * 4) | 0];
      l.beginPath(); l.arc(K.lerp(s0[0], s1[0], u) + v * 70 + 14, K.lerp(s0[1], s1[1], u) + 40 * v, 1.5 + 3 * hash(k, 5, 4), 0, 7); l.fill();
    }
    const curve = (w, col, d) => { l.beginPath(); l.moveTo(s0[0] + d, s0[1]); l.quadraticCurveTo(s1[0] + d, s1[1], s2[0] + d, s2[1]); l.lineWidth = w; l.lineCap = "round"; l.strokeStyle = col; l.stroke(); };
    const blade = (w, col, d) => {
      const nx = s2[1] - s0[1], ny = s0[0] - s2[0], m = Math.hypot(nx, ny), at = (q) => [(s0[0] + s2[0]) / 2 + (nx / m) * q + d, (s0[1] + s2[1]) / 2 + (ny / m) * q];
      l.beginPath(); l.moveTo(...s0); l.quadraticCurveTo(...at(w), ...s2); l.quadraticCurveTo(...at(-w * 0.55), ...s0); l.fillStyle = col; l.fill();
    };
    blade(26, "#6b7a18", 0); blade(15, "#a3ad2a", -3); curve(1.6, "#4d5a14", 1);
    if (n === 219) {
      l.filter = "none"; l.fillStyle = "#14161c";
      const crack = (pts, w) => {
        const top = [], low = [];
        pts.forEach(([x, y], i) => { const r = w * (0.3 + hash(i, w, 6)); top.push([x + 3 * hash(i, w, 7), y - r]); low.unshift([x, y + r]); });
        K.poly(l, [...top, ...low]); l.fill();
      };
      crack([[420, 296], [440, 312], [462, 308], [482, 326], [508, 322], [530, 334], [556, 332], [584, 348], [606, 352], [632, 364], [640, 362]], 7);
      crack([[634, 360], [642, 374], [640, 388], [654, 398], [664, 412], [672, 424]], 5);
      crack([[480, 252], [500, 240], [520, 226], [540, 214], [556, 196], [570, 178]], 9);
    }
    l.restore();
    c.drawImage(l.canvas, 0, 0);
  }
  const CLOUD = {
    220: [900, [[545, 190], [780, 140], [1110, 140], [1100, 420], [900, 520], [700, 550], [430, 540], [380, 440], [440, 300]]],
    221: [2100, [[440, 190], [700, 165], [830, 120], [1150, 130], [1080, 300], [950, 450], [700, 545], [430, 530], [380, 450], [400, 300]]],
    222: [900, [[360, 180], [430, 165], [620, 190], [850, 110], [1150, 105], [1050, 200], [920, 330], [830, 500], [700, 545], [480, 540], [400, 420], [355, 260]]],
  };
  const inside = (x, y, q) => q.reduce((hit, [ax, ay], i) => {
    const [bx, by] = q[(i + 1) % q.length];
    return (ay > y) !== (by > y) && x < ((bx - ax) * (y - ay)) / (by - ay) + ax ? !hit : hit;
  }, false);

  function dissolve(c, n) {
    const g = cardGeom(n), src = K.layer("ty-card"), place = (s) => s.setTransform(g.s, 0, 0, g.s, g.x * 1.5, g.y * 1.5);
    background(src, n, g);
    const body = K.layer("ty-body");
    place(body); content(body, n);
    src.drawImage(body.canvas, 0, 0);
    const kept = K.layer("ty-kept");
    kept.drawImage(src.canvas, 0, 0);
    const cell = 16, bits = [];
    for (let j = 0; j < 720 / cell; j++)
      for (let i = 0; i < 1280 / cell; i++) {
        const sx = (g.x + i * cell * g.s) * 1.5, sy = (g.y + j * cell * g.s) * 1.5, sz = cell * g.s * 1.5;
        const loose = n === 216 && LOOSE.some(([x, y]) => Math.abs(x * 2 - sx - sz / 2) <= sz / 2 && Math.abs(y * 2 - sy - sz / 2) <= sz / 2);
        const t = n === 216 ? (loose ? 0.05 : -1) : (sx / 2 - K.track(FRONT[n], sy / 2)) / SPREAD[n] + (hash(i, j, 1) - 0.62) * 0.36;
        if (t <= 0) continue;
        kept.clearRect(sx - 0.5, sy - 0.5, sz + 1, sz + 1);
        if (n >= 220 && hash(i, j, 13) < (n === 222 ? 0.38 : n === 221 ? 0.3 : 0.12) + 0.45 * Math.min(t, 1)) continue;
        bits.push({ i, j, k: 0, t, sx, sy, sz });
        if (hash(i, j, 12) < (n === 217 ? 0.8 : 0.5)) bits.push({ i, j, k: 1, t: t + 0.1, sx, sy, sz });
      }
    if (n === 216) { c.fillStyle = "#3f7a22"; for (const b of bits) c.fillRect(b.sx, b.sy, b.sz, b.sz); }
    if (n < 222) c.drawImage(kept.canvas, 0, 0);
    const lift = { 216: 0, 217: 14, 218: 34, 219: 60, 220: 90, 221: 110, 222: 90 }[n];
    for (const { i, j, k, t, sx, sy, sz } of bits) {
      const far = Math.min(t, 1.1), a = hash(i, j, 3 + 7 * k), b = hash(i, j, 4 + 7 * k), shade = hash(i, j, 5 + 7 * k);
      const dx = sx + 4 * (a - 0.3) + far * lift * (0.4 + 2.2 * a), dy = sy + 5 * (b - 0.5) + far * lift * (1.7 * b - 1.15);
      const size = sz * Math.max(0.3, (1.12 - far * [0.25, 0.5, 0.72, 0.84, 0.9, 0.95][K.clamp(n, 217, 222) - 217]) * (0.85 + 0.35 * shade)) * (k ? 0.85 : 1) * (n === 222 ? 0.68 : 1);
      if (t < 0.5) { c.fillStyle = `rgba(14,38,26,${0.75 - t})`; c.fillRect(dx - 2.5, dy + 2.5, size, size); }
      c.drawImage(src.canvas, sx + sz * 0.3, sy + sz * 0.3, sz * 0.4, sz * 0.4, dx, dy, size, size);
      const pale = K.clamp((t - (n === 222 ? -0.25 : n >= 220 ? 0.08 : 0.25)) * (n >= 220 ? 2.4 : n === 219 ? 1.5 : 0.6), 0, 0.9);
      c.fillStyle = shade < 0.4 && pale < 0.5 ? `rgba(40,120,30,${0.55 - shade})` : `rgba(240,255,226,${pale})`;
      c.fillRect(dx, dy, size, size);
    }
    const cloud = CLOUD[n];
    if (!cloud) return;
    const [count, q] = cloud, xs = q.map((p) => p[0]), ys = q.map((p) => p[1]);
    const lo = [Math.min(...xs), Math.min(...ys)], hi = [Math.max(...xs), Math.max(...ys)];
    for (let k = 0, made = 0; made < count && k < count * 4; k++) {
      const x = K.lerp(lo[0], hi[0], hash(k, n, 5) ** 1.25), y = K.lerp(lo[1], hi[1], hash(k, n, 6));
      if (!inside(x, y, q)) continue;
      made++;
      const far = (x - lo[0]) / (hi[0] - lo[0]), size = (6 - 3.5 * far) * (0.5 + 0.8 * hash(k, n, 7));
      const tones = n === 222 ? ["#ffffff", "#f2fbf4", "#dff3e8", "#e8f8d8"] : n === 221 ? ["#f4fff0", "#d6f5bc", "#cdeeea", "#a8e070"] : ["#e9fbe0", "#c4ee9a", "#bfe8e4", "#9fd66a"];
      c.fillStyle = tones[(hash(k, n, 8) * 4) | 0];
      c.globalAlpha = (0.45 + 0.55 * hash(k, n, 9)) * (1 - 0.4 * far);
      c.fillRect(x * 1.5, y * 1.5, size, size);
    }
    c.globalAlpha = 1;
  }

  function draw(c, n) {
    if (n >= 214) {
      if (K.planetLayer) K.planetLayer(c, n);
      else {
        const g = c.createLinearGradient(0, 0, 0, 1080);
        g.addColorStop(0, "#23232f"); g.addColorStop(1, "#1c3a10");
        c.fillStyle = g; c.fillRect(0, 0, 1920, 1080);
      }
    }
    if (n >= 202) foliage(c, n);
    if (n >= 217) behind(c, n);
    if (n >= 216) dissolve(c, n);
    else {
      const g = cardGeom(n);
      background(c, n, g);
      const snap = n >= 201 ? K.layer("ty-snap") : null;
      snap?.drawImage(c.canvas, 0, 0);
      c.save(); c.translate(g.x * 1.5, g.y * 1.5); c.scale(g.s, g.s);
      if (snap) {
        const blur = K.layer("ty-blur");
        blur.drawImage(snap.canvas, g.x * 1.5, g.y * 1.5, 1920 * g.s, 1080 * g.s, 0, 0, 1920, 1080);
        content(c, n, blur.canvas);
      }
      c.restore();
    }
    if (n === 200) {
      c.save(); c.beginPath(); c.arc(1021, 532, 118, 0, 7);
      c.fillStyle = "rgba(226,238,188,.5)"; c.fill();
      c.lineWidth = 3.5; c.strokeStyle = "rgba(255,255,255,.75)"; c.stroke(); c.restore();
    }
    if (n <= 219) tile(c, "pr", n);
    else if (n === 220) tile(c, "pr", n, 220, 0, 8);
    else for (let k = 0; k < (n === 221 ? 120 : 50); k++) {
      const x = 372 + 62 * hash(k, n, 11), y = 196 + 50 * hash(k, n, 12), size = 5 + 10 * hash(k, n, 13) * (n === 221 ? 1 : 0.6);
      c.globalAlpha = (n === 221 ? 0.75 : 0.4) * (0.4 + 0.6 * hash(k, n, 14));
      c.fillStyle = ["#2b2178", "#463aa8", "#8f86e8", "#c9c4ff"][(hash(k, n, 15) * 4) | 0];
      c.fillRect(x * 1.5, y * 1.5, size, size);
    }
    c.globalAlpha = 1;
    if (n <= 216) tile(c, "ae", n);
    else if (n === 217) {
      tile(c, "ae", n, 216, 14, 0);
      for (let k = 0; k < 40; k++) {
        const x = 1376 + 17 * (k % 7), y = 640 + 17 * ((k / 7) | 0), h = hash(k, 1, 21);
        c.fillStyle = h < 0.25 ? "rgba(20,16,70,.95)" : h < 0.45 ? "#7a70dc" : h < 0.55 ? "#b9dc45" : "rgba(43,34,130,.8)";
        c.fillRect(x + 5 * h, y + 4 * hash(k, 1, 22), 14, 14);
      }
    }
    if (n <= 200) coin(c, n);
    if (BADGE[n]) badge(c, BADGE[n]);
    overlays(c, n);
  }

  K.scene(190, 222, draw);
})();
