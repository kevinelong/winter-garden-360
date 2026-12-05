# Each chair, table and place setting remains independently selectable.
tea_glass=mat('Dining glasses | clear polished crystal','FEFDFA',0,.042,0,1)
mahogany=patmat('Chairs | hand-rubbed walnut','453028','936846',2.8,.27,.10,.045,(4,4,.42))
sage=patmat('Napery | sage damask','687B67','A0AD90',80,.77,0,.038)
b=Batch()
for sx in (-1,1):
    for sy in (-1,1):
        b.tube([(sx*.217,sy*.20,.014),(sx*.201,sy*.175,.12),(sx*.163,sy*.142,.31),(sx*.178,sy*.153,.405)],[.014,.018,.028,.031],mahogany,10)
        b.ball((sx*.164,sy*.142,.325),(.026,.025,.032),mahogany,12,8)
    b.tube([(sx*.178,.148,.402),(sx*.19,.161,.55),(sx*.205,.19,.74),(sx*.208,.213,.89)],[.021,.018,.023,.021],mahogany,10)
b.ball((0,-.003,.423),(.244,.212,.056),velvet,40,19)
b.ball((0,.193,.745),(.187,.037,.173),velvet,40,18)
for rr,rad,mm in [(1.065,.019,mahogany),(1.011,.007,edge)]:
    b.tube([(.190*rr*cos(a),.172+.027*sin(a),.75+.183*rr*sin(a)) for a in np.linspace(0,2*pi,70,endpoint=False)],rad,mm,8,True)
for zz in (.402,.446):
    b.tube([(.239*cos(a),.201*sin(a),zz) for a in np.linspace(0,2*pi,56,endpoint=False)],.006 if zz>.42 else .012,gold if zz>.42 else mahogany,7,True)
chairmesh=proto(b,'Salon chair | velvet, walnut and piping')
b=Batch()
b.lathe(0,0,[(0,.006),(.245,.006),(.26,.025),(.203,.048),(.115,.062),(.109,.115),(.076,.16),(.057,.23),(.066,.32),(.093,.361),(.082,.388),(.058,.412),(.06,.595),(.11,.676),(.39,.694),(.64,.71),(.648,.745),(0,.751)],mahogany,64)
for z,r in [(.056,.140),(.111,.109),(.357,.092),(.383,.086)]:b.ring(0,0,z,r,.006,gold,42)
vs=[];fs=[];n=120
for j,(rr,zz) in enumerate([(0,.758),(.49,.758),(.66,.757),(.695,.752),(.706,.736),(.711,.711),(.719,.653),(.734,.57)]):
    for k in range(n):
        a=k*2*pi/n;am=max(0,(j-3)/4);r=rr+am*.013*(sin(14*a)+.32*sin(25*a+.33));z=zz+am*.020*cos(9*a+.4)
        vs.append((r*cos(a),r*sin(a),z))
for j in range(7):
    for k in range(n):fs.append((j*n+k,(j+1)*n+k,(j+1)*n+(k+1)%n,j*n+(k+1)%n))
b.add(vs,fs,linen,True);tablemesh=proto(b,'Salon table | draped Irish linen and pedestal')
b=Batch()
b.lathe(0,0,[(0,0),(.095,0),(.125,.003),(.131,.010),(.13,.014),(.124,.014),(.103,.006),(.076,.005),(0,.005)],china,60)
b.ring(0,0,.012,.125,.0012,gold,60);b.ring(0,0,.006,.090,.0006,gold,48)
b.add([(-.051,-.065,.006),(.065,-.047,.006),(.052,.062,.007),(-.061,.05,.006),(.001,.005,.030)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],sage)
for x in (-.15,.155):
    b.tube([(x,-.11,.005),(x,-.081,.006),(x,-.014,.008),(x,.041,.008)],[.008,.0065,.0035,.004],silver,9)
    if x<0:
        b.box((x-.009,.036,.005),(x+.009,.051,.011),silver)
        for j in range(4):b.tube([(x+(j-1.5)*.0054,.045,.008),(x+(j-1.5)*.0058,.086,.013)],[.0016,.0008],silver,5)
    else:b.add([(x-.003,.005,.008),(x+.010,.017,.008),(x+.009,.075,.008),(x,.093,.008),(x-.002,.087,.008)],[(0,1,2,3,4)],silver)
