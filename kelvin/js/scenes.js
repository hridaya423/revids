// Routed traces, acoustic wave, oscilloscope and volcanic ash.
window.SCENES = (() => {
  const { clamp, mix, lin, ss, out, inn, rnd } = M;
  const COPPER = [1.0, 0.42, 0.14], HOT = [1.0, 0.78, 0.56], BLUE = [0.16, 0.32, 0.62];
  const norm = (v) => { const l = Math.hypot(...v) || 1; return v.map((q) => q / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  function look(eye, at, roll = 0, focal = 1700, focus = 0, ap = 0, near = 0.4) {
    const f = norm(at.map((q, i) => q - eye[i])), r0 = norm(cross(f, [0, 1, 0.0001])), u0 = cross(r0, f), c = Math.cos(roll), s = Math.sin(roll);
    const r = r0.map((q, i) => q * c + u0[i] * s), u = u0.map((q, i) => q * c - r0[i] * s);
    return { eye, R: [r[0], u[0], f[0], r[1], u[1], f[1], r[2], u[2], f[2]], lens: [focal, focus || Math.hypot(...at.map((q, i) => q - eye[i])), ap, near] };
  }
  const flat = (ap = 0, zf = 0) => { const F = 1600; return { eye: [0, 0, F], R: [1, 0, 0, 0, 1, 0, 0, 0, -1], lens: [F, F - zf, ap, 60] }; };
  const bag = () => { const d = []; d.add = (p, q, w0, w1, c, a = 0, kind = 0, tA = 0, tB = 0, lit = 1) => { d.push(p[0], p[1], p[2], w0, q[0], q[1], q[2], w1, c[0], c[1], c[2], a, tA, tB, kind, lit); }; return d; };
  const mul = (c, k) => c.map((q) => q * k);
  let D = null; const G = {};

  function build(data) {
    D = data; const top = bag(), under = bag(), via = bag(), hero = bag();
    for (const [ly, x0, y0, x1, y1, w, a, b] of D.seg) { const o = ly ? under : top; o.add([x0, y0, ly ? -1.6 : 0], [x1, y1, ly ? -1.6 : 0], w, w, ly ? BLUE : COPPER, 0, 0, a, b, 0); }
    for (const [x, y, s] of D.via) via.add([x, y, 0], [x, y, 0], s * 0.9, s * 0.9, COPPER, 0, 4);
    const P = D.paths[1].p.slice(), L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    for (let i = 1; i < P.length; i++) hero.add([...P[i - 1], 0.05], [...P[i], 0.05], 0.34, 0.34, [1, 0.5, 0.2], 0, 0, L[i - 1], L[i], 0);
    const at = (s) => { s = clamp(s, 0, L.at(-1)); let i = 1; while (i < L.length - 1 && L[i] < s) i++; const k = (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]); return [mix(P[i - 1][0], P[i][0], k), mix(P[i - 1][1], P[i][1], k)]; };
    G.at = at; G.top = new Float32Array(top); G.under = new Float32Array(under); G.via = new Float32Array(via); G.hero = new Float32Array(hero);
  }
  // Shift each ray along the camera's up vector to keep the electrode and its acoustic trace registered.
  function thread(p,i,t,cam,amount) {
    const {R,eye,lens}=cam;
    const x=p[0]-eye[0],y=p[1]-eye[1],z=p[2]-eye[2];
    const depth=R[2]*x+R[5]*y+R[8]*z;
    const ratio=depth/lens[0],sx=(R[0]*x+R[3]*y+R[6]*z)/ratio;
    const u=clamp((sx+960)/30,0,64),k=Math.min(63,Math.floor(u));
    const f=clamp(t-477,0,4),j=Math.min(3,Math.floor(f));
    const row=a=>mix(a[i][k],a[i][k+1],u-k);
    const h=mix(row(THREADS[j]),row(THREADS[j+1]),f-j);
    const step=(h*ratio-(R[1]*x+R[4]*y+R[7]*z))*amount;
    p[0]+=R[1]*step;p[1]+=R[4]*step;p[2]+=R[7]*step;
  }
  const S = {
    route(t) {
      const s = 88 * Math.pow(clamp((t - 130) / 32, 0, 1.05), 1.35), a = [0, 0], b = [0, 0]; let wa = 0; for (let i = -10; i <= 10; i++) { const k = Math.exp(-i * i / 40), p = G.at(s - 7 + i * 1.8), q = G.at(s + 5 + i * 1.8); a[0] += p[0] * k; a[1] += p[1] * k; b[0] += q[0] * k; b[1] += q[1] * k; wa += k; } for (const q of [a, b]) { q[0] /= wa; q[1] /= wa; }
      const u = lin(t, 136, 162), h = mix(24, 15, u), eye = [a[0] + 5, a[1] - 13, h], hd = G.at(s), cam = look(eye, [mix(b[0], hd[0], 0.22), mix(b[1], hd[1], 0.22), 0], mix(-0.16, 0.12, u), 1700, Math.hypot(eye[0] - hd[0], eye[1] - hd[1], h), 0.35), on = ss(t, 136, 143);
      const lamp = bag(); lamp.add([...hd, 0.3], [...hd, 0.3], 0.5, 0.5, mul(HOT, 16), 0, 1); lamp.add([...hd, 0.3], [...hd, 0.3], 9, 9, mul(COPPER, 0.5), 0, 5);
      return [{ cam, data: G.under, keep: 1, head: [s * 1.3, 10, 0.12, 0.8] }, { cam, data: G.top, keep: 1, head: [s * 1.3 + 6, 10, 0.2, 1.5] }, { cam, data: G.via, keep: 1, k: 0.22 }, { cam, data: G.hero, keep: 1, head: [s, 9, 1.0, 10] }, { cam, data: lamp }].map((q) => ({ ...q, w: on * (q.k ?? 1) }));
    },
    meander(t) {
      const k=lin(t,478,503), cam=look([mix(-97,82,k),-476,1227],[0,0,0],mix(-.086,.061,k),1470,0,19,30);
      const b=bag(), peak=-1560+3040*k, lead=1-ss(t,479.1,485.9);
      cam.lens[2]=19-13*lead;
      for(let i=0;i<13;i++){
        let prev=null;
        const phase=(i-6)/6, depth=phase*162;
        for(let j=-1100;j<=1100;j+=8){
          const u=(j-peak)/249;
          const a=1/(1+u*u);
          const signal=Math.sin(u*5.9+phase*.79)*.67+.22*Math.cos(u*15+phase)+.11*Math.sin(u*18.2+1.5);
          const v=Math.sin(j*.0025+t*.07+phase)*48+(i-6)*17+224*a*signal;
          const p=[j,v,depth+8*a];
          if(lead>0)thread(p,i,t,cam,lead);
          const hot=Math.exp(-phase*phase*8)*(.15+2.9*a);
          const lum=.1+.24*(1-Math.abs(phase))+.28*a;
          const temp=[.04*lum+hot*.5,.83*lum+hot*.86,1.12*lum+hot*.85];
          const radius=(i===6?3.5:1.6)+2.7*lead;
          if(prev)b.add(prev,p,radius,radius,temp,1);
          prev=p;
        }
      }
      return [{cam,data:b}];
    }
  };
  const px = (u, v) => [(u - 0.5) * 1920, (0.5 - v) * 1080];
  const over = {
    scope(t) {
      const b = bag(), y = (u) => { const g = (c, w, h) => h * Math.exp(-((u - c) ** 2) / (w * w)); return 0.487 - g(0.475, 0.012, 0.03) + g(0.507, 0.006, 0.05) - g(0.523, 0.008, 0.29) + g(0.542, 0.007, 0.1) - g(0.6, 0.02, 0.045); }, head = mix(0.23, 0.99, lin(t, 271, 287.5)); let p = null;
      for (let u = 0.23; u <= Math.min(head, 0.885); u += 0.0022) { const q = [...px(u, y(u)), 0]; if (p) { const a = (head - u) * 1.9, c = Math.exp(-a * 4) * 3.4 + 0.12; b.add(p, q, 4.6, 4.6, mul([0.32, 1, 0.3], c), 0, 0); } p = q; }
      if (p && head < 0.885) b.add(p, p, 13, 13, [5, 9, 4.4], 0, 1); return [{ cam: flat(), data: b, w: ss(t, 270, 272) }];
    },
    volcano(t) { return embers(t); }, dot(t) { return t < 950 ? embers(t) : []; },
  };
  function embers(t) {
    const b = bag(); if (t < 896) return [];
    for (let i = 0; i < 150; i++) { const a = 893 + rnd(i) * 44, q = t - a, L = 26 + rnd(i + 5) * 34; if (q < 0 || q > L) continue; const x = (rnd(i + 60) - 0.5) * 1700 + Math.sin(q * 0.11 + i) * 40 + q * 2, y = -560 + q * (9 + rnd(i + 80) * 15), z = rnd(i + 120) * 700, e = Math.sin(Math.PI * Math.min(1, q / L)) * 5; b.add([x, y, z], [x, y, z], 5, 5, mul([1, 0.36, 0.08], e), 0, 1); }
    const k = out(t, 900, 948, 2.2), X = mix(210, 0, k) + Math.sin(t * 0.13) * 46 * (1 - k), Y = mix(-620, 0, k), f = 1 - ss(t, 938, 946); b.add([X, Y, 0], [X, Y, 0], 9, 9, mul([1, 0.6, 0.34], 16 * ss(t, 898, 906) * f), 0, 1);
    return [{ cam: flat(14), data: b, w: 1-ss(t,935,949) }];
  }
  return {build,draw:(s,t)=>s.geo?S[s.geo](t):over[s.name]?.(t)??[]};
})();
