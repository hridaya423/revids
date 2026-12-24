sc.cycles.max_bounces=13
sc.cycles.glossy_bounces=6
sc.cycles.transmission_bounces=9
sc.cycles.sample_clamp_indirect=32
sc.cycles.sample_clamp_direct=210
sc.render.motion_blur_shutter=.37
sc.view_settings.exposure=-.27
world.inputs[0].default_value=(.44,.566,.772,1)
world.inputs[1].default_value=.037
epoxy=glass('ff9f89',.081,1.509)
nt=epoxy.node_tree
mist=nt.nodes.new('ShaderNodeVolumeScatter')
mist.inputs['Color'].default_value=(1,.145,.041,1)
mist.inputs['Density'].default_value=.089
mist.inputs['Anisotropy'].default_value=.17
nt.links.new(mist.outputs[0],nt.nodes['Material Output'].inputs['Volume'])
sc.cycles.volume_bounces=1
nickel=solid('Reflector','d8dee3',.911,.24,.0011,124)
steel=solid('Lead frame','8e94a1',.932,.254,.00074,56)
tin=solid('Solder','b2bcc6',.868,.337,.008,19)
gold=solid('Bond wire','f9bf67',.943,.194,.00012,63)
substrate=solid('PCB','111e20',.08,.31,.006,13,.27)
traces=solid('Coated traces','213433',.24,.283,.003,24,.22)
cream=solid('Legend','cecfb9',0,.411,.005,30)
black=solid('Mould compound','141a1d',0,.553,.0042,49,.14)
sensor=solid('GaAs','e12110',.23,.312,.0027,62,.34)
chip=screen('Active junction','ff2c0b',.001)
box(0,0,-.85,70,56,1.61,substrate,.12)
for i in range(-7,8):
    x=4.01+i*.54
    bar([(x,-11,-.044),(x,-6,-.044),(x+5,1.3+i*.573,-.044),(x+5,11,-.044)],.082,traces)
for s in [-1,1]:
    x=s*1.27
    cylinder(x,0,.05,.824,.113,tin,.016,60,.31)
    revolve('Joint',x,0,[(.27,.103),(.742,.102),(.851,.025),(.79,.18),(.496,.383),(.301,.551)],tin,58)
    box(x,0,2.146,.456,.435,4.12,steel,.019)
    box(x,.013,4.011,.741,.61,1.94,nickel,.044)
    for y in [-2.48,2.48]:
        cylinder(3.658*s,y,.022,.33,.063,gold,.027,72,.18)
        cylinder(3.658*s,y,.024,.17,.054,black,.009,68)
cylinder(0,0,.017,3.242,.035,cream,.008,160,3.171)
revolve('Reflector cup',-.537,0,[(.013,4.18),(.763,4.18),(.838,4.231),(1.,4.865),(.97,4.97),(.917,4.986),(.418,4.49),(.011,4.49)],nickel,140)
box(-.621,0,4.233,1.34,.61,.48,steel,.031)
box(-.537,0,4.515,.443,.443,.066,sensor,.013)
box(-.537,0,4.556,.352,.352,.025,chip,.002)
box(-.524,0,4.582,.09,.088,.016,gold,.002)
ball('Ball bond',(-.537,0,4.585),(.047,.041,.032),gold,36,24)
bar([(-.54+1.76*t,.11*m.sin(t*m.pi),4.58+.52*t+.738*m.sin(t*m.pi)**.69) for t in np.linspace(0,1,61)],.0174,gold,'Bond',4)
box(1.241,0,5.024,.58,.47,.162,nickel,.025)
profile=[(.001,1.346),(2.67,1.349),(2.786,1.39),(2.836,1.544),(2.836,2.116),(2.797,2.23),(2.574,2.251),(2.523,2.281),(2.496,2.363),(2.495,6.20)]
profile.extend((2.495*m.cos(t),6.20+2.46*m.sin(t)) for t in np.linspace(.006,m.pi/2-.0001,52))
revolve('Lens',0,0,profile,epoxy,246)
for s in [-1,1]:
    for j in range(4):
        x=s*(4.92+j*.73)
        y=3.58+j*1.998
        box(x,y,.554,1.64,.79,.93,black,.058)
        for sign in [-1,1]:
            box(x+.711*sign,y,.558,.38,.837,.967,tin,.043)
    if s<0:
        cylinder(-9.871,4.32,3.51,1.71,7.,black,.05,90)
        cylinder(-9.871,4.32,7.04,1.6,.131,nickel,.018,90)
    else:
        box(10.51,1.83,1.65,5.95,5.11,3.31,black,.15)
        for j in range(8):
            box(8.04,.251+j*.45,.281,3.55,.23,.533,nickel,.088)
    box(s*7.41,10.01,2.381,8.08,2.42,4.77,black,.16)
    for j in range(4):
        box(s*(5.21+1.322*j),10.01,5.21,.53,.54,5.5,gold,.058)
    for j in range(7):
        box(s*(3.09+.842*j),-6.21,.246,.463,2.57,.49,tin,.04)
    box(s*5.62,-7.75,.671,6.12,3.19,1.227,black,.101)
area((-8,12,10),(0,0,4),1190,2.01,14.6,(.97,.739,.5))
area((10,4.5,11),(0,0,5.3),1349,1,12,(.59,.843,1))
area((-7,-4,12),(0,0,6),184,.85,6.65,(.71,.804,1))
area((2,-9,1),(0,0,3.4),134,.791,4,(1,.222,.063))
def diode(name,position,radius,tint):
    d=b.data.lights.new(name,'POINT');d.shadow_soft_size=radius;d.color=rgb(tint)
    o=b.data.objects.new(name,d);o.location=position;sc.collection.objects.link(o)
    o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
    return d
source=diode('Internal glow',(-.536,0,4.786),.108,'ff1b04')
spill=diode('Red spill',(-.337,-2.844,3.496),.945,'ff2407')
halo=diode('Scatter',(-.36,-.78,5.207),.682,'ff3213')
emission=chip.node_tree.nodes.get('Emission').inputs['Strength']
for f in range(840,874):
    x,d,z,depth,F,drive=pchip([
        (840,-11,31,11,6,.022,0),(846,-8.31,29.7,11.75,4.94,.024,0),
        (852,-4.87,27.15,12.3,3.39,.028,.0001),(853,-4.23,26.6,12.52,3.42,.028,1.28),
        (855,-3.16,25.9,12.62,3.44,.027,.916),(859,-.79,24.79,12.91,3.49,.026,1),
        (868,4.173,22.1,13.156,3.485,.026,1.117),(873,7.9,19,13.43,3.43,.028,1.165)
    ],f)
    camera(f,(x*1.68,-(d+18.72),z*1.53),(-.25,0,3.61),76,F,(-.54,-1.68,depth+1.498),-3.57+.244*(f-845))
    for light,p in [(source,280),(spill,68),(halo,64)]:
        light.energy=drive*p;light.keyframe_insert('energy',frame=f)
    emission.default_value=.164+881*drive
    emission.keyframe_insert('default_value',frame=f)
