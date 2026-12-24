from mathutils import Quaternion

def camera(f,position,at,lens,aperture,target=None,roll=0):
    pos=Vector(position)
    v=Vector(at)-pos
    aim=v.to_track_quat('-Z','Y') @ Quaternion((0,0,1),m.radians(roll))
    key_transform(cam,f,pos,aim.to_euler())
    cam_data.lens=lens
    cam_data.dof.focus_distance=(Vector(target)-pos).dot(v.normalized()) if target is not None else v.length
    cam_data.dof.aperture_fstop=aperture
    cam_data.keyframe_insert('lens',frame=f)
    for key in ('focus_distance','aperture_fstop'):
        cam_data.dof.keyframe_insert(key,frame=f)

def screen(title,col,power=1):
    ma=b.data.materials.new(title)
    ma.use_nodes=True
    nt=ma.node_tree
    node=nt.nodes.new('ShaderNodeEmission')
    node.inputs['Color'].default_value=rgba(col)
    node.inputs['Strength'].default_value=power
    nt.links.new(node.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return ma

def glass(tint='f7fcff',rough=.044,index=1.47):
    ma=solid('Borosilicate',tint,0,rough)
    bsdf(ma).inputs['Transmission Weight'].default_value=1
    bsdf(ma).inputs['IOR'].default_value=index
    return ma

def revolve(name,x,y,profile,ma,N=96,bevel=0):
    verts=[(r*m.cos(m.tau*i/N),r*m.sin(m.tau*i/N),z) for r,z in profile for i in range(N)]
    faces=[]
    for j in range(len(profile)):
        a=j*N;d=((j+1)%len(profile))*N
        faces.extend((a+i,a+(i+1)%N,d+(i+1)%N,d+i) for i in range(N))
    obj=mesh(name,verts,faces,ma,bevel)
    obj.location=x,y,0
    for p in obj.data.polygons:p.use_smooth=True
    return obj

def mark_pass(name):
    layer=sc.view_layers[0]
    aov=layer.aovs.add()
    aov.name=name
    aov.type='VALUE'
    sc.use_nodes=True
    tree=sc.node_tree
    render=next(q for q in tree.nodes if q.type=='R_LAYERS')
    alpha=tree.nodes.new('CompositorNodeSetAlpha')
    alpha.mode='REPLACE_ALPHA'
    alpha.inputs[0].default_value=(0,0,0,1)
    layer.update_render_passes()
    tree.links.new(render.outputs[name],alpha.inputs[1])
    output=tree.nodes.new('CompositorNodeOutputFile')
    output.base_path=str(dest/name)
    output.file_slots[0].path='####'
    output.format.file_format='PNG';output.format.color_mode='RGBA'
    output.format.color_depth='8'
    output.format.compression=20
    tree.links.new(alpha.outputs[0],output.inputs[0])
    def tagged(ma):
        near=ma.copy()
        node=near.node_tree.nodes.new('ShaderNodeOutputAOV')
        node.aov_name=name
        node.inputs['Value'].default_value=1
        return near
    return tagged

def keep_group(parent):
    for ob in list(sc.objects):
        if ob.type in ('MESH','CURVE','FONT') and not ob.parent:
            ob.parent=parent

def ball(name,loc,size,ma,segments=64,rings=32):
    b.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=loc)
    obj=b.context.active_object
    obj.name=name
    obj.scale=size
    obj.data.materials.append(ma)
    for p in obj.data.polygons:p.use_smooth=True
    return obj
