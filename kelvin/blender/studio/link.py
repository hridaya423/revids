"""Exploded study of the N1 as pictured in Neuralink's public product illustration."""
import re
rng=random.Random(36)
sc.render.motion_blur_shutter=.49
sc.cycles.max_bounces=7
sc.view_settings.exposure=.12
world.inputs[1].default_value=.27
world.inputs[0].default_value=(.221,.287,.391,1)
nickel=solid('Brushed titanium','bcb7a8',.965,.345,.00065,45,.19)
bevel=solid('Lapped titanium','dcdee3',.93,.215,.00045,26)
gold=solid('Flash gold','efb56a',.91,.245,.0007,29,.12)
coil=solid('Induction loop','e89951',.927,.284,.00046,24,.3)
carbon=solid('Encapsulant','1a1b20',.16,.41,.00043,26)
sleeve=solid('Ceramic housing','1e2024',.34,.306,.00018,49,.47)
gloss=solid('Seal','090d11',.268,.17,.00041,16,.44)
base=solid('Cartridge','37404a',.5,.38,.001,22)
logo=solid('Engraving','e7e7e5',.26,.322)
ceramic=solid('Substrate','ddd8c8',.151,.369,.00085,53)
cream=solid('Silicone','c1c5c2',.065,.42,.0014,41,.12)
bsdf(cream).inputs['Subsurface Weight'].default_value=.09
bsdf(cream).inputs['Subsurface Scale'].default_value=.152
charcoal=solid('Black ceramic','373a43',.34,.449,.0023,40)
alloy=solid('Palladium','cbc7be',.9,.245,.0009,24)
passive=solid('MLCC','857b69',.216,.45,.00064,18)
blue=solid('Flex','758d95',.527,.269,.00051,28,.41)
film=solid('Polyimide','b6b2a0',.46,.288,.0012,19,.68)
pad=solid('Parylene','a7b0a9',.63,.364,.0006,26,.31)
glint=solid('Thin film','c5d5dc',.88,.264,.0002,21,.34)
for ma in [blue,film,pad]:
 p=bsdf(ma)
 if 'Thin Film Thickness' in p.inputs:p.inputs['Thin Film Thickness'].default_value=441
def polar(r,a):return r*m.cos(a),r*m.sin(a)
def tangent(x,y,z,w,h,t,a,ma,r=.02):
 o=box(x,y,z,w,h,t,ma,r);o.rotation_euler.z=a
 return o
def radial(r,a,z,w,h,t,ma,k=.02):return tangent(*polar(r,a),z,w,h,t,a,ma,k)
def mount(name):
 group=root_object(name)
 keep_group(group)
 group.parent=body
 return group
def engraving():
 tokens=iter(re.findall(r'[MLCHZ]|-?\d+(?:\.\d+)?',(ROOT/'cad/n1-mark.txt').read_text()))
 def pair():return complex(float(next(tokens)),float(next(tokens)))
 points=[]
 for t in tokens:
  if t in 'ML':points.append(pair())
  if t=='H':points.append(complex(float(next(tokens)),points[-1].imag))
  if t=='C':
   a,c,d,e=points[-1],pair(),pair(),pair()
   for i in range(1,16):
    u=i/15;v=1-u
    points.append(a*v**3+3*c*u*v*v+3*d*v*u*u+e*u**3)
 shape=[((q.real-28.2)*.212,(17.5-q.imag)*.212) for q in points]
 plate=tiled_surface('Ceramic inlay',[shape],.006,logo,.0009)
 plate.location.z=1.93
cylinder(0,0,.14,10.32,2.92,sleeve,.212,224,9.622)
cylinder(0,0,1.482,9.91,.18,gloss,.063,224)
cylinder(0,0,1.632,9.717,.319,gloss,.086,224)
satin=solid('Satin lid','181b1f',.566,.351,.00061,63,.08)
cylinder(0,0,1.772,9.314,.309,satin,.137,224)
cylinder(0,0,-1.411,10.384,.413,sleeve,.107,224,9.665)
cylinder(0,0,-1.164,10.347,.075,gloss,.013,224,10.1)
cylinder(0,0,1.29,10.329,.087,base,.021,224,10.1)
for a in np.arange(0,m.tau,m.tau/10):
 radial(10.302,a,1.05,.09,.72,.34,gloss,.026)
