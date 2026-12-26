"""The cars. Each is one lofted body (nose to tail in u, sill to roof in v) with glass, lights and grilles laid on its surface.
Usage: Blender -b -P cars.py -- [name ...]   Sizes are real metres, scaled down at the end."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *
from mathutils.bvhtree import BVHTree
SCALE=.150; BLK=(.012,.012,.014); DK=(.035,.035,.04); GLS=(.010,.014,.018); CHR=(.75,.76,.78); GUN=(.16,.165,.18); SIL=(.52,.53,.55); RED_=(.62,.008,.008); WHT=(.95,.96,1); AMB=(.9,.30,.02); GOLD=(.70,.45,.14)
def curve(pts):
    x=np.array([p[0] for p in pts],float); y=np.array([p[1] for p in pts],float); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    def f(u):
        i=min(max(int(np.searchsorted(x,u)-1),0),len(h)-1); t=(min(max(u,x[0]),x[-1])-x[i])/h[i]; return float((1+2*t)*(1-t)**2*y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*y[i+1]+t*t*(t-1)*h[i]*m[i+1])
    return f
def straight(pts): x=[p[0] for p in pts]; y=[p[1] for p in pts]; return lambda u: float(np.interp(u,x,y))
class Car:
    def __init__(s,col,L,W,top,belt,low,plan,wheels,roof=.60,sharp=False,box=0,hips=(0,0),tuck=.9,rim="five",rimcol=SIL,col2=None,wide=.27,face=1,clad=None):
        s.L,s.W,s.col,s.box_,s.roof,s.sharp,s.tuck=L,W,C_(col),box,roof,sharp,tuck; s.b=Part(); s.wheels=wheels; s.wide=wide; mk=straight if sharp else curve; s.col2=C_(col2) if col2 else None
        s.top,s.belt,s.low=mk(top),mk(belt),mk(low); pl=mk(plan); uf,ur,rf,rr=wheels
        s.half=lambda u: W/2*(pl(u)+hips[0]*math.exp(-((u-uf)/.085)**2)+hips[1]*math.exp(-((u-ur)/.10)**2))
        us=np.unique(np.concatenate([np.linspace(0,.05,7),np.linspace(.05,.95,58),np.linspace(.95,1,7)])); vs=np.linspace(0,10,11 if sharp else 31)
        if sharp: us=np.unique(np.concatenate([[p[0] for q in (top,belt,low,plan) for p in q],np.linspace(0,1,9)]))
        bm=bmesh.new(); R_=[]
        for u in us:
            h=[s.S(u,v) for v in vs]; r=[bm.verts.new(p) for p in h]+[bm.verts.new((-p[0],p[1],p[2])) for p in h[-2:0:-1]]; R_.append(r)
        for A,B in zip(R_,R_[1:]):
            for i in range(len(A)): j=(i+1)%len(A); bm.faces.new((A[i],A[j],B[j],B[i]))
        for r in (R_[0],R_[-1]):
            c=bm.verts.new(sum((v.co for v in r),Vector())/len(r))
            for i in range(len(r)): bm.faces.new((r[i],r[(i+1)%len(r)],c))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); s.tree=BVHTree.FromBMesh(bm); s.bm=bm; s.cuts=[]
        for u,r in ((uf,rf),(ur,rr)):
            y=s.y(u); w=s.half(u)
            for g in (-1,1): c=bmesh.new(); bmesh.ops.create_cone(c,cap_ends=True,segments=40,radius1=r*1.13,radius2=r*1.13,depth=.8); c.transform(T((g*(w-wide-.05+.4),y,r+.015))@S((1,1,max(1.04/1.13,min(1,(s.belt(u)-.055-r-.015)/(r*1.13))),1))@R(math.pi/2,4,'Y')); s.cuts.append(c)
        s.parts=[s.b]; s.rim(rim,rimcol,face)
        if clad: # unpainted arches and sills, for the off-roaders
            for u,r in ((uf,rf),(ur,rr)):
                for g in (-1,1): s.b.tube([(g*(s.half(u)-.01),s.y(u)+r*1.17*math.cos(a),r+.015+r*1.17*math.sin(a)) for a in np.linspace(-.15,math.pi+.15,22)],clad if clad is not True else .055,"matte",DK,6)
    def y(s,u): return (u-.5)*s.L
    def ctrl(s,u):
        w,zl,zb,zt=s.half(u),s.low(u),s.belt(u),s.top(u); zb=min(zb,zt-.01); h=zt-zb; c=min(max((h-.10)/.28,0),1); c=c*c*(3-2*c); B=s.box_; q=lambda a,b:a+(b-a)*B
        r=s.roof*s.W/2; r8=(q(.74,.84)*w)*(1-c)+r*c; b6=q(s.tuck,.97)*w
        return [(0,zl),(.80*w,zl),(q(.955,.985)*w,zl+.07),(w,zl+.48*(zb-zl)),(q(.985,1)*w,zb-.10*min(1,(zb-zl)/.4)),(q(.945,.985)*w,zb),(b6,zb+.07*h),((b6+r8)/2+.012*c,zb+.50*h),(r8,zb+q(.88,.93)*h),(r8*.72,zb+.975*h),(0,zt)]
    def S(s,u,v):
        P=s.ctrl(u); i=min(int(v),9); t=v-i; g=lambda k:(-P[-k][0],P[-k][1]) if k<0 else (-P[20-k][0],P[20-k][1]) if k>10 else P[k]
        if s.sharp: a,b=P[i],P[i+1]; x,z=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
        else:
            a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); x,z=(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0,1))
        return Vector((max(x,0),s.y(u),z))
    def patch(s,u0,u1,v0,v1,mat,col,nu=14,nv=8,off=.008,both=True):
        """a piece of the body's own skin, lifted slightly: windows, bonnets, side blades. v0 and v1 may be functions of u."""
        bm=bmesh.new(); G=[]; fn=lambda v,u:v(u) if callable(v) else v
        for i in range(nu+1):
            u=u0+(u1-u0)*i/nu; a,b=fn(v0,u),fn(v1,u); row=[]
            for j in range(nv+1):
                v=a+(b-a)*j/nv; e=1e-3; p=s.S(u,v); du=s.S(min(u+e,1),v)-s.S(max(u-e,0),v); dv=s.S(u,min(v+e*5,10))-s.S(u,max(v-e*5,0)); n=dv.cross(du); n=n.normalized() if n.length>1e-9 else Vector((0,0,1))
                if n.dot(Vector((p.x,0,p.z-.4)))<0 and v>4: n=-n
                row.append(bm.verts.new(p+n*off))
            G.append(row)
        for A,B in zip(G,G[1:]):
            for j in range(nv): bm.faces.new((A[j],B[j],B[j+1],A[j+1]))
        s.flip(bm); s.b.add(bm,mat,col,both=both); return s
    def flip(s,bm):
        bm.normal_update(); n=sum((f.normal.dot(f.calc_center_median()-Vector((0,f.calc_center_median().y,.45))) for f in bm.faces)); 
        if n<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    def decal(s,view,poly,mat,col,off=.010,both=True,grid=.07,round_=0,tilt=0):
        """an outline projected onto the body. front/back: (x,z); side: (u,z); top: (x,u)"""
        poly=chaikin(poly,round_) if round_ else poly; O={"front":Vector((0,1,0)),"back":Vector((0,-1,0)),"side":Vector((-1,0,0)),"top":Vector((0,0,-1))}[view]; bm=bmesh.new()
        f={"front":lambda a,b:(a,-9,b),"back":lambda a,b:(a,9,b),"side":lambda a,b:(9,s.y(a),b),"top":lambda a,b:(a,s.y(b),9)}[view]; bm.faces.new([bm.verts.new(f(*p)) for p in poly]); bmesh.ops.triangulate(bm,faces=bm.faces[:])
        for _ in range(7):
            e=[e for e in bm.edges if e.calc_length()>grid]
            if not e: break
            bmesh.ops.subdivide_edges(bm,edges=e,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        for v in bm.verts:
            hit,n,_,_=s.tree.ray_cast(v.co,O)
            if hit is None: hit,n,_,_=s.tree.find_nearest(v.co+O*(9-s.L/2 if view in("front","back") else 9-s.W/2)); n=-O
            v.co=hit-O*off*.6+n*off*.6
        bm.normal_update()
        if sum(f.normal.dot(O)*f.calc_area() for f in bm.faces)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        s.b.add(bm,mat,col,both=both); return s
    def disc(s,view,c,r,mat,col,**k): return s.decal(view,[(c[0]+(r if not isinstance(r,tuple) else r[0])*math.cos(a),c[1]+(r if not isinstance(r,tuple) else r[1])*math.sin(a)) for a in np.linspace(0,math.tau,20,endpoint=False)],mat,col,**k)
    def lamp(s,view,poly,col=WHT,rim=BLK,**k): # a dark lens with a bright core
        c=np.mean(poly,0); s.decal(view,poly,"glass",rim,off=.008,**k); return s.decal(view,[tuple(c+(np.array(p)-c)*.72) for p in poly],"glow",col,off=.014,**k)
    def round(s,view,c,r,col=WHT,rim=CHR,**k): s.disc(view,c,r,"shine",rim,off=.008); return s.disc(view,c,r*.78,"glow",col,off=.016)
    def glass(s,ws,rw,side,vb=6.15,vt=7.95,edge=8.15,back=True):
        s.patch(ws[0],ws[1],edge,10,"glass",GLS,10,10)
        if back: s.patch(rw[0],rw[1],edge,10,"glass",GLS,10,10)
        for a,b in side: s.patch(a,b,vb,vt,"glass",GLS,16,6)
        return s
    def stripe(s,x0,x1,u0,u1,col,mat="paint"): return s.decal("top",[(x0,u0),(x1,u0),(x1,u1),(x0,u1)],mat,col,off=.006,grid=.12)
    def rim(s,kind,col,face):
        uf,ur,rf,rr=s.wheels
        for i,(u,r) in enumerate(((uf,rf),(uf,rf),(ur,rr),(ur,rr))):
            g=1 if i%2 else -1; x=s.half(u)-s.wide/2-.012; p=Part(f"wheel{i}",(g*x,s.y(u),r)); M=T(p.at)@R(0 if g>0 else math.pi,4,'Z')@R(math.pi/2,4,'Y'); w=s.wide/2; k=.74*r if kind not in("steel","off","classic") else .60*r
            p.lathe([(k,-w),(r*.96,-w),(r,-w*.75),(r,w*.75),(r*.96,w),(k*1.02,w*.98),(k,w*.80)],"matte",BLK,M,26); p.lathe([(k*1.01,w*.86),(k*.93,w*.86),(k*.90,w*.2),(0,w*.15)],"shine",GUN if kind!="disc" else col,M,26); p.lathe([(k*1.01,w*.80),(k*1.01,w*.95),(k*.93,w*.95),(k*.93,w*.7)],"shine",col,M,26)
            n={"five":5,"ten":10,"mesh":14,"y":7,"steel":6,"off":6,"classic":5,"disc":0,"turbine":18}[kind]
            for q in range(n):
                A=R(q*math.tau/n,4,'Z'); ww={"five":.24,"ten":.10,"mesh":.055,"y":.10,"steel":.22,"off":.20,"classic":.30,"turbine":.05}[kind]*k
                p.box((k*.52,0,w*.72),(k*.88,ww,.035),"shine",col,rot=R(.0,4,'X')) if False else p.add(_spoke(k,ww,w,kind),"shine",col,M@A)
            p.lathe([(k*.20,w*.55),(k*.20,w*.90),(k*.10,w*.97),(0,w*.97)],"shine",col if kind!="disc" else GUN,M,14); s.parts.append(p)
    def mirrors(s,u,col=None,out=.10): z=s.belt(u)+.10; x=s.half(u); s.b.box((x+out,s.y(u),z),(.20,.12,.13),"paint",col or s.col,bevel=.04,both=True); s.b.box((x+.0,s.y(u)+.01,z-.05),(.16,.05,.03),"matte",BLK,both=True); return s
    def pipes(s,xs,z,r=.045,u=1.0,col=CHR):
        for x in xs: s.b.cyl((x,s.y(u)-.14,z),(x,s.y(u)+.035,z),r,"shine",col,n=14,both=True); s.b.cyl((x,s.y(u)+.030,z),(x,s.y(u)+.038,z),r*.78,"matte",BLK,n=14,both=True)
        return s
    def wing(s,u,z,span,chord=.28,col=BLK,post=.45,mat="paint",ends=True): 
        y=s.y(u); s.b.box((0,y,z),(span,chord,.035),mat,col,bevel=.012,rot=R(-.10,4,'X')); b=s.top(min(u,.97))-.05; s.b.box((span/2*post,y,(z+b)/2),(.035,chord*.6,z-b),mat,col,both=True)
        if ends: s.b.box((span/2,y,z),(.025,chord*1.15,.14),mat,col,both=True)
        return s
    def splitter(s,col=BLK,out=.0,z=None): z=z or s.low(.04)-.01; w=s.half(.05); s.b.box((0,s.y(0)+.30-out,z+.01),(w*1.80,.55,.03),"matte",col,bevel=.012); return s
    def skirt(s,col=BLK): uf,ur,rf,rr=s.wheels; a,b=s.y(uf)+rf*1.2,s.y(ur)-rr*1.2; s.b.box((s.half(.5)-.05,(a+b)/2,s.low(.5)+.03),(.12,b-a,.07),"matte",col,bevel=.02,both=True); return s
    def diffuser(s,n=5,z=.30): 
        w=s.half(.97)*.62; s.decal("back",[(-w,z-.10),(w,z-.10),(w*.92,z+.10),(-w*.92,z+.10)],"matte",BLK,both=False)
        for i in range(n): s.b.box(((i/(n-1)-.5)*w*1.6,s.y(1)-.05,z+.045),(.02,.16,.09),"matte",DK)
        return s
    def seam(s,us,z0,z1): # door shuts
        for u in us: s.decal("side",[(u,z0),(u+.0022,z0),(u+.0022,z1),(u,z1)],"matte",BLK,off=.005)
        return s
    def handle(s,u,z,col=None): s.b.box((s.half(u)+.004,s.y(u),z),(.03,.20,.03),"paint",col or s.col,bevel=.01,both=True); return s
    def done(s,name,**k):
        z=getattr(s,"plate",.50); s.tree=BVHTree.FromBMesh(s.bm) # yellow Omani number plates
        for v,h in (("back",z),("front",s.low(0)+.09)):
            s.decal(v,[(-.19,h-.055),(.19,h-.055),(.19,h+.055),(-.19,h+.055)],"matte","F2B90F",off=.03,both=False)
            for x in (-.13,-.08,-.03,.04,.09,.14): s.decal(v,[(x-.014,h-.03),(x+.014,h-.03),(x+.014,h+.03),(x-.014,h+.03)],"matte",BLK,off=.036,both=False)
        me=bpy.data.meshes.new("b"); s.bm.to_mesh(me); s.bm.free(); ob=bpy.data.objects.new("b",me); scene.collection.objects.link(ob); [me.materials.append(plain(f"s{i}",(1,1,1))) for i in range(2)]
        cs=[]
        for c in s.cuts:
            for f in c.faces: f.material_index=1
            m2=bpy.data.meshes.new("c"); c.to_mesh(m2); c.free(); [m2.materials.append(x) for x in me.materials]; o=bpy.data.objects.new("c",m2); scene.collection.objects.link(o); cs.append(o); d=ob.modifiers.new("c","BOOLEAN"); d.operation="DIFFERENCE"; d.object=o; d.solver="EXACT"
        dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).data; bm=bmesh.new(); bm.from_mesh(e)
        for co,no in getattr(s,"planes",[]): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no)
        [bpy.data.objects.remove(o) for o in cs+[ob]]
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); s.b.V,V=[],s.b.V; s.b.F,F=[],s.b.F; s.b.K,K=[],s.b.K
        bm.verts.index_update(); s.b.V=[v.co.copy() for v in bm.verts]; s.b.F=[[v.index for v in f.verts] for f in bm.faces]; s.b.K=[("matte",BLK) if f.material_index==1 or (f.normal.z<-.8 and f.calc_center_median().z<.5) else ("paint",s.shade(f.calc_center_median())) for f in bm.faces]; o=len(s.b.V); s.b.V+=V; s.b.F+=[[o+i for i in f] for f in F]; s.b.K+=K; bm.free()
        ship(name,s.parts,SCALE,**{"yaw":40,"pitch":13,**k})
    def shade(s,p): return s.two(p) if getattr(s,"two",None) else s.col
