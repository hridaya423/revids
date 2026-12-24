// WebGL2 compositor. Frames are ordinary image files, loaded per seek, so a render is exact and repeatable.
window.ENGINE = (() => {
  const N = 32, W = 1920, H = 1080, cv = document.getElementById("film");
  const g = cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  if(!g||!g.getExtension("EXT_color_buffer_float")) throw Error("WebGL2 and float colour buffers are required"); g.getExtension("OES_texture_float_linear");
  const prog = (fs, vs = GLSL.vert) => {
    const p = g.createProgram();
    for (const [t, s] of [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]]) {
      const q = g.createShader(t); g.shaderSource(q, s); g.compileShader(q);
      if (!g.getShaderParameter(q, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(q));
      g.attachShader(p, q);
    }
    g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
    const loc = {}; return { p, l: (n) => (n in loc ? loc[n] : (loc[n] = g.getUniformLocation(p, n))) };
  };
  const P = { scene: prog(GLSL.scene), down: prog(GLSL.down), up: prog(GLSL.up), grade: prog(GLSL.grade), geo: prog(GLSL.geoF, GLSL.geoV), add: prog(GLSL.add) };
  const tex = (min = g.LINEAR) => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, min], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); return t; };
  const target = (w, h) => { const t = tex(), f = g.createFramebuffer(); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA16F, w, h, 0, g.RGBA, g.HALF_FLOAT, null); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const main = target(W, H), D = [], U = [];
  for (let i = 0, w = W / 2, h = H / 2; i < 7; i++, w = Math.max(2, w >> 1), h = Math.max(2, h >> 1)) { D.push(target(w, h)); U.push(target(w, h)); }
  const slots = {}; for (const n of ["A", "B", "T"]) slots[n] = { t: tex(g.LINEAR_MIPMAP_LINEAR), src: null };
  const bind = (unit, t) => { g.activeTexture(g.TEXTURE0 + unit); g.bindTexture(g.TEXTURE_2D, t); };
  const empty = Object.assign(document.createElement("canvas"), { width: 2, height: 2 }); { const x = empty.getContext("2d"); x.fillStyle = "#000"; x.fillRect(0, 0, 2, 2); }
  const clear = Object.assign(document.createElement("canvas"), { width: 2, height: 2 });
  function upload(name, src, premul) {
    const s = slots[name]; if (s.src === src && src instanceof ImageBitmap) return;
    g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, s.t);
    g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!premul);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src);
    if (name.length === 1) g.generateMipmap(g.TEXTURE_2D);
    s.src = src;
  }

  // Images: decoded once, kept briefly, with the next frames asked for ahead of time.
  const cache = new Map();
  function image(url, pin=false) {
    let e = cache.get(url);
    if (!e) {
      e = { pin, p: fetch(url).then((r) => { if (!r.ok) throw new Error(url); return r.blob(); }).then((b) => createImageBitmap(b, { colorSpaceConversion: "none" })) };
      cache.set(url, e);
      if (cache.size > 44) for (const [k, v] of cache) { if (cache.size <= 36) break; if (k !== url && !v.pin) { cache.delete(k); v.p.then((b) => { for (const s of Object.values(slots)) if (s.src === b) s.src = null; b.close(); }, () => {}); } }
    } else { cache.delete(url); cache.set(url, e); }
    return e.p;
  }

  const pass = (p, out, w, h) => { g.useProgram(p.p); g.bindFramebuffer(g.FRAMEBUFFER, out); g.viewport(0, 0, w, h); };
  const draw = () => g.drawArrays(g.TRIANGLES, 0, 3);
  // Geometry: every layer is drawn at each moment the shutter is open, then averaged.
  const acc = target(W, H), one = target(W, H), VA = g.createVertexArray(), statics = new Map();
  const buffer = () => { const b = g.createBuffer(); return b; }, scratch = buffer();
  function attribs() { for (let i = 0; i < 4; i++) { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, 4, g.FLOAT, false, 64, i * 16); g.vertexAttribDivisor(i, 1); } }
  function geometry(layers) {
    g.bindFramebuffer(g.FRAMEBUFFER, acc.f); g.viewport(0, 0, W, H); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT);
    if (!layers.length) return;
    g.enable(g.BLEND);
    const M = layers[0].steps.length;
    for (let i = 0; i < M; i++) {
      g.bindFramebuffer(g.FRAMEBUFFER, one.f); g.viewport(0, 0, W, H); g.clear(g.COLOR_BUFFER_BIT); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
      const p = P.geo; g.useProgram(p.p); g.bindVertexArray(VA);
      for (const L of layers) {
        const s = L.steps[i]; if (!s || s.w <= 0.0005) continue;
        let n;
        if (s.data instanceof Float32Array && L.keep) {
          let b = statics.get(s.data); if (!b) { b = buffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, s.data, g.STATIC_DRAW); statics.set(s.data, b); }
          g.bindBuffer(g.ARRAY_BUFFER, b); n = s.data.length / 16;
        } else { const d = s.data instanceof Float32Array ? s.data : new Float32Array(s.data); g.bindBuffer(g.ARRAY_BUFFER, scratch); g.bufferData(g.ARRAY_BUFFER, d, g.STREAM_DRAW); n = d.length / 16; }
        attribs();
        g.uniformMatrix3fv(p.l("R"), false, s.R); g.uniform3fv(p.l("eye"), s.eye); g.uniform4fv(p.l("lens"), s.lens); g.uniform4fv(p.l("c2"), s.c2); g.uniform4fv(p.l("hd"), s.head); g.uniform1f(p.l("wt"), s.w);
        g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, n);
      }
      g.bindVertexArray(null); g.blendFunc(g.ONE, g.ONE); pass(P.add, acc.f, W, H); bind(0, one.t); g.uniform1i(P.add.l("S"), 0); g.uniform1f(P.add.l("k"), 1 / M); draw();
    }
    g.disable(g.BLEND);
  }
  async function surface(source,atlas){
    const program=prog(source),dst=target(W,H);
    const textures=await Promise.all(Object.entries(atlas).map(async ([key,path])=>{
      const response=await fetch(path);
      if(!response.ok)throw new Error(path);
      const photo=await createImageBitmap(await response.blob(),{colorSpaceConversion:'none'});
      const t=tex(g.LINEAR_MIPMAP_LINEAR);
      g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.REPEAT);
      g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,photo);
      photo.close();
      g.generateMipmap(g.TEXTURE_2D);
      return [key,t];
    }));
    return n=>{
      pass(program,dst.f,W,H);
      textures.forEach(([key,t],i)=>{bind(i,t);g.uniform1i(program.l(key),i);});
      g.uniform1f(program.l('frame'),n);
      draw();
      return {renderTarget:dst.t};
    };
  }
  function render(s) {
    if(!s.A?.renderTarget)upload("A", s.A || empty); if(!s.B?.renderTarget)upload("B", s.B || empty); upload("T", s.T || clear, true);
    geometry(s.geo || []);
    let p = P.scene; pass(p, main.f, W, H);
    Object.keys(slots).forEach((n, i) => { bind(i, s[n]?.renderTarget??slots[n].t); g.uniform1i(p.l(n), i); });
    bind(6, acc.t); g.uniform1i(p.l("F"), 6);
    g.uniform4fv(p.l("ca"), s.ca); g.uniform4fv(p.l("cb"), s.cb); g.uniform1fv(p.l("mx"), s.mx);
    for (const k of ["pa", "pb", "ga", "gb", "la", "lb", "ty"]) g.uniform4fv(p.l(k), s[k]);
    g.uniform3fv(p.l("lac"), s.lac); g.uniform3fv(p.l("lbc"), s.lbc);
    g.uniform1i(p.l("mode"), s.mode); g.uniform1f(p.l("mk"), s.mk); g.uniform1f(p.l("seed"), s.n);
    draw();
    p = P.down; let src = main;
    D.forEach((d, i) => { pass(p, d.f, d.w, d.h); bind(0, src.t); g.uniform1i(p.l("S"), 0); g.uniform2f(p.l("px"), 1 / src.w, 1 / src.h); g.uniform1f(p.l("first"), i ? 0 : 1); draw(); src = d; });
    p = P.up; let low = D[6];
    for (let i = 5; i >= 0; i--) { const d = U[i]; pass(p, d.f, d.w, d.h); bind(0, low.t); bind(1, D[i].t); g.uniform1i(p.l("S"), 0); g.uniform1i(p.l("P"), 1); g.uniform2f(p.l("px"), 1 / low.w, 1 / low.h); g.uniform1f(p.l("r"), 1); draw(); low = d; }
    p = P.grade; pass(p, null, W, H); bind(0, main.t); bind(1, low.t); g.uniform1i(p.l("S"), 0); g.uniform1i(p.l("G"), 1);
    g.uniform1f(p.l("n"), s.n);
    bind(2,slots.T.t);
    g.uniform1i(p.l("printed"),2);
    g.uniform1f(p.l("onPaper"),s.paper?1:0);
    for (const k of ["expo", "bloom", "fade", "burn", "ca", "vig", "grainAmt"]) g.uniform1f(p.l(k), s[k === "ca" ? "abr" : k]); g.uniform3fv(p.l("tint"), s.tint);
    draw(); g.finish();
  }
  return { N, W, H, image, render, surface };
})();
