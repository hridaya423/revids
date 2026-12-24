import bpy as b,math as m,random,os,sys,numpy as np
from mathutils import Vector
from mathutils import Matrix, Euler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def scene(samples=96,exposure=0,look='AgX - Medium High Contrast'):
    b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
    s.render.engine='CYCLES';p=b.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX';p.get_devices()
    assert any(d.type=='OPTIX' for d in p.devices)
    for d in p.devices:d.use=d.type=='OPTIX'
    c=s.cycles;c.device='GPU';c.samples=samples;c.max_bounces=6;c.use_denoising=True;c.denoiser='OPTIX';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.sample_clamp_indirect=3;c.sample_clamp_direct=40;c.blur_glossy=.6
    s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.42
    s.render.resolution_x,s.render.resolution_y=1920,1080;s.render.fps=50
    s.view_settings.view_transform='AgX';s.view_settings.look=look;s.view_settings.exposure=exposure
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=99
    w=b.data.worlds.new('w');w.use_nodes=True;s.world=w
    w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.02
    return s
def mat(name,c,metal,rough,bump=0,scale=300,coat=0):
    a=b.data.materials.new(name);a.use_nodes=True;n=a.node_tree.nodes;p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat
    if bump:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;g=n.new('ShaderNodeBump');g.inputs['Distance'].default_value=bump;g.inputs['Strength'].default_value=.35
        co=n.new('ShaderNodeTexCoord');a.node_tree.links.new(co.outputs['Object'],t.inputs['Vector']);a.node_tree.links.new(t.outputs[0],g.inputs['Height']);a.node_tree.links.new(g.outputs[0],p.inputs['Normal'])
    return a
def mesh(name,v,f,ma,bevel=0,seg=3):
    d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.validate();o=b.data.objects.new(name,d);b.context.scene.collection.objects.link(o)
    if ma:d.materials.append(ma)
    if bevel:
        q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=seg;q.harden_normals=True
    return o
def box(x,y,z,w,h,d,ma,r=.01):
    v=[(i*w/2,j*h/2,k*d/2) for k in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    o=mesh('box',v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],ma,r);o.location=(x,y,z);return o
def area(loc,to,power,w,h,color=(1,1,1),spread=3.14):
    d=b.data.lights.new('a','AREA');d.energy=power;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color;d.spread=spread
    o=b.data.objects.new('a',d);b.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def smooth(x):x=min(1,max(0,x));return x*x*x*(10+x*(-15+6*x))
def pchip(keys,t):
    """Monotone cubic through (frame, value...) keys: no overshoot, continuous speed."""
    K=np.array([k[0] for k in keys],float);V=np.array([k[1:] for k in keys],float)
    if t<=K[0]:return V[0]
    if t>=K[-1]:return V[-1]
    h=np.diff(K)[:,None];s=np.diff(V,axis=0)/h;D=np.zeros_like(V)
    for i in range(1,len(K)-1):
        a,c=s[i-1],s[i];w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]
        with np.errstate(all='ignore'):D[i]=np.where(a*c>0,(w1+w2)/(w1/a+w2/c),0)
    i=int(np.searchsorted(K,t,'right')-1);u=(t-K[i])/h[i][0];H=h[i][0]
    return (2*u**3-3*u**2+1)*V[i]+(u**3-2*u**2+u)*H*D[i]+(-2*u**3+3*u**2)*V[i+1]+(u**3-u**2)*H*D[i+1]

def root_object(name):
    obj=b.data.objects.new(name,None)
    b.context.scene.collection.objects.link(obj)
    return obj

def rgb(value):
    if isinstance(value,str):
        col=[int(value[j:j+2],16)/255 for j in (0,2,4)]
        return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in col)
    return tuple(value)

def rgba(value):
    return (*rgb(value),1)

def solid(name,tint,metal=.04,rough=.45,micro=0,freq=25,coat=0):
    return mat(name,rgb(tint),metal,rough,micro,freq,coat)

def bsdf(material):
    return material.node_tree.nodes['Principled BSDF']

def value(links,socket,item):
    if isinstance(item,b.types.NodeSocket):links.new(item,socket)
    else:socket.default_value=item

def mix(nt,a,c,t,mode='MIX'):
    node=nt.nodes.new('ShaderNodeMixRGB');node.blend_type=mode
    for inp,src in zip(node.inputs,(t,a,c)):value(nt.links,inp,src)
    return node.outputs[0]