engraving()
shell=mount('N1 · black cap')
cylinder(0,0,.202,7.519,2.723,nickel,.278,192)
cylinder(0,0,1.555,7.407,.055,bevel,.026,192)
cylinder(0,0,1.595,7.26,.043,nickel,.017,192)
cylinder(0,0,-.201,9.307,2.643,base,.122,192,7.501)
cylinder(0,0,1.463,9.406,.496,nickel,.048,192,7.794)
cylinder(0,0,1.701,9.31,.023,bevel,.008,192,9.248)
cylinder(0,0,1.684,8.971,.089,ceramic,.012,192,7.977)
cylinder(0,0,-1.283,9.454,.542,base,.13,192)
for i in range(4):cylinder(0,0,-1.296+i*.104,9.49,.069,coil,.026,192,9.315)
for i in range(36):
 a=i*m.tau/36
 if i%6 in [0,1]:
  radial(9.308,a,.093,.611,1.316,1.935,charcoal,.076)
  radial(9.53,a,.092,.412,1.,.93,gloss,.04)
  for sign in [-1,1]:radial(9.531,a,.092+sign*.482,.42,.851,.253,alloy,.021)
 else:
  radial(9.315,a,0,.425,1.496,2.153,carbon,.081)
  radial(9.527,a,0,.025,.936,1.788,sleeve,.007)
 if i%6==0:
  cylinder(*polar(8.46,a),1.727,.233,.059,gold,.02,32,.131)
  cylinder(*polar(8.46,a),1.734,.132,.01,gloss,.001,32)
core=mount('Power module')
cylinder(0,0,0,9.053,.387,ceramic,.073,224)
cylinder(0,0,.104,9.061,.085,gold,.006,224,8.85)
cylinder(0,0,.199,8.99,.016,gold,.006,224,8.84)
cylinder(0,0,-.202,8.98,.01,alloy,.002,224,8.879)
for i in range(92):
 a=m.tau*i/92
 if i%9 in [3,4]:continue
 x,y=polar(8.422+.084*(i%3),a)
 cylinder(x,y,.2,.069,.017,gold,.006,12,.04)
 cylinder(x,y,.197,.042,.008,base,.003,12)
 end=polar(6.7+.52*m.sin(23*a),a)
 bar([(x,y,.196),(*polar(7.665,a),.196),(*end,.196)],.011,gold,quality=0)
for i in range(18):
 a=-7+i*.143
 bar([(a,-3.626,.197),(a,-1.801,.197),(a+3.742,1.941,.197),(a+3.742,5.582,.197)],.016,alloy,quality=0)
def ic(x,y,w,h,z,metal=False):
 box(x,y,.259,w+.075,h+.08,.08,gold,.018)
 box(x,y,.295+z/2,w,h,z,charcoal if metal else carbon,.046)
 box(x,y,.29+z,w-.067,h-.08,.035,bevel if metal else charcoal,.014)
 cylinder(x-w*.346,y+h*.29,.317+z,.073,.015,nickel if metal else base,.004,20)
 for i in [-1,1]:
  for index in range(max(1,int(w/.304))):
   box(x-w*.5+.127+.304*index,y+i*h*.499,.265,.139,.227,.117,alloy,.017)
for u,v,w,h in [(-5.137,-2.87,2.507,3.761),(-1.645,-5.277,2.509,3.55),(1.344,-5.277,2.509,3.55),(5.07,-2.87,2.507,3.761)]:
 ic(u,v,w,h,.407,True)
ic(-.22,2.628,4.13,4.476,.584)
ic(-.15,-1.502,2.631,2.498,.479)
ic(-4.64,1.669,1.679,2.812,.635)
ic(4.58,1.611,1.615,2.961,.633)
def mlcc(x,y,w=.373,h=.653,d=.255):
 box(x,y,.227+d/2,w,h*.84,d,passive,.031)
 for s in [-1,1]:box(x,y+s*.4*h,.224+d/2,w+.021,h*.252,d+.027,alloy,.021)