gx=.145;gy=.145
b.lathe(gx,gy,[(0,0),(.032,0),(.033,.002),(.008,.005),(.0036,.011),(.0038,.05),(.010,.056),(.018,.063),(.031,.083),(.033,.105),(.034,.139),(.033,.140),(.032,.138),(.030,.089),(.018,.068),(.008,.061),(0,.058)],tea_glass,32)
settingmesh=proto(b,'Place setting | porcelain, napkin, silver and stemware')
berry=mat('Centrepieces | winter berries','7F1D33',.19,.23)
fern=mat('Foliage | dark myrtle','264536',.07,.50);fern2=mat('Foliage | olive midrib','547451',.05,.47)
b=Batch();b.lathe(0,0,[(0,0),(.061,0),(.064,.009),(.037,.018),(.046,.036),(.076,.054),(.088,.080),(.088,.086),(.081,.087),(.075,.066),(.026,.027)],silver,40)
for i in range(26):
    a=i*2.4;length=rng.uniform(.04,.106);rad=rng.uniform(.034,.084);q=np.array([rad*cos(a),rad*sin(a),.108+length*rng.random()])
    b.tube([(0,0,.058),q],.0016,fern,5)
    sidev=np.array([-sin(a),cos(a),0])
    for j in range(4):
        t=.28+j*.17;pt=q*t+np.array([0,0,.065*(1-t)])
        for s in (-1,1):
            e=pt+s*sidev*.025+np.array([.008*cos(a),.008*sin(a),.018])
            b.add([pt,(pt+e)*.5+np.array([.008*cos(a),.008*sin(a),0]),e,(pt+e)*.5-np.array([.007*cos(a),.007*sin(a),0])],[(0,1,2),(0,2,3)],fern2 if i%5==0 else fern)
    if i%2==0:b.ball(q,(.008,.008,.009),berry,10,6)
arrange=proto(b,'Silver coupe | winter myrtle and berries')
layout=[(3.00,2.92,.13),(6.80,3.80,.54),(9.85,1.72,1.25),(6.82,-.27,.78),(9.86,-2.46,.08),(3.43,-2.78,.36),(6.40,-5.59,1.71),(9.54,7.39,.24),(.00,-5.87,.86),(1.50,5.90,.24),(-1.10,9.15,.98),(2.15,11.47,.31),(8.71,10.94,.10)]
for j,(x,y,ang) in enumerate(layout):
    make_instance('Salon table %02d'%(j+1),tablemesh,furniture,mat3(x,y,0,ang))
    make_instance('Myrtle centrepiece %02d'%(j+1),arrange,furniture,mat3(x,y,.760,ang))
    cnt=3 if j%4 in (0,2) else 4
    for k in range(cnt):
        a=ang+2*pi*k/cnt
        make_instance('Table %02d | chair %d'%(j+1,k+1),chairmesh,furniture,mat3(x+.886*cos(a),y+.886*sin(a),0,a-pi/2))
        make_instance('Table %02d | cover %d'%(j+1,k+1),settingmesh,furniture,mat3(x+.48*cos(a),y+.48*sin(a),.759,a+pi/2))
# Finish the breakfast table's apron and its four cabriole legs.
b=Batch()
for x in (-.89,.83):
    for y in (.24,.64):
        b.tube([(x*1.035,y-.01,.008),(x*1.015,y,.17),(x*.98,y,.51),(x,y,.683)],[.025,.035,.048,.060],mahogany,14)
b.box((-.97,.175,.618),(.935,.694,.682),mahogany);b.done('Breakfast table | walnut apron and legs',furniture)

# A service console leaves the arched entry doors clear.
b=Batch();sx=2.45;sy=YF+.525
b.box((sx-.70,sy-.24,.19),(sx+.70,sy+.19,.83),wood)
for s in (-1,1):
    for t in (-1,1):
        b.lathe(sx+.62*s,sy+.15*t,[(.041,.008),(.049,.051),(.033,.082),(.039,.208)],mahogany,20)
for u in (-.34,.34):
    for dz,h in [(0,.40),(.32,.16)]:
        pp=[(sx+u+du,sy+.204,.442+dz+v) for du,v in [(-.29,-h/2),(.29,-h/2),(.29,h/2),(-.29,h/2)]]
        b.tube(pp,.012,gold,7,True)
    b.ball((sx+u,sy+.225,.76),(.018,.022,.018),edge,12,8)
b.box((sx-.75,sy-.255,.83),(sx+.75,sy+.235,.872),stone)
b.lathe(sx-.30,sy,[(0,.872),(.113,.872),(.115,.887),(.087,.908),(.073,.939),(.127,.965),(.153,1.074),(.148,1.174),(.125,1.19),(.151,1.202),(.135,1.224),(.069,1.25),(.024,1.26),(.017,1.28),(.026,1.30),(0,1.316)],silver,64)
for j in range(7):
    z=.873+j*.012;b.lathe(sx+.28,sy,[(0,z),(.113,z),(.127,z+.006),(.128,z+.010),(.12,z+.010),(.098,z+.005),(0,z+.004)],china,40)
b.done('South entrance | green marble tea console and silver urn',furniture)

