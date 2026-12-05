"""Revise the actual saved scene. All new component dimensions are in metres."""
import ast
import bpy, math, os, random, time, json
from pathlib import Path
from math import sin, cos, pi, exp, sqrt
from mathutils import Vector, Matrix, Euler
import numpy as np

root=Path(os.environ['ATRIUM_WORK'])
base=Path(bpy.data.filepath)
assert base.name=='Winter-Garden.blend'
sc=bpy.context.scene
camz=.89;pitch=.31;F=770
src=ast.parse((root/'core.py').read_text(encoding='utf-8'))
helpers={'color','linear','mat','patmat','objmesh','Batch','ray','widthpx'}
src.body=[d for d in src.body if isinstance(d,(ast.FunctionDef,ast.ClassDef)) and d.name in helpers]
exec(compile(src,'existing_scene_mesh_helpers','exec'))
lamps,trees,table=[next(c for c in sc.collection.children if c.name.startswith(k)) for k in ('03','04','06')]
for ob in list(lamps.objects)+list(trees.objects)+[o for o in table.objects if o.name.startswith('Centre ornament')]:
    bpy.data.objects.remove(ob,do_unlink=True)
def collection(name,parent):
    c=bpy.data.collections.new(name);parent.children.link(c);return c
def pivot(label,c,where):
    ob=bpy.data.objects.new(label,None);c.objects.link(ob);ob.location=where;ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.075
    return ob
def parent_world(ob,parent):
    ob.parent=parent;ob.matrix_parent_inverse=Matrix.Translation(-parent.location)
def finish_batch(b,name,c,parent=None):
    ob=b.done(name,c)
    if parent:
        origin=Vector(parent.location)
        ob.data.transform(Matrix.Translation(-origin));ob.parent=parent
    return ob
def lamp(name,pos,power,tint,r,c,parent=None):
    data=bpy.data.lights.new(name,'POINT');data.energy=power;data.color=color(tint);data.shadow_soft_size=r
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);ob.location=pos
    if parent: parent_world(ob,parent)
    return ob
def bezier(ctrl,num=16):
    a,b,c,d=np.asarray(ctrl,float)
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in np.linspace(0,1,num)]
def axis_ring(b,center,ax,by,rx,ry,tube,m,n=24):
    p=np.array(center);ax=np.array(ax);by=np.array(by)
    b.tube([p+ax*rx*cos(t)+by*ry*sin(t) for t in np.linspace(0,2*pi,n,endpoint=False)],tube,m,6,True)
def leaf(b,spine,width,normal,m,vein=None):
    pts=np.asarray(spine);normal=np.asarray(normal);tang=np.gradient(pts,axis=0)
    sides=np.cross(tang,normal);sides/=np.maximum(1e-10,np.linalg.norm(sides,axis=1)[:,None]);vs=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1);w=max(.008,sin(pi*t)**.78)*(1+.09*sin(t*6*pi))*width
        vs.extend([p+sides[i]*w,p+normal*w*.47,p-sides[i]*w])
    fs=[(j*3+k,j*3+k+1,(j+1)*3+k+1,(j+1)*3+k) for j in range(len(pts)-1) for k in (0,1)]
    b.add(vs,fs,m)
    if vein:b.tube([vs[k] for k in range(1,len(vs),3)],width*.069,vein,5)
def facet(b,p,rad,high,m,s=8,off=0):
    x,y,z=p;vs=[]
    for h,r,tw in [(-1,.05,.35),(-.48,.76,.35),(-.12,1,0),(.15,.98,0),(.65,.59,.40),(1,.12,.40)]:
        for i in range(s):
            a=off+(i+tw)*2*pi/s
            vs.append((x+rad*r*cos(a),y+rad*r*sin(a),z+high*h))
    fs=[]
    for j in range(5):
        for i in range(s):
            a=j*s+i;bb=j*s+(i+1)%s;c=bb+s;d=a+s
            fs.extend([(a,bb,c),(a,c,d)])
    fs.extend([tuple(reversed(range(s))),tuple(range(5*s,6*s))]);b.add(vs,fs,m)
def hot_glass(name,outer,inner,strength):
    m=mat(name,outer,.02,.19,.08,.12);tree=m.node_tree
    facing=tree.nodes.new('ShaderNodeLayerWeight');facing.inputs['Blend'].default_value=.40
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(*color(inner),1);ramp.color_ramp.elements[1].color=(*color(outer),1)
    tree.links.new(facing.outputs['Facing'],ramp.inputs[0]);bs=tree.nodes.get('Principled BSDF')
    tree.links.new(ramp.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=strength
    return m
gold=mat('Ormolu | polished high points','D9AC65',.83,.23)
bronze=patmat('Ormolu | chased bronze recesses','513026','9C6345',28,.32,.73,.08)
edge=mat('Ormolu | burnished bead edge','F0C783',.86,.17)
chain=mat('Suspension | aged gilded iron','6A4636',.78,.31)
crystal=mat('Cut crystal | colourless lead glass','FFF9EB',.025,.064,0,.95)
champ=mat('Cut crystal | champagne facets','FBE1A0',.10,.10,.035,.76)
spark=mat('Cut crystal | reflected lamplight','FFF0C0',.25,.105,.48,.5)
milk=hot_glass('Opaline shades | opal and amber','E3AB5A','FFF2CA',2.25)
bulb=hot_glass('Candle lamps | ivory flame','FFB740','FFF7D1',6.8)
ceramic=mat('Candle sleeves | antique ivory enamel','E6CBA3',.10,.37)
for script in ('holiday_lamps.py','holiday_trees.py','holiday_table.py'):
    print('Building',script,flush=True)
    exec(compile((root/script).read_text(encoding='utf-8'),script,'exec'),globals())
sc['Holiday revision']='Rebuilt basket chandeliers, opal gallery pendants, gilded wall lights, both decorated firs and the table centrepiece from the reference photograph.'
bpy.ops.outliner.orphans_purge(do_recursive=True)
sc.render.filepath='//Winter-Garden-Holiday.png'
sc.render.resolution_x=1920;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
sc.cycles.samples=160;sc.cycles.adaptive_threshold=.018
if sc.compositing_node_group:
    for node in sc.compositing_node_group.nodes:
        if node.bl_idname=='CompositorNodeGlare':
            node.inputs['Strength'].default_value=.23;node.inputs['Threshold'].default_value=1.55;node.inputs['Size'].default_value=.30
bpy.context.preferences.filepaths.save_version=0
dest=base.with_name('Winter-Garden-Holiday.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved',dest.name,len(sc.objects),'objects',flush=True)
