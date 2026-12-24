key,rim,card,edge=studio_set('cinema')
sc.cycles.max_bounces=10
sc.cycles.transmission_bounces=8
sc.cycles.glossy_bounces=4
sc.render.motion_blur_shutter=.44
sc.view_settings.exposure=-.21
bath=solid('Black ceramic','203338',.31,.31,.006,40,.09)
silicon=solid('Silicon','1d2835',.57,.24,.00075,114,.27)
film=solid('Etched film','263948',.37,.34,.00077,87)
contact=solid('Gold electrodes','f6c167',.968,.183,.00075,72,.16)
coat=solid('Platinum','c3cdd2',.89,.21,.00044,150)
silver=solid('Nickel','63707e',.79,.32,.00056,77)
paint=solid('White polymer','e5ebeb',.14,.54,.0015,120)
clear=glass('e4fbff',.041,1.429)
top=glass('f7feff',.025,1.45)
blue=solid('Indicator','0286af',.15,.21,.00051,141,.83)
red=solid('Reagent','be1d2a',.04,.18,.00053,152,.77)
droplet=glass('bcdce5',.04,1.329)
matrix=solid('Reader','26343c',.21,.38,.012,6)
box(0,0,-2.7,87,73,.78,matrix,.21)
box(0,0,-1.65,23,17,1.18,bath,.47)
box(0,0,-.796,20,14,.536,paint,.16)
box(0,0,-.324,17.84,11.77,.42,silicon,.067)
ring_rect(0,0,-.102,17.83,11.76,.31,17.5,11.47,.21,.024,contact)
ring_rect(0,0,-.102,16.31,10.72,.53,16.26,10.67,.51,.024,silver)
box(0,0,-.059,16.19,10.47,.095,film,.044)
for sign in [-1,1]:
    for j in range(34):
        x=(j-16.5)*.47
        o=box(x,sign*6.5,-.35,.24,1.94,.13,contact,.018)
        box(x,sign*5.6,-.085,.26,.34,.065,contact,.029)
        box(x,sign*7.53,-1.037,.24,1.04,.065,coat,.017)
        bar([(x,sign*y,z) for y,z in [(5.6,-.06),(5.72,.012),(5.8,.009),(6.07,-.27),(6.23,-.293)]],.017,contact)
        if j in (0,33):continue
        a=1 if x>0 else -1
        bar([(x,5.22*sign,-.001),(x,5.01*sign,-.001),(x*.94,4.49*sign,-.001),(x*.94,4.12*sign,-.001)],.014,contact)
        box(x*.94,sign*4.075,0,.118,.211,.021,coat,.007)
        for c in [-1,1]:
            box(x*.94+c*.04,sign*4.079,.01,.041,.167,.012,contact,.003)
    for j in range(19):
        a=(j-9)*.46
        box(sign*9.1,a,-.35,1.84,.245,.134,contact,.018)
        box(sign*8.45,a,-.08,.32,.29,.082,contact,.02)
        cylinder(sign*7.66,a,.012,.014,.03,coat,0,16)
for sign in [-1,1]:
    for x in [-1,1]:
        for j in range(11):
            y=(.4+j*.303)*sign
            for k in range(5):
                a=4.02+k*.34
                cylinder(a*x,y,.004,.099,.018,contact,.004,20,.068)
                cylinder(a*x,y,.007,.055,.019,silver,.004,20)
    for j in (range(4) if sign>0 else ()):
        a=2.36+j*.193
        cylinder(0,0,.011,abs(a),.025,contact if j==3 else silver,.0035,160,abs(a)-.035)
    for j in range(15):
        a=(j+.5)*m.pi/15
        r=2.36
        bar([(sign*(r+q)*m.sin(a),sign*(r+q)*m.cos(a),.024) for q in [0,.579]],.014,contact)
for j in range(3):
    cylinder(0,0,.066,[2.13,1.86,1.72][j],.131,[coat,contact,silver][j],.013,160,[1.98,1.81,1.68][j])
cylinder(0,0,.022,1.666,.068,silicon,.011,160)
for j in range(32):
    r=1.544;a=j*m.tau/32
    cylinder(r*m.sin(a),r*m.cos(a),.095,.058,.047,contact,.005,24)
