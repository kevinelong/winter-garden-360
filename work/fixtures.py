def lustre(label,u,v,y,rpx,style='basket'):
    x,_,base=ray(u,v,y);R=widthpx(rpx,y,v);b=Batch();glass=Batch();rod=Batch()
    def polar(r,a,h):return(x+R*r*cos(a),y+R*r*sin(a),base+R*h)
    def bead(p,rr,m=crystal):
        glass.ball(p,(R*rr,R*rr,R*rr*1.32),m,7,4,True)
    # Turned central spindle, bell, collar and drop.
    prof=[(.001,-.13),(.084,-.04),(.14,.025),(.115,.09),(.072,.15),(.19,.20),(.17,.24),(.065,.29),(.05,1.22),(.19,1.30),(.21,1.36),(.10,1.46),(.065,1.59),(.10,1.71),(.09,1.82),(.045,1.93),(.07,2.16),(.045,2.35),(.16,2.46),(.14,2.55),(.065,2.62),(.025,3.12)]
    b.lathe(x,y,[(R*r,base+R*h) for r,h in prof],bright,44)
    for h,r in [(.16,.19),(.25,.23),(.99,.89),(1.075,.95),(1.19,.91),(1.36,.67),(2.5,.18)]:
        b.ring(x,y,base+R*h,R*r,R*(.032 if h>1 else .024),gold,64)
    # The open basket consists of crystal chains drawn along a bell profile.
    for k in range(64):
        a=2*pi*k/64
        pts=[]
        for j,t in enumerate(np.linspace(0,1,17)):
            rr=.17+.76*sin(t*pi/2)**.8;h=.13+.92*t**1.31
            p=polar(rr,a,h);pts.append(p)
            bead(p,.021 if k%4 else .029,crystal if (j+k)%13 else bright)
        glass.tube(pts,R*(.014 if k%8==0 else .006),bronze if k%8==0 else bright,5)
    # Opaline light sits behind the outer faceted strings in each basket.
    liner=mat(label+'  |  honeyed inner diffuser','FFDE92',.07,.23,.77,.15)
    b.lathe(x,y,[(R*r,base+R*z) for r,z in [(.13,.20),(.37,.29),(.60,.43),(.77,.65),(.847,.91),(.852,1.015)]],liner,48)
    for k in range(8):
        a=2*pi*k/8
        pp=[polar(.19+.77*sin(t*pi/2)**.8,a,.13+.92*t**1.31) for t in np.linspace(0,1,25)]
        b.tube(pp,R*.020,bronze,7)
        for aa in (-1,1):
            pp=[polar(r,a+aa*off,h) for r,off,h in [(.89,0,1.04),(.95,.025,1.11),(.99,.078,1.16),(.96,.103,1.20),(.93,.078,1.21)]]
            b.tube(pp,R*.018,gold,6)
    for k in range(12):
        a=k*2*pi/12
        # Side arms curl outward from the central shaft.
        pts=[polar(rr,a+.06*sin(t*pi),h) for t,(rr,h) in enumerate([(.10,1.29),(.27,1.18),(.46,1.08),(.69,1.04),(.90,1.11),(.99,1.24),(.94,1.32)])]
        b.tube(pts,R*.026,bright,8)
        xx,yy,zz=polar(.94,a,1.30)
        b.lathe(xx,yy,[(rr*R,zz+h*R) for rr,h in [(.022,0),(.067,.018),(.065,.045),(.030,.062),(.025,.21)]],bright,16)
        glass.ball((xx,yy,zz+.26*R),(.033*R,.033*R,.087*R),flame,9,7)
        # Drooping crystal festoons and crystal spear above each arm.
        pp=[]
        for t in np.linspace(0,1,18):
            p=polar(.92-.035*sin(t*pi),a+t*pi/6,1.16-.105*sin(t*pi));pp.append(p);bead(p,.027)
        b.tube(pp,R*.009,bright,5)
        for t in np.linspace(0,1,24):
            p=polar(.83*(1-t)**1.14+.05,a,1.27+t*1.10-.23*sin(pi*t));bead(p,.022)
        for j in range(3):
            ang=a+j*.13
            pp=polar(.91,ang,1.02);length=.12+.06*(j%2)
            b.tube([pp,(pp[0],pp[1],pp[2]-R*length)],R*.007,bright,4)
            bead((pp[0],pp[1],pp[2]-R*length),.035)
    for k in range(8):
        a=k*pi/4
        pp=[polar(r,a,h) for r,h in [(.027,3.08),(.057,2.83),(.148,2.67),(.223,2.54),(.20,2.45),(.12,2.43)]]
        b.tube(pp,R*.016,bright,7)
    for k in range(5):
        a=k*2*pi/5
        for s in (-1,1):
            pts=[polar(r,a+s*ang,h) for r,ang,h in [(.035,.03,2.96),(.082,.055,2.86),(.075,.10,2.77),(.105,.16,2.70),(.126,.14,2.63),(.13,.1,2.57),(.18,.12,2.54)]]
            b.tube(pts,R*.013,bronze,6)
        pp=polar(.165,a,2.49)
        glass.ball((pp[0],pp[1],pp[2]-.071*R),(.024*R,.024*R,.077*R),crystal,8,5,True)
    rod.tube([(x,y,base+R*3.02),(x,y,Z-.18)],max(.011,R*.014),bronze,9)
    for h in np.arange(base+R*3.05,Z-.2,.24):
        rod.ring(x,y,h,.022,.005,bright,10)
    rod.done(label+'  |  suspension',lamps);b.done(label+'  |  cast brass frame',lamps);glass.done(label+'  |  cut crystals and flame tips',lamps)
    pointlight(label+'  |  candle glow',(x,y,base+.80*R),36*R*R,'FFD491',R*.53)
