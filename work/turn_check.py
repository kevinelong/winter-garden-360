import bpy,math,json,os,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
p=Path(os.environ['ATRIUM_WORK']);exec(compile((p/'turn_motion.py').read_text(),'turn_motion','exec'),globals())
sc=bpy.context.scene;cam=sc.camera;assert cam and cam.animation_data.action
assert sc.frame_start==1 and sc.frame_end==1080 and sc.render.fps==30 and sc.render.fps_base==1
assert sc.render.resolution_x==sc.render.resolution_y==1440 and sc.render.is_movie_format
files=[i for i in bpy.data.images if i.filepath and i.type!='RENDER_RESULT'];assert len(files)>=5 and all(i.packed_file for i in files)
delta=0;images=[];sc.frame_set(1);anchor=cam.matrix_world.copy()
for idx in [0,1,17,67,119,135,194,270,359,540,731,810,1030,1079,1080]:
    sc.frame_set(1+idx);rot=Matrix.Rotation(-2*math.pi*idx/period,3,'Z')@Matrix.Rotation(math.pi/2+pitch_at(idx),3,'X')
    err=float(np.max(np.abs(np.array(cam.matrix_world.to_3x3())-np.array(rot))))
    delta=max(delta,err);assert (cam.matrix_world.translation-anchor.translation).length<.000001
assert delta<.0001,delta
assert np.max(np.abs(np.array(anchor)-np.array(cam.matrix_world)))<.00001
sc.frame_set(1)
room=next(c for c in sc.collection.children if c.name.startswith('01'))
V=[];T=[]
for ob in room.all_objects:
    if ob.type!='MESH':continue
    mesh=ob.data;mesh.calc_loop_triangles()
    vv=np.empty(len(mesh.vertices)*3,dtype='float32');mesh.vertices.foreach_get('co',vv);mx=np.array(ob.matrix_world)
    vv=vv.reshape(-1,3)@mx[:3,:3].T+mx[:3,3]
    ff=np.empty(len(mesh.loop_triangles)*3,dtype='int32');mesh.loop_triangles.foreach_get('vertices',ff)
    T.extend((ff.reshape(-1,3)+len(V)).tolist());V.extend(vv.tolist())
bvh=BVHTree.FromPolygons(V,T,all_triangles=True);miss=[];count=0
for az in range(0,360,2):
    a=math.radians(az)
    for el in range(-88,89,2):
        e=math.radians(el);vec=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
        count+=1
        if bvh.ray_cast(anchor.translation,vec,80)[0] is None:miss.append((az,el))
print('Shell rays',count,'uncovered:',miss[:50],len(miss),flush=True)
assert not miss,'The architectural shell has holes'
print('VERIFIED PROJECT',json.dumps({'file':bpy.data.filepath,'objects':len(sc.objects),'camera_samples_max_error':delta,'packed_images':[i.name for i in files],'enclosure_rays':count,'loop_frames':sc.frame_end}),flush=True)
