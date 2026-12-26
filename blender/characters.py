"""Sculpts, rigs and animates the people and animals. Usage: Blender -b -P characters.py -- [name ...]
Bodies are blended volumes turned into one smooth skin; every character faces -y (three.js +z)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *
import numpy as np
NAME=""; V3=lambda *a: np.array(a,float)
prims=[]; hard=[]; bones={}; order=[]
def bone(n,at,parent=None): bones[n]=(Vector(at),parent); order.append(n)
def cap(b,a,c,r0,r1,col,k=.03): prims.append((b,"cap",(V3(*a),V3(*c),r0,r1),col,k))
def ell(b,c,r,col,k=.03,rot=None): prims.append((b,"ell",(V3(*c),V3(*r),None if rot is None else np.array(Matrix.Rotation(rot[0],3,rot[1]))),col,k))
def sdf(p,q):
    if p[1]=="cap":
        a,b,r0,r1=p[2]; ab=b-a; t=np.clip(((q-a)@ab)/(ab@ab),0,1); return np.linalg.norm(q-a-t[:,None]*ab,axis=1)-(r0+(r1-r0)*t)
    c,r,m=p[2]; d=q-c
    if m is not None: d=d@m
    k0=np.linalg.norm(d/r,axis=1); k1=np.linalg.norm(d/(r*r),axis=1); return np.where(k1>1e-9,k0*(k0-1)/np.maximum(k1,1e-9),-r.min())
def field(q):
    out=np.full(len(q),9.0)
    for p in prims:
        d=sdf(p,q); k=p[4]; h=np.maximum(k-np.abs(out-d),0)/k; out=np.minimum(out,d)-h*h*k*.25
    return out
def tube(b,pts,radii,col,n=8): hard.append((b,"tube",(pts,radii,n),col))
def orb(b,c,r,col): hard.append((b,"orb",(c,r),col))
def skin(voxel):
    """surface nets over the blended volume"""
    lo=np.min([np.minimum(p[2][0],p[2][1])-max(p[2][2:4]) if p[1]=="cap" else p[2][0]-p[2][1].max() for p in prims],axis=0)-voxel*3
    hi=np.max([np.maximum(p[2][0],p[2][1])+max(p[2][2:4]) if p[1]=="cap" else p[2][0]+p[2][1].max() for p in prims],axis=0)+voxel*3
    n=np.ceil((hi-lo)/voxel).astype(int); ax=[lo[i]+np.arange(n[i])*voxel for i in range(3)]; g=np.stack(np.meshgrid(*ax,indexing="ij"),-1); F=field(g.reshape(-1,3)).reshape(n)
    c=np.array([[i,j,k] for i in (0,1) for j in (0,1) for k in (0,1)]); acc=np.zeros((*(n-1),3)); cnt=np.zeros(n-1); s=lambda o:F[o[0]:n[0]-1+o[0],o[1]:n[1]-1+o[1],o[2]:n[2]-1+o[2]]
    for a in range(8):
        for b in range(a+1,8):
            if abs(c[a]-c[b]).sum()!=1: continue
            fa,fb=s(c[a]),s(c[b]); m=(fa<0)!=(fb<0); t=np.where(m,fa/np.where(m,fa-fb,1),0); acc+=np.where(m[...,None],c[a]+t[...,None]*(c[b]-c[a]),0); cnt+=m
    act=cnt>0; idx=-np.ones(n-1,int); idx[act]=np.arange(act.sum()); cell=np.argwhere(act); verts=lo+(cell+acc[act]/cnt[act][:,None])*voxel; quads=[]
    for d in range(3):
        u,v=(d+1)%3,(d+2)%3; sl=[slice(1,-1)]*3; e1=[slice(1,-1)]*3; sl[d]=slice(0,-1); e1[d]=slice(1,None); A,B=F[tuple(sl)]<0,F[tuple(e1)]<0
        for flip,mask in ((False,A&~B),(True,~A&B)):
            p=np.argwhere(mask); p[:,u]+=1; p[:,v]+=1; o=np.zeros((4,3),int); o[1,u]=o[2,u]=-1; o[2,v]=o[3,v]=-1; q=np.stack([idx[tuple((p+k).T)] for k in o],1); quads.append(q[:,::-1] if flip else q)
    return verts,np.concatenate(quads)
ORB=(10,7)
def build(voxel,scale,paint=None,soft=.55,tris=None):
    v,f=skin(voxel); D=np.stack([sdf(p,v) for p in prims],1); cols=np.array([p[3] for p in prims],float); w=np.exp(-np.maximum(D-D.min(1,keepdims=True),0)/(voxel*soft)); col=(w@cols)/w.sum(1,keepdims=True)
    near=D.argmin(1)
    if paint is not None: col=paint(v,col,np.array([p[0] for p in prims])[near])
    W=np.zeros((len(v),len(order))); B=np.array([order.index(p[0]) for p in prims])
    for b in range(len(order)):
        if (B==b).any(): W[:,b]=np.exp(-np.maximum(D[:,B==b].min(1)-D.min(1),0)/.022)
    W/=W.sum(1,keepdims=True); W[W<.03]=0; W/=W.sum(1,keepdims=True)
    V=[tuple(x) for x in v]; Fc=[tuple(map(int,x)) for x in f]; Cs=[tuple(c) for c in col]; Ws=[{order[i]:float(r[i]) for i in np.nonzero(r)[0]} for r in W]
    for b,kind,a,c in hard:
        bm=bmesh.new()
        if kind=="orb": bmesh.ops.create_uvsphere(bm,u_segments=ORB[0],v_segments=ORB[1],radius=1); bmesh.ops.transform(bm,matrix=T(a[0])@S((*(a[1] if isinstance(a[1],tuple) else (a[1],)*3),1)),verts=bm.verts)
        else:
            pts=[Vector(p) for p in a[0]]; rr=[]
            for i,p in enumerate(pts):
                d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized().to_track_quat('Z','Y').to_matrix(); rr.append([bm.verts.new(p+d@Vector((a[1][i]*math.cos(k*math.tau/a[2]),a[1][i]*math.sin(k*math.tau/a[2]),0))) for k in range(a[2])])
            for A,Bb in zip(rr,rr[1:]):
                for i in range(a[2]): bm.faces.new((A[i],A[(i+1)%a[2]],Bb[(i+1)%a[2]],Bb[i]))
            bm.faces.new(rr[0][::-1]); bm.faces.new(rr[-1])
        bm.verts.index_update(); o=len(V); V+=[tuple(x.co) for x in bm.verts]; Fc+=[tuple(o+x.index for x in fc.verts) for fc in bm.faces]; Cs+=[tuple(c)]*len(bm.verts); Ws+=[{b:1.0}]*len(bm.verts); bm.free()
    me=bpy.data.meshes.new(NAME); me.from_pydata(V,[],Fc); me.update(); at=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); at.data.foreach_set("color",np.concatenate([np.array(Cs),np.ones((len(Cs),1))],1).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    me.attributes.new("hard","FLOAT","POINT").data.foreach_set("value",[0.0]*len(v)+[1.0]*(len(Cs)-len(v)))
    m=plain(NAME+"_skin",(1,1,1),.72); nt=m.node_tree; vc=nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"; nt.links.new(vc.outputs[0],next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED").inputs["Base Color"]); me.materials.append(m)
    ob=bpy.data.objects.new(NAME,me); scene.collection.objects.link(ob)
    dm=ob.modifiers.new("d","DECIMATE"); dm.ratio=min(1,tris/sum(len(p.vertices)-2 for p in me.polygons)) if tris else .62
    arm=bpy.data.armatures.new(NAME+"_rig"); rig=bpy.data.objects.new(NAME+"_rig",arm); scene.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode="EDIT")
    for n in order: h,p=bones[n]; e=arm.edit_bones.new(n); e.head=h; e.tail=h+Vector((0,0,.08)); e.roll=0; e.parent=arm.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode="OBJECT")
    for n in order: g=ob.vertex_groups.new(name=n); [g.add([i],w[n],"REPLACE") for i,w in enumerate(Ws) if n in w]
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    if ob.modifiers: bpy.ops.object.modifier_apply(modifier="d")
    ob.parent=rig; md=ob.modifiers.new("rig","ARMATURE"); md.object=rig; rig.scale=(scale,)*3; return rig,ob
def animate(rig,name,frames,fn):
    rig.animation_data_create(); act=bpy.data.actions.new(name); rig.animation_data.action=act
    for pb in rig.pose.bones: pb.rotation_mode="XYZ"
    for f in range(0,frames+1,2):
        pose=fn(f/frames*math.tau)
        for n in order:
            pb=rig.pose.bones[n]; r=pose.get(n,(0,0,0)); pb.rotation_euler=r[:3]; pb.keyframe_insert("rotation_euler",frame=f)
            if n==order[0]: l=pose.get("loc",(0,0,0)); pb.location=(l[0],l[2],-l[1]); pb.keyframe_insert("location",frame=f)
    tr=rig.animation_data.nla_tracks.new(); tr.name=name; tr.strips.new(name,0,act); rig.animation_data.action=None
sin,cos=math.sin,math.cos
SK=(.50,.28,.16); WH=(.86,.84,.79); BK=(.015,.012,.01); GO=(.80,.50,.12)
# bones point up, so rot x = swing forward/back, y = turn, z = lean sideways

def human(robe,trim,shoe,female=False):
    bone("hips",(0,0,.42)); bone("legL",(.07,0,.40),"hips"); bone("legR",(-.07,0,.40),"hips"); bone("chest",(0,0,.52),"hips"); bone("head",(0,-.01,.74),"chest")
    for s,n in ((1,"L"),(-1,"R")): bone("arm"+n,(.135*s,0,.67),"chest"); bone("fore"+n,(.19*s,-.01,.53),"arm"+n)
    for s,n in ((1,"L"),(-1,"R")):
        cap("leg"+n,(.062*s,0,.40),(.075*s,.0,.12),.105,.108 if not female else .125,robe,.07); ell("leg"+n,(.07*s,-.045,.032),(.045,.085,.032),shoe,.012); cap("leg"+n,(.07*s,0,.05),(.07*s,0,.12),.032,.032,SK,.01)
        cap("arm"+n,(.135*s,0,.66),(.19*s,0,.53),.050,.050,robe,.03); cap("fore"+n,(.19*s,0,.53),(.195*s,-.05,.42),.048,.056,robe,.02); ell("fore"+n,(.197*s,-.066,.375),(.030,.032,.042),SK,.012)
    cap("hips",(0,0,.36),(0,0,.52),.125,.118,robe,.06); cap("chest",(0,0,.52),(0,0,.64),.115,.108,robe,.05); cap("chest",(-.085,0,.665),(.085,0,.665),.062,.062,robe,.04); cap("chest",(0,-.005,.68),(0,-.01,.76),.045,.045,SK,.02)
    ell("head",(0,-.01,.865),(.112,.110,.122),SK,.02); ell("head",(0,-.122,.850),(.017,.022,.020),SK,.012); [ell("head",(.112*s,0,.86),(.016,.024,.030),SK,.01) for s in (-1,1)]
    for s in (-1,1): orb("head",(.042*s,-.108,.878),(.0165,.012,.022),BK); orb("head",(.047*s,-.118,.885),(.005,.004,.006),(1,1,1)); tube("head",[(.068*s,-.098,.916),(.042*s,-.112,.922),(.022*s,-.114,.915)],[.004,.007,.004],BK,6)
    tube("head",[(-.030,-.113,.812),(0,-.121,.805),(.030,-.113,.812)],[.003,.005,.003],(.36,.10,.08),6)
def human_moves(rig,sway=.42):
    animate(rig,"walk",24,lambda t:{"loc":(0,0,.016*abs(cos(t))-.006),"hips":(.03,.10*sin(t),.03*cos(t)),"legL":(sway*sin(t),0,0),"legR":(-sway*sin(t),0,0),"chest":(.03,-.18*sin(t),0),"head":(-.03,.08*sin(t),.02*cos(t)),"armL":(-.62*sin(t),0,-.06),"armR":(.62*sin(t),0,.06),"foreL":(.25-.2*sin(t),0,0),"foreR":(.25+.2*sin(t),0,0)})
    animate(rig,"idle",72,lambda t:{"loc":(0,0,.004*sin(t)),"chest":(.015*sin(t),.03*sin(t),0),"head":(.02*sin(t+.6),.22*sin(t),.02*sin(2*t)),"armL":(.03*sin(t),0,-.04-.02*sin(t)),"armR":(.03*sin(t+1),0,.04+.02*sin(t))})
def salim():
    human(WH,GO,(.20,.09,.04)); M1,M2=(.42,.05,.06),(.82,.58,.20)
    for i,(z,r) in enumerate(((.925,.128),(.955,.126),(.982,.108))): ell("head",(0,-.005,z),(r,r*.98,.030),(M1,M2,M1)[i],.008)
    ell("head",(0,0,.985),(.075,.075,.045),M1,.01); ell("head",(.10,.055,.90),(.035,.045,.05),M2,.01)
    ell("head",(0,-.055,.790),(.084,.068,.040),BK,.008); [ell("head",(.092*s,-.035,.835),(.022,.045,.045),BK,.008) for s in (-1,1)]; tube("head",[(-.035,-.119,.829),(0,-.128,.836),(.035,-.119,.829)],[.004,.009,.004],BK,6)
    tube("chest",[(0,-.118,.735),(0,-.120,.62),(0,-.122,.60)],[.006,.006,.012],GO,6)
    tube("hips",[(.128*cos(a*math.tau/20),.128*sin(a*math.tau/20),.485) for a in range(21)],[.014]*21,(.35,.20,.08),6)
    tube("hips",[(.0,-.134,.565),(.0,-.140,.52),(.004,-.142,.47),(.022,-.145,.435),(.050,-.146,.425)],[.020,.011,.021,.019,.008],(.78,.78,.76),10); orb("hips",(0,-.137,.572),(.026,.014,.012),(.78,.78,.76)); [tube("hips",[(-.026,-.147,z),(.03,-.147,z)],[.005,.005],GO,6) for z in (.50,.47)]
    r=build(.0125,.56); human_moves(r[0]); return r
def maryam():
    D,P_=(.02,.32,.33),(.58,.06,.24); human(D,GO,(.40,.05,.10),True)
    ell("head",(0,.018,.880),(.132,.124,.142),P_,.01); cap("head",(0,.045,.80),(0,.030,.72),.095,.088,P_,.05); cap("chest",(-.06,-.02,.715),(.06,-.02,.715),.062,.062,P_,.03); cap("chest",(.045,-.085,.70),(.02,-.112,.55),.040,.026,P_,.02)
    def paint(v,c,b):
        x,y,z=v.T; face=((x/.088)**2+((z-.862)/.108)**2<1)&(y<-.045)&np.isin(b,["head"]); c[face]=SK; h=np.isin(b,["legL","legR"]); band=h&(np.abs(z-.075)<.028); c[band]=GO; c[h&(np.abs(z-.13)<.010)]=(.70,.10,.14); cu=np.isin(b,["foreL","foreR"])&(np.abs(z-.44)<.016); c[cu]=GO
        ed=(np.abs((x/.088)**2+((z-.862)/.108)**2-1.12)<.13)&(y<-.045)&np.isin(b,["head"]); c[ed]=GO; dots=h&(z>.17)&(z<.36)&((np.sin(np.arctan2(y,x)*9)*np.sin(z*95))>.72); c[dots]=(.85,.62,.22); return c
    prims[:]=[p if not(p[0]=="head" and p[1]=="ell" and abs(p[2][0][0])>.1) else p for p in prims]
    ell("head",(0,-.030,.862),(.098,.090,.112),SK,.008)
    [orb("chest",(.05*cos(a),-.105-.012*sin(-a)*-1,.665+.03*sin(a)),.008,(.80,.80,.78)) for a in np.linspace(math.pi,math.tau,7)]
    r=build(.0125,.56,paint); human_moves(r[0],.34); return r

def quad(p):
    """four-legged base. p: lengths and colours"""
    L,Hh,w,c=p["L"],p["H"],p["w"],p["col"]; lo=p.get("lo",c); hf=p.get("hoof",BK); up,dn=p["leg"]
    bone("body",(0,0,Hh)); bone("neck",p["neck"][0],"body"); bone("head",p["neck"][-1],"neck"); bone("tail",(0,L,Hh+p.get("tz",.05)),"body"); bone("tail2",p["tail"][1],"tail")
    for n,s,y in (("FL",1,-1),("FR",-1,-1),("BL",1,1),("BR",-1,1)):
        x=w*.62*s; yy=y*L*.80; k=Hh*.50; bend=.035*(1 if y>0 else -.4); bone("u"+n,(x,yy,Hh-.03),"body"); bone("d"+n,(x,yy+bend,k),"u"+n)
        cap("u"+n,(x,yy,Hh-.02),(x,yy+bend,k),up*(1.35 if y>0 else 1.1),dn*1.15,c,.05); cap("d"+n,(x,yy+bend,k),(x,yy,.05),dn*1.1,dn*.9,lo,.02); ell("d"+n,(x,yy-.018,.028),(dn*1.45,dn*1.9,.030),hf,.012)
    for a,b,r0,r1 in p["body"]: cap("body",a,b,r0,r1,c,.07)
    for a,b,r0,r1 in zip(p["neck"],p["neck"][1:],p["nr"],p["nr"][1:]): cap("neck",a,b,r0,r1,c,.05)
    t=p["tail"]; tr=p["tr"]
    for i in range(len(t)-1): cap("tail" if i==0 else "tail2",t[i],t[i+1],tr[i],tr[i+1],p.get("tcol",c) if i==len(t)-2 else c,.015)
def quad_moves(rig,sw=.42,nod=.06,tail=.35,fr=28,bob=.012):
    def walk(t):
        q={"loc":(0,0,bob*sin(2*t)),"body":(.02*sin(2*t),.03*sin(t),.035*sin(t)),"neck":(nod*sin(2*t+.5),-.03*sin(t),0),"head":(-nod*.8*sin(2*t+.3),0,0),"tail":(.05*sin(2*t),0,tail*sin(t)),"tail2":(0,0,tail*.8*sin(t-.9))}
        for n,ph in (("FL",0),("BR",.35),("FR",math.pi),("BL",math.pi+.35)): a=t+ph; q["u"+n]=(sw*sin(a),0,0); q["d"+n]=((-1 if n[0]=="B" else 1)*-0+(-.75 if True else 0)*max(0,cos(a))*sw*1.5,0,0)
        return q
    animate(rig,"walk",fr,walk); animate(rig,"idle",84,lambda t:{"loc":(0,0,.003*sin(t)),"neck":(.05*sin(t),.10*sin(t),0),"head":(.05*sin(2*t),.16*sin(t-.4),0),"tail":(0,0,tail*.7*sin(2*t)),"tail2":(0,0,tail*.8*sin(2*t-.9))})
def eyes(x,y,z,r): [ (orb("head",(x*s,y,z),(r*.7,r,r),BK), orb("head",(x*s*1.10,y-r*.45,z+r*.4),(r*.25,)*3,(1,1,1))) for s in (-1,1)]
def camel():
    c=(.62,.40,.20); quad(dict(L=.24,H=.52,w=.105,col=c,lo=(.56,.36,.18),hoof=(.28,.17,.09),leg=(.058,.027),body=[((0,-.20,.60),(0,.20,.60),.135,.120),((0,-.02,.70),(0,.08,.72),.105,.085),((0,.03,.78),(0,.05,.84),.075,.045)],neck=[(0,-.28,.60),(0,-.42,.56),(0,-.50,.72),(0,-.50,.93)],nr=[.090,.066,.052,.046],tail=[(0,.30,.62),(0,.37,.50),(0,.38,.36)],tr=[.022,.014,.024],tcol=(.25,.14,.07)))
    ell("head",(0,-.52,.965),(.052,.075,.056),c,.03); cap("head",(0,-.55,.955),(0,-.64,.925),.042,.033,c,.03); ell("head",(0,-.665,.915),(.032,.024,.028),(.42,.26,.14),.015); [ell("head",(.045*s,-.475,1.01),(.014,.012,.028),c,.012) for s in (-1,1)]; ell("head",(0,-.475,1.015),(.032,.036,.018),(.36,.20,.09),.02); eyes(.050,-.555,.978,.015)
    R1,G1=(.46,.035,.045),(.85,.56,.14)
    def paint(v,k,b):
        x,y,z=v.T; o=(b=="body")&(y>-.13)&(y<.19)&(z>.555); k[o]=R1; k[o&((np.abs(y+.115)<.014)|(np.abs(y-.175)<.014)|(np.abs(z-.572)<.013))]=G1; k[o&(np.abs(y-.03)<.010)]=G1; d=o&(np.abs(((y+.03)*22)%1-.5)+np.abs((z*22)%1-.5)<.24)&(z<.72); k[d]=(.03,.25,.30); n=(b=="neck")&(np.abs(z-.74)<.012); k[n]=R1; return k
    tube("head",[(.050,-.60,.945),(0,-.612,.975),(-.050,-.60,.945),(0,-.60,.905),(.050,-.60,.945)],[.006]*5,R1,6); tube("head",[(.052,-.60,.945),(.055,-.50,.985),(0,-.455,.99),(-.055,-.50,.985),(-.052,-.60,.945)],[.006]*5,R1,6)
    [ (tube("body",[(.128*s,y,.60),(.150*s,y,.555),(.152*s,y,.515)],[.004,.010,.014],G1,6)) for s in (-1,1) for y in (-.09,-.01,.07,.15)]
    r=build(.0135,.62,paint); quad_moves(r[0],.40,.07,.25,30,.016); return r
def oryx():
    c=(.84,.80,.72); quad(dict(L=.24,H=.44,w=.095,col=c,lo=(.24,.11,.055),leg=(.056,.024),body=[((0,-.20,.50),(0,.20,.49),.125,.118),((0,-.15,.56),(0,-.02,.54),.085,.08)],neck=[(0,-.24,.54),(0,-.33,.64),(0,-.38,.74)],nr=[.095,.070,.056],tail=[(0,.29,.52),(0,.34,.40),(0,.34,.27)],tr=[.018,.012,.024],tcol=(.05,.03,.02)))
    ell("head",(0,-.40,.775),(.056,.070,.060),c,.03); cap("head",(0,-.43,.765),(0,-.535,.705),.046,.032,c,.03); ell("head",(0,-.55,.695),(.029,.022,.025),BK,.012); [cap("head",(.050*s,-.37,.805),(.120*s,-.355,.835),.018,.009,c,.012) for s in (-1,1)]; eyes(.052,-.425,.792,.015)
    for s in (-1,1): tube("head",[(.024*s,-.385,.825),(.032*s,-.36,.93),(.042*s,-.32,1.06),(.055*s,-.265,1.19),(.068*s,-.20,1.30)],[.0165,.015,.012,.008,.002],(.05,.035,.03),8); [tube("head",[(.0245*s+.0016*s*i,-.383+.0056*i,.838+.018*i),(.0249*s+.0016*s*i,-.381+.0056*i,.846+.018*i)],[.019-.0004*i]*2,(.12,.08,.06),8) for i in range(7)]
    def paint(v,k,b):
        x,y,z=v.T; h=b=="head"; k[h&(y<-.43)&(y>-.515)&(z>.70)&(np.abs(x)<.034)]=(.07,.04,.03); k[h&(np.abs(x)>.036)&(np.abs(y+.425+.35*(.79-z))<.016)&(z<.80)]=(.07,.04,.03); k[(b=="body")&(z<.405)&(np.abs(y)<.17)]=(.92,.89,.83); w=np.char.startswith(b.astype(str),"d")&(z<.085)&(z>.055); k[w]=(.86,.83,.76); return k
    r=build(.0125,.62,paint); quad_moves(r[0],.46,.05,.3,26); return r
def leopard():
    c=(.78,.49,.20); lt=(.88,.76,.56); quad(dict(L=.25,H=.33,w=.095,col=c,lo=c,hoof=lt,leg=(.062,.034),body=[((0,-.22,.385),(0,.20,.385),.112,.108),((0,-.18,.42),(0,-.10,.40),.09,.09)],neck=[(0,-.26,.41),(0,-.33,.46),(0,-.36,.49)],nr=[.088,.075,.070],tail=[(0,.30,.40),(0,.44,.32),(0,.56,.30),(0,.66,.38),(0,.69,.47)],tr=[.032,.028,.028,.029,.026],tcol=c,tz=.06))
    ell("head",(0,-.40,.52),(.088,.085,.080),c,.03); ell("head",(0,-.475,.493),(.046,.040,.034),lt,.025); ell("head",(0,-.512,.505),(.016,.012,.011),(.30,.10,.08),.008); [ell("head",(.062*s,-.375,.590),(.028,.018,.028),c,.014) for s in (-1,1)]; [ell("head",(.062*s,-.388,.590),(.017,.012,.017),(.12,.06,.03),.006) for s in (-1,1)]
    for s in (-1,1): orb("head",(.040*s,-.468,.537),(.017,.011,.016),(.55,.60,.12)); orb("head",(.041*s,-.477,.537),(.007,.005,.012),BK); [tube("head",[(.03*s,-.505,.488+.006*i),(.095*s,-.49,.480+.016*i)],[.0018,.001],(.95,.93,.88),4) for i in range(3)]
    def paint(v,k,b):
        r=np.random.default_rng(4); x,y,z=v.T; under=(np.isin(b,["body","neck"]))&(z<.315); k[under]=lt; seeds=[]
        for q in v[r.permutation(len(v))]:
            if all(((q-s)**2).sum()>.040**2 for s in seeds): seeds.append(q)
        S_=np.array(seeds); d2=np.full(len(v),9.); who=np.zeros(len(v),int)
        for i,q in enumerate(S_): d=((v-q)**2).sum(1); m=d<d2; d2[m]=d[m]; who[m]=i
        d=np.sqrt(d2); ang=np.arctan2(z-S_[who][:,2],y-S_[who][:,1]); bodyish=np.isin(b,["body","neck","tail"]); ring=bodyish&(d>.0085)&(d<.0165)&(np.sin(ang*3+who*2.1)>-.45); k[ring&~under]=(.045,.025,.015); k[bodyish&(d<=.0085)&~under]=(.62,.34,.11); k[~bodyish&(d<.0105)&(y>-.46)&(z>.05)]=(.05,.03,.02); k[under&(d<.009)]=(.10,.06,.04); k[(b=="tail2")&(z>.44)]=BK; return k
    r=build(.0085,.66,paint); quad_moves(r[0],.50,.05,.30,24,.010); return r
def turtle():
    g,sh=(.22,.38,.16),(.13,.17,.06); bone("body",(0,0,.14)); bone("neck",(0,-.22,.15),"body"); bone("head",(0,-.32,.19),"neck"); bone("tail",(0,.26,.11),"body")
    ell("body",(0,.01,.155),(.235,.285,.115),sh,.02); ell("body",(0,.0,.100),(.215,.265,.055),(.76,.66,.36),.02); cap("neck",(0,-.20,.15),(0,-.32,.19),.065,.058,g,.03); ell("head",(0,-.37,.215),(.074,.086,.070),g,.03); ell("head",(0,-.435,.195),(.040,.030,.028),(.58,.56,.30),.02); cap("tail",(0,.25,.11),(0,.34,.09),.030,.008,g,.02); eyes(.066,-.405,.235,.017); tube("head",[(-.034,-.448,.186),(0,-.466,.180),(.034,-.448,.186)],[.002,.004,.002],BK,5)
    for n,s,y in (("FL",1,-1),("FR",-1,-1),("BL",1,1),("BR",-1,1)):
        bone("u"+n,(.18*s,.16*y,.11),"body")
        if y<0: cap("u"+n,(.17*s,-.16,.11),(.30*s,-.20,.065),.052,.042,g,.03); ell("u"+n,(.345*s,-.165,.045),(.080,.052,.026),g,.03,(.6*s,'Z'))
        else: cap("u"+n,(.15*s,.17,.10),(.22*s,.24,.05),.048,.038,g,.03); ell("u"+n,(.235*s,.265,.034),(.045,.055,.024),g,.02)
    def paint(v,k,b):
        x,y,z=v.T; top=(b=="body")&(z>.135); pts=[(0,yy) for yy in (-.19,-.065,.065,.19)]+[(s*.115,yy) for s in (-1,1) for yy in (-.125,0,.125)]+[(s*.205,yy) for s in (-1,1) for yy in (-.19,-.065,.065,.19)]; D=np.stack([np.hypot(x-a,y-c) for a,c in pts],1); D.sort(1); e=D[:,1]-D[:,0]; k[top]=(.30,.27,.08); k[top&(D[:,0]<.036)]=(.42,.36,.10); k[top&(e<.018)]=(.70,.62,.30)
        rim=(b=="body")&(np.abs(z-.132)<.010); k[rim]=(.72,.62,.30); limb=np.isin(b,["uFL","uFR","uBL","uBR","head","neck"]); k[limb&((np.sin(x*105)*np.sin(y*105)*np.cos(z*70))>.36)]=(.09,.19,.08); return k
    r=build(.011,.74,paint)
    def walk(t):
        q={"loc":(0,0,.012+.012*sin(2*t)),"body":(.04*sin(2*t),.09*sin(t),.09*sin(t)),"neck":(.06*sin(2*t),-.07*sin(t),0),"head":(-.08*sin(2*t),-.05*sin(t),-.05*sin(t)),"tail":(0,0,.3*sin(t))}
        for n,ph,s in (("FL",0,1),("BR",.3,-1),("FR",math.pi,-1),("BL",math.pi+.3,1)): q["u"+n]=(.22*sin(t+ph),.55*cos(t+ph)*s*(1 if n[0]=="F" else .8),.25*max(0,sin(t+ph))*-s)
        return q
    animate(r[0],"walk",26,walk); animate(r[0],"idle",84,lambda t:{"neck":(.10*sin(t),.12*sin(t),0),"head":(-.05*sin(t),.20*sin(t-.4),0),"tail":(0,0,.3*sin(2*t)),"uFL":(0,.08*sin(t),0),"uFR":(0,-.08*sin(t),0)}); return r

# ---------- more people ----------
BR=(.36,.19,.10); LT=(.68,.42,.27); DK=(.20,.10,.055); HB=(.025,.014,.010); STL=(.60,.61,.63); YEL=(.85,.52,.03); RD=(.55,.012,.016); NVY=(.012,.025,.09); GRY=(.10,.105,.12)
def person(top,legs,shoe,skin=SK,sleeve=None,robe=False,bare=False,shorts=False,hair=None,hand=None,girl=False):
    """like human, with trousers, any skin and hair"""
    sleeve=sleeve or top; hand=hand or skin; lr=(.100,.104) if robe else (.076,.058)
    bone("hips",(0,0,.42)); bone("legL",(.07,0,.40),"hips"); bone("legR",(-.07,0,.40),"hips"); bone("chest",(0,0,.52),"hips"); bone("head",(0,-.01,.74),"chest")
    for s,n in ((1,"L"),(-1,"R")): bone("arm"+n,(.135*s,0,.67),"chest"); bone("fore"+n,(.19*s,-.01,.53),"arm"+n)
    for s,n in ((1,"L"),(-1,"R")):
        x=.068*s
        if shorts: cap("leg"+n,(x,0,.40),(x*1.06,0,.27),.080,.078,legs,.03); cap("leg"+n,(x*1.05,0,.27),(x*1.05,0,.06),.046,.038,skin,.012)
        else: cap("leg"+n,(x,0,.40),(x*1.06,0,.12 if robe else .085),*lr,legs,.05 if robe else .03)
        ell("leg"+n,(x*1.05,-.030,.034),(.048,.088,.036),shoe,.012); cap("leg"+n,(x*1.05,0,.05),(x*1.05,0,.11),.036,.036,shoe if not robe else skin,.01)
        cap("arm"+n,(.135*s,0,.66),(.19*s,0,.53),.050,.047,sleeve,.03); cap("fore"+n,(.19*s,0,.53),(.195*s,-.05,.42),.044,.040 if bare else .046,skin if bare else sleeve,.02); ell("fore"+n,(.197*s,-.066,.375),(.032,.034,.042),hand,.012)
    cap("hips",(0,0,.37),(0,0,.50),.122,.116,legs if not robe else top,.05); cap("chest",(0,0,.51),(0,0,.64),.116,.110,top,.03); cap("chest",(-.085,0,.665),(.085,0,.665),.062,.062,top,.04); cap("chest",(0,-.005,.68),(0,-.01,.76),.045,.045,skin,.02)
    ell("head",(0,-.01,.865),(.112,.110,.122),skin,.02); ell("head",(0,-.122,.850),(.016,.021,.019),skin,.012); [ell("head",(.112*s,0,.86),(.016,.024,.030),skin,.01) for s in (-1,1)]
    for s in (-1,1): orb("head",(.042*s,-.108,.878),(.0165,.012,.022),BK); orb("head",(.047*s,-.118,.885),(.005,.004,.006),(1,1,1)); tube("head",[(.068*s,-.098,.916),(.042*s,-.112,.922),(.022*s,-.114,.915)],[.004,.007,.004],hair if hair and hair!=WH else HB,6)
    tube("head",[(-.030,-.113,.812),(0,-.122,.803),(.030,-.113,.812)],[.003,.005,.003],(.36,.10,.08),6)
    if hair and not girl: ell("head",(0,.024,.915),(.120,.106,.098),hair,.012); [ell("head",(.055*x,-.060+.012*abs(x),.972),(.044,.036,.026),hair,.012) for x in (-1,0,1)]; [ell("head",(.108*s,.012,.900),(.018,.042,.040),hair,.01) for s in (-1,1)]
def belt(c,buckle=GO,z=.485,r=.128): tube("hips",[(r*cos(a*math.tau/20),r*sin(a*math.tau/20),z) for a in range(21)],[.013]*21,c,6); orb("hips",(0,-r-.008,z),(.020,.008,.016),buckle)
def hoop(b,z,r,w,c,y=0,rx=1): tube(b,[(r*rx*cos(a*math.tau/20),y+r*sin(a*math.tau/20),z) for a in range(21)],[w]*21,c,6)
def buttons(n,z0,z1,c,y=-.120): [orb("chest",(0,y,z0+(z1-z0)*i/max(1,n-1)),.008,c) for i in range(n)]
def go(s=.56,sw=.42,paint=None): r=build(.0125,s,paint); human_moves(r[0],sw); return r
def grandpa():
    W2=(.80,.80,.78); person((.84,.82,.76),(.84,.82,.76),(.20,.09,.04),BR,robe=True); 
    for i,(z,r) in enumerate(((.925,.126),(.955,.124),(.985,.104))): ell("head",(0,-.002,z),(r,r*.98,.030),(WH,(.05,.30,.32),WH)[i],.008)
    ell("head",(0,-.066,.775),(.074,.058,.062),W2,.012); ell("head",(0,-.075,.715),(.042,.036,.050),W2,.02); [ell("head",(.088*s,-.040,.825),(.026,.044,.048),W2,.012) for s in (-1,1)]; tube("head",[(-.046,-.112,.826),(0,-.134,.838),(.046,-.112,.826)],[.006,.013,.006],W2,6); [tube("head",[(.072*s,-.100,.918),(.042*s,-.116,.926),(.020*s,-.116,.918)],[.006,.010,.006],W2,6) for s in (-1,1)]
    tube("foreL",[(.200,-.085,.02),(.200,-.080,.44),(.200,-.060,.475),(.200,-.025,.470)],[.010,.010,.011,.010],(.25,.11,.04),8); tube("chest",[(0,-.118,.735),(0,-.120,.62)],[.006,.006],GO,6); return go(.55,.26)
def boy():
    person((.80,.86,.90),(.80,.86,.90),(.45,.03,.03),SK,robe=True); 
    for i,(z,r) in enumerate(((.925,.128),(.955,.126),(.985,.106))): ell("head",(0,-.005,z),(r,r*.98,.030),((.75,.42,.05),WH,(.75,.42,.05))[i],.008)
    ell("chest",(0,.135,.60),(.095,.058,.115),(.06,.22,.52),.012); ell("chest",(0,.180,.57),(.070,.026,.060),(.75,.42,.05),.01); [tube("chest",[(.07*s,-.085,.56),(.075*s,-.112,.64),(.075*s,-.045,.725),(.072*s,.07,.70)],[.011]*4,(.06,.22,.52),6) for s in (-1,1)]
    r=build(.0125,.46); human_moves(r[0],.46); return r
def girl():
    D=(.80,.16,.03); person(D,D,(.50,.04,.20),LT,robe=True,hair=HB,girl=True); ell("head",(0,.030,.900),(.124,.110,.112),HB,.012); ell("head",(-.045,-.055,.975),(.065,.040,.030),HB,.014); ell("head",(.055,-.050,.970),(.055,.040,.030),HB,.014)
    for s in (-1,1): ell("head",(.125*s,.055,.845),(.042,.042,.050),HB,.02); ell("head",(.150*s,.065,.765),(.032,.032,.060),HB,.02); orb("head",(.128*s,.050,.900),(.022,.022,.016),(.85,.55,.05))
    def paint(v,c,b):
        x,y,z=v.T; h=np.isin(b,["legL","legR","hips"]); c[h&(np.abs(z-.09)<.022)]=(.02,.30,.32); c[h&(np.abs(z-.135)<.010)]=GO; c[h&(z>.17)&(z<.45)&(np.sin(np.arctan2(y,x)*8)*np.sin(z*70)>.62)]=(.90,.60,.10); c[np.isin(b,["foreL","foreR"])&(np.abs(z-.44)<.014)]=GO; return c
    r=build(.0125,.47,paint); human_moves(r[0],.40); return r
def footballer():
    person((.66,.012,.018),(.66,.012,.018),BK,SK,bare=True,shorts=True,hair=HB)
    def paint(v,c,b):
        x,y,z=v.T; l=np.isin(b,["legL","legR"]); c[l&(z<.19)&(z>.055)]=(.66,.012,.018); c[l&(np.abs(z-.182)<.010)]=WH; 
        return c
    for s_ in (-1,1): f=lambda x:s_*(.116-x*x*1.6); tube("chest",[(-.052,f(-.052),.632),(-.034,f(-.034),.650),(-.034,f(-.034),.570)],[.008]*3,WH,6); tube("chest",[(.030+.026*sin(a),f(.030+.026*sin(a)),.610+.040*cos(a)) for a in np.linspace(0,math.tau,13)],[.008]*13,WH,6)
    hoop("chest",.735,.052,.010,WH,-.008)
    orb("legL",(.075,-.175,.052),(.052,.052,.052),WH); [orb("legL",(.075+.046*q[0],-.175+.046*q[1],.052+.046*q[2]),(.014,.014,.014),BK) for q in ((0,-1,0),(.8,-.3,.5),(-.8,-.3,.5),(0,-.4,.9),(0,.3,.95),(.6,-.5,-.6),(-.6,-.5,-.6))]; return go(.55,.52,paint)
def chef():
    W=(.86,.86,.85); person(W,GRY,BK,SK,hair=HB); cap("head",(0,.0,.965),(0,.0,1.03),.108,.104,W,.01); [ell("head",(.070*cos(a),.070*sin(a),1.085),(.062,.062,.055),W,.03) for a in np.linspace(0,math.tau,7)[:-1]]; ell("head",(0,0,1.105),(.09,.09,.06),W,.03); tube("head",[(-.050,-.106,.826),(-.02,-.126,.832),(0,-.122,.838),(.02,-.126,.832),(.050,-.106,.826)],[.003,.010,.006,.010,.003],HB,6)
    [orb("chest",(.032*s,-.114,z),.008,BK) for s in (-1,1) for z in (.55,.60,.65)]; ell("chest",(0,-.065,.715),(.060,.040,.030),RD,.01); tube("chest",[(0,-.105,.71),(.02,-.118,.67),(.03,-.120,.655)],[.014,.013,.004],RD,6); ell("hips",(0,-.075,.40),(.092,.062,.105),W,.012); belt(W,W)
    tube("foreR",[(-.200,-.080,.39),(-.200,-.21,.42)],[.009,.009],BK,8); tube("foreR",[(-.200,-.215,.412),(-.200,-.215,.440)],[.058,.066],(.13,.13,.14),14); return go()
def doctor():
    W=(.86,.87,.87); person(W,(.02,.20,.24),(.70,.71,.72),BR,hair=HB); cap("hips",(0,.01,.48),(0,.01,.30),.124,.140,W,.02); ell("chest",(0,-.085,.625),(.035,.045,.080),(.02,.26,.30),.008)
    tube("chest",[(-.055,-.045,.735),(-.062,-.100,.66),(-.030,-.128,.58),(.0,-.132,.565),(.030,-.128,.58),(.062,-.100,.66),(.055,-.045,.735)],[.007]*7,(.03,.03,.04),6); tube("chest",[(.0,-.132,.565),(.004,-.137,.525)],[.007,.007],(.03,.03,.04),6); orb("chest",(.004,-.140,.512),(.018,.010,.018),STL); orb("chest",(.075,-.095,.60),(.022,.010,.004),RD); orb("chest",(.075,-.095,.60),(.004,.010,.022),RD)
    for s in (-1,1): tube("head",[(.042*s+.027*cos(a),-.128,.878+.024*sin(a)) for a in np.linspace(0,math.tau,15)],[.0035]*15,BK,5)
    tube("head",[(-.016,-.130,.880),(.016,-.130,.880)],[.0035]*2,BK,5); return go()
def astronaut():
    W=(.84,.84,.83); person(W,W,(.30,.31,.33),SK,hand=(.30,.31,.33)); 
    for s,n in ((1,"L"),(-1,"R")): cap("leg"+n,(.072*s,0,.38),(.076*s,0,.10),.098,.088,W,.02); cap("arm"+n,(.14*s,0,.66),(.20*s,0,.53),.066,.062,W,.02); cap("fore"+n,(.20*s,0,.53),(.205*s,-.05,.43),.062,.058,W,.02); hoop("leg"+n,.13,.092,.012,(.75,.20,.02),0); [tube("leg"+n,[(.076*s+.095*cos(a),.095*sin(a),.13) for a in np.linspace(0,math.tau,17)],[.010]*17,(.80,.22,.02),6)]
    hard[:]=[h for h in hard if h[0] not in("legL","legR") or h[3]!=(.75,.20,.02)]; hard[:]=[h for h in hard if h[0]!="head"]; prims[:]=[p for p in prims if p[0]!="head"]; ell("head",(0,.0,.880),(.165,.160,.165),W,.01); ell("head",(0,-.045,.880),(.132,.130,.118),(.015,.020,.045),.006); tube("head",[(-.075,-.130,.945),(-.045,-.155,.955)],[.010,.007],(.75,.85,1),8); tube("head",[(.138*cos(a),-.088-.030*0,.880+.124*sin(a)) for a in np.linspace(0,math.tau,25)],[.010]*25,(.72,.45,.08),6)
    ell("chest",(0,.135,.60),(.125,.072,.155),(.62,.63,.65),.012); ell("chest",(0,-.115,.585),(.066,.028,.044),(.30,.31,.33),.008); [orb("chest",(x,-.146,.595),(.011,.006,.011),c) for x,c in ((-.034,RD),(0,YEL),(.034,(.02,.35,.12)))]; orb("chest",(.095,-.075,.665),(.026,.012,.017),(.70,.02,.03)); belt((.30,.31,.33),STL); return go(.56,.36)
def pilot():
    person((.86,.86,.84),NVY,BK,LT,hair=HB); ell("head",(0,-.004,.965),(.128,.128,.034),NVY,.008); ell("head",(0,-.004,.998),(.140,.140,.026),(.80,.80,.78),.01); ell("head",(0,-.112,.945),(.085,.060,.012),BK,.006); orb("head",(0,-.136,.972),(.020,.008,.014),GO)
    tube("chest",[(0,-.108,.705),(0,-.124,.66),(0,-.128,.545)],[.012,.013,.020],BK,6); [tube("chest",[(.075*s,.0,.728),(.135*s,.0,.715)],[.020,.018],NVY,6) for s in (-1,1)]; [tube("chest",[(.09*s+.012*s*i,-.021,.727-.003*i),(.09*s+.012*s*i,.021,.727-.003*i)],[.004]*2,GO,5) for s in (-1,1) for i in range(3)]; orb("chest",(.060,-.112,.635),(.026,.006,.008),GO); belt(BK); [orb("head",(.042*s,-.118,.880),(.032,.012,.022),(.02,.02,.025)) for s in (-1,1)]; tube("head",[(-.02,-.126,.886),(.02,-.126,.886)],[.005]*2,GO,5); return go()
def fisherman():
    person((.86,.84,.76),(.10,.32,.50),(.30,.16,.07),BR,bare=True,hair=HB); 
    for i in range(3): ell("head",(0,.004,.945+.026*i),(.134-.010*i,.130-.010*i,.026),((.70,.18,.05),(.85,.80,.68),(.70,.18,.05))[i],.008)
    ell("head",(.105,.055,.925),(.035,.042,.050),(.70,.18,.05),.01); ell("head",(0,-.052,.792),(.080,.064,.038),HB,.008)
    def paint(v,c,b): x,y,z=v.T; l=np.isin(b,["legL","legR","hips"])&(z<.50); c[l&(np.sin(z*150)>.72)]=(.80,.78,.70); c[l&(np.sin(x*150)>.80)]=(.04,.16,.28); return c
    tube("foreR",[(-.198,-.02,.33),(-.200,-.10,.45),(-.204,-.30,.80),(-.206,-.46,1.06)],[.012,.010,.007,.003],(.25,.11,.04),8); tube("foreR",[(-.206,-.46,1.06),(-.206,-.47,.80),(-.206,-.47,.62)],[.0022]*3,(.8,.8,.8),4)
    ell("foreR",(-.206,-.47,.565),(.022,.030,.055),(.20,.48,.62),.008); cap("foreR",(-.206,-.47,.515),(-.206,-.47,.480),.006,.030,(.12,.34,.50),.008); return go(.55,.34,paint)
def firefighter():
    C=(.62,.36,.10); person(C,C,BK,LT,hand=(.05,.05,.055)); ell("head",(0,.0,.955),(.140,.142,.070),RD,.008); ell("head",(0,.018,.930),(.168,.190,.016),RD,.008); tube("head",[(0,-.125,.985),(0,0,1.030),(0,.125,.985)],[.012,.016,.012],RD,6); orb("head",(0,-.140,.972),(.030,.010,.032),GO)
    def paint(v,c,b):
        x,y,z=v.T; Y=(.80,.85,.05); s=(.75,.76,.78); ch=np.isin(b,["chest","hips"]); lg=np.isin(b,["legL","legR"]); ar=np.isin(b,["foreL","foreR"])
        for m,z0 in ((lg,.17),(ar,.47)): c[m&(np.abs(z-z0)<.022)]=Y
        return c
    [hoop("chest",z,.121,w,c,0,1.05) for z,w,c in ((.585,.012,(.80,.85,.05)),(.603,.011,(.75,.76,.78)),(.621,.012,(.80,.85,.05)))]; tube("chest",[(0,-.112,.70),(0,-.124,.64),(0,-.126,.52)],[.006]*3,BK,6)
    ell("chest",(0,.140,.60),(.062,.055,.120),(.75,.55,.04),.01); return go(.56,.40,paint)
def diver():
    B=(.018,.020,.026); person(B,B,B,SK); ell("head",(0,.020,.895),(.126,.114,.122),B,.01)
    for s,n in ((1,"L"),(-1,"R")): ell("leg"+n,(.075*s,-.110,.022),(.062,.125,.018),YEL,.012); ell("chest",(.050*s,.140,.60),(.046,.046,.130),YEL,.010); orb("chest",(.050*s,.140,.745),(.018,.018,.022),STL)
    tube("head",[(.082*cos(a),-.112-.008*abs(cos(a)*0),.880+.044*sin(a)) for a in np.linspace(0,math.tau,21)],[.011]*21,YEL,6); ell("head",(0,-.098,.880),(.074,.024,.036),(.10,.36,.46),.005); hard[:]=[h for h in hard if not(h[0]=="head" and h[1]=="orb")]; [orb("head",(.034*s,-.121,.880),(.012,.006,.016),BK) for s in (-1,1)]; tube("head",[(.052,-.118,.822),(.105,-.080,.822),(.130,-.03,.88),(.130,.0,.96),(.126,.02,1.06)],[.011]*5,YEL,8)
    def paint(v,c,b): x,y,z=v.T; a=np.isin(b,["armL","armR","foreL","foreR"])&(np.abs(z-.50)<.012); c[a]=(.03,.30,.55); return c
    tube("chest",[(0,-.112,.70),(0,-.122,.64),(0,-.124,.52)],[.007]*3,(.03,.30,.55),6); [tube("chest",[(.075*s,.09,.70),(.080*s,.0,.728),(.080*s,-.085,.68),(.080*s,-.106,.52)],[.013]*4,(.10,.10,.11),6) for s in (-1,1)]; belt((.10,.10,.11),STL); return go(.56,.38,paint)
def superhero():
    B=(.02,.28,.12); person(B,B,(.62,.012,.018),SK,hair=HB,hand=(.62,.012,.018)); hoop("hips",.475,.130,.020,GO); 
    for x0 in np.linspace(-.12,.12,7): cap("chest",(x0*.75,.075,.70),(x0*1.0,.125,.52),.026,.028,(.62,.012,.018),.03); cap("hips",(x0*1.0,.125,.52),(x0*1.5,.185,.20),.028,.026,(.62,.012,.018),.03)
    hard[:]=[h for h in hard if not(h[0]=="head" and h[1]=="orb")]; ell("head",(0,-.045,.884),(.114,.084,.030),(.55,.012,.018),.004); [orb("head",(.044*s,-.119,.882),(.021,.013,.013),(1,1,1)) for s in (-1,1)]; tube("chest",[(.040*cos(i*4*math.pi/8+math.pi/2)*(1 if i%2==0 else .45),-.123,.625+.042*sin(i*math.tau/16+math.pi/2)*(1 if i%2==0 else .45)) for i in range(17)] and [((.044 if i%2==0 else .019)*sin(i*math.pi/5),-.120,.622+(.044 if i%2==0 else .019)*cos(i*math.pi/5)) for i in range(11)],[.0065]*11,GO,6); orb("chest",(0,-.116,.622),(.024,.010,.024),GO); return go(.57,.50)
def builder():
    person((.80,.30,.03),(.04,.09,.22),(.34,.17,.06),BR,hair=HB,sleeve=(.04,.09,.22)); ell("head",(0,.0,.960),(.134,.134,.070),YEL,.008); ell("head",(0,-.040,.938),(.140,.150,.012),YEL,.008); tube("head",[(0,-.120,.985),(0,0,1.034),(0,.120,.985)],[.010,.014,.010],YEL,6); ell("head",(0,-.055,.790),(.082,.066,.036),HB,.008)
    S1=(.86,.88,.80); hoop("chest",.560,.124,.013,S1,0,1.04); [tube("chest",[(.060*s,-.112,.56),(.064*s,-.108,.64),(.068*s,-.070,.715),(.068*s,.0,.733),(.068*s,.070,.715),(.064*s,.108,.64),(.060*s,.112,.56)],[.012]*7,S1,6) for s in (-1,1)]
    belt((.25,.11,.04),STL); tube("foreR",[(-.200,-.075,.30),(-.200,-.075,.48)],[.010,.010],(.40,.20,.07),8); tube("foreR",[(-.200,-.130,.490),(-.200,-.030,.490)],[.022,.022],(.35,.36,.38),8); return go(.56,.40)
def pearl():
    """an Omani dancer in Dhofari velvet"""
    P=(.16,.012,.20); person(P,P,(.70,.42,.08),LT,robe=True,girl=True,hair=HB); ell("head",(0,.026,.900),(.126,.114,.116),HB,.012); [ell("head",(.108*s,.03,.80),(.045,.060,.090),HB,.03) for s in (-1,1)]; ell("head",(0,.075,.74),(.09,.05,.12),HB,.03); tube("head",[(.124*cos(a),.0+.118*sin(a),.955-.010*sin(a)) for a in np.linspace(math.pi,math.tau,15)],[.010]*15,GO,6); orb("head",(0,-.122,.952),(.014,.008,.018),(.02,.30,.32)); [orb("head",(.118*s,-.018,.815),(.010,.010,.022),GO) for s in (-1,1)]
    [orb("chest",(.066*cos(a),-.092+.020*sin(a),.690+.040*sin(a)),.011,GO) for a in np.linspace(math.pi,math.tau,9)]
    def paint(v,c,b): x,y,z=v.T; h=np.isin(b,["legL","legR","hips"]); st=np.sin(np.arctan2(y,x)*7)*np.sin(z*60)>.74; c[(h|(b=="chest"))&st&(z<.66)]=GO; c[h&(z<.115)]=GO; c[h&(np.abs(z-.135)<.008)]=(.70,.03,.20); c[np.isin(b,["foreL","foreR"])&(np.abs(z-.44)<.018)]=GO; return c
    return go(.55,.32,paint)
# ---------- more animals ----------
def horse():
    c=(.30,.105,.035); m=(.02,.012,.010); quad(dict(L=.25,H=.50,w=.10,col=c,lo=(.10,.04,.02),leg=(.066,.028),body=[((0,-.20,.57),(0,.20,.57),.128,.128),((0,-.18,.62),(0,-.10,.61),.09,.08)],neck=[(0,-.25,.63),(0,-.36,.76),(0,-.42,.88)],nr=[.098,.072,.058],tail=[(0,.31,.62),(0,.40,.50),(0,.42,.24)],tr=[.030,.045,.022],tcol=m))
    ell("head",(0,-.445,.905),(.054,.068,.062),c,.03); cap("head",(0,-.475,.890),(0,-.590,.795),.046,.034,c,.03); ell("head",(0,-.605,.780),(.036,.030,.030),(.12,.05,.035),.015); [ell("head",(.034*s,-.415,.975),(.014,.012,.032),c,.012) for s in (-1,1)]; eyes(.050,-.470,.915,.016); [ell("neck",(0,-.235-.021*i,.700+.026*i),(.020,.046,.050),m,.012) for i in range(9)]; ell("head",(0,-.465,.962),(.022,.040,.026),m,.012)
    def paint(v,k,b): x,y,z=v.T; k[(b=="head")&(np.abs(x)<.013)&(y<-.49)&(z>.80)]=(.86,.83,.78); w=np.isin(b,["dFL","dBR"])&(z>.05)&(z<.12); k[w]=(.86,.83,.78); return k
    tube("head",[(.044,-.535,.850),(0,-.560,.885),(-.044,-.535,.850)],[.006]*3,(.60,.04,.05),6); tube("head",[(.046,-.54,.845),(.058,-.44,.900),(0,-.40,.965),(-.058,-.44,.900),(-.046,-.54,.845)],[.006]*5,(.60,.04,.05),6); r=build(.0125,.58,paint); quad_moves(r[0],.50,.07,.3,24,.020); return r
def goat():
    c=(.80,.76,.68); d=(.10,.05,.03); quad(dict(L=.20,H=.32,w=.085,col=c,lo=d,leg=(.050,.025),body=[((0,-.16,.385),(0,.17,.385),.108,.112)],neck=[(0,-.20,.42),(0,-.27,.50),(0,-.30,.57)],nr=[.080,.062,.052],tail=[(0,.26,.44),(0,.30,.48),(0,.32,.50)],tr=[.028,.024,.010]))
    ell("head",(0,-.325,.600),(.056,.066,.056),d,.03); cap("head",(0,-.35,.590),(0,-.425,.545),.044,.032,d,.03); ell("head",(0,-.440,.538),(.028,.022,.022),(.40,.22,.18),.012); [cap("head",(.050*s,-.305,.615),(.115*s,-.300,.560),.018,.014,d,.015) for s in (-1,1)]; [tube("head",[(.026*s,-.310,.645),(.038*s,-.270,.720),(.056*s,-.200,.745),(.070*s,-.140,.700)],[.017,.015,.011,.003],(.30,.24,.18),8) for s in (-1,1)]; eyes(.050,-.350,.615,.014); tube("head",[(0,-.42,.520),(0,-.425,.47),(0,-.41,.43)],[.016,.013,.002],c,7)
    def paint(v,k,b): x,y,z=v.T; k[(b=="body")&(y>-.02)&(y<.10)&(z>.36)]=(.30,.13,.06); k[(b=="neck")&(z>.52)]=d; return k
    r=build(.0120,.76,paint); quad_moves(r[0],.50,.06,.5,22,.014); return r
def fox():
    c=(.72,.30,.075); w=(.86,.80,.70); quad(dict(L=.20,H=.26,w=.072,col=c,lo=(.07,.035,.025),leg=(.046,.022),body=[((0,-.16,.315),(0,.16,.310),.086,.082)],neck=[(0,-.19,.34),(0,-.25,.39),(0,-.27,.42)],nr=[.074,.062,.056],tail=[(0,.24,.32),(0,.38,.30),(0,.54,.38)],tr=[.032,.068,.030],tcol=w,tz=.05))
    ell("head",(0,-.30,.450),(.078,.070,.064),c,.03); cap("head",(0,-.34,.435),(0,-.425,.415),.040,.018,c,.02); ell("head",(0,-.335,.420),(.058,.050,.030),w,.02); orb("head",(0,-.445,.420),(.012,.010,.010),BK); [cap("head",(.044*s,-.285,.495),(.058*s,-.275,.575),.032,.006,c,.012) for s in (-1,1)]; [cap("head",(.045*s,-.302,.505),(.057*s,-.288,.555),.016,.004,(.10,.05,.035),.006) for s in (-1,1)]; eyes(.040,-.358,.462,.014)
    r=build(.0105,.86); quad_moves(r[0],.55,.05,.4,20,.012); return r
def cat():
    c=(.34,.24,.15); w=(.82,.76,.68); quad(dict(L=.17,H=.21,w=.066,col=c,lo=w,hoof=w,leg=(.042,.024),body=[((0,-.13,.262),(0,.13,.262),.082,.084)],neck=[(0,-.16,.29),(0,-.20,.33),(0,-.215,.35)],nr=[.066,.060,.058],tail=[(0,.20,.28),(0,.29,.33),(0,.31,.44),(0,.27,.52)],tr=[.024,.022,.021,.017],tz=.05))
    ell("head",(0,-.245,.385),(.090,.080,.078),c,.02); ell("head",(0,-.312,.362),(.038,.026,.026),w,.015); orb("head",(0,-.338,.374),(.009,.007,.007),(.60,.20,.18)); [cap("head",(.052*s,-.235,.440),(.066*s,-.232,.500),.030,.005,c,.012) for s in (-1,1)]
    for s in (-1,1): orb("head",(.040*s,-.312,.402),(.020,.011,.019),(.35,.55,.08)); orb("head",(.040*s,-.321,.402),(.007,.006,.015),BK); [tube("head",[(.028*s,-.332,.360+.007*i),(.100*s,-.318,.352+.018*i)],[.0016,.0008],(.95,.93,.88),4) for i in range(3)]
    def paint(v,k,b): x,y,z=v.T; t=np.isin(b,["body","neck","tail","tail2","uBL","uBR"])&(np.sin(y*85+np.abs(x)*20)>.55)&(z>.20); k[t]=(.055,.035,.022); h=(b=="head")&(z>.420)&(np.sin(x*150)>.6); k[h]=(.055,.035,.022); k[(b=="body")&(z<.205)]=w; return k
    r=build(.0095,.98,paint); quad_moves(r[0],.50,.05,.45,22,.008); return r
def saluki():
    c=(.74,.55,.33); quad(dict(L=.22,H=.40,w=.070,col=c,lo=c,hoof=(.80,.66,.45),leg=(.046,.019),body=[((0,-.17,.445),(0,-.02,.450),.092,.080),((0,.0,.455),(0,.18,.465),.066,.068)],neck=[(0,-.21,.49),(0,-.28,.59),(0,-.31,.66)],nr=[.066,.046,.042],tail=[(0,.26,.48),(0,.36,.40),(0,.46,.44)],tr=[.018,.014,.020],tcol=(.85,.72,.52)))
    ell("head",(0,-.335,.695),(.050,.058,.048),c,.02); cap("head",(0,-.36,.690),(0,-.480,.660),.034,.019,c,.02); orb("head",(0,-.502,.662),(.012,.010,.010),BK); [ell("head",(.056*s,-.315,.650),(.016,.032,.062),(.58,.38,.18),.012) for s in (-1,1)]; eyes(.036,-.378,.712,.012); hoop("neck",.625,.052,.009,(.60,.04,.05),-.295)
    r=build(.0110,.76); quad_moves(r[0],.58,.05,.4,20,.018); return r
def lion():
    c=(.70,.42,.14); m=(.24,.085,.025); w=(.84,.70,.48); quad(dict(L=.25,H=.36,w=.105,col=c,lo=c,hoof=c,leg=(.068,.040),body=[((0,-.21,.425),(0,.19,.425),.128,.112)],neck=[(0,-.25,.46),(0,-.32,.52),(0,-.35,.56)],nr=[.110,.100,.090],tail=[(0,.30,.44),(0,.44,.36),(0,.54,.42),(0,.58,.50)],tr=[.024,.018,.018,.038],tcol=m,tz=.06))
    for i in range(13): a=i*math.tau/13; ell("head",(.128*cos(a),-.330,.585+.128*sin(a)),(.062,.070,.062),m,.03)
    ell("neck",(0,-.27,.50),(.140,.110,.150),m,.04); ell("head",(0,-.400,.590),(.098,.086,.092),c,.015); ell("head",(0,-.482,.560),(.054,.042,.040),w,.02); ell("head",(0,-.455,.605),(.026,.050,.030),c,.02); orb("head",(0,-.522,.580),(.020,.012,.013),(.10,.04,.03)); [ell("head",(.082*s,-.390,.680),(.030,.022,.030),c,.012) for s in (-1,1)]; tube("head",[(-.03,-.512,.538),(0,-.524,.548),(.03,-.512,.538)],[.003,.004,.003],(.10,.04,.03),5)
    for s in (-1,1): orb("head",(.040*s,-.474,.620),(.015,.010,.014),(.62,.34,.05)); orb("head",(.040*s,-.482,.620),(.007,.005,.009),BK)
    r=build(.0125,.66); quad_moves(r[0],.42,.05,.35,30,.012); return r
def tiger():
    c=(.80,.32,.045); w=(.86,.82,.74); quad(dict(L=.26,H=.35,w=.102,col=c,lo=c,hoof=w,leg=(.066,.040),body=[((0,-.22,.415),(0,.20,.415),.122,.114)],neck=[(0,-.26,.44),(0,-.33,.49),(0,-.36,.52)],nr=[.100,.086,.080],tail=[(0,.31,.43),(0,.45,.34),(0,.56,.38),(0,.62,.47)],tr=[.028,.025,.024,.020],tz=.06))
    ell("head",(0,-.405,.560),(.104,.094,.094),c,.02); ell("head",(0,-.485,.528),(.056,.040,.038),w,.02); [ell("head",(.078*s,-.440,.530),(.034,.040,.040),w,.02) for s in (-1,1)]; orb("head",(0,-.524,.548),(.016,.010,.011),(.55,.18,.15)); [ell("head",(.074*s,-.375,.645),(.030,.020,.030),c,.012) for s in (-1,1)]
    for s in (-1,1): orb("head",(.042*s,-.480,.585),(.016,.011,.015),(.45,.55,.06)); orb("head",(.042*s,-.489,.585),(.007,.005,.011),BK)
    def paint(v,k,b): 
        x,y,z=v.T; bo=np.isin(b,["body","neck"]); k[bo&(z<.335)]=w; st=np.sin(y*62+np.sin(z*26+np.sign(x)*.8)*1.1)>.50; k[(bo|np.isin(b,["tail","tail2"]))&st&(z>.30)]=BK; l=np.array([q[0] in "ud" for q in b])&(np.sin(z*75)>.66)&(z>.09); k[l]=BK; h=(b=="head"); k[h&(z>.600)&(np.abs(x)<.060)&(np.sin(z*190)>.35)&(np.abs(x)>.004)]=BK; k[h&(np.abs(x)>.078)&(np.sin(z*120)>.62)]=BK; return k
    r=build(.0100,.66,paint); quad_moves(r[0],.46,.05,.35,28,.012); return r
def elephant():
    c=(.27,.265,.275); quad(dict(L=.27,H=.42,w=.150,col=c,lo=c,hoof=(.20,.19,.19),leg=(.086,.064),body=[((0,-.17,.545),(0,.17,.535),.198,.190),((0,-.05,.62),(0,.08,.61),.150,.140)],neck=[(0,-.28,.60),(0,-.34,.64),(0,-.37,.66)],nr=[.150,.140,.130],tail=[(0,.34,.60),(0,.40,.48),(0,.41,.36)],tr=[.022,.013,.022],tcol=(.07,.06,.06)))
    ell("head",(0,-.430,.690),(.135,.130,.150),c,.04); tr=[(0,-.53,.660),(0,-.600,.550),(0,-.620,.420),(0,-.625,.300),(0,-.665,.215),(0,-.730,.200)]; [cap("head",a,b,r0,r1,c,.02) for a,b,r0,r1 in zip(tr,tr[1:],(.070,.054,.044,.036,.030),(.054,.044,.036,.030,.026))]; [ell("head",(.205*s,-.360,.690),(.125,.022,.150),c,.02,(.45*s,'Z')) for s in (-1,1)]; [ell("head",(.210*s,-.374,.685),(.095,.014,.115),(.42,.27,.26),.008,(.45*s,'Z')) for s in (-1,1)]; [tube("head",[(.075*s,-.525,.610),(.090*s,-.620,.530),(.085*s,-.705,.540)],[.022,.017,.004],(.86,.80,.68),9) for s in (-1,1)]; eyes(.098,-.515,.720,.014)
    def paint(v,k,b): x,y,z=v.T; o=(b=="body")&(np.abs(y)<.155)&(z>.52); k[o]=(.46,.02,.05); k[o&((np.abs(np.abs(y)-.142)<.014)|(z<.545))]=GO; k[o&(np.abs((y*18)%1-.5)+np.abs((z*18)%1-.5)<.26)]=(.02,.25,.28); return k
    r=build(.0165,.56,paint); quad_moves(r[0],.30,.04,.30,34,.010); return r
def giraffe():
    c=(.78,.60,.34); d=(.33,.13,.045); quad(dict(L=.20,H=.56,w=.085,col=c,lo=(.80,.68,.48),hoof=(.10,.06,.04),leg=(.052,.026),body=[((0,-.16,.640),(0,.15,.600),.112,.100)],neck=[(0,-.20,.70),(0,-.30,.95),(0,-.34,1.16)],nr=[.088,.058,.045],tail=[(0,.24,.63),(0,.29,.50),(0,.30,.38)],tr=[.016,.009,.020],tcol=BK))
    ell("head",(0,-.365,1.195),(.046,.058,.046),c,.02); cap("head",(0,-.39,1.185),(0,-.485,1.145),.038,.028,c,.02); ell("head",(0,-.495,1.140),(.030,.022,.024),(.55,.38,.20),.012); [cap("head",(.040*s,-.345,1.205),(.095*s,-.335,1.225),.016,.007,c,.01) for s in (-1,1)]; [(tube("head",[(.020*s,-.350,1.23),(.024*s,-.340,1.290)],[.009,.009],c,7),orb("head",(.024*s,-.340,1.297),(.015,.015,.013),BK)) for s in (-1,1)]; eyes(.043,-.395,1.210,.014)
    def paint(v,k,b):
        r=np.random.default_rng(5); x,y,z=v.T; m=np.isin(b,["body","neck","uFL","uFR","uBL","uBR"]); se=[]
        for q in v[r.permutation(len(v))]:
            if all(((q-s)**2).sum()>.066**2 for s in se): se.append(q)
        D=np.sort(np.stack([np.linalg.norm(v-s,axis=1) for s in se],1),1); k[m&(D[:,1]-D[:,0]>.013)&(z>.36)]=d; return k
    r=build(.0105,.50,paint); quad_moves(r[0],.40,.05,.35,30,.014); return r
def rabbit():
    c=(.62,.52,.42); w=(.88,.85,.80); quad(dict(L=.13,H=.15,w=.075,col=c,lo=w,hoof=w,leg=(.046,.028),body=[((0,-.08,.195),(0,.10,.205),.088,.112)],neck=[(0,-.12,.23),(0,-.15,.27),(0,-.16,.29)],nr=[.072,.066,.064],tail=[(0,.20,.22),(0,.225,.235),(0,.235,.24)],tr=[.034,.040,.036],tcol=w))
    ell("head",(0,-.185,.330),(.080,.084,.074),c,.02); ell("head",(0,-.250,.308),(.042,.030,.028),w,.015); orb("head",(0,-.282,.322),(.010,.007,.008),(.75,.30,.30)); [cap("head",(.034*s,-.165,.385),(.050*s,-.130,.560),.024,.022,c,.012) for s in (-1,1)]; [cap("head",(.036*s,-.184,.410),(.051*s,-.150,.545),.012,.011,(.75,.42,.40),.005) for s in (-1,1)]; eyes(.062,-.225,.348,.016)
    r=build(.0100,1.0); rig=r[0]
    def hop(t): u=max(0,sin(t)); return {"loc":(0,0,.10*u),"body":(-.22*cos(t)*(u>0),0,0),"neck":(.10*cos(t),0,0),"head":(.08*sin(t),0,0),"uFL":(.7*cos(t),0,0),"uFR":(.7*cos(t),0,0),"uBL":(-.8*cos(t),0,0),"uBR":(-.8*cos(t),0,0),"tail":(0,0,.2*sin(t))}
    animate(rig,"walk",18,hop); animate(rig,"idle",84,lambda t:{"neck":(.05*sin(t),.14*sin(t),0),"head":(.06*sin(3*t),.12*sin(t-.4),0),"tail":(0,0,.3*sin(4*t))}); return r
def panda():
    w=(.86,.85,.81); k_=(.020,.018,.020); quad(dict(L=.21,H=.27,w=.115,col=w,lo=k_,hoof=k_,leg=(.080,.060),body=[((0,-.13,.36),(0,.14,.36),.150,.165)],neck=[(0,-.20,.40),(0,-.25,.44),(0,-.27,.46)],nr=[.130,.115,.105],tail=[(0,.29,.38),(0,.31,.38),(0,.32,.38)],tr=[.040,.040,.036]))
    ell("head",(0,-.310,.500),(.130,.115,.115),w,.03); ell("head",(0,-.400,.470),(.052,.040,.036),w,.02); orb("head",(0,-.440,.485),(.020,.012,.013),k_); [ell("head",(.095*s,-.280,.605),(.040,.028,.040),k_,.012) for s in (-1,1)]; [ell("head",(.052*s,-.398,.520),(.032,.020,.038),k_,.006,(.5*s,'Y')) for s in (-1,1)]; [(orb("head",(.050*s,-.418,.524),(.013,.009,.014),(.25,.14,.08)),orb("head",(.053*s,-.427,.530),(.005,.004,.005),(1,1,1))) for s in (-1,1)]
    def paint(v,k,b): x,y,z=v.T; k[np.array([q[0] in "ud" for q in b])]=k_; k[(b=="body")&(y<-.075)&(y>-.20)]=k_; return k
    r=build(.0125,.80,paint); quad_moves(r[0],.34,.05,.2,30,.012); return r
def monkey():
    c=(.23,.11,.05); f=(.72,.47,.30); person(c,c,f,f,sleeve=c,hand=f); prims[:]=[p for p in prims if not(p[0]=="head" and p[1]=="ell")]; hard[:]=[h for h in hard if h[0]!="head"]; ell("head",(0,0,.870),(.126,.118,.124),c,.02); [ell("head",(.050*s,-.078,.892),(.056,.050,.056),f,.012) for s in (-1,1)]; ell("head",(0,-.095,.830),(.072,.055,.048),f,.02); [(ell("head",(.135*s,.005,.880),(.045,.020,.048),c,.01),ell("head",(.137*s,-.010,.880),(.030,.014,.032),f,.006)) for s in (-1,1)]; [(orb("head",(.042*s,-.124,.895),(.016,.010,.020),BK),orb("head",(.046*s,-.133,.902),(.005,.004,.005),(1,1,1))) for s in (-1,1)]; tube("head",[(-.040,-.138,.820),(0,-.152,.808),(.040,-.138,.820)],[.003,.005,.003],(.30,.09,.06),5); [orb("head",(.010*s,-.151,.846),.004,BK) for s in (-1,1)]; ell("chest",(0,-.070,.560),(.082,.060,.110),f,.012); ell("head",(0,.0,.985),(.030,.040,.030),c,.02)
    bone("tail",(0,.10,.42),"hips"); tl=[(0,.10,.42),(0,.20,.36),(0,.29,.42),(0,.30,.54),(0,.23,.60),(0,.18,.55)]; [cap("tail",a,b,.021,.020,c,.01) for a,b in zip(tl,tl[1:])]; r=build(.0125,.54); rig=r[0]
    animate(rig,"walk",22,lambda t:{"loc":(0,0,.03*abs(cos(t))),"hips":(.10,.14*sin(t),.07*cos(t)),"legL":(.55*sin(t),0,0),"legR":(-.55*sin(t),0,0),"chest":(.05,-.2*sin(t),0),"head":(-.10,.08*sin(t),.06*cos(t)),"armL":(-.8*sin(t),0,-.35),"armR":(.8*sin(t),0,.35),"foreL":(.5,0,0),"foreR":(.5,0,0),"tail":(0,0,.4*sin(t))}); animate(rig,"idle",60,lambda t:{"loc":(0,0,.005*sin(2*t)),"head":(.03*sin(2*t),.25*sin(t),.10*sin(2*t)),"armL":(0,0,-.15),"armR":(-.0,0,.15+.9*max(0,sin(t))**2),"foreR":(.9*max(0,sin(t))**2,0,0),"tail":(0,0,.4*sin(2*t))}); return r
def wings(p):
    """a standing bird. p: heights, colours"""
    bone("body",(0,0,p["h"])); bone("neck",p["neck"][0],"body"); bone("head",p["neck"][-1],"neck"); bone("tail",p["tail"][0],"body")
    for s,n in ((1,"L"),(-1,"R")): bone("leg"+n,(p["lx"]*s,p.get("ly",0),p["h"]-.02),"body"); bone("arm"+n,(p["wx"]*s,p["wy"],p["wz"]),"body")
def bird_moves(rig,flap=.5,step=.45,fr=20,bob=.03,sway=.05):
    animate(rig,"walk",fr,lambda t:{"loc":(0,0,bob*abs(sin(t))),"body":(.05*sin(2*t),.06*sin(t),sway*sin(t)),"neck":(.10*sin(2*t),0,0),"head":(-.10*sin(2*t),0,-sway*sin(t)),"legL":(step*sin(t),0,0),"legR":(-step*sin(t),0,0),"armL":(0,0,-flap*(.5+.5*sin(2*t))),"armR":(0,0,flap*(.5+.5*sin(2*t))),"tail":(.1*sin(2*t),0,0)}); animate(rig,"idle",84,lambda t:{"loc":(0,0,.003*sin(t)),"neck":(.04*sin(t),.10*sin(t),0),"head":(.06*sin(2*t),.40*sin(t-.3),0),"armL":(0,0,-.10*max(0,sin(2*t))**4),"armR":(0,0,.10*max(0,sin(2*t))**4),"tail":(.06*sin(3*t),0,0)})
def falcon():
    d=(.10,.075,.065); w=(.84,.76,.64); y_=(.85,.55,.05); wings(dict(h=.26,neck=[(0,-.03,.43),(0,-.05,.50)],tail=[(0,.10,.22)],lx=.05,wx=.095,wy=.02,wz=.42)); ell("body",(0,.02,.32),(.108,.105,.165),w,.03,(-.28,'X')); ell("body",(0,.060,.34),(.100,.085,.160),d,.02,(-.28,'X')); cap("neck",(0,-.02,.43),(0,-.04,.50),.080,.075,w,.03); ell("head",(0,-.055,.545),(.082,.082,.076),d,.03); ell("head",(0,-.090,.515),(.060,.055,.045),w,.02); [ell("head",(.048*s,-.108,.505),(.014,.016,.036),d,.008) for s in (-1,1)]
    tube("head",[(0,-.125,.550),(0,-.160,.545),(0,-.180,.520),(0,-.176,.500)],[.022,.018,.011,.002],(.16,.17,.20),9); orb("head",(0,-.134,.552),(.020,.012,.014),y_)
    for s,n in ((1,"L"),(-1,"R")): orb("head",(.050*s,-.105,.560),(.019,.017,.019),y_); orb("head",(.055*s,-.113,.561),(.013,.012,.014),BK); ell("arm"+n,(.118*s,.050,.33),(.026,.080,.145),d,.02,(-.35,'X')); cap("arm"+n,(.110*s,.09,.27),(.060*s,.20,.13),.036,.012,(.06,.045,.04),.02); cap("leg"+n,(.050*s,0,.24),(.050*s,-.005,.12),.046,.024,w,.02); tube("leg"+n,[(.050*s,-.005,.13),(.050*s,-.01,.02)],[.013,.011],y_,8); [tube("leg"+n,[(.050*s,-.01,.018),(.050*s+q,-.060,.012),(.050*s+q*1.2,-.075,.004)],[.010,.009,.002],y_,6) for q in (-.028,0,.028)]; tube("leg"+n,[(.05*s,-.01,.018),(.05*s,.035,.008)],[.009,.003],y_,6)
    [cap("tail",(x*.5,.12,.22),(x,.27,.085),.028,.020,d,.015) for x in (-.03,0,.03)]
    def paint(v,k,b): x,y,z=v.T; f=np.isin(b,["body","legL","legR"])&(y<.06)&(np.sin(z*165)>.55)&(z<.45)&(np.sin(x*70)**2>.10); k[f]=(.22,.14,.09); q=np.isin(b,["armL","armR","tail"])&(np.sin(z*120)>.80); k[q]=(.32,.24,.18); return k
    r=build(.0095,1.0,paint); bird_moves(r[0],1.1,.4,16,.06); return r
def penguin():
    k_=(.022,.026,.036); w=(.87,.87,.84); o=(.85,.36,.03); wings(dict(h=.16,neck=[(0,0,.42),(0,-.01,.47)],tail=[(0,.11,.10)],lx=.06,wx=.125,wy=0,wz=.38)); ell("body",(0,.015,.235),(.142,.128,.205),k_,.03); ell("body",(0,-.035,.225),(.112,.100,.180),w,.01); cap("neck",(0,0,.38),(0,-.005,.45),.095,.090,k_,.04); ell("head",(0,-.010,.500),(.096,.096,.092),k_,.03); [ell("head",(.044*s,-.062,.500),(.040,.042,.048),w,.012) for s in (-1,1)]; tube("head",[(0,-.095,.490),(0,-.140,.480),(0,-.165,.468)],[.022,.015,.002],o,9); eyes(.038,-.096,.515,.012); ell("neck",(0,-.055,.425),(.060,.045,.030),(.85,.52,.10),.02)
    for s,n in ((1,"L"),(-1,"R")): ell("arm"+n,(.155*s,.0,.27),(.022,.056,.135),k_,.012,(-.22*s,'Y')); ell("leg"+n,(.062*s,-.045,.020),(.046,.080,.022),o,.015); cap("leg"+n,(.062*s,0,.05),(.062*s,0,.13),.042,.055,k_,.02)
    cap("tail",(0,.11,.10),(0,.17,.05),.035,.012,k_,.02); r=build(.0110,.98); bird_moves(r[0],.55,.35,20,.012,.17); return r
def flamingo():
    c=(.86,.27,.27); l=(.90,.45,.42); wings(dict(h=.42,neck=[(0,-.10,.52),(0,-.19,.74)],tail=[(0,.14,.52)],lx=.04,wx=.075,wy=.0,wz=.53)); ell("body",(0,.02,.50),(.085,.150,.090),c,.03,(.12,'X')); pts=[(0,-.09,.53),(0,-.165,.555),(0,-.175,.63),(0,-.125,.70),(0,-.135,.78),(0,-.185,.805)]; [cap("neck",a,b,r0,r1,l,.015) for a,b,r0,r1 in zip(pts,pts[1:],(.044,.030,.025,.024,.024),(.030,.025,.024,.024,.028))]; ell("head",(0,-.200,.805),(.036,.050,.036),l,.015); tube("head",[(0,-.240,.800),(0,-.285,.785),(0,-.300,.745)],[.020,.017,.012],(.88,.80,.72),9); tube("head",[(0,-.298,.760),(0,-.300,.730),(0,-.285,.708)],[.0145,.012,.003],BK,8); [orb("head",(.030*s,-.215,.815),(.009,.009,.010),(.80,.60,.10)) for s in (-1,1)]; [orb("head",(.034*s,-.219,.815),(.006,.006,.007),BK) for s in (-1,1)]
    for s,n in ((1,"L"),(-1,"R")): ell("arm"+n,(.080*s,.045,.515),(.020,.140,.066),(.80,.15,.18),.015,(.10,'X')); cap("arm"+n,(.070*s,.13,.50),(.045*s,.22,.47),.030,.008,(.10,.03,.04),.02); tube("leg"+n,[(.040*s,.02,.44),(.040*s,.03,.24),(.040*s,.0,.02)],[.013,.012,.009],(.86,.36,.36),8); orb("leg"+n,(.040*s,.03,.235),(.016,.016,.016),(.70,.18,.20)); ell("leg"+n,(.040*s,-.035,.012),(.034,.045,.010),(.70,.18,.20),.01)
    cap("tail",(0,.14,.52),(0,.215,.50),.050,.018,c,.03); r=build(.0095,.74); bird_moves(r[0],.5,.5,24,.015); return r
def dolphin():
    g=(.13,.20,.29); w=(.74,.77,.78); bone("body",(0,-.05,.22)); bone("neck",(0,-.18,.24),"body"); bone("head",(0,-.24,.25),"neck"); bone("tail",(0,.12,.22),"body"); bone("tail2",(0,.26,.21),"tail")
    cap("body",(0,-.17,.24),(0,.08,.235),.108,.100,g,.04); cap("tail",(0,.09,.235),(0,.26,.215),.092,.046,g,.04); cap("tail2",(0,.26,.215),(0,.38,.215),.044,.024,g,.03); [ell("tail2",(.075*s,.425,.215),(.085,.036,.012),g,.02,(.45*s,'Z')) for s in (-1,1)]; ell("head",(0,-.265,.250),(.094,.090,.088),g,.04); cap("head",(0,-.33,.225),(0,-.430,.215),.034,.022,g,.025); ell("body",(0,-.08,.185),(.080,.190,.065),w,.02); ell("head",(0,-.31,.205),(.058,.070,.036),w,.02); cap("body",(0,-.03,.32),(0,.055,.425),.046,.006,g,.03); eyes(.080,-.300,.250,.012); tube("head",[(.036,-.350,.212),(.026,-.420,.208)],[.003,.002],BK,4); tube("head",[(-.036,-.350,.212),(-.026,-.420,.208)],[.003,.002],BK,4)
    for s,n in ((1,"L"),(-1,"R")): bone("arm"+n,(.085*s,-.13,.19),"body"); cap("arm"+n,(.080*s,-.14,.195),(.185*s,-.06,.130),.036,.008,g,.02)
    r=build(.0105,.86); rig=r[0]; animate(rig,"walk",26,lambda t:{"loc":(0,0,.10+.10*sin(t)),"body":(-.42*cos(t),0,.05*sin(t)),"neck":(-.08*cos(t-.5),0,0),"tail":(.32*sin(t),0,0),"tail2":(.45*sin(t-.7),0,0),"armL":(0,0,.2*sin(t)),"armR":(0,0,-.2*sin(t))}); animate(rig,"idle",72,lambda t:{"loc":(0,0,.05+.025*sin(t)),"body":(.05*sin(t),.05*sin(t),.04*sin(t)),"tail":(.16*sin(2*t),0,0),"tail2":(.24*sin(2*t-.7),0,0),"armL":(0,0,.15*sin(t)),"armR":(0,0,-.15*sin(t))}); return r
PEOPLE=["salim","maryam","grandpa","pearl","boy","girl","footballer","chef","doctor","astronaut","pilot","fisherman","firefighter","diver","builder","superhero"]
ANIMALS=["camel","oryx","leopard","turtle","horse","goat","falcon","saluki","fox","cat","rabbit","lion","tiger","elephant","giraffe","panda","monkey","penguin","flamingo","dolphin"]
if __name__=="__main__":
    for NAME in PEOPLE+ANIMALS:
        if not wanted(NAME): continue
        prims.clear(); hard.clear(); bones.clear(); order.clear(); rig,ob=globals()[NAME](); scene.frame_set(0)
        export("pieces/"+NAME,[rig,ob],export_animations=True,export_animation_mode="NLA_TRACKS",export_force_sampling=True)
        rig.data.pose_position="REST"; bpy.context.view_layer.update(); portrait(NAME,[ob],yaw=24 if NAME in PEOPLE else 42,pitch=8 if NAME in PEOPLE else 12,crop=.60 if NAME in PEOPLE+["monkey"] else 1)
        if CHECK: portrait(NAME,[ob],yaw=35,pitch=10,out=os.path.join(CHECK,NAME+"-b.png"))
        for o in (ob,rig): bpy.data.objects.remove(o)
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
