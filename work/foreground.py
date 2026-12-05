photo=bpy.data.images.load(str(ROOT/'portrait-gen.png'));photo.name='Seated woman  |  isolated portrait texture';photo.pack()
pm=bpy.data.materials.new('Portrait  |  camera-mapped photographic colour');pm.use_nodes=True
n=pm.node_tree.nodes;l=pm.node_tree.links
bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.87
im=n.new('ShaderNodeTexImage');im.image=photo;im.interpolation='Linear';im.location=(-620,100)
em=n.new('ShaderNodeEmission');l.new(im.outputs['Color'],em.inputs[0]);em.inputs[1].default_value=.94
l.new(im.outputs['Color'],bs.inputs['Base Color'])
sh=n.new('ShaderNodeMixShader');sh.inputs[0].default_value=.90;l.new(bs.outputs[0],sh.inputs[1]);l.new(em.outputs[0],sh.inputs[2])
al=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');l.new(im.outputs['Alpha'],al.inputs[0]);l.new(tr.outputs[0],al.inputs[1]);l.new(sh.outputs[0],al.inputs[2]);l.new(al.outputs[0],n.get('Material Output').inputs[0])
hair=patmat('Portrait  |  dark chestnut hair','1B1320','40242D',18,.46,.02,.10,(3.5,3.5,.40))
wool=patmat('Portrait  |  black cherry knit','211923','352535',155,.83)
atlas=np.load(ROOT/'portrait-surface.npz')
points=atlas['points']
P=[];UV=[]
for u,v in points:
    yy=np.interp(v,[0,7,56,70,148,195,316,352,450],[391,399,454,472,565,620,768,819,974])
    scale=np.interp(v,[0,145,196,250,450],[1.17,1.17,1.30,1.42,1.46]);cx=np.interp(v,[0,195,450],[525,519,511])
    xx=cx+(u-222)*scale
    def hill(cx,cy,rx,ry):return exp(-((u-cx)/rx)**2-((v-cy)/ry)**2)
    depth=1.095-.132*hill(218,87,76,115)-.055*hill(187,89,20,28)-.032*hill(203,118,31,22)-.058*hill(210,228,62,100)-.081*hill(215,355,153,136)-.045*(hill(74,300,52,90)+hill(365,300,52,90))
    P.append(ray(xx,yy,depth));UV.append((u/450,1-v/450))
FACES=[tuple(map(int,t[::-1])) for t in atlas['triangles']];inds=[0]*len(FACES);edges={}
for face in FACES:
    for a,bb in zip(face,face[1:]+face[:1]):
        k=(min(a,bb),max(a,bb))
        if k in edges:del edges[k]
        else:edges[k]=(a,bb)
N=len(P);backs=[]
for (x,y,z),(u,v) in zip(P,points):
    thick=.022+(.235 if v<187 else .205)*exp(-((u-225)/(77 if v<187 else 154))**4)
    backs.append((x*(y+thick)/y,y+thick,camz+(z-camz)*(y+thick)/y))
for f in FACES.copy():
    FACES.append(tuple(i+N for i in f[::-1]));inds.append(1 if points[f[0],1]<188 else 2)
for a,bb in edges.values():
    FACES.append((bb,a,a+N,bb+N));inds.append(1 if points[a,1]<188 else 2)
portrait=objmesh('Guest  |  contoured portrait relief',P+backs,FACES,[pm,hair,wool],inds,guest,[True]*len(inds),UV+UV)
portrait['Technique']='Front portrait rebuilt from the supplied photograph. Shaped face, shoulders and torso with UV texture and closed relief backing.'
portrait['Viewing angle']='Optimised for the matched dining-table camera.'
del P,FACES

