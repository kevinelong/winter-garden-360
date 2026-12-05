from mathutils import Quaternion
needles=[mat('Balsam fir | '+nm,h,0,rough) for nm,h,rough in [
    ('shaded needles','18372B',.61),('deep forest','214334',.60),('blue green','31553D',.56),
    ('fresh growth','4F704C',.53),('silvery underside','668067',.57)]]
bark=patmat('Balsam fir | fissured bark','382921','73644B',17,.82,.02,.14,(2.5,2.5,.35))
twigmat=mat('Balsam fir | olive twigs','4C4D32',.03,.69)
wiremat=mat('Fairy string | forest green cord','263329',.18,.55)
tin=mat('Tree trim | antique silver lametta','D2C9AC',.90,.22)
oldgold=mat('Tree trim | pale gold bead','CEAC72',.82,.22)
bulbglass=[hot_glass('Fairy lamps | '+n,d,h,e) for n,d,h,e in [
    ('ivory','FDC382','FFF8DE',6.5),('amber','D99042','FFE4A1',5.1),('warm white','F5DEBB','FFFFF1',8.2)]]
def place_mesh(name,mesh,c,parent,world,rotation=None,scale=(1,1,1)):
    ob=bpy.data.objects.new(name,mesh);c.objects.link(ob);ob.location=Vector(world)-parent.location;ob.parent=parent
    ob.scale=scale
    if rotation is not None:ob.rotation_euler=rotation
    return ob
def store_mesh(b,name):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(b.v,[],b.f);mesh.update()
    for m in b.m:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',np.asarray(b.ids,dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth',np.asarray(b.sm,dtype=bool))
    return mesh
def along_x(direction,roll):
    v=Vector(direction).normalized();q=v.to_track_quat('X','Z')@Quaternion((1,0,0),roll)
    return tuple(q.to_euler())

# Each reusable shoot has a central twig and lateral growth carrying curved,
# pointed needles. Geometry Nodes instance the shoots at modeled branch tips.
sprig_lib=bpy.data.collections.new('Botanical source | twelve balsam fir shoots')
for si in range(12):
    rnd=random.Random(231+si);b=Batch()
    def tuft(start,end,gauge,count,shade):
        start=np.array(start);end=np.array(end);vec=end-start
        across=np.array([-vec[1],vec[0],0.]);across/=np.linalg.norm(across)
        forward=vec/np.linalg.norm(vec);up=np.cross(forward,across);vs=[[] for _ in needles];faces=[[] for _ in needles]
        for k in range(count):
            t=(.1+k)/(count+.4);axis=start+vec*t
            for side in (-1,1):
                a=rnd.uniform(.03,1.07)
                d=across*side*cos(a)+up*sin(a)+forward*rnd.uniform(.29,.70)
                length=gauge*(.55+.48*sin(t*pi)**.5)*rnd.uniform(.74,1.17)
                tip=axis+d*length;mid=axis+(tip-axis)*.55+up*length*.095
                width=np.cross(d,up);width/=max(.01,np.linalg.norm(width));width*=length*rnd.uniform(.042,.060)
                mi=rnd.choices(range(5),weights=([4,6,3,1,1] if shade==0 else [1,3,6,4,2]))[0]
                v=vs[mi];f=faces[mi];i=len(v)
                v.extend((axis,mid-width,mid+up*length*.033,mid+width,tip));f.extend([(i,i+1,i+2),(i,i+2,i+3),(i+1,i+4,i+2),(i+2,i+4,i+3)])
        for mi in range(5):
            if vs[mi]:b.add(vs[mi],faces[mi],needles[mi])
        b.tube([start,(start+end)/2+up*.008,end],[gauge*.077,gauge*.045,gauge*.009],twigmat,5)
    apex=(1,rnd.uniform(-.08,.08),rnd.uniform(.025,.14))
    tuft((0,0,0),apex,.118,30,si%2)
    for k in range(7):
        t=.055+k*.116
        for side in (-1,1):
            width=(.28*(1-t)+.033)*rnd.uniform(.78,1.22)
            base0=(t,apex[1]*t,apex[2]*t)
            end0=(t+.17+.10*(1-t),apex[1]*t+side*width,apex[2]*t+rnd.uniform(-.05,.08))
            tuft(base0,end0,.074+.039*(1-t),rnd.randint(10,15),si%2)
    b.done('Balsam shoot %02d'%(si+1),sprig_lib)

