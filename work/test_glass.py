import bpy, os
from pathlib import Path
sc=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.samples=12;sc.render.resolution_percentage=65
sc.render.use_border=True;sc.render.use_crop_to_border=True;sc.render.border_min_x=0.05;sc.render.border_max_x=.37;sc.render.border_min_y=0;sc.render.border_max_y=.34
root=Path(os.environ['ATRIUM_WORK'])
m=next(m for m in bpy.data.materials if m.name.startswith('Stemware'));t=m.node_tree
bs=t.nodes.get('Principled BSDF');out=t.nodes.get('Material Output');tr=t.nodes.new('ShaderNodeBsdfTransparent');mix=t.nodes.new('ShaderNodeMixShader');t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(bs.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs[0])
for fac,name in [(0,'no'),(.18,'thin'),(.55,'half')]:
    mix.inputs[0].default_value=fac;sc.render.filepath=str(root/('glass-'+name+'.png'));bpy.ops.render.render(write_still=True)
