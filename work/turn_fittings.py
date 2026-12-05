court=bpy.data.images.load(str(root/'Winter-Courtyard.jpg'));court.name='Courtyard | winter garden beyond the glazing';court.pack()
glassview=bpy.data.materials.new('Window glass | winter courtyard');glassview.use_nodes=True
nt=glassview.node_tree;imn=nt.nodes.new('ShaderNodeTexImage');imn.image=court;imn.extension='EXTEND'
em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=1.32;nt.links.new(imn.outputs['Color'],em.inputs[0])
bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.94;bs.inputs['Roughness'].default_value=.085;bs.inputs['Base Color'].default_value=(*color('D1D5C8'),1)
mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.115;nt.links.new(em.outputs[0],mix.inputs[1]);nt.links.new(bs.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
def shellpanel(b,side,c,w,base,spring,rise,depth,m):
    flat=[(-w,base),(w,base)]+[(w*cos(t),spring+rise*sin(t)) for t in np.linspace(0,pi,49)]
    b.add([sidepoint(side,c+t,depth,z) for t,z in flat],[tuple(range(len(flat)))],m)
def archline(b,side,c,w,base,spring,rise,d,r,mm):
    ps=[sidepoint(side,c+w,d,base)]+[sidepoint(side,c+w*cos(t),d,spring+rise*sin(t)) for t in np.linspace(0,pi,41)]+[sidepoint(side,c-w,d,base)]
    b.tube(ps,r,mm,8)
def window(side,ax,ix,mirror_glass=False):
    w=1.04;basez=.67;spring=2.34;rise=.73;dep=.128
    b=Batch();shellpanel(b,side,ax,w+.12,.22,spring,rise+.10,.105,wood)
    ps=[(-w,basez),(w,basez)]+[(w*cos(t),spring+rise*sin(t)) for t in np.linspace(0,pi,49)]
    v=[sidepoint(side,ax+u,dep,z) for u,z in ps]
    if not mirror_glass:
        # One garden continues behind all panes, with a different section visible in each bay.
        uv=[(.02+.96*((ax+u-YF)/(YB-YF)),.09+.80*((z-basez)/(spring+rise-basez))) for u,z in ps]
        ob=objmesh('East garden | glazed bay %02d'%ix,v,[tuple(range(len(v)))],[glassview],[0],joinery,[False],uv)
    else:b.add(v,[tuple(range(len(v)))],mirror)
    for dr,dd,rr,mm in [(.09,.16,.075,wood),(.034,.191,.031,gold),(0,.201,.019,darkwood)]:
        archline(b,side,ax,w+dr,basez,spring,rise+dr,dd,rr,mm)
    for off in [-.52,0,.52]:
        zup=spring+rise*sqrt(1-(off/w)**2)
        b.tube([sidepoint(side,ax+off,.177,basez),sidepoint(side,ax+off,.177,zup)],.020 if off==0 else .011,wood,8)
    for z in [1.20,1.79,spring]:
        b.tube([sidepoint(side,ax-w,.177,z),sidepoint(side,ax+w,.177,z)],.014 if z!=spring else .029,wood,8)
    for a in np.linspace(.15,pi-.15,9):
        b.tube([sidepoint(side,ax+.17*cos(a),.184,spring+.13*sin(a)),sidepoint(side,ax+w*cos(a),.18,spring+rise*sin(a))],.0085,gold,6)
    localbox(b,side,ax-w-.14,ax+w+.14,.10,.30,basez-.08,basez-.002,stone2)
    for off in [-.51,.51]:
        woodframe(b,side,ax+off,.405,.86,.30,.158,.026,darkwood);woodframe(b,side,ax+off,.405,.81,.255,.180,.010,edge)
    for off in (-.068,.068):
        b.ball(sidepoint(side,ax+off,.208,1.5),(.026,.026,.038),edge,16,10)
    b.done(side.title()+' | arched bay joinery %02d'%ix,joinery)
for i,c in enumerate([-7.02,-4.68,-.84,2.35,5.62,8.72,11.64]):window('east',c,i+1)
for i,c in enumerate([-7.02,-4.63,2.35]):window('west',c,i+1,True)

def shifted_copy(src,name,location,collection):
    new=src.copy();new.data=src.data;collection.objects.link(new);new.name=name;new.location+=Vector(location);return new
for side in ('Left','Right'):
    src=next(o for o in trim.objects if o.name.startswith(side+' colonnade') and o.name.endswith('02'))
    for j,y in enumerate((-7.95,-5.71)):
        dy=y-.70;shifted_copy(src,side+' colonnade | south capital '+str(j+1),(-.071*dy if side=='Left' else 0,dy,0),newroom)
    fan=next(o for o in trim.objects if o.name.startswith(side+' fanlight 02'))
    for j,y in enumerate((-2.30,-5.80)):
        dy=y-5.0;shifted_copy(fan,side+' fanlight | south bay '+str(j+1),(-.071*dy if side=='Left' else 0,dy,0),newroom)

# Carved green marble fireplace and beveled overmantel.
b=Batch();side='west';c=-.83
localbox(b,side,c-1.09,c+1.09,.095,.17,.02,2.99,wood)
localbox(b,side,c-.69,c+.69,.179,.20,.09,.94,mat('Firebox | blackened firebrick','271E1A',0,.86))
localbox(b,side,c-1.09,c+1.09,.14,.59,.012,.094,stone)
for s in (-1,1):
    u=c+s*.824
    for w,d,z0,z1,mm in [(.31,.45,.084,.18,stone2),(.26,.413,.18,.25,stone),(.22,.365,.25,.78,stone),(.28,.42,.78,.89,stone2),(.34,.45,.89,.984,stone)]:
        localbox(b,side,u-w/2,u+w/2,.18,d,z0,z1,mm)
    for du in (-.063,0,.063):
        b.tube([sidepoint(side,u+du,.38,.27),sidepoint(side,u+du,.38,.77)],.012,edge,7)
for w,d,za,zb,mm in [(1.96,.46,.94,1.04,stone),(2.06,.485,1.04,1.095,stone2),(2.14,.52,1.095,1.143,stone),(2.18,.53,1.143,1.166,edge)]:
    localbox(b,side,c-w/2,c+w/2,.14,d,za,zb,mm)
charcoal=patmat('Hearth | charred oak','1E1716','645345',16,.8)
embers=mat('Hearth | ember glow','D25A19',0,.65,1.15)
for j in range(7):
    u0=c-.45+.025*(j%3);u1=c+.39+.06*cos(j);d=.26+.045*(j%3);z=.19+.038*(j//3)
    b.tube([sidepoint(side,u0,d,z),sidepoint(side,c,d+.045,z+.011),sidepoint(side,u1,d+.01,z+.033)],[.058,.047,.04],charcoal,10)
for i in range(65):
    u=c+rng.uniform(-.48,.48);d=rng.uniform(.25,.40);z=rng.uniform(.145,.195);r=rng.uniform(.012,.033)
    b.ball(sidepoint(side,u,d,z),(r,r*.63,r*.46),embers if i%3 else charcoal,8,5,True)
for j in range(13):
    u=c+(j-6)*.083;b.tube([sidepoint(side,u,.405,.11),sidepoint(side,u,.46,.32)],.0105,bronze,7)
for z in (.16,.295):b.tube([sidepoint(side,c-.55,.453,z),sidepoint(side,c+.55,.453,z)],.012,bronze,8)
mz=2.12;rw=.866;rh=.846
oval=[sidepoint(side,c+rw*cos(t),.209,mz+rh*sin(t)) for t in np.linspace(0,2*pi,120,endpoint=False)]
b.add(oval,[tuple(range(len(oval)))],mirror)
for k,rr,mm in [(1.066,.055,wood),(1.035,.033,gold),(1.002,.016,edge),(.981,.009,bronze)]:
    b.tube([sidepoint(side,c+rw*k*cos(t),.24,mz+rh*k*sin(t)) for t in np.linspace(0,2*pi,100,endpoint=False)],rr,mm,8,True)
for i in range(80):
    t=2*pi*i/80;b.ball(sidepoint(side,c+rw*1.045*cos(t),.278,mz+rh*1.045*sin(t)),(.012,.016,.016),edge,8,5)
for s in (-1,1):
    for j in range(3):
        pp=[]
        for t in np.linspace(0,1,34):
            a=-pi*.4+2.25*pi*t;rad=(.104-.086*t)*(1-.08*j);u=c+s*(.16+j*.13+rad*cos(a));z=mz+rh+.065-j*.055+rad*sin(a)
            pp.append(sidepoint(side,u,.27,z))
        b.tube(pp,.015,edge,7)
b.done('West gallery | serpentine fireplace and oval gilt mirror',joinery)

# Continuous parquet with true interlocking strips and a recessed perimeter border.
parquets=[]
for i,(a0,b0) in enumerate([('553728','AA7953'),('694536','B38459'),('62412D','B38A60'),('754F35','C19569'),('5B4032','99734F'),('694936','B48C66')]):
    m=mat('Parquet | oak stave %02d'%i,a0,.07,.37);nt=m.node_tree;n=nt.nodes;lk=nt.links
    uv=n.new('ShaderNodeTexCoord');stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(2.8,18,1)
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.1;ns.inputs['Detail'].default_value=3;ns.inputs['Distortion'].default_value=.74
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*color(a0),1);ramp.color_ramp.elements[1].color=(*color(b0),1)
    lk.new(uv.outputs['UV'],stretch.inputs[0]);lk.new(stretch.outputs[0],ns.inputs['Vector']);lk.new(ns.outputs['Fac'],ramp.inputs[0]);lk.new(ramp.outputs[0],n.get('Principled BSDF').inputs['Base Color']);parquets.append(m)
vv=[];ff=[];mi=[];uv=[];sz=.145;N=5;cs=sqrt(.5);sep=.0009
for ii in range(-18,22):
    for jj in range(-119,109):
        hx=(ii*N-jj)*sz;hy=(ii*N+jj)*sz
        for dx,dy,w,h in [(0,0,N*sz,sz),(N*sz,0,sz,N*sz)]:
            ax=hx+dx;ay=hy+dy
            p=[((x-y)*cs,(x+y)*cs,.0007) for x,y in [(ax+sep,ay+sep),(ax+w-sep,ay+sep),(ax+w-sep,ay+h-sep),(ax+sep,ay+h-sep)]]
            if max(t[0] for t in p)<-4.4 or min(t[0] for t in p)>12.9 or max(t[1] for t in p)<-8.8 or min(t[1] for t in p)>13.9:continue
            ofs=len(vv);vv.extend(p);ff.append(tuple(range(ofs,ofs+4)));mi.append(rng.randrange(6))
            sx=rng.random();sy=rng.random()
            uu=[(0,0),(1,0),(1,1),(0,1)] if w>h else [(0,1),(0,0),(1,0),(1,1)]
            uv.extend([(a+sx,d+sy) for a,d in uu])
objmesh('Salon floor | laid herringbone oak',vv,ff,parquets,mi,joinery,[False]*len(ff),uv)
for side,lo,hi in [('south',xl(YF),XR),('north',XL,XR),('west',YF,YB),('east',YF,YB)]:
    b=Batch()
    for d0,d1,mm in [(.08,.43,wood),(.437,.46,edge),(.47,.495,darkwood),(.51,.53,wood)]:
        localbox(b,side,lo,hi,d0,d1,.001,.003,mm)
    b.done(side.title()+' | parquet stringing',joinery)
