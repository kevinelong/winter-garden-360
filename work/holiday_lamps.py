YB=13.6
arch_names={o.name for col in sc.collection.children if col.name[:2] in ('01','02') for o in col.all_objects}
def mounting_surface(start,direction):
    start=Vector(start);direction=Vector(direction).normalized();dep=bpy.context.evaluated_depsgraph_get()
    for _ in range(150):
        hit,p,n,i,ob,world=sc.ray_cast(dep,start,direction,distance=24.)
        if not hit:break
        if ob.name in arch_names:return p,n
        start=p+direction*.025
    return None,None
def ceil_height(x,y,z):
    dep=bpy.context.evaluated_depsgraph_get()
    hit,p,*_=sc.ray_cast(dep,Vector((x,y,z)),Vector((0,0,1)),distance=20)
    return float(p.z) if hit else 10.49
def build_basket(label,u,v,depth,rpx):
    c=collection(label,lamps)
    x,y,z=ray(u,v,depth);R=widthpx(rpx,y,v);parent=pivot(label+' | assembly',c,(x,y,z))
    frame=Batch();cr=Batch();branches=Batch();candles=Batch();sus=Batch()
    def p(r,a,h):return (x+R*r*cos(a),y+R*r*sin(a),z+R*h)
    def lat(B,a,b,profile,m,n=48):
        B.lathe(a,b,[(R*r,z+R*h) for r,h in profile],m,n)
    def beadchain(path,rad,material):
        pts=np.array(path)
        cr.tube(pts,R*.0032,chain,4)
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            center=(a+b)*.5;facet(cr,center,R*rad,np.linalg.norm(b-a)*.48,material if i%8 else spark,7,i*.51)
    # Cast base, flared collar, knops and a tall, pierced central shank.
    lat(frame,x,y,[(.01,-.09),(.075,-.055),(.07,-.015),(.15,.018),(.19,.069),(.16,.105),(.093,.13),(.064,.21),(.04,.31),(.04,1.05),(.095,1.13),(.13,1.16),(.12,1.20),(.056,1.25),(.072,1.35),(.058,1.44),(.041,1.53),(.045,1.67),(.084,1.74),(.09,1.80),(.055,1.85),(.047,2.25),(.019,2.39)],bronze)
    for rr,hh in [(.16,.056),(.16,.09),(.13,1.18),(.06,1.33),(.08,1.76),(.05,2.23)]:
        frame.ring(x,y,z+R*hh,R*rr,R*.012,edge)
    facet(cr,p(0,0,-.082),R*.064,R*.082,crystal,10)
    # A shallow crystal basket rests inside eight bowed bronze meridians.
    def basin(t):return (.115+.79*sin(t*pi*.5)**.82,.082+.65*t**1.28)
    for k in range(80):
        a=2*pi*k/80;pts=[p(basin(t)[0],a,basin(t)[1]) for t in np.linspace(0,1,17)]
        beadchain(pts,.022 if k%5 else .029,crystal if k%4 else champ)
    for k in range(8):
        a=k*pi/4
        pts=[p(basin(t)[0]+.025,a,basin(t)[1]) for t in np.linspace(0,1,27)]
        frame.tube(pts,R*.016,bronze,8)
        frame.tube([p(basin(t)[0]+.043,a,basin(t)[1]) for t in np.linspace(.06,1,24)],R*.006,edge,5)
        leaf(frame,[p(.095+.23*t,a,.043+.12*t) for t in np.linspace(0,1,12)],.057*R,(cos(a),sin(a),-.45),bronze,edge)
    for rr,hh,ww,mm in [(.91,.72,.024,bronze),(.925,.746,.013,edge),(.927,.795,.016,gold),(.91,.846,.022,bronze),(.918,.86,.009,edge)]:
        frame.ring(x,y,z+R*hh,R*rr,R*ww,mm,96)
    for k in range(48):
        a=2*pi*k/48
        path=[p(.928,a+.056*cos(t),.797+.047*sin(t)) for t in np.linspace(0,2*pi,15,endpoint=False)]
        frame.tube(path,.007*R,edge,5,True)
    # Small luminous lamps show through the open strands and reeded glass.
    inner=mat(label+' | pressed amber inner glass','FFDC91',.02,.135,.19,.70)
    profile=[(.13,.14),(.35,.20),(.59,.32),(.75,.49),(.795,.67),(.795,.72)]
    vv=[];ff=[];n=96
    for rr,hh in profile:
        for j in range(n):
            a=j*2*pi/n;vv.append(p(rr*(.993+.007*cos(24*a)),a,hh))
    for j in range(len(profile)-1):
        for k in range(n):ff.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    cr.add(vv,ff,inner,False)
    for k in range(7):
        a=k*2*pi/7;ax,ay,az=p(.42,a,.45)
        candles.ball((ax,ay,az),(.095*R,.095*R,.145*R),bulb,16,10)
    lamp(label+' | inner lamps',(x,y,z+.56*R),55*R*R,'FFDC99',.43*R,c,parent)
    for k in range(14):
        a=k*2*pi/14+.055;hh=1.015+.070*(k%2)
        path=bezier([p(.31,a,1.13),p(.53,a+.055,.72),p(1.01,a+.05,.68),p(.985,a,hh)],20)
        branches.tube(path,[R*(.015+.013*sin(pi*t)) for t in np.linspace(0,1,20)],bronze,9)
        for s in (-1,1):
            pts=bezier([p(.69,a,.78),p(.91,a+s*.075,.99),p(1.05,a+s*.065,.80),p(.994,a+s*.035,.775)],15)
            branches.tube(pts,R*.009,edge,6)
        ax,ay,az=p(.985,a,hh)
        lat(branches,ax,ay,[(.015,hh-.034),(.053,hh-.014),(.071,hh+.014),(.069,hh+.032),(.035,hh+.042),(.024,hh+.089)],gold,24)
        lat(candles,ax,ay,[(.025,hh+.056),(.026,hh+.07),(.024,hh+.21),(.021,hh+.22)],ceramic,20)
        lat(candles,ax,ay,[(.012,hh+.209),(.032,hh+.235),(.036,hh+.28),(.024,hh+.34),(.003,hh+.39)],bulb,18)
        # Two hand-hung chains with a faceted pendant at the low point.
        for j in range(2):
            pp=[p(.916+.033*sin(pi*t),a+t*2*pi/14,.875+j*.057-(.11+j*.035)*sin(pi*t)) for t in np.linspace(0,1,11)]
            beadchain(pp,.017,crystal)
        pend=p(.944,a+.5*2*pi/14,.743)
        facet(cr,(pend[0],pend[1],pend[2]-.048*R),.025*R,.065*R,crystal,8)
        # Upper swag chains fan out from the pierced collar, leaving air between them.
        pts=[p(.10+.75*t**.93,a+.029*sin(pi*t),1.88-.98*t-.18*sin(pi*t)) for t in np.linspace(0,1,17)]
        beadchain(pts,.020,champ if k%3==0 else crystal)
    for k in range(8):
        a=k*pi/4
        pts=[p(rr,a+.04*sin(t*pi),hh) for t,(rr,hh) in zip(np.linspace(0,1,9),[(.019,2.34),(.058,2.23),(.043,2.16),(.092,2.10),(.12,1.98),(.18,1.87),(.175,1.80),(.124,1.76),(.085,1.81)])]
        branches.tube(pts,R*.014,bronze,7)
        leaf(branches,[p(.084+.075*sin(pi*t),a+.035*t,1.80+.24*t) for t in np.linspace(0,1,13)],R*.035,(cos(a),sin(a),0),gold,edge)
    # The centre shank is an elongated casting, with a floral crown and
    # alternating knops clearly visible below the nearest chandelier.
    top=ceil_height(x,y,z+3.37*R)
    lat(branches,x,y,[(.028,2.22),(.060,2.25),(.067,2.29),(.034,2.34),(.058,2.40),(.095,2.43),(.066,2.47),(.026,2.52),(.022,2.89),(.043,2.94),(.046,2.99),(.022,3.04),(.020,3.17)],bronze,30)
    for k in range(7):
        a=k*2*pi/7
        pts=bezier([p(.035,a,2.63),p(.057,a,2.50),p(.17,a,2.47),p(.152,a,2.33)],16)
        branches.tube(pts,.012*R,gold,6)
        leaf(branches,[p(.047+.084*sin(pi*t),a+.04*t,2.25+.21*t) for t in np.linspace(0,1,12)],.026*R,(cos(a),sin(a),0),bronze,edge)
    low=z+3.16*R
    count=max(1,int((top-low)/(.091)))
    for j in range(count):
        h=low+(j+.5)*(top-low)/count
        ang=.27+pi/2*(j%2)
        axis_ring(sus,(x,y,h),(cos(ang),sin(ang),0),(0,0,1),.019,(top-low)/count*.65,.0043,chain,16)
    sus.lathe(x,y,[(.011,top-.073),(.043,top-.043),(.087,top-.032),(.105,top-.014),(.105,top)],bronze,36)
    for group,name in [(frame,'Basket ribs and gallery'),(branches,'Scrolled candle arms and crown'),(cr,'Cut crystal and festoons'),(candles,'Candle lamps and sleeves'),(sus,'Suspension chain and canopy')]:
        finish_batch(group,label+' | '+name,c,parent)