def _spoke(k,ww,w,kind):
    b=bmesh.new(); z0,z1=w*.88,w*.74; pts=[(k*.12,ww*.42),(k*.96,ww*.5)]; bot=w*.30; q=[]
    for x,h,z in ((pts[0][0],pts[0][1],z0),(pts[1][0],pts[1][1],z1+w*.1)): q.append([b.verts.new(p) for p in ((x,-h,bot),(x,h,bot),(x,h*.8,z),(x,-h*.8,z))])
    for i in range(4): b.faces.new((q[0][i],q[0][(i+1)%4],q[1][(i+1)%4],q[1][i]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); 
    if kind=="y":
        c=b.copy(); c.transform(R(.22,4,'Z')); me=bpy.data.meshes.new("y"); c.to_mesh(me); c.free(); b.from_mesh(me); bpy.data.meshes.remove(me)
    return b

# ---------- shared silhouettes ----------
LOW=[(0,.34),(.05,.21),(.14,.16),(.86,.17),(.95,.26),(1,.36)]; PLAN=[(0,.70),(.015,.80),(.06,.93),(.16,.985),(.5,1),(.84,.985),(.95,.93),(.988,.86),(1,.78)]
MUSCLE=dict(L=5.02,W=1.92,top=[(0,.70),(.012,.82),(.05,.90),(.20,.985),(.345,1.03),(.40,1.17),(.47,1.36),(.55,1.43),(.64,1.41),(.74,1.27),(.83,1.13),(.90,1.12),(.985,1.10),(1,1.0)],belt=[(0,.66),(.05,.83),(.2,.90),(.45,.93),(.65,.98),(.8,1.03),(.95,1.04),(1,.96)],low=LOW,plan=PLAN,wheels=(.195,.785,.36,.37),roof=.58,hips=(.0,.03))
SEDAN=dict(L=5.0,W=1.9,top=[(0,.66),(.012,.78),(.05,.86),(.22,.97),(.31,1.03),(.37,1.19),(.44,1.39),(.53,1.47),(.66,1.45),(.76,1.30),(.85,1.12),(.98,1.10),(1,1.0)],belt=[(0,.62),(.05,.78),(.25,.90),(.5,.95),(.75,1.0),(.95,1.02),(1,.94)],low=LOW,plan=PLAN,wheels=(.19,.80,.35,.35),roof=.60)
SUPER=dict(L=4.6,W=1.98,top=[(0,.40),(.012,.50),(.08,.62),(.20,.78),(.255,.84),(.32,.96),(.42,1.12),(.50,1.17),(.60,1.14),(.72,1.03),(.86,.95),(.985,.92),(1,.84)],belt=[(0,.37),(.05,.52),(.15,.70),(.26,.76),(.45,.79),(.65,.88),(.80,.92),(.95,.90),(1,.80)],low=[(0,.22),(.05,.15),(.14,.12),(.86,.13),(.95,.20),(1,.32)],plan=[(0,.72),(.015,.82),(.06,.93),(.16,.985),(.45,.96),(.75,1),(.95,.95),(.988,.89),(1,.82)],wheels=(.205,.785,.34,.36),roof=.52,hips=(.02,.03),wide=.31)
GT=dict(L=4.7,W=1.95,top=[(0,.52),(.012,.64),(.06,.76),(.20,.93),(.38,1.0),(.44,1.11),(.52,1.27),(.59,1.30),(.68,1.26),(.80,1.10),(.90,1.02),(.985,1.0),(1,.92)],belt=[(0,.48),(.05,.68),(.2,.84),(.45,.87),(.65,.92),(.8,.97),(.95,.95),(1,.86)],low=[(0,.26),(.05,.17),(.14,.14),(.86,.15),(.95,.23),(1,.34)],plan=PLAN,wheels=(.185,.79,.35,.36),roof=.53,hips=(.02,.05),wide=.30)
SUV=dict(L=5.0,W=1.97,top=[(0,.80),(.012,.98),(.04,1.06),(.22,1.15),(.275,1.20),(.33,1.42),(.39,1.66),(.47,1.76),(.80,1.74),(.92,1.62),(.955,1.40),(.985,1.10),(1,.98)],belt=[(0,.76),(.05,.98),(.25,1.08),(.6,1.12),(.9,1.15),(1,.94)],low=[(0,.44),(.05,.32),(.14,.25),(.86,.26),(.95,.36),(1,.46)],plan=[(0,.80),(.015,.88),(.06,.96),(.16,.99),(.5,1),(.86,.99),(.95,.96),(.988,.92),(1,.86)],wheels=(.19,.79,.40,.40),roof=.68,box=.45)
def spec(b,**k): d={**b,**k}; return d
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"garage.py")).read())
for n,f in list(CARS.items()):
    if wanted(n): f(n)
