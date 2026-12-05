# Only physical fixtures and the actual room should appear in the mirror.
for o in sc.objects:
    if o.type=='LIGHT' and o.data.type=='AREA':
        o.visible_glossy=False;o.visible_transmission=False
        o.data.specular_factor=0
        if hasattr(o.data,'transmission_factor'):o.data.transmission_factor=0
        if 'West salon' in o.name:o.data.energy=38
if ng:
    nodes=ng.nodes;links=ng.links;mx=next(n for n in nodes if n.bl_idname=='ShaderNodeMixShader')
    lp=nodes.new('ShaderNodeLightPath')
    show=op('MAXIMUM',lp.outputs['Is Camera Ray'],op('MAXIMUM',lp.outputs['Is Glossy Ray'],lp.outputs['Is Transmission Ray']))
    gate=op('ADD',.20,op('MULTIPLY',.80,show))
    old=mx.inputs[0].links[0].from_socket;links.new(op('MULTIPLY',old,gate),mx.inputs[0])
mirror_bs=mirror.node_tree.nodes.get('Principled BSDF');mirror_bs.inputs['Base Color'].default_value=(*color('E3DDD6'),1);mirror_bs.inputs['Metallic'].default_value=1.0;mirror_bs.inputs['Roughness'].default_value=.041

# Register the archival gilded fanlight pattern on the other matching
# architectural castings, using the same moulding dimensions as the original.
def record_rays(ob,points):
    data=ob.data
    if data.users>1:ob.data=data.copy();data=ob.data
    attr=data.attributes.get('Original camera rays') or data.attributes.new('Original camera rays','FLOAT_VECTOR','POINT')
    x,y,z=points.T;zz=z-camz;r=np.stack((x*F/960,(-y*sin(pitch)+zz*cos(pitch))*F/960,y*cos(pitch)+zz*sin(pitch)),axis=1)
    attr.data.foreach_set('vector',r.astype(np.float32).ravel());data.update()
for ob in list(trim.objects)+list(newroom.objects):
    nm=ob.name.lower()
    if 'fanlight' not in nm:continue
    points=coords_world(ob)
    if nm.startswith(('left','right')):
        center=(points[:,1].min()+points[:,1].max())/2
        if nm.startswith('left') and center>6.5:continue
        sign=1 if nm.startswith('left') else -1
        dep=(points[:,0]-xl(points[:,1])) if sign==1 else XR-points[:,0]
        p=np.stack((3.8+sign*(points[:,1]-center),YB-dep,points[:,2]),axis=1)
        record_rays(ob,p)
    elif nm.startswith('south'):
        center=(points[:,0].min()+points[:,0].max())/2
        if center<7.4:continue
        p=np.stack((3.8+(points[:,0]-center)*1.07,YB-(points[:,1]-YF),points[:,2]),axis=1);record_rays(ob,p)
marb=next(m for m in bpy.data.materials if m.name.startswith('Conservatory finish  |  Scagliola'))
nt0=marb.node_tree;n0=nt0.nodes;l0=nt0.links;bs0=n0.get('Principled BSDF')
co0=n0.new('ShaderNodeTexCoord');v0=n0.new('ShaderNodeVectorMath');v0.operation='MULTIPLY';v0.inputs[1].default_value=(3.5,4.4,1.8);l0.new(co0.outputs['Object'],v0.inputs[0])
ns0=n0.new('ShaderNodeTexNoise');ns0.inputs['Scale'].default_value=3.4;ns0.inputs['Distortion'].default_value=2.5;ns0.inputs['Detail'].default_value=4.4;l0.new(v0.outputs[0],ns0.inputs[0])
rr=n0.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.18;rr.color_ramp.elements[0].color=(*color('886B5F'),1);rr.color_ramp.elements[1].position=.81;rr.color_ramp.elements[1].color=(*color('D8C0AD'),1)
for t,h in [(.36,'BDA392'),(.46,'CDB7A4'),(.488,'99847A'),(.502,'C8B5A7'),(.548,'E7D4BC'),(.625,'B7A194')]:rr.color_ramp.elements.new(t).color=(*color(h),1)
l0.new(ns0.outputs['Fac'],rr.inputs[0]);l0.new(rr.outputs[0],bs0.inputs['Base Color'])
bs0.inputs['Roughness'].default_value=.29
for ob in trim.objects:
    if 'shadowed gallery' in ob.name.lower():
        for sl in ob.material_slots:
            if 'capitals' in sl.material.name.lower():
                # Keep the photograph in the original forward bays. A new
                # walnut skin finishes the wider salon around it.
                for side in ('west','east') if ob.name.startswith('Left') else ():
                    for idx,u in enumerate([-.83,2.35,-4.68,-7.01]):
                        B=Batch();localbox(B,side,u-1.15,u+1.15,.031,.091,.12,Z0-1.47,wood);B.done(side.title()+' | walnut panel grounds '+str(idx),joinery)
                break
