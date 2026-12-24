world.inputs[0].default_value=(.757,.871,1,1)
world.inputs[1].default_value=.14
sc.view_settings.exposure=.093
sc.cycles.max_bounces=9
sc.cycles.transmission_bounces=7
sc.cycles.glossy_bounces=5
silver=solid('Champagne shell','bdac9c',.71,.414,.0029,147,.211)
cap=solid('Cap','dbd2c8',.715,.389,.002,90,.19)
edge=solid('Polished edge','e6ded0',.95,.193,.0007,89,.16)
grey=solid('Graphite','3b3737',.291,.345,.0017,43)
gasket=solid('Seals','1e2023',.14,.46,.001,80)
black=solid('Inlets','080708',0,.84)
conductors=solid('Flex','d5b892',.88,.21,.00082,136)
sheath=glass('e3e0d9',.115,1.425)
gel=glass('c8c4bf',.254,1.411)
red=solid('Ear indicator','902520',.21,.24,.004,30,.44)
cathode=solid('Speaker','afa79e',.865,.257,.002,82)
gold=solid('Charging pads','ffb04f',.925,.197,.0032,74)
def point(t,w=0,h=0):
    a=1.66+.167*t+.00083*t*t
    r=12.24-.28*t+.043*t*t
    center=Vector((r*m.cos(a)-1.94,r*m.sin(a),.23*m.sin(t*.35)))
    wdir=Vector((m.cos(a-.119),m.sin(a-.119),0))
    return center+wdir*w+Vector((0,0,h))
shape=[
    (-.13,.21,.21),(.02,1.122,1.11),(.28,1.42,1.31),
    (1.1,2.44,1.905),(2.4,3.6,2.625),(4.21,4.25,3.184),
    (6.4,4.269,3.365),(8.158,3.93,3.337),(9.35,3.204,3.011),
    (10.06,2.61,2.282),(10.43,1.646,1.589),(10.61,.797,.786),(10.68,.024,.037)]
def shellpos(t,a,e=0,profile=None):
    w,h=pchip(shape,t) if profile is None else profile
    def arch(q):return m.copysign(abs(q)**.857,q)
    return point(t,(w+e)*arch(m.cos(a)),(h+e)*arch(m.sin(a)))
def shell():
    vs=[];faces=[];mats=[]
    N=120
    for j,t in enumerate(np.linspace(-.13,10.68,226)):
        w,h=pchip(shape,t)
        for k in range(N):
            a=m.tau*k/N
            step=0 if k not in (11,12,48,49) else -.048
            ind=1 if 12<=k<48 else 0
            if k in (11,48):ind=2
            if t>8.69:ind=3
            if t<.25:ind=2
            if 1.13<t<1.22 or 8.62<t<8.69:ind=2;step=-.015
            vs.append(tuple(shellpos(t,a,step,(w,h))))
            if not j:continue
            q=N*j
            l=(k+1)%N
            faces.append((q-N+k,q+k,q+l,q-N+l));mats.append(ind)
    o=mesh('Receiver in canal',vs,faces,silver)
    for v in [cap,gasket,grey]:o.data.materials.append(v)
    for i,p in enumerate(o.data.polygons):
        p.use_smooth=True;p.material_index=mats[i]
    return o
shell()
for a in [m.tau*.103,m.tau*.397]:
    bar([tuple(shellpos(t,a)) for t in np.linspace(1.31,8.55,93)],.0361,edge,'Trim',2)
for t,rad,h in [(1.7,.41,.045),(7.7,.421,.041)]:
    x,y,z=shellpos(t,m.pi/2)
    cylinder(x,y,z+.027,rad+.152,h+.05,grey,.026,60)
    cylinder(x,y,z+.084,rad,.048,black,.014,60)
    for i in range(-3,4):
        yy=i*.1;d=m.sqrt(rad**2-yy**2)
        bar([(x-d,y+yy,z+.112),(x+d,y+yy,z+.112)],.012,silver,quality=2)
