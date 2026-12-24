def motion(keys,f):
    xx,yy,zz,width,rx,ry,rz,focus,stop,shift=pchip([(k[0],*k[1:4],m.log(k[4]),*k[5:]) for k in keys],f)
    xyz=Euler(tuple(m.radians(k) for k in (rx,ry,rz))).to_matrix()@Vector((xx,yy,zz))
    xyz.x+=shift
    field=m.exp(width)
    if take=='stamp':
        u=max(0,min(1,(f-1501)/13))
        u=u*u*u*(10+u*(-15+u*6))
        field=m.exp(width*(1-u)+m.log(960)*u)
        xyz.x+=field*84/1920*u
        xyz.y-=field*68/1920*u
        rx*=1-u;ry*=1-u;rz*=1-u
        stop*=1+u
    view(f,xyz,field,(rx,ry,rz),stop,focus)

def follow_lamp(lamp,f,loc,energy):
    key_transform(lamp,f,loc,(-Vector(loc)).to_track_quat('-Z','Y').to_euler())
    lamp.data.energy=energy;lamp.data.keyframe_insert('energy',frame=f)

if take=='tweezers':
    from rig import jaws,stage
    stage(body)
    pair=jaws(package)
    area((14,-41,46),(0,0,4),4320,38,5,(.36,.72,1))
    area((-33,38,24),(0,0,0),8920,6,49,(.61,.86,1))
    area((33,42,-12),(3,0,0),54600,28,21,(.63,.81,1))
    box_a=area((2,-70,18),(0,0,0),82000,72,10,(.67,.85,1))
    soft_right=area((61,-48,48),(0,0,8),10800,20,32,(.668,.902,1))
    fill=area((-22,-44,46),(0,0,0),5200,33,30,(.98,.95,.825))
    sc.view_settings.exposure=.83
    soft_left=area((-64,-6,23),(0,0,8),14700,26,46,(.72,.92,1))
    warm_edge=area((11,39,-18),(0,0,2),35200,54,5,(1,.7,.39))
    keys=[(90,7,.2,3,65,-75,193,19,.15,.014,-7),
          (104,5.1,.25,3,57,-45,210,14,-1.1,.0094,-6.4),
          (116,5.2,1.1,3,54.5,-39,204,13,-.52,.0107,-6.64),
          (127,3.45,1.4,2.86,50,-32,198,11,0,.0135,-6.5),
          (134,2.1,1.1,2.83,45,-27,195,9,0,.014,-5.4),
          (139,1.1,.65,2.8,39,-22,187,8,0,.016,-3.4),
          (142,0,0,2.85,27,-18,182,6,0,.019,-.21),
          (148,0,0,3.05,9,-12,178,2,.07,.026,0)]
    for f in range(90,153):
        lift,ox,oy,pitch,yaw,roll=pchip([(89,24,5,1,6,3,12),(104,27.4,2.5,.91,-5,1.1,-4),(119,11.56,.63,.29,-2,.7,-.6),(128,1.6,.14,.12,.2,-.29,.63),(132,.093,0,.008,0,0,.04),(134,0,0,0,0,0,0)],f)
        key_transform(package,f,(ox,oy,-lift),[m.radians(a) for a in (pitch,yaw,roll)])
        for jaw,sign in pair:
            release,travel=pchip([(133,0,0),(136,1.03,.56),(139,1.62,4),(143,2.18,18),(152,2.44,48)],f)
            key_transform(jaw,f,(travel,release*sign,-travel*.44))
        k=pchip([(t,x,y,z,m.log(w),a,c,d,e,r,g) for t,x,y,z,w,a,c,d,e,r,g in keys],f)
        x,y,z,w,rx,ry,rz,focus,stop,shift=k
        xyz=Euler(tuple(m.radians(q) for q in (rx,ry,rz))).to_matrix()@Vector((x+ox,y+oy,-z-lift))
        xyz.x+=shift
        a,h,energy=pchip([(91,-65,53,67000),(104,-38,36,35800),(115,-6,10,19800),(127,36,3,16600),(134,56,5,12900),(145,65,40,11500)],f)
        follow_lamp(box_a,f,(a,-57,h),energy)
        view(f,xyz,m.exp(w),(rx,ry,rz),stop,focus)
        follow_lamp(card,f,(62-(f-95)*2.24,-5+lift,53),5900)
        follow_lamp(key,f,(-54+(f-96)*.76,28,21+lift),16700)