def calc(nt,fn,a,c):
    node=nt.nodes.new('ShaderNodeMath');node.operation=fn
    for inp,src in zip(node.inputs,(a,c)):value(nt.links,inp,src)
    return node.outputs[0]

def ramp(nt,v,stops,mode='EASE'):
    node=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(v,node.inputs[0])
    r=node.color_ramp;r.interpolation=mode
    r.elements.remove(r.elements[-1])
    for index,(t,col) in enumerate(stops):
        e=r.elements.new(t) if index else r.elements[0]
        e.position=t;e.color=rgba(col)
    return node.outputs[0]

def separate(nt,v):
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(v,sep.inputs[0])
    return sep.outputs

def noise(nt,v,frequency,detail=3,roughness=.45):
    n=nt.nodes.new('ShaderNodeTexNoise')
    value(nt.links,n.inputs['Vector'],v)
    n.inputs['Scale'].default_value=frequency
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=roughness
    return n.outputs['Fac']

def bump(nt,v,distance,strength,normal=None):
    n=nt.nodes.new('ShaderNodeBump')
    nt.links.new(v,n.inputs['Height'])
    n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=distance
    if normal:nt.links.new(normal,n.inputs['Normal'])
    return n.outputs[0]

def cylinder(x,y,z,r,h,ma,edge=.012,n=48,inner=0):
    slices=[(r,-h/2),(r,h/2)]
    if inner:slices.extend([(inner,h/2),(inner,-h/2)])
    v=[(rad*m.cos(i*m.tau/n),rad*m.sin(i*m.tau/n),dz) for rad,dz in slices for i in range(n)]
    f=[]
    for row in range(4 if inner else 1):
        a=row*n;d=(row+1)%len(slices)*n
        f.extend([(a+i,a+(i+1)%n,d+(i+1)%n,d+i) for i in range(n)])
    if not inner:f.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    o=mesh('Turned',v,f,ma,edge,3);o.location=(x,y,z)
    for j,p in enumerate(o.data.polygons):
        if j<n or inner and 2*n<=j<3*n:p.use_smooth=True
    return o

def bar(points,r,ma,name='Wire',quality=1):
    d=b.data.curves.new(name,'CURVE')
    d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=quality;d.use_fill_caps=True
    s=d.splines.new('POLY');s.points.add(len(points)-1)
    for p,co in zip(s.points,points):p.co=(*co,1)
    o=b.data.objects.new(name,d);b.context.scene.collection.objects.link(o);d.materials.append(ma)
    return o

def marking(txt,x,y,z,sz,ma,angle=0,space=1.05,align='CENTER'):
    d=b.data.curves.new('Laser etch','FONT')
    d.body=txt;d.size=sz;d.align_x=align;d.align_y='CENTER'
    d.resolution_u=6;d.space_character=space;d.materials.append(ma)
    o=b.data.objects.new('Print '+txt,d)
    b.context.scene.collection.objects.link(o);o.location=x,y,z;o.rotation_euler.z=angle
    return o

def tiled_surface(name,loops,depth,ma,edge=.008):
    d=b.data.curves.new(name,'CURVE')
    d.dimensions='2D';d.fill_mode='BOTH';d.extrude=depth*.5-edge
    d.bevel_depth=edge;d.bevel_resolution=2;d.resolution_u=1
    for loop in loops:
        s=d.splines.new('POLY');s.use_cyclic_u=True;s.points.add(len(loop)-1)
        s.points.foreach_set('co',[i for x,y in loop for i in (x,y,0,1)])
    o=b.data.objects.new(name,d)
    b.context.scene.collection.objects.link(o);d.materials.append(ma)
    return o

def arc(x,y,r,t0,t1,n):
    return [(x+r*m.cos(m.radians(a)),y+r*m.sin(m.radians(a))) for a in np.linspace(t0,t1,n+1)]

def frame_rect(x,y,w,h,r,n=12):
    return sum((arc(x+sx*(w/2-r),y+sy*(h/2-r),r,j*90,j*90+90,n)
                for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])),[])

def ring_rect(x,y,z,w,h,r,iw,ih,ir,d,ma):
    o=tiled_surface('Window',[frame_rect(0,0,w,h,r),frame_rect(0,0,iw,ih,ir)],d,ma,min(d/6,.035));o.location=x,y,z
    return o

def key_transform(o,frame,loc=None,rot=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=frame)
    if rot is not None:
        o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=frame)

def setlinear():
    for act in b.data.actions:
        for curve in act.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