for t in [4.55,5.88]:
    p=shellpos(t,m.pi/2)
    ax=(point(t+.1)-point(t-.1)).normalized()
    angle=m.atan2(ax.y,ax.x)
    under=box(*p,3.23,2.286,.483,grey,.196)
    under.rotation_euler.z=angle
    p.z+=.22
    o=box(*p,3.12,2.08,.521,silver,.223)
    o.rotation_euler.z=angle
    for a in [0,1] if t<5 else [0]:
        dash=box(p.x,p.y,p.z+.261,.91,.11,.04,grey,.014)
        dash.rotation_euler.z=angle+a*m.pi/2
for t in [9,9.47]:
    x,y,z=shellpos(t,m.pi/2)
    cylinder(x,y,z+.022,.47,.112,gasket,.038,52)
    cylinder(x,y,z+.079,.358,.061,gold,.016,52)
def cable(t):
    a=1.735-2.87*t
    d=12.583-.411*m.sin(1.2*m.pi*t)
    return Vector((-1.58+d*m.cos(a)+2.73*t*t,d*m.sin(a),-.68*t+.44*m.sin(t*m.pi)))
cord=[]
for i,u in enumerate(np.linspace(0,1,117)):
    p=cable(u)
    cord.append(tuple(p))
bar(cord,.523,sheath,'Insulation',5)
for k in (-1,1):
    copper=[]
    for u in np.linspace(0,1,236):
        d=.17*k*m.cos(u*36)
        a=1.735-u*2.87
        copper.append(tuple(cable(u)+Vector((m.cos(a)*d,m.sin(a)*d,.17*k*m.sin(u*36)))))
    bar(copper,.088,conductors if k==1 else cathode,'Twisted pair',3)
def turn(o,pt,v):
    o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
    o.location=pt
for radius,length,v0,ma in [(1.077,1.946,.024,grey),(.85,1.73,.041,edge),(.762,.63,.073,red)]:
    a=cable(v0);v=(cable(v0+.02)-a).normalized()
    turn(cylinder(0,0,0,radius,length,ma,.121,84),a,v)
v=(cable(1)-cable(.981)).normalized()
base=cable(1)
def piece(r,h,d,ma,bevel):
    o=cylinder(0,0,0,r,h,ma,bevel,96)
    turn(o,base+v*d,v)
for r,h,d,ma,bevel in [
    (.83,1.75,-.342,red,.17),(1.24,1.38,.163,gasket,.17),(1.64,5.93,3.61,cathode,.48),
    (1.641,.35,1.32,edge,.071),(1.63,.164,5.79,grey,.031),
    (1.427,1.94,6.26,gasket,.157),(1.07,3.39,8.42,grey,.086),(.678,1.33,9.986,cap,.065),
    (.49,.09,10.711,black,.02)]:
    piece(r,h,d,ma,bevel)
for j in [0.,-1.65]:
    o=revolve('Silicone dome',0,0,[(3.839,6.66),(3.909,6.661),(3.971,6.86),(3.83,7.67),(3.46,8.516),(2.893,9.308),(2.126,9.83),(1.631,10.06),(1.11,10.067),(1.001,9.75),(1.72,9.011),(2.871,8.22),(3.531,7.456)],gel,144)
    turn(o,base+v*j,v)
keep_group(body)
paper=solid('Pigment paper','812b2b',0,.85,.029,13)
nt=paper.node_tree
co=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
grain=noise(nt,co,6.7,6)
pigment=ramp(nt,grain,[(0,'43151d'),(.43,'622327'),(.72,'6b2a2f'),(1,'73403a')])
nt.links.new(pigment,bsdf(paper).inputs['Base Color'])
box(0,0,-4.3,152,126,.7,paper)
area((-21,25,25),(0,0,0),25125,18,6,(1,.839,.732))
area((26,-17,19),(0,0,0),14240,2.4,34,(.67,.774,1))
area((-34,-19,16),(0,0,0),5300,4,38,(1,.69,.546))
key=area((1,39,19),(0,0,0),15500,27,5.22,(1,.908,.763))
for f in range(1161,1189):
    t=(f-1166)/17
    view(f,(-1.83,-1.934,.7),76.3-4.47*t,(-.5,.31,-20+18*t),.061,-.84,0,115)
    loc=(41-83*t,36,26)
    key_transform(key,f,loc,(-Vector(loc)).to_track_quat('-Z','Y').to_euler())
