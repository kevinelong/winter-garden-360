pine=[mat('Fir needles  |  '+name,h,0,.65) for name,h in [('deep green','142B23'),('forest','244432'),('balsam','37573E'),('new growth','546747'),('warm tips','69704C')]]
bark=patmat('Fir trunks  |  bark','433426','78634A',8)
baubles=[mat('Blown glass  |  '+name,h,met,rough) for name,h,met,rough in [('oxblood','A51B30',.72,.19),('claret','681F35',.44,.26),('sapphire','125B9C',.70,.12),('peacock','1B7883',.73,.19),('gold','E1B957',.85,.17),('pearl','D9C5B6',.58,.21)]]
treebulbs=[mat('Fairy light  |  '+str(i),h,.02,.18,e) for i,(h,e) in enumerate([('FFF1CE',5),('FFD189',4),('FFF5DF',6),('EBC6AD',4)])]
def fir(label,tipx,tipv,y,basez,radius):
    x,_,top=ray(tipx,tipv,y);H=top-basez
    wood=Batch();needles=Batch();glint=Batch();decor=Batch()
    wood.lathe(x,y,[(H*.039,basez),(H*.030,basez+H*.34),(.009,top)],bark,15)
    # Build the branches from many flattened, individually serrated fir sprays.
    def spray(start,end,wide,seed):
        a=np.array(start);b=np.array(end);vec=b-a;mag=np.linalg.norm(vec[:2])
        if mag<.002:return
        left=np.array([-vec[1]/mag,vec[0]/mag,0])
        vs=[];fs=[];count=13
        for j in range(count):
            t=j/(count-1);p=a+vec*t;p[2]+=.18*wide*sin(pi*t)
            taper=(sin(pi*(t*.91+.035))**.64)*(1-.20*t)
            sz=wide*taper
            for s in (-1,1):
                tip=p+left*(s*sz*rng.uniform(.83,1.17))+vec*rng.uniform(.06,.15)
                tip[2]+=(.15+.14*sin(t*2*pi+seed))*sz
                i=len(vs);vs.extend([tuple(p),tuple(p+vec*.12+left*s*sz*.18),tuple(tip),tuple(p+vec*.16)])
                fs.extend([(i,i+1,i+2),(i+1,i+3,i+2)])
        needles.add(vs,fs,rng.choices(pine,[2,6,7,4,1])[0])
    layers=max(20,int(H*8))
    for j in range(layers):
        t=(j+.25)/(layers+.5);h=basez+H*(.11+.88*t)
        rad=radius*(1-t)**.80
        number=max(6,int(17*(1-t)**.4))
        for k in range(number):
            az=k*2*pi/number+j*2.39+rng.uniform(-.13,.13);r=rad*rng.uniform(.85,1.13)
            def loc(d,off,z):
                return (x+d*cos(az)-off*sin(az),y+d*sin(az)+off*cos(az),h+z)
            end=loc(r,0,-.16*r);wood.tube([loc(.0,0,.045*r),loc(r*.47,0,-.03*r),end],max(.002,r*.011),pine[1],4)
            for l in range(11):
                u=(l+1)/12.
                for side in (-1,1):
                    delta=r*(.32*(1-u)+.06)*rng.uniform(.8,1.20)
                    a=loc(r*u,0,-.14*r*u)
                    bb=loc(r*(u+.15),side*delta,-r*.14*u-r*.1*(1-u))
                    spray(a,bb,r*(.146-.057*u),j+k)
            spray(loc(r*.68,0,-.13*r),loc(r*1.075,0,-.12*r),r*.087,j)
    # Asymmetric ornament placement and long spirals of tiny warmly tinted lights.
    wire=mat('Fairy lights  |  '+label+' green cord','2F3628',.25,.64)
    for strand in range(2):
        path=[];last=None
        for j,t in enumerate(np.linspace(.014,.995,400)):
            a=t*2*pi*(8 if strand==0 else 7)+strand*2.61
            rad=radius*(1-t)**.79*(.94+.055*sin(t*54+strand))
            zz=basez+H*(.11+.878*t)-.021*H*sin(a*3+.4)
            p=(x+rad*cos(a),y+rad*sin(a),zz);path.append(p)
            if j%2==0:
                sz=(.0017+.0019*rng.random())*H
                glint.ball(p,(sz,sz,sz*1.20),rng.choice(treebulbs),7,5)
        decor.tube(path,.0016*H,wire,4)
    for j in range(int(H*49)):
        t=1-rng.random()**.70;r=radius*(1-t)**.79*rng.uniform(1.015,1.125);a=rng.uniform(0,2*pi)
        zz=basez+H*(.12+.86*t);sz=H*rng.uniform(.010,.021)*(1-.34*t)
        xx=x+r*cos(a);yy=y+r*sin(a);decor.ball((xx,yy,zz),(sz,sz,sz*1.025),rng.choices(baubles,[6,3,4,2,4,3])[0],14,9)
        decor.lathe(xx,yy,[(sz*.23,zz+sz*.98),(sz*.23,zz+sz*1.17)],bright,8)
    wood.done(label+'  |  trunk and boughs',evergreen);needles.done(label+'  |  layered fir sprays',evergreen)
    glint.done(label+'  |  individual fairy lights',evergreen);decor.done(label+'  |  glass ornaments and cable',evergreen)
fir('Window fir',932,349,6.82,.035,1.28)
fir('Gallery fir',774,564,8.52,.03,.76)
