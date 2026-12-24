import sys,os,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from optics import *
import starlight
args=sys.argv[sys.argv.index('--')+1:]
take=args[0]
frame_list=[i for spec in args[1].split(',') for i in (range(*[int(a) for a in spec.split(':')]) if ':' in spec else [int(spec)])]
width=int(os.getenv('WIDTH','960'));samples=int(os.getenv('SAMPLES','14'))
sc=scene(samples,0)
sc.cycles.adaptive_threshold=.010 if width>1200 else .045
sc.cycles.max_bounces=7
sc.cycles.transparent_max_bounces=6
sc.cycles.sample_clamp_indirect=5
sc.cycles.sample_clamp_direct=55
sc.render.resolution_x=width;sc.render.resolution_y=int(width*9/16)
sc.render.image_settings.quality=99
sc.cycles.seed=2056
sc.cycles.use_animated_seed=False
sc.render.film_transparent=os.getenv('ALPHA')=='1'
if sc.render.film_transparent:
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.compression=10
dest=ROOT/'output'/os.getenv('JOB',take)
dest.mkdir(exist_ok=True,parents=True)
sc.render.fps=25
sc.render.motion_blur_shutter=.49
cam_data=b.data.cameras.new('Probe 96 mm');cam=b.data.objects.new('Probe',cam_data)
sc.collection.objects.link(cam);sc.camera=cam
cam_data.dof.use_dof=True;cam_data.dof.aperture_blades=9;cam_data.clip_start=.01;cam_data.clip_end=3400
world=sc.world.node_tree.nodes['Background']
world.inputs[0].default_value=(.714,.782,1,1);world.inputs[1].default_value=.146
def studio_set(style):
    bright=style=='porcelain'
    world.inputs[1].default_value=.034
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.42
    key=area((-35,35,28),(0,0,1),23600,57,12,(1,.855,.681))
    rim=area((45,16,14),(0,2,0),21400,8,59,(.56,.777,1))
    side=area((-43,-19,-1),(-8,-8,0),21800,30,9,(1,.543,.286))
    card=area((14,-41,44),(0,0,0),7500,63,21,(.69,.821,1))
    edge=area((4,29,-15),(0,0,0),10300,48,23,(.83,.891,1))
    if style in ('cinema','porcelain'):
        side.data.energy=34300 if style=='cinema' else 22100
        side.data.color=(1,.49,.17)
        key.data.size=29
        key.data.size_y=6
        edge.data.energy=36000
        edge.data.size_y=5
        card.data.size=31
        card.data.size_y=5
        card.data.color=(.78,.908,1)
        rim.data.size=3.4
        rim.data.color=(.494,.768,1)
    if bright:area((-14,-8,55),(0,0,0),4800,59,59,(.95,.96,1))
    bg=solid('Gobo','7f8f9a',.002,.82)
    nt=bg.node_tree;n=nt.nodes
    xy=n.new('ShaderNodeTexCoord').outputs['Object']
    x,y,z=separate(nt,xy)
    i=calc(nt,'ADD',.5,calc(nt,'ADD',calc(nt,'MULTIPLY',x,.004),calc(nt,'MULTIPLY',y,.012)))
    if style=='cinema':stops=[(0,'050809'),(.15,'080e12'),(.44,'10181f'),(.61,'14252c'),(.83,'536f78'),(.97,'182931'),(1,'192834')]
    elif style=='noir':stops=[(0,'11202c'),(.2,'24353e'),(.57,'536373'),(.73,'939999'),(.92,'aea997'),(1,'6b695d')]
    elif bright:stops=[(0,'82776c'),(.23,'b9ada0'),(.56,'e6decf'),(.74,'fff7e4'),(.92,'ede5d1'),(1,'d6d4c7')]
    else:stops=[(0,'171e26'),(.15,'30404c'),(.485,'5a747f'),(.756,'cbd0c7'),(.94,'c2b69f'),(1,'a89985')]
    shade=ramp(nt,i,stops)
    shade=mix(nt,shade,noise(nt,xy,.21,5),.102,'MULTIPLY')
    shade=mix(nt,shade,noise(nt,xy,10,6),.135,'MULTIPLY')
    emission=n.new('ShaderNodeEmission');nt.links.new(shade,emission.inputs['Color'])
    emission.inputs['Strength'].default_value=1.82 if bright else .87
    nt.links.new(emission.outputs[0],n['Material Output'].inputs['Surface'])
    backdrop=box(0,0,-75,1400,1400,.2,bg,0)
    if take=='stamp':backdrop.visible_camera=False
    backdrop.visible_diffuse=False;backdrop.visible_glossy=False;backdrop.visible_shadow=False
    return key,rim,card,edge

def view(f,xyz,field,angles,fstop=.094,focus=0,roll=0,lens=95):
    distance=field*lens/36
    key_transform(body,f,(0,0,0),[m.radians(v) for v in angles])
    key_transform(cam,f,Vector(xyz)+Vector((0,0,distance)),(0,0,m.radians(roll)))
    cam_data.lens=lens;cam_data.dof.focus_distance=distance+focus;cam_data.dof.aperture_fstop=fstop
    cam_data.keyframe_insert('lens',frame=f)
    for name in ['focus_distance','aperture_fstop']:cam_data.dof.keyframe_insert(name,frame=f)


if take in ('board','tweezers','last','stamp'):
    starlight.materials()
    body=root_object('StarlightEye v2')
    starlight.substrate()
    starlight.components()
    for part in list(sc.objects):
        if part not in (body,cam) and not part.parent:part.parent=body
    package=root_object('IMX585')
    package.parent=body
    starlight.sensor()
    for part in list(sc.objects):
        if part not in (body,cam) and not part.parent:part.parent=package
    key,rim,card,edge=studio_set(os.getenv('SET','noir'))
    exec((ROOT/'shots.py').read_text())
    assert cam.parent is None and all(p.parent is None for p in sc.objects if p.type=='LIGHT')
else:
    body=root_object(take)
    exec((ROOT/'tabletop.py').read_text())
    exec((ROOT/(take+'.py')).read_text())
setlinear()
sc.frame_start=min(frame_list);sc.frame_end=max(frame_list)
print('OBJECTS',len(sc.objects),'FRAMES',len(frame_list),flush=True)
if os.getenv('SAVE'):
    bpy=b
    for i in b.data.images:
        if i.source=='FILE' and not i.packed_file:
            i.pack()
            assert i.packed_file is not None,i.name
    b.ops.wm.save_as_mainfile(filepath=str(dest/(take+'.blend')),compress=True)
for frame in frame_list:
    p=dest/(f'{frame:04d}'+('.png' if sc.render.film_transparent else '.jpg'))
    if p.exists() and os.getenv('SKIP'):continue
    t=time.time();sc.frame_set(frame);sc.render.filepath=str(p)
    b.ops.render.render(write_still=True)
    print('SHOT',take,frame,round(time.time()-t,3),flush=True)