potmat=patmat('Palm planters | celadon glazed stoneware','355D56','8FA89A',3.1,.22,.17,.03)
palmgreens=[mat('Kentia palm | '+n,h,.035,.49) for n,h in [('shadow','1C3C2E'),('leaf','355339'),('sage','536D45'),('sunlit edge','647D4E')]]
b=Batch()
b.lathe(0,0,[(.15,0),(.21,.015),(.218,.07),(.18,.10),(.19,.17),(.305,.39),(.317,.51),(.334,.54),(.325,.575),(.294,.576),(.28,.53)],potmat,56)
for r,z in [(.207,.04),(.193,.135),(.322,.539)]:b.ring(0,0,z,r,.008,gold,46)
b.lathe(0,0,[(0,.501),(.293,.501)],darkwood,38)
for k in range(17):
    a=2.39996*k+rng.uniform(-.24,.24);height=rng.uniform(.81,1.69);reach=rng.uniform(.49,.93)*(1.47-height*.32)
    start=np.array([.058*cos(a),.058*sin(a),.5]);out=np.array([cos(a),sin(a),0]);sd=np.array([-sin(a),cos(a),0]);up=np.array([0.,0.,1.])
    def pp(t):return start+out*(reach*t**1.31)+up*(height*(1.82*t-.99*t*t))
    b.tube([pp(t) for t in np.linspace(0,1,22)],np.linspace(.018,.002,22),palmgreens[2],7)
    for j in range(20):
        t=.23+j*.0375;p=pp(t)
        for s in (-1,1):
            length=(.14+.20*sin((t-.1)*pi))*(1-.65*t)*rng.uniform(.90,1.10);end=p+sd*(s*length)+out*(.032+.08*t)-up*length*.54
            mid=(p+end)*.5+up*.035;ww=out*length*.068
            b.add([p,mid-ww,mid+up*length*.023,mid+ww,end],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],rng.choice(palmgreens))
palmmesh=proto(b,'Kentia palm | pinnate fronds and celadon urn')
for j,(x,y,sz) in enumerate([(-2.14,-3.38,1.25),(-1.28,-7.72,1.18),(5.77,-7.64,1.34),(10.95,10.12,1.31),(11.42,-.55,1.20),(8.80,12.62,1.10)]):
    make_instance('Potted kentia %02d'%(j+1),palmmesh,greenery,mat3(x,y,0,j*1.54,(sz,)*3))

# Reuse the actual holiday fixtures, including the lamps, at the new bays.
def fixture_copy(source,name,point,ang,scale=1,basket=False):
    origcol=bpy.data.collections.get(source)
    pivot=next(o for o in origcol.objects if o.type=='EMPTY')
    dest=col(name,newlights);transform=mat3(*point,ang,(scale,)*3)@Matrix.Translation(-pivot.matrix_world.translation)
    for o in origcol.objects:
        if o.type=='EMPTY' or (basket and 'suspension' in o.name.lower()):continue
        world=o.matrix_world.copy();du=o.copy();du.parent=None;dest.objects.link(du);du.matrix_world=transform@world;du.name=name+' | '+o.name.split('|')[-1].strip()
    if basket:
        x,y,z=point;low=z+3.16*widthpx(79,5.75,436)*scale
        hit,p,*_=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,low+.04)),Vector((0,0,1)),distance=18)
        top=p.z if hit else ZT;links=max(1,int((top-low)/.096));b=Batch()
        for j in range(links):
            a=.57+j*pi/2;zz=low+(j+.5)*(top-low)/links
            b.tube([(x+.019*cos(t)*cos(a),y+.019*cos(t)*sin(a),zz+.063*sin(t)) for t in np.linspace(0,2*pi,14,endpoint=False)],.0048,bronze,5,True)
        b.lathe(x,y,[(.014,top-.073),(.05,top-.04),(.107,top-.025),(.115,top)],bronze,32);b.done(name+' | chain and rose',dest)
for k,(x,y,z,s) in enumerate([(.15,-4.89,3.72,.93),(5.96,-5.32,4.12,1.09),(7.57,.42,4.18,1.09),(8.65,7.22,4.32,.91)]):
    fixture_copy('Centre chandelier','Salon chandelier %02d'%(k+1),(x,y,z),k*.45,s,True)
for k,u in enumerate([-.84,2.35,5.62,8.72,11.64,-4.68]):
    fixture_copy('Rear wall light 01','Garden wall light %02d'%k,sidepoint('east',u+1.12,.18,2.52),-pi/2,.69)
for k,x in enumerate([-.38,3.41,7.22,10.87]):
    fixture_copy('Rear wall light 01','South wall light %02d'%k,(x,YF+.18,Z0+.39),pi,.96)
for k,u in enumerate([-2.01,.37]):
    fixture_copy('Rear wall light 01','Mantel sconce %02d'%k,sidepoint('west',u,.22,2.02),pi/2,.56)
area('South lantern | diffuse daylight',(3.8,-4.72,8.6),(3.2,-5.4,.7),1250,5.8,'FFF1D4')
area('East windows | soft court daylight',(11.5,2.15,2.38),(3,1.4,1.15),720,7.1,'E2ECF0')
area('West salon | reflected glow',(-1.1,-1.45,3.09),(xl(-.83),-.83,1.54),78,2.05,'FFDBAA')
area('South vestibule | warm light',(3.6,-6.7,3.22),(4,-8.5,2.16),135,3.9,'FFD39C')
