sc.view_settings.exposure=.16
cam_data.clip_end=5800
sc.render.motion_blur_shutter=.486
sc.cycles.max_bounces=5
sc.cycles.sample_clamp_indirect=2
world.inputs[1].default_value=.011
world.inputs[0].default_value=(.51,.64,1,1)
edge=solid('Si bevel','a8a9b9',.943,.216,.00022,32,.352)
inset=solid('Identification flat','62626d',.79,.297)
graphite=solid('Vacuum chuck','181b21',.743,.508,.008,13)
spacer=solid('Ceramic','424140',.314,.45,.0024,25)
plate=solid('Base metal','56586b',.773,.358,.002,24)
crystal=solid('300 mm polished wafer','3b474e',.565,.323,.00017,36,.122)
nt=crystal.node_tree
P=bsdf(crystal)
def add(a,b):return calc(nt,'ADD',a,b)
def mul(a,b):return calc(nt,'MULTIPLY',a,b)
def sub(a,b):return calc(nt,'SUBTRACT',a,b)
def frac(a):return calc(nt,'FRACT',a,0)
def absval(a):return calc(nt,'ABSOLUTE',a,0)
def distance(a):return absval(sub(a,.5))
def box2(x,y,xc,yc,w,h):
    return mul(calc(nt,'LESS_THAN',absval(sub(x,xc)),w/2),calc(nt,'LESS_THAN',absval(sub(y,yc)),h/2))
T=nt.nodes.new('ShaderNodeTexCoord')
x,y,z=separate(nt,T.outputs['Object'])
f=add(mul(x,1/10.7),.5)
g=add(mul(y,1/11.78),.5)
u,v=frac(f),frac(g)
border=box2(u,v,.5,.5,.989,.988)
chip=box2(u,v,.5,.5,.925,.924)
inner=box2(u,v,.478,.564,.819,.58)
banks=box2(u,v,.545,.161,.756,.164)
hubs=box2(u,v,.672,.615,.357,.412)
blocks=box2(frac(mul(u,5)),frac(mul(v,7)),.5,.5,.925,.921)
lanes=box2(frac(mul(u,16.)),frac(mul(v,8)),.5,.5,.87,.918)
bits=box2(frac(mul(u,25.)),frac(mul(v,47.)),.5,.5,.84,.784)
main=add(.13,mul(.81,border))
contrast=mul(main,add(.906,mul(-.721,chip)))
contrast=add(contrast,add(mul(banks,mul(.548,lanes)),mul(inner,mul(.637,blocks))))
contrast=add(contrast,mul(.242,mul(hubs,bits)))
seed=add(mul(calc(nt,'FLOOR',f,0),49.2),mul(calc(nt,'FLOOR',g,0),13.0976))
rng=frac(mul(calc(nt,'SINE',seed,0),1488))
contrast=mul(contrast,add(.8,mul(.26,rng)))
ribbon=nt.nodes.new('ShaderNodeValue')
optical=add(add(mul(x,.00281),mul(y,.00121)),ribbon.outputs[0])
tilt=add(add(mul(x,-.00184),mul(y,.003301)),add(.821,mul(-.527,ribbon.outputs[0])))
interference=add(optical,add(mul(.043,calc(nt,'SINE',mul(y,.029),0)),mul(.018,contrast)))
spectrum=ramp(nt,interference,[(0,'282842'),(.098,'3b3b58'),(.201,'733f5e'),(.271,'875d63'),(.354,'c69264'),(.415,'d6c18b'),(.51,'739e94'),(.61,'386884'),(.747,'29466d'),(.823,'655276'),(.927,'b97e74'),(1,'473459')])
bounce=ramp(nt,tilt,[(0,'191c30'),(.31,'442446'),(.44,'876751'),(.51,'8e9e84'),(.55,'6e8cac'),(.598,'283655'),(.701,'16152a'),(1,'1b2644')])
hue=mix(nt,spectrum,bounce,.49,'ADD')
hue=mix(nt,hue,contrast,.943,'MULTIPLY')
hue=mix(nt,hue,(.14,.174,.219,1),mul(.78,sub(1,border)))
nt.links.new(hue,P.inputs['Base Color'])
nt.links.new(add(.16,mul(.19,contrast)),P.inputs['Roughness'])
nt.links.new(bump(nt,contrast,.0019,.32),P.inputs['Normal'])
nt.links.new(hue,P.inputs['Emission Color'])
P.inputs['Emission Strength'].default_value=.363
cylinder(0,0,-.65,150,1.1,edge,.217,512)
cylinder(0,0,-.079,149.21,.044,inset,.007,512)
cylinder(0,0,-.04,148.71,.081,crystal,.017,512)
cylinder(0,0,-.011,149.52,.076,edge,.012,512,149.376)
cylinder(0,0,-2.21,138,1.98,spacer,.462,344)
cylinder(0,0,-8.77,141,11.18,graphite,.678,344)
for r in [94,137,141,142]:
    cylinder(0,0,-13.881,r,.031,plate,.007,300,r-.416)
for i in range(3):
    a=m.tau/3*i+.02
    x=148*m.sin(a);y=148*m.cos(a)
    cylinder(x,y,-1.43,3.07,1.368,graphite,.173,49)
    cylinder(x,y,-3.94,4.27,3.606,plate,.371,53)
dark=screen('Stage','020204',.11)
box(0,0,-73,2300,1400,.42,dark)
clamp=solid('Alumina','adb4ba',.649,.36,.0071,3.56)
for a in [-.795,.795,2.346,-2.346]:
    for sg in [-1,1]:
        x,y=157*m.cos(a+sg*.117),157*m.sin(a+sg*.117)
        cylinder(x,y,-3.433,8.996,6.92,plate,.678,96)
        cylinder(x,y,.759,6.421,1.58,graphite,.472,60)
        cylinder(x,y,1.834,2.471,.635,edge,.206,36,.973)
        cylinder(x,y,1.86,1.09,.63,graphite,.102,6)
    o=box(219*m.cos(a),219*m.sin(a),-7.96,125,64,9.71,graphite,3.24)
    o.rotation_euler.z=a
    o=box(227*m.cos(a),227*m.sin(a),-.364,102,42,8.13,plate,2.82)
    o.rotation_euler.z=a
    for j in [-1,1]:
        x=229*m.cos(a)-14*m.sin(a)*j
        y=229*m.sin(a)+14*m.cos(a)*j
        o=box(x,y,4.572,98.22,4.81,2.83,clamp,1.22)
        o.rotation_euler.z=a
        for k in [-41,41]:
            cylinder(x+k*m.cos(a),y+k*m.sin(a),6.914,2.421,2.481,plate,.261,48,.941)
keep_group(body)
area((-146,83,194),(0,0,0),347000,74,262,(1,.931,.792))
area((176,-57,141),(0,0,0),206400,25,341,(.49,.784,1))
area((-1,-189,101),(0,0,0),226100,161,70,(.873,.924,1))
key=area((61,14,264),(0,0,0),113900,56,331,(.839,.889,1))
for f in range(1445,1476):
    t=(f-1451)/16
    view(f,(0,0,0),789-220*(1-(1-t)**2),(-13+11*t,6-8*t,-21+20*t),.011,1,0,82)
    loc=(-225*t+165,73-92*t,243)
    key_transform(key,f,loc,(-Vector(loc)).to_track_quat('-Z','Y').to_euler())
    ribbon.outputs[0].default_value=.652-t*.428
    ribbon.outputs[0].keyframe_insert('default_value',frame=f)
