"""blender -b -P button.py -- out_dir scale samples frame[,frame...]"""
import bpy,json,math,sys,os
from mathutils import Matrix,Vector
D=os.path.dirname(os.path.abspath(__file__));J=json.load(open(D+'/cameras.json'));S=J['shape']
out,scale,samples,frames=sys.argv[sys.argv.index('--')+1:][:4];frames=[int(x) for x in frames.split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
R1,Rc,Rb=S['R1'],S['R1']*S['kc'],S['R1']*S['kb'];h=J['frames'][str(frames[0])]['h'];z1=-h[0];z2=z1-h[1];z3=z2-h[2]
def mat(n,**k):
  m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
  for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
  return m
red=mat('red',Base_Color=(.42,.0015,.008,1),Roughness=.22,Specular_IOR_Level=.75,Coat_Weight=.6,Coat_Roughness=.12)
steel=mat('steel',Base_Color=(.86,.85,.83,1),Metallic=1.,Roughness=.16)
def arc(cx,cz,r,a0,a1,n=8):return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def lathe(name,prof,m,n=256):
  v=[];f=[]
  for r,z in prof:
    for i in range(n):a=2*math.pi*i/n;v.append((S['ox']+r*math.cos(a),S['oy']+r*math.sin(a),z))
  for k in range(len(prof)-1):
    for i in range(n):j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
  f.append(tuple(reversed(range(n))));f.append(tuple((len(prof)-1)*n+i for i in range(n)))
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(m)
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False);return o
b=.05
cap=lathe('cap',[(R1,z1-.05)]+arc(R1-b,-b,b,0,90),red)
c=.03;lathe('collar',[(Rc,z2-.02)]+arc(Rc-c,z1-c,c,0,90),steel)
c=.012;lathe('base',[(Rb-c,z3)]+arc(Rb-c,z3+c,c,-90,0,4)[1:]+arc(Rb-c,z2-c,c,0,90,4),steel)
v=[];f=[]
for s in J['stars']:
  n=len(s);k=len(v);v+=[(x,y,.1) for x,y in s]+[(x,y,-.042) for x,y in s]
  f+=[tuple(range(k,k+n)),tuple(reversed(range(k+n,k+2*n)))]+[(k+i,k+n+i,k+n+(i+1)%n,k+(i+1)%n) for i in range(n)]
me=bpy.data.meshes.new('stars');me.from_pydata(v,[],f);cut=bpy.data.objects.new('stars',me);sc.collection.objects.link(cut);me.materials.append(red)
bpy.context.view_layer.objects.active=cut;cut.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
mo=cap.modifiers.new('b','BOOLEAN');mo.object=cut;mo.operation='DIFFERENCE';mo.solver='EXACT';cut.hide_render=True;cut.hide_viewport=True
for o in list(sc.objects):
  if o.type=='MESH' and o is not cut:
    if o is cap:
      bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='b')
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(25))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_width=36
sc.render.engine='CYCLES';sc.cycles.samples=int(samples);sc.cycles.use_denoising=True
sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('THREADS','8'));sc.render.film_transparent=True;sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=int(scale)
sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='16'
sys.path.insert(0,D);import lighting
for fr in frames:
  F=J['frames'][str(fr)];cam.lens=F['f']/1920*36
  R=Matrix(F['R']);C=-(R.transposed()@Vector(F['t']));M=(Matrix(((1,0,0),(0,-1,0),(0,0,-1)))@R).transposed().to_4x4()
  M.translation=C;co.matrix_world=M
  lighting.setup(bpy,sc,F['shot'],fr,co)
  sc.render.filepath=f'{out}/{fr:04d}.exr';bpy.ops.render.render(write_still=True)