linen=patmat('Breakfast linen  |  warm white damask','D3C8AE','F4E9D2',120,.86,0,.07)
porcelain=mat('Porcelain  |  bone china','F9EBD7',.02,.21)
glass=mat('Stemware  |  clear crystal','FFFDFA',0,.035,0,1);glass.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.46
gt=glass.node_tree;gbs=gt.nodes.get('Principled BSDF');gtp=gt.nodes.new('ShaderNodeBsdfTransparent');gmx=gt.nodes.new('ShaderNodeMixShader');gmx.inputs[0].default_value=.47;gt.links.new(gtp.outputs[0],gmx.inputs[1]);gt.links.new(gbs.outputs[0],gmx.inputs[2]);gt.links.new(gmx.outputs[0],gt.nodes.get('Material Output').inputs[0])
juice=mat('Juice  |  fresh orange','ED7900',0,.34)
jn=juice.node_tree.nodes;jl=juice.node_tree.links;jbs=jn.get('Principled BSDF')
jbs.inputs['Specular IOR Level'].default_value=.21
jco=jn.new('ShaderNodeTexCoord');js=jn.new('ShaderNodeSeparateXYZ');jr=jn.new('ShaderNodeValToRGB')
jr.color_ramp.elements[0].color=(*color('9F4200'),1);jr.color_ramp.elements[1].color=(*color('FFC600'),1)
jr.color_ramp.elements.new(.82).color=(*color('EC8000'),1)
jl.new(jco.outputs['Generated'],js.inputs[0]);jl.new(js.outputs['Z'],jr.inputs[0]);jl.new(jr.outputs[0],jbs.inputs['Base Color'])
jem=jn.new('ShaderNodeEmission');jl.new(jr.outputs[0],jem.inputs[0]);jem.inputs[1].default_value=.78
jmx=jn.new('ShaderNodeMixShader');jmx.inputs[0].default_value=.47;jl.new(jbs.outputs[0],jmx.inputs[1]);jl.new(jem.outputs[0],jmx.inputs[2]);jl.new(jmx.outputs[0],jn.get('Material Output').inputs[0])
juice_top=mat('Juice  |  reflective meniscus','F0AC0B',0,.27,.09)
b=Batch()
xs=np.linspace(-1.1,1.05,38);ys=np.linspace(.12,.858,27)
def clothz(x,y):return .697+.0011*sin(x*22+y*13)+.0007*sin(y*43-x*8)
def cloth_y(x,y):
    # The place setting is on the near edge of a curved dining table.
    q=(y-ys[0])/(ys[-1]-ys[0]);far=.84-.21*exp(-(abs(x)/.135)**4)
    return ys[0]+q*(far-ys[0])
