"""Stores positions, normals and picture coordinates of a .glb as small whole numbers, which every browser can draw directly."""
import json, struct, numpy as np
KIND={"SCALAR":1,"VEC2":2,"VEC3":3}; TYPE={5126:np.float32,5123:np.uint16,5125:np.uint32}
def pack(path):
    b=open(path,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); data=b[28+n:]; out=bytearray(); views=[]; acc=[]
    def view(raw,**kw):
        while len(out)%4: out.append(0)
        views.append(dict(buffer=0,byteOffset=len(out),byteLength=len(raw),**kw)); out.extend(raw); return len(views)-1
    def read(i): a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; k=KIND[a["type"]]; return np.frombuffer(data,TYPE[a["componentType"]],a["count"]*k,v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    def add(a,ctype,typ,stride,**kw):
        pad=stride-a.dtype.itemsize*a.shape[1]; raw=a if not pad else np.concatenate([a,np.zeros((len(a),pad//a.dtype.itemsize),a.dtype)],1)
        acc.append(dict(bufferView=view(raw.tobytes(),byteStride=stride,target=34962),componentType=ctype,normalized=True,count=len(a),type=typ,**kw)); return len(acc)-1
    for nd in j["nodes"]:
        if "mesh" not in nd: continue
        assert "rotation" not in nd and "scale" not in nd; prims=j["meshes"][nd["mesh"]]["primitives"]; P=[read(p["attributes"]["POSITION"]) for p in prims]; lo=np.min([p.min(0) for p in P],0); hi=np.max([p.max(0) for p in P],0); c=(lo+hi)/2; s=float((hi-lo).max()/2)
        nd["translation"]=[float(x) for x in np.array(nd.get("translation",(0,0,0)))+c]; nd["scale"]=[s]*3
        for p,q in zip(prims,P):
            A=p["attributes"]; u=np.round((q-c)/s*32767).astype(np.int16); new=dict(POSITION=add(u,5122,"VEC3",8,min=[int(x) for x in u.min(0)],max=[int(x) for x in u.max(0)]),NORMAL=add(np.round(read(A["NORMAL"])*127).astype(np.int8),5120,"VEC3",4))
            if "TEXCOORD_0" in A: new["TEXCOORD_0"]=add(np.round(np.clip(read(A["TEXCOORD_0"]),0,1)*65535).astype(np.uint16),5123,"VEC2",4)
            i=read(p["indices"]).ravel(); wide=i.max()>65534; acc.append(dict(bufferView=view(i.astype(np.uint32 if wide else np.uint16).tobytes(),target=34963),componentType=5125 if wide else 5123,count=len(i),type="SCALAR")); p["attributes"]=new; p["indices"]=len(acc)-1
    for im in j.get("images",[]): v=j["bufferViews"][im["bufferView"]]; o=v.get("byteOffset",0); im["bufferView"]=view(data[o:o+v["byteLength"]])
    j["bufferViews"]=views; j["accessors"]=acc; j["buffers"]=[dict(byteLength=len(out))]
    for k in ("extensionsUsed","extensionsRequired"): j[k]=sorted(set(j.get(k,[]))|{"KHR_mesh_quantization"})
    while len(out)%4: out.append(0)
    t=json.dumps(j,separators=(",",":")).encode(); t+=b" "*(-len(t)%4); open(path,"wb").write(struct.pack("<III",0x46546C67,2,28+len(t)+len(out))+struct.pack("<II",len(t),0x4E4F534A)+t+struct.pack("<II",len(out),0x4E4942)+bytes(out)); return 28+len(t)+len(out)
