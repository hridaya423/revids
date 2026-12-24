"""StarlightEye v2. Coordinates remain in millimetres through the entire build."""
from optics import *
import json
cad=json.loads((ROOT/'cad/board.json').read_text())
random.seed(1824)
def laminate():
    ma=solid('Satin laminate','0d2425',.1,.38)
    p=bsdf(ma);nt=ma.node_tree;n=nt.nodes;link=nt.links.new
    co=n.new('ShaderNodeTexCoord')
    xyz=co.outputs['Object']
    z=separate(nt,xyz)[2]
    up=calc(nt,'GREATER_THAN',z,0)
    cut=calc(nt,'LESS_THAN',calc(nt,'ABSOLUTE',z,0),.797)
    uvnode=n.new('ShaderNodeVectorMath');uvnode.operation='MULTIPLY_ADD'
    link(xyz,uvnode.inputs[0]);uvnode.inputs[1].default_value=(1/39,1/39,0)
    uvnode.inputs[2].default_value=(.5,.5,0)
    uv=uvnode.outputs[0]
    def read(file):
        tx=n.new('ShaderNodeTexImage')
        tx.image=b.data.images.load(str(ROOT/'cad'/file))
        tx.image.colorspace_settings.name='Non-Color'
        link(uv,tx.inputs['Vector'])
        return tx.outputs['Color']
    cu,au,silk=separate(nt,mix(nt,read('B.png'),read('F.png'),up))
    sand=noise(nt,co.outputs['Object'],44,3)
    cloud=noise(nt,co.outputs['Object'],1.3,5)
    ink=mix(nt,rgba('080d13'),rgba('10262b'),cu)
    ink=mix(nt,ink,mix(nt,rgba('879698'),rgba('f5ffff'),cloud),.23,'MULTIPLY')
    ink=mix(nt,ink,rgba('eba64d'),au)
    ink=mix(nt,ink,rgba('a3adab'),silk)
    edge=mix(nt,rgba('352e23'),rgba('76604a'),cloud)
    link(mix(nt,ink,edge,cut),p.inputs['Base Color'])
    link(calc(nt,'ADD',calc(nt,'MULTIPLY',au,.83),.11),p.inputs['Metallic'])
    rough=calc(nt,'ADD',calc(nt,'MULTIPLY',sand,.21),.24)
    rough=calc(nt,'ADD',rough,calc(nt,'MULTIPLY',au,-.115))
    rough=calc(nt,'ADD',rough,calc(nt,'MULTIPLY',silk,.19))
    link(rough,p.inputs['Roughness'])
    p.inputs['Coat Weight'].default_value=.095;p.inputs['Coat Roughness'].default_value=.27
    relief=bump(nt,cu,.011,.40)
    relief=bump(nt,silk,.014,.46,relief)
    relief=bump(nt,sand,.006,.51,relief)
    link(relief,p.inputs['Normal'])
    return ma

def substrate():
    contour=frame_rect(0,0,39,39,2.5,36)
    notch=arc(7,-19,.5,-90,0,12)+arc(8,-19,.5,180,90,12)+arc(11.4,-19,.5,90,0,12)+arc(12.4,-19,.5,180,270,12)
    contour[111:111]=notch
    loops=[contour,frame_rect(0,0,4,4,.5,12)]
    for x in (-17,17):
        for y in (-17,17):
            loops.append(arc(x,y,1.113,0,360,96)[:-1])
    for x,y,size,drill,net in cad['vias']:
        loops.append(arc(x-19.5,19.5-y,drill*.5+.008,0,360,12)[:-1])
    plate=tiled_surface('StarlightEye • FR4 1.6 mm',loops,1.6,laminate(),.008)
    for x in (-17,17):
        for y in (-17,17):
            for z in (-.814,.814):
                cylinder(x,y,z,2.12,.028,brass,.009,96,1.12)
            cylinder(x,y,0,1.12,1.607,bronze,.008,96,1.078)
    for j in range(4):
        z=-.6+j*.4
        contour_edge=[(x*.9996,y*.9996,z) for x,y in contour]
        bar(contour_edge+[contour_edge[0]],.014,edge,'FR4 layers')
    return plate