build_basket('Near chandelier',473,133,3.60,107)
build_basket('Centre chandelier',480,436,5.75,79)
build_basket('Far chandelier',744,589,11.45,44)

def globe(label,u,v,y,rpx):
    c=collection(label,lamps);x,_,z=ray(u,v,y);R=widthpx(rpx,y,v);P=pivot(label+' | assembly',c,(x,y,z))
    b=Batch();gl=Batch();ha=Batch()
    profile=[(.045,-1.03),(.27,-.98),(.53,-.83),(.78,-.59),(.95,-.27),(1,.08),(.96,.30),(.86,.53),(.69,.72),(.53,.85),(.45,.90)]
    gl.lathe(x,y,[(r*R,z+h*R) for r,h in profile],milk,72)
    for r,h,rw,mm in [(.989,.005,.035,bronze),(.995,.055,.013,edge),(.995,-.033,.012,gold),(.54,.846,.035,bronze),(.30,-.96,.025,edge)]:
        b.ring(x,y,z+R*h,R*r,R*rw,mm,72)
    for k in range(6):
        a=k*pi/3+.30
        pts=[(x+R*(r+.019)*cos(a+.075*sin((h+1)*pi)),y+R*(r+.019)*sin(a+.075*sin((h+1)*pi)),z+R*h) for r,h in profile]
        b.tube(pts,R*.034,bronze,8)
        for h in (-.99,.015,.85):
            r=np.interp(h,[hh for rr,hh in profile],[rr for rr,hh in profile])+.035
            b.ball((x+R*r*cos(a),y+R*r*sin(a),z+R*h),(.043*R,.043*R,.048*R),edge,10,6)
    def lat(profile,mm):b.lathe(x,y,[(R*r,z+h*R) for r,h in profile],mm,44)
    lat([(.45,.86),(.57,.89),(.56,.97),(.43,1.005),(.40,1.10),(.25,1.20),(.14,1.21),(.14,1.30),(.065,1.37)],bronze)
    lat([(.015,-1.40),(.079,-1.30),(.10,-1.24),(.07,-1.18),(.24,-1.12),(.30,-1.03),(.29,-.975)],gold)
    for k in range(8):
        a=k*pi/4
        leaf(b,[(x+R*r*cos(a),y+R*r*sin(a),z+R*h) for r,h in [(.50,.99),(.46,1.04),(.41,1.10),(.33,1.15),(.25,1.19)]],R*.047,(cos(a),sin(a),.35),edge)
    axis_ring(ha,(x,y,z+R*1.45),(1,0,0),(0,0,1),R*.10,R*.14,R*.023,gold)
    ceiling=ray(u,391 if u<150 else 529,y)[2]
    start=z+1.57*R;links=max(2,int((ceiling-start)/.091))
    for j in range(links):
        a=.23+j*pi/2
        axis_ring(ha,(x,y,start+(j+.5)*(ceiling-start)/links),(cos(a),sin(a),0),(0,0,1),.019,.65*(ceiling-start)/links,.0048,chain,18)
    ha.lathe(x,y,[(.017,ceiling-.015),(.039,ceiling+.026),(.084,ceiling+.064),(.082,ceiling+.088),(.027,ceiling+.108)],bronze,40)
    # Return the ceiling rose to the gallery on a forged arm in the depth
    # direction, with its mounting boss flush against the actual stonework.
    rose=Vector((x,y,ceiling+.09));aim=(rose-sc.camera.location).normalized()
    support,normal=mounting_surface(rose+aim*.02,aim)
    if support is not None:
        stem=(rose-support).normalized();up=Vector((0,0,1));a=normal.cross(up)
        if a.length<.05:a=normal.cross(Vector((0,1,0)))
        a.normalize();side=normal.cross(a).normalized()
        for rad,rr in [(.065,.010),(.048,.006)]:
            axis_ring(ha,support+normal*.01,a,side,rad,rad,rr,gold)
        ha.tube(bezier([support+normal*.018,support+stem*.13+up*.045,rose-stem*.12+up*.045,rose]),.014,bronze)
    for B,n in [(b,'Bronze cage and finials'),(gl,'Blown opal shade'),(ha,'Chain and gallery bracket')]:finish_batch(B,label+' | '+n,c,P)
    lamp(label+' | lamp',(x,y-.05,z+.015),11,'FFDE9C',R*.70,c,P)