for k in [-1,1]:
 for i in range(5):
  for j in range(2):mlcc(k*(2.38+.506*j),.785+i*.907,.303,.613)
 for i in range(4):
  for j in range(3):mlcc(k*(1.636+j*.51),-.401-.746*i,.261,.472,.213)
 for i in range(4):mlcc(k*6.228,.61+.936*i)
 for i in range(5):mlcc(k*(.554+.57*i),5.54,.287,.581,.41)
for sig in [-1,1]:
 for j in range(6):
  x=sig*(1.823+j*.201)
  bar([(x,.994,.199),(x,-2.838-.086*j,.199),(x+sig*.896,-3.734-.086*j,.199),(x+sig*.896,-5.21,.199)],.018,gold,'Deposited wiring',0)
  bar([(sig*(.15+j*.175),-.835,.201),(sig*(.15+j*.175),-3.27,.201),(sig*(1.14+j*.175),-4.26,.201)],.023,nickel,'Buried wiring',0)
 for j in range(4):
  bar([(sig*1.41,.118+.1*j,.193),(sig*(3.271-.1*j),.118+.1*j,.193),(sig*(3.61-.1*j),.462+.1*j,.193),(sig*(3.61-.1*j),3.87,.193)],.017,gold,'Copper tracks',0)
 for i in range(10):
  box(sig*1.31,-2.62+i*.239,.267,.303,.113,.124,alloy,.021)
  box(sig*2.066,.803+i*.39,.267,.246,.152,.119,alloy,.021)
 for k in range(7):
  u=sig*(.11+k*.168)
  cylinder(u,-2.948,.218,.033,.038,gold,.004,16,.017)
box(0,6.92,.457,4.26,1.18,.42,gloss,.157)
ring_rect(0,6.92,.692,4.363,1.27,.163,3.917,.776,.042,.103,bevel)
for i in range(18):box(-1.759+i*.203,6.88,.691,.086,.664,.11,gold,.017)
plate=mount('Electronics')
cylinder(0,0,0,8.26,.159,pad,.049,192)
def flex(y,t):
 u=smooth((t-.078)/.877)
 return (4.13+15.3*t,y*(1-.215*u)-1.45*m.sin(t*m.pi),.012+12.62*u)
verts=[];faces=[]
for j in range(76):
 for y in [-3.22,3.22]:verts.append(flex(y,j/75))
 if j: faces.append((2*j-2,2*j,2*j+1,2*j-1))
sheet=mesh('Flexible substrate',verts,faces,blue)
for p in sheet.data.polygons:p.use_smooth=True
skin=sheet.modifiers.new('Polymer','SOLIDIFY');skin.thickness=.059
for i in range(64):
 y=(i-31.5)*.096
 pts=[flex(y,j/60) for j in range(61)]
 start=[(-7.221,y*1.17,.086),(-5.117,y*1.17,.086),(-1.683,y,.086),(4,y,.086)]
 bar(start+[(x,y,z+.062) for x,y,z in pts],.0128,glint if i%4 else gold,'Flex traces',0)
 lead=[]
 for j in range(51):
  u=j/50;a=1.15*u
  rel=.293*m.sin(i*19+u*3.1)*u*u
  lead.append((19.43+6.55*u+1.15*m.sin(i*.14)*u**2,
       y*.785*(1+1.11*u*u)+rel,12.631+1.11*m.sin(1.55*m.pi*u)+rel*.6+.019*(i-31.5)*u))
 bar(lead,.0120,blue if i%5 else glint,'Electrode threads',1)
flexgroup=mount('Flexible electrode carrier')
cylinder(0,0,0,9.851,.638,base,.249,224)
cylinder(0,0,.259,9.622,.368,nickel,.132,224,8.84)
cylinder(0,0,.298,8.91,.123,cream,.022,224)
for i in range(3):
 a=m.tau*i/3+.5
 radial(7.841,a,.382,1.452,3.82,.059,ceramic,.022)
