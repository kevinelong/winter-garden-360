import bpy, math, os, ast, json, random
from pathlib import Path
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector,Matrix
import numpy as np
root=Path(os.environ['ATRIUM_WORK']);base=Path(bpy.data.filepath);assert base.name=='Winter-Garden-Holiday.blend'
sc=bpy.context.scene;original_camera=sc.camera;rng=random.Random(21476)
src=ast.parse((root/'core.py').read_text(encoding='utf-8'))
src.body=[d for d in src.body if isinstance(d,(ast.ClassDef,ast.FunctionDef)) and d.name in {'Batch','objmesh','color','linear','mat','patmat','ray','widthpx','aimed'}]
exec(compile(src,'geometry','exec'))
camz=.89;pitch=.31;F=770
room,trim,lamps,trees,guest,table,stage=[next(c for c in sc.collection.children if c.name.startswith(n)) for n in ('01','02','03','04','05','06','07')]
def col(name,parent):
    c=bpy.data.collections.new(name);parent.children.link(c);return c
newroom=col('South entrance and continuous vaulted roof',room)
joinery=col('Garden windows, panelling and chimneypiece',trim)
furniture=col('Tea salon seating and service',table)
greenery=col('Potted palms and seasonal greens',trees)
newlights=col('South and east lighting',lamps)
def material(prefix):
    return next(m for m in bpy.data.materials if m.name.startswith(prefix))
gold=material('Ormolu | polished');edge=material('Ormolu | burnished');bronze=material('Ormolu | chased')
cream=material('Conservatory finish  |  Paint');cream=cream.node_tree.nodes.get('Principled BSDF') and mat('Joinery | carved ivory','DFC9A1',.05,.36)
linen=material('Breakfast linen');china=material('Porcelain  |');silver=material('Tableware  |');velvet=material('Banquette  |')
stone=patmat('Mantel | serpentine verde antique','203B35','697869',3.5,.26,.18,.065,(2.7,3.0,.55))
stone2=patmat('Mantel | warm veined travertine','B8A98C','E4D6B8',4.2,.36,.05,.05,(1.7,2.2,.53))
wood=patmat('Panelling | quarter-sawn walnut','32231F','77523B',2.1,.345,.095,.038,(7.2,5.5,.24))
darkwood=patmat('Carving | ebonised walnut','211B20','584135',4.7,.32,.13,.045,(3.3,2,.42))
mirror=mat('Silvered plates | mellow antique mirror','C9B99A',.945,.082)
mirror.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.25
YB=13.6;YF=-8.5;XL=ray(267,505,YB)[0];XR=12.35;Z0=ray(480,482,YB)[2];RZ=5.28;RY=3.22;RX=3.28;ZT=Z0+RZ
def xl(y):return XL+.071*(YB-y)
def sidepoint(side,u,d,z):
    if side=='east':return (XR-d,u,z)
    if side=='west':return (xl(u)+d,u,z)
    if side=='south':return (u,YF+d,z)
    return (u,YB-d,z)
def woodframe(b,side,u,z,w,h,d,r,m):
    b.tube([sidepoint(side,u+du,d,z+dz) for du,dz in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]],r,m,7,True)
