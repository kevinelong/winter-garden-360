pic=bpy.data.images.load(str(root/'Side-Guest.png'));pic.name='Side guest | reconstructed rear view';pic.pack()
pm=bpy.data.materials.new('Side guest | photographed wool and hair');pm.use_nodes=True;nt=pm.node_tree;n=nt.nodes;lk=nt.links
tex=n.new('ShaderNodeTexImage');tex.image=pic;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.84
lk.new(tex.outputs['Color'],bs.inputs['Base Color']);em=n.new('ShaderNodeEmission');lk.new(tex.outputs['Color'],em.inputs[0]);em.inputs[1].default_value=.82
mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.84;lk.new(bs.outputs[0],mix.inputs[1]);lk.new(em.outputs[0],mix.inputs[2])
tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');lk.new(tex.outputs['Alpha'],mx.inputs[0]);lk.new(tr.outputs[0],mx.inputs[1]);lk.new(mix.outputs[0],mx.inputs[2]);lk.new(mx.outputs[0],n.get('Material Output').inputs[0])
atlas=np.load(root/'side-guest.npz');points=atlas['uv'];tri=atlas['tri']
center=np.array([-.86,1.05,0]);axis=center.copy();axis/=np.linalg.norm(axis);side=np.array([axis[1],-axis[0],0]);up=np.array([0.,0.,1.])
front=[];back=[];uv=[]
for u,v in points:
    q=center+side*((u-.50)*.800)+up*(1.440-.916*v)
    body=exp(-((u-.49)/.35)**2-((v-.69)/.36)**2);head=exp(-((u-.46)/.18)**2-((v-.22)/.20)**2)
    front.append(q-axis*(.081*body+.077*head));back.append(q+axis*(.016+.102*body+.109*head));uv.append((u,1-v))
nn=len(points);fs=[tuple(reversed(t)) for t in tri.tolist()];idx=[0]*len(fs);edges={}
for f in fs:
    for a,b in zip(f,f[1:]+f[:1]):
        key=tuple(sorted((a,b)))
        if key in edges:del edges[key]
        else:edges[key]=(a,b)
for f in fs.copy():fs.append(tuple(i+nn for i in f[::-1]));idx.append(1 if points[f[0],1]<.46 else 2)
for a,b in edges.values():fs.append((b,a,a+nn,b+nn));idx.append(1 if points[a,1]<.46 else 2)
objmesh('Side guest | seated rear three-quarter study',front+back,fs,[pm,material('Portrait  |  dark chestnut'),material('Portrait  |  black cherry')],idx,guest,[True]*len(fs),uv+uv)
make_instance('Side guest | walnut chair',chairmesh,guest,mat3(center[0],center[1]+.015,0,.66))
src=next(o for o in guest.objects if 'lap, trousers' in o.name)
du=src.copy();guest.objects.link(du);du.name='Side guest | seated lower body'
du.matrix_world=Matrix.Translation(tuple(center+np.array([0,.018,0])))@Matrix.Rotation(pi-.68,4,'Z')@Matrix.Translation((-.046,-1.17,0))@src.matrix_world
