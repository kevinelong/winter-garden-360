import bpy, math, random, os, sys
from math import sin, cos, pi, exp, sqrt
from mathutils import Vector
from pathlib import Path
import numpy as np

ROOT = Path(os.environ['ATRIUM_WORK'])
OUT = ROOT.parent / 'outputs'
OUT.mkdir(exist_ok=True)
rng = random.Random(1932)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = 'Winter Garden  |  Holiday breakfast'
def collection(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
room = collection('01   •   Conservatory shell and gilded vault')
trim = collection('02   •   Colonnade, doors and plasterwork')
lamps = collection('03   •   Crystal chandeliers and pendants')
evergreen = collection('04   •   Decorated fir trees')
guest = collection('05   •   Seated portrait')
table = collection('06   •   Breakfast table and silver service')
stage = collection('07   •   Camera and illumination')
def linear(x):
    return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
def color(h):
    h=h.lstrip('#')
    return tuple(linear(int(h[i:i+2],16)/255) for i in (0,2,4))
def mat(name,h,metal=0,rough=.45,glow=0,trans=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color(h),1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color(h),1)),('Metallic',metal),('Roughness',rough),('Transmission Weight',trans),('Emission Color',(*color(h),1)),('Emission Strength',glow)]:
        bs.inputs[k].default_value=v
    return m
def patmat(name,h1,h2,scale,rough=.55,metal=0,bump=.12,stretch=(1,1,1)):
    m=mat(name,h1,metal,rough); n=m.node_tree.nodes; l=m.node_tree.links
    tc=n.new('ShaderNodeTexCoord'); v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=scale;ns.inputs['Detail'].default_value=4;ns.inputs['Roughness'].default_value=.68;ns.inputs['Distortion'].default_value=.9
    ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.23;ramp.color_ramp.elements[0].color=(*color(h1),1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(*color(h2),1)
    l.new(tc.outputs['Object'],v.inputs[0]);l.new(v.outputs[0],ns.inputs['Vector']);l.new(ns.outputs['Fac'],ramp.inputs[0]);bs=n.get('Principled BSDF');l.new(ramp.outputs[0],bs.inputs['Base Color'])
    bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.012;l.new(ns.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs[0],bs.inputs['Normal'])
    return m
cream=mat('Paint  |  old ivory enamel','E8D4AA',.08,.32)
gold=mat('Gilding  |  champagne leaf','C4974E',.76,.255)
bright=mat('Trim  |  polished pale gold','EECE88',.82,.19)
bronze=mat('Ironwork  |  aged bronze','6A493B',.68,.31)
wallmat=patmat('Plaster  |  warm limestone','C8A47F','F1DABD',1.8)
panel=mat('Raised panels  |  peach stone','DBB48E',.05,.5)
marble=patmat('Scagliola  |  rose marble','AC8072','E7D0B6',2.9,.27,.12,.08,(2.7,2.7,.68))
marbledark=patmat('Capitals  |  burnished umber','633F36','AB795B',6,.31,.45)
opal=mat('Lamps  |  warm opaline glass','FFF0C8',.02,.2,2.3)
flame=mat('Lamps  |  tungsten filaments','FFE2A1',0,.28,6)
crystal=mat('Pendalogues  |  lead crystal','FFEDC6',.03,.075,.025,.89)
silver=mat('Tableware  |  silver plate','E5DADB',.965,.12)
def objmesh(name,V,F,M,idx,C,smooth=None,uv=None):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update()
    ob=bpy.data.objects.new(name,mesh);C.objects.link(ob)
    for m in M:mesh.materials.append(m)
    if idx:mesh.polygons.foreach_set('material_index',np.asarray(idx,dtype=np.int32))
    if smooth is not None:mesh.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype=bool))
    if uv is not None:
        tex=mesh.uv_layers.new(name='Portrait UV')
        for p in mesh.polygons:
            for j in p.loop_indices:tex.data[j].uv=uv[mesh.loops[j].vertex_index]
    return ob
