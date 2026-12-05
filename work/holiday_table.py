center_group=collection('Table centrepiece | willow, pine and garnet glass',table)
bx,by,bz=ray(950,929,.641);bottom=.699
basket_r=widthpx(68,by,929);rim=ray(950,876,by)[2]
P=pivot('Table centrepiece | assembly',center_group,(bx,by,bottom))
willow=[patmat('Willow weave | '+nm,c1,c2,150,.58,.025,.038,(1,1,.4)) for nm,c1,c2 in [
    ('chestnut','43291E','784D34'),('honey brown','65402B','946444'),('umber','43271E','61402B')]]
weave=Batch()
def radius_at(t):return basket_r*(.76+.27*t-.035*t*t)
for j in range(26):
    t=(j+.5)/26;z=bottom+(rim-bottom)*t;vs=[]
    for k in range(289):
        a=2*pi*k/288
        r=radius_at(t)+.00092*cos(22*a+j*pi)
        vs.extend([(bx+(r+dr)*cos(a),by+(r+dr)*sin(a),z+dz) for dr,dz in [(-.00015,-.00143),(.00058,-.00103),(.00063,.0010),(-.00015,.00140)]])
    weave.add(vs,[(i*4+j0,i*4+j0+1,(i+1)*4+j0+1,(i+1)*4+j0) for i in range(288) for j0 in range(3)],willow[j%3],True)
for k in range(44):
    a=k*2*pi/44;pts=[]
    for t in np.linspace(0,1,65):
        r=radius_at(t)-.00090*cos(t*26*pi+k*pi);pts.append((bx+r*cos(a),by+r*sin(a),bottom+(rim-bottom)*t))
    weave.tube(pts,.00118,willow[k%3],6)
for q in range(3):
    pts=[]
    for a in np.linspace(0,2*pi,530,endpoint=False):
        phase=a*66+q*2*pi/3;r=radius_at(1)+.0015*cos(phase);pts.append((bx+r*cos(a),by+r*sin(a),rim+.00145*sin(phase)))
    weave.tube(pts,.00115,willow[q],6,True)
weave.lathe(bx,by,[(0,bottom),(.76*basket_r,bottom),(.77*basket_r,bottom+.0026),(0,bottom+.0026)],willow[0],60)
finish_batch(weave,'Centrepiece | handwoven willow basket',center_group,P)
def satin_mat(nm,c,rough):
    m=mat('Table ornaments | '+nm,c,.52,rough);tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Coat Weight'].default_value=.16;bs.inputs['Coat Roughness'].default_value=.255
    ns=tree.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=285;ns.inputs['Detail'].default_value=2
    rr=tree.nodes.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].color=(rough-.036,)*3+(1,);rr.color_ramp.elements[1].color=(rough+.044,)*3+(1,)
    tree.links.new(ns.outputs['Fac'],rr.inputs[0]);tree.links.new(rr.outputs[0],bs.inputs['Roughness'])
    return m
satins=[satin_mat('deep crimson satin','741F33',.405),satin_mat('burgundy satin','481528',.445),satin_mat('wine lacquer','641A32',.35)]
for i,(u,v,r,d,mi,rx,ry,rz) in enumerate([(877,843,40,.629,1,.27,-1.02,.12),(900,791,40,.614,0,-.18,-.65,.25),(951,792,35,.645,1,.17,.84,1.2),(943,841,38,.615,2,.59,.74,.51),(914,865,32,.627,1,1.12,.11,.73),(896,767,21,.671,2,-1.04,.33,.43)]):
    x,y,z=ray(u,v,d);sz=widthpx(r,d,v);b=Batch();b.ball((0,0,0),(1,1,1),satins[mi],56,32)
    b.lathe(0,0,[(.144,.986),(.184,.995),(.184,1.076),(.155,1.102),(.008,1.102)],bronze,28)
    b.ring(0,0,1.073,.176,.014,gold,28)
    for k in range(12):
        a=k*pi/6;b.tube([(.181*cos(a),.181*sin(a),1.067),(.184*cos(a),.184*sin(a),.993)],.009,edge,5)
    axis_ring(b,(0,0,1.185),(1,0,0),(0,0,1),.07,.093,.011,bronze,22)
    place_mesh('Centrepiece | '+['crimson','burgundy','wine'][mi]+' bauble %d'%(i+1),store_mesh(b,'Satin glass %d'%i),center_group,P,(x,y,z),(-abs(rx)-.47,ry*.46,rz*.28),(sz,)*3)
# Long pine needles tied behind the large baubles create the loose foreground
# silhouette at the right edge of the source photograph.
spray=Batch();rnd=random.Random(3902)
for si,(u,v,d,n) in enumerate([(979,505,.691,24),(924,589,.708,20),(888,666,.683,16),(997,595,.682,20),(961,543,.709,22)]):
    start=Vector(ray(954+si*2,874-si*3,.665+si*.003));end=Vector(ray(u,v,d));delta=end-start
    path=[start+delta*float(t)+Vector((.012*sin(t*pi)*(1 if si%2 else -1),.014*sin(t*pi),.009*sin(t*pi))) for t in np.linspace(0,1,n)]
    spray.tube(path,np.linspace(.00155,.00042,n),twigmat,6)
    for j in range(4,n):
        t=j/n;grow=(path[j]-path[j-1]).normalized();horizontal=np.array((1.,0,0));across=np.cross(grow,horizontal);across/=np.linalg.norm(across);side=np.cross(grow,across)
        for k in range(10):
            a=k*.628+j*2.39+rnd.uniform(-.20,.20);direction=across*cos(a)+side*sin(a)
            for needle in range(2):
                length=rnd.uniform(.023,.054)*(1-.38*t);along=rnd.uniform(.22,.73)
                chord=length*(direction+np.asarray(grow)*along);chord[2]+=.0065
                p=np.array(path[j]);tangent=np.cross(direction,np.asarray(grow));vs=[];w=rnd.uniform(.00033,.00061)
                for f in [0,.28,.65,1]:
                    mid=p+chord*f;mid[2]+=.008*sin(pi*f)-.006*f*f
                    ww=w*(1-.97*f);vs.extend([mid-tangent*ww,mid+tangent*ww])
                spray.add(vs,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],needles[rnd.choices([0,1,2,3],[4,6,4,1])[0]],True)
finish_batch(spray,'Centrepiece | long-needle pine sprays',center_group,P)
