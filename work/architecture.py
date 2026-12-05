YB=13.6; YF=-8.5; XL=ray(267,505,YB)[0];XR=12.35
Z0=ray(480,482,YB)[2]; RX=3.28;RY=3.22;RZ=5.28
def xl(y):return XL+.071*(YB-y)
def co(side,u,d,z):
    if side=='rear':return (u,YB-d,z)
    if side=='left':return (xl(u)+d,u,z)
    return (XR-d,u,z)
shell=Batch()
shell.box((-10,-10,-.20),(18,15,-.01),patmat('Floor  |  parquet honey oak','74523A','B69263',1.8,.32))
shell.box((XL-.4,YB,-.05),(XR+.4,YB+.4,Z0+.15),wallmat)
for side in ('left','right'):
    rr=[[co(side,y,d,z) for d,z in [(0,-.02),(0,Z0+.1),(-.4,Z0+.1),(-.4,-.02),(0,-.02)]] for y in (YF,YB)]
    grid(shell,rr,wallmat)
shell.done('Room  |  plaster walls and parquet',room)
def mould(b,side,u0,u1,profile,material):
    grid(b,[[co(side,u,d,z) for d,z in profile] for u in (u0,u1)],material,False)
for side,lo,hi in [('rear',XL,XR),('left',YF,YB),('right',YF,YB)]:
    b=Batch()
    for z,w,h,m in [(Z0-.06,.20,.075,gold),(Z0-.16,.26,.10,cream),(Z0-.28,.29,.11,cream),(Z0-.36,.24,.045,bronze),(Z0-.42,.20,.08,gold),(Z0-.51,.13,.1,cream),(Z0-.88,.08,.085,cream),(.35,.09,.09,bronze),(.16,.10,.14,cream)]:
        mould(b,side,lo,hi,[(.004,z-h/2),(w*.72,z-h/2),(w,z-h*.28),(w,z+h*.28),(w*.78,z+h/2),(.004,z+h/2)],m)
    for u in np.arange(lo+.06,hi,.145):
        mould(b,side,u,u+.072,[(.13,Z0-.37),(.25,Z0-.37),(.245,Z0-.26),(.13,Z0-.26)],marbledark)
    b.done(side.title()+'  |  dentilled entablature',trim)

# Curved panes share a diagonal hip at the two rear corners.
def vault(side,t,q):
    a=t*pi/2; retreat=1-cos(a); yy=YB-RY*retreat; xx=xl(yy)+RX*retreat; xr=XR-RX*retreat
    z=Z0+RZ*sin(a)
    if side=='rear':return (xx+q*(xr-xx),yy,z)
    y=YF+q*(yy-YF)
    return ((xl(y)+RX*retreat) if side=='left' else (XR-RX*retreat),y,z)
glasscols=['CEE0D9','DFE9DB','C0D7D2','D6E2D1','E6E6CA','CADCD6']
panes=[]
for i,h in enumerate(glasscols):
    m=patmat('Skylight  |  rippled pane '+str(i+1),h,'F7F1DC',5.8,.28,.07,.13,(1.9,1.5,1))
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(*color(h),1);bs.inputs['Emission Strength'].default_value=.71
    panes.append(m)
lead=mat('Skylight  |  oxidised lead came','77877D',.42,.45)
sage=mat('Skylight  |  sage border glass','9FB2A1',.28,.35,.22)
def bandpos(side,t,u,d=.0):
    pp=np.array(vault(side,t,u))
    normal={'rear':(0,-cos(t*pi/2),-sin(t*pi/2)),'left':(cos(t*pi/2),0,-sin(t*pi/2)),'right':(-cos(t*pi/2),0,-sin(t*pi/2))}[side]
    return tuple(pp+d*np.array(normal))