def localbox(b,side,u0,u1,d0,d1,z0,z1,m):
    ps=[sidepoint(side,u,d,z) for u,d,z in [(u0,d0,z0),(u1,d0,z0),(u1,d1,z0),(u0,d1,z0),(u0,d0,z1),(u1,d0,z1),(u1,d1,z1),(u0,d1,z1)]]
    b.add(ps,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def mat3(x,y,z,a=0,scale=(1,1,1)):
    return Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((*scale,1))
def make_instance(name,mesh,c,matrix):
    ob=bpy.data.objects.new(name,mesh);c.objects.link(ob);ob.matrix_world=matrix;return ob
def proto(b,name):
    ob=b.done(name,furniture);me=ob.data;bpy.data.objects.remove(ob,do_unlink=True);return me
def area(name,p,aim,power,size,colr):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color(colr)
    ob=bpy.data.objects.new(name,data);stage.objects.link(ob);ob.location=p;aimed(ob,aim)
def coords_world(ob):
    data=np.empty(len(ob.data.vertices)*3,dtype=np.float32);ob.data.vertices.foreach_get('co',data)
    mx=np.array(ob.matrix_world);return data.reshape(-1,3)@mx[:3,:3].T+mx[:3,3]
def redefine(ob,worldpts):
    inv=np.array(ob.matrix_world.inverted());local=worldpts@inv[:3,:3].T+inv[:3,3]
    ob.data.vertices.foreach_set('co',local.astype(np.float32).ravel());ob.data.update()
for ob in list(sc.objects):
    if any(x in ob.name.lower() for x in ('walnut screen behind','opposite banquette','cropped neighbour','dining room  |  chair','gallery  |  set dining table')):
        bpy.data.objects.remove(ob,do_unlink=True)
# Draw the existing side coves inward at the south end to meet a real hipped
# end vault. The source photograph looks the other way.
for ob in list(room.objects)+list(trim.objects):
    name=ob.name.lower()
    if not (name.startswith(('left cove','right cove','lantern crown')) or ('ridge beam' in name and not name.startswith('rear'))):continue
    p=coords_world(ob);yy=p[:,1].copy();zz=p[:,2]
    if name.startswith('lantern') or 'ridge beam' in name:retreat=np.ones(len(p))
    else:retreat=np.clip((p[:,0]-xl(yy))/RX if name.startswith('left') else (XR-p[:,0])/RX,0,1)
    shift=RY*retreat*np.clip((-1.0-yy)/(-1.0-YF),0,1);p[:,1]+=shift
    if name.startswith('left'):p[:,0]-=.071*shift
    redefine(ob,p)
for ob in list(room.objects)+list(trim.objects):
    n=ob.name.lower()
    if not(n.startswith('rear') or n.startswith('back wall')):continue
    duplicate=ob.copy();duplicate.data=ob.data.copy();duplicate.name='South | '+ob.name
    newroom.objects.link(duplicate)
    p=coords_world(ob);yy=p[:,1].copy();yy1=YF+YB-yy
    rim=RX*np.clip((YB-yy)/RY,0,1);frac=(p[:,0]-xl(yy)-rim)/(XR-xl(yy)-2*rim);p[:,0]=xl(yy1)+rim+frac*(XR-xl(yy1)-2*rim);p[:,1]=yy1
    redefine(duplicate,p);duplicate.data.flip_normals()
b=Batch();b.box((xl(YF)-.4,YF-.32,-.1),(XR+.32,YF,Z0+.1),stone2);b.done('South | masonry enclosure',newroom)
# The original photograph gradually hands off to the procedural materials at
# its periphery, eliminating a hard texture boundary as the camera turns.
ng=bpy.data.node_groups.get('Gilded conservatory  |  registered surface finish')
if ng:
    nodes=ng.nodes;links=ng.links
    coord=next(n for n in nodes if n.bl_idname=='ShaderNodeCombineXYZ')
    split=nodes.new('ShaderNodeSeparateXYZ');links.new(coord.outputs[0],split.inputs[0])
    def op(typ,a,b):
        node=nodes.new('ShaderNodeMath');node.operation=typ
        for i,v in enumerate([a,b]):
            if isinstance(v,(int,float)):node.inputs[i].default_value=v
            else:links.new(v,node.inputs[i])
        return node.outputs[0]
    x,y=split.outputs[0],split.outputs[1]
    margin=op('MINIMUM',op('MINIMUM',x,op('SUBTRACT',1,x)),op('MINIMUM',y,op('SUBTRACT',1,y)))
    fade=nodes.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP';fade.inputs['From Max'].default_value=.105;links.new(margin,fade.inputs[0])
    mx=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader');orig=mx.inputs[0].links[0].from_socket;links.new(op('MULTIPLY',orig,fade.outputs[0]),mx.inputs[0])
for script in ['turn_fittings.py','turn_saloon.py','turn_people.py','turn_polish.py']:
    print('Building',script,flush=True);exec(compile((root/script).read_text(encoding='utf-8'),script,'exec'),globals())
for im in bpy.data.images:
    if im.packed_file and im.name.startswith(('Courtyard','Side guest')):
        im.filepath='//textures/'+('winter-court.jpg' if im.name.startswith('Courtyard') else 'side-guest.png')
sc.frame_start=1;sc.frame_end=1080;sc.render.fps=30;sc.render.fps_base=1.0
data=original_camera.data.copy();cam=bpy.data.objects.new('Camera | 360-degree breakfast-table pan',data);stage.objects.link(cam)
cam.matrix_world=original_camera.matrix_world.copy();cam.rotation_mode='XYZ';sc.camera=cam
for frame,z in [(1,0),(1081,-2*pi)]:
    cam.rotation_euler=(pi/2+pitch,0,z);cam.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
exec(compile((root/'turn_motion.py').read_text(),'turn_motion','exec'),globals())
for k in range(segments+1):
    t=period*k/segments;cam.rotation_euler.x=pi/2+pitch_key(t)[0];cam.keyframe_insert(data_path='rotation_euler',index=0,frame=1+t)
act=cam.animation_data.action
for layer in act.layers:
    for strip in layer.strips:
        for channelbag in strip.channelbags:
            for fc in channelbag.fcurves:
                for key in fc.keyframe_points:
                    if fc.array_index==2:key.interpolation='LINEAR'
                    else:
                        t,y=key.co;dt=period/segments/3;dy=pitch_key(t-1)[1]*dt
                        key.interpolation='BEZIER';key.handle_left_type='FREE';key.handle_right_type='FREE';key.handle_left=(t-dt,y-dy);key.handle_right=(t+dt,y+dy)
                fc.modifiers.new('CYCLES')
sc.frame_set(1)
sc.render.resolution_x=1440;sc.render.resolution_y=1440;sc.render.resolution_percentage=100
sc.render.image_settings.media_type='VIDEO';sc.render.image_settings.file_format='FFMPEG';sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.filepath='//Winter-Garden-360'
sc.cycles.samples=64;sc.cycles.adaptive_threshold=.025;sc.cycles.device='CPU'
for frame,n in [(1,'Breakfast table'),(271,'Garden windows'),(541,'South entrance'),(811,'Fireside gallery')]:sc.timeline_markers.new(n,frame=frame)
sc['Camera move']='36 seconds at 30 fps. Linear 360-degree pan about a fixed optical centre. Frame 1081 matches frame 1 and stays outside the exported range.'
sc['Unseen architecture']='The south entrance, winter courtyard, west chimneypiece and surrounding dining salon are inferred from the visible historic conservatory.'
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
dest=base.with_name('Winter-Garden-360.blend');bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved',dest.name,'objects',len(sc.objects),flush=True)