def materials():
    global brass,bronze,edge,tin,tin_dark,case,pale,ink,plastic,glasscase,ceramic,carbon,white,alloy,oxide,polished,amber,graphite,lamps
    brass=solid('Immersion gold','f7bf67',.91,.22,.0015,40)
    bronze=solid('Via plating','a66830',.88,.31)
    edge=solid('Edge fibre','827364',.19,.61,.003,20)
    tin=solid('Reflow','c4c6c6',.90,.242,.0065,53)
    tin_dark=solid('Satin tin','99a3a9',.82,.33,.002,36)
    alloy=solid('Electroless nickel','e1dfd7',.94,.19,.002,51)
    polished=solid('Polished tool steel','bbbfbe',.96,.13,.0005,42)
    case=solid('Microcontroller epoxy','232628',.14,.49,.008,37)
    carbon=solid('Carbon body','111314',.03,.62,.002,18)
    plastic=solid('Nylon','e8e3ce',.025,.35,.002,40)
    pale=solid('Laser mark','9a9f97',.11,.46,.002,39)
    ink=solid('Mark','32302a',.01,.54)
    oxide=solid('Solder flux','8e6c3f',.53,.42)
    glasscase=solid('Encoder shell','13181a',.52,.31,.006,38)
    ceramic=[solid('Ceramic '+str(j),c,.11,.32,.003,53) for j,c in enumerate(['846141','926746','c49d73','ad886a','b19370'])]
    white=solid('Porcelain','d9d5c7',.1,.36)
    amber=solid('Polyimide','cf7219',.33,.32,.001,11,.17)
    graphite=solid('Graphite','373a3b',.38,.4,.002,40)

def contact_strip(x,y,z,width,side,ma):
    path=[(0,.43),(.085,.43),(.125,.42),(.175,.389),(.198,.35),(.215,.30),(.28,.153),(.319,.111),(.37,.094),(.53,.094)]
    v=[];f=[]
    for xp,h in path:
        for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            v.append((x+width*a/2,y+xp*side,z+h+.041*b))
    for i in range(len(path)-1):
        for j in range(4):
            k=4*i+j;l=4*i+(j+1)%4;f.append((k,l,l+4,k+4) if side==-1 else (k,k+4,l+4,l))
    f.extend([(0,1,2,3),tuple(range(len(v)-4,len(v)))])
    return mesh('Gull wing',v,f,ma,.013,3)

