tag=mark_pass('caps')
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.27
sc.render.motion_blur_shutter=.4
world.inputs[0].default_value=(.608,.758,.93,1)
world.inputs[1].default_value=.159
sc.cycles.sample_clamp_direct=31
metal=solid('Scored aluminium','c4c7c3',.893,.34,.0025,79,.116)
vent=solid('Scored edge','65615b',.92,.49,.0021,40)
chrome=solid('Rolled lip','eff4f6',.971,.216,.00067,54,.087)
lead=solid('Sn plated copper','bfc4c5',.94,.34,.0028,64)
rubber=solid('Grommet','121012',0,.638,.0037,24)
leg=solid('Cathode stripe','c3c1b4',.61,.364,.0006,73,.242)
ink=solid('Enamel','e1e1d4',.23,.398,.0023,31,.18)
darkink=solid('Reverse ink','131d1b',.23,.38,.002,43)
gold=solid('ENIG','e9b86a',.89,.233,.0012,37)
sleeves=[solid('Shrink sleeve',t,.27,.306,.00153,39,.32) for t in ('192328','104c5b','112727','202a45','46252b','153947')]
mask=solid('Forest solder mask','0c3332',.11,.403,.0038,28,.35)
resin=solid('Solder mask over trace','21413c',.28,.393,.0023,33,.29)
ceramic=solid('MLCC','af8251',.16,.393,.002,51)
silk=solid('Silk','edead8',.019,.604,.001,23)
near={m:tag(m) for m in [metal,vent,chrome,lead,rubber,leg,ink,darkink,*sleeves]}
font=b.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
random.seed(11)
def strip(title,ma,x,y,z,r,a,w,h):
    div=max(5,int(w/.12))
    v=[]
    for q in np.linspace(a-w/(2*r),a+w/(2*r),div+1):
        for t in [-1,1]:
            v.append((x+r*m.sin(q),y-r*m.cos(q),z+t*h*.5))
    mesh(title,v,[(i,i+2,i+3,i+1) for i in range(0,div*2,2)],ma)
def sleeve_print(title,x,y,z,r,a,sz,material):
    d=b.data.curves.new('Transfer','FONT')
    d.body=title;d.size=sz;d.align_x='CENTER';d.align_y='CENTER'
    d.font=font;d.resolution_u=5;d.space_character=1.026
    o=b.data.objects.new('Transfer',d);sc.collection.objects.link(o)
    dg=b.context.evaluated_depsgraph_get()
    transfer=b.data.meshes.new_from_object(o.evaluated_get(dg))
    b.data.objects.remove(o,do_unlink=True)
    o=b.data.objects.new(title,transfer);sc.collection.objects.link(o)
    transfer.materials.append(material)
    import bmesh
    patch=bmesh.new()
    patch.from_mesh(transfer)
    bmesh.ops.triangulate(patch,faces=list(patch.faces))
    bmesh.ops.subdivide_edges(patch,edges=list(patch.edges),cuts=6,use_grid_fill=True)
    patch.to_mesh(transfer);patch.free()
    for pt in transfer.vertices:
        u,v,_=pt.co
        pt.co=(x+r*m.sin(a+u/r),y-r*m.cos(a+u/r),z+v)
def capacitor(x,y,h,rotation,shade,main=False,r=5.01,sz='470',volts='16 V',pins=2.497):
    def mat(m):return near[m] if main else m
    sleeve=mat(sleeves[shade])
    top=mat(metal);bright=mat(chrome)
    boot=.793
    for sig in [-1,1]:
        xx=x+sig*pins*m.cos(rotation);yy=y+sig*pins*m.sin(rotation)
        cylinder(xx,yy,.44,.303,1.89,mat(lead),.041,40)
        cylinder(xx,yy,.05,1.16,.1,gold,.014,64,.389)
        revolve('Fillet',xx,yy,[(.3,.041),(.945,.044),(.94,.087),(.69,.196),(.47,.361),(.338,.55),(.3,.55)],mat(lead),48)
    cylinder(x,y,.977,r-.384,.54,mat(rubber),.05,80)
    cylinder(x,y,h-.291,r-.17,.32,top,.047,120)
    revolve('Rolled edge',x,y,[(r-.633,h-.17),(r-.39,h-.17),(r-.392,h-.063),(r-.427,h-.012),(r-.533,h+.007),(r-.594,h-.024),(r-.634,h-.079)],bright,144)
    for u in [r-.741,r-.817]:
        cylinder(x,y,h-.124,u,.021,top,.005,112,u-.022)
    for i in range(3):
        t=rotation+m.tau*i/3+.17
        def slot(q,w):return (x+m.cos(t)*q-w*m.sin(t),y+m.sin(t)*q+w*m.cos(t),h-.112)
        reach=r*.745
        bar([slot(0,0),slot(reach,0)],.059,mat(vent))
        bar([slot(0,.057),slot(reach,.057)],.023,bright)
        bar([slot(0,-.057),slot(reach,-.057)],.025,top)
    P=[(r-.419,boot),(r-.269,boot),(r-.132,.885),(r-.058,.98),(r-.037,1.15),
       (r-.049,1.35),(r-.087,1.443),(r-.235,1.57),(r-.277,1.66),(r-.264,1.8),
       (r-.203,1.907),(r-.061,2.067),(r,2.26),(r,h-.406),(r-.007,h-.292),
       (r-.034,h-.183),(r-.112,h-.077),(r-.237,h-.024),(r-.365,h-.018),(r-.436,h-.033),
       (r-.494,h-.083),(r-.504,h-.147),(r-.478,h-.212),(r-.429,h-.252),(r-.424,boot)]
    revolve('Anodised sleeve',x,y,P,sleeve,160)
    stripe=rotation+1.17
    strip('Cathode',mat(leg),x,y,(h-.38+2.27)*.5,r+.005,stripe,2.74,h-2.64)
    for j in range(4):
        z=3.52+j*(h-4.52)/4
        strip('Cathode',mat(darkink),x,y,z,r+.014,stripe,1.6,.32)
    for a in [rotation,rotation-m.pi]:
        if abs(m.atan2(m.sin(a),m.cos(a)))>1.72:continue
        for word,level,size in [(sz,.59,2.59),(volts,.459,2.06),('105°C',.197,1.03)]:
            sleeve_print(word,x,y,2.22+(h-2.55)*level,r+.022,a,size,mat(ink))
        if h>12:
            sleeve_print('LOW ESR',x,y,h-2.4,r+.022,a,.846,mat(ink))
    cylinder(x,y,.019,r+.54,.028,silk,.004,96,r+.414)
    marking('+',x-m.cos(rotation)*(r+.917),y-m.sin(rotation)*(r+.917),.048,1.189,silk,rotation)
