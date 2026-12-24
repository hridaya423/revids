window.ORBIT=(()=>{
  const source=`#version 300 es
precision highp float;
in vec2 u;
out vec4 o;
uniform sampler2D land,lights,cloud;
uniform float frame;
const float pi=3.14159265359;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float ease(float a,float b,float v){float s=sat((v-a)/(b-a));return s*s*s*(10.+s*(6.*s-15.));}
mat2 rot(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
float hash(vec2 v){
  vec3 p=fract(v.xyx*vec3(.1031,.1030,.0973));
  p+=dot(p,p.yzx+33.33);
  return fract((p.x+p.y)*p.z);
}
float noise(vec2 v){
  vec2 f=fract(v),a=floor(v);
  f=f*f*(3.-2.*f);
  return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),mix(hash(a+vec2(0,1)),hash(a+1.),f.x),f.y);
}
float stars(vec2 p,float size,float seed){
  p=p/size+vec2(42.7,11.3)*seed;
  vec2 j=floor(p);
  float h=hash(j);
  vec2 centre=vec2(hash(j+8.1),hash(j+7.3))*.85+.075;
  vec2 delta=size*(fract(p)-centre);
  return h<.64?0.:exp(-dot(delta,delta)/(1.+1.7*pow(h,13.)))*(.01+.44*pow(h,44.));
}
vec2 uv(vec3 n){
  return vec2(.5+atan(n.x,n.z)/(2.*pi),.5-asin(clamp(n.y,-1.,1.))/pi);
}
vec3 surface(vec3 n,float travel){
  n.xy=rot(-.26+.49*travel)*n.xy;
  n.yz=rot(-.18-.193*travel)*n.yz;
  n.xz=rot(.7-1.61*travel-.51*ease(1002.,1044.,frame))*n.xz;
  return n;
}
void main(){
  float time=clamp((frame-931.)/106.,0.,1.);
  float travel=.22*time+.78*(.5-.5*cos(time*pi));
  float rise=smoothstep(932.,957.,frame);
  float pull=.24*time+.76*smoothstep(938.,1008.,frame);
  float last=ease(1007.,1040.,frame);
  vec2 xy=(u-.5)*vec2(1920.,-1080.);
  float radius=exp(mix(log(4600.),log(339.),pull))+205.*last;
  vec2 centre=vec2(mix(-234.,0.,smoothstep(935.,1002.,frame)),
    (1.-ease(971.,990.,frame))*min(0.,mix(42.,453.,ease(936.,977.,frame))-radius)-8.*sin(time*pi));
  vec2 p=xy-centre;
  float edge=length(p)-radius;
  float alpha=smoothstep(-1.1,1.1,-edge);
  float sunA=.093-.284*time-.927*ease(949.,980.,frame);
  vec2 radial=vec2(sin(sunA),cos(sunA));
  float altitude=mix(-.78,.38,smoothstep(932.,1005.,frame))-last*1.27;
  vec3 sun=normalize(vec3(radial,altitude));
  float fade=1.-smoothstep(950.,977.,frame);
  vec2 flare=centre+radial*(radius+mix(-21.,58.,rise)+122.*smoothstep(946.,971.,frame));
  vec2 delta=xy-flare;
  float dist=length(delta);
  float light=pow(max(0.,dot(normalize(p),radial)),6.);
  vec2 sky=rot(time*.054)*(xy*(1.+travel*.049)+vec2(19.,53.)*time);
  float speck=stars(sky,26.,.2)+stars(sky,42.,.35)+stars(sky,79.,1.09);
  float milky=noise(sky/258.+3.91)*noise(sky/97.);
  vec3 outer=vec3(.0026,.0037,.007)+vec3(.011,.016,.027)*milky+speck*vec3(.77,.82,1.)*(.34+.7*travel);
  vec3 col=vec3(0.);
  if(edge<1.2){
    float focal=1576.;
    float D=sqrt(1.+sq(focal/radius));
    vec3 ray=normalize(vec3(p,-focal));
    float t=-D*ray.z-sqrt(max(0.,1.-D*D*dot(ray.xy,ray.xy)));
    vec3 n=normalize(vec3(0,0,D)+t*ray);
    vec3 world=surface(n,travel);
    vec2 st=uv(world);
    float sunline=dot(n,sun);
    float ndv=clamp(dot(n,-ray),0.,1.);
    float limb=pow(1.-ndv,2.6);
    float day=smoothstep(-.045,.22,sunline);
    float incidence=max(0.,sunline);
    vec3 albedo=pow(texture(land,st,-.47).rgb,vec3(1.94));
    float ocean=1.-smoothstep(.015,.058,dot(albedo,vec3(.65,.72,.13)));
    vec2 cloudDrift=vec2(-.0043*time,.0023*time);
    float vapour=texture(cloud,st+cloudDrift,-.45).r;
    float detail=noise(st*2361.)*.47+noise(st*5362.)*.22+noise(st*1256.)*.31;
    vapour=smoothstep(.04,.86,vapour*(.75+.57*detail));
    vec3 w=surface(normalize(n+.0038*sun),travel);
    float shadow=smoothstep(.11,.79,texture(cloud,uv(w)+cloudDrift,-.14).r);
    float shine=pow(max(dot(reflect(ray,n),sun),0.),104.)*ocean*(.061+.34*detail*detail);
    vec3 sea=vec3(.005,.036,.091)+.22*albedo;
    vec3 earth=mix(albedo*1.12,sea,ocean);
    earth*=1.-.45*shadow;
    earth+=shine*vec3(.74,.63,.49);
    earth=mix(earth,vec3(.742,.781,.797),vapour*.87);
    vec3 blue=vec3(.062,.208,.47);
    float air=pow(1.-ndv,2.64);
    vec3 scatter=blue*(.075+.89*air);
    vec3 sunset=mix(vec3(1.,.545,.297),vec3(1.,.981,.949),smoothstep(.05,.24,sunline));
    col=day*(earth*sqrt(incidence)*1.37*sunset+scatter*mix(.46,1.21,incidence));
    col+=(1.-day)*(vec3(.0016,.0044,.009)+.011*albedo+vec3(.006,.013,.023)*vapour);
    float city=texture(lights,st,-.38).r;
    float glow=textureLod(lights,st,4.3).r;
    vec3 tungsten=mix(vec3(1.,.335,.094),vec3(1.,.711,.415),city);
    col+=(1.-day)*(1.-.66*vapour)*(city*city*3.7+.45*city+.64*glow)*tungsten;
    col+=vec3(1.,.385,.133)*exp(-abs(sunline)*21.)*(.076+.74*air)*day;
    float arc=world.y-.892-.014*sin(st.x*53.+time*4.)-.035*noise(st*13.);
    float polar=exp(-sq(arc/.012))+.33*exp(-sq((arc-.018)/.021));
    float streak=(.23+noise(st*vec2(511.,19.))*.72)*smoothstep(.04,.94,noise(st*vec2(23.,3.)));
    col+=polar*streak*(1.-day)*smoothstep(986.,1025.,frame)*mix(vec3(.015,.123,.086),vec3(.132,.038,.197),last);
  }
  vec3 hue=mix(vec3(.063,.266,.692),vec3(.532,.061,.471),last*.83);
  float bloom=(.093+.8*light)*(1.+fade*1.06);
  float rimWidth=max(1.,radius*.005);
  vec3 rim=mix(hue,vec3(1.,.43,.122),fade*pow(light,2.));
  outer+=bloom*rim*(.62*exp(-max(0.,edge)/rimWidth)+.209*exp(-max(0.,edge)/(.024*radius)));
  col+=bloom*rim*(.205*exp(-max(0.,-edge)/(.011*radius)));
  col=mix(outer,col,alpha);
  float sunrise=.55+.45*rise;
  float sunVis=1.-smoothstep(0.,6.,-edge);
  float diff=exp(-dist*.0029)*.277+exp(-dist*.011)*.657;
  float streak=exp(-abs(delta.y)*.159)*exp(-abs(delta.x)*.00272);
  vec3 star=vec3(1.,.359,.092)*diff+vec3(1.,.63,.284)*streak*.6;
  star+=vec3(3.1,2.5,1.94)*exp(-sq(dist/28.));
  star+=vec3(1.,.548,.208)*exp(-sq(dist/143.))*.345;
  col+=fade*sunrise*star*(.22+.78*sunVis);
  col+=fade*pow(max(0.,dot(normalize(p),radial)),42.)*vec3(.77,.16,.033)*exp(-abs(edge)*.037);
  o=vec4(pow(clamp(col,0.,1.),vec3(1./2.2)),1.);
}`;
  let ready;
  async function draw(n){
    if(!ready)ready=ENGINE.surface(source,{
      land:'assets/print/day.jpg',lights:'assets/print/night.jpg',cloud:'assets/print/cloud.jpg'
    });
    return (await ready)(n);
  }
  return {draw};
})();
