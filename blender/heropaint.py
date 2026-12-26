"""Paints a sculpted hero: unwraps it, then colours every texel from its place on the body, so edges stay crisp at any size."""
import bpy, numpy as np
def noise(q,f,seed=0):
    """smooth value noise in 0..1"""
    p=q*f+seed*17.3; i=np.floor(p).astype(np.int64); t=p-i; t=t*t*(3-2*t); out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                n=(i[:,0]+dx)*374761393+(i[:,1]+dy)*668265263+(i[:,2]+dz)*2147483647; n=(n^(n>>13))*1274126177; r=((n^(n>>16))&65535)/65535
                out=out+r*np.where(dx,t[:,0],1-t[:,0])*np.where(dy,t[:,1],1-t[:,1])*np.where(dz,t[:,2],1-t[:,2])
    return out
def fbm(q,f,seed=0): return .55*noise(q,f,seed)+.30*noise(q,f*2.1,seed+1)+.15*noise(q,f*4.3,seed+2)
def unwrap(ob,head):
    me=ob.data; me.uv_layers.new(name="UV"); bpy.context.view_layer.objects.active=ob; vz=np.array([v.co[:] for v in me.vertices]); big=[bool(head(vz[list(p.vertices)].mean(0))) for p in me.polygons]
    for want in (True,False):
        me.polygons.foreach_set("select",[b==want for b in big]); me.update(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.002,scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    # same scale everywhere, then the face three times as fine
    uv=np.zeros(len(me.loops)*2); lay=me.uv_layers["UV"].data; lay.foreach_get("uv",uv); uv=uv.reshape(-1,2)
    area=[0,0]; flat=[0,0]
    for p,b in zip(me.polygons,big):
        a=uv[list(p.loop_indices)]; area[b]+=p.area; x,y=a.T; flat[b]+=abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())/2
    for p,b in zip(me.polygons,big): uv[list(p.loop_indices)]*=(area[b]/flat[b])**.5*(2.3 if b else 1)
    lay.foreach_set("uv",uv.ravel()); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method="FRACTION",margin=.0035); bpy.ops.object.mode_set(mode="OBJECT")
def texels(ob,N):
    me=ob.data; me.calc_loop_triangles(); uv=np.zeros(len(me.loops)*2); me.uv_layers["UV"].data.foreach_get("uv",uv); uv=uv.reshape(-1,2)*N; co=np.array([v.co[:] for v in me.vertices]); no=np.array([v.normal[:] for v in me.vertices]); hd=np.zeros(len(me.vertices)); me.attributes["hard"].data.foreach_get("value",hd); cl=np.zeros(len(me.vertices)*4); me.color_attributes["Col"].data.foreach_get("color",cl); cl=cl.reshape(-1,4)[:,:3]
    data=np.concatenate([co,no,cl,hd[:,None]],1); buf=np.zeros((N,N,10),np.float32); hit=np.zeros((N,N),bool); scale=[]
    for t in me.loop_triangles:
        a,b,c=uv[list(t.loops)]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1.2).astype(int).clip(0,N-1); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1.2).astype(int).clip(0,N-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; w=1-u-v; ins=(u>-.001)&(v>-.001)&(w>-.001); m=ins&~hit[y0:y1+1,x0:x1+1]
        if not m.any(): continue
        P=data[list(t.vertices)]; buf[y0:y1+1,x0:x1+1][m]=u[m][:,None]*P[0]+v[m][:,None]*P[1]+w[m][:,None]*P[2]; hit[y0:y1+1,x0:x1+1]|=m
    return buf,hit
def spread(im,hit,n=6):
    """carry the colours a little past the edge of each piece, so no seam shows"""
    im=im.copy(); h=hit.copy()
    for _ in range(n):
        acc=np.zeros_like(im); cnt=np.zeros(h.shape)
        for ax,s in ((0,1),(0,-1),(1,1),(1,-1)): r=np.roll(h,s,ax); acc+=np.roll(im,s,ax)*r[...,None]; cnt+=r
        new=~h&(cnt>0); im[new]=acc[new]/cnt[new][:,None]; h|=new
    return im
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def image(name,rgb,data=False):
    n=rgb.shape[0]; i=bpy.data.images.new(name,n,n,is_data=data); i.pixels.foreach_set(np.concatenate([rgb,np.ones((n,n,1))],2).astype(np.float32).ravel()); i.pack(); return i
def half(a): return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
def coat(ob,surface,head,N=1024):
    """surface(points, normals, hard colour or nan) gives colour, roughness, metal, glow colour and height"""
    # drawn at twice the size and halved, which smooths every edge
    unwrap(ob,head); buf,hit=texels(ob,N*2); q=buf[hit].astype(float); out=[]
    for k in range(0,len(q),50000): s=q[k:k+50000]; out.append(np.concatenate(surface(s[:,:3],s[:,3:6]/np.linalg.norm(s[:,3:6],axis=1,keepdims=True).clip(1e-6),s[:,6:9],s[:,9]>.5),1))
    big=np.zeros((N*2,N*2,13),np.float32); big[...,9:12]=buf[...,:3]; del buf; big[hit,:9]=np.concatenate(out); big[...,12]=hit; big=half(big); hit=big[...,12]>0; big[hit,:12]/=big[hit,12:]; big=spread(big[...,:12],hit); full=big[...,:9]; pos=big[...,9:]
    h=full[...,8]; near=lambda ax:(np.roll(hit,-1,ax)&np.roll(hit,1,ax)&hit); size=lambda ax:np.linalg.norm(np.roll(pos,-1,ax)-np.roll(pos,1,ax),axis=2).clip(2e-4)
    slope=lambda ax:np.where(near(ax),(np.roll(h,-1,ax)-np.roll(h,1,ax))/size(ax),0).clip(-1.2,1.2); n=np.stack([-slope(1),-slope(0),np.ones((N,N))],2); n/=np.linalg.norm(n,axis=2,keepdims=True)
    me=ob.data; nm=ob.name; mt=me.materials[0]; nt=mt.node_tree; bs=next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED")
    for l in list(bs.inputs["Base Color"].links): nt.links.remove(l)
    def tex(im): t=nt.nodes.new("ShaderNodeTexImage"); t.image=im; return t
    nt.links.new(tex(image(nm+"_c",srgb(full[...,:3]))).outputs[0],bs.inputs["Base Color"])
    mr=nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tex(image(nm+"_m",half(np.stack([np.ones((N,N)),full[...,3],full[...,4]],2)),True)).outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[1],bs.inputs["Roughness"]); nt.links.new(mr.outputs[2],bs.inputs["Metallic"])
    nn=nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(image(nm+"_n",n*.5+.5,True)).outputs[0],nn.inputs["Color"]); nt.links.new(nn.outputs[0],bs.inputs["Normal"])
    if full[...,5:8].max()>.01: nt.links.new(tex(image(nm+"_e",half(srgb(full[...,5:8])))).outputs[0],bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value=1
    me.color_attributes.remove(me.color_attributes["Col"])
