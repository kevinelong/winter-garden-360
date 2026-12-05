import os,time
from pathlib import Path
started=time.time()
root=Path(os.environ['ATRIUM_WORK'])
for filename in ['core.py','architecture.py','fixtures.py','trees.py','foreground.py','finish.py']:
    print('Building',filename,flush=True)
    exec(compile((root/filename).read_text(encoding='utf-8'),str(root/filename),'exec'),globals())
    print('Built',filename,round(time.time()-started,1),flush=True)
sc.world=bpy.data.worlds.new('Warm morning ambient');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(*color('E4E1D9'),1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.16
light('Sky  |  diffuse atrium light',(2.2,4.8,8.2),(2,5,0),1300,6.0,'FFF0D4')
light('Sky  |  rear lantern',(3,11.0,8.6),(3,12,1.7),920,4.7,'FFE6C0')
light('Window  |  long reflected strip',(-2.3,1.30,3.0),(.15,.6,.85),74,.83,'FFF1D8','RECTANGLE',2.7)
light('Window  |  opposite reflection',(2.9,1.6,2.6),(.08,.6,.80),110,.9,'F7FAFF','RECTANGLE',2.4)
light('Softbox  |  front bounce',(-.3,-1.2,2.1),(0,.8,.95),26,1.42,'FFEBD5')
light('Gallery  |  warm left wash',(-2.7,7.2,3.5),(-3.0,8,5.1),255,2.7,'FFCD88','RECTANGLE',.72)
light('Gallery  |  gilt frieze wash',(2.2,11.9,3.1),(2.1,13.3,5.0),330,4.5,'FFCC8E','RECTANGLE',.68)
sc.render.engine='CYCLES';sc.cycles.samples=112;sc.cycles.use_denoising=True;sc.cycles.preview_samples=12;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.022
sc.cycles.max_bounces=9;sc.cycles.transmission_bounces=7;sc.cycles.transparent_max_bounces=6;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=4
sc.render.resolution_x=960;sc.render.resolution_y=960;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.film_transparent=False;sc.render.filepath='//Winter-Garden.png'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.fps=24
comp=bpy.data.node_groups.new('Optics  |  practical-light halation','CompositorNodeTree')
sc.compositing_node_group=comp;comp.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
source=comp.nodes.new('CompositorNodeRLayers');source.location=(-320,0)
glare=comp.nodes.new('CompositorNodeGlare');glare.location=(-50,0);glare.label='Subtle glow around practical lights'
glare.inputs['Type'].default_value='Fog Glow';glare.inputs['Threshold'].default_value=1.7;glare.inputs['Strength'].default_value=.17;glare.inputs['Size'].default_value=.26
outnode=comp.nodes.new('NodeGroupOutput');outnode.location=(220,0)
comp.links.new(source.outputs['Image'],glare.inputs['Image']);comp.links.new(glare.outputs['Image'],outnode.inputs['Image'])
sc['Reconstruction']='A square, table-height reconstruction of the supplied holiday breakfast photograph. The portrait is a UV-textured relief. The architecture, chandeliers, evergreens, glassware, silver and other table pieces are modeled geometry.'
sc['Scale']='Meters. Camera aimed 17.76 degrees above the table.'
sc.unit_settings.system='METRIC'
# Give each feature a useful local origin when moving it in the 3D view.
for ob in list(sc.objects):
    if ob.type!='MESH':continue
    bounds=np.array([tuple(v) for v in ob.bound_box]);ctr=Vector(tuple((bounds.min(axis=0)+bounds.max(axis=0))*.5))
    if ctr.length>.001:
        from mathutils import Matrix
        ob.data.transform(Matrix.Translation(-ctr));ob.location=ctr
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.region_3d.view_camera_zoom=3
        a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.shading.type='MATERIAL';a.spaces.active.shading.use_scene_lights=True;a.spaces.active.shading.use_scene_world=True
        a.spaces.active.region_3d.view_distance=5
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.packed_file:
        ext=Path(im.filepath).suffix
        im.filepath='//textures/'+('portrait.png' if im==photo else ('conservatory-detail.png' if im==tex else 'projection-visibility.exr'))
sc.cycles.device='CPU'
dest=OUT/'Winter-Garden.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved scene',len(sc.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'polygons',flush=True)
pref=bpy.context.preferences.addons['cycles'].preferences
try:
    pref.compute_device_type='OPTIX';pref.get_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in pref.devices):sc.cycles.device='GPU'
    print('Render devices:',[(d.name,d.type,d.use) for d in pref.devices],flush=True)
except Exception as e:print(str(e),flush=True)
sc.render.resolution_percentage=int(os.environ.get('ATRIUM_PREVIEW','55'))
sc.cycles.samples=int(os.environ.get('ATRIUM_SAMPLES','12'))
sc.render.filepath=str(root/'proof.png')
bpy.ops.render.render(write_still=True)
print('Render verified',sc.render.filepath,round(time.time()-started,1),flush=True)
if os.environ.get('ATRIUM_ARCH_PROOF'):
    for col in [guest,table,evergreen]:col.hide_render=True
    for ob in lamps.objects:
        if ob.type=='MESH':ob.hide_render=True
    sc.render.resolution_percentage=100;sc.cycles.samples=16;sc.render.filepath=str(root/'atrium-architecture.png')
    bpy.ops.render.render(write_still=True)