basegroup=mount('Backing')
cylinder(0,0,-.294,11.113,2.32,cream,.426,192,10.268)
cylinder(0,0,.854,11.093,.61,cream,.282,192)
cylinder(0,0,1.112,10.029,.601,cream,.297,192)
for a in [1,.99+m.tau/3,.99+2*m.tau/3]:
 x,y=polar(11.416,a)
 cylinder(x,y,.451,1.911,1.287,cream,.278,64,1.039)
cover=mount('Outer cap')
for item in cover.children: item.hide_render=True
def sun(lamp,position,power,f):
 key_transform(lamp,f,position,(-Vector(position)).to_track_quat('-Z','Y').to_euler())
 lamp.data.energy=power;lamp.data.keyframe_insert('energy',frame=f)
key=area((6,-12,32),(0,0,0),8780,33,8,(1,.926,.841))
area((-30,-9,15),(0,0,1),8100,11,57,(.70,.836,1))
area((38,-11,3),(0,0,0),6800,5.91,53,(1,.769,.512))
rim=area((-4,37,13),(0,0,0),19600,12.5,27,(.62,.801,1))
area((11,-18,-27),(0,0,0),6200,36,11,(.59,.71,1))
area((-12,12,41),(0,0,0),5950,17,31,(.957,1,.976))
bg=screen('Blue hour','0e131b',1.14)
nt=bg.node_tree
xyz=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
x,y,z=separate(nt,xyz)
v=calc(nt,'ADD',.44,calc(nt,'ADD',calc(nt,'MULTIPLY',.007,x),calc(nt,'MULTIPLY',.011,y)))
nt.links.new(ramp(nt,v,[(0,'04070d'),(.45,'0c1118'),(.68,'1d2e3d'),(.87,'354657'),(.93,'354656'),(1,'131e25')]),next(n for n in nt.nodes if n.type=='EMISSION').inputs['Color'])
back=box(0,0,-115,550,550,.057,bg,0)
back.visible_diffuse=back.visible_glossy=False
poses=[
 (424,6.15,-48,-12,-31,.022,1.8,.6,0),
 (433,11.67,-41,-6,-21,.023,.02,.7,.43),
 (440,41,-53,-5,1,.056,-5.28,.31,.83),
 (448,82,-60,-7,15,.152,-14.28,-1.87,3.42),
 (458,80.2,-57,-11,19,.161,-13.87,-1.63,3.91),
 (468,74.5,-52,-8,17,.149,-13.1,-.83,3.81),
 (475,31,-52,-4,3,.082,4.63,7.06,1.42),
 (480,6.44,-72,-8,-4,.367,8.37,4.2,.03),
 (485,4.22,-72,-7,-3,.382,12.62,1.95,.022)]
for f in range(422,488):
 width0,rx,ry,rz,ap,cx,cy,focus=pchip([(q[0],m.log(q[1]),*q[2:]) for q in poses],f)
 exp=smooth((f-430)/20)
 shrink=smooth((f-464)/16)
 c=1-exp
 for node,rest,dist,free in [(shell,5.64,12.31,49),(core,2.253,3.67,33),(plate,0,-5.13,0),(flexgroup,-.389,-11.46,-6),(basegroup,-1.09,-15.97,-14),(cover,6.24,19.51,74)]:
  spread=free*c+dist*exp
  height=spread+(rest-dist)*shrink
  key_transform(node,f,(0,0,height))
 end=smooth((f-469)/11)
 target=Euler(tuple(m.radians(k) for k in (rx,ry,rz))).to_matrix()@Vector((22.47,-.57,13.34))
 pos=Vector((cx,cy,.12)).lerp(target,end)
 view(f,pos,m.exp(width0),(rx,ry,rz),ap,-focus,0,94)
 u=(f-428)/56
 sun(key,(-26+51*u,-25,21),6700+(1-u)*2630,f)
 sun(rim,(36-59*u,26,21-27*u),13250,f)