class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.ids=[];self.m=[];self.sm=[]
    def add(self,verts,faces,m,smooth=False):
        ofs=len(self.v);self.v.extend(verts)
        if m not in self.m:self.m.append(m)
        ix=self.m.index(m)
        for f in faces:self.f.append(tuple(i+ofs for i in f));self.ids.append(ix);self.sm.append(smooth)
    def done(self,name,c):
        return objmesh(name,self.v,self.f,self.m,self.ids,c,self.sm)
    def box(self,a,b,m):
        x,y,z=a;X,Y,Z=b
        self.add([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def tube(self,points,r,m,s=7,closed=False):
        pp=np.array(points,dtype=float)
        if len(pp)<2:return
        dirs=np.roll(pp,-1,axis=0)-np.roll(pp,1,axis=0)
        if not closed:dirs[0]=pp[1]-pp[0];dirs[-1]=pp[-1]-pp[-2]
        dirs/=np.maximum(np.linalg.norm(dirs,axis=1)[:,None],1e-9)
        ref=np.tile([0.,1.,0.],(len(pp),1))
        if np.max(np.abs(dirs[:,1]))>.96:ref[:]=[0.,0.,1.]
        if np.max(np.abs(np.sum(ref*dirs,axis=1)))>.98:ref[:]=[1.,.31,.14]
        a=np.cross(dirs,ref);a/=np.maximum(np.linalg.norm(a,axis=1)[:,None],1e-9);b=np.cross(dirs,a)
        th=np.arange(s)*2*pi/s
        rad=np.broadcast_to(np.asarray(r),(len(pp),))
        verts=pp[:,None,:]+rad[:,None,None]*(a[:,None,:]*np.cos(th)[None,:,None]+b[:,None,:]*np.sin(th)[None,:,None])
        n=len(pp);fs=[(j*s+k,j*s+(k+1)%s,((j+1)%n)*s+(k+1)%s,((j+1)%n)*s+k) for j in range(n if closed else n-1) for k in range(s)]
        self.add(verts.reshape(-1,3).tolist(),fs,m,True)
    def lathe(self,x,y,prof,m,s=48,smooth=True):
        vs=[(x+r*cos(2*pi*i/s),y+r*sin(2*pi*i/s),z) for r,z in prof for i in range(s)]
        fs=[(j*s+i,j*s+(i+1)%s,(j+1)*s+(i+1)%s,(j+1)*s+i) for j in range(len(prof)-1) for i in range(s)]
        self.add(vs,fs,m,smooth)
    def ball(self,p,scale,m,s=12,n=7,faceted=False):
        x,y,z=p;a,b,c=scale
        vs=[(x+a*sin(pi*j/n)*cos(2*pi*i/s),y+b*sin(pi*j/n)*sin(2*pi*i/s),z-c*cos(pi*j/n)) for j in range(n+1) for i in range(s)]
        fs=[(j*s+i,j*s+(i+1)%s,(j+1)*s+(i+1)%s,(j+1)*s+i) for j in range(n) for i in range(s)]
        self.add(vs,fs,m,not faceted)
    def ring(self,x,y,z,r,t,m,n=48):
        self.tube([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)],t,m,6,True)
def grid(b,rows,m,smooth=True):
    w=len(rows[0]);b.add([p for row in rows for p in row],[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(rows)-1) for i in range(w-1)],m,smooth)
F=770; pitch=.31; camz=.89
def ray(u,v,y):
    a=(480-v)/F; f=cos(pitch)-a*sin(pitch)
    return ((u-480)*y/(F*f),y,camz+y*(sin(pitch)+a*cos(pitch))/f)
def widthpx(n,y,v):
    return ray(480+n,v,y)[0]
def aimed(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
camdata=bpy.data.cameras.new('Matched portrait lens  |  57°')
camera=bpy.data.objects.new('Camera  |  across the breakfast table',camdata);stage.objects.link(camera)
camera.location=(0,0,camz);aimed(camera,(0,cos(pitch),camz+sin(pitch)));camdata.lens=F*36/960;camdata.clip_start=.025;camdata.clip_end=120;sc.camera=camera
def light(name,p,focus,energy,size,tint,shape='DISK',sy=None):
    data=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,data);stage.objects.link(ob);ob.location=p;aimed(ob,focus)
    data.energy=energy;data.color=color(tint);data.shape=shape;data.size=size
    if sy and shape=='RECTANGLE':data.size_y=sy
    return ob
def pointlight(name,p,energy,tint,r):
    data=bpy.data.lights.new(name,'POINT');ob=bpy.data.objects.new(name,data);lamps.objects.link(ob);ob.location=p;data.energy=energy;data.color=color(tint);data.shadow_soft_size=r
