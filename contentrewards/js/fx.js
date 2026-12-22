(() => {
  const W = 1920, H = 1080;
  const canvas = document.getElementById("film");
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false });
  const VS = `#version 300 es
in vec2 p;out vec2 uv;uniform float flip;void main(){uv=vec2(p.x,flip>.5?-p.y:p.y)*.5+.5;gl_Position=vec4(p,0,1);}`;
  const HEAD = `#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 o;uniform sampler2D t;uniform float n;uniform float a[12];
const vec2 R=vec2(1920.,1080.);
uint h1(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float rnd(float x,float y,float z){return float(h1(uint(int(x)+4096)+h1(uint(int(y)+4096)+h1(uint(int(z)+77)))))/4294967295.;}
float gauss(float x,float y,float z){return rnd(x,y,z)+rnd(x,y,z+31.)+rnd(x,y,z+67.)+rnd(x,y,z+97.)-2.;}
float vn(vec2 p,float s){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rnd(i.x,i.y,s),rnd(i.x+1.,i.y,s),f.x),mix(rnd(i.x,i.y+1.,s),rnd(i.x+1.,i.y+1.,s),f.x),f.y);}
float L(vec3 c){return dot(c,vec3(.299,.587,.114));}
vec3 T(vec2 q){return texture(t,q).rgb;}
`;
  const SRC = {
    copy: `void main(){o=vec4(T(uv),1);}`,
    max: `void main(){vec3 m=vec3(0);vec2 d=vec2(a[0],a[1])/R;for(int i=-64;i<=64;i++)m=max(m,T(uv+d*float(i)/64.));o=vec4(m,1);}`,
    invert: `void main(){o=vec4(1.-T(uv),1);}`,
    tone: `void main(){vec3 c=T(uv);float l=L(c);c=mix(c,vec3(l),a[0]);c=(c-a[1])*a[2]+a[1]+a[3];o=vec4(clamp(c,0.,1.),1);}`,
    map: `void main(){vec3 c=T(uv);o=vec4(vec3(a[0],a[1],a[2])+c*(vec3(a[3],a[4],a[5])-vec3(a[0],a[1],a[2])),1);}`,
    threshold: `void main(){float l=L(T(uv));float s=smoothstep(a[0]-a[1],a[0]+a[1],l);o=vec4(vec3(s),1);}`,
    mosaic: `void main(){vec2 s=vec2(a[0],a[1]),b=floor(uv*R/s)*s;vec3 c=vec3(0);for(int i=0;i<6;i++)for(int j=0;j<6;j++)c+=T((b+(vec2(float(i),float(j))+.5)/6.*s)/R);o=vec4(c/36.,1);}`,
    blur: `void main(){vec2 d=vec2(a[0],a[1])/R;vec3 c=vec3(0);float w=0.;for(int i=-24;i<=24;i++){float g=exp(-float(i*i)/ (2.*9.*9.));c+=T(uv+d*float(i)/9.)*g;w+=g;}o=vec4(c/w,1);}`,
    radial: `void main(){vec2 c0=vec2(a[1],a[2])/R;vec3 c=vec3(0);float w=0.;for(int i=0;i<64;i++){float k=float(i)/63.;c+=T(c0+(uv-c0)*(1.-a[0]*k));w+=1.;}o=vec4(c/w*a[3],1);}`,
    dash: `void main(){vec2 p=uv*R;float rh=a[1];float r=floor(p.y/rh);float sg=0.;float x=p.x+rnd(r,3.,n+a[5])*300.;float seg=floor(x/(a[2]*(.4+1.2*rnd(r,9.,n+a[5]))));
float on=step(1.-a[0],rnd(seg,r,n+a[5]));float dx=(rnd(seg,r,n+5.+a[5])-.5)*2.*a[3];float dy=(rnd(seg,r,n+8.+a[5])-.5)*2.*a[4];o=vec4(T(uv+on*vec2(dx,dy)/R),1);}`,
    slices: `void main(){vec2 p=uv*R;float y=p.y,k=0.,b=0.;for(int i=0;i<40;i++){float h=a[1]*(.2+1.8*pow(rnd(float(i),1.,n+a[4]),2.));if(y<b+h){k=float(i);break;}b+=h;}
float on=step(1.-a[0],rnd(k,2.,n+a[4]));o=vec4(T(uv+vec2(on*(rnd(k,4.,n+a[4])-.5)*2.*a[2],on*(rnd(k,6.,n+a[4])-.5)*2.*a[3])/R),1);}`,
    vhs: `void main(){vec2 p=uv*R;float w=(vn(vec2(p.y/70.,n),1.)-.5)*a[0]+(vn(vec2(p.y/7.,n),2.)-.5)*a[0]*.2;float band=exp(-pow((p.y-a[7]*1080.)/(a[8]*1080.),2.))+a[10]*exp(-pow((p.y-a[11]*1080.)/(a[8]*700.),2.));
float shear=a[9]*exp(-pow((p.y-a[7]*1080.)/(a[8]*1080.),2.))*(p.y-a[7]*1080.)/60.;vec2 q=uv+vec2(w-shear,0)/R;vec3 c=vec3(T(q+vec2(a[1],0)/R).r,T(q).g,T(q-vec2(a[1],0)/R).b);
c=max(c,T(q-vec2(a[2],0)/R)*a[3]*min(band,1.)*(.4+.6*rnd(floor(p.x/3.),floor(p.y/3.),n)));float r=floor(p.y/3.),x=floor(p.x/3.+rnd(r,8.,n)*9.);
vec3 k=vec3(rnd(x,r,n+3.),rnd(x,r,n+4.),rnd(x,r,n+5.));k=pow(k,vec3(5.))*(.35+.65*rnd(r,2.,n));c+=k*a[5]*(a[4]+band);c*=1.-a[6]*step(.5,fract(p.y/6.));o=vec4(clamp(c,0.,1.),1);}`,
    vstreak: `void main(){vec2 p=uv*R;float x=floor(p.x/2.),y=p.y+rnd(x,1.,n)*400.,k=floor(y/(60.+160.*rnd(x,2.,n)));vec3 c=T(uv+vec2(0.,(rnd(x,k,n+3.)-.5)*a[0]*24.)/R);vec3 r=vec3(rnd(x,k,n+4.),rnd(x,k,n+5.),rnd(x,k,n+6.));o=vec4(clamp(c*(1.-a[1]*.8*r)+(r*r*r)*a[1]*.45*(1.-c),0.,1.),1);}`,
    mottle: `void main(){vec2 p=uv*R/a[1];vec3 c=T(uv),k=vec3(vn(p,n+1.),vn(p*1.3,n+2.),vn(p,n+3.))*.6+vec3(vn(p*3.,n+4.),vn(p*3.,n+5.),vn(p*3.,n+6.))*.4;k=smoothstep(.42,.85,k);float j=vn(p*vec2(.15,2.2),n+7.);o=vec4(clamp(c*(1.-a[0]*k)*(1.-a[2]*j)+a[3]*(k-.25)*c,0.,1.),1);}`,
    grain: `void main(){vec2 p=floor(uv*R);vec3 c=T(uv);float g=gauss(p.x,p.y,n)*a[0]*1.73;float g2=(vn(uv*R/2.2,n+9.)-.5)*a[0]*3.;vec3 cg=vec3(gauss(p.x,p.y,n+200.),gauss(p.x,p.y,n+300.),gauss(p.x,p.y,n+400.))*a[1]*1.73;
o=vec4(clamp(c+(g*.6+g2*.8+cg)/255.,0.,1.),1);}`,
    scan: `void main(){vec2 p=uv*R;vec3 c=T(uv);float l=L(c);float r=floor(p.y/a[0]);vec3 k=.5+.5*cos(6.2832*(rnd(r,1.,n)*1.+vec3(0,.33,.67)+p.x/900.));c=mix(c,c*mix(vec3(1),k*1.7,a[1]),step(.2,l));c*=1.-a[2]*step(.5,fract(p.y/a[0]));o=vec4(clamp(c,0.,1.),1);}`,
  };
  const prog = {};
  const vb = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  function sh(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + src);
    return s;
  }
  function P(name) {
    if (prog[name]) return prog[name];
    const p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, HEAD + SRC[name]));
    gl.bindAttribLocation(p, 0, "p");
    gl.linkProgram(p);
    return (prog[name] = { p, a: gl.getUniformLocation(p, "a"), n: gl.getUniformLocation(p, "n") });
  }
  function tex() {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return t;
  }
  const srcTex = tex();
  const fb = [0, 1].map(() => {
    const t = tex(), f = gl.createFramebuffer();
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, f);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    return { t, f };
  });
  window.runFx = (source, n, list) => {
    gl.viewport(0, 0, W, H);
    gl.enableVertexAttribArray(0);
    gl.bindBuffer(gl.ARRAY_BUFFER, vb);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, srcTex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    let cur = srcTex, k = 0;
    if (!list.length) list = [["copy"]];
    list.forEach(([name, ...args], i) => {
      const last = i === list.length - 1, q = P(name);
      gl.bindFramebuffer(gl.FRAMEBUFFER, last ? null : fb[k].f);
      gl.useProgram(q.p);
      const a = new Float32Array(12);
      a.set(args);
      gl.uniform1fv(q.a, a);
      gl.uniform1f(q.n, n);
      gl.uniform1i(gl.getUniformLocation(q.p, "t"), 0);
      gl.uniform1f(gl.getUniformLocation(q.p, "flip"), last ? 1 : 0);
      gl.bindTexture(gl.TEXTURE_2D, cur);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (!last) { cur = fb[k].t; k ^= 1; }
    });
  };
})();