def components():
    for item in cad['parts']:
        name=item['id'];package=item['name']
        if name.startswith(('H','TP','JP')) or name=='U4':continue
        x,y,a=item['x']-19.5,19.5-item['y'],m.radians(item['angle'])
        pads=item['pads']
        for u,v,w,h,net,form,pin in pads:
            if w<.04 or h<.04:continue
            box(u-19.5,19.5-v,.848,w*.955,h*.95,.088,tin,min(.042,w*.13,h*.14))
        if name.startswith(('R','C','FB','FL','L')):
            w,h,l=(1.005,.51,.485) if '0402' in package else (1.59,.83,.719)
            if name[0]=='R':l=.32
            if name.startswith('FL'):w,h,l=.9,.68,.46
            if name=='L1':w,h,l=2.04,1.46,.90
            if name in ('L1','FB3','FB4') or name.startswith('FL'):body=graphite
            elif name.startswith('C'):body=random.choice(ceramic)
            else:body=carbon
            def local(xx,yy,zz,dx,dy,dz,surf,r=.025):
                o=box(x+xx*m.cos(a)-yy*m.sin(a),y+xx*m.sin(a)+yy*m.cos(a),zz,dx,dy,dz,surf,r)
                o.rotation_euler.z=a
            top=.881+l
            local(0,0,.881+l/2,w*.72,h,l,body,.042)
            for sign in (-1,1):
                local(sign*w*.408,0,.881+l*.5,w*.217,h+.024,l+.015,tin_dark,.031)
                local(sign*w*.514,0,.93,.144,h*.95,.155,tin,.065)
            if name.startswith('FL'):
                for d in (-1,1):
                    local(0,d*h*.38,.94,.22,.2,.19,tin,.021)
                local(0,0,top,.62,.32,.02,carbon,.006)
            elif name.startswith('R') and int(name[1:])%2==0:
                marking('103' if item['value']=='10k' else '0',x,y,top+.004,.17,pale,a)
            elif name=='L1':marking('2R2',x,y,top+.001,.41,pale,a)
        if name in ('U7','U9','U1','U2'):
            width,height,depth={'U7':(6.5,4.38,1.04),'U9':(2.02,2.25,.75),'U1':(2.88,1.64,.92),'U2':(2.88,1.64,.92)}[name]
            o=box(x,y,.918+depth/2,width,height,depth,case,.101)
            for pad in pads:
                u,v=pad[0]-19.5,19.5-pad[1]
                direction=1 if v>y else -1
                solder(u,v,.81,direction,min(.432,pad[2]),min(pad[3],1.454))
                contact_strip(u,y+direction*(height*.5-.04),.843,min(.245,pad[2]*.72),direction,tin)
                box(u,v,.937,min(.248,pad[2]*.79),max(.25,pad[3]*.63),.093,tin,.03)
            cylinder(x+width/2-.33,y+height/2-.32,.919+depth,.141,.003,carbon,.0004)
            if name=='U7':
                marking('CH32V003',x,y+.491,1.96,.82,pale,m.pi,1.16)
                marking('F4P6   2408',x,y-.46,1.96,.57,pale,m.pi)
                marking('WCH',x,y-1.31,1.96,.36,pale,m.pi,1.3)
            else:
                marking(dict(U9='7T',U1='1KJ',U2='L0P')[name],x,y,.921+depth,.49,pale,m.pi)
        if name in ('U10','U6','U3','U11','U8','U5'):
            w,h,d={'U10':(2.43,1.65,1.1),'U6':(2,2,.831),'U3':(2,2.9,.826),
                   'U11':(3,2.5,.94),'U8':(2,2,.81),'U5':(2.5,2,.781)}[name]
            for pad in pads:
                if pad[2]<.8 or pad[3]<.8:
                    box(pad[0]-19.5,19.5-pad[1],1,pad[2]*.88,pad[3]*.85,.213,tin_dark,.023)
            box(x,y,.879+d/2,w,h,d,case if name!='U5' else carbon,.065)
            top=.88+d
            if name=='U5':
                box(x,y,top,w*.92,h*.91,.17,alloy,.079)
                box(x,y,top+.09,w*.84,h*.82,.034,tin_dark,.016)
                top+=.11
            cylinder(x-w/2+.26,y+h/2-.249,top+.005,.106,.008,carbon,.002,24)
            marking(item['value'][:6] if name!='U5' else '24.000',x,y,top+.009,.403,pale if name!='U5' else ink,a)
        if name in ('J3','J4','J5'):
            y+=.24
            box(x,y,1.16,2.45,2.51,.59,plastic,.1)
            for side in (-1,1):
                box(x+side*1.18,y,1.29,.31,1.85,.741,alloy,.047)
            cylinder(x,y,1.529,1.123,.205,tin,.024,80)
            cylinder(x,y,1.935,1.032,.824,alloy,.033,80,.821)
            cylinder(x,y,2.221,1.074,.165,alloy,.03,80,.939)
            cylinder(x,y,1.785,.826,.342,plastic,.015,48,.237)
            cylinder(x,y,2,.18,.748,brass,.048)
        if name=='J2':
            x-=1.7
            box(x,y,1.086,3.614,13.65,.45,plastic,.052)
            box(x+.227,y,1.349,3.23,13.28,.42,plastic,.055)
            box(x+.336,y,1.597,2.06,12.518,.286,carbon,.035)
            box(x+.31,y,1.709,1.956,11.606,.12,glasscase,.029)
            for j in range(22):
                v=y+(j-10.5)*.5
                if sys.argv[-2]=='jack' and j%2:
                    lead=contact_strip(0,0,.907,.188,1,alloy)
                    lead.rotation_euler.z=m.pi*.5
                    lead.location=(x-1.649,v,0)
                    foot=solder(0,0,.873,1,.28,.62)
                    foot.location=(x-2.046,v,0)
                    foot.rotation_euler.z=m.pi*.5
                    box(x-1.653,v,1.28,.19,.236,.216,brass,.021)
                elif sys.argv[-2]=='jack':
                    box(x-1.675,v,1.188,.374,.24,.482,plastic,.025)
                    box(x-1.691,v,1.456,.321,.172,.123,carbon,.023)
                    box(x-1.745,v,1.489,.176,.119,.145,brass,.014)
                else:box(x-1.841,v,1.194,.76,.21,.363,brass,.032)
                box(x-.63,v,1.609,.52,.164,.185,tin,.026)
                box(x+1.648,v,1.366,.534,.236,.301,alloy,.021)
                box(x-1.155,v,1.558,.366,.211,.081,carbon,.026)
            for d in (-1,1):
                box(x+.114,y+d*6.572,1.319,3.182,.616,.743,plastic,.048)
                box(x-.935,y+d*6.15,1.39,.793,.531,.613,alloy,.036)
        if name=='J1':
            box(x,y,1.255,3.48,5.29,.796,plastic,.098)
            ring_rect(x,y,2.546,3.58,5.33,.22,2.55,4.333,.17,2.68,plastic)
            for j in (-1.5,-.5,.5,1.5):
                box(x+.115,y+j,2.32,.19,.231,1.78,brass,.042)
                box(x-1.741,y+j,1.13,.8,.302,.353,tin,.035)
                box(x-1.76,y+j,3.004,.192,.26,1.853,plastic,.038)
        if name=='J6':
            y-=.612
            box(x,y,1.299,5.798,4.36,.802,plastic,.087)
            box(x,y+1.53,2.611,5.75,1.242,2.424,plastic,.118)
            for s in (-1,1):
                box(x+s*2.378,y,2.481,1.04,4.37,2.42,plastic,.089)
                box(x+s*2.93,y+.358,1.57,.263,2.676,1.31,alloy,.053)
                box(x+s*.625,y,2.443,.246,3.32,.247,brass,.064)
                box(x+s*.625,y+2.322,1.227,.317,1.589,.361,tin,.042)
            box(x,y,3.703,5.701,4.117,.463,plastic,.052)
            for s in (-1,1):box(x+s*1.571,y,3.972,.393,3.975,.14,plastic,.043)