for side,bays in [('rear',4),('left',6),('right',6)]:
    b=Batch();gr=Batch();ribs=Batch()
    for i in range(bays*10):
        for j in range(18):
            ts=np.linspace(j/18,(j+1)/18,3)
            grid(b,[[vault(side,t,q/(bays*10)) for q in (i,i+1)] for t in ts],panes[rng.choices(range(6),[5,7,3,6,2,4])[0]])
    for i in range(bays*10+1):
        q=i/(bays*10)
        gr.tube([bandpos(side,t,q,.016) for t in np.linspace(0,1,39)],.012 if i%5 else .021,lead,5)
    for j in range(19):
        t=j/18
        gr.tube([bandpos(side,t,q,.016) for q in np.linspace(0,1,15)],.011 if j%3 else .023,lead,5)
    for i in range(bays+1):
        q=i/bays
        for off,rad,deep,m in [(0,.125,.13,cream),(0,.082,.215,gold),(0,.043,.275,bronze),(-.005,.028,.145,bright),(.005,.028,.145,bright)]:
            ribs.tube([bandpos(side,t,q+off,deep) for t in np.linspace(0,1,48)],rad,m,9)
        for t in np.linspace(.08,.94,41):
            p=bandpos(side,t,q,.303);ribs.ball(p,(.036,.036,.04),bright,7,4)
    # Narrow double stripes on either side of each principal arch rib.
    for i in range(bays):
        for off in (.028,.038,.962,.972):
            q=(i+off)/bays
            gr.tube([bandpos(side,t,q,.023) for t in np.linspace(.01,1,37)],.021,sage,6)
    b.done(side.title()+' cove  |  individual glass panes',room)
    gr.done(side.title()+' cove  |  lead glazing bars',room)
    ribs.done(side.title()+' cove  |  gilded structural ribs',room)
# The flat crown continues past the near camera.
b=Batch();g=Batch()
X1=xl(YB-RY)+RX;X2=XR-RX;yt=YB-RY;Z=Z0+RZ;NX=35;NY=67
for i in range(NX):
    for j in range(NY):
        a=X1+(X2-X1)*i/NX;bb=X1+(X2-X1)*(i+1)/NX;c=YF+(yt-YF)*j/NY;d=YF+(yt-YF)*(j+1)/NY
        b.add([(a,c,Z),(bb,c,Z),(bb,d,Z),(a,d,Z)],[(0,1,2,3)],rng.choice(panes))
for i in range(NX+1):
    x=X1+(X2-X1)*i/NX;g.tube([(x,YF,Z-.028),(x,yt,Z-.028)],.012 if i%7 else .037,lead)
for j in range(NY+1):
    y=YF+(yt-YF)*j/NY;g.tube([(X1,y,Z-.028),(X2,y,Z-.028)],.012 if j%6 else .031,lead)
b.done('Lantern crown  |  mottled glass roof lights',room);g.done('Lantern crown  |  glazing lattice',room)
# Perforated frieze immediately below the top ridge beam.
for side in ('rear','left','right'):
    b=Batch();r=range(59 if side=='rear' else 112);length=len(r)
    for d,rad,m in [(.09,.071,cream),(.15,.05,gold),(.44,.055,gold),(.49,.07,cream)]:
        b.tube([bandpos(side,1,q,d) for q in np.linspace(0,1,18)],rad,m,9)
    for i in r:
        q=(i+.5)/length;pts=[bandpos(side,1,q+cos(a)*.44/length,.30+.112*sin(a)) for a in np.linspace(0,2*pi,18,endpoint=False)]
        b.tube(pts,.028,bright,5,True)
        b.tube([bandpos(side,1,q-.5/length,.43),bandpos(side,1,q,.19),bandpos(side,1,q+.5/length,.43)],.018,cream,5)
    b.done(side.title()+'  |  pierced quatrefoil ridge beam',trim)