for sg,liquid in ((1,blue),(-1,red)):
    for sign in (-1,1):
        x,y=sg*6.71,sign*2.61
        cylinder(x,y,.28,.887,.55,clear,.04,112,.612)
        cylinder(x,y,.084,.594,.19,liquid,.035,104)
        cylinder(x,y,.063,.993,.031,silver,.008,120,.833)
        ring=[(x,sign*2.04),(x,sign*1.38),(sg*6.49,sign*.61),(sg*6.19,sign*.25),(sg*5.83,0)]
        bar([(*co,.127) for co in ring],.069,liquid)
    line=[(5.83,0)]
    for i in range(8):
        x=5.83-.359*i;d=1 if i%2==0 else -1
        y=2.94*d
        if i==7:y=.64*d
        for t in np.linspace(0,m.pi,25):
            line.append((x-.1795*(1-m.cos(t)),y+.18*d*m.sin(t)))
    line+=[(2.958,0),(2.66,0),(2.16,0),(1.72,0)]
    bar([(x*sg,y*sg,.092) for x,y in line],.103,silver)
    bar([(x*sg,y*sg,.109) for x,y in line],.09,coat)
    bar([(x*sg,y*sg,.156) for x,y in line],.076,liquid)
    for j in range(17):
        x=sg*(.078+.068*j)
        ball('Sensor bead',(x,m.sin(j*1.4)*.018,.057),(.026,.031,.019),liquid,16,8)
glaze=tiled_surface('Microscope cover',[frame_rect(0,0,16.21,10.52,.27)]+[arc(x,y,.926,0,357,119) for x in (-6.71,6.71) for y in (-2.61,2.61)],.137,top,.012)
glaze.location.z=.337
for j in range(36):
    y=.141*(j-17.5)
    for sign in [-1,1]:
        box(sign*7.487,y,.038,.162 if j%5 else .37,.018,.018,coat,.004)
for i in [-1,1]:
    for j in [-1,1]:
        for a in [0,m.pi/2]:
            o=box(7.427*i,4.26*j,.043,.77,.053,.031,contact,.007)
            o.rotation_euler.z=a
for liquid,tint in [(blue,'0bbabf'),(red,'fe3726')]:
    bsdf(liquid).inputs['Emission Color'].default_value=rgba(tint)
    bsdf(liquid).inputs['Emission Strength'].default_value=.188
ring_rect(0,0,.202,16.22,10.5,.21,16.02,10.3,.14,.17,clear)
for sg in [-1,1]:
    for j in range(12):
        y=sg*(8.51+(j//2)*.53)
        x=(-1 if j%2 else 1)*(11.8+(j//2)*.57)
        bar([(x+u*sg,y+v*sg,-2.289) for u,v in [(-2,9),(-2,0),(0,-2),(0,-31)]],.083,coat if j%3 else contact)
keep_group(body)
rim.data.energy=8300
card.data.energy=2940
key.data.size=21;key.data.size_y=1.27;key.data.energy=3170
area((-16,14,14),(0,0,0),6700,8,.41,(.51,.87,1))
for f in range(786,827):
    field,ax,ay,az,depth,stop,x,y=pchip([
        (786,4,-56,-14,2,.14,.047,-6,-1.43),
        (792,5.15,-34,-6,-4,.15,.06,-4.75,.67),
        (797,8.63,-31,-6,-15,.14,.078,-2.99,.23),
        (804,17.61,-23,2,-21,.12,.059,-.12,.05),
        (812,25.72,-12,4,-24,.19,.065,0,0),
        (817,29.95,-10,5,-26,.18,.068,0,0),
        (826,31.28,-6,10,-36,.18,.065,0,0)
    ],f)
    R=Euler(tuple(m.radians(v) for v in (ax,ay,az))).to_matrix()
    target=R @ Vector((x,y,depth))
    view(f,target,field,(ax,ay,az),stop,0,0,89)
    loc=(m.sin(.105*(f-792))*27,27,33)
    key_transform(key,f,loc,(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler())