elif take in ('board','last','stamp'):
    if take=='board':
        keys=[
            (423,-15,12,1,16,-51,16,18,.56,.024,.3),
            (432,-9,8,1.2,22,-48,18,13,-.04,.031,-.1),
            (438,-4,3,1.08,48,-59,15,18,-.47,.067,-3.25),
            (449,0,0,1.27,105,-42,6,14,.14,.086,-20.36),
            (460,0,0,.98,106,-26,-25,3,.12,.119,-21.48),
            (469,0,0,1.04,104,-14,-40,-6,.06,.098,-16.93),
            (475,0,1.56,1,81,-13,-48,-15,.44,.082,-4.9),
            (480,2.72,4.82,1,29,-19,-52,-23,.18,.06,-.64),
            (486,4,5.1,1,10,-26,-58,-34,.09,.036,-.07)]
        start=423;stop=488
    else:
        keys=[
            (1476,17,17,.81,3.25,0,0,0,.07,.039,0),
            (1484,17,17,.81,9.83,0,-1,0,0,.038,0),
            (1487,14.56,14.56,.81,25.57,-4,-7,4,0,.056,0),
            (1493,.4,.4,.81,89,-18,-22,-6,.21,.111,0),
            (1499,0,0,.9,103,-21,-16,-10,0,.135,0),
            (1508,0,0,.98,95,-5,-5,-2,.12,.184,0),
            (1514,0,0,.88,92,0,0,0,0,.195,0)]
        start=1476;stop=1517
    sc.cycles.sample_clamp_direct=45
    sc.view_settings.exposure=.16
    if take in ('last','stamp'):
        world.inputs[1].default_value=.101
    rim2=area((26,-32,1),(0,0,0),12600,46,3.5,(.84,.921,1))
    key2=area((-31,24,42),(0,0,0),2800,9,37,(.68,.85,1))
    if take=='board':
        edge.data.energy=11600
        edge.data.color=(.59,.81,1)
        sc.view_settings.exposure=.04
        rim.data.color=(.38,.69,1)
    for f in range(start,stop):
        motion(keys,f)
        t=f if take=='board' else 432+(f-1483)*1.65
        x,y,z,energy=pchip([(423,-41,-32,11,24000),(434,-15,-34,19,26900),(447,27,-19,31,12300),(463,42,6,39,18200),(477,18,27,63,18800),(491,-30,16,31,16800)],t)
        follow_lamp(card,f,(x,y,z),energy*.80)
        follow_lamp(key,f,(-29-(t-458)*.41,38,12+(t-430)*.34),14600)
        follow_lamp(rim,f,(53,-22+(t-436)*.96,6),17500)
        follow_lamp(rim2,f,(36,-55+(t-436)*1.31,4),13200)
        if take=='board':
            energy,angle,color=pchip([(424,11000,7,.65),(434,8400,3,.62),(444,3300,8,.71),(452,13700,15,.82),(464,16900,24,.93),(478,8100,8,.62),(491,7200,12,.71)],f)
            follow_lamp(key,f,(-32-(t-458)*.57,48,angle),energy)
            key.data.color=(color,.878,1)
            key.data.keyframe_insert('color',frame=f)
            follow_lamp(rim2,f,(38,-36+(t-437)*.53,6),10200)
            follow_lamp(card,f,(x,y,z),10900)
            follow_lamp(key2,f,(17,-44,15),4400)
else:
    raise ValueError(take)