globe('Near gallery globe',95,538,4.05,28)
globe('Far gallery globe',204,616,7.12,17)

def sconce(name,center,w,axis,normal):
    c=collection(name,lamps);x,y,z=center;P=pivot(name+' | assembly',c,center)
    local=np.array(center);U=np.array(axis);N=np.array(normal);V=np.array((0,0,1))
    def q(a,d,h):return tuple(local+w*(U*a+N*d+V*h))
    b=Batch();g=Batch();f=Batch()
    # Repoussé backplate with a beaded oval, acanthus wings and a shell crown.
    vv=[q(0,.12,0)]+[q(.77*cos(t),.028,1.02*sin(t)) for t in np.linspace(0,2*pi,49,endpoint=False)]
    b.add(vv,[(0,1+i,1+(i+1)%49) for i in range(49)],bronze,True)
    for r,tt,m in [(1,.045,gold),(.90,.021,edge)]:
        b.tube([q(.77*r*cos(t),.10,1.02*r*sin(t)) for t in np.linspace(0,2*pi,48,endpoint=False)],tt*w,m,7,True)
    for k in range(30):
        t=k*2*pi/30
        b.ball(q(.726*cos(t),.13,.959*sin(t)),(w*.025,)*3,edge,7,4)
    for s in (-1,1):
        for j in range(3):
            path=bezier([q(s*.42,.12,-.39+j*.24),q(s*1.04,.28,-.24+j*.26),q(s*(1.26-.11*j),.20,.61+j*.17),q(s*(.80-.09*j),.12,.46+j*.20)],20)
            leaf(f,path,w*(.12+.016*j),N,gold,edge)
        line=[q(s*(.79+(.30-.23*t)*cos(-pi*.65+2*pi*t)),.22,.19+(.34-.26*t)*sin(-pi*.65+2*pi*t)) for t in np.linspace(0,1,35)]
        f.tube(line,w*.043,edge,7)
    for k in range(9):
        a=(k-4)*.25
        path=[q(t*.70*sin(a),.11+.13*sin(pi*t),.54+t*(.77+.07*cos(a*2))*cos(a)) for t in np.linspace(0,1,13)]
        leaf(f,path,.087*w,N,gold,edge)
    f.tube([q(0,.16,-.59),q(0,.25,-.82),q(0,.15,-1.14)],w*.055,gold)
    # Egg-shaped opal set forward of the backplate.
    for rr,h in [(.35,-.55),(.30,.52)]:
        f.tube([q(rr*cos(t),.46+rr*.70*sin(t),h) for t in np.linspace(0,2*pi,30,endpoint=False)],.036*w,edge,6,True)
    for j in range(20):
        a0=-pi/2+pi*j/20;a1=a0+pi/20
        rows=[[q(.45*cos(a)*cos(t),.45+.34*cos(a)*sin(t),.61*sin(a)) for t in np.linspace(0,2*pi,37)] for a in (a0,a1)]
        g.add(rows[0]+rows[1],[(k,k+1,k+38,k+37) for k in range(36)],milk,True)
    for B,n in [(b,'Oval backplate'),(f,'Acanthus scrolls and shell'),(g,'Opal lens')]:finish_batch(B,name+' | '+n,c,P)
    lamp(name+' | gilding wash',q(0,.72,.16),18*(w/.31)**2,'FFDB88',w*.35,c,P)
def mount(u,v,nominal_depth,normal):
    start=Vector(sc.camera.location);direction=(Vector(ray(u,v,1.0))-start).normalized()
    p,_=mounting_surface(start,direction)
    if p is not None:return tuple(p+Vector(normal)*.018)
    return ray(u,v,nominal_depth)
for i,u in enumerate((378,586,804,1010)):
    sconce('Rear wall light %02d'%(i+1),mount(u,449,13.0,(0,-1,0)),.36,(1,0,0),(0,-1,0))
# The gallery has the same shell lights on the springing line of the lateral vault.
for i,(u,v,d,w) in enumerate([(68,92,4.64,.27),(202,336,7.15,.30),(281,405,9.92,.34)]):
    sconce('Gallery wall light %02d'%(i+1),mount(u,v,d,(1,0,0)),w,(0,1,0),(1,0,0))