g=bpy.data.node_groups.new('Fir foliage | instance modeled shoots','GeometryNodeTree')
g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
n=g.nodes;l=g.links;inp=n.new('NodeGroupInput');inp.location=(-520,230);out=n.new('NodeGroupOutput');out.location=(380,180)
coll=n.new('GeometryNodeCollectionInfo');coll.location=(-520,40);coll.inputs['Collection'].default_value=sprig_lib
coll.inputs['Separate Children'].default_value=True;coll.inputs['Reset Children'].default_value=True
ins=n.new('GeometryNodeInstanceOnPoints');ins.location=(80,180);ins.inputs['Pick Instance'].default_value=True
l.new(inp.outputs[0],ins.inputs['Points']);l.new(coll.outputs['Instances'],ins.inputs['Instance']);l.new(ins.outputs['Instances'],out.inputs[0])
for ix,(attr,typ,slot) in enumerate([('shoot_variant','INT','Instance Index'),('shoot_rotation','FLOAT_VECTOR','Rotation'),('shoot_scale','FLOAT_VECTOR','Scale')]):
    nd=n.new('GeometryNodeInputNamedAttribute');nd.data_type=typ;nd.inputs['Name'].default_value=attr;nd.location=(-250,95-ix*160);l.new(nd.outputs['Attribute'],ins.inputs[slot])
def leaf_cloud(name,records,c,parent):
    coords=[tuple(Vector(p)-parent.location) for p,rot,scale,ix in records]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(coords,[],[]);mesh.update()
    for attr,typ,fld,ast in [('shoot_rotation','FLOAT_VECTOR','vector',[r[1] for r in records]),('shoot_scale','FLOAT_VECTOR','vector',[r[2] for r in records]),('shoot_variant','INT','value',[r[3] for r in records])]:
        a=mesh.attributes.new(attr,typ,'POINT');a.data.foreach_set(fld,np.asarray(ast,dtype=np.int32 if typ=='INT' else np.float32).ravel())
    ob=bpy.data.objects.new(name,mesh);c.objects.link(ob);ob.parent=parent
    mod=ob.modifiers.new('Individual fir shoots','NODES');mod.node_group=g
    ob['Shoot instances']=len(records);return ob

orn_pal=[('Garnet','A51D32',.61,.202),('Midnight red','6E1931',.58,.24),('Cobalt','104EAD',.73,.15),
 ('Peacock blue','187B99',.69,.185),('Antique gold','C79847',.78,.22),('Silver','C8C5B8',.91,.16),('Champagne pearl','DCC69E',.47,.253)]
orn_mesh=[]
for mi,(nm,h,metal,rgh) in enumerate(orn_pal):
    mm=mat('Tree ornaments | '+nm,h,metal,rgh);bs=mm.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.31;bs.inputs['Coat Roughness'].default_value=.14
    for shape in range(2):
        b=Batch()
        if shape==0:b.ball((0,0,0),(1,1,1),mm,32,19);H=1
        else:
            H=1.41;vs=[];fs=[];nseg=40
            for j in range(25):
                t=j/24;h0=-H+2*H*t;rr=sin(pi*t)**(.73 if t>.5 else .91)*(.72+.20*t)
                for i in range(nseg):
                    a=2*pi*i/nseg;rad=rr*(1+.052*cos(10*a+2.5*t))
                    vs.append((rad*cos(a),rad*sin(a),h0))
            for j in range(24):
                for k in range(nseg):fs.append((j*nseg+k,j*nseg+(k+1)%nseg,(j+1)*nseg+(k+1)%nseg,(j+1)*nseg+k))
            b.add(vs,fs,mm,True)
        cap=.21 if shape==0 else .16
        b.lathe(0,0,[(cap*.87,H*.958),(cap,H*.971),(cap,H+.062),(cap*.88,H+.104),(.005,H+.104)],gold,24)
        b.ring(0,0,H+.068,cap,.011,edge,24)
        for k in range(9):
            a=k*2*pi/9;b.tube([(cap*cos(a),cap*sin(a),H+.044),(cap*cos(a),cap*sin(a),H-.06)],[.013,.009],edge,5)
        axis_ring(b,(0,0,H+.194),(1,0,0),(0,0,1),.076,.107,.013,chain,18)
        orn_mesh.append(store_mesh(b,nm+(' | round glass bauble' if shape==0 else ' | fluted drop')))

