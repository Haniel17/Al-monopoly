"""Turns full-detail car models into light playing pieces: what cannot be seen is removed, the rest is thinned out and its look is baked into one picture.
Usage: CARS_SRC=<folder of .glb files> Blender -b -P real_cars.py -- [name ...]   Sources and makers are listed in cars.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *
from pack_glb import pack
from mathutils.bvhtree import BVHTree
import re, colorsys
HERE=os.path.dirname(os.path.abspath(__file__)); SPEC=json.load(open(os.path.join(HERE,"cars.json"))); SRC=os.environ["CARS_SRC"]; SCALE=.150; RES=1024
def arr(me,what,attr,n,t=np.float32): a=np.empty(len(getattr(me,what))*n,t); getattr(me,what).foreach_get(attr,a); return a.reshape(-1,n) if n>1 else a
def look(m):
    """glass, clear (removed) or solid, plus the sockets that hold its colour"""
    nt=m.node_tree; p=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None) if nt else None
    if not p: return "solid",None
    a=p.inputs["Alpha"]; al=a.default_value; mean=None
    if a.is_linked:
        im=next((n.image for n in nt.nodes if n.type=="TEX_IMAGE" and n.image and any(l.from_socket.name=="Alpha" for l in nt.links if l.from_node==n)),None)
        if im and im.size[0]: px=np.empty(im.size[0]*im.size[1]*im.channels,np.float32); im.pixels.foreach_get(px); al=mean=float(px[3::im.channels].mean()) if im.channels==4 else 1
    tr=p.inputs["Transmission Weight"].default_value; c=p.inputs["Base Color"].default_value[:3]; n=m.name.lower()
    if al<.93 or tr>.3 or re.search(r"glass|window|vidro|windshield|vetro|steklo",n):
        sat=max(c)-min(c)
        if mean is not None and mean<.55: return "clear",p
        if re.search(r"light|lamp|head|lens|optic|fara|phare|led",n) and sat<.3: return "clear",p
        return ("tint" if sat>.35 and max(c)>.3 else "glass"),p
    return "solid",p
def one(name):
    k=SPEC[name]; bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC,k.get("file",name)+".glb")); new=list(bpy.context.selected_objects); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    obs=[]
    for o in new:
        if o.type!="MESH" or not o.data.polygons or re.search(k.get("drop","^$"),o.name,re.I): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); M=o.matrix_world.copy(); me.transform(M)
        if M.determinant()<0: me.flip_normals()
        for i,l in enumerate(me.uv_layers): l.name=f"uv{i}"
        q=bpy.data.objects.new("m",me); scene.collection.objects.link(q); obs.append(q)
    for o in new: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; ob=bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    me=ob.data; ob.name="car"
    if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    kinds=[look(m)[0] if m else "solid" for m in me.materials]; 
    for i,m in enumerate(me.materials):
        for rx,v in k.get("mats",{}).items():
            if m and re.search(rx,m.name,re.I): kinds[i]=v if v in("glass","clear","solid","tint") else kinds[i]
    mats0=list(me.materials); bad=[i for i,x in enumerate(kinds) if x=="clear"]
    def cut(mask):
        bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(mask)[0]],context="FACES"); bm.to_mesh(me); bm.free(); me.update()
    mi=arr(me,"polygons","material_index",1,np.int32); 
    if bad: cut(np.isin(mi,bad))
    # loose shells, joined where their corners touch
    def shells():
        co=arr(me,"vertices","co",3); size=np.ptp(co,0).max(); _,v=np.unique(np.round(co/size*20000).astype(np.int64),axis=0,return_inverse=True); v=v.ravel(); e=v[arr(me,"edges","vertices",2,np.int32)]; lab=np.arange(v.max()+1)
        while True:
            m=np.minimum(lab[e[:,0]],lab[e[:,1]]); new=lab.copy(); np.minimum.at(new,lab[e[:,0]],m); np.minimum.at(new,lab[e[:,1]],m); np.minimum.at(new,e[:,0],m); np.minimum.at(new,e[:,1],m); new=new[new]
            if (new==lab).all(): break
            lab=new
        return co,np.unique(lab[v],return_inverse=True)[1].ravel()
    def boxes(co,s): n=s.max()+1; lo=np.full((n,3),1e9); hi=-lo; np.minimum.at(lo,s,co); np.maximum.at(hi,s,co); return lo,hi
    def fs(s): st=arr(me,"polygons","loop_start",1,np.int32); return s[arr(me,"loops","vertex_index",1,np.int32)[st]]
    # floors and backdrops go
    for _ in range(4):
        co,s=shells(); lo,hi=boxes(co,s); al,ah=co.min(0),co.max(0); d=hi-lo; foot=(d[:,0]*d[:,1])/np.prod((ah-al)[:2]); flat=(d[:,2]<.03*(ah-al)[:2].max())&(foot>.30)&((lo[:,2]-al[2])<.12*(ah-al)[2]) 
        if not flat.any(): break
        print("floor",name,int(flat.sum())); cut(flat[fs(s)]); 
        if not me.polygons: raise Exception("nothing left")
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS"); bm.to_mesh(me); bm.free()
    co=arr(me,"vertices","co",3); al,ah=co.min(0),co.max(0); d=ah-al; turn=(0 if d[1]>=d[0] else 90)+k.get("turn",0); L=k["len"]; w=co@np.array(R(math.radians(turn),3,"Z")).T; al,ah=w.min(0),w.max(0); d=ah-al
    me.transform(S((*[L/d[1]]*3,1))@T((-(al[0]+ah[0])/2,-(al[1]+ah[1])/2,-al[2]))@R(math.radians(turn),4,"Z")); me.update()
    if k.get("taxi"):
        top=float(arr(me,"vertices","co",3)[:,2].max()); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.1,top+.05)); b=bpy.context.object; b.scale=(.62,.20,.17); b.data.materials.append(plain("sign",(.95,.50,.03),.4)); new=[b]
        for r,y in ((0,-.004),(math.pi,.204)):
            bpy.ops.object.text_add(location=(0,y,top-.01),rotation=(math.pi/2,0,r)); t=bpy.context.object; t.data.body="TAXI"; t.data.size=.19; t.data.align_x="CENTER"; t.data.extrude=.004; t.data.materials.append(plain("signtext",(.01,.01,.01),.6)); bpy.ops.object.convert(target="MESH"); new.append(bpy.context.object)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in (*new,ob)]; bpy.context.view_layer.objects.active=ob; bpy.ops.object.transform_apply(location=False); bpy.ops.object.join(); me=ob.data
    if "tyres" in k:  # the model has only loose tread blocks, so give them a carcass
        new=[]
        for x,y,z,r in k["tyres"]:
            for sx in (-1,1): bpy.ops.mesh.primitive_torus_add(major_segments=36,minor_segments=10,major_radius=r-.115,minor_radius=.125,location=(x*sx,y,z),rotation=(0,math.pi/2,0)); b=bpy.context.object; b.data.materials.append(plain("carcass",(.012,.012,.012),.9)); new.append(b)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in (*new,ob)]; bpy.context.view_layer.objects.active=ob; bpy.ops.object.transform_apply(location=False); bpy.ops.object.join(); me=ob.data
    if "under" in k:  # a liner that lies exactly on the paint: push it inwards
        ids=[i for i,m in enumerate(me.materials) if m and re.search(k["under"],m.name)]; st,tt=arr(me,"polygons","loop_start",1,np.int32),arr(me,"polygons","loop_total",1,np.int32); lv=arr(me,"loops","vertex_index",1,np.int32); on=np.repeat(np.isin(arr(me,"polygons","material_index",1,np.int32),ids),tt); vs=np.unique(lv[on]); co=arr(me,"vertices","co",3); print("UNDER",name,len(vs)); co[vs,0]*=.975; co[vs,2]-=.012; me.vertices.foreach_set("co",co.ravel()); me.update()
    # look at it from all around and keep only what is seen
    co=arr(me,"vertices","co",3); me.calc_loop_triangles(); tri=arr(me,"loop_triangles","vertices",3,np.int32); tp=arr(me,"loop_triangles","polygon_index",1,np.int32); tree=BVHTree.FromPolygons(co.tolist(),tri.tolist(),all_triangles=True)
    n=len(me.polygons); vote=np.zeros(n); G=.017; c0=Vector(((0),0,co[:,2].max()/2)); rad=float(np.linalg.norm(np.ptp(co,0)))/2+.1; cast=tree.ray_cast
    for el,step in ((-9,45),(4,20),(22,30),(48,45),(89,360)):
        for az in range(0,360,step):
            a,e=math.radians(az+.5),math.radians(el); f=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); q=f.to_track_quat("Z","Y"); X,Y=q@Vector((1,0,0)),q@Vector((0,1,0)); P=co@np.array([X,Y]).T; x0,y0=P.min(0); x1,y1=P.max(0); o=c0+f*(rad*2); cx,cy=c0.dot(X),c0.dot(Y); D_=-f
            for x in np.arange(x0,x1,G):
                b=o+X*(x-cx)
                for y in np.arange(y0,y1,G):
                    h=cast(b+Y*(y-cy),D_)
                    if h[2] is not None: vote[tp[h[2]]]+=1 if h[1].dot(D_)<0 else -1e-3 if False else -1
    mi=arr(me,"polygons","material_index",1,np.int32); w=np.bincount(mi,np.abs(vote),len(me.materials)); print("LOOKS",name,[(me.materials[i].name,int(w[i])) for i in np.argsort(-w)[:7] if me.materials[i]])
    seen=vote!=0; _,v=np.unique(np.round(co*2000).astype(np.int64),axis=0,return_inverse=True); v=v.ravel(); st,tt=arr(me,"polygons","loop_start",1,np.int32),arr(me,"polygons","loop_total",1,np.int32); lv=v[arr(me,"loops","vertex_index",1,np.int32)]; pf=np.repeat(np.arange(n),tt)
    keys={}; mine=np.split(lv,st[1:]) if (np.diff(st)>0).all() else [lv[a:a+b] for a,b in zip(st,tt)]
    for i in np.nonzero(seen)[0]: keys.setdefault(tuple(sorted(mine[i])),[]).append(i)
    double=[i for g in keys.values() if len(g)>1 for i in sorted(g,key=lambda i:-w[mi[i]])[1:]]; print("DOUBLE",name,len(double))  # the same panel twice: keep the main paint
    for _ in range(2): near=np.zeros(v.max()+1,bool); near[lv[seen[pf]]]=True; z=np.zeros(n,bool); np.logical_or.at(z,pf,near[lv]); seen|=z
    seen[double]=False
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); flip=[bm.faces[i] for i in np.nonzero(vote<0)[0]]; bmesh.ops.reverse_faces(bm,faces=flip); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(~seen)[0]],context="FACES"); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004); bm.to_mesh(me); bm.free(); me.update()
    if "cap" in k:  # one part is far heavier than the rest: thin each paint on its own
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="MATERIAL"); bpy.ops.object.mode_set(mode="OBJECT"); parts=list(bpy.context.selected_objects)
        for q in parts:
            if "remesh" in k and any(m and re.search(k["remesh"],m.name) for m in q.data.materials): bpy.context.view_layer.objects.active=q; m=q.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.03; bpy.ops.object.modifier_apply(modifier="r")
            q.data.calc_loop_triangles(); t=len(q.data.loop_triangles); bpy.context.view_layer.objects.active=q
            if t>k["cap"]: m=q.modifiers.new("d","DECIMATE"); m.ratio=k["cap"]/t; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier="d")
            q.data.calc_loop_triangles(); print("PART",[m.name for m in q.data.materials if m][:2],t,len(q.data.loop_triangles))
        bpy.context.view_layer.objects.active=ob; bpy.ops.object.join(); me=ob.data; k={**k,"tris":10**6}; names={m.name:kinds[i] for i,m in enumerate(mats0) if m}; kinds=[names.get(m.name,"solid") if m else "solid" for m in me.materials]
    me.calc_loop_triangles(); t=len(me.loop_triangles); want=k.get("tris",20000)
    if t>want: m=ob.modifiers.new("d","DECIMATE"); m.ratio=want/t; m.use_collapse_triangulate=True; bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier="d")
    me=ob.data; me.calc_loop_triangles(); print("SEEN",name,n,"->",t,"->",len(me.loop_triangles))
    # wheels: round shells that touch the ground
    co,s=shells(); lo,hi=boxes(co,s); d=hi-lo; c=(hi+lo)/2; r=d[:,2]/2; rou=(np.abs(d[:,1]-d[:,2])<.09*d[:,2])&(r>.23)&(r<.62)&(lo[:,2]<.12)&(np.abs(c[:,0])>.45)&(d[:,0]<.65); W=[]
    if "wheels" in k: W=[(sx*x,y,z,r_) for x,y,z,r_ in k["wheels"] for sx in (-1,1)]
    else:
        for sx in (-1,1):
            for front in (True,False):
                g=[i for i in np.nonzero(rou)[0] if c[i,0]*sx>0 and (c[i,1]<0)==front]
                if g: i=max(g,key=lambda i:r[i]); W.append((c[i,0],c[i,1],c[i,2],r[i]))
    print("WHEELS",name,[tuple(round(float(x),2) for x in w) for w in W]); owner=np.full(len(lo),-1)
    for j,(wx,wy,wz,wr) in enumerate(W):
        far=np.maximum(np.abs(lo[:,1:]-[wy,wz]),np.abs(hi[:,1:]-[wy,wz])).max(1); off=np.linalg.norm(c[:,1:]-[wy,wz],axis=1); owner[(far<wr*1.04)&(off<wr*.95)&(np.abs(c[:,0]-wx)<.32)&(c[:,0]*wx>0)]=j
    face=owner[fs(s)]
    # bake
    uv=me.uv_layers.new(name="atlas") if len(me.uv_layers) else me.uv_layers.new(name="atlas"); src=me.uv_layers[0]; src.active_render=True; me.uv_layers.active=me.uv_layers["atlas"]; bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0012); bpy.ops.object.mode_set(mode="OBJECT")
    for o in scene.objects: o.hide_render=o is not ob
    ims=[bpy.data.images.new(name+x,RES,RES) for x in ("_c","_r")]; ims[1].scale(512,512); ims[1].colorspace_settings.name="Non-Color"; paint=k.get("paint"); plan=[]
    while len(kinds)<len(me.materials): kinds.append("solid")
    for i,m in enumerate(me.materials):
        if not m: m=me.materials[i]=plain("none",(.05,.05,.05))
        nt=m.node_tree; p=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None); N,Lk=nt.nodes.new,nt.links.new; out=N("ShaderNodeOutputMaterial"); em=N("ShaderNodeEmission"); [setattr(x,"is_active_output",False) for x in nt.nodes if x.type=="OUTPUT_MATERIAL"]; out.is_active_output=True; Lk(em.outputs[0],out.inputs[0])
        def sock(n_):
            x=p.inputs[n_] if p else None
            if x and x.is_linked: return x.links[0].from_socket
            v=N("ShaderNodeRGB"); q=x.default_value if x else .5; v.outputs[0].default_value=tuple(q) if hasattr(q,"__len__") else (q,q,q,1); return v.outputs[0]
        ov=next((v for rx,v in k.get("mats",{}).items() if re.search(rx,m.name,re.I) and isinstance(v,list)),None)
        if kinds[i]=="glass": v=N("ShaderNodeRGB"); v.outputs[0].default_value=(.012,.015,.019,1); col=v.outputs[0]; ro,mt=.05,0
        elif ov: v=N("ShaderNodeRGB"); v.outputs[0].default_value=(*hexc(ov[0].lstrip("#")),1); col=v.outputs[0]; ro,mt=ov[1],ov[2]
        else:
            col=sock("Base Color"); ro,mt=sock("Roughness"),sock("Metallic")
            if p and (p.inputs["Emission Color"].is_linked or max(p.inputs["Emission Color"].default_value[:3])>.02) and p.inputs["Emission Strength"].default_value>0: a=N("ShaderNodeVectorMath"); a.operation="ADD"; Lk(col,a.inputs[0]); Lk(sock("Emission Color"),a.inputs[1]); col=a.outputs[0]
        if k.get("taxi") and "sign" not in m.name:  # Omani taxis are white with orange wings
            g=N("ShaderNodeNewGeometry"); xyz=N("ShaderNodeSeparateXYZ"); Lk(g.outputs["Position"],xyz.inputs[0]); a=N("ShaderNodeMath"); a.operation="ABSOLUTE"; Lk(xyz.outputs[1],a.inputs[0]); a2=N("ShaderNodeMath"); a2.operation="GREATER_THAN"; a2.inputs[1].default_value=1.02; Lk(a.outputs[0],a2.inputs[0]); w=N("ShaderNodeSeparateColor"); Lk(col,w.inputs[0]); w2=N("ShaderNodeMath"); w2.operation="GREATER_THAN"; w2.inputs[1].default_value=.55; Lk(w.outputs[2],w2.inputs[0]); mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; Lk(a2.outputs[0],mu.inputs[0]); Lk(w2.outputs[0],mu.inputs[1]); mx=N("ShaderNodeMix"); mx.data_type="RGBA"; Lk(mu.outputs[0],mx.inputs[0]); Lk(col,mx.inputs[6]); mx.inputs[7].default_value=(.90,.24,.01,1); col=mx.outputs[2]
        ao=N("ShaderNodeAmbientOcclusion"); ao.samples=16; ao.inputs["Distance"].default_value=.35; z0=N("ShaderNodeMath"); z0.operation="LESS_THAN"; z0.inputs[1].default_value=.012; Lk(ao.outputs["AO"],z0.inputs[0]); z1=N("ShaderNodeMath"); Lk(ao.outputs["AO"],z1.inputs[0]); Lk(z0.outputs[0],z1.inputs[1])  # two panels in one place would shade each other black
        mr=N("ShaderNodeMapRange"); Lk(z1.outputs[0],mr.inputs[0]); mr.inputs[2].default_value=.75; mr.inputs[3].default_value=.42; sc=N("ShaderNodeVectorMath"); sc.operation="SCALE"; Lk(col,sc.inputs[0]); Lk(mr.outputs[0],sc.inputs["Scale"])
        cb=N("ShaderNodeCombineColor"); cb.inputs[0].default_value=1
        for s_,x,lo_ in ((1,ro,.12),(2,mt,0)):
            if hasattr(x,"links"):
                cl=N("ShaderNodeMapRange"); Lk(x,cl.inputs[0]); cl.inputs[1].default_value=lo_; cl.inputs[3].default_value=lo_; Lk(cl.outputs[0],cb.inputs[s_])
            else: cb.inputs[s_].default_value=x
        ti=N("ShaderNodeTexImage"); un=N("ShaderNodeUVMap"); un.uv_map="atlas"; Lk(un.outputs[0],ti.inputs[0]); nt.nodes.active=ti; plan.append((nt,em,ti,sc.outputs[0] if kinds[i]!="glass" else col,cb.outputs[0]))
    scene.render.engine="CYCLES"; scene.cycles.samples=6; scene.render.bake.margin=4; scene.render.bake.use_selected_to_active=False
    try:
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL"; pr.get_devices(); [setattr(x,"use",True) for x in pr.devices]; scene.cycles.device="GPU"
    except Exception as e: print("CPU",e)
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    for j in (0,1):
        for nt,em,ti,a,b in plan: ti.image=ims[j]; nt.nodes.active=ti; nt.links.new((a,b)[j],em.inputs[0])
        bpy.ops.object.bake(type="EMIT"); ims[j].pack()
    fin=bpy.data.materials.new("car"); fin.use_nodes=True; nt=fin.node_tree; p=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); a=nt.nodes.new("ShaderNodeTexImage"); a.image=ims[0]; b=nt.nodes.new("ShaderNodeTexImage"); b.image=ims[1]; sp=nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(a.outputs[0],p.inputs["Base Color"]); nt.links.new(b.outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[1],p.inputs["Roughness"]); nt.links.new(sp.outputs[2],p.inputs["Metallic"])
    # one body and four wheels
    out=[]
    for j in range(-1,len(W)):
        keep=face==j
        if not keep.any(): continue
        m2=me.copy(); bm=bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(~keep)[0]],context="FACES")
        for f in bm.faces: f.smooth=True; f.material_index=0
        for e in bm.edges: e.smooth=e.calc_face_angle(3)<math.radians(38)
        at=Vector(W[j][:3]) if j>=0 else Vector(); bm.transform(S((SCALE,)*3+(1,))@T(-at)); bm.to_mesh(m2); bm.free(); m2.materials.clear(); m2.materials.append(fin)
        for l in [l.name for l in m2.uv_layers if l.name!="atlas"]: m2.uv_layers.remove(m2.uv_layers[l])
        while len(m2.color_attributes): m2.color_attributes.remove(m2.color_attributes[0])
        q=bpy.data.objects.new("body" if j<0 else f"wheel{j}",m2); scene.collection.objects.link(q); q.location=at*SCALE; out.append(q)
    bpy.data.objects.remove(ob); bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in out]; to=os.path.join(OUT,"pieces",name+".glb")
    bpy.ops.export_scene.gltf(filepath=to,export_format="GLB",use_selection=True,export_image_format="WEBP",export_image_quality=82,export_yup=True,export_apply=True); print("BUILT",name,pack(to)//1024,"KB"); portrait(name,out,yaw=40,pitch=13)
    if CHECK: portrait(name,out,yaw=40,pitch=16,out=os.path.join(CHECK,name+"-a.png")); portrait(name,out,yaw=220,pitch=20,out=os.path.join(CHECK,name+"-b.png"))
    for o in out: bpy.data.objects.remove(o)
    for coll in (bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in list(coll):
            if not x.users: coll.remove(x)
for n in SPEC:
    if wanted(n) and not SPEC[n].get("skip"):
        try: one(n)
        except Exception as e: import traceback; traceback.print_exc(); print("FAILED",n,e)
