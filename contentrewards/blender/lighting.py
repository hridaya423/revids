import os
def setup(bpy,sc,shot,fr,cam):
  vl=sc.view_layers[0]
  if os.environ.get('GEO'):
    vl.use_pass_normal=True;vl.use_pass_position=True;vl.use_pass_material_index=True
    for i,n in enumerate(('red','steel')):bpy.data.materials[n].pass_index=i+1
    sc.render.image_settings.media_type='MULTI_LAYER_IMAGE';sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.cycles.use_denoising=False
