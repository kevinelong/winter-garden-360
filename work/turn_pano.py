import bpy,os,json,math
from pathlib import Path
sc=bpy.context.scene
root=Path(os.environ['ATRIUM_WORK'])
sc.frame_set(1);animated=sc.camera
cam=animated.copy();cam.data=animated.data.copy();cam.animation_data_clear();cam.name='Capture | stationary optical centre';sc.collection.objects.link(cam)
cam.parent=None;cam.location=animated.matrix_world.translation;cam.rotation_mode='XYZ';cam.rotation_euler=(math.pi/2,0,0)
cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR';cam.data.dof.use_dof=False;sc.camera=cam
sc.render.engine='CYCLES';prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
final=os.environ.get('ATRIUM_PASS')=='master'
cam.data.latitude_min=math.radians(-25) if final else -math.pi/2
cam.data.latitude_max=math.radians(65) if final else math.pi/2
sc.render.resolution_x=9216 if final else 2880;sc.render.resolution_y=2304 if final else 1440
sc.cycles.samples=160 if final else 20;sc.cycles.adaptive_threshold=.019 if final else .05
sc.render.resolution_percentage=100;sc.render.film_transparent=False;sc.render.image_settings.media_type='IMAGE';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
sc.render.filepath=str(root/('turn-'+os.environ.get('ATRIUM_PASS','survey')+'.png'))
if final and 'ATRIUM_SECTOR' in os.environ:
    sector=int(os.environ['ATRIUM_SECTOR']);num=8;pad=64
    tex_width=9216;span=tex_width//num
    heading=((sector+.5)/num-.5)*2*math.pi
    cam.rotation_euler.z=-heading
    half=(span*.5+pad)/tex_width*2*math.pi
    cam.data.longitude_min=-half;cam.data.longitude_max=half
    sc.render.resolution_x=span+2*pad;sc.cycles.samples=80;sc.cycles.adaptive_threshold=.027
    sc.render.filepath=str(root/('turn-sector-%02d.png'%sector))
print('Panoramic render',sc.render.filepath,flush=True)
bpy.ops.render.render(write_still=True)
print('Finished',Path(sc.render.filepath).stat().st_size,flush=True)
