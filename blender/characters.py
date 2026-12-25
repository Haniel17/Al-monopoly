"""Sculpts, rigs and animates the six walking characters. Usage: Blender -b -P characters.py -- <name>
Bodies are blended volumes turned into one smooth skin; every character faces -y (three.js +z)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
NAME=sys.argv[-1]; V3=lambda *a: np.array(a,float)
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
def build(voxel,scale,paint=None):
    v,f=skin(voxel); D=np.stack([sdf(p,v) for p in prims],1); cols=np.array([p[3] for p in prims],float); w=np.exp(-np.maximum(D-D.min(1,keepdims=True),0)/(voxel*.55)); col=(w@cols)/w.sum(1,keepdims=True)
    near=D.argmin(1)
    if paint is not None: col=paint(v,col,np.array([p[0] for p in prims])[near])
    W=np.zeros((len(v),len(order))); B=np.array([order.index(p[0]) for p in prims])
    for b in range(len(order)):
        if (B==b).any(): W[:,b]=np.exp(-np.maximum(D[:,B==b].min(1)-D.min(1),0)/.022)
    W/=W.sum(1,keepdims=True); W[W<.03]=0; W/=W.sum(1,keepdims=True)
    V=[tuple(x) for x in v]; Fc=[tuple(map(int,x)) for x in f]; Cs=[tuple(c) for c in col]; Ws=[{order[i]:float(r[i]) for i in np.nonzero(r)[0]} for r in W]
    for b,kind,a,c in hard:
        bm=bmesh.new()
        if kind=="orb": bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=7,radius=1); bmesh.ops.transform(bm,matrix=T(a[0])@S((*(a[1] if isinstance(a[1],tuple) else (a[1],)*3),1)),verts=bm.verts)
        else:
            pts=[Vector(p) for p in a[0]]; rr=[]
            for i,p in enumerate(pts):
                d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized().to_track_quat('Z','Y').to_matrix(); rr.append([bm.verts.new(p+d@Vector((a[1][i]*math.cos(k*math.tau/a[2]),a[1][i]*math.sin(k*math.tau/a[2]),0))) for k in range(a[2])])
            for A,Bb in zip(rr,rr[1:]):
                for i in range(a[2]): bm.faces.new((A[i],A[(i+1)%a[2]],Bb[(i+1)%a[2]],Bb[i]))
            bm.faces.new(rr[0][::-1]); bm.faces.new(rr[-1])
        bm.verts.index_update(); o=len(V); V+=[tuple(x.co) for x in bm.verts]; Fc+=[tuple(o+x.index for x in fc.verts) for fc in bm.faces]; Cs+=[tuple(c)]*len(bm.verts); Ws+=[{b:1.0}]*len(bm.verts); bm.free()
    me=bpy.data.meshes.new(NAME); me.from_pydata(V,[],Fc); me.update(); at=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); at.data.foreach_set("color",np.concatenate([np.array(Cs),np.ones((len(Cs),1))],1).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    m=plain(NAME+"_skin",(1,1,1),.72); nt=m.node_tree; vc=nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"; nt.links.new(vc.outputs[0],next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED").inputs["Base Color"]); me.materials.append(m)
    ob=bpy.data.objects.new(NAME,me); scene.collection.objects.link(ob)
    dm=ob.modifiers.new("d","DECIMATE"); dm.ratio=.62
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
rig,ob=globals()[NAME](); scene.frame_set(0)
export("char-"+NAME,[rig,ob],export_animations=True,export_animation_mode="NLA_TRACKS",export_force_sampling=True)