lustre('01  •  Near basket',473,137,3.60,107)
lustre('02  •  Centre basket',481,438,5.75,80)
lustre('03  •  Far basket',744,589,9.22,45)
def pendant(u,v,y,rpx):
    x,_,z=ray(u,v,y);r=widthpx(rpx,y,v);b=Batch()
    b.ball((x,y,z),(r,r,r*.96),opal,32,19)
    for h,rr in [(0,1.015),(.64,.78),(-.89,.47),(.89,.48)]:b.ring(x,y,z+h*r,rr*r,.044*r,gold)
    for k in range(8):
        a=k*pi/4
        b.tube([(x+r*1.018*cos(t)*cos(a),y+r*1.018*cos(t)*sin(a),z+r*.98*sin(t)) for t in np.linspace(-1.29,1.29,21)],.029*r,bronze,6)
    b.lathe(x,y,[(.01*r,z-1.38*r),(.14*r,z-1.14*r),(.12*r,z-r),(.42*r,z-.87*r)],bright,24)
    b.lathe(x,y,[(.41*r,z+.89*r),(.36*r,z+1.03*r),(.13*r,z+1.17*r),(.08*r,z+1.35*r)],gold,24)
    b.tube([(x,y,z+1.30*r),(x,y,Z0-.45)],.016,bronze)
    b.done('Gallery  |  opal pendant '+str(u),lamps)
    pointlight('Pendant '+str(u),(x+.15,y,z),18,'FFDAA7',r*.65)
pendant(95,538,4.05,28);pendant(204,617,7.12,18)
for i,u in enumerate([378,586,804,1010]):
    x,y,z=ray(u,448,13.0);b=Batch()
    b.ball((x,y,z),(.165,.12,.202),opal,20,12)
    for k in range(12):
        a=k*pi/6
        b.tube([(x+r*cos(a),y+.07,z+r*sin(a)) for r in (.18,.25,.30 if k%2 else .34)],[.012,.024,.01],gold,6)
    b.done('Cornice  |  gilded sunburst '+str(i+1),lamps)
    pointlight('Warm cornice wash '+str(i+1),(x,y-.2,z+.04),45,'FFDE93',.16)
