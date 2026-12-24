window.GLSL = (() => {
  const head = `#version 300 es
precision highp float; precision highp int;
in vec2 u; out vec4 o;
float luma(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float pix(vec2 p, float s){ uvec3 v=uvec3(ivec3(ivec2(floor(p))+4096,int(s)+7)); v=v*1664525u+1013904223u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; v^=v>>16u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; return float(v.z>>8u)/16777216.; }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y); }
`;
  const vert = `#version 300 es
out vec2 u; void main(){ u=vec2(gl_VertexID%2*2,gl_VertexID/2*2); gl_Position=vec4(u*2.-1.,0,1); }`;

  // Footage, cuts and type. Everything that moves is sampled N times across the open shutter.
  const scene = head + `
#define N 32
uniform sampler2D A,B,T,F;
uniform vec4 ca[N], cb[N];      // zoom, x, y, roll
uniform vec4 pa, pb;            // camera crop, flip
uniform vec4 ga, gb;            // gain, saturation, 709 fix, defocus
uniform float mx[N]; uniform int mode; uniform float mk;
uniform vec4 la, lb; uniform vec3 lac, lbc;   // light: x, y, radius, strength
uniform vec4 ty;                // type: caption half width, treatment, exposure, negative fill
uniform float seed;
vec2 cam(vec2 v, vec4 c){ vec2 p=(v-.5)*vec2(16./9.,1.); float s=sin(c.w),k=cos(c.w); p=mat2(k,s,-s,k)*p/c.x; return p*vec2(9./16.,1.)+.5+c.yz; }
vec3 lin(vec3 c){ return pow(max(c,0.),vec3(2.2)); }
vec3 fix709(vec3 c){ float y=dot(c,vec3(.299,.587,.114)), b=(c.b-y)/1.772, r=(c.r-y)/1.402; return vec3(y+1.5748*r, y-.1873*b-.4681*r, y+1.8556*b); }
vec3 pick(sampler2D S, vec2 v, vec4 c, vec4 p, vec4 g){
  vec2 q=cam(v,c);
  if(p.w>.5)q.x=1.-q.x;
  vec3 k=texture(S,q).rgb;
  if(g.z>.5)k=fix709(k);
  k=lin(k);
  return max(vec3(0.),mix(vec3(luma(k)),k,g.y))*g.x;
}
void main(){
  vec2 v=vec2(u.x,1.-u.y); vec2 sv=v;
  float W=textureLod(T,v,0.).a;
  int look=int(ty.y+.5);
  if(look==1){ // glass letters bend the picture behind them
    float e=.0016; vec2 g=vec2(textureLod(T,v+vec2(e,0),3.2).a-textureLod(T,v-vec2(e,0),3.2).a, textureLod(T,v+vec2(0,e*1.7),3.2).a-textureLod(T,v-vec2(0,e*1.7),3.2).a);
    vec2 g2=vec2(textureLod(T,v+vec2(.006,0),5.).a-textureLod(T,v-vec2(.006,0),5.).a, textureLod(T,v+vec2(0,.01),5.).a-textureLod(T,v-vec2(0,.01),5.).a);
    sv=clamp(v+(g*.114+g2*.14)*W,.001,.999);
  }
  vec3 col=vec3(0);
  for(int i=0;i<N;i++){
    float m=mx[i]; vec3 a=vec3(0),b=vec3(0);
    if(m<1.) a=pick(A,sv,ca[i],pa,ga);
    if(m>0.) b=pick(B,sv,cb[i],pb,gb);
    float k=m;
    if(m>0.&&m<1.){
      if(mode==1) k=smoothstep(0.,1.,(m*2.4-.7)+(luma(a.rgb)*.9-.35));            // burns through the highlights
      if(mode==2){ float w=noise(v*vec2(16.,9.)*1.3+seed)*.5+noise(v*vec2(16.,9.)*4.)*.25; float l=pow(luma(b.rgb),.35); k=smoothstep(0.,.35,m*1.9-1.05+l*.75+w*.35-.2); a.rgb+=vec3(1.3,.42,.1)*smoothstep(.0,.3,k)*smoothstep(1.,.5,k)*mk; }  // grows along the bright branches
      if(mode==3) k=smoothstep(-.02,.02,m*1.04-.02-(v.x*.985+.0075*sin(v.y*40.)));      // wipe
    }
    col+=mix(a.rgb,b.rgb,k);
  }
  col/=float(N);
  vec2 ar=vec2(16./9.,1.); float da=length((v-la.xy)*ar)/la.z, db=length((v-lb.xy)*ar)/lb.z;
  col=col*(1.+lac*la.w*exp(-da*da))+lac*la.w*.018*exp(-da*da*1.6); col=col*(1.+lbc*lb.w*exp(-db*db))+lbc*lb.w*.018*exp(-db*db*1.6);
  vec4 f=texture(F,vec2(v.x,1.-v.y)); col=col*(1.-f.a)+f.rgb;
  vec4 t=texture(T,v);
  if(look==3){o=vec4(col,1.);return;}
  float soft=textureLod(T,v,5.25).a,wide=textureLod(T,v,7.1).a;
  float local=textureLod(T,v,3.4).a;
  float mask=clamp(soft*1.1+wide*.98+local*.42,0.,1.);
  float strength=ty.w*(.61+.42*smoothstep(.014,.34,luma(col)));
  float shade=strength*mask;
  if(ty.x>0.){
    vec2 pos=abs(v-.5)*vec2(1920.,1080.);
    vec2 m=pos/vec2(ty.x+226.,292.);
    float pool=exp(-dot(m,m));
    float high=smoothstep(.014,.34,luma(col));
    shade+=pool*(.18+.91*high)*clamp(ty.w*.26,0.,1.)+local*.98;
  }
  col*=exp(-shade);
  vec3 tc=t.a>0.?lin(t.rgb/t.a):vec3(0);
  if(look==1){ float e=.0012; vec2 g=vec2(textureLod(T,v+vec2(e,0),2.6).a-textureLod(T,v-vec2(e,0),2.6).a, textureLod(T,v+vec2(0,e*1.7),2.6).a-textureLod(T,v-vec2(0,e*1.7),2.6).a);
    float rim=clamp(length(g)*1.6,0.,1.); float sp=pow(clamp(dot(normalize(vec3(-g*3.,.6)),normalize(vec3(-.5,-.7,.5))),0.,1.),10.);
    col=mix(col,col*1.7+vec3(.09,.08,.07)+vec3(2.6,2.2,1.8)*sp*rim+vec3(.9,.86,.8)*rim*.5,t.a);
  }else{
    col=mix(col,tc*ty.z,t.a);
    if(look==0)col+=soft*vec3(1.,.94,.86)*.013*ty.z;
  }
    o=vec4(col,1.);
}`;

  // Traces, vias, LEDs and solder balls: camera-facing capsules with real perspective, focus and exposure time.
  const geoV = `#version 300 es
precision highp float;
layout(location=0) in vec4 p0; layout(location=1) in vec4 p1; layout(location=2) in vec4 c; layout(location=3) in vec4 e;
uniform mat3 R; uniform vec3 eye; uniform vec4 lens; uniform vec4 c2;   // lens: focal, focus distance, aperture, near
out vec2 q; flat out vec4 seg; flat out vec4 col; flat out vec4 ex; flat out vec3 rr;
void main(){
  vec3 a=R*(p0.xyz-eye), b=R*(p1.xyz-eye); float n=lens.w; vec2 tt=e.xy;
  gl_Position=vec4(2,2,2,1); q=vec2(0); seg=vec4(0); col=c; ex=e; rr=vec3(1);
  if(a.z<n&&b.z<n) return;
  if(a.z<n){ float k=(n-a.z)/(b.z-a.z); a=mix(a,b,k); tt.x=mix(e.x,e.y,k); } else if(b.z<n){ float k=(n-b.z)/(a.z-b.z); b=mix(b,a,k); tt.y=mix(e.y,e.x,k); }
  vec2 A=a.xy/a.z*lens.x, B=b.xy/b.z*lens.x; float ra=p0.w*.5*lens.x/a.z, rb=p0.w*.5*lens.x/b.z;
  float s=sin(c2.w),k=cos(c2.w); mat2 m=mat2(k,s,-s,k); vec2 sh=vec2(c2.y*1920.,-c2.z*1080.); A=m*(A*c2.x)-sh*c2.x; B=m*(B*c2.x)-sh*c2.x; ra*=c2.x; rb*=c2.x;
  float co=lens.z*abs(1./min(a.z,b.z)-1./lens.y)*lens.x, cm=lens.z*abs(2./(a.z+b.z)-1./lens.y)*lens.x; co=cm;
  float pad=max(ra,rb)+co*1.3+2.5; vec2 d=B-A; float L=length(d); d=L>1e-4?d/L:vec2(1,0); vec2 o=vec2(-d.y,d.x);
  vec2 g=vec2(gl_VertexID%2,gl_VertexID/2); vec2 w=mix(A-d*pad,B+d*pad,g.x)+o*pad*(g.y*2.-1.);
  q=w; seg=vec4(A,B); ex=vec4(tt,e.zw); rr=vec3(ra,rb,co); gl_Position=vec4(w/vec2(960.,540.),0,1);
}`;
  const geoF = `#version 300 es
precision highp float; in vec2 q; flat in vec4 seg; flat in vec4 col; flat in vec4 ex; flat in vec3 rr; uniform vec4 hd; uniform float wt; out vec4 o;  // hd: head, trail, idle, glow
void main(){
  int k=int(ex.z+.5); vec2 a=seg.xy,b=seg.zw,d=b-a; float h=clamp(dot(q-a,d)/max(dot(d,d),1e-6),0.,1.); vec2 v=q-a-d*h; float dist=length(v), r=mix(rr.x,rr.y,h), dim=1.;
  if(k==3){ mat2 z=mat2(1,0,0,1); vec2 s=abs(v)-r*.62; dist=length(max(s,0.))+min(max(s.x,s.y),0.)+r*.62; }
  if(r<.8){ dim=r/.8; r=.8; }
  float c=rr.z, s=max(.75,c); if(c>.5) dim*=(k==0||k==4)?r/(r+c*.8):r*r/((r+c*.8)*(r+c*.8));
  float cov=smoothstep(r+s,r-s,dist);
  if(k==2){ vec2 n=v/max(r,.001); float n2=dot(n,n); vec3 N=vec3(n,sqrt(max(0.,1.-n2))); vec3 V=reflect(vec3(0,0,-1),N);
    float l=smoothstep(.55,.72,V.y+V.x*.25)*2.6+smoothstep(.12,.0,abs(V.x+.75))*.8+.05+.16*smoothstep(-.9,.2,V.y); vec3 m=vec3(.92,.94,1.)*l+vec3(1.,.5,.22)*.35*smoothstep(-.1,-.9,V.y); m*=mix(.35,1.,N.z);
    float al=cov*mix(1.,r*r/((r+c)*(r+c)),step(.5,c)); o=vec4(m*col.rgb*al,al*col.a)*wt; return; }
  if(k==4){ float w=max(r*.32,.8); cov*=smoothstep(r-w-s,r-w+s,dist); }
  float t=mix(ex.x,ex.y,h), e=1.;
  if(ex.w<.5){ float u=hd.x-t; e=u<0.?0.:hd.z+hd.w*exp(-u/hd.y); }
  if(k==5){ float x=dist/max(r+c,1.); cov=exp(-x*x*5.)*step(x,1.2)*clamp((1.-x)*4.,0.,1.); }
  cov*=dim; o=vec4(col.rgb*e*cov,col.a*cov*min(e,1.))*wt;
}`;
  const add = head + `uniform sampler2D S; uniform float k; void main(){ o=texture(S,u)*k; }`;

  const down = head + `uniform sampler2D S; uniform vec2 px; uniform float first;
void main(){ vec3 c=vec3(0); float w=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec3 k=texture(S,u+vec2(x,y)*px).rgb; float q=(x==0?2.:1.)*(y==0?2.:1.); if(first>.5){ q/=1.+luma(k)*.6; k*=smoothstep(.45,1.5,luma(k)); k=min(k,vec3(18.)); } c+=k*q; w+=(x==0?2.:1.)*(y==0?2.:1.); } o=vec4(c/w,1); }`;
  const up = head + `uniform sampler2D S,P; uniform vec2 px; uniform float r;
void main(){ vec3 c=vec3(0); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) c+=texture(S,u+vec2(x,y)*px*r).rgb*(x==0?2.:1.)*(y==0?2.:1.); o=vec4(texture(P,u).rgb+c/16.,1); }`;

  // One film stock for every source.
  const grade = head + `
uniform sampler2D S,G,printed; uniform float onPaper; uniform float n, expo, bloom, fade, burn, ca, vig, grainAmt; uniform vec3 tint;
vec3 curve(vec3 x){ x=max(x,0.); return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){
  vec2 d=u-.5; float r2=dot(d*vec2(1.25,1.),d*vec2(1.25,1.)); vec2 k=d*r2*ca;
  vec3 c=vec3(texture(S,u-k).r,texture(S,u).g,texture(S,u+k).b);
  vec3 b=texture(G,u).rgb;
  c+=b*vec3(.05,.048,.046)*bloom+vec3(luma(b))*vec3(.031,.015,.009)*bloom;      // bloom plus red halation
  c*=expo*tint; c*=mix(1.,smoothstep(1.05,.12,r2*1.7),vig);
  c=c*(1.+burn*9.)+burn*vec3(1.,.62,.36)*exp(-r2*5.)*1.2;
  c=mix(min(curve(c*.83)*1.07,1.),min(c,.99),.28);
  float l=luma(c); c=mix(vec3(l),c,.93);
  c+=(1.-l)*(1.-l)*vec3(.0012,.0024,.0052)-l*l*vec3(-.006,.0,.012);
  c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.16);
  if(onPaper>.5){
    vec2 at=vec2(u.x,1.-u.y);
    float dust=pix(gl_FragCoord.xy,17.)-.5;
    at+=vec2(dust,noise(gl_FragCoord.xy*.8)-.5)*vec2(.00029,.00051);
    vec4 p=mix(textureLod(printed,at,0.),textureLod(printed,at,1.),.23);
    c=c*(1.-p.a)+p.rgb;
  }
  vec2 gp=gl_FragCoord.xy; float g=(pix(gp,n)*2.+pix(gp+vec2(1,0),n)+pix(gp+vec2(0,1),n)+pix(gp-vec2(1,0),n)+pix(gp-vec2(0,1),n))/6.*2.6-1.3; c+=g*grainAmt*(.035+.05*l*(1.-l)*2.);
  o=vec4(clamp(c*fade,0.,1.)+ (pix(gp,n+3000.)-.5)/255.,1.);
}`;
  return { vert, scene, geoV, geoF, add, down, up, grade };
})();
