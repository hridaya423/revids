from optics import *

def jaws(holder):
    metal=solid('Satin stainless steel','c1c8cb',.96,.22,.0013,35)
    nt=metal.node_tree
    p=bsdf(metal)
    xyz=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    scale=nt.nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    nt.links.new(xyz,scale.inputs[0])
    scale.inputs[1].default_value=(.037,2.65,2.93)
    grain=noise(nt,scale.outputs[0],10,4)
    nt.links.new(bump(nt,grain,.003,.16),p.inputs['Normal'])
    nt.links.new(calc(nt,'ADD',.142,calc(nt,'MULTIPLY',.23,grain)),p.inputs['Roughness'])
    pair=[]
    for sign in (-1,1):
        section=[
            (.0,8.59,.32,-1.97,.45),(.37,8.59,.39,-1.97,.53),
            (1.28,8.59,.59,-1.98,.94),(3.4,8.62,.71,-2.16,1.34),
            (6.8,8.86,.78,-2.69,1.57),(12.43,9.38,.87,-4.16,1.89),
            (21.62,9.81,1.12,-7.25,2.23),(32.,10.22,1.36,-11.1,2.67),
            (60.,10.8,1.52,-21.,3.09)]
        verts=[];faces=[]
        for u,v,w,z,h in section:
            for i,j in ((0,-.5),(1,-.5),(1,.5),(0,.5)):
                verts.append((6.55+u,sign*(v+w*i),z+h*j))
        for j in range(0,len(verts)-4,4):
            for i in range(4):
                k=(i+1)%4
                faces.append((i+j,k+j,k+j+4,i+j+4))
        faces += [(3,2,1,0),tuple(range(len(verts)-4,len(verts)))]
        if sign<0: faces=[tuple(reversed(face)) for face in faces]
        jaw=mesh('Precision tweezer',verts,faces,metal,.047,4)
        jaw.modifiers.new('Edges','WEIGHTED_NORMAL')
        jaw.parent=holder
        pair.append((jaw,sign))
    return pair

def stage(root):
    before=set(b.context.scene.objects)
    steel=solid('Brushed aluminium','898e90',.95,.35,.0027,34)
    chip=solid('Inset','252729',.46,.45,.026,3)
    brass=solid('Plating','b18d4c',.92,.24,.001,13)
    black=solid('Coating','121a20',.28,.49,.015,7)
    mat=solid('ESD mat','223740',.01,.66,.008,6)
    box(0,0,13,530,530,.31,mat,.02)
    box(0,0,9,55,52,7.5,black,1.5)
    for sx in (-1,1):
        for sy in (-1,1):
            x=17*sx;y=17*sy
            cylinder(x,y,3.094,2.04,4.53,steel,.056)
            cylinder(x,y,-.082,1.027,2.2,steel,.13)
            cylinder(x,y,-1.18,.812,.075,brass,.027)
            cylinder(x,y,-1.21,.443,.086,black,.03,6)
            cylinder(x*1.34,y*1.28,4.23,1.63,2.81,steel,.15)
            cylinder(x*1.34,y*1.28,2.848,.94,.09,black,.02,6)
        box(23.5*sx,0,4.51,5.66,32.3,2.35,chip,.3)
        box(22.7*sx,0,2.25,5.04,35.3,2.44,steel,.33)
        box(0,23.5*sx,4.17,34,2.1,2.35,steel,.18)
        for i in range(-6,7):
            box(22.7*sx,i*2,1.03,2.02,.31,.15,black,.04)
    for j in range(9):
        for k in range(3):
            x,y=-32.-k*2,j*2-29
            cylinder(x,y,10.1,.7,5.8,brass,.026)
            cylinder(x,y,7.2,.39,.076,steel,.024)
    for y in (-88,60):
        for i in range(5):
            x=i*19-31
            cylinder(x,y,-5,5.2,35.2,chip,.26,60)
            cylinder(x,y,-22.5,4.47,1.44,steel,.12,60)
            led=solid('Bench LED','acbeac')
            p=bsdf(led)
            p.inputs['Emission Color'].default_value=rgba('f4ac39' if i==4 else '96aece')
            p.inputs['Emission Strength'].default_value=.4 if i%3==1 else 2.14
            cylinder(x,y,-21,1.62,5.3,led,.61,60)
    for o in set(b.context.scene.objects)-before:
        o.parent=root