def column(side,u,index):
    b=Batch();x,y,_=co(side,u,.26,0);top=Z0-1.48
    b.lathe(x,y,[(.39,0),(.39,.16),(.34,.18),(.36,.22),(.31,.28),(.28,.34),(.265,.49),(.276,top*.39),(.252,top-.49),(.285,top-.45)],marble,48)
    for zz,rr in [(top-.46,.291),(top-.4,.30),(.21,.335),(.30,.293)]:
        b.ring(x,y,zz,rr,.023,gold)
    b.lathe(x,y,[(.26,top-.43),(.32,top-.28),(.40,top-.12),(.41,top-.075),(.37,top)],marbledark,42)
    for k in range(12):
        a=k*2*pi/12
        def leaf(rad,zz,ang):return (x+rad*cos(ang),y+rad*sin(ang),zz)
        for j in (-1,1):
            p=[leaf(.268,top-.41,a),leaf(.308,top-.31,a+j*.12),leaf(.39,top-.20,a+j*.16),leaf(.37,top-.12,a+j*.07),leaf(.32,top-.15,a)]
            b.tube(p,[.027,.045,.035,.021,.009],bronze,7)
    for k in range(8):
        a=k*pi/4;uvec=Vector((-sin(a),cos(a),0));front=Vector((x+.36*cos(a),y+.36*sin(a),top-.12))
        for s in (-1,1):
            pts=[]
            for v in np.linspace(0,1,35):
                th=1.75*pi*v;r=.144*(1-v*.82)
                pts.append(tuple(front+uvec*(s*(.10+r*cos(th)))+Vector((0,0,r*sin(th)))))
            b.tube(pts,.023,marbledark,7)
    b.box((x-.43,y-.43,top-.04),(x+.43,y+.43,top+.10),cream)
    b.done(side.title()+' colonnade  |  Corinthian capital %02d'%index,trim)
for i,y in enumerate([-2.35,.70,4.0,7.22,10.15,13.10]):column('left',y,i+1);column('right',y,i+1)
for side in ('left','right'):
    b=Batch()
    mould(b,side,YF,YB,[(-.03,Z0-1.41),(.52,Z0-1.41),(.60,Z0-1.34),(.60,Z0-.98),(.53,Z0-.91),(.15,Z0-.89),(.05,Z0-.42)],cream)
    for z,d in [(Z0-1.36,.60),(Z0-1.29,.606),(Z0-1.0,.608)]:
        mould(b,side,YF,YB,[(d-.03,z-.025),(d+.012,z-.016),(d+.012,z+.019),(d-.03,z+.025)],gold)
    for c in [-.85,2.35,5.62,8.72,11.64]:
        darkwood=marbledark;w=1.14;z1=Z0-1.48
        vv=[co(side,c-w,.024,.08),co(side,c+w,.024,.08),co(side,c+w,.024,z1-.08),co(side,c-w,.024,z1-.08)]
        b.add(vv,[(0,1,2,3)],darkwood)
        for s in (-1,1):
            for z in (.35,1.5,2.45):
                ww=.48
                pp=[co(side,c+s*.55+u,.06,z+v) for u,v in [(-ww,-.4),(ww,-.4),(ww,.4),(-ww,.4)]]
                b.tube(pp,.025,bronze,7,True)
        b.tube([co(side,c,.055,.08),co(side,c,.055,z1-.08)],.035,gold)
    b.done(side.title()+'  |  shadowed gallery portals and marble lintel',trim)
def wallframe(b,side,c,z,w,h,dep,m):
    pts=[co(side,c-w/2,dep,z-h/2),co(side,c+w/2,dep,z-h/2),co(side,c+w/2,dep,z+h/2),co(side,c-w/2,dep,z+h/2)]
    b.tube(pts,.021,m,7,True)
def scroll(b,mapper,c,z,r,ys=1):
    for s in (-1,1):
        pts=[]
        for t in np.linspace(0,1,43):
            th=-pi/2+t*2*pi*1.16;rad=r*(1-t*.84);pts.append(mapper(c+s*(r+rad*cos(th)),z+ys*rad*sin(th)))
        b.tube(pts,.019,bright,6)
oak=patmat('Joinery  |  French walnut','79503A','B67B4D',3,.34,.12,.06,(1.5,1.5,.16))
mirror=mat('Doors  |  antique amber mirror','9B7558',.58,.21)
b=Batch()
for i,c in enumerate(np.arange(XL+1.0,XR,.0+1.9)):
    wallframe(b,'rear',c,2.77,1.63,2.87,.035,cream);wallframe(b,'rear',c,2.77,1.48,2.73,.045,gold)
    for s in (-1,1):scroll(b,lambda u,z:co('rear',u,.065,z),c,2.8+s*.9,.16,s)
    for s in (-1,1):
        pts=[]
        for t in np.linspace(.1,pi-.12,33):
            pts.append(co('rear',c+s*.47*sin(t),.068,2.90+.68*cos(t)))
        b.tube(pts,.032,cream,8)
        for t in np.linspace(.35,2.75,13):
            u=c+s*.47*sin(t);z=2.90+.68*cos(t)
            b.tube([co('rear',u,.075,z),co('rear',u+s*.065,.09,z+.08),co('rear',u+s*.075,.078,z+.14)], [.012,.028,.004],gold,5)