def sensor():
    for p in next(q for q in cad['parts'] if q['id']=='U4')['pads']:
        x,y=p[0]-19.5,19.5-p[1]
        if p[5]=='circle':cylinder(x,y,-1.017,.389,.396,tin,.153,20)
    box(0,0,-1.896,21.36,17.15,1.498,glasscase,.155)
    box(0,0,-2.286,21.47,17.293,.293,carbon,.094)
    ring_rect(0,0,-2.719,20.943,16.952,.413,17.537,12.132,.347,.261,case)
    ring_rect(0,0,-2.869,20.25,16.1,.293,20.122,15.972,.25,.054,tin_dark)
    ring_rect(0,0,-2.746,17.782,12.54,.29,17.31,12.06,.26,.169,brass)
    ring_rect(0,0,-2.787,16.977,11.832,.29,16.833,11.672,.26,.103,bronze)
    ring_rect(0,0,-2.783,16.751,11.612,.29,16.664,11.532,.26,.093,alloy)
    box(0,0,-2.76,16.628,11.47,.127,carbon,.021)
    # Camera-facing antireflection coating shifts hue with the view angle.
    die=solid('Thin film','426ea8',.79,.193,.0003,170,.295)
    nt=die.node_tree;link=nt.links.new
    p=bsdf(die)
    p.inputs['Coat Roughness'].default_value=.125
    n=nt.nodes
    geo=n.new('ShaderNodeNewGeometry')
    incoming=geo.outputs['Incoming']
    coord=n.new('ShaderNodeTexCoord')
    du,dv,dw=separate(nt,coord.outputs['Generated'])
    incidence=separate(nt,incoming)
    obj=n.new('ShaderNodeVectorTransform');obj.vector_type='VECTOR';obj.convert_from='WORLD';obj.convert_to='OBJECT'
    link(incoming,obj.inputs[0]);incidence=separate(nt,obj.outputs[0])
    direction=calc(nt,'ADD',calc(nt,'MULTIPLY',incidence[0],.344),calc(nt,'MULTIPLY',incidence[1],.216))
    idx=calc(nt,'ADD',direction,calc(nt,'ADD',.132,calc(nt,'ADD',calc(nt,'MULTIPLY',du,.396),calc(nt,'MULTIPLY',dv,.167))))
    tint=ramp(nt,idx,[(0,'121426'),(.19,'262b57'),(.32,'502158'),(.47,'283c71'),(.59,'16747d'),(.72,'8a7540'),(.83,'8b3f30'),(.97,'453053')])
    link(tint,p.inputs['Base Color'])
    p.inputs['Emission Strength'].default_value=.22;link(tint,p.inputs['Emission Color'])
    box(0,0,-2.841,13.287,7.52,.063,die,.017)
    ring_rect(0,0,-2.848,13.636,7.768,.077,13.476,7.644,.044,.042,bronze)
    for d in (-1,1):
        for index in range(6):
            box(0,d*(3.981+index*.076),-2.849,13.58,.023,.011,tin_dark if index%3 else bronze,.002)
        for index in range(36):
            x=(index-17.5)*.413
            box(x,d*4.673,-2.865,.263,.178,.023,brass if index%6 else alloy,.007)
        for index in range(24):
            y=(index-11.5)*.331
            box(d*7.36,y,-2.883,.237,.156,.011,brass if index%4==0 else tin_dark,.003)
            if index%2==0:bar([(d*7.36,y,-2.892),(d*7.518,y,-3.073),(d*7.798,y,-3.091),(d*8.102,y,-2.872)],.018,brass,'Bond')
        for index in range(4):
            y=(index-1.5)*2.308
            box(d*9.842,y,-2.86,.174,.629,.036,tin_dark,.011)
    cover=solid('Coverglass','e9fafa',.016,.060)
    p=bsdf(cover)
    p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.465
    box(0,0,-3.268,18.242,13.02,.305,cover,.075)
    ring_rect(0,0,-3.069,19.7,14.481,.561,18.04,12.818,.351,.49,glasscase)
    ring_rect(0,0,-3.293,19.408,14.178,.507,18.317,13.104,.32,.091,carbon)
    cylinder(-9.43,-6.936,-3.36,.153,.03,brass,.009,32)
    for j in range(13):
        box(9.472,3.88+j*.145,-3.371,.319,.032+(.02 if j%4 else .062),.013,tin_dark,.001)
    label=marking('5 8 5   /   0 4',0,7.788,-2.868,.456,pale)
    label.rotation_euler.y=m.pi