# Uniform glazed joinery for the south entrance, including the door outside
# the source plate's original angular field.
for idx,orig_u in enumerate((.21,3.94,7.72,11.3)):
    k=(XR-xl(YF))/(XR-XL);u=xl(YF)+(orig_u-XL)*k;w=1.33*k
    B=Batch();side='south';spring=2.08;rise=1.30
    shellpanel(B,side,u,w,.07,spring,rise,.20,wood)
    for s in (-1,1):
        cx=u+s*w*.48
        localbox(B,side,cx-w*.423,cx+w*.423,.204,.212,.78,2.04,mirror)
        woodframe(B,side,cx,1.41,.854*w,1.28,.226,.023,gold)
        for z in (1.18,1.61):B.tube([sidepoint(side,cx-w*.42,.227,z),sidepoint(side,cx+w*.42,.227,z)],.0135,wood,6)
        B.tube([sidepoint(side,cx,.23,.78),sidepoint(side,cx,.23,2.038)],.014,wood,6)
        woodframe(B,side,cx,.42,.81*w,.49,.221,.026,darkwood);woodframe(B,side,cx,.42,.76*w,.44,.241,.009,edge)
        ax=u+s*.097
        B.tube([sidepoint(side,ax,.244,.89),sidepoint(side,ax,.278,.91),sidepoint(side,ax,.278,1.18),sidepoint(side,ax,.244,1.21)],.012,edge,8)
    for a in np.linspace(.09,pi-.09,12):
        B.tube([sidepoint(side,u+.15*cos(a),.218,spring+.15*sin(a)),sidepoint(side,u+w*.96*cos(a),.222,spring+(rise-.035)*sin(a))],.011,gold,6)
    archline(B,side,u,w,.04,spring,rise,.239,.031,bronze);B.done('South | French door leaves and brass handles '+str(idx+1),joinery)

B=Batch();side='west';c=-.83
localbox(B,side,c-1.14,c+1.14,.093,.143,1.17,3.42,wood)
for s in (-1,1):
    u=c+s*1.076;localbox(B,side,u-.046,u+.046,.14,.194,1.195,3.37,darkwood)
    B.tube([sidepoint(side,u,.203,1.26),sidepoint(side,u,.203,3.27)],.009,edge,6)
for zz,rr0 in [(3.29,.022),(3.39,.036)]:B.tube([sidepoint(side,c-1.15,.175,zz),sidepoint(side,c+1.15,.175,zz)],rr0,gold,8)
for s in (-1,1):
    xx,yy,zb=sidepoint(side,c+s*.726,.405,1.167)
    B.lathe(xx,yy,[(0,zb),(.067,zb),(.07,zb+.012),(.053,zb+.024),(.030,zb+.032),(.018,zb+.07),(.026,zb+.105),(.017,zb+.123),(.014,zb+.191),(.045,zb+.214),(.046,zb+.224),(.020,zb+.237)],gold,30)
    candle=material('Candle sleeves |');B.lathe(xx,yy,[(.019,zb+.225),(.020,zb+.24),(.018,zb+.435),(.013,zb+.441),(0,zb+.434)],candle,22)
    B.tube([(xx,yy,zb+.431),(xx+.0007,yy,zb+.447)],.002,bronze,5)
for i in range(69):
    t=i/68;u=c-.62+1.24*t;d=.363+.027*sin(t*pi*4);zz=1.185+.014*cos(t*17)
    for s in (-1,1):
        p=np.array(sidepoint(side,u,d,zz));q=np.array(sidepoint(side,u+.063*s,d+.054*rng.random(),zz+.025*rng.random()));v=(p+q)*.5
        B.add([p,v+[.012,0,.006],q,v-[-.005,0,.011]],[(0,1,2),(0,2,3)],fern if i%4 else fern2)
    if i%7==0:B.ball(sidepoint(side,u,d+.018,zz+.022),(.012,.012,.013),berry,12,8)
B.done('Hearth | overmantel joinery, candlesticks and myrtle',joinery)
# Weather glazing above the leadwork covers the tiny joints in the
# original asymmetrical ceiling. The visible inner vault carries the detail.
B=Batch();outer=mat('Roof | protective sky glass','CEE0DE',.045,.43,.50);B.box((XL-.48,YF-.35,ZT+.16),(XR+.5,YB+.35,ZT+.22),outer);B.done('Lantern | outer weather glazing',newroom)
# Close each end of the original photographic tablecloth with a hanging
# hem and soft vertical folds, now visible as the camera passes the table.
B=Batch()
for xx,sign in [(-1.1,-1),(1.05,1)]:
    vs=[];fs=[];ny=49
    for j,t in enumerate(np.linspace(0,1,10)):
        for i,y in enumerate(np.linspace(.12,.84,ny)):
            u=i/(ny-1);fold=sin(12*pi*u)+.23*sin(25*pi*u+.75)
            z=.697+.0011*sin(xx*22+y*13)+.0007*sin(y*43-xx*8)-t*(.204+.012*sin(9*pi*u))
            x=xx+sign*(.009*t+.010*fold*t**.75)
            vs.append((x,y,z))
    for j in range(9):
        for i in range(ny-1):fs.append((j*ny+i,j*ny+i+1,(j+1)*ny+i+1,(j+1)*ny+i))
    B.add(vs,fs,linen,True);B.tube(vs[-ny:],.0016,linen,5)
B.done('Breakfast table | draped end panels and stitched hems',furniture)
B=Batch()
for x,y in [(.69,.49),(-.74,.50)]:
    B.lathe(x,y,[(0,.700),(.065,.700),(.083,.705),(.084,.710),(.079,.711),(.060,.705),(0,.704)],china,48)
    B.ring(x,y,.710,.080,.0008,gold,48)
    B.lathe(x,y,[(0,.705),(.030,.705),(.039,.714),(.044,.738),(.046,.771),(.045,.775),(.043,.774),(.041,.747),(.036,.721),(.026,.713),(0,.711)],china,40)
    B.tube([(x+.043+.021*sin(a),y,.744+.016*cos(a)) for a in np.linspace(0,pi,20)],.0038,china,7)
    B.tube([(x+.095,y-.046,.701),(x+.107,y-.005,.702),(x+.115,y+.045,.704)],[.004,.003,.002],silver,8)
    B.ball((x+.117,y+.054,.704),(.007,.016,.0017),silver,14,7)
B.done('Breakfast table | end-place coffee cups and spoons',furniture)
