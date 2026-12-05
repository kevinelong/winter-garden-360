import bpy
from pathlib import Path
import json
sc=bpy.context.scene
fn=Path(bpy.data.filepath)
assert fn.name=='Winter-Garden.blend' and sc.camera and sc.render.engine=='CYCLES'
assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(960,960,100)
images=[im for im in bpy.data.images if im.source=='FILE']
assert len(images)>=2 and all(im.packed_file and im.packed_file.size>0 for im in images)
assert all(im.packed_file for im in bpy.data.images if im.filepath and im.type!='RENDER_RESULT')
assert len(sc.collection.children)==7
assert all(any(o.type=='MESH' for o in c.objects) for c in list(sc.collection.children)[:6])
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
if any(d.use for d in pref.devices):sc.cycles.device='GPU'
sc.render.filepath=str(fn.with_suffix('.png'));bpy.ops.render.render(write_still=True)
print('VERIFIED',json.dumps({'blender':bpy.app.version_string,'objects':len(sc.objects),'mesh_objects':sum(o.type=='MESH' for o in sc.objects),'scene_bytes':fn.stat().st_size,'render_bytes':fn.with_suffix('.png').stat().st_size,'textures':[(im.name,im.packed_file.size) for im in bpy.data.images if im.packed_file]}),flush=True)