def build():
    materials()
    body=root_object('Camera board')
    substrate()
    components()
    sensor()
    for obj in list(b.context.scene.objects):
        if obj!=body and not obj.parent:obj.parent=body
    return body


def solder(x,y,z,side,w,h):
    levels=[(.03,.983,.98),(.052,.95,.96),(.086,.89,.86),(.132,.701,.69),(.165,.659,.51),(.195,.577,.399)]
    vs=[];fs=[]
    slope=random.uniform(-.029,.029)
    for height,sx,sy in levels:
        dx=height*random.uniform(-.099,.099)
        contour=frame_rect(x+dx,y-.277*height*side,w*sx,h*sy,min(w*sx*.47,.121),6)
        for u,v in contour:
            delta=(u-x)/w*slope+(v-y)/h*.019+random.uniform(-.0025,.0025)
            vs.append((u,v,z+height+delta))
    stride=len(contour)
    for row in range(len(levels)-1):
        for j in range(stride):
            a=row*stride+j;d=row*stride+(j+1)%stride
            fs.append((a,d,d+stride,a+stride))
    fs.append(tuple(range(len(vs)-stride,len(vs))))
    o=mesh('Fillet',vs,fs,tin)
    for p in o.data.polygons:p.use_smooth=True
    q=o.modifiers.new('Meniscus','SUBSURF');q.levels=1;q.render_levels=2
    return o