def fir(label,tipx,tipv,depth,basez,radius,seed):
    rnd=random.Random(seed);x,y,top=ray(tipx,tipv,depth);H=top-basez
    c=collection(label,trees);P=pivot(label+' | assembly',c,(x,y,basez))
    branch_group=collection(label+' | foliage',c);orn_group=collection(label+' | hanging ornaments',c);light_group=collection(label+' | fairy lights and garland',c)
    stems=Batch();string=Batch();lights=Batch();bling=Batch();all_shoots=[];tips=[]
    stems.lathe(x,y,[(H*.036,basez),(H*.040,basez+.025),(H*.030,basez+H*.25),(.020,basez+.84*H),(.003,top)],bark,23)
    layers=max(21,round(H*8.2))
    for tier in range(layers):
        frac=(tier+.15)/layers
        nz=.105+.878*frac
        n=max(6,round(14.5*(1-frac)**.30))
        for k in range(n):
            ang=tier*2.39996+2*pi*k/n+rnd.uniform(-.18,.18)
            rad=radius*(1-frac)**.84*rnd.uniform(.79,1.13)
            h=basez+H*(nz+rnd.uniform(-.022,.022)*(1-frac*.68));bend=rnd.uniform(-.16,.16);drop=rnd.uniform(.11,.31)
            def tip(t):
                a=ang+bend*t
                return np.array((x+rad*t*cos(a),y+rad*t*sin(a),h+rad*(-drop*t-.12*sin(pi*t)+.12*t**4)))
            points=[tuple(tip(t)) for t in np.linspace(.015,1,12)]
            stems.tube(points,np.linspace(max(.003,rad*.013),.0021,12),twigmat,6)
            for j in range(10):
                t=.095+.083*j+rnd.uniform(-.014,.014)
                for side in (-1,1):
                    a=ang+bend*t+side*rnd.uniform(.67,1.13)
                    length=(.39-.17*t)*rad*rnd.uniform(.88,1.22)+.018
                    zdir=rnd.uniform(-.41,.22)+.20*t
                    rot=along_x((cos(a),sin(a),zdir),rnd.uniform(-.59,.59))
                    all_shoots.append((tip(t),rot,(length,length*rnd.uniform(.75,1.20),length),rnd.randrange(12)))
            a=ang+bend;length=.33*rad+.028
            all_shoots.append((tip(.76),along_x((cos(a),sin(a),rnd.uniform(.05,.44)),rnd.uniform(-.40,.40)),(length,)*3,rnd.randrange(12)))
            if .04<frac<.98:tips.append((tip(1),frac,ang))
    for j in range(13):
        off=j*2.39996;t=j/13;L=H*.045*(1-.78*t)
        all_shoots.append(((x,y,top-H*.037*(1-t)),along_x((.42*cos(off),.42*sin(off),1),off),(L,)*3,rnd.randrange(12)))
    finish_batch(stems,label+' | trunk and woody branches',branch_group,P);leaf_cloud(label+' | balsam shoots',all_shoots,branch_group,P)
    # Hang ornaments at actual branch tips. A short hook takes each cap back
    # to its chosen branch and keeps the lower baubles under their foliage.
    rnd.shuffle(tips);sites=[]
    for pos,frac,az in tips:
        if any(np.linalg.norm(pos-p)<H*.036 for p in sites):continue
        sites.append(pos)
        mi=rnd.choices(range(7),[24,10,23,6,12,17,8])[0]
        shape=1 if rnd.random()<.16 else 0;radius0=H*rnd.uniform(.0082,.0175)*(1-.35*frac)
        if mi in (0,2) and rnd.random()<.35:radius0*=1.25
        size=radius0;hs=(1 if shape==0 else 1.41)
        shift=np.array((cos(az),sin(az),0))*H*.005
        center=pos+shift-np.array((0,0,size*(hs+.30)+H*rnd.uniform(.002,.011)))
        ob=place_mesh(label+' | '+orn_pal[mi][0]+' %03d'%len(sites),orn_mesh[mi*2+shape],orn_group,P,center,(rnd.uniform(-.055,.055),rnd.uniform(-.07,.07),rnd.uniform(0,2*pi)),(size,)*3)
        string.tube([pos,pos+shift*.6+np.array((0,0,-.006)),center+np.array((0,0,size*(hs+.25)))],H*.00027,chain,4)
        if len(sites)>round(66*H):break
    # Irregular sag and small bulbs give the strings the rhythm of hand dressing.
    for si,(turns,phase) in enumerate([(8.7,.42),(7.45,2.37),(5.15,4.91)]):
        path=[]
        for j,t in enumerate(np.linspace(.016,.989,675)):
            a=2*pi*turns*t+phase+.09*sin(29*t+si)
            rr=radius*(1-t)**.84*(1.035+.063*sin(3*a+.4)+.037*sin(5*a))
            zz=basez+H*(.105+.88*t)-H*(.014+.009*sin(si+17*t))*(.5+.5*sin(a*2.6+si))
            p=np.array((x+rr*cos(a),y+rr*sin(a),zz));path.append(p)
            if j%(4 if si==2 else 3)==0 and rnd.random()>.035:
                sz=H*rnd.uniform(.0013,.00265)*(1-.18*t);sgn=rnd.choice([-1,1])
                end=p+np.array((sz*1.5*cos(a),sz*1.5*sin(a),sgn*sz))
                lights.tube([p,end],sz*.52,wiremat,6);lights.ball(end,(sz*.78,sz*.78,sz*1.22),rnd.choices(bulbglass,[5,2,4])[0],8,5)
        string.tube(path,.00067*H,wiremat,5)
    for strand,(turns,phase) in enumerate([(4.1,.9),(3.6,3.6)]):
        prev=None
        for t in np.linspace(.07,.93,750):
            a=t*2*pi*turns+phase;rr=radius*(1-t)**.84*(.99+.036*cos(a*3))
            zz=basez+H*(.095+.88*t)-H*.030*(.5+.5*cos(3*a+.4))
            p=np.array((x+rr*cos(a),y+rr*sin(a),zz))
            if prev is not None and np.linalg.norm(p-prev)<H*.0044:continue
            prev=p;sz=H*rnd.uniform(.0008,.0018);bling.ball(p,(sz,sz,sz),oldgold if strand==0 else tin,6,4,True)
    # A sprinkling of silver tinsel among the needles catches the practical lights.
    for p,frac,az in tips[:int(H*24)]:
        for k in range(rnd.randint(2,5)):
            a=az+rnd.uniform(-.9,.9);d=H*rnd.uniform(.010,.026)
            q=p+np.array([d*.20*cos(a),d*.20*sin(a),.002]);vs=[]
            twist=rnd.uniform(0,pi)
            for t in np.linspace(0,1,7):
                q0=q+np.array((d*.18*cos(a)*sin(pi*t),d*.18*sin(a)*sin(pi*t),-d*t))
                w=d*.014;v=np.array([w*cos(twist+t*4),w*sin(twist+t*4),0]);vs.extend([q0+v,q0-v])
            bling.add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)],tin)
    for B,nm in [(string,'Light cords and ornament hangers'),(lights,'Hand-strung warm fairy lamps'),(bling,'Beaded garlands and silver tinsel')]:finish_batch(B,label+' | '+nm,light_group,P)
    for j,t in enumerate((.22,.44,.69,.86)):
        a=-pi/2+(.62 if j%2 else -.75);rr=radius*(1-t)**.84*.76
        lamp(label+' | reflected fairy lights %d'%j,(x+rr*cos(a),y+rr*sin(a),basez+H*(.11+.88*t)),H*H*.42*(1-.35*t),'FFD5A1',H*.047,light_group,P)
    P['Hanging ornaments']=len(sites)
fir('Window Christmas fir',938,358,6.82,.035,1.32,1774)
fir('Gallery Christmas fir',780,564,8.52,.030,.78,1335)
