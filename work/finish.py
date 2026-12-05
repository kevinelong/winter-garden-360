from mathutils.bvhtree import BVHTree
from mathutils import Vector
arch=[ob for col in [room,trim] for ob in col.objects if ob.type=='MESH']
tex=bpy.data.images.load(str(ROOT/'atrium-finish.png'));tex.name='Conservatory  |  restored decorative surface colour';tex.pack()
# The visibility atlas keeps architectural detail attached to the first
# visible surface. Moving a column reveals the underlying wall finish.
verts=[];tris=[]
for ob in arch:
    me=ob.data;me.calc_loop_triangles();nn=len(me.vertices);nt=len(me.loop_triangles)
    vv=np.empty(nn*3,dtype=np.float32);me.vertices.foreach_get('co',vv);vv=vv.reshape(-1,3)
    tt=np.empty(nt*3,dtype=np.int32);me.loop_triangles.foreach_get('vertices',tt);tt=tt.reshape(-1,3)
    tris.extend((tt+len(verts)).tolist());verts.extend(vv.tolist())
    z=vv[:,2]-camz;y=vv[:,1]
    ray_attr=me.attributes.new('Original camera rays','FLOAT_VECTOR','POINT')
    rays=np.stack((vv[:,0]*F/960,(-y*sin(pitch)+z*cos(pitch))*F/960,y*cos(pitch)+z*sin(pitch)),axis=1)
    ray_attr.data.foreach_set('vector',rays.astype(np.float32).ravel())
BV=BVHTree.FromPolygons(verts,tris,all_triangles=True);del verts,tris
size=640;depth=np.ones((size,size,4),dtype=np.float32);origin=Vector((0,0,camz))
for row in range(size):
    ty=((row+.5)/size-.5)*960/F;vy0=cos(pitch)-ty*sin(pitch);vz0=sin(pitch)+ty*cos(pitch)
    for ix in range(size):
        tx=((ix+.5)/size-.5)*960/F
        hit,normal,index,dist=BV.ray_cast(origin,Vector((tx,vy0,vz0)),85.)
        if hit:
            val=min(1.,(hit.y*cos(pitch)+(hit.z-camz)*sin(pitch))/32)
            depth[row,ix,:3]=val
del BV
dim=bpy.data.images.new('Conservatory  |  projection visibility',width=size,height=size,alpha=False,float_buffer=True)
dim.colorspace_settings.name='Non-Color';dim.pixels.foreach_set(depth.ravel())
dim.filepath_raw=str(ROOT/'visibility.exr');dim.file_format='OPEN_EXR';dim.save();dim.pack()
del depth
ng=bpy.data.node_groups.new('Gilded conservatory  |  registered surface finish','ShaderNodeTree')
ng.interface.new_socket(name='Base material',in_out='INPUT',socket_type='NodeSocketShader')
strength=ng.interface.new_socket(name='Photographic detail',in_out='INPUT',socket_type='NodeSocketFloat');strength.default_value=.965;strength.min_value=0;strength.max_value=1
ng.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
nodes=ng.nodes;links=ng.links
gi=nodes.new('NodeGroupInput');go=nodes.new('NodeGroupOutput');gi.location=(260,-320);go.location=(1080,80)
a=nodes.new('ShaderNodeAttribute');a.attribute_name='Original camera rays';a.location=(-880,200)
sep=nodes.new('ShaderNodeSeparateXYZ');sep.location=(-680,200);links.new(a.outputs['Vector'],sep.inputs[0])
def mathnode(op,v1,v2,x,y,label=''):
    n=nodes.new('ShaderNodeMath');n.operation=op;n.location=(x,y);n.label=label
    for i,val in enumerate((v1,v2)):
        if isinstance(val,(int,float)):n.inputs[i].default_value=val
        else:links.new(val,n.inputs[i])
    return n.outputs[0]
uvs=[]
for j in (0,1):
    q=mathnode('DIVIDE',sep.outputs[j],sep.outputs[2],-490,430-155*j)
    uvs.append(mathnode('ADD',q,.5,-305,430-155*j))
cc=nodes.new('ShaderNodeCombineXYZ');cc.location=(-110,390);links.new(uvs[0],cc.inputs[0]);links.new(uvs[1],cc.inputs[1])
imc=nodes.new('ShaderNodeTexImage');imc.image=tex;imc.extension='CLIP';imc.location=(80,520);imc.label='Ornamental finish';links.new(cc.outputs[0],imc.inputs[0])
imz=nodes.new('ShaderNodeTexImage');imz.image=dim;imz.extension='CLIP';imz.interpolation='Closest';imz.location=(80,155);imz.label='Source-camera visibility';links.new(cc.outputs[0],imz.inputs[0])
cz=mathnode('MULTIPLY',imz.outputs[0],32,270,155)
margin=mathnode('ADD',cz,.18,425,155)
front=mathnode('LESS_THAN',sep.outputs['Z'],margin,565,100)
positive=mathnode('GREATER_THAN',sep.outputs['Z'],.1,-480,-40)
gate=mathnode('MULTIPLY',front,positive,705,80)
gate=mathnode('MULTIPLY',gate,imc.outputs['Alpha'],705,-60)
gate=mathnode('MULTIPLY',gate,gi.outputs[1],710,-230)
em=nodes.new('ShaderNodeEmission');em.location=(550,505);em.inputs[1].default_value=.99;links.new(imc.outputs['Color'],em.inputs[0])
mx=nodes.new('ShaderNodeMixShader');mx.location=(905,110);links.new(gate,mx.inputs[0]);links.new(gi.outputs[0],mx.inputs[1]);links.new(em.outputs[0],mx.inputs[2]);links.new(mx.outputs[0],go.inputs[0])
registered={}
for ob in arch:
    for slot in ob.material_slots:
        m=slot.material
        if m not in registered:
            mm=m.copy();mm.name='Conservatory finish  |  '+m.name
            tree=mm.node_tree;out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL');prev=out.inputs['Surface'].links[0].from_socket
            g=tree.nodes.new('ShaderNodeGroup');g.node_tree=ng;g.label='Adjust photographic detail';g.location=(out.location.x,out.location.y)
            out.location.x+=280;tree.links.new(prev,g.inputs[0]);tree.links.new(g.outputs[0],out.inputs[0]);registered[m]=mm
        slot.material=registered[m]