grid(b,[[(x,cloth_y(x,y),clothz(x,y)) for x in xs] for y in ys],linen)
for yy in [ys[0],ys[-1]]:grid(b,[[(x,cloth_y(x,yy)+.005*sin(x*43)*k,clothz(x,yy)-k*.21) for x in xs] for k in (0,.25,.59,1)],linen)
b.done('Dining table  |  damask cloth',table)
def goblet(label,u,top,y,rpx,bottomv,fillv):
    x,_,zt=ray(u,top,y); r=widthpx(rpx,y,top);zb=ray(u,bottomv,y)[2];zf=ray(u,fillv,y)[2];base=.699
    prof=[(0,base),(.68*r,base),(.78*r,base+.0015),(.76*r,base+.003),(.32*r,base+.005),(.08*r,base+.010),(.052*r,zb-.012),(.09*r,zb-.006),(.19*r,zb),(.25*r,zb+.004),(.19*r,zb+.009)]
    hs=zt-zb
    curve=[(.10,.00),(.20,.02),(.39,.066),(.56,.105),(.65,.16),(.704,.225),(.736,.34),(.795,.50),(.86,.68),(.933,.85),(.983,.96),(.997,.994),(1.,1.)]
    wall=[(r*rr,zb+t*hs) for rr,t in curve]
    outer=prof+wall[1:];inner=[(max(0,rr-.00125),h+.0014) for rr,h in wall[::-1]];inner[0]=(r-.00125,zt)
    b=Batch();b.lathe(x,y,prof,glass,96)
    bowl=bpy.data.materials.get('Stemware  |  thin blown bowl')
    if not bowl:
        bowl=glass.copy();bowl.name='Stemware  |  thin blown bowl'
        t=bowl.node_tree;gb=t.nodes.get('Principled BSDF');gt=t.nodes.new('ShaderNodeBsdfTransparent');refl=t.nodes.new('ShaderNodeBsdfGlossy');refl.inputs['Roughness'].default_value=.06
        geo=t.nodes.new('ShaderNodeNewGeometry');dot=t.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';t.links.new(geo.outputs['Normal'],dot.inputs[0]);t.links.new(geo.outputs['Incoming'],dot.inputs[1])
        ab=t.nodes.new('ShaderNodeMath');ab.operation='ABSOLUTE';t.links.new(dot.outputs['Value'],ab.inputs[0])
        inv=t.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;t.links.new(ab.outputs[0],inv.inputs[1])
        edge=t.nodes.new('ShaderNodeMath');edge.operation='POWER';t.links.new(inv.outputs[0],edge.inputs[0]);edge.inputs[1].default_value=8
        reflect=t.nodes.new('ShaderNodeMath');reflect.operation='MULTIPLY_ADD';t.links.new(edge.outputs[0],reflect.inputs[0]);reflect.inputs[1].default_value=.17;reflect.inputs[2].default_value=.016
        thin=t.nodes.new('ShaderNodeMixShader');t.links.new(reflect.outputs[0],thin.inputs[0]);t.links.new(gt.outputs[0],thin.inputs[1]);t.links.new(refl.outputs[0],thin.inputs[2])
        mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.018;t.links.new(thin.outputs[0],mix.inputs[1]);t.links.new(gb.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
    b.lathe(x,y,wall+[(r-.00025,zt+.00035),(r-.00085,zt+.0003)]+inner+[(0,zb+.005)],bowl,96);b.ring(x,y,zt,r-.0005,.00062,glass,96)
    b.done(label+'  |  crystal bowl, stem and foot',table)
    q=Batch();parts=[(0,zb+.005)]+[(max(.0002,r*rr-.00142),zb+t*hs+.00150) for rr,t in curve if zb+t*hs<zf-.002]
    rt=np.interp((zf-zb)/hs,[t for rr,t in curve],[rr*r for rr,t in curve])-.00148
    parts.extend([(rt,zf-.003),(rt+.0002,zf+.0004)])
    q.lathe(x,y,parts,juice,96);q.lathe(x,y,[(rt+.0002,zf+.0004),(rt-.0008,zf-.00015),(rt*.7,zf-.00052),(0,zf-.00055)],juice_top,96)
    q.done(label+'  |  orange juice and meniscus',table)
goblet('Front glass',173,671,.465,86,903,724)
goblet('Second glass',293,714,.69,55,873,751)
goblet('Cropped left glass',-44,774,.445,51,999,829)
def cup(label,x,y,z,r,h):
    b=Batch();b.lathe(x,y,[(0,z),(r*.61,z),(r*.62,z+.004),(r*.79,z+.01),(r*.92,z+h*.43),(r,z+h*.98),(r-.001,z+h),(r-.003,z+h-.001),(r*.89,z+h*.44),(r*.63,z+.011),(0,z+.010)],porcelain,64)
    pts=[(x+r*.91+r*.51*sin(t),y,z+h*.53+h*.29*cos(t)) for t in np.linspace(0,pi,28)];b.tube(pts,.0036,porcelain,8)
    b.done(label,table)
cx,cy,cz=ray(215,874,.73);cup('Bone china  |  breakfast cup',cx,cy,.699,.044,cz-.699)
# Pot and lid reflect the entire hall and the foreground light panels.
px,py,pz=ray(633,893,.555);pr=widthpx(76,py,893)
b=Batch()
prf=[(0,.734),(.72,.734),(.76,.742),(.86,.748),(.91,.758),(.959,pz-.025),(.949,pz-.006),(.995,pz-.003),(1,pz),(.946,pz+.003),(.85,pz+.005)]
b.lathe(px,py,[(r*pr,z) for r,z in prf],silver,96)
b.ring(px,py,pz-.003,pr*.965,.0014,bright,80)
b.done('Silver service  |  polished pot body',table)
b=Batch();lidtop=ray(630,856,py)[2];h=lidtop-pz
b.lathe(px,py,[(pr*r,pz+h*k) for r,k in [(0,.04),(.94,.04),(.98,.11),(.96,.2),(.86,.32),(.79,.43),(.72,.69),(.58,.86),(.35,.93),(.13,1.0),(.04,.98)]],silver,96)
b.ring(px,py,pz+h*.24,pr*.90,.00135,bright,80)
b.lathe(px,py,[(pr*r,lidtop+z) for r,z in [(.15,0),(.15,.002),(.073,.004),(.058,.007),(.12,.01)]],silver,40)
ht=ray(629,815,py)[2]-lidtop
b.ball((px,py,lidtop+ht*.62),(pr*.14,pr*.14,ht*.40),silver,32,18)
b.done('Silver service  |  domed lid and finial',table)
b=Batch();ppts=[(px-pr*(.91+.88*sin(t)**.79),py-.002,pz-.046+.041*cos(t)-.010*sin(t)) for t in np.linspace(.02,pi-.015,52)];b.tube(ppts,[.0038+.0012*sin(t) for t in np.linspace(0,pi,52)],silver,12)
for p in (ppts[0],ppts[-1]):b.ball(p,(.006,.004,.006),silver,16,8)
b.done('Silver service  |  loop handle',table)
# A woven bauble centrepiece, cut off by the photo at lower right.
b=Batch();basket=patmat('Basket  |  split willow','653524','A36C4B',20,.55)
cx,cy,cz=ray(945,929,.64);br=widthpx(65,cy,929)
b.lathe(cx,cy,[(br*.73,.729),(br*.98,cz+.017),(br,cz+.022)],basket,42)
for j in range(15):
    zz=.729+(cz+.02-.729)*j/14
    r=br*(.73+.26*j/14);b.ring(cx,cy,zz,r,.0018,basket,48)
for k in range(40):
    a=k*2*pi/40;b.tube([(cx+br*(.73+.26*t)*cos(a+.05*t),cy+br*(.73+.26*t)*sin(a+.05*t),.728+(cz+.02-.728)*t) for t in np.linspace(0,1,9)],.0016,basket,5)
b.done('Centre ornament  |  woven basket',table)
satins=[patmat('Centre ornaments  |  ruby satin','76172A','AF3040',165,.43,.46,.035),patmat('Centre ornaments  |  merlot satin','441727','762437',160,.47,.40,.035)]
for i,(u,v,r,d,mi) in enumerate([(877,844,40,.625,1),(901,791,42,.614,0),(953,789,36,.637,1),(938,843,37,.603,0),(915,863,34,.62,1),(893,768,21,.665,1)]):
    x,y,z=ray(u,v,d);r=widthpx(r,d,v);b=Batch();b.ball((x,y,z),(r,r,r),satins[mi],36,22);b.done('Centre ornament  |  garnet bauble %02d'%i,table)
b=Batch();sx,sy,sz=ray(880,931,.52);sr=widthpx(31,sy,931)
b.lathe(sx,sy,[(0,.705),(sr*.85,.708),(sr,.712),(sr*.97,sz-.004),(sr,sz),(sr*.92,sz+.004),(sr*.72,sz+.006),(0,sz+.0065)],silver,64)
for i in range(7):
    a=i*2*pi/7;b.ball((sx+sr*.55*cos(a),sy+sr*.55*sin(a),sz+.0065),(.0013,.0013,.00035),bronze,8,4)
b.done('Silver service  |  pepper shaker',table)
# Cropped place settings, chair backs and banquette in the gallery.
velvet=patmat('Banquette  |  burgundy velvet','5B3040','873F4A',80,.78)
for i,(u,v,y,w) in enumerate([(-19,707,1.08,139),(45,806,1.24,104),(341,742,2.55,122),(854,807,2.20,109),(904,807,3.5,112)]):
    x,_,z=ray(u,v,y);r=widthpx(w/2,y,v);b=Batch()
    if i==0:
        other=patmat('Neighbour  |  cropped dark jacket','1D1720','372938',38,.88)
        b.ball((x-.07,y,z-.27),(r*1.42,.15,.32),other,32,20)
    else:
        b.ball((x,y,z-.14),(r,.051,.167),velvet,32,20)
        pts=[(x+1.04*r*cos(t),y-.030,z-.15+.173*sin(t)) for t in np.linspace(-.38,pi+.38,45)];b.tube(pts,.014,bright,8)
    b.done('Dining room  |  '+('cropped neighbour' if i==0 else 'chair %02d'%i),table)
for i,(xx,yy) in enumerate([(2.85,3.6),(-1.50,4.4),(3.95,5.4),(-2.1,8.8),(6.7,9.9)]):
    b=Batch();b.lathe(xx,yy,[(0,.68),(.64,.68),(.64,.716),(.66,.74),(.68,.751),(.66,.758),(0,.76)],linen,64)
    b.lathe(xx,yy,[(.16,0),(.16,.05),(.055,.12),(.055,.71)],oak,24)
    for k in range(4):
        a=pi*.5*k;ax=xx+.42*cos(a);ay=yy+.42*sin(a)
        b.lathe(ax,ay,[(0,.76),(.095,.76),(.104,.765),(.098,.769),(0,.767)],porcelain,32)
    b.done('Gallery  |  set dining table %02d'%i,table)
# Profile of the second diner's sleeve entering the very left edge of frame.
b=Batch();rows=[]
for v,edge in [(663,-11),(669,4),(681,18),(707,32),(739,37),(766,48),(786,62),(808,78),(829,88),(852,91),(878,77),(900,51),(921,24),(931,-8)]:
    ctr=-55.;row=[]
    for a in np.linspace(0,2*pi,49):
        yy=.818-.060*sin(a);row.append(ray(ctr+(edge-ctr)*cos(a),v,yy))
    rows.append(row)
grid(b,rows,other);b.done('Cropped neighbour  |  near shoulder and sleeve',guest)
b=Batch()
for i in range(26):
    u=rng.uniform(-9,19);v=766+.2*u+rng.uniform(-5,5);xx,yy,zz=ray(u,v,.759)
    b.ball((xx,yy,zz),(.00095,.0005,.0006),marbledark,6,4)
b.done('Cropped neighbour  |  cuff stitching',guest)
# The walnut and window behind the camera supply believable dark and light
# vertical reflections on the plated pot. They are ordinary room geometry.
b=Batch()
backwood=patmat('Gallery  |  fumed walnut','251C22','523930',2.5,.38,.15,.05,(3.4,1,.35))
b.box((-4.7,-2.85,-.02),(6.0,-2.67,4.45),backwood)
for i in range(-5,7):
    x=i*.82
    for z in [.79,2.12,3.47]:
        frame=[(x-.35,-2.65,z-.54),(x+.35,-2.65,z-.54),(x+.35,-2.65,z+.54),(x-.35,-2.65,z+.54)]
        b.tube(frame,.033,bronze,8,True)
    if i in [-3,0,4]:
        b.box((x+.12,-2.648,1.23),(x+.36,-2.63,3.25),cream)
b.done('Dining room  |  walnut screen behind the camera',table)
b=Batch();b.box((-.78,-.49,.45),(.49,-.41,1.06),velvet);b.tube([(-.78,-.407,1.06),(.49,-.407,1.06)],.016,oak,10)
b.done('Dining room  |  opposite banquette',table)
b=Batch();xx,yy,zz=ray(510,957,.71);b.lathe(xx,yy,[(0,zz-.004),(.05,zz-.004),(.061,zz-.002),(.064,zz),(.061,zz+.001),(.052,zz-.001),(0,zz-.001)],porcelain,80)
b.done('Bone china  |  foreground side plate',table)
# Chair and seated lower body complete the portion of the scene below the crop.
chair=Batch();gx=.046;gy=1.17
chair.ball((gx,gy,.445),(.265,.22,.055),velvet,38,15)
for dx in (-.195,.195):
    for dy in (-.145,.145):
        chair.tube([(gx+dx*1.12,gy+dy*1.20,.015),(gx+dx*1.035,gy+dy*1.04,.18),(gx+dx,gy+dy,.43)],[.015,.021,.028],oak,12)
    chair.tube([(gx+dx,gy+.12,.43),(gx+dx*1.03,gy+.17,.62),(gx+dx*1.03,gy+.20,.86),(gx+dx*.92,gy+.18,.94)],.021,oak,12)
chair.ball((gx,gy+.18,.792),(.208,.045,.173),velvet,36,20)
chair.done('Guest chair  |  walnut and wine velvet',guest)
trousers=patmat('Portrait  |  charcoal twill','27262B','39343B',170,.78)
shoe=mat('Portrait  |  oxford leather','241D23',.06,.40)
legs=Batch();legs.ball((gx,gy-.025,.525),(.235,.17,.106),trousers,36,17)
for side in (-1,1):
    dx=side*.128;legs.ball((gx+dx,gy-.18,.506),(.107,.21,.082),trousers,32,14)
    legs.tube([(gx+dx,gy-.34,.50),(gx+dx*1.05,gy-.345,.44),(gx+dx*1.07,gy-.308,.31),(gx+dx*1.12,gy-.307,.14),(gx+dx*1.14,gy-.295,.071)],[.078,.084,.071,.054,.045],trousers,28)
    legs.ball((gx+dx*1.14,gy-.352,.051),(.056,.114,.047),shoe,28,12)
legs.done('Seated figure  |  lap, trousers and shoes',guest)