for c in (.21,3.94,7.72,11.3):
    w=1.37;spring=2.08
    arc=[(c+w*cos(a),spring+w*sin(a)) for a in np.linspace(0,pi,55)]
    poly=[(c-w,.07),(c+w,.07)]+arc
    b.add([co('rear',u,.115,z) for u,z in poly],[tuple(range(len(poly)))],oak)
    for off,dep,rad,mm in [(0,.136,.07,gold),(.09,.13,.055,cream),(.15,.13,.037,bright)]:
        rr=w+off
        pts=[co('rear',c+rr,dep,.05)]+[co('rear',c+rr*cos(a),dep,spring+rr*sin(a)) for a in np.linspace(0,pi,55)]+[co('rear',c-rr,dep,.05)]
        b.tube(pts,rad,mm,8)
    for u in (c-w*.50,c+w*.50):
        wallframe(b,'rear',u,1.16,1.16,1.5,.166,bronze)
        for z in (.6,1,1.45,1.85,2.08):b.tube([co('rear',u-.57,.151,z),co('rear',u+.57,.151,z)],.015,bright)
    b.tube([co('rear',c,.161,.05),co('rear',c,.161,spring+w)],.023,bright)
b.done('Back wall  |  arch doors, raised panels and garlands',trim)
# Fanlight pediments are built against the curved glass, with modeled spandrels.
for side,centres in [('rear',[-.25,3.8,7.83,11.85]),('left',[1.5,5.0,8.5,12.0]),('right',[1.5,5.,8.5,12.])]:
    for ci,c in enumerate(centres):
        b=Batch();rad=1.58;rise=2.08
        def fp(u,h,d=.13):
            retreat=1-sqrt(max(0,1-(h/RZ)**2))
            return co(side,u,d+(RY if side=='rear' else RX)*retreat,Z0+h)
        th=np.linspace(0,pi,63)
        for a in range(44):
            ang=np.linspace(a*pi/44,(a+1)*pi/44,2)
            grid(b,[[fp(c+k*rad*cos(t),k*rise*sin(t),.115) for t in ang] for k in [.001,.38,.70,1]],panel)
        for k,rr,dd,mm in [(1,.08,.18,cream),(.96,.042,.23,gold),(.89,.075,.2,cream),(.85,.025,.24,bright),(.59,.033,.19,gold)]:
            b.tube([fp(c+k*rad*cos(t),k*rise*sin(t),dd) for t in th],rr,mm,8)
        for s in (-1,1):
            for angle in np.linspace(.11,1.45,11):
                b.tube([fp(c+s*k*rad*cos(angle),k*rise*sin(angle),.165) for k in np.linspace(.20,.838,12)],.014,bright,5)
            for h in np.linspace(.13,rise*.71,13):
                w=rad*.80*sqrt(max(0,1-(h/(rise*.80))**2))
                b.tube([fp(c+s*.11,h,.17),fp(c+s*w,h,.17)],.01,gold,5)
            b.tube([fp(c+s*.075,h,.24) for h in np.linspace(0,rise*.86,23)],.055,cream,8)
        for k,rr,mm in [(1,.058,gold),(.82,.035,cream)]:
            b.tube([fp(c+.34*k*cos(t),rise+.16+.22*k*sin(t),.23) for t in np.linspace(0,2*pi,38,endpoint=False)],rr,mm,7,True)
        for a in np.linspace(.12,pi-.12,15):
            p=fp(c*1+(rad+.04)*cos(a),(rise+.04)*sin(a),.25)
            b.ball(p,(.05,.046,.065),bright,8,5)
        b.done(side.title()+' fanlight %02d  |  raised arch and tracery'%(ci+1),trim)
