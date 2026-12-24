"""Project the thirteen bright N1 threads through the animated lens into the wave."""
import bpy
import json
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path

sc=bpy.context.scene
curves=[o for o in sc.objects if o.name.startswith('Electrode threads') and o.active_material.name=='Thin film']
assert len(curves)==13,len(curves)
curves.sort(key=lambda o:o.data.splines[0].points[0].co.y)
data=[]
for frame in range(477,482):
    sc.frame_set(frame)
    rows=[]
    for obj in curves:
        points=[world_to_camera_view(sc,sc.camera,obj.matrix_world@p.co.xyz) for p in obj.data.splines[0].points]
        x,y,z=np.array(points).T
        x=(x-.5)*1920
        y=(y-.5)*1080
        assert min(np.diff(x))>0
        xs=np.arange(-960,961,30)
        ys=np.interp(xs,x,y)
        for i,j,side in ((0,2,xs<x[0]),(-1,-3,xs>x[-1])):
            slope=np.clip((y[j]-y[i])/(x[j]-x[i]),-1,1)
            ys[side]=y[i]+(xs[side]-x[i])*slope
        rows.append(np.round(ys).astype(int).tolist())
    print('Leads at',frame,'heights', np.array(rows)[::6,::16].tolist())
    data.append(rows)
p=Path(__file__).resolve().parents[1]/'assets/threads.js'
p.write_text('window.THREADS = '+json.dumps(data,separators=(',',':'))+';\n')
