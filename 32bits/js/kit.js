// Shared drawing kit. Everything is a pure function of the 1-based frame number at 12 fps, in 1920x1080 space.
(() => {
  const K = {}, W = 1920, H = 1080;
  K.lerp = (a, b, t) => a + (b - a) * t;
  K.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  K.ease = (t, p = 3) => 1 - Math.pow(1 - K.clamp(t), p);
  K.io = (t) => { t = K.clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  // Linear interpolation through measured keys [[frame, value|array], ...]; holds the ends.
  K.track = (k, n) => {
    if (n <= k[0][0]) return k[0][1];
    for (let i = 1; i < k.length; i++) if (n <= k[i][0]) {
      const [a, u] = k[i - 1], [b, v] = k[i], t = (n - a) / (b - a);
      return Array.isArray(u) ? u.map((x, j) => K.lerp(x, v[j], t)) : K.lerp(u, v, t);
    }
    return k[k.length - 1][1];
  };
  K.rand = (i, j = 0, k = 0) => {
    let x = Math.imul((i | 0) + 4096, 374761393) ^ Math.imul((j | 0) + 77, 668265263) ^ Math.imul((k | 0) + 13, 2147483647);
    x = Math.imul(x ^ (x >>> 13), 1274126177);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  };
  K.canvas = (w = W, h = H) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  const pool = {};
  K.layer = (name, w = W, h = H) => {
    const key = `${name}:${w}x${h}`, c = (pool[key] = pool[key] || K.canvas(w, h).getContext("2d"));
    c.reset();
    return c;
  };

  const pending = [], imgs = {};
  K.pending = pending;
  K.image = (src) => {
    if (!imgs[src]) {
      const im = (imgs[src] = new Image());
      im.src = src;
      pending.push(im.decode().catch(() => { throw new Error("image failed: " + src); }));
    }
    return imgs[src];
  };
  K.fontFace = (family, file, desc = { weight: "100 900" }) => {
    const f = new FontFace(family, `url("assets/fonts/${file}")`, desc);
    document.fonts.add(f);
    pending.push(f.load());
  };
  // o: f family, w weight, size px, ls letter-spacing in em, italic, fill, align left|center|right, stretch x-scale, alpha, stroke, lw
  K.font = (c, o) => {
    c.font = `${o.italic ? "italic " : ""}${o.w || 400} ${o.size}px '${o.f || "Inter Text"}'`;
    c.letterSpacing = `${(o.ls || 0) * o.size}px`;
    c.textBaseline = "alphabetic";
    c.textAlign = "left";
    c.fontKerning = "normal";
  };
  K.width = (c, s, o) => { K.font(c, o); return s ? (c.measureText(s).width - (o.ls || 0) * o.size) * (o.stretch || 1) : 0; };
  K.text = (c, s, x, y, o) => {
    const w = K.width(c, s, o);
    if (o.align === "center") x -= w / 2;
    if (o.align === "right") x -= w;
    c.save();
    if (o.alpha !== undefined) c.globalAlpha *= o.alpha;
    c.translate(x, y);
    if (o.stretch) c.scale(o.stretch, 1);
    if (o.stroke) { c.strokeStyle = o.stroke; c.lineWidth = o.lw || 2; c.lineJoin = "round"; c.strokeText(s, 0, 0); }
    if (o.fill !== null) { c.fillStyle = o.fill || "#fff"; c.fillText(s, 0, 0); }
    c.restore();
    return w;
  };
  // Font size and x that make the ink of s span x0..x1.
  K.fit = (c, s, x0, x1, o) => {
    K.font(c, { ...o, size: 100 });
    const m = c.measureText(s), size = (100 * (x1 - x0)) / (m.actualBoundingBoxRight + m.actualBoundingBoxLeft);
    return { size, x: x0 + (m.actualBoundingBoxLeft * size) / 100 };
  };
  K.rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
  K.poly = (c, pts, close = true) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); if (close) c.closePath(); };
  // Draw fn(c) rotated/scaled about (cx, cy); coordinates inside fn are relative to that point.
  K.at = (c, cx, cy, rot, scale, fn) => { c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(scale, scale); fn(c); c.restore(); };
  // Average of draw(c, t) for t in -0.5..0.5 times shutter: real multi-sample motion blur.
  K.mblur = (c, samples, draw) => {
    const acc = K.layer("mb-acc");
    acc.globalCompositeOperation = "lighter";
    for (let i = 0; i < samples; i++) {
      const s = K.layer("mb-s");
      draw(s, samples === 1 ? 0 : i / (samples - 1) - 0.5);
      acc.globalAlpha = 1 / samples;
      acc.drawImage(s.canvas, 0, 0);
    }
    c.drawImage(acc.canvas, 0, 0);
  };

  // WebGL2 fragment shaders into an offscreen canvas. frag gets: in vec2 uv (0,0 top-left), vec2 R (pixels), out vec4 o (straight alpha),
  // helpers rnd(vec2), vn(vec2) value noise, fbm(vec2), snoise(vec2). Uniform values: number, array (vec2/3/4 or float[]), or image/canvas for sampler2D.
  const glc = K.canvas(), gl = glc.getContext("webgl2", { premultipliedAlpha: true, alpha: true, antialias: false, preserveDrawingBuffer: true });
  const aniso = gl.getExtension("EXT_texture_filter_anisotropic");
  const VS = `#version 300 es
in vec2 p;out vec2 uv;void main(){uv=vec2(p.x,-p.y)*.5+.5;gl_Position=vec4(p,0,1);}`;
  const HEAD = `#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 fragOut;uniform vec2 R;vec4 o;
uint h1(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float rnd(vec2 p){return float(h1(uint(int(floor(p.x))+40960)+h1(uint(int(floor(p.y))+40960))))/4294967295.;}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rnd(i),rnd(i+vec2(1,0)),f.x),mix(rnd(i+vec2(0,1)),rnd(i+1.),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}
`;
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const progs = {}, texs = new WeakMap();
  const compile = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + "\n" + src);
    return s;
  };
  const program = (frag) => {
    if (progs[frag]) return progs[frag];
    const p = gl.createProgram();
    gl.attachShader(p, compile(gl.VERTEX_SHADER, VS));
    gl.attachShader(p, compile(gl.FRAGMENT_SHADER, HEAD + frag.replace(/void\s+main\s*\(\s*\)/, "void userMain()") + "\nvoid main(){o=vec4(0,0,0,1);userMain();fragOut=vec4(clamp(o.rgb,0.,1.)*clamp(o.a,0.,1.),clamp(o.a,0.,1.));}"));
    gl.bindAttribLocation(p, 0, "p");
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const a = gl.getActiveUniform(p, i);
      u[a.name.replace("[0]", "")] = { loc: gl.getUniformLocation(p, a.name), type: a.type, size: a.size };
    }
    return (progs[frag] = { p, u });
  };
  const texture = (src, unit) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    let t = texs.get(src);
    const live = src instanceof HTMLCanvasElement && !src.isStatic;
    if (t) gl.bindTexture(gl.TEXTURE_2D, t);
    if (t && !live) return;
    if (!t) { t = gl.createTexture(); texs.set(src, t); gl.bindTexture(gl.TEXTURE_2D, t); }
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  };
  // Returns the shared GL canvas: draw it (c.drawImage(K.gl(...), 0, 0)) before the next K.gl call.
  K.gl = (frag, uniforms = {}, w = W, h = H) => {
    if (glc.width !== w || glc.height !== h) { glc.width = w; glc.height = h; }
    const { p, u } = program(frag);
    gl.viewport(0, 0, w, h);
    gl.useProgram(p);
    gl.enableVertexAttribArray(0);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    if (u.R) gl.uniform2f(u.R.loc, w, h);
    let unit = 0;
    for (const [k, v] of Object.entries(uniforms)) {
      const q = u[k];
      if (!q) continue;
      if (q.type === gl.SAMPLER_2D) { texture(v, unit); gl.uniform1i(q.loc, unit++); }
      else if (q.type === gl.FLOAT) q.size > 1 ? gl.uniform1fv(q.loc, v) : gl.uniform1f(q.loc, v);
      else if (q.type === gl.INT) gl.uniform1i(q.loc, v);
      else if (q.type === gl.FLOAT_VEC2) gl.uniform2fv(q.loc, v);
      else if (q.type === gl.FLOAT_VEC3) gl.uniform3fv(q.loc, v);
      else if (q.type === gl.FLOAT_VEC4) gl.uniform4fv(q.loc, v);
      else if (q.type === gl.FLOAT_MAT3) gl.uniformMatrix3fv(q.loc, false, v);
    }
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return glc;
  };
  // Homography taking unit square corners (0,0)(1,0)(1,1)(0,1) to pts, as [a,b,c,d,e,f,g,h,1] row-major.
  K.homography = ([[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) => {
    const sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, a1 = x1 - x2, a2 = x3 - x2, b1 = y1 - y2, b2 = y3 - y2, d = a1 * b2 - a2 * b1;
    const g = (sx * b2 - a2 * sy) / d, h = (a1 * sy - sx * b1) / d;
    return [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1];
  };
  K.inv3 = ([a, b, c, d, e, f, g, h, i]) => {
    const A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = a * A + b * B + c * C;
    return [A, c * h - b * i, b * f - c * e, B, a * i - c * g, c * d - a * f, C, b * g - a * h, a * e - b * d].map((v) => v / D);
  };
  const QUAD = `uniform sampler2D t;uniform mat3 m;uniform float rad;uniform vec2 sz;
void main(){vec3 q=m*vec3(uv*R,1);vec2 s=q.xy/q.z;vec2 k=(abs(s-.5)-.5)*sz+rad;float d=length(max(k,0.))+min(max(k.x,k.y),0.)-rad;float w=fwidth(d);float a=1.-smoothstep(-w*.5,w*.5,d);if(q.z<0.)a=0.;vec4 c=texture(t,clamp(s,0.,1.));o=vec4(c.rgb,c.a*a);}`;
  // Perspective-correct image in the quad pts [tl,tr,br,bl]. rad: corner radius in the units of size [w,h].
  K.quad = (c, img, pts, { alpha = 1, rad = 0, size = [img.width, img.height] } = {}) => {
    const i = K.inv3(K.homography(pts));
    const k = K.gl(QUAD, { t: img, m: [i[0], i[3], i[6], i[1], i[4], i[7], i[2], i[5], i[8]], rad, sz: size });
    c.save();
    c.globalAlpha *= alpha;
    c.drawImage(k, 0, 0);
    c.restore();
  };
  K.map = (h, x, y) => { const w = h[6] * x + h[7] * y + h[8]; return [(h[0] * x + h[1] * y + h[2]) / w, (h[3] * x + h[4] * y + h[5]) / w]; };

  // The reel's tracking overlays: tiny mono coordinates and dashed orbits.
  K.coord = (c, x, y, tx, ty, o = {}) => K.text(c, `x:${Math.round(tx)} y:${Math.round(ty)}`, x, y, { f: "Mono", size: 11, fill: "#fff", ...o });
  K.dash = (c, path, { color = "#fff", lw = 1.5, dash = [5, 6], alpha = 1 } = {}) => {
    c.save(); c.globalAlpha *= alpha; c.strokeStyle = color; c.lineWidth = lw; c.setLineDash(dash); c.beginPath(); path(c); c.stroke(); c.restore();
  };

  const scenes = [];
  // draw(c, n) paints frame n (from <= n <= to). Later registrations win nothing: ranges must not overlap.
  K.scene = (from, to, draw, bg = "#000") => scenes.push({ from, to, draw, bg });
  K.drawFrame = (c, n) => {
    const s = scenes.find((q) => n >= q.from && n <= q.to);
    c.reset();
    c.imageSmoothingQuality = "high";
    c.fillStyle = s ? s.bg : "#000";
    c.fillRect(0, 0, W, H);
    if (s) s.draw(c, n);
  };
  window.K = K;
})();
