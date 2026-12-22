(() => {
  const CX = 960, CY = 538.5, W = 1920, H = 1080, { period, dolly, cards } = CLOUD;
  const sheet = K.image("assets/cards.webp");
  SCENE_ASSETS.push({ load: sheet.ok });
  const canvas = K.canvas(W, H);
  const gl = canvas.getContext("webgl2", { alpha: false, antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: true });
  const VS = `#version 300 es
in vec2 q;in vec4 box;in vec4 src;in float al;uniform vec2 sz;out vec2 uv;out float a;
void main(){vec2 p=box.xy+q*box.zw;uv=(src.xy+q*src.zw)/sz;a=al;gl_Position=vec4(p.x/960.-1.,1.-p.y/540.,0,1);}`;
  const FS = `#version 300 es
precision highp float;in vec2 uv;in float a;uniform sampler2D t;out vec4 o;void main(){o=texture(t,uv)*a;}`;
  let prog, vao, buf, tex;
  function init() {
    prog = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
      const h = gl.createShader(k);
      gl.shaderSource(h, s);
      gl.compileShader(h);
      if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h));
      gl.attachShader(prog, h);
    }
    gl.linkProgram(prog);
    vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    const at = (n) => gl.getAttribLocation(prog, n);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(at("q"));
    gl.vertexAttribPointer(at("q"), 2, gl.FLOAT, false, 0, 0);
    buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    [["box", 4, 0], ["src", 4, 16], ["al", 1, 32]].forEach(([n, k, o]) => {
      gl.enableVertexAttribArray(at(n));
      gl.vertexAttribPointer(at(n), k, gl.FLOAT, false, 36, o);
      gl.vertexAttribDivisor(at(n), 1);
    });
    tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sheet.im);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, 3);
  }
  // Each card is a quad fixed in space; only the camera depth d changes over time.
  K.cloud = (n, group, at, near = 0.42, thin = 1) => {
    if (!prog) init();
    const d = at ?? dolly[n - 358], list = [];
    for (const k of cards) {
      if (thin < 1 && K.rand(k[0], k[1]) > thin) continue;
      const [ax, ay, aw, ah, x, y, w, h, zk, Z, set] = k;
      let reach = [0, 0], lo = 0.55;
      if (group === 0) { if (set !== 0) continue; lo = 0.4; }
      else if (group === 1) { if (set !== 1 && set !== 2) continue; lo = 0.4; }
      else { if (set === 0 || (set === 1 && n > 418) || (set === 3 && n < 434)) continue; if (set === 1) lo = 0.4; else reach = [0, 7]; }
      for (let r0 = reach[0]; r0 <= reach[1]; r0++) {
        const r = Z + r0 * period - d;
        if (r < Math.max(near, lo * zk) || r > (group === 1 ? 15 : 19)) continue;
        const s = zk / r, X = CX + x * s, Y = CY + y * s;
        if (X > W || Y > H || X + w * s < 0 || Y + h * s < 0 || w * s < 1 || h * s < 1) continue;
        list.push([r, X, Y, w * s, h * s, ax, ay, aw, ah, K.clamp((r - 0.38) / 0.4)]);
      }
    }
    list.sort((a, b) => b[0] - a[0]);
    const data = new Float32Array(list.length * 9);
    list.forEach((q, i) => data.set(q.slice(1), i * 9));
    gl.viewport(0, 0, W, H);
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.useProgram(prog);
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.uniform2f(gl.getUniformLocation(prog, "sz"), sheet.im.naturalWidth, sheet.im.naturalHeight);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, list.length);
    return canvas;
  };

  const LINE = "Get millions of views with a click";
  const title = (c, n) => {
    const o = { f: "t", w: 600, ls: -0.01 };
    const q = K.fit(c, LINE, 382, 1538, o);
    K.font(c, o.f, o.w, q.size, o.ls);
    let done = "";
    LINE.split(" ").forEach((w, i) => {
      const t = n - 367 - 2 * i, u = n - 411 - 2 * i;
      const a = t < 1 ? 0 : 1 - Math.exp(-(t + 1.2) / 4), b = 1 - K.clamp(u / 21);
      K.font(c, o.f, o.w, q.size, o.ls);
      const x = q.x + c.measureText(done).width;
      c.globalAlpha = a * b;
      if (a * b > 0) K.text(c, w, x, 564 + 16 * (1 - a) + 18 * (1 - b), { ...o, size: q.size, fill: "#fefdfd" });
      c.globalAlpha = 1;
      done += w + " ";
    });
  };
  const GAIN = [[358, 1.05], [359, 0.6], [368, 0.6], [376, 0.65], [388, 0.72], [412, 0.76], [418, 0.86], [430, 0.98], [440, 1.1], [454, 1.15]];
  const SAT = [[417, 0.06], [418, 0.2], [420, 0.4], [422, 0.55], [426, 0.8], [429, 0.95], [432, 1.1], [435, 1.25]];
  const BLUR = [[358, 0], [368, 0], [372, 1], [380, 4], [388, 6.5], [398, 6], [404, 5], [412, 2], [418, 0.6], [424, 0]];
  const MIX = [[384, 0], [391, 1]];
  const SHUTTER = { 447: 0.06, 448: 0.05, 449: 0.06, 450: 0.07, 451: 0.08, 452: 0.16, 453: 0.7, 454: 6 };
  const plate = (c, n) => {
    const m = K.track(MIX, n), b = K.track(BLUR, n), span = SHUTTER[n];
    const g = K.layer("cloud");
    const put = (grp, a) => { g.globalAlpha = a; g.drawImage(K.cloud(n, grp), 0, 0); };
    if (span) {
      const N = 28, d = dolly[n - 358];
      if (n === 454) g.globalCompositeOperation = "lighter";
      for (let i = 0; i < N; i++) { g.globalAlpha = n === 454 ? (i > 24 ? 0.12 : 0.035) : 1 / (i + 1); g.drawImage(K.cloud(n, 2, d - span * (i / (N - 1)), n === 454 ? 1.2 : 0.42, n === 454 ? 0.3 : 1), 0, 0); }
    } else if (n < 418) {
      if (m < 1) put(0, 1);
      if (m > 0) put(1, m);
    } else put(2, 1);
    c.save();
    if (b > 0) c.filter = `blur(${b}px)`;
    c.drawImage(g.canvas, 0, 0);
    c.restore();
  };
  K.scene(358, 454, (c, n) => {
    plate(c, n);
    const sat = K.track(SAT, n), gain = K.track(GAIN, n);
    const fx = [["tone", 1 - sat, 0, gain, K.track([[426, 0.012], [440, 0.03]], n)]];
    if (n < 426) {
      const src = K.layer("graded");
      src.filter = `saturate(${sat}) brightness(${gain})`;
      src.drawImage(c.canvas, 0, 0);
      c.globalCompositeOperation = "copy";
      c.drawImage(src.canvas, 0, 0);
      c.globalCompositeOperation = "lighter";
      c.fillStyle = n < 418 ? "rgb(2,3,2)" : "rgb(2,2,2)";
      c.fillRect(0, 0, W, H);
      c.globalCompositeOperation = "source-over";
      if (n >= 368) title(c, n);
      return [];
    }
    return fx;
  }, { grain: 0.4, chroma: 0.2 });
})();
