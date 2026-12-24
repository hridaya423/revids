(() => {
  const W = 1920, H = 1080;
  const canvas = document.getElementById("film");
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false });
  const VS = `#version 300 es
in vec2 p;out vec2 uv;uniform float flip;void main(){uv=vec2(p.x,flip>.5?-p.y:p.y)*.5+.5;gl_Position=vec4(p,0,1);}`;
  const HEAD = `#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 o;uniform sampler2D t,t1,t2;uniform float n;
const vec2 R=vec2(1920.,1080.);
uint h1(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float rnd(float x,float y,float z){return float(h1(uint(int(x)+4096)+h1(uint(int(y)+4096)+h1(uint(int(z)+77)))))/4294967295.;}
float vn(vec2 p,float s){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rnd(i.x,i.y,s),rnd(i.x+1.,i.y,s),f.x),mix(rnd(i.x,i.y+1.,s),rnd(i.x+1.,i.y+1.,s),f.x),f.y);}
float L(vec3 c){return dot(c,vec3(.299,.587,.114));}
float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
`;
  const SYMBOL = `
float st(float d,float s){return 1./(1.+exp(clamp(-d/s,-40.,40.)));}
float symbol(int k,vec2 f,float px,float lw){
  if(k<=0)return 0.;
  float s=px*.375,m=max(abs(f.x-.5),abs(f.y-.5)),sl=abs(f.x+f.y-1.004)*.7071,bs=abs(f.x-f.y)*.7071;
  if(flipd>.5){float q=sl;sl=bs;bs=q;}
  float I=st(.4515-m,s),a=st(.05-sl,s),X=max(a,st(.05-bs,s)),cl=st(.411-m,s),fr=I*(1.-st(.3535-m,s));
  vec2 e=pow(abs(f-vec2(.478,.762)),vec2(1.42));float dot_=st(.138-pow(e.x+e.y,.7042),s);
  if(k==1)return a*cl;
  if(k==2)return X*cl;
  if(k==3)return st(.0615-abs(length(f-.5)-.394),s);
  if(k==4)return max(fr,a*I);
  if(k==5)return max(fr,X*I);
  if(k==6)return I*(1.-X*cl);
  if(k==7)return I*(1.-a*cl);
  if(k==8)return I*(1.-dot_);
  if(k==9)return dot_;
  return I;
}`;
  const SRC = {
    copy: `void main(){o=texture(t,uv);}`,
    over: `uniform float k;void main(){vec4 b=texture(t,uv),a=texture(t1,uv);o=vec4(b.rgb*(1.-a.a*k)+a.rgb*k,1);}`,
    add: `uniform float k;void main(){o=vec4(texture(t,uv).rgb+texture(t1,uv).rgb*k,1);}`,
    screen: `uniform float k;void main(){vec3 a=texture(t,uv).rgb,b=texture(t1,uv).rgb*k;o=vec4(1.-(1.-a)*(1.-b),1);}`,
    difference: `void main(){vec4 a=texture(t1,uv);vec3 b=texture(t,uv).rgb;o=vec4(abs(b-a.rgb),1);}`,
    tone: `uniform vec3 lo,hi;uniform float g;void main(){vec4 c=texture(t,uv);o=vec4(mix(lo,hi,pow(clamp(c.rgb,0.,1.),vec3(g))),c.a);}`,
    sat: `uniform float k;void main(){vec4 c=texture(t,uv);o=vec4(mix(vec3(L(c.rgb)),c.rgb,k),c.a);}`,
    lens: `uniform vec2 c;uniform vec2 k;uniform float z;uniform mat3 m;uniform vec4 bg;uniform vec2 pad;void main(){vec2 d=(uv*R-c)/960.,S=R+2.*pad;float r=dot(d,d);vec3 q=m*vec3(d*(1.+k.x*r+k.y*r*r)*960.*z,1.);vec2 s=(c+q.xy/q.z+pad)/S;
vec2 e=fwidth(s)*R;float al=smoothstep(-.5,.5,min(min(s.x*R.x/e.x,(1.-s.x)*R.x/e.x),min(s.y*R.y/e.y,(1.-s.y)*R.y/e.y)));o=mix(bg,textureGrad(t,clamp(s,0.,1.),dFdx(s),dFdy(s)),al);}`,
    poly: `uniform float q[20],ba;uniform vec3 bg;void main(){vec2 d=(uv*R-vec2(960,540))/960.;float x=d.x,y=d.y;float b[10]=float[10](1.,y,y*y,y*y*y,x,x*y,x*y*y,x*x,x*x*y,x*x*x);vec2 s=vec2(0);for(int i=0;i<10;i++)s+=b[i]*vec2(q[i],q[i+10]);s=(s*960.+vec2(960,540))/R;float in_=step(0.,s.x)*step(s.x,1.)*step(0.,s.y)*step(s.y,1.);o=mix(vec4(bg,ba),textureGrad(t,clamp(s,0.,1.),dFdx(s),dFdy(s)),in_);}`,
    glyph: `uniform vec2 cell,org;uniform float lw,gain,base,flipd;uniform float th[8],lod,jit,sat;uniform vec2 lens;` + SYMBOL + `
void main(){vec2 d=(uv*R-R*.5)/960.;float r=dot(d,d);vec2 q0=R*.5+d*(1.+lens.x*r+lens.y*r*r)*960.;vec2 p=(q0-org)/cell,id=floor(p),f=p-id,e=(org+(id+.5)*cell-R*.5)/960.,g=e;for(int i=0;i<6;i++){float a=dot(g,g);g=e/(1.+lens.x*a+lens.y*a*a);}vec3 m=textureLod(t,(R*.5+g*960.)/R,lod).rgb;
float l=L(m)+(rnd(id.x,id.y,n)-.5)*jit;int k=0;for(int i=0;i<8;i++)if(l>th[i])k=i+1;float px=1./cell.x;float s=symbol(k,f,px*1.2,lw/cell.x);m=mix(vec3(L(m)),m,sat);o=vec4(m*(base+s*gain),1);}`,
    curve: `uniform float lens[10];uniform vec2 pad;void main(){vec2 d=(uv*R-R*.5)/960.,e=d*d;float b[5]=float[5](e.x,e.y,e.x*e.x,e.x*e.y,e.y*e.y);vec2 z=vec2(1);for(int i=0;i<5;i++)z+=b[i]*vec2(lens[i],lens[i+5]);vec2 s=(R*.5+d*z*960.+pad)/(R+2.*pad);o=texture(t,s)*step(0.,s.x)*step(s.x,1.)*step(0.,s.y)*step(s.y,1.);}`,
    light: `uniform vec3 g[21];void main(){vec2 p=uv*2.-1.;vec3 k=vec3(0),a=vec3(0);int u=0,v=15;float x=1.;for(int i=0;i<5;i++){float y=x;for(int j=0;j<5-i;j++){k+=g[u++]*y;if(i+j<3)a+=g[v++]*y;y*=p.y;}x*=p.x;}vec4 c=texture(t,uv);o=vec4(clamp(c.rgb*k+a,0.,1.),c.a);}`,
    net: `uniform vec2 cell,org;uniform float lens[10],lw,k,flipd;` + SYMBOL + `
void main(){vec2 d0=(uv*R-R*.5)/960.,e0=d0*d0;float b0[5]=float[5](e0.x,e0.y,e0.x*e0.x,e0.x*e0.y,e0.y*e0.y);vec2 z0=vec2(1);for(int i=0;i<5;i++)z0+=b0[i]*vec2(lens[i],lens[i+5]);vec2 p=(R*.5+d0*z0*960.-org)/cell,id=floor(p),f=p-id;float s=1.-symbol(uv.x>.68?7:8,f,1.2/cell.x,lw/cell.x);o=vec4(mix(texture(t,uv).rgb,vec3(1),s*k),1);}`,
    cells: `uniform vec2 cell,org,grid,at;uniform float lens[10];uniform float lw,gain,base,flipd,soft;` + SYMBOL + `
void main(){vec2 d0=(uv*R-R*.5)/960.,e0=d0*d0;float b0[5]=float[5](e0.x,e0.y,e0.x*e0.x,e0.x*e0.y,e0.y*e0.y);vec2 z0=vec2(1);for(int i=0;i<5;i++)z0+=b0[i]*vec2(lens[i],lens[i+5]);vec2 p=(R*.5+d0*z0*960.-org)/cell,id=floor(p),f=p-id;vec4 d=texelFetch(t,ivec2(at+clamp(id,vec2(0),grid-1.)),0);vec2 g1=texelFetch(t1,ivec2(at+clamp(id,vec2(0),grid-1.)),0).rg;int k=int(g1.r*255./20.+.5);
vec3 c=d.rgb;vec3 g=texture(t,(at+clamp(p,vec2(.5),grid-.5))/vec2(textureSize(t,0))).rgb;c=mix(c,g,soft);float s=symbol(k,f,1.2/cell.x,lw/cell.x);o=vec4(c*gain*mix(g1.g,1.,s),1);}`,
    ascii: `uniform vec2 cell,org,grid,at;uniform float gain,base,count,plate,invert,seed,jit;
void main(){vec2 p=(uv*R-org)/cell,id=floor(p),f=p-id;vec3 m;if(plate>.5){m=texelFetch(t,ivec2(at+clamp(id,vec2(0),grid-1.)),0).rgb;if(id.x<0.||id.y<0.||id.x>=grid.x||id.y>=grid.y)m=vec3(0);}else{m=vec3(0);for(int i=0;i<4;i++)for(int j=0;j<4;j++)m+=textureLod(t,(org+(id+(vec2(float(i),float(j))+.5)/4.)*cell)/R,1.).rgb;m/=16.;}
float l=max(max(m.r,m.g),m.b)*.6+L(m)*.4;l+=(rnd(id.x,id.y,seed)-.5)*jit*step(.03,l);float k=clamp(floor(l*count),0.,count-1.);vec2 gd=fwidth(p)*vec2(1./count,1.);float s=textureLod(t1,vec2((k+clamp(f.x,.02,.98))/count,f.y),clamp(log2(max(fwidth(p).x*8.,fwidth(p).y*16.)),0.,3.)).r;
o=vec4(m*(base+s*gain),1);}`,
    scan: `uniform float per,duty,dark,lift,off,wob;void main(){vec4 c=texture(t,uv);float y=uv.y*R.y+off+wob*(vn(vec2(uv.x*5.,uv.y*60.),n)-.5);float f=fract(y/per)*per,s=smoothstep(0.,1.,f)*(1.-smoothstep(duty,duty+1.,f));o=vec4(clamp(c.rgb*mix(1.-dark,1.,s)+lift*s,0.,1.),c.a);}`,
    card: `uniform float q[12];uniform vec2 size;uniform float shade;void main(){vec2 d=(uv*R-vec2(960,540))/960.;float b[6]=float[6](1.,d.x,d.y,d.x*d.x,d.x*d.y,d.y*d.y);vec2 s=vec2(0);for(int i=0;i<6;i++)s+=b[i]*vec2(q[i],q[i+6]);
vec4 c=texture(t,uv);vec2 in_=step(vec2(0),s)*step(s,vec2(1));vec4 a=texture(t1,s)*in_.x*in_.y;vec2 z=s-vec2(0.,5.)/size;vec2 iz=step(vec2(0),z)*step(z,vec2(1));float sh=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)sh+=textureLod(t1,z+vec2(float(i),float(j))*4./size,2.).a;sh*=shade/25.*iz.x*iz.y;
o=vec4(c.rgb*(1.-sh)*(1.-a.a)+a.rgb,1);}`,
    paint: `uniform vec2 at;uniform float rows;void main(){vec2 g=vec2(160,90),S=vec2(textureSize(t1,0)),p=clamp(uv*g,vec2(.5),g-.5);vec3 a=textureLod(t1,(at+p)/S,0.).rgb,b=textureLod(t1,(at+vec2(0,90)+p)/S,0.).rgb;if(rows>.5)b=vec3(texelFetch(t2,ivec2(0,int(uv.y*540.)),0).r);o=vec4(mix(b,a,texture(t,uv).rgb),1);}`,
    lines: `uniform float per,at,amp,a,b;void main(){vec3 c=texture(t,uv).rgb;float y=uv.y*R.y-.5-at;y=abs(mod(y+per*.5,per)-per*.5);o=vec4(clamp(c+amp*clamp(1.6-y,0.,1.)*smoothstep(a,b,L(c)),0.,1.),1);}`,
    blur: `uniform vec2 d;void main(){vec4 c=vec4(0);float w=0.;for(int i=-20;i<=20;i++){float g=exp(-float(i*i)/128.);c+=texture(t,uv+d*float(i)/8./R)*g;w+=g;}o=c/w;}`,
    focus: `uniform vec4 fx,fy;uniform vec2 dir;uniform float cap;void main(){vec2 p=uv*R;float r=min(cap,max(0.,fx.x-p.x)*fx.y+max(0.,p.x-fx.z)*fx.w+max(0.,fy.x-p.y)*fy.y+max(0.,p.y-fy.z)*fy.w);vec4 c=vec4(0);float w=0.;for(int i=-14;i<=14;i++){float g=1.-smoothstep(12.,15.,abs(float(i)));c+=texture(t,uv+dir*r*float(i)/14./R)*g;w+=g;}o=c/w;}`,
    defocus: `uniform vec4 m;uniform vec2 c,off;void main(){vec2 d=(uv*R-c)/960.,U=uv-off/R;float r=length(d*vec2(1.,m.w)),g=length(vec2(m.x,m.y*pow(r,m.z)));if(g<.25){o=texture(t,U);return;}vec4 s=vec4(0);float w=0.;for(int i=0;i<96;i++){float a=(float(i)+.5)/96.,q=sqrt(-2.*log(1.-a*.985)),h=float(i)*2.399963;s+=textureLod(t,U+vec2(cos(h),sin(h))*q*g/R,log2(max(1.,g*.35)));w+=1.;}o=s/w;}`,
    crt: `uniform float amp;uniform float lens[10];void main(){vec2 d=(uv*R-R*.5)/960.,e=d*d;float v=d.y*(1.+lens[5]*e.x+lens[6]*e.y+lens[7]*e.x*e.x+lens[8]*e.x*e.y+lens[9]*e.y*e.y)*960.*6.2831853/8.712;vec4 q=texture(t,uv);o=vec4(q.rgb*(1.+amp*(cos(v)+.12*cos(2.*v)+.04*sin(v))),q.a);}`,
    radial: `uniform vec2 c;uniform float a,b,cap,tw;void main(){vec2 d=uv*R-c;float r=length(d*vec2(1.,1.35))/960.;float k=min(cap,a*max(0.,r-b));vec2 u=normalize(d+1e-3);u=normalize(mix(vec2(sign(u.x),0.),u,tw));vec4 s=vec4(0);float w=0.;for(int i=-16;i<=16;i++){float g=1.-smoothstep(12.,17.,abs(float(i)));s+=texture(t,uv+u*k*float(i)/16./R)*g;w+=g;}o=s/w;}`,
    down: `void main(){vec2 d=.25/vec2(textureSize(t,0))*4.;o=(texture(t,uv+d*vec2(-.5))+texture(t,uv+d*vec2(.5,-.5))+texture(t,uv+d*vec2(-.5,.5))+texture(t,uv+d*vec2(.5)))*.25;}`,
    split: `uniform vec2 d;void main(){o=vec4(texture(t,uv+d/R).r,texture(t,uv).g,texture(t,uv-d/R).b,1);}`,
    threshold: `uniform float a,b;uniform vec3 lo,hi;void main(){float s=smoothstep(a-b,a+b,L(texture(t,uv).rgb));o=vec4(mix(lo,hi,s),1);}`,
    vignette: `uniform float a,b,k,g;uniform vec3 tint;void main(){vec2 q=(uv-.5)*vec2(1.,.5625)*2.;float v=smoothstep(a,b,length(q));o=vec4(mix(texture(t,uv).rgb,tint,v*k),1);}`,
    grain: `uniform float a;void main(){vec2 p=floor(uv*R);vec3 c=texture(t,uv).rgb;float g=rnd(p.x,p.y,n)+rnd(p.x,p.y,n+31.)-1.;g+=vn(uv*R/2.5,n+9.)-.5;o=vec4(clamp(c+g*a/255.,0.,1.),1);}`,
  };
  const prog = {};
  const vb = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const sh = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + src);
    return s;
  };
  const program = (name) => {
    if (prog[name]) return prog[name];
    const p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, HEAD + SRC[name]));
    gl.bindAttribLocation(p, 0, "p");
    gl.linkProgram(p);
    const u = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const a = gl.getActiveUniform(p, i), key = a.name.replace("[0]", "");
      u[key] = { loc: gl.getUniformLocation(p, a.name), type: a.type, size: a.size };
    }
    return (prog[name] = { p, u });
  };
  const texture = () => {
    const x = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, x);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    return x;
  };
  const upCache = {}, still = new Map(), pool = [];
  let used = 0;
  const G = { gl };
  G.begin = () => { used = 0; };
  G.up = (key, source) => {
    const x = (upCache[key] = upCache[key] || texture());
    gl.bindTexture(gl.TEXTURE_2D, x);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    gl.generateMipmap(gl.TEXTURE_2D);
    return x;
  };
  G.still = (source) => {
    if (!still.has(source)) {
      const x = texture();
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
      gl.generateMipmap(gl.TEXTURE_2D);
      still.set(source, x);
    }
    return still.get(source);
  };
  G.exact = (source) => {
    if (!still.has(source)) {
      const x = G.still(source);
      gl.bindTexture(gl.TEXTURE_2D, x);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    }
    return still.get(source);
  };
  const target = () => {
    if (!pool[used]) {
      const x = texture(), f = gl.createFramebuffer();
      gl.texStorage2D(gl.TEXTURE_2D, 11, gl.RGBA8, W, H);
      gl.bindFramebuffer(gl.FRAMEBUFFER, f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x, 0);
      pool[used] = { x, f };
    }
    return pool[used++];
  };
  const DEF = { cells: { lens: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0] }, paint: { rows: 0 }, lens: { c: [960, 540], k: [0, 0], z: 1, m: [1, 0, 0, 0, 1, 0, 0, 0, 1], bg: [0, 0, 0, 0], pad: [0, 0] }, glyph: { lod: 2, jit: 0, sat: 1, lens: [0, 0] }, over: { k: 1 }, defocus: { off: [0, 0] }, poly: { bg: [0, 0, 0], ba: 1 }, add: { k: 1 }, screen: { k: 1 } };
  G.run = (name, tex, u = {}, out) => {
    const q = program(name), list = Array.isArray(tex) ? tex : [tex], dst = out ? null : target();
    gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null);
    gl.viewport(0, 0, W, H);
    gl.useProgram(q.p);
    gl.bindBuffer(gl.ARRAY_BUFFER, vb);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    list.forEach((x, i) => {
      gl.activeTexture(gl.TEXTURE0 + i);
      gl.bindTexture(gl.TEXTURE_2D, x);
    });
    gl.activeTexture(gl.TEXTURE0);
    const all = { ...DEF[name], ...u, n: G.n, flip: out ? 1 : 0 };
    for (const [k, i] of [["t", 0], ["t1", 1], ["t2", 2]]) if (q.u[k]) gl.uniform1i(q.u[k].loc, i);
    for (const [k, v] of Object.entries(all)) {
      const a = q.u[k];
      if (!a) continue;
      if (a.type === gl.FLOAT) a.size > 1 ? gl.uniform1fv(a.loc, v) : gl.uniform1f(a.loc, v);
      else if (a.type === gl.FLOAT_VEC2) gl.uniform2fv(a.loc, v);
      else if (a.type === gl.FLOAT_VEC3) gl.uniform3fv(a.loc, v);
      else if (a.type === gl.FLOAT_VEC4) gl.uniform4fv(a.loc, v);
      else if (a.type === gl.FLOAT_MAT3) gl.uniformMatrix3fv(a.loc, false, v);
    }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!dst) return null;
    gl.bindTexture(gl.TEXTURE_2D, dst.x);
    gl.generateMipmap(gl.TEXTURE_2D);
    return dst.x;
  };
  G.gauss = (x, r, ry = r) => G.run("blur", G.run("blur", x, { d: [r, 0] }), { d: [0, ry] });
  G.glow = (x, r, k) => G.run("screen", [x, G.gauss(x, r)], { k });
  G.show = (x) => G.run("copy", x, {}, true);
  window.G = G;
})();
