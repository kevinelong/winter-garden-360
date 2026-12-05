import bpy, os, json
from pathlib import Path
sc=bpy.context.scene
base=Path(bpy.data.filepath)
assert base.name=='Winter-Garden-Holiday.blend'
assert all(i.packed_file for i in bpy.data.images if i.filepath and i.type!='RENDER_RESULT')
roots={c.name:c for c in sc.collection.children}
fixtures=next(c for c in roots.values() if c.name.startswith('03'))
trees=next(c for c in roots.values() if c.name.startswith('04'))
assert len(fixtures.children)==12 and len(trees.children)==2
for c in fixtures.children:
    assert any(o.type=='LIGHT' for o in c.all_objects) and any(o.type=='MESH' for o in c.all_objects)
for c in trees.children:
    sprigs=next(o for o in c.all_objects if 'Shoot instances' in o)
    assert sprigs['Shoot instances']>1500 and sprigs.modifiers[0].type=='NODES'
    assert sum('round glass bauble' in o.data.name or 'fluted drop' in o.data.name for o in c.all_objects if o.type=='MESH')>35
assert sc.camera and sc.render.resolution_x==1920 and sc.render.resolution_y==1920
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
if any(d.use for d in pref.devices):sc.cycles.device='GPU'
if os.environ.get('HOLIDAY_PROOF'):
    sc.cycles.samples=24;sc.render.resolution_percentage=75
    sc.render.filepath=str(Path(os.environ['ATRIUM_WORK'])/'holiday-proof.png')
else:sc.render.filepath=str(base.with_suffix('.png'))
bpy.ops.render.render(write_still=True)
print('Verified',json.dumps({'file':str(base),'bytes':base.stat().st_size,'render':sc.render.filepath,'objects':len(sc.objects),'fixtures':len(fixtures.children),'trees':[(c.name,len(c.all_objects)) for c in trees.children],'packed_images':sum(bool(i.packed_file) for i in bpy.data.images)}),flush=True)