box(0,0,-1.08,204,160,2.11,mask,.166)
for sg in [-1,1]:
    for j in range(9):
        x=sg*(1.11+j*.411)
        bar([(x,37,.003),(x,-7+j*.21,.003),(x+sg*6,-13+j*.21,.003),(x+sg*6,-61,.003)],.098,resin)
    for i in range(5):
        y=sg*(-4+i*1.935)
        cylinder(.53*sg,y,.013,.214,.026,lead,.004,32,.123)
        cylinder(.53*sg,y,.004,.113,.018,rubber,.002,32)
        bar([(sg*.53,y,.005),(sg*.53,y+.417,.005),(sg*.19,y+.757,.005),(sg*.19,y+1.6,.005),(sg*.53,y+1.935,.005)],.076,resin)
    for i in range(15):
        x=sg*(6.91+.827*i)
        cylinder(x,-6.6,.013,.27,.027,gold,.006,44,.162)
        cylinder(x,-6.6,.006,.149,.017,darkink,.002,44)
    for i in range(3):
        x=sg*(7.2+i*2.086)
        y=-9.71
        for d in [-1,1]:
            box(x,y+d*.816,.036,1.23,1.04,.069,lead,.032)
            bar([(x,y+d*.816,.004),(x,y+d*1.71,.004),(x+.72*sg,y+d*2.431,.004)],.194,resin)
            box(x,y+d*.779,.399,1,.489,.712,chrome,.071)
        box(x,y,.397,.992,1.39,.69,ceramic,.062)
for sg in [-1,1]:
    marking('C'+str(10+sg),sg*14.57,-8.84,.045,1.32,silk,-.18*sg)
    for i in range(2):
        x=sg*(5.465+i*.44);y=2.84
        bar([(x,-9,.005),(x,7,.005),(sg*(7.12+i*.44),8.655,.005),(sg*(7.12+i*.44),28,.005)],.116,resin)
    for yy in [7.71,8.34,8.97,9.6,10.23]:
        box(sg*6.68,yy,.098,.951,.372,.168,lead,.031)
for j in range(3):
    x=26 if j else -26;y=-2-j*6.4
    box(x,y,2,6.8,5.36,3.9,sleeves[0],.271)
    for i in range(11):
        box(x-4.22,y-2.122+i*.411,.432,4.2,.245,.471,lead,.049)
for x in (-18,-5,7,19,31):
    s=[2,3,0,1,4][(-18,-5,7,19,31).index(x)]
    capacitor(x,15.43+random.random(),random.uniform(10.74,16.5),random.uniform(0,3),s,False,5.16)
for i,(x,r,h,a,c) in enumerate([(-35.92,5.25,16.35,1,0),(-24.41,5.105,16.28,2,0),(-12.61,5.097,14.68,-.06,2),(12.49,5.164,15.93,-1.74,1),(23.88,4.94,15.73,-.43,0),(35.44,5.21,17.45,0,2)]):
    capacitor(x,x*.122,h,a,c,True,r)
capacitor(-23,-15.84,16.12,-.86,0,True,5.66,'680','25 V')
capacitor(26.28,-13.83,14.75,-.35,4,True,5.56,'680','25 V')
for j in range(11):
    x=(j-5)*9.91
    box(x,35,11.27,7.09,2.11,23.28,sleeves[j%4],.151)
    for sig in [-1,1]:box(x+sig*1.397,35,28,.91,.912,15,gold,.081)
back=screen('Sky','667a85',.35)
box(0,89,38,281,1,126,back)
area((-36,-14,34),(0,0,10),20800,3.21,54,(.74,.896,1))
area((26,21,47),(0,0,0),31600,34,8,(.951,.825,.66))
area((29,-11,23),(0,0,0),15600,2.86,49,(.575,.815,1))
area((0,5,65),(0,0,6),4870,21,18,(1,.922,.878))
area((3,-44,12),(0,0,6),3920,42,6,(1,.792,.626))
for f in range(765,801):
    x,d,focus,tilt=pchip([(765,-5,155,11,18.6),(772,-1.69,147,.6,18.14),(780,.35,141,-2.28,16.9),
                         (784,1.43,138,-3.51,16.7),(786,2.56,136,-4.16,16.67),
                         (790,12.64,131,-3.15,17),(795,27.54,125,-3.6,19),(801,43,121,-2.21,20.44)],f)
    h=8.0
    camera(f,(x-4.87,-d,h+d*m.tan(m.radians(tilt))),(x,0,h),98,.0138,(x,focus,10),-2.4+.101*(f-770))
