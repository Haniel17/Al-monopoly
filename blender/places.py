"""Models the landmark on every space. Usage: Blender -b -P places.py -- <side 0-3|base|mosque|palace|props>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
PART = sys.argv[-1]; H = 10.2; TW = 1.6; C = 3.0
Q = Build(); M = I; props = []            # props: instanced palms etc. in board coordinates

def at(m): global M; M = m
def box(x,y,z,w,d,h,mat,rot=0,bevel=0): Q.box((0,0,0),(w,d,h),mat,M@T((x,y,z))@R(rot,4,'Z'),bevel)
def lathe(x,y,prof,mat,n=20,smooth=True,rot=0): Q.lathe(prof,n,mat,M@T((x,y,0)),smooth,rot)
def shape(x,y,z,loops,d,mat,rot=0): Q.shape(loops,d,mat,M@T((x,y,z))@R(rot,4,'Z'))
def rod(a,b,r,mat,n=8,r2=None):
    a,b=Vector(a),Vector(b); d=b-a; Q.lathe([(0,0),(r,0),(r if r2 is None else r2,d.length),(0,d.length)],n,mat,M@T(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),True)
def ball(x,y,z,r,mat,k=(1,1,1),sub=2): b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r); Q.take(b,M@T((x,y,z))@S((*k,1)),mat,True)
def ground(mat,w=TW-.04,d=1.43): box(0,.715,0,w,d,.075,mat)
G=.075                                     # top of a plot
PALM=.62
def palm(x,y,k=.62): p=M@Vector((x,y,G)); props.append(["palm",p.x,p.y,p.z,k*PALM*random.uniform(.88,1.12),random.uniform(0,6.28)])
def openings(x0,x1,y,z,h,n,mat="dark",gap=.42,rot=0,frame=None):
    """row of pointed openings on a front face"""
    s=(x1-x0)/n
    for i in range(n):
        x=x0+s*(i+.5); w=s*(1-gap); shape(x,y,0,[arch(0,w,z,z+h*.62,z+h)],.014,mat,rot)
        if frame: shape(x,y,0,[arch(0,w*1.32,z-.004,z+h*.66,z+h*1.12),arch(0,w,z-.002,z+h*.62,z+h)],.026,frame,rot)
def crenel(x,y,w,d,z,mat,k=.034):
    for a0,b0,L,rot in ((x,y-d/2,w,0),(x,y+d/2,w,0),(x-w/2,y,d,1),(x+w/2,y,d,1)):
        n=max(2,round(L/(k*1.75)))
        for i in range(n):
            t=(i+.5)/n*L-L/2; px,py=(a0+t,b0) if not rot else (a0,b0+t)
            box(px,py,z,k if not rot else k*.55,k*.55 if not rot else k,k*1.25,mat)
def keep(x,y,w,d,h,mat,n=2,crn=True,z=G,door=None):
    """battered rectangular fort block"""
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: s=1.0 if v.co.z<0 else .94; v.co=Vector((v.co.x*w*s,v.co.y*d*s,(v.co.z+.5)*h))
    Q.take(b,M@T((x,y,z)),mat)
    if crn: crenel(x,y,w*.92,d*.92,z+h-.004,mat)
    if n: openings(x-w*.4,x+w*.4,y-d*.482,z+h*.55,h*.2,n,gap=.6)
    if door: shape(x,y-d*.497,0,[arch(0,door,z,z+door*1.0,z+door*1.6)],.02,"wood2")
def tower(x,y,r,h,mat,taper=.86,z=G,crn=True,wins=5,band=True):
    r2=r*taper
    lathe(x,y,[(r*1.04,z),(r,z+.03),(r2,z+h*.9),(r2*1.08,z+h*.92),(r2*1.08,z+h),(r2*.9,z+h),(r2*.9,z+h*.95),(0,z+h*.95)],mat,24)
    if band: lathe(x,y,[(r*.965*1.0+r2*.03,z+h*.6),(r2*1.07,z+h*.61),(r2*1.06,z+h*.64),(r2,z+h*.65)],mat,24)
    if crn:
        n=max(8,round(6.28*r2/.060))
        for i in range(n): a=i*math.tau/n; box(x+r2*math.cos(a),y+r2*math.sin(a),z+h-.004,.022,.036,.042,mat,a)
    for i in range(wins):
        a=-math.pi/2+(i-(wins-1)/2)*.62; rr=(r+(r2-r)*.78); shape(x+rr*math.cos(a),y+rr*math.sin(a),0,[arch(0,.045,z+h*.72,z+h*.78,z+h*.82)],.03,"dark",a+math.pi/2)
def house(x,y,w,d,h,mat="white",n=2,floors=1,trim=None,z=G,crn=False,door=True,win="dark"):
    box(x,y,z,w,d,h,mat); 
    for a,b,ww,dd in ((x,y-d/2+.012,w,.024),(x,y+d/2-.012,w,.024),(x-w/2+.012,y,.024,d),(x+w/2-.012,y,.024,d)): box(a,b,z+h,ww,dd,.03,trim or mat)
    if crn: crenel(x,y,w-.03,d-.03,z+h+.028,trim or mat,.034)
    fh=h/floors
    for f in range(floors):
        if f==0 and door: shape(x,y-d/2,0,[arch(0,w*.2,z,z+fh*.42,z+fh*.62)],.02,"wood2"); rngs=((x-w*.46,x-w*.13),(x+w*.13,x+w*.46))
        else: rngs=((x-w*.45,x+w*.45),)
        for a,b in rngs: openings(a,b,y-d/2,z+fh*(f+.3),fh*.46,max(1,round(n*(b-a)/w)),win,.45,frame=trim)
    for s in (-1,1): openings(0,0,0,0,0,0) if False else shape(x+s*w/2,y,0,[arch(0,d*.22,z+h*.45,z+h*.62,z+h*.75)],.014,win,math.pi/2)
def dhow(x,y,k=1,rot=0,z=G,sail=False):
    global M; old=M; M=old@T((x,y,z))@R(rot,4,'Z')@S((k,k,k,1))
    b=bmesh.new(); secs=[]; N=11
    for i in range(N):
        t=i/(N-1)*2-1; w=.115*(1-abs(t)**2.6)+.004; sh=.10+.09*abs(t)**2+(.05 if t<-.8 else 0); xx=t*.36+(.07*t if t>0 else 0)
        secs.append([b.verts.new((xx,-w,sh)),b.verts.new((xx,-w*.8,.03)),b.verts.new((xx,0,-.03 if abs(t)<.9 else .05)),b.verts.new((xx,w*.8,.03)),b.verts.new((xx,w,sh)),b.verts.new((xx,w*.8,sh-.03)),b.verts.new((xx,-w*.8,sh-.03))])
    for A,B in zip(secs,secs[1:]):
        for i in range(7): b.faces.new((A[i],B[i],B[(i+1)%7],A[(i+1)%7]))
    b.faces.new(secs[0]); b.faces.new(secs[-1][::-1]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); Q.take(b,M,"wood2",True)
    box(-.27,0,.12,.13,.13,.07,"wood"); box(-.27,0,.19,.15,.15,.012,"wood2"); rod((.42,0,.17),(.56,0,.26),.008,"wood")
    if sail:
        rod((.03,0,.02),(.06,0,.62),.012,"wood"); rod((-.27,0,.80),(.36,0,.34),.008,"wood")
        b=bmesh.new(); g=[[None]*7 for _ in range(7)]
        for i in range(7):
            for j in range(7):
                u=i/6; v=j/6; top=Vector((-.27+.63*u,0,.80-.46*u)); bot=Vector((-.24+.58*u,0,.20+.12*u)); p=top.lerp(bot,v); p.y=-.10*math.sin(math.pi*v)*math.sin(math.pi*min(1,u*.9+.1)); g[i][j]=b.verts.new(p)
        for i in range(6):
            for j in range(6): b.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
        bmesh.ops.solidify(b,geom=b.faces[:],thickness=.004); Q.take(b,M,"sail",True)
    M=old
def relief(x,y,w,d,h,mat,seed=0,ridge=True,n=42,z=G,fn=None):
    """mountain or dune patch that fades to zero at its edges"""
    b=bmesh.new(); m=max(6,int(n*d/w)); g=[]
    for j in range(m+1):
        row=[]
        for i in range(n+1):
            u,v=i/n,j/m; p=Vector((u*w*3.2+seed*7.1,v*d*3.2,seed*1.7)); e=min(1,4.2*min(u,1-u))*min(1,3.6*min(v,1-v)+.02)
            f=(noise.ridged_multi_fractal(p,1,2.1,5,1,2)*.42 if ridge else .5+.5*math.sin(u*7+math.sin(v*4+seed)*1.2+seed)*(.6+.4*math.sin(v*5+seed)))
            if fn: f*=fn(u,v)
            row.append(b.verts.new(((u-.5)*w,(v-.5)*d,max(0,h*f*e))))
        g.append(row)
    for j in range(m):
        for i in range(n): b.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    Q.take(b,M@T((x,y,z-.004)),mat,not ridge)
def rocks(x,y,r,n,mat="rock",z=G):
    for i in range(n):
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=r*random.uniform(.35,.8)); 
        for v in b.verts: v.co*=random.uniform(.8,1.15)
        Q.take(b,M@T((x+random.uniform(-r,r),y+random.uniform(-r,r),z))@S((1,1,.7,1)),mat)
def lamp(x,y,h=.42): rod((x,y,0),(x,y,h),.009,"black",6); ball(x,y,h+.02,.026,"brass",sub=1)
def dallah(x,y,k,z=G,mat="brass"):
    global M; old=M; M=old@T((x,y,z))@S((k,k,k,1))
    lathe(0,0,smooth_prof([(.10,0),(.13,.02),(.15,.09),(.11,.18),(.065,.24),(.075,.29),(.085,.30)]),mat,20); lathe(0,0,smooth_prof([(.09,.30),(.07,.34),(.03,.38),(.022,.42),(0,.45)]),mat,16)
    rod((-.10,0,.12),(-.24,0,.29),.028,mat,8,.010); rod((.09,0,.24),(.19,0,.22),.013,mat); rod((.19,0,.22),(.17,0,.07),.013,mat); rod((.17,0,.07),(.12,0,.06),.013,mat); M=old
def burner(x,y,k,z=G):
    global M; old=M; M=old@T((x,y,z))@S((k,k,k,1))
    box(0,0,0,.24,.24,.05,"cream"); box(0,0,.05,.16,.16,.12,"white"); lathe(0,0,[(.09,.17),(.17,.27),(.19,.36),(.165,.36),(.13,.29),(0,.29)],"white",4,False,math.pi/4)
    for a in range(4): shape(*(.076*math.sin(a*math.pi/2),-.076*math.cos(a*math.pi/2),.10),[[(-.04,0),(0,.05),(.04,0),(0,-.05)]],.02,"red",a*math.pi/2)
    for i in range(5): a=i*1.256; ball(.05*math.cos(a),.05*math.sin(a),.31,.035,"orange",sub=1)
    M=old
def tent(x,y,w,d,h,mat="black",rot=0):
    global M; old=M; M=old@T((x,y,G))@R(rot,4,'Z'); b=bmesh.new(); n=8; g=[]
    for i in range(n+1):
        u=i/n*2-1; zc=h*(1-.28*(1-abs(u)**.8)) if False else h*(.84+.16*math.cos(u*math.pi*2)); g.append([b.verts.new((u*w/2,-d/2,h*.42)),b.verts.new((u*w/2,-d*.12,zc)),b.verts.new((u*w/2,d*.12,zc)),b.verts.new((u*w/2,d/2,.02))])
    for A,B in zip(g,g[1:]):
        for i in range(3): b.faces.new((A[i],B[i],B[i+1],A[i+1]))
    for s in (0,-1): v=g[s]; b.faces.new([v[1],v[2],v[3],b.verts.new((v[3].co.x,-d*.1,.02))])
    bmesh.ops.solidify(b,geom=b.faces[:],thickness=.012); Q.take(b,M,mat)
    for s in (-1,0,1): rod((s*w*.46,-d/2,0),(s*w*.46,-d/2,h*.43),.010,"wood"); 
    box(0,-.02,0,w*.86,d*.7,.012,"cloth"); M=old
def animal(x,y,k,rot,mat="white",horns=True):
    global M; old=M; M=old@T((x,y,G))@R(rot,4,'Z')@S((k,k,k,1)); ball(0,0,.26,.10,mat,(1.7,.85,.95)); rod((.13,0,.28),(.22,0,.42),.05,mat,8,.035); ball(.26,0,.43,.042,mat,(1.6,.8,.8))
    for a,b in ((.11,.05),(.11,-.05),(-.12,.05),(-.12,-.05)): rod((a,b,0),(a,b,.24),.016,"dark" if horns else mat)
    if horns: [rod((.22,s*.02,.45),(.10,s*.045,.74),.010,"black",6,.003) for s in (-1,1)]
    M=old

def avenues():    # Oman Avenues Mall, from photos: white colonnades, gold-domed towers, glass atrium, purple name
    ground("marble"); Z=G; W="purewhite"; box(0,.11,0,1.56,.20,.080,"asphalt"); [box(-.66+.22*i,.11,0,.10,.012,.083,"purewhite") for i in range(7)]
    box(0,.98,Z,1.50,.62,.42,W); box(0,.98,Z+.42,1.54,.66,.030,"white"); box(.44,1.16,Z,.64,.44,.62,W); box(.44,1.16,Z+.62,.67,.47,.022,"white"); box(-.44,1.296,Z,.20,.012,.30,"signpurple")
    for s in (-1,1):
        for i in range(5):
            x=s*(.315+.075*i); box(x+s*.037,.668,Z+.05,.052,.014,.31,"glass"); box(x+s*.037,.664,Z+.20,.056,.016,.012,W)
        [(rod((s*(.315+.075*i),.640,Z+.02),(s*(.315+.075*i),.640,Z+.38),.0125,"white",10),box(s*(.315+.075*i),.640,Z,.034,.034,.024,"white"),box(s*(.315+.075*i),.640,Z+.375,.034,.034,.014,"white")) for i in range(6)]
        box(s*.50,.645,Z+.386,.44,.07,.036,W)
        for x,h in ((.735,.50),(.225,.66)):
            box(s*x,.70,Z,.115,.20,h,W); box(s*x,.70,Z+h,.140,.225,.022,"white"); box(s*x,.70,Z+h*.70,.125,.21,.014,"white"); box(s*x,.70,Z+h+.022,.085,.085,.05,W); lathe(s*x,.70,[(.052,Z+h+.072)]+[(.050*math.cos(a),Z+h+.075+.056*math.sin(a)) for a in [math.pi/2*i/7 for i in range(7)]]+[(.006,Z+h+.131),(.005,Z+h+.16),(0,Z+h+.165)],"gold",20)
            shape(s*x,.598,0,[arch(0,.040,Z+h*.76,Z+h*.86,Z+h*.92)],.012,"glass"); box(s*x,.598,Z+.10,.030,.012,h*.42,"white")
    lathe(0,.74,[(.165,Z),(.165,Z+.44),(0,Z+.44)],"skyglass",28,False); [rod((.168*math.cos(a),.74+.168*math.sin(a),Z),(.168*math.cos(a),.74+.168*math.sin(a),Z+.44),.006,"purewhite",6) for a in [-math.pi/2+(i-4)*.33 for i in range(9)]]; [lathe(0,.74,[(.165,Z+z),(.173,Z+z),(.173,Z+z+.014),(.165,Z+z+.014)],W,28,False) for z in (.14,.28)]
    box(0,.555,Z,.12,.03,.115,"glass"); box(0,.545,Z+.115,.16,.07,.014,W); D=Z+.47
    box(0,1.0,Z+.42,.56,.50,.05,W); lathe(0,1.0,[(.255,D),(.255,D+.05),(.24,D+.05)],W,32,False); lathe(0,1.0,[(.24*math.cos(a),D+.05+.15*math.sin(a)) for a in [math.pi/2*i/9 for i in range(10)]],"skyglass",32)
    for k in range(8):
        q=k*math.pi/4; p=[(.244*math.cos(a)*math.cos(q),1.0+.244*math.cos(a)*math.sin(q),D+.05+.154*math.sin(a)) for a in [math.pi/2*i/6 for i in range(7)]]; [rod(u,v,.0055,W,5) for u,v in zip(p,p[1:])]
    lathe(0,1.0,[(.045,D+.195),(.045,D+.22),(.02,D+.235),(0,D+.25)],"gold",14)
    box(0,.545,Z+.44,1.16,.035,.125,W); box(0,.545,Z+.565,1.19,.05,.014,"white"); text(.045,.524,Z+.470,.096,"OMAN AVENUES MALL","signpurple",.010)
    shape(-.515,.524,0,[[((.040 if i%2==0 else .014)*math.cos(math.pi/2+i*math.pi/5),Z+.502+(.040 if i%2==0 else .014)*math.sin(math.pi/2+i*math.pi/5)) for i in range(10)]],.012,"signpurple")
    [box(x,.936,Z+.47,.15,.012,.10,m) for x,m in ((.50,"red"),(.67,"yellow"))]
    [box(s*.50,.42,G,.42,.07,.05,"hedge") for s in (-1,1)]; [palm(s*x,.30,.32) for s in (-1,1) for x in (.72,.40)]; [lamp(s*.16,.26,.30) for s in (-1,1)]
def mallofoman(): # from photos: wavy brown canopy, gold lattice around blue glass, rippling terracotta wings, hotel and arena behind
    ground("curb"); Z=G; box(0,.10,0,1.56,.16,.082,"teal"); [box(-.735+.105*i,.205,G,.105,.03,.022,["yellow","black"][i%2]) for i in range(15) if abs(i-7)>1]
    box(0,.98,Z,1.52,.66,.36,"terracotta"); box(0,.98,Z+.36,1.52,.64,.10,"solar"); box(0,.98,Z+.46,1.54,.66,.014,"curb"); [box(-.72+.09*i,.655,Z+.365,.006,.012,.09,"curb") for i in range(17)]; box(-.5,1.316,Z,.20,.012,.30,"sign")
    for s in (-1,1):
        for x,w,ph in ((.42,.085,0),(.545,.075,1.6),(.665,.085,3.0)):
            n=22; e=lambda z,k: .016*math.sin(z*30+ph+k); zs=[Z+.05+.31*i/n for i in range(n+1)]; shape(s*x,.648,0,[[(-w/2+e(z,0),z) for z in zs]+[(w/2+e(z,.5),z) for z in reversed(zs)]],.018,"peach")
        box(s*.56,.644,Z,.42,.02,.05,"rock2")
    B="mallbrown"; box(0,.86,Z,.70,.60,.60,B); f=.56; n=24; X=[-.43+.86*i/n for i in range(n+1)]; h=lambda x:.665+.050*(1+math.cos(math.pi*x/.43)); Y=[x for x in X if abs(x)<=.36]
    shape(0,.86,0,[[(-.35,.60),(.35,.60)]+[(x*.35/.36,h(x)+.01) for x in reversed(Y)]],.60,B); shape(0,.85,0,[[(x,h(x)) for x in X]+[(x,h(x)+.045) for x in reversed(X)]],.70,B)
    g0,g1=.225,Z+.41; shape(0,f-.004,0,[[(-.285,Z),(.285,Z),(.285,g1+.055),(-.285,g1+.055)],[(-g0,Z-.01),(g0,Z-.01),(g0,g1),(-g0,g1)]],.024,"brass")
    for s in (-1,1): [shape(s*.255,f-.018,Z+.035+.046*k,[[(-.018,0),(0,.019),(.018,0),(0,-.019)]],.006,B) for k in range(9)]
    [shape(-.207+.046*k,f-.018,g1+.028,[[(-.018,0),(0,.019),(.018,0),(0,-.019)]],.006,B) for k in range(10)]
    box(0,f-.004,Z,.45,.016,.41,"skyglass"); [box(-.15+.075*i,f-.012,Z+.13,.005,.010,.28,"sign") for i in range(5)]; box(0,f-.012,Z+.27,.45,.010,.006,"sign")
    box(0,f-.012,Z,.40,.03,.125,"dark"); [box(x,f-.03,Z+.012,.085,.008,.10,"glass") for x in (-.05,.05)]; [box(s*.155,f-.03,Z+.012,.055,.008,.10,"black") for s in (-1,1)]; [box(-.05+.05*i,f-.034,Z+.012,.005,.006,.10,"steel") for i in range(3)]
    text(0,f-.014,.554,.086,"Mall of Oman","sign",.014); [shape(0,f-.012,0,[[(q*math.cos(a),.640+q*math.sin(a)*1.05) for a in [math.pi*i/14 for i in range(15)]]+[((q-.011)*math.cos(a),.640+(q-.011)*math.sin(a)*1.05) for a in [math.pi*i/14 for i in range(14,-1,-1)]]],.016,"red") for q in (.052,.034,.016)]
    [rod((-.33+.11*i,.36,G),(-.33+.11*i,.36,G+.075),.010,"steel",8) for i in range(7)]
    lathe(-.46,1.16,smooth_prof([(.23,Z),(.25,.30),(.255,.56),(.24,.68),(.20,.72),(0,.72)]),"slab",36); lathe(-.46,1.16,[(.20,.722),(.19,.732),(0,.732)],"steel",36,False)
    box(.45,1.24,Z,.62,.24,.80,"purewhite"); [(box(.45,1.118,Z+.50+.075*k,.58,.012,.045,"glass"),box(.45,1.110,Z+.488+.075*k,.60,.03,.012,"purewhite")) for k in range(4)]; box(.45,1.24,Z+.80,.64,.26,.02,"curb"); box(.40,1.22,Z+.815,.40,.07,.010,"skyglass")
    [palm(s*.72,.40,.40) for s in (-1,1)]; [box(s*.55,.50,G,.36,.09,.035,"hedge") for s in (-1,1)]
def text(x,y,z,size,t,mat,d=.012,bevel=0):
    """raised lettering facing the road, centred on x, standing on z"""
    cu=bpy.data.curves.new("t","FONT"); cu.body=t; cu.size=size; cu.align_x="CENTER"; cu.extrude=d/2; cu.resolution_u=8 if bevel else 1; cu.bevel_depth=bevel; cu.bevel_resolution=2; cu.offset=.03 if bevel else 0
    ob=bpy.data.objects.new("t",cu); scene.collection.objects.link(ob); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    b=bmesh.new(); b.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); Q.take(b,M@T((x,y,z))@R(math.pi/2,4,'X'),mat)
def bus(x,y,z=G):
    box(x,y,z+.012,.34,.12,.10,"yellow"); box(x,y,z+.11,.32,.11,.012,"white"); [box(x-.12+.06*i,y-.062,z+.055,.045,.006,.035,"glass") for i in range(5)]; [rod((x+a,y-.065,z+.024),(x+a,y+.065,z+.024),.022,"black",10) for a in (-.11,.11)]
def disc(x,y,z,r,mat,d=.014): Q.lathe([(r,0),(r,d),(0,d)],20,mat,M@T((x,y,z))@R(math.pi/2,4,'X'),False)
def seeb():       # from the photo: cream four-storey block, ochre centre bay, maroon signs, walled gate
    ground("sandpath"); box(0,.13,0,1.56,.26,.08,"road"); box(0,1.00,G,1.50,.44,.80,"butter"); box(-.14,.97,G,.42,.50,.85,"ochre"); box(-.14,1.222,G,.20,.012,.30,"sign"); f=.78; c=.72
    for x,w in ((-.555,.41),(.41,.68)): (box(x,.99,G+.785,w,.47,.018,"maroon"),box(x,.99,G+.80,w-.03,.44,.012,"butter"))
    for x in (-.71,.70): [box(x,f-.004,z,.10,.012,.012,"maroon") for z in (.36,.56,.74)]
    for r in range(4):
        for x0,x1,n in ((-.75,-.37,4),(.09,.75,6)): openings(x0,x1,f,.13+.19*r,.10,n,"glass",.52,frame="purewhite")
    openings(-.31,.03,c,.70,.09,3,"glass",.42,frame="purewhite"); openings(-.31,.03,c,.42,.22,3,"glass",.36,frame="purewhite")
    box(-.14,c-.01,.825,.415,.03,.062,"maroon"); text(-.14,c-.028,.842,.034,"INDIAN SCHOOL AL SEEB","sign",.006); box(-.14,c-.03,.300,.80,.06,.095,"maroon"); text(-.14,c-.063,.325,.064,"INDIAN SCHOOL AL SEEB","sign",.008)
    box(-.37,.40,G,.76,.05,.17,"butter"); box(-.37,.40,G+.17,.76,.06,.012,"maroon"); box(.69,.40,G,.15,.05,.24,"butter"); box(.69,.40,G+.24,.15,.06,.012,"maroon")
    for x in (.03,.43,.59): box(x,.39,G,.055,.08,.26,"ochre"); box(x,.39,G+.26,.075,.10,.018,"maroon")
    box(.51,.41,G,.11,.02,.21,"purewhite"); box(.075,.50,G,.02,.18,.21,"purewhite"); [ball(.60+a,.58+b,z,r,"leaf",(1,1,.85),1) for a,b,z,r in ((0,0,.34,.13),(.09,.03,.27,.10),(-.09,.02,.27,.09))]; rod((.60,.58,G),(.60,.58,.28),.018,"wood")
    [rod((.03-.24*i,.30,G),(.03-.24*i,.30,G+.10),.009,["red","purewhite"][i%2],6) for i in range(4)]; bus(-.36,.14)
def wadikabir():  # from the photo: white wings with tricolour drapes around a sandstone arch
    ground("grass"); Z=G; box(-.04,.52,0,.86,.40,.09,"stone2"); px=-.05; box(0,1.382,Z,.20,.012,.30,"sign")
    box(-.59,.94,Z,.36,.86,.98,"purewhite"); box(.54,.98,Z,.44,.76,.92,"purewhite"); box(0,1.16,Z,.80,.44,.90,"purewhite")
    for x,y,w,d,z in ((-.59,.94,.36,.86,.98),(.54,.98,.44,.76,.92)): box(x,y,Z+z,w+.02,d+.02,.018,"white")
    box(px,.84,Z,.72,.20,.66,"purewhite"); shape(px,.64,0,[[(-.36,Z),(.36,Z),(.36,.70),(-.36,.70)],arch(0,.32,Z+.004,.32,.485),arch(-.265,.10,Z+.03,.32,.40,4),arch(.265,.10,Z+.03,.32,.40,4)],.18,"sandstone")
    shape(px,.548,0,[arch(0,.38,Z,.32,.525),arch(0,.32,Z-.002,.32,.485)],.02,"stone2"); [shape(px+s*.265,.68,0,[arch(0,.10,Z+.03,.32,.40,4)],.02,"stone2") for s in (-1,1)]; [box(px+s*.265,.668,z,.08,.008,.008,"sandstone") for s in (-1,1) for z in (.16,.21,.26,.31,.35)]
    box(px,.745,Z,.11,.02,.19,"mosaic"); [box(px+s*.105,.745,Z+.03,.06,.02,.16,"glass") for s in (-1,1)]; [box(px+s*.07,.745,.31,.09,.02,.09,"glass") for s in (-1,1)]
    text(px,.544,.622,.078,"INDIAN SCHOOL","sign",.022); text(px,.544,.545,.074,"AL WADI AL KABIR","sign",.022)
    box(px,.66,.70,.76,.28,.038,"maroon"); box(px,.78,.738,.72,.32,.17,"purewhite"); openings(px-.34,px+.34,.62,.762,.11,10,"stone2",.42,frame="cream"); box(px,.78,.908,.75,.35,.018,"cream")
    for x,y in ((-.745,.507),(.345,.597),(.725,.597)): [box(x,y,z,.045,.012,.10,"glass") for z in (.14,.34,.54,.74)]
    for x0,y,top,cs in ((-.665,.500,1.045,("flag","white","saffron")),(.42,.590,.985,("saffron","white","flag"))):
        for i,m in enumerate(cs): box(x0+.095*i,y,.12,.075,.014,top-.12,m); box(x0+.095*i,y+.03,top,.075,.07,.012,m)
    [box(px,.50-.04*i,.0,.42,.08,.115-.012*i,"stone2") for i in range(3)]
    for i in range(9): x=-.70+.175*i; lathe(x,.36,[(.022,G),(.034,G+.05),(.028,G+.05),(0,G+.04)],"track" if i%2 else "blue",8); ball(x,.36,G+.085,.042,"leaf",(1,1,1.1),1)
    bus(.30,.15)
def ismuscat():   # from the photo: white blocks, mosaic strips, round crest, long window band, running track
    ground("pitch"); box(0,.42,0,1.56,.20,.082,"track"); [box(0,.35+.045*i,0,1.56,.006,.084,"purewhite") for i in range(4)]; box(0,.31,0,1.56,.010,.080,"purewhite"); [box(s*.36,.15,0,.010,.31,.080,"purewhite") for s in (-1,1)]
    box(0,.98,0,1.56,.88,.10,"curb"); Z=.10; W="purewhite"
    for s in (-1,1):
        box(s*.545,1.06,Z,.45,.66,.78,W); box(s*.545,1.06,Z+.78,.46,.67,.014,"white"); y=.73
        shape(s*.40,y,0,[arch(0,.105,Z+.06,Z+.66,Z+.74),arch(0,.082,Z+.075,Z+.655,Z+.722)],.03,"white"); shape(s*.40,y,0,[arch(0,.082,Z+.07,Z+.655,Z+.722)],.016,"mosaic")
        for k in range(8): shape(s*.40,y-.009,Z+.115+.075*k,[[(-.030,0),(0,.034),(.030,0),(0,-.034)],[(-.014,0),(0,.016),(.014,0),(0,-.016)]],.006,["teal","brass"][k%2])
        for x in (-.042,.042):
            q=s*.60+x; shape(q,y,0,[arch(0,.052,Z+.54,Z+.625,Z+.67,4)],.014,"dark"); [(box(q,y-.002,Z+z,.052,.012,.095,"dark"),box(q,y-.002,Z+z+.10,.058,.018,.055,"curb")) for z in (.10,.32)]
    box(0,1.10,Z,.66,.56,.60,W); box(0,1.382,Z,.20,.012,.30,"signblue"); shape(0,1.10,0,[[(-.33,Z+.60),(.33,Z+.60)]+[(.33*math.cos(a),Z+.60+.075*math.sin(a)) for a in [math.pi*i/14 for i in range(1,14)]]],.56,W)
    box(0,.80,Z+.26,.64,.10,.045,W); box(0,.80,Z+.42,.64,.10,.03,W); [box(s*.305,.80,Z+.26,.03,.10,.18,W) for s in (-1,1)]; box(0,.815,Z+.305,.58,.02,.115,"dark"); [box(-.24+.08*i,.803,Z+.305,.008,.01,.115,"bronze") for i in range(7)]; box(0,.73,Z+.235,.50,.18,.028,W)
    box(0,.815,Z,.34,.02,.20,"glass"); [box(-.17+.068*i,.803,Z,.009,.012,.20,"bronze") for i in range(6)]; [box(s*x,.815,Z+.06,.05,.02,.10,"dark") for s in (-1,1) for x in (.215,.28)]; [box(0,.76-.04*i,0,.42,.05,Z+.04-.013*i,"stone2") for i in range(3)]
    disc(0,.815,Z+.545,.070,"teal"); disc(0,.800,Z+.545,.052,W,.006); disc(0,.793,Z+.562,.020,"teal",.006); disc(0,.793,Z+.526,.022,"teal",.006); disc(0,.786,Z+.562,.010,W,.005); disc(0,.786,Z+.526,.012,W,.005)
    box(0,.585,0,1.54,.04,.21,W); box(0,.56,.13,1.54,.012,.010,"curb"); text(0,.562,.148,.062,"INDIAN SCHOOL MUSCAT","signblue",.008); bus(-.52,.13)
def falaj():
    ground("grass"); relief(0,1.24,1.5,.40,.7,"rock",37); box(0,.62,0,.34,1.24,.13,"stone2"); box(0,.62,.02,.20,1.26,.115,"sea"); box(0,.52,0,1.5,.26,.12,"stone2"); box(0,.52,.02,1.52,.13,.106,"sea"); 
    for i in range(4): shape(-.57+.38*i if i<2 else -.57+.38*i,1.02,0,[[(-.19,.13),(.19,.13),(.19,.42),(-.19,.42)],arch(0,.24,.135,.26,.36)],.10,"mud2")
    box(0,1.02,.42,1.52,.14,.03,"stone2"); box(0,1.02,.43,1.53,.06,.025,"sea"); [palm(x,y,.75) for x,y in ((-.55,.22),(-.30,.80),(.55,.24),(.34,.80),(-.68,.74),(.68,.78))]; [box(s*.5,.24,.07,.4,.22,.03,"leaf") for s in (-1,1)]
def solar():
    global M; ground("sand"); old=M
    for r in range(3):
        for c in range(4):
            M=old@T((-.57+.38*c,.34+.36*r,G+.13))@R(.55,4,'X'); box(0,0,0,.33,.24,.012,"steel"); [box(-.107+.107*a,-.055+.11*b,.010,.098,.10,.006,"solar") for a in range(3) for b in (0,1)]; M=old; rod((-.57+.38*c,.36+.36*r,G),(-.57+.38*c,.35+.36*r,G+.13),.012,"steel",6)
    M=old; house(.56,1.30,.28,.18,.2,"white",1,1,"teal"); rod((-.60,1.32,G),(-.60,1.32,.96),.018,"white",8,.010); [rod((-.60,1.29,.96),(-.60+.26*math.sin(a),1.29,.96+.26*math.cos(a)),.014,"white",5,.004) for a in (.3,2.4,4.5)]; ball(-.60,1.29,.96,.025,"white",sub=1)
def chance():
    ground("marble"); lathe(0,.74,[(.60,G),(.60,.12),(.54,.12),(.54,.16),(.46,.16),(.46,.20),(0,.20)],"stone2",8,False,math.pi/8); lathe(0,.74,[(.40,.20),(.38,.25),(0,.25)],"maroon",32)
    text(0,.74,.27,1.25,"?","gold",.15,.022); [(rod((a,b,G),(a,b,.40),.016,"brass",8),ball(a,b,.43,.05,"orange",(1,1,1.3),1)) for a in (-.62,.62) for b in (.20,1.26)]
def chest():      # a brass-studded Omani mandoos on a majlis carpet
    ground("cloth"); box(0,.72,.07,1.36,1.16,.02,"red"); box(0,.72,.075,1.2,1.0,.02,"sail"); box(0,.72,.08,1.12,.92,.02,"cloth"); w,d,h,z,y=.92,.50,.40,.17,.72; f=y-d/2
    [box(a*.40,y+b*.19,.10,.10,.10,.07,"wood") for a in (-1,1) for b in (-1,1)]; box(0,y,z,w,d,h,"wood2",0,.012); box(0,y,z+h-.002,w-.08,d-.08,.008,"dark")
    for x in (-.44,-.15,.15,.44): box(x,f-.004,z,.045,.02,h,"brass")
    for k in (.0,h-.035): box(0,f-.004,z+k,w+.01,.022,.035,"brass"); [box(s*w/2,y,z+k,.02,d+.01,.035,"brass") for s in (-1,1)]
    [ball(x0+dx,f-.004,z+.09+.055*j,.013,"brass",sub=1) for x0 in (-.295,0,.295) for dx in (-.08,-.04,0,.04,.08) for j in range(5) if (abs(dx)<.06 or j in (0,4)) and not (x0==0 and j in (3,4))]
    disc(0,f-.01,z+h-.07,.055,"gold",.02); box(0,f-.034,z+h-.095,.014,.008,.04,"black"); [rod((s*.475,y-.08,z+.24),(s*.475,y+.08,z+.24),.014,"brass") for s in (-1,1)]
    for i in range(46): a=random.uniform(-.38,.38); b=random.uniform(-.17,.17); lathe(a,y+b,[(.045,k:=z+h+.012+.075*(1-abs(a)/.42)*(1-abs(b)/.24)*random.random()),(.045,k+.012),(0,k+.012)],"gold",12,False)
    X=M@T((0,y+d/2,z+h))@R(-1.15,4,'X'); Q.box((0,-d/2,0),(w,d,.07),"wood2",X,.012); [Q.box((x,-d/2,-.006),(.045,d+.01,.082),"brass",X) for x in (-.44,-.15,.15,.44)]; [Q.box((0,-k,-.004),(w+.01,.035,.078),"brass",X) for k in (.02,d-.02)]
    for s in (-1,1): box(s*.64,.80,.09,.14,.80,.09,"teal",0,.02); [box(s*.655,.50+.21*i,.17,.05,.15,.12,["brass","sail"][i%2],0,.015) for i in range(4)]
    dallah(-.50,.24,.75,.10); [lathe(-.28+.09*i,.22,[(.018,.10),(.030,.14),(.024,.14),(0,.115)],"white",10) for i in range(3)]
def fee():
    ground("marble"); box(0,.86,0,1.30,.90,.12,"stone2"); box(0,.94,.12,1.16,.66,.40,"white"); [rod((-.50+.2*i,.52,.12),(-.50+.2*i,.52,.48),.03,"stone2",12,.026) for i in range(6)]; box(0,.60,.48,1.24,.34,.05,"stone2"); box(0,.94,.52,1.20,.70,.04,"teal"); openings(-.5,.5,.609,.18,.22,5,"glass",.4); lathe(0,.94,smooth_prof([(.20,.56),(.22,.64),(.17,.76),(.05,.84),(0,.88)]),"teal",24); lathe(0,.94,[(.012,.86),(.024,.90),(0,.96)],"gold",8); [lathe(x,.20,[(.085,G+.028*k),(.085,G+.028*k+.022),(0,G+.028*k+.022)],"gold",18) for x,n in ((-.5,5),(-.28,3),(.3,4),(.52,7)) for k in range(n)]
def luxury():     # a diamond ring on a cushion
    ground("marble"); lathe(0,.74,[(.60,G),(.60,.12),(.54,.12),(.54,.16),(.46,.16),(.46,.20),(0,.20)],"stone2",8,False,math.pi/8); lathe(0,.74,smooth_prof([(.36,.20),(.42,.25),(.36,.30),(0,.31)]),"blue",28)
    Q.lathe([(.27+.045*math.cos(a*math.tau/12),.045*math.sin(a*math.tau/12)) for a in range(13)],40,"gold",M@T((0,.74,.58))@R(math.pi/2,4,'X')); lathe(0,.74,[(.04,.86),(.10,.95),(.08,.95),(0,.90)],"gold",8,False)
    lathe(0,.74,[(0,.87),(.19,1.05),(.12,1.13),(0,1.13)],"gem",8,False); [(rod((a,b,G),(a,b,.34),.022,"brass",8),ball(a,b,.38,.05,"gem",(1,1,1.2),1)) for a in (-.62,.62) for b in (.20,1.26)]
# corners use a frame centred on the corner; the inner block is x<-.05, y>.05
def cgate():
    global M
    box(-.78,.78,0,1.42,1.42,.075,"marble"); lathe(-.78,.78,[(.52,G),(.52,.16),(.46,.16),(.46,.12),(0,.12)],"stone2",8,False,math.pi/8); lathe(-.78,.78,[(.45,.11),(.45,.135),(0,.135)],"sea",8,False,math.pi/8); lathe(-.78,.78,smooth_prof([(.10,.12),(.06,.24),(.07,.34),(.24,.40),(.22,.42),(.05,.42),(.04,.54),(.12,.58),(.03,.60),(0,.68)]),"stone2",20); [palm(x,y,.7) for x,y in ((-1.36,1.36),(-.2,1.36),(-1.36,.2))]
    for y in (-.72,.24): keep(-.95,y,.44,.30,1.02,"white",0,z=0); [shape(-.95,y-s*.150,0,[arch(0,.14,.30,.56,.70)],.02,"teal") for s in (1,)]
    Q.shape([[(-.40,.0),(.40,0),(.40,1.02),(-.40,1.02)],arch(0,.60,-.01,.58,.84,8)],.36,"white",M@T((-.95,-.24,0))@R(math.pi/2,4,'Z')); [Q.shape([arch(0,.68,.0,.60,.90,8),arch(0,.60,-.01,.58,.84,8)],.02,"gold",M@T((-.95+s*.19,-.24,0))@R(math.pi/2,4,'Z')) for s in (-1,1)]; crenel(-.95,-.24,.32,.80,1.02,"white",.06)
    box(-.95,-.24,1.05,.07,.66,.30,"sign"); [box(-.95+s*.032,-.24,1.075,.03,.61,.25,"maroon") for s in (-1,1)]
    old=M
    for s in (-1,1): M=old@T((-.95+s*.05,-.24,0))@R(s*math.pi/2,4,'Z'); text(0,0,1.115,.24,"GO","sign",.012)
    M=old
def cfort():
    box(-.78,.78,0,1.42,1.42,.075,"sandpath"); keep(-1.02,1.14,.90,.62,.50,"mud",3); tower(-1.36,.46,.13,.62,"mud",wins=3); tower(-.30,1.36,.13,.62,"mud",wins=3); tower(-1.36,1.36,.17,.86,"mud")
    box(-1.38,.92,G,.10,.80,.34,"mud"); box(-.86,.20,G,.94,.07,.20,"mud"); box(-.18,.78,G,.07,1.1,.20,"mud"); [rod((-1.24+.09*i,.80,G),(-1.24+.09*i,.80,.40),.010,"black",6) for i in range(8)]; rod((-1.28,.80,.40),(-.56,.80,.40),.012,"black",6); rod((-1.28,.80,.24),(-.56,.80,.24),.009,"black",6)
def car(x,y,mat):
    box(x,y,G+.03,.21,.42,.085,mat,0,.02); box(x,y+.02,G+.11,.18,.22,.075,"glass",0,.02); box(x,y+.02,G+.175,.165,.17,.014,mat); [rod((x-.115,y+b,G+.035),(x+.115,y+b,G+.035),.038,"black",10) for b in (-.13,.13)]; [box(x+a,y-.212,G+.07,.04,.008,.025,"yellow") for a in (-.065,.065)]
def crest():      # free parking beside a small oasis
    global M
    box(-.78,.78,0,1.42,1.42,.075,"grass"); box(-.78,.38,0,1.38,.60,.080,"asphalt"); [box(-1.42+.32*i,.42,0,.016,.46,.083,"purewhite") for i in range(5)]; [car(x,.42,m) for x,m in ((-1.26,"red"),(-.62,"purewhite"),(-.30,"teal"))]
    rod((-.08,.76,G),(-.08,.76,.70),.014,"steel",8); box(-.08,.745,.50,.26,.02,.28,"sign"); box(-.08,.732,.515,.23,.012,.25,"blue"); text(-.08,.722,.555,.24,"P","sign",.01)
    lathe(-.88,1.08,[(.32,G),(.32,.10),(.28,.10),(0,.095)],"sandpath",24); lathe(-.88,1.08,[(.26,.095),(.26,.112),(0,.112)],"sea",24); rocks(-.60,1.20,.09,4,"rock2"); [palm(x,y,k) for x,y,k in ((-1.36,1.36,.9),(-1.06,1.38,.75),(-1.38,.86,.7),(-.62,.86,.55))]
    old=M; M=old@T((-.36,1.22,0)); tent(0,0,.46,.32,.30,"sail"); dallah(-.14,-.24,.45); M=old
def ccheck():
    box(-.78,.78,0,1.42,1.42,.075,"curb"); house(-.86,.96,.66,.50,.34,"white",3,1,"blue"); box(-.86,.96,.45,.78,.62,.03,"blue"); rod((-1.2,.90,.4),(-1.2,.90,.95),.012,"steel",6); box(-1.11,.90,.82,.18,.008,.11,"red")
    box(-.42,.26,.0,.12,.12,.34,"yellow"); [box(-.42,.10-.13*i,.28,.045,.13,.045,["red","white"][i%2]) for i in range(6)]; [Q.lathe([(.05,0),(.045,.012),(.012,.12),(0,.12)],10,"orange",M@T((x,y,G))) for x,y in ((-1.2,.24),(-1.0,.24),(-.8,.24),(-.6,.24))]; box(-.32,1.2,.075,.26,.50,.10,"white"); box(-.32,1.2,.175,.22,.28,.08,"glass"); box(-.32,1.2,.255,.18,.10,.03,"blue"); [rod((-.46,1.2+a,.10),(-.18,1.2+a,.10),.045,"black",10) for a in (-.16,.16)]; palm(-1.36,1.36,.7)
# ---------- helpers for the forts, mosques and hills seen in the photos ----------
def wall(x0,y0,x1,y1,h,mat,t=.055,z=G,k=.034):
    """curtain wall with a walkway and merlons"""
    L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); cx,cy=(x0+x1)/2,(y0+y1)/2; box(cx,cy,z,L,t,h,mat,a); n=max(2,round(L/(k*1.7)))
    for i in range(n): s=(i+.5)/n-.5; box(cx+s*L*math.cos(a),cy+s*L*math.sin(a),z+h-.003,k,t*.5,k*1.1,mat,a)
def court(x,y,w,d,h,mat,z=G,t=.055,floor="sandpath"):
    """four walls round an open yard"""
    a,b=w/2,d/2; box(x,y,z,w,d,.012,floor); [wall(x+p*a,y+q*b,x+r*a,y+s*b,h,mat,t,z) for p,q,r,s in ((-1,-1,1,-1),(-1,1,1,1),(-1,-1,-1,1),(1,-1,1,1))]
def slits(x,y,w,z,n,s=.022,mat="dark"):
    """small square fort windows in a row on a front face"""
    [box(x-w/2+w*(i+.5)/n,y,z,s,.016,s*1.5,mat) for i in range(n)]
def gatehouse(x,y,w,d,h,a,mat,z=G):
    """a square gate with a deep pointed arch and a wooden door"""
    keep(x,y,w,d,h,mat,0,z=z); f=y-d/2; shape(x,f,0,[arch(0,a*1.35,z,z+a*1.15,z+a*1.75)],.02,mat); shape(x,f-.006,0,[arch(0,a,z,z+a*1.05,z+a*1.5)],.02,"dark"); shape(x,f-.012,0,[arch(0,a*.72,z,z+a*.7,z+a*1.0)],.02,"wood2"); slits(x,f+.004,w*.7,z+h*.80,3)
def flag(x,y,z,h=.30,k=1):
    rod((x,y,z),(x,y,z+h),.006,"steel",6); t=z+h-.105*k; box(x+.018*k,y,t,.030*k,.006,.10*k,"red"); [box(x+.095*k,y,t+.0333*k*i,.125*k,.006,.0333*k,m) for i,m in enumerate(("flag","red","purewhite"))]
def dome(x,y,z,r,mat,k=1,n=24):
    lathe(x,y,[(r*.93,z),(r,z+.22*r*k),(r*.98,z+.45*r*k),(r*.80,z+.80*r*k),(r*.48,z+1.05*r*k),(r*.14,z+1.22*r*k),(0,z+1.26*r*k)],mat,n); rod((x,y,z+1.2*r*k),(x,y,z+1.62*r*k),r*.05,"gold",6,r*.01)
def minaret(x,y,z,r,h,mat,cap,band=None):
    box(x,y,z,r*2.5,r*2.5,h*.20,mat); lathe(x,y,[(r,z+h*.20),(r*.90,z+h*.62),(r*1.35,z+h*.645),(r*1.35,z+h*.675),(r*.70,z+h*.675),(r*.66,z+h*.82),(r*.98,z+h*.84),(r*.98,z+h*.86),(0,z+h*.86)],band or mat,14); lathe(x,y,[(r*1.37,z+h*.672),(r*1.37,z+h*.70),(r*1.28,z+h*.70)],mat,14,False); dome(x,y,z+h*.86,r*.62,cap,1.1,14)
def mesa(x,y,w,d,h,mat,seed=0,flat=.45,n=26,z=G,rough=.22):
    """a rocky hill with a flat top to stand a castle on"""
    b=bmesh.new(); m=max(8,int(n*d/w)); g=[]
    for j in range(m+1):
        row=[]
        for i in range(n+1):
            u,v=i/n,j/m; p=Vector((u*w*6+seed*3.3,v*d*6,seed)); q=math.hypot(max(0,abs(u-.5)*2-flat)/(1-flat),max(0,abs(v-.5)*2-flat)/(1-flat)); q=max(0,min(1,1-q+(noise.noise(p)*.35 if q>0 else 0))); s=q*q*(3-2*q); e=min(1,8*min(u,1-u,v,1-v))
            row.append(b.verts.new(((u-.5)*w,(v-.5)*d,h*s*e+h*rough*noise.ridged_multi_fractal(p*1.4,1,2.1,4,1,2)*.5*s*(1-s)*2.5)))
        g.append(row)
    for j in range(m):
        for i in range(n): b.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    Q.take(b,M@T((x,y,z-.004)),mat)
def steps(x,y0,y1,z0,z1,w,mat,n=8): [box(x,y0+(y1-y0)*(i+.5)/n,z0-.02,w,abs(y1-y0)/n+.004,(z1-z0)*(i+1)/n+.02,mat) for i in range(n)]
def bush(x,y,r,mat="leaf",z=G): ball(x,y,z+r*.55,r,mat,(1,1,.75),1); ball(x+r*.7,y+r*.2,z+r*.4,r*.65,mat,(1,1,.8),1)
def town(x,y,w,d,h,f=2,mat="white",trim=None,z=G):
    """an ordinary Omani house: flat roof, parapet, stair head, water tank, plain windows"""
    box(x,y,z,w,d,h,mat); [box(x+a*(w/2-.008),y,z+h,.016,d,.025,trim or mat) for a in (-1,1)]; [box(x,y+a*(d/2-.008),z+h,w,.016,.025,trim or mat) for a in (-1,1)]; box(x+w*.22,y+d*.2,z+h,w*.3,d*.35,.06,mat); lathe(x-w*.25,y+d*.2,[(.022,z+h+.012),(.022,z+h+.045),(0,z+h+.05)],"purewhite",8)
    fh=h/f; n=max(2,round(w/.085))
    for q in range(f): [box(x-w/2+w*(i+.5)/n,y-d/2,z+fh*(q+.32),.034,.012,fh*.42,"glass") for i in range(n)]

# ---------- one function per space, each built from photos of the real place ----------
def khasab():     # tan castle round a yard, one great round tower standing alone inside, old boats, bare Musandam peaks
    ground("sandpath"); relief(0,1.18,1.56,.52,.95,"greyrock",1); court(0,.74,1.16,.72,.20,"fort"); lathe(.06,.78,[(.17,G),(.17,G+.05),(.150,G+.05),(.135,G+.40),(.145,G+.41),(.145,G+.45),(.12,G+.45),(.12,G+.42),(0,G+.42)],"fort",24)
    [box(.06+.132*math.cos(i*math.tau/12),.78+.132*math.sin(i*math.tau/12),G+.445,.03,.045,.05,"fort",i*math.tau/12) for i in range(12)]; [slits(.06,.642,.16,G+z,2) for z in (.18,.30)]
    gatehouse(-.16,.37,.26,.15,.34,.10,"fort"); tower(-.58,.38,.11,.36,"fort",.84,wins=2); tower(.58,1.08,.10,.34,"fort",.84,wins=0); keep(.56,.40,.24,.22,.40,"fort",0); slits(.56,.288,.20,G+.26,3); keep(-.54,1.02,.26,.24,.36,"fort",0); flag(.56,.42,G+.42)
    dhow(-.28,.70,.36,.5,G+.02,False); dhow(.42,.17,.46,-.12,G+.03,False); [palm(x,y,k) for x,y,k in ((-.68,.18,.62),(-.44,.16,.5),(.70,.62,.6),(.36,.96,.42))]
def bukha():      # salmon walls by the sea, a tall round tower that narrows sharply, white mosque behind
    ground("sandpath"); box(0,.09,0,1.56,.18,.078,"sea"); box(0,.21,0,1.56,.07,.086,"rock2"); relief(0,1.22,1.56,.44,.88,"greyrock",5); court(.10,.74,1.02,.60,.24,"peachfort")
    lathe(-.42,.52,[(.20,G),(.185,G+.06),(.118,G+.52),(.140,G+.545),(.140,G+.60),(.112,G+.60),(.112,G+.57),(0,G+.57)],"peachfort",28); [box(-.42+.126*math.cos(i*math.tau/11),.52+.126*math.sin(i*math.tau/11),G+.595,.032,.05,.055,"peachfort",i*math.tau/11) for i in range(11)]; slits(-.42,.375,.10,G+.36,2); slits(-.42,.352,.05,G+.20,1)
    keep(.46,.56,.34,.30,.44,"peachfort",0); slits(.46,.412,.28,G+.30,4); slits(.46,.408,.28,G+.16,3); keep(.46,.98,.26,.22,.36,"peachfort",0); keep(-.28,.98,.24,.20,.30,"peachfort",0); gatehouse(.06,.44,.22,.10,.30,.09,"peachfort"); flag(.46,.60,G+.46); minaret(-.66,1.12,G,.030,.60,"white","white"); [bush(x,y,r) for x,y,r in ((-.12,.32,.07),(.70,.32,.08),(-.68,.32,.05))]; palm(.68,.86,.5)
def duqm():       # the container berth: blue ship-to-shore cranes, stacked boxes, a ship alongside
    ground("sea"); box(0,.95,0,1.56,.95,.13,"curb"); B="craneblue"; [box(0,y,.13,1.56,.012,.006,"steel") for y in (.60,.94)]
    for x in (-.44,.28):
        for a in (-.13,.13):
            for y in (.60,.94): rod((x+a,y,.13),(x+a*.8,y,.86),.016,B,6); box(x+a,y,.13,.07,.05,.035,B)
            rod((x+a*.9,.60,.42),(x+a*.9,.94,.42),.012,B,6); rod((x+a*.9,.60,.42),(x+a*.8,.94,.84),.009,B,6)
        [rod((x-.12,y,.42),(x+.12,y,.42),.012,B,6) for y in (.60,.94)]; box(x,.78,.86,.30,.38,.045,B); [box(x+a,.52,.90,.022,1.06,.045,B) for a in (-.045,.045)]; [box(x,.04+.13*i,.90,.10,.014,.02,B) for i in range(9)]; [rod((x+a,.78,.9),(x,.80,1.20),.012,B,6) for a in (-.10,.10)]; rod((x,.80,1.20),(x,.06,.95),.006,"steel",5); rod((x,.80,1.20),(x,.36,.95),.006,"steel",5); rod((x,.80,1.20),(x,1.04,.95),.006,"steel",5); box(x,.92,.90,.13,.16,.10,"purewhite"); box(x,.24,.62,.12,.06,.05,"yellow"); [rod((x+a,.24,.67),(x+a,.24,.90),.004,"steel",4) for a in (-.04,.04)]
    cs=["blue","orange","maroon","red","steel","teal"]; [box(-.62+.21*i,y,.13+.082*k,.195,.085,.078,cs[(i*2+k+j)%6]) for j,y in enumerate((1.16,1.27)) for i in range(7) for k in range(1+(i*5+j)%3)]
    b=[(-.66,0),(.62,0),(.75,.17),(-.70,.17)]; shape(0,.24,.03,[b],.24,"hull"); box(0,.24,.19,1.34,.25,.012,"maroon"); box(-.56,.24,.2,.15,.20,.22,"purewhite"); box(-.56,.139,.36,.13,.006,.03,"glass"); box(-.60,.24,.42,.05,.07,.09,"orange"); [box(-.36+.2*i,.24,.2,.19,.2,.08+.08*(i%3),cs[(i*3)%6]) for i in range(5)]
def bidiyah():    # orange dunes, a black goat-hair tent with white stripes, a row of white camp domes
    ground("dune"); relief(0,.88,1.56,1.08,.58,"dune",4,False,46); tent(-.42,.30,.52,.30,.24); [box(-.42,.145,z,.50,.008,.012,"purewhite") for z in (.095,.125,.155)]; [box(-.42,.30-.02*i,.012,.46-.10*i,.20-.05*i,.012+.002*i,m) for i,m in enumerate(("red","sail","cloth"))]
    for i in range(5): x=.02+.165*i; lathe(x,.60+.05*math.sin(i*1.4),[(.066*math.cos(a),G+.0+.070*math.sin(a)) for a in [math.pi/2*k/6 for k in range(7)]],"purewhite",14); shape(x,.60+.05*math.sin(i*1.4)-.060,0,[arch(0,.038,G,G+.022,G+.042,4)],.014,"dark")
    animal(.10,.22,.52,.4,"camel",False); animal(.34,.28,.52,.2,"camel",False); [ball(x,y,z,.05,"camel",(1.1,.8,.9),1) for x,y,z in ((.10,.22,.255),(.34,.28,.255))]; box(.58,.24,G-.01,.26,.18,.02,"cloth"); [box(.58+a,.24+b,G+.01,.09,.05,.035,"red") for a,b in ((-.07,.06),(.07,.06),(0,-.06))]; palm(-.06,.46,.5); palm(.72,.42,.45); palm(-.70,.52,.5)
def ibri():       # the beehive tombs of Al Ayn: dry brown stone on a bare ridge, the grey wall of Jebel Misht behind
    ground("gravel"); mesa(.10,1.16,1.50,.52,.86,"greyrock",9,.55,34,rough=.5); mesa(0,.60,1.54,.62,.13,"gravel",3,.5,28)
    for x,y,k in ((-.58,.62,1.0),(-.27,.52,1.2),(.08,.66,1.0),(.36,.52,1.15),(.64,.66,.95),(-.05,.34,.85)):
        h=.25*k; r=.135*k; z=G+(.115 if y>.45 else .03); lathe(x,y,[(r*(1.0-.36*(t/9)**1.7)*(1+.030*((t*7)%3-1)),z+h*t/9) for t in range(10)]+[(r*.40,z+h*.93),(0,z+h*.80)],"rubble",20,False); shape(x,y-r*.98,0,[[(-.026*k,z),(.026*k,z),(0,z+.10*k)]],.05,"dark")
    rocks(-.42,.20,.16,7,"rubble"); rocks(.45,.22,.18,8,"rubble"); rocks(.0,.80,.25,5,"rubble")
def yanqul():     # Bait al Marah: red mud castle, a tall square tower, a round one, palms, the cone of Jebel Hawra
    ground("sandpath"); b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=28,radius1=.62,radius2=.02,depth=1.05)
    for v in b.verts: v.co.x*=1.15; v.co.y*=.42
    bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=5,use_grid_fill=True)
    for v in b.verts: p=v.co*7; v.co+=Vector((noise.noise(p),noise.noise(p+Vector((9,0,0)))*.4,noise.noise(p+Vector((0,9,0)))*.6))*.055
    Q.take(b,M@T((.22,1.15,.52)),"greyrock"); court(-.06,.72,1.02,.58,.22,"redmud"); keep(.40,.56,.27,.25,.62,"redmud",0,crn=False); [box(.40+a*.105,.56+c*.095,G+.61,.045,.045,.07,"redmud") for a in (-1,1) for c in (-1,1)]; [box(.40+a*.035,.56-.112,G+.61,.03,.02,.035,"redmud") for a in (-1,1)]; slits(.40,.447,.18,G+.46,3); slits(.40,.441,.12,G+.28,2)
    tower(-.50,.46,.135,.44,"redmud",.80,wins=3); keep(-.12,.92,.34,.22,.34,"redmud",0); slits(-.12,.806,.28,G+.20,4); gatehouse(-.08,.42,.20,.10,.28,.08,"redmud"); flag(-.50,.46,G+.42); box(.0,.16,0,1.54,.26,.080,"grass"); [palm(x,y,k) for x,y,k in ((-.66,.16,.62),(-.36,.12,.7),(-.10,.18,.58),(.20,.12,.72),(.46,.20,.62),(.70,.14,.7),(.70,.46,.55))]
def buraimi():    # Al Khandaq: a dry moat all round, fat round corner towers with a carved zigzag band, a tall gate
    ground("sandpath"); court(0,.76,1.46,1.24,.055,"fort",.075,.05,"sandpath"); box(0,.76,.04,1.36,1.14,.05,"dune"); box(0,.78,.05,1.10,.88,.045,"sandpath"); court(0,.78,1.0,.76,.22,"fort")
    for sx in (-1,1):
        for sy in (-1,1): x,y=.48*sx,.78+.36*sy; tower(x,y,.145,.36,"fort",.86,wins=0); [shape(x+.140*math.cos(a),y+.140*math.sin(a),G+.26,[[(-.018,0),(0,.028),(.018,0),(0,-.028)]],.02,"dark",a+math.pi/2) for a in [i*math.tau/16 for i in range(16)]]
    lathe(.14,.90,[(.17,G),(.145,G+.50),(.160,G+.52),(.160,G+.57),(.13,G+.57),(0,G+.54)],"fort",24); [box(.14+.145*math.cos(i*math.tau/12),.90+.145*math.sin(i*math.tau/12),G+.565,.035,.045,.05,"fort",i*math.tau/12) for i in range(12)]; [shape(.14+.153*math.cos(a),.90+.153*math.sin(a),G+.40,[[(-.02,0),(0,.03),(.02,0),(0,-.03)]],.02,"dark",a+math.pi/2) for a in [i*math.tau/16 for i in range(16)]]; flag(.14,.90,G+.56)
    gatehouse(0,.40,.28,.16,.40,.13,"fort"); box(0,.20,.05,.14,.34,.05,"stone2"); palm(-.70,.10,.5); palm(.70,.10,.5)
def sur():        # Al Ayjah: the round cream lighthouse on its rock, steps down between flared walls, white town, a dhow in the bay
    ground("sea"); box(0,.05,0,1.56,.10,.082,"sand"); mesa(-.36,.86,.80,.78,.14,"rock2",7,.62,24,.055); mesa(.42,1.08,.80,.70,.085,"sand",8,.8,20,.055); L="stone2"
    lathe(-.40,.94,[(.17,.18),(.17,.23),(.135,.23),(.108,.70),(.150,.725),(.150,.755),(.095,.755),(.090,.90),(.115,.91),(.115,.925),(0,.925)],L,24); [shape(-.40+.092*math.cos(a),.94+.092*math.sin(a),0,[arch(0,.040,.775,.84,.875,4)],.02,"dark",a+math.pi/2) for a in [i*math.tau/8 for i in range(8)]]; dome(-.40,.94,.922,.092,"blue",.9); shape(-.40,.812,0,[arch(0,.060,.23,.31,.36)],.03,"wood2"); slits(-.40,.823,.05,.52,1)
    steps(-.40,.52,.78,.07,.20,.14,"stone2",7); [box(-.40+s*.095,.66,.06,.04,.30,.17,L) for s in (-1,1)]
    for x,y,w,h,f in ((.10,1.10,.20,.20,2),(.32,1.20,.22,.30,3),(.54,1.10,.20,.22,2),(.70,1.26,.14,.26,2),(.30,.94,.18,.15,1),(.66,.90,.18,.17,1),(.12,1.30,.18,.26,2)): town(x,y,w,.17,h,f,"purewhite",None,.13)
    tower(.50,.86,.055,.20,"fort",z=.12,wins=1); dhow(.20,.44,.80,.16,.05,False); dhow(-.44,.27,.42,-.3,.05,False)
def taqah():      # square tan castle with one tall square tower, up on a rocky hill reached by a long stone stair
    ground("grass"); mesa(.05,.90,1.44,1.02,.34,"rock2",13,.42,34); z=G+.325; court(.05,.96,.72,.50,.13,"fort",z); keep(.20,1.02,.26,.24,.38,"fort",0,z=z); slits(.20,.905,.20,z+.27,3); slits(.20,.902,.20,z+.15,2); [keep(.05+a*.33,.96+b*.22,.14,.13,.19,"fort",0,z=z) for a,b in ((-1,-1),(1,-1),(-1,1))]; slits(-.12,.708,.26,z+.06,3); shape(.02,.706,0,[arch(0,.07,z,z+.06,z+.09)],.02,"wood2"); flag(-.24,.78,z+.18)
    for i in range(18): t=i/17; x=-.52+.54*t if i<10 else -.52+.54*t; box(x,.12+.56*t,G-.01+.32*t-.03,.11,.05,.05,"stone2",.45); box(x-.05,.15+.56*t,G+.32*t,.016,.016,.06,"stone2")
    [palm(x,y,k) for x,y,k in ((-.68,.22,.6),(.30,.14,.62),(.66,.18,.7),(-.70,1.30,.6))]; town(.60,.34,.20,.18,.14,1,"cream"); [bush(x,y,.05) for x,y in ((.1,.16),(-.20,.14),(.44,.30))]
def mirbat():     # sandstone block two floors high with a round tower at its corner, cannon on the terrace, the beach in front
    ground("sand"); box(0,.13,0,1.56,.26,.078,"sea"); relief(0,1.27,1.56,.34,.42,"rock2",15); W="ochrefort"; keep(.02,.82,.80,.54,.40,W,0); [slits(.05,.556,.64,G+z,7,.030) for z in (.10,.25)]; box(.02,.82,G+.33,.60,.36,.075,"dark"); box(-.10,.548,G,.10,.03,.13,"wood2"); box(-.10,.542,G+.13,.14,.03,.02,W); lathe(-.38,.62,[(.150,G),(.128,G+.46),(.140,G+.475),(.140,G+.50),(.115,G+.50),(0,G+.48)],W,24); [box(-.38+.128*math.cos(i*math.tau/12),.62+.128*math.sin(i*math.tau/12),G+.495,.03,.045,.045,W,i*math.tau/12) for i in range(12)]; slits(-.38,.488,.12,G+.30,2,.026); tower(.40,1.04,.10,.44,W,wins=0); flag(.0,.42,G,.52)
    wall(-.70,.36,.70,.36,.05,W); [(rod((x,.44,G+.05),(x,.30,G+.085),.016,"dark",8,.012),box(x,.43,G,.05,.09,.045,"wood2")) for x in (-.46,-.20,.26)]; town(-.62,1.02,.20,.20,.24,2,"cream","teal"); town(.64,.86,.20,.24,.20,1,"white","teal"); town(.62,1.12,.18,.18,.28,2,"cream"); dhow(.34,.12,.42,-.12,.05,False); palm(-.66,.62,.55)
def salalah():    # Sultan Qaboos Mosque, Salalah: cream arcades, white dome, two tall minarets, lawns, coconut palms, one frankincense tree
    ground("grass"); W="opera"; box(0,.24,0,.40,.46,.082,"marble"); box(0,.88,0,1.30,.80,.09,"marble"); Z=.09; box(0,.96,Z,1.00,.56,.26,W); crenel(0,.96,.98,.54,Z+.26,W,.028); box(0,1.00,Z+.26,.46,.36,.10,W); lathe(0,1.0,[(.165,Z+.36),(.165,Z+.42),(0,Z+.42)],W,20,False); dome(0,1.0,Z+.42,.160,W); [dome(s*.36,.96,Z+.27,.055,W,1,14) for s in (-1,1)]
    shape(0,.60,0,[[(-.52,Z),(.52,Z),(.52,Z+.22),(-.52,Z+.22)]]+[arch(-.455+.13*i,.082,Z+.003,Z+.12,Z+.175,5) for i in range(8)],.05,W); crenel(0,.60,1.04,.05,Z+.22,W,.026); shape(0,.575,0,[[(-.12,Z),(.12,Z),(.12,Z+.36),(-.12,Z+.36)],arch(0,.13,Z+.004,Z+.19,Z+.27)],.09,W); crenel(0,.575,.23,.08,Z+.36,W,.028); shape(0,.60,0,[arch(0,.13,Z,Z+.19,Z+.27)],.02,"wood2")
    [openings(-.46+.92*(i/8)-.02,-.46+.92*(i/8)+.02,.679,Z+.10,.10,1,"glass",.2) for i in (0,1,2,6,7,8)]; [minaret(s*.60,.62,Z,.042,.92,W,W) for s in (-1,1)]
    [palm(x,y,k) for x,y,k in ((-.40,.26,.85),(.40,.26,.85),(-.70,.20,.8),(.68,.40,.7),(-.70,1.28,.75),(.70,1.28,.8),(-.30,1.36,.7),(.30,1.36,.7))]; [box(s*.47,.40,G,.40,.05,.035,"hedge") for s in (-1,1)]; [box(s*.23,.22,G,.03,.40,.03,"flower") for s in (-1,1)]
    for a in range(5): t=a*1.256; e=(.62+.09*math.cos(t),.15+.07*math.sin(t),.24); rod((.62,.15,G-.01),e,.016,"rock2",6,.008); ball(e[0],e[1],e[2]+.02,.050,"leaf",(1,1,.6),1)
def rustaq():     # high plain walls stepping up a rock, a big round tower at the end, palms below, mountains behind
    ground("sandpath"); relief(0,1.24,1.56,.42,.92,"greyrock",19); mesa(0,.78,1.36,.80,.12,"rock2",20,.72,28); z=G+.105; court(-.02,.78,1.12,.60,.17,"fort",z); keep(-.24,.84,.60,.42,.46,"fort",0,z=z); [slits(-.24,.636,.48,z+h,6) for h in (.36,.24)]; keep(-.44,.90,.24,.28,.60,"fort",0,z=z); slits(-.44,.766,.16,z+.48,2)
    lathe(.36,.74,[(.185,z),(.150,z+.62),(.168,z+.645),(.168,z+.70),(.140,z+.70),(0,z+.67)],"fort",28); [box(.36+.152*math.cos(i*math.tau/13),.74+.152*math.sin(i*math.tau/13),z+.695,.036,.05,.055,"fort",i*math.tau/13) for i in range(13)]; slits(.36,.585,.14,z+.46,2,.026); slits(.36,.572,.06,z+.26,1,.026); flag(.36,.74,z+.66,.30); gatehouse(.02,.46,.20,.12,.30,.09,"fort",z); steps(.02,.24,.40,G,z,.16,"stone2",5); tower(-.62,.50,.09,.30,"fort",wins=1)
    [palm(x,y,k) for x,y,k in ((-.66,.16,.7),(-.42,.20,.6),(-.22,.12,.72),(.30,.18,.66),(.52,.24,.6),(.70,.14,.75))]
def barka():      # pale walls, two great smooth round towers, a many-sided one behind, wide steps to the yard
    ground("sandpath"); box(0,1.36,0,1.56,.12,.079,"sea"); P="palefort"; court(0,.76,1.12,.72,.25,P)
    for x,y,r,h in ((.30,.50,.21,.58),(-.52,.46,.145,.42)):
        lathe(x,y,[(r,G),(r*.83,G+h*.86),(r*.93,G+h*.89),(r*.93,G+h*.96),(r*.78,G+h*.96),(0,G+h*.92)],P,30); n=round(r*70); [box(x+r*.86*math.cos(i*math.tau/n),y+r*.86*math.sin(i*math.tau/n),G+h*.955,.036,.05,.055,P,i*math.tau/n) for i in range(n)]; slits(x,y-r*.88,r*1.0,G+h*.62,2,.028)
    lathe(-.36,1.02,[(.19,G),(.165,G+.42),(.182,G+.44),(.182,G+.49),(.15,G+.49),(0,G+.46)],P,8,False,math.pi/8); [box(-.36+.160*math.cos(i*math.tau/12),1.02+.160*math.sin(i*math.tau/12),G+.485,.034,.045,.05,P,i*math.tau/12) for i in range(12)]; keep(.40,1.02,.26,.22,.34,P,0); [box(-.30+.13*i,.42,G,.05,.09,.16,P) for i in range(3)]; gatehouse(-.10,.39,.18,.10,.32,.09,P); [box(.02,.62+.03*i,G,.40,.03,.02+.014*i,"sandpath") for i in range(6)]; flag(.30,.50,G+.54); palm(-.70,.18,.65); palm(.68,.20,.7); palm(.70,1.08,.6); [bush(x,.18,.05) for x in (-.36,.10,.36)]
def sohar():      # brilliant white walls and towers, a tall white keep with rows of windows, clipped hedges and bougainvillea
    ground("grass"); box(0,.80,0,1.34,1.08,.085,"sandpath"); W="purewhite"; court(0,.82,1.10,.76,.22,W); [tower(.54*a,.82+.37*b,.135,.34,W,.90,wins=1) for a,b in ((-1,-1),(1,-1),(-1,1),(1,1))]; tower(0,1.19,.11,.32,W,.9,wins=0)
    keep(.08,.92,.40,.34,.62,W,0); [slits(.08,.747+.008*i,.32,G+.18+.14*i,5,.030) for i in range(3)]; box(.08,.92,G+.60,.18,.14,.10,W); keep(-.28,.76,.22,.24,.26,W,0); gatehouse(-.10,.42,.24,.12,.32,.10,W); flag(.08,.92,G+.70); [box(s*.46,.20,G,.50,.10,.05,"hedge") for s in (-1,1)]; [bush(x,y,.055,"flower") for x,y in ((-.62,.30),(.34,.32),(.68,.30))]; box(-.10,.18,0,.20,.34,.082,"marble"); [palm(x,y,k) for x,y,k in ((-.70,.12,.72),(.70,.12,.78),(.36,.12,.6),(-.72,1.30,.6))]
def hamra():      # Misfat al Abriyeen: mud houses piled on boulders above a sea of palms, grey-brown cliffs behind
    ground("grass"); relief(0,1.16,1.56,.56,1.05,"greyrock",23); mesa(0,.86,1.50,.86,.40,"rock2",24,.35,34)
    for r,(y,z,n) in enumerate(((.60,.20,6),(.76,.34,6),(.92,.42,5))):
        for i in range(n):
            x=-.54+.08*r+(1.08-.16*r)*i/(n-1)+random.uniform(-.03,.03); w=random.uniform(.16,.22); h=random.uniform(.16,.30); m=["redmud","fort","ochrefort"][(i+r)%3]; yy=y+random.uniform(-.03,.03); box(x,yy,z-.06,w,.17,h+.06,m); [box(x+a*(w/2-.007),yy,z+h,.014,.17,.02,m) for a in (-1,1)]; box(x,yy-.078,z+h,w,.014,.02,m); [box(x-w/2+w*(k+.5)/3,yy-.086,z+h*q,.026,.012,.040,"dark") for k in range(3) for q in (.22,.62) if random.random()<.8]; [rod((x-w/2+w*(k+.5)/4,yy-.10,z+h*.93),(x-w/2+w*(k+.5)/4,yy-.07,z+h*.93),.006,"wood",4) for k in range(4)]
    tower(-.20,1.0,.06,.24,"fort",z=.50,wins=1); [palm(-.70+.155*i+random.uniform(-.03,.03),.14+.13*(i%3),random.uniform(.50,.66)) for i in range(10)]; box(0,.46,0,1.5,.05,.12,"stone2"); box(0,.46,.06,1.51,.02,.062,"sea")
def bahla():      # a mud-brick mountain of walls: the slim tapering tower on the left, stepped blocks, a long crenellated wall
    ground("sandpath"); mesa(0,.86,1.50,.96,.18,"terr",32,.62,30); z=G+.165; W="fort"; court(.02,.86,1.10,.60,.16,W,z); keep(-.02,.90,.62,.44,.40,W,0,z=z); [slits(-.02,.686,.50,z+h,7) for h in (.30,.19)]; keep(.26,.98,.30,.32,.56,W,0,z=z); slits(.26,.828,.22,z+.44,3); keep(-.14,1.02,.28,.26,.52,W,0,z=z)
    lathe(-.46,.92,[(.145,z),(.120,z+.40),(.095,z+.74),(.108,z+.76),(.108,z+.80),(.086,z+.80),(0,z+.77)],W,24); [box(-.46+.097*math.cos(i*math.tau/9),.92+.097*math.sin(i*math.tau/9),z+.795,.03,.04,.045,W,i*math.tau/9) for i in range(9)]; slits(-.46,.815,.08,z+.60,2); tower(.56,.62,.09,.32,W,.84,z,wins=2); tower(-.54,.58,.085,.24,W,.84,z,wins=2); gatehouse(.06,.56,.20,.10,.28,.09,W,z)
    wall(-.74,.26,.74,.26,.12,W); [tower(x,.26,.055,.19,W,wins=1) for x in (-.72,.02,.72)]; [palm(x,y,k) for x,y,k in ((-.40,.12,.6),(.40,.12,.65),(.68,.12,.55),(-.70,.44,.5))]
def nizwa():      # the giant drum tower, and beside it the mosque with its patterned dome and brown-and-cream minaret
    ground("sandpath"); W="fort"; lathe(-.28,.84,[(.44,G),(.425,.12),(.385,.60),(.405,.62),(.405,.68),(.36,.68),(.36,.62),(0,.62)],W,48); [box(-.28+.386*math.cos(i*math.tau/28),.84+.386*math.sin(i*math.tau/28),.675,.045,.055,.065,W,i*math.tau/28) for i in range(28)]
    [shape(-.28+.402*math.cos(a),.84+.402*math.sin(a),0,[arch(0,.045,.46,.51,.55,4)],.05,"dark",a+math.pi/2) for a in [-math.pi/2+(i-3)*.40 for i in range(7)]]; flag(-.28,.84,.62,.42,1.2); court(.40,.98,.62,.56,.24,W); keep(.16,.42,.30,.22,.30,W,0); shape(.16,.31,0,[arch(0,.10,G,G+.12,G+.17)],.03,"dark"); shape(.16,.302,0,[arch(0,.075,G,G+.08,G+.12)],.03,"wood2")
    box(.52,.72,G,.42,.40,.24,"ochrefort"); crenel(.52,.72,.40,.38,G+.24,"ochrefort",.03); lathe(.52,.72,[(.140,G+.24),(.140,G+.29),(0,G+.29)],"ochrefort",20,False); dome(.52,.72,G+.29,.138,"cream"); [lathe(.52,.72,[(.141*c,G+.29+.138*zz),(.143*c,G+.30+.138*zz)],"gold",24) for zz,c in ((.20,1.0),(.52,.955),(.82,.78))]; openings(.35,.69,.519,G+.05,.12,4,"glass",.45,frame="cream"); minaret(.70,.46,G,.036,.88,"ochrefort","cream","stone2"); [lathe(.70,.46,[(.037,z),(.038,z+.012),(.036,z+.024)],"terracotta",14) for z in (.32,.40,.48,.56)]
    for i in range(5): x=-.62+.17*i; rod((x,.18,G),(x,.18,.22),.007,"wood",5); box(x+.07,.20,.215,.17,.15,.010,["sail","redmud"][i%2]); [lathe(x+.03+.05*k,.17,[(.012,G),(.024,G+.025),(.014,G+.05),(0,G+.05)],"terracotta",8) for k in range(2)]
    palm(.70,.16,.7); palm(.46,.20,.6); palm(.70,1.32,.6)
def qurum():      # Royal Opera House: pale stone blocks stepping up and back, arcaded wings, tall central arches, red flower beds
    ground("marble"); W="opera"; Z=.10; box(0,.84,0,1.50,1.10,Z,"marble"); 
    for x,y,w,d,z,h in ((0,1.02,1.16,.62,Z,.40),(0,1.08,.84,.50,Z+.40,.15),(0,1.12,.56,.40,Z+.55,.13),(.0,1.16,.30,.28,Z+.68,.09),(-.36,.92,.20,.34,Z+.40,.10),(.36,.92,.20,.34,Z+.40,.10)): box(x,y,z,w,d,h,W); crenel(x,y,w-.01,d-.01,z+h,W,.030)
    for s in (-1,1):
        box(s*.655,.84,Z,.18,1.0,.24,W); crenel(s*.655,.84,.17,.99,Z+.24,W,.026); [shape(s*.563,.42+.115*i,0,[arch(0,.070,Z,Z+.11,Z+.165,5)],.016,"dark",math.pi/2) for i in range(5)]; shape(s*.655,.338,0,[arch(0,.095,Z,Z+.13,Z+.19)],.016,"dark")
        [openings(s*.42-.09,s*.42+.09,.709,Z+z,.10,3,"glass",.5) for z in (.08,.26)]
    shape(0,.66,0,[[(-.27,Z),(.27,Z),(.27,Z+.46),(-.27,Z+.46)]]+[arch(-.17+.17*i,.115,Z+.003,Z+.27,Z+.37) for i in range(3)],.10,W); crenel(0,.66,.53,.09,Z+.46,W,.030); [shape(-.17+.17*i,.695,0,[arch(0,.115,Z,Z+.27,Z+.37)],.02,"wood2") for i in range(3)]; openings(-.24,.24,.829,Z+.42,.09,6,"glass",.5); openings(-.16,.16,.919,Z+.58,.08,4,"glass",.5)
    [box(0,.30-.03*i,0,.50,.04,Z-.014*i,"stone2") for i in range(4)]; [box(s*.34,.50,Z,.20,.10,.022,"flower") for s in (-1,1)]; [box(s*.52,.13,0,.48,.22,.085,"grass") for s in (-1,1)]; [box(s*.52,.13,.08,.34,.09,.02,"flower") for s in (-1,1)]; [palm(s*x,.12,.62) for s in (-1,1) for x in (.72,.32)]; [lamp(s*.24,.24,.30) for s in (-1,1)]; flag(0,1.16,Z+.77,.24)
def muttrah():    # the corniche: bay wall and lamps, the mosque with blue-tiled minaret and dome, white houses, bare brown crags with a watchtower
    ground("sea"); box(0,.96,0,1.56,.92,.10,"curb"); box(0,.62,0,1.56,.17,.104,"asphalt"); [box(-.70+.2*i,.62,.10,.08,.008,.006,"purewhite") for i in range(8)]; relief(.05,1.20,1.50,.46,.98,"rock",27); tower(.40,1.20,.055,.20,"fort",z=.50,wins=1)
    W="purewhite"; Z=.10; box(-.26,.88,Z,.46,.30,.26,W); [box(-.45+.095*i,.728,Z+.03,.050,.014,.19,"tileblue") for i in range(5)]; box(-.26,.88,Z+.26,.48,.32,.018,W); crenel(-.26,.88,.46,.30,Z+.278,W,.024); lathe(-.22,.92,[(.115,Z+.27),(.115,Z+.34),(0,Z+.34)],W,20,False); dome(-.22,.92,Z+.34,.118,"tileblue"); minaret(-.45,.80,Z,.036,.96,W,"tileblue","tileblue"); [lathe(-.45,.80,[(.037,z),(.039,z+.01),(.036,z+.02)],"gold",14) for z in (.36,.52,.66)]
    for i,(x,w,h,f) in enumerate(((-.66,.19,.32,3),(.10,.22,.38,3),(.33,.20,.30,2),(.55,.22,.42,4),(.70,.12,.32,3))):
        town(x,.90,w,.26,h,f,["purewhite","cream"][i%2],None,Z); [box(x,.755,Z+h/f*q-.006,w*.9,.05,.012,["blue","wood2"][i%2]) for q in range(1,f)]; [box(x,.732,Z+h/f*q,w*.9,.005,.035,["blue","wood2"][i%2]) for q in range(1,f)]; [shape(x-w*.32+w*.32*k,.768,0,[arch(0,w*.22,Z,Z+.05,Z+.08,4)],.02,"dark") for k in range(3)]
    box(0,.515,.10,1.54,.022,.012,W); [box(-.75+.05*i,.515,.10,.012,.016,.045,W) for i in range(31)]; box(0,.515,.143,1.54,.026,.010,W); [lamp(-.66+.33*i,.55,.32) for i in range(5)]; [box(x,y,.105,.09,.045,.030,m,0,.006) or box(x,y,.133,.05,.040,.020,"glass") for x,y,m in ((-.5,.59,"purewhite"),(.0,.65,"red"),(.42,.59,"purewhite"))]; dhow(-.34,.24,.70,.12,.05,False); dhow(.38,.26,.60,-.2,.05)
def muscat():     # Al Jalali: two round towers and a wall riding a bare brown rock over the harbour, Al Mirani across the water
    ground("sea"); z0=.055; mesa(.26,.92,.98,.80,.42,"rock",31,.42,34,z0,.45); z=z0+.40; court(.26,.94,.54,.30,.13,"fort",z); [tower(.26+s*.25,.88,.115,.36,"fort",.88,z,wins=2) for s in (-1,1)]; keep(.28,1.0,.22,.16,.22,"fort",0,z=z); slits(.27,.790,.22,z+.05,3); tower(.50,1.08,.07,.22,"fort",z=z,wins=0); flag(.26,1.0,z+.22)
    mesa(-.56,1.14,.42,.52,.34,"rock",33,.4,20,z0,.45); keep(-.56,1.16,.20,.18,.16,"fort",0,z=z0+.32); tower(-.62,1.06,.06,.26,"fort",z=z0+.32,wins=1); box(-.36,.52,0,.62,.10,.12,"curb"); box(-.66,.70,0,.12,.40,.12,"curb"); [box(-.64+.075*i,.475,.12,.012,.012,.035,"purewhite") for i in range(9)]; box(-.34,.475,.153,.62,.016,.010,"purewhite")
    for i in range(5): t=i/5; box(.10+.13*i,.50-.03*i,0,.15,.05,.10,"rock2",-.2)
    dhow(.0,.22,.74,.10,.05); dhow(-.54,.26,.42,-.3,.05,False); dhow(.56,.26,.38,.5,.05,False)
def ghubra():     # from photos: long white block with rows of pointed windows, grey parapet boxes, a grey entrance with a white arch, the school pitch
    ground("pitch"); W="purewhite"; Z=.08; g="schoolgrey"; [box(0,y,.0,1.46,.010,.0785,W) for y in (.08,.52)]; [box(x,.30,.0,.010,.45,.0785,W) for x in (-.73,0,.73)]; lathe(0,.30,[(.10,.076),(.10,.0785),(.09,.0785),(.09,.076)],W,24,False); box(0,.99,0,1.56,.84,Z,"curb")
    box(.10,1.10,Z,1.30,.50,.56,W); [box(-.45+.22*i,.86,Z,.11,.04,.56,W) for i in range(6) if i not in (3,)]; [box(-.45+.22*i,.98,Z+.56,.13,.26,.045,g) for i in range(6)]; box(.10,.850,Z+.545,1.30,.02,.03,"white")
    for f in range(3):
        for i in range(12):
            x=-.485+.108*i
            if .13<x<.31: continue
            shape(x,.847 if i%2 else .836,0,[arch(0,.048,Z+.05+.175*f,Z+.12+.175*f,Z+.155+.175*f,4)],.012,"glass")
    box(.21,.83,Z,.24,.12,.66,g); shape(.21,.768,0,[arch(0,.15,Z,Z+.34,Z+.44)],.014,W); shape(.21,.760,0,[arch(0,.105,Z,Z+.32,Z+.40)],.014,"glass"); [box(.21,.752,Z+z,.11,.01,.012,g) for z in (.13,.24)]
    box(-.60,.86,Z,.30,.62,.50,W); box(-.60,.546,Z+.06,.27,.012,.38,g); [box(-.71+.055*i,.538,Z+.08+.085*j,.036,.012,.055,W if (i+j)%2 else "glass") for i in range(5) for j in range(4)]; box(.10,.842,Z+.60,.02,.02,.001,W); text(.21,.764,Z+.575,.036,"INDIAN SCHOOL",W,.008); text(.21,.764,Z+.530,.036,"AL GHUBRA",W,.008); bus(-.10,.66,Z); [bush(x,.66,.06) for x in (.42,.58,.72)]; palm(.70,.60,.55)
SPACES=[cgate,khasab,chest,bukha,fee,ghubra,sur,chance,duqm,bidiyah,cfort,ibri,solar,yanqul,buraimi,seeb,avenues,chest,muttrah,mallofoman,crest,taqah,chance,mirbat,salalah,wadikabir,rustaq,barka,falaj,sohar,ccheck,hamra,bahla,chest,nizwa,ismuscat,chance,qurum,luxury,muscat]
PLOT=1.55
def frame(i):
    s,k=divmod(i,10); rot=R(-math.pi/2*s,4,'Z')
    return rot@(T((H-1.5,-H+1.5,.09)) if k==0 else T((H-C-TW*(k-.5),-H+PLOT,.09)))

obs=[]
if PART.isdigit():
    s=int(PART)
    for i in range(s*10,s*10+10): random.seed(i); at(frame(i)); SPACES[i]()
    cycles(); ob=Q.object("Side"+PART); bake(ob,2048); obs=[ob]
elif PART=="base":        # one side of the board, used four times
    L=2*H; box(0,-H+C/2,-.42,L-2*C if False else L-C,C,.40,"wood") if False else None
    x0,x1=-H+C,H; cx,w=(x0+x1)/2,x1-x0
    box(cx,-H+C/2,-.42,w,C,.40,"wood"); box(cx,-H+.5,-.03,w-.02,.96,.105,"slab",0,.0)
    box((x0+H-C)/2,-H+1.275,-.03,H-C-x0,.55,.10,"road"); box(H-1.275+.0,-H+1.275,-.03,.55,.55,.10,"road"); box(H-1.0-.0-.0-1.275+.0,-H+1.275,-.03,1.45,.55,.10,"road"); box(H-1.275,-H+1.55+.725,-.03,.55,1.45,.10,"road"); box(H-.5,-H+1.98,-.03,.98,2.0,.105,"slab")
    box((x0+H-1.55)/2,-H+1.0,-.02,H-1.0-x0,.035,.125,"curb"); box((x0+H-1.55)/2,-H+1.55,-.02,H-1.55-x0,.035,.125,"curb"); box(H-1.0,-H+2.0,-.02,.035,2.0,.125,"curb"); box(H-1.55,-H+2.27,-.02,.035,1.45,.125,"curb"); box(H-C/2-.77,-H+1.55+.72,-.03,1.42,1.42,.10,"sandpath")
    for k in range(10): x=H-C-TW*k; box(x,-H+C/2,-.02,.028,C-.02,.119,"brass")
    box(H-C/2,-H+C-.012,-.02,C,.024,.119,"brass"); box((x0+H-C)/2,-H+C-.02,-.03,H-C-x0,.04,.15,"brass")
    for nm in (0,):
        x0,w,cx=-H,2*H,0; box(.0,-H-.16,-.46,w+.64,.32,.64,"wood2",0,.035); box(0,-H-.16,.17,w+.40,.07,.025,"brass"); n=54
        for i in range(n):
            x=x0+(i+.5)*w/n; A=T((x,-H-.325,-.13))
            if i%2==0: Q.shape([[((.095 if k%2==0 else .062)*math.cos(k*math.pi/8),(.095 if k%2==0 else .062)*math.sin(k*math.pi/8)) for k in range(16)]],.03,"brass",A); Q.lathe([(.035,0),(.028,.018),(0,.028)],10,"silver",A@T((0,-.012,0))@R(math.pi/2,4,'X'))
            else: Q.shape([[(-.1,0),(0,.13),(.1,0),(0,-.13)],[(-.065,0),(0,.085),(.065,0),(0,-.085)]],.03,"wood",A); Q.lathe([(.03,0),(.022,.02),(0,.03)],10,"brass",A@R(math.pi/2,4,'X'))
    cycles(); ob=Q.object("Base"); bake(ob,2048); obs=[ob]
elif PART=="mosque":
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"mosque_part.txt")).read().replace("T((-5.75,6.2,.12)) @ S((.0262,.0262,.0262,1))","T((0,2.9,.16)) @ S((.036,.036,.036,1))")
    exec(src,globals()); cycles(); ob=q.object("Mosque"); bake(ob,2048); obs=[ob]
elif PART=="palace":      # Al Alam Palace and the gardens around it, facing the plaza
    PALM=1; at(T((4.9,-4.35,.07))@R(-math.pi/2,4,'Z')); W="opera"; box(0,0,0,4.0,2.9,.05,"grass"); box(0,-.95,.0,4.0,.9,.06,"marble"); box(0,.25,.03,3.5,1.3,.09,"marble")
    for s in (-1,1):      # long low white wings with tall windows
        box(s*1.24,.42,.12,1.06,.70,.46,W); box(s*1.24,.42,.58,1.10,.74,.03,"white"); crenel(s*1.24,.42,1.06,.70,.61,W,.04); openings(s*1.24-.48,s*1.24+.48,.069,.20,.28,6,"glass",.45,frame="white"); wall(s*.95,-1.40,s*1.95,-1.40,.12,W,.04,.05,.03); box(s*1.62,-.10,.12,.24,.34,.38,W); crenel(s*1.62,-.10,.24,.34,.50,W,.034); openings(s*1.62-.08,s*1.62+.08,-.271,.2,.2,1,"glass",.3,frame="white")
    box(0,.48,.12,1.10,.80,.86,W)
    for s in (-1,1):      # tall white window shells between the columns
        shape(s*.30,.02,0,[arch(0,.27,.12,.62,.90),arch(0,.17,.16,.58,.80)],.10,"white"); shape(s*.30,.05,0,[arch(0,.18,.14,.58,.80)],.02,"glass"); [box(s*.30,.036,z,.18,.012,.012,"white") for z in (.34,.54)]
    for x,m in ((-.72,"tileblue"),(-.47,"tileblue"),(.47,"tileblue"),(.72,"tileblue"),(-.13,"goldpaint"),(.13,"goldpaint")):   # columns that flare into the roof
        y=-.20 if abs(x)>.3 else -.10; lathe(x,y,smooth_prof([(.080,.12),(.062,.18),(.052,.42),(.060,.66),(.095,.84),(.165,.965)]),m,22); lathe(x,y,[(.084,.12),(.084,.16),(.066,.18)],"goldpaint",22); lathe(x,y,[(.168,.955),(.168,.975),(0,.975)],"goldpaint",22)
    lathe(0,-.10,[(.02,.50),(.13,.56),(.15,.62),(.15,.70),(.12,.70),(0,.68)],"goldpaint",22); shape(0,.06,0,[arch(0,.16,.12,.34,.44)],.03,"wood2"); 
    box(0,.18,.97,1.86,1.24,.05,"white"); box(0,.18,1.02,1.94,1.32,.055,"tileblue"); [box(-.93+.0645*i,-.483,1.026,.030,.008,.043,"goldpaint") for i in range(29) if i%2==0]; box(0,.18,1.075,1.98,1.36,.028,"goldpaint"); box(0,.18,1.10,1.90,1.28,.03,"white"); flag(0,.18,1.13,.46,1.5)
    box(0,-.66,.055,1.0,.5,.012,"terracotta"); [rod((-1.9+.1*i,-.62,.06),(-1.9+.1*i,-.62,.16),.006,"black",4) for i in range(39) if abs(i-19)>5]; [box(s*1.25,-.62,.15,1.3,.008,.008,"black") for s in (-1,1)]
    [box(s*1.15,-1.02,.05,1.3,.5,.03,"grass") for s in (-1,1)]; [box(s*1.15,-1.02+d,.06,1.32,.05,.06,"hedge") for s in (-1,1) for d in (-.26,.26)]; [box(s*1.15,-1.02,.07,1.0,.16,.03,"flower") for s in (-1,1)]; [ball(s*x,-1.02,.13,.075,"hedge",(1,1,.9),2) for s in (-1,1) for x in (.62,1.15,1.68)]; [lamp(s*x,-.74,.36) for s in (-1,1) for x in (.58,1.2,1.85)]; [palm(x,y,.62) for x in (-1.85,1.85) for y in (-1.25,1.2)]; [palm(s*1.4,1.25,.62) for s in (-1,1)]
    at(T((-5.2,-4.3,.07))); box(0,0,0,2.7,3.9,.05,"grass"); box(0,0,.02,.66,3.92,.06,"stone2"); box(0,0,.03,.40,3.94,.058,"sea"); box(0,0,.02,2.72,.5,.058,"stone2"); box(0,0,.03,2.74,.26,.056,"sea"); lathe(0,0,[(.52,.05),(.52,.13),(.45,.13),(.45,.10),(0,.10)],"stone2",8,False,math.pi/8); lathe(0,0,[(.44,.10),(.44,.12),(0,.12)],"sea",8,False,math.pi/8); dallah(0,0,1.7,.12); [palm(s*(.58+.55*(i%2)),-1.65+.47*i,.80) for s in (-1,1) for i in range(8) if i not in (3,4)]
    [box(s*.85,t*1.05,.05,.9,1.3,.03,"leaf") for s in (-1,1) for t in (-1,1)]
    [ (at(T((x,y,.07))), palm(0,0,.85)) for x,y in ((-6.4,1.2),(-6.4,2.4),(-6.4,3.6),(-6.4,4.8),(6.4,1.2),(6.4,2.4),(6.4,3.6),(6.4,4.8),(-6.4,6.4),(6.4,6.4),(-3.2,6.5),(0,6.55),(3.2,6.5))]
    cycles(); ob=Q.object("Palace"); bake(ob,2048); obs=[ob]
elif PART=="hajar":        # the bare brown Hajar: steep gullied ridges round the city, open towards the bay on the right
    b=bmesh.new(); NS,NR=560,60; g=[]
    for j in range(NR):
        row=[]
        for i in range(NS):
            a=i*math.tau/NS; r=31+j*.92+(j*.095)**2; q=Vector((math.cos(a)*r,math.sin(a)*r,0)); w=Vector((noise.noise(q*.09),noise.noise(q*.09+Vector((7,0,0))),0))*3.2; p=q+w
            n=noise.ridged_multi_fractal(p*.062,.92,2.15,8,1.0,2.0); n2=noise.ridged_multi_fractal(p*.17+Vector((3,1,0)),.8,2.2,6,1.0,2.0); f=min(1,j/16)**1.15; lo=.55+.45*noise.noise(p*.035+Vector((9,2,0)))
            da=abs((a-.18+math.pi)%math.tau-math.pi); sea=max(0,min(1,(da-.62)/.45)); sea=sea*sea*(3-2*sea)   # nothing but horizon over the bay
            row.append(b.verts.new((q.x,q.y,-2.2+f*sea*(2.0+(n*3.6*lo+n2*1.75)*(.75+.70*j/NR)))))
        g.append(row)
    for j in range(NR-1):
        for i in range(NS): b.faces.new((g[j][i],g[j+1][i],g[j+1][(i+1)%NS],g[j][(i+1)%NS]))
    b.normal_update(); [f.normal_flip() for f in b.faces if f.normal.z<0]; obs.append(mesh_obj("Hajar",b,[plain("rock",(.33,.22,.15),1)]))
    for f in obs[0].data.polygons: f.use_smooth=True
elif PART=="town":         # the ordinary buildings of Muscat, repeated across the city
    def out(name,res,make):
        global Q
        Q=Build(); at(I); random.seed(len(name)); make(); o=Q.object(name); cycles(); bake(o,res); obs.append(o)
    def roof(w,d,z,mat,k=1):          # parapet, stair head, tanks, dishes, air-conditioners: what every Omani roof carries
        [box(a*(w/2-.02),0,z,.04,d,.07,mat) for a in (-1,1)]; [box(0,a*(d/2-.02),z,w,.04,.07,mat) for a in (-1,1)]; box(0,0,z,w-.05,d-.05,.012,"curb")
        box(w*.24,d*.18,z,w*.30,d*.34,.17,mat); box(w*.24,d*.18,z+.17,w*.33,d*.37,.018,mat); lathe(-w*.26,d*.22,[(.055,z),(.055,z+.10),(.03,z+.125),(0,z+.125)],"purewhite",10); lathe(-w*.10,d*.26,[(.055,z),(.055,z+.10),(.03,z+.125),(0,z+.125)],"purewhite",10) if k>1 else None; [box(-w*.30+.12*i,-d*.18,z+.01,.08,.06,.06,"curb") for i in range(1+k)]
        Q.lathe([(0,0),(.055,.018),(.06,.024)],10,"purewhite",M@T((w*.36,-d*.28,z+.10))@R(.9,4,'X')); rod((w*.36,-d*.28,z),(w*.36,-d*.28,z+.10),.006,"steel",4)
    def faces(w,d,fn): 
        global M
        for k,(half,wide) in enumerate(((d/2,w),(w/2,d),(d/2,w),(w/2,d))): old=M; M=old@R(k*math.pi/2,4,'Z'); fn(-half,wide,k); M=old
    def win(x,y,z,w,h,mat="glass",fr=None): box(x,y,z,w,.016,h,mat); (box(x,y-.004,z-.012,w+.02,.022,.012,fr) if fr else None)
    def villa(m,t,arched):
        def make():
            box(0,0,0,.96,.80,.62,m); box(.18,-.44,0,.52,.14,.34,m); box(.18,-.46,.34,.58,.20,.03,t); roof(.96,.80,.62,m)
            def f(y,w,k):
                for z in (.10,.40):
                    for i in range(4 if w>.9 else 3):
                        x=-w/2+w*(i+.5)/(4 if w>.9 else 3)
                        if k==0 and z<.2 and x>-.1: continue
                        shape(x,y,0,[arch(0,.13,z-.012,z+.11,z+.17,3)],.016,t) if arched else box(x,y,z-.015,.13,.022,.185,t); shape(x,y-.006,0,[arch(0,.095,z,z+.105,z+.150,3)],.016,"glass") if arched else win(x,y-.006,z,.10,.15)
            faces(.96,.80,f); [shape(.04+.14*i,-.512,0,[arch(0,.09,0,.16,.22,3)],.012,"dark") for i in range(3)]; box(.18,-.55,.355,.52,.01,.06,t)
            [box(a*.62,-.05,0,.03,1.26,.15,m) for a in (-1,1)]; box(0,.57,0,1.26,.03,.15,m); [box(a*.42,-.67,0,.42,.03,.15,m) for a in (-1,1)]; box(0,-.67,0,.40,.02,.13,"wood2"); [ball(x,y,.07,.09,"leaf",(1,1,.9),1) for x,y in ((-.50,-.56),(.50,-.56),(-.52,.48))]
        return make
    def flats(w,d,n,m,t,bal,shop=True):
        def make():
            fh=.27; h=n*fh+.04; box(0,0,0,w,d,h,m); roof(w,d,h,m,2); box(0,0,.30,w+.03,d+.03,.022,t)
            def f(y,W,k):
                c=max(3,round(W/.21))
                for q in range(n):
                    z=.09+q*fh
                    for i in range(c):
                        x=-W/2+W*(i+.5)/c
                        if q==0 and shop: box(x,y,.03,W/c*.74,.014,.19,"dark" if (i+k)%3 else "glass"); box(x,y-.03,.235,W/c*.86,.06,.035,["signblue","maroon","wgreen","curb","yellow"][(i*3+k)%5]); continue
                        if bal and q and i%3==1 and k%2==0: box(x,y-.045,z-.045,.20,.09,.016,m); box(x,y-.088,z-.03,.20,.008,.07,t); win(x,y,z-.03,.11,.18); continue
                        win(x,y,z,.095,.13,"glass",t); (box(x+.075,y-.014,z-.005,.045,.03,.035,"curb") if (i*5+q*3+k)%4==0 else None)
            faces(w,d,f)
        return make
    out("Villa1",512,villa("purewhite","cream",True)); out("Villa2",512,villa("cream","purewhite",False)); out("Villa3",512,villa("sandhouse","purewhite",True))
    out("Flats1",512,flats(1.05,.85,4,"purewhite","cream",True)); out("Flats2",512,flats(1.30,.90,5,"cream","purewhite",True)); out("Flats3",512,flats(.90,.90,6,"purewhite","sandhouse",False)); out("Flats4",512,flats(1.5,.8,3,"sandhouse","purewhite",True))
    def merchant():       # old Muttrah front: arcade below, carved wooden and blue balconies above
        box(0,0,0,1.0,.70,.86,"purewhite"); roof(1.0,.70,.86,"purewhite"); crenel(0,0,.98,.68,.93,"purewhite",.05)
        for y,s in ((-.35,1),(.35,-1)):
            [shape(-.375+.25*i,y,0,[arch(0,.17,0,.17,.25,4)],.02,"dark") for i in range(4)]; [box(0,y-.05*s,z,.94,.10,.016,"wood2") for z in (.32,.60)]; [box(0,y-.096*s,z,.94,.008,.07,c) for z,c in ((.336,"blue"),(.616,"wood2"))]; [box(-.47+.1175*i,y-.09*s,.336,.012,.012,.50,"purewhite") for i in range(9)]; box(0,y-.05*s,.83,.98,.13,.02,"purewhite"); [box(-.36+.24*i,y,z,.11,.014,.17,"tileblue") for i in range(4) for z in (.36,.64)]
        for a in (-1,1): [box(a*.5,-.2+.2*i,z,.014,.09,.13,"glass") for i in range(3) for z in (.10,.40,.66)]
    out("Merchant",512,merchant)
    def masjid(c,b):
        def make():
            box(0,0,0,1.15,1.05,.42,"purewhite"); crenel(0,0,1.13,1.03,.42,"purewhite",.05); lathe(0,.08,[(.30,.42),(.30,.54),(0,.54)],"purewhite",24,False); [shape(.302*math.cos(a),.08+.302*math.sin(a),0,[arch(0,.05,.445,.49,.515,3)],.012,"glass",a+math.pi/2) for a in [i*math.tau/12 for i in range(12)]]; dome(0,.08,.54,.30,c,1.05,28)
            shape(0,-.62,0,[[(-.50,0),(.50,0),(.50,.32),(-.50,.32)]]+[arch(-.40+.2*i,.13,.003,.17,.25,4) for i in range(5)],.03,"purewhite"); box(0,-.57,.32,1.0,.13,.02,"purewhite"); crenel(0,-.57,1.0,.12,.34,"purewhite",.04); [openings(-.45,.45,y,.12,.20,6,"glass",.55) for y in (.526,)]
            for a in (-1,1): [shape(a*.576,-.36+.18*i,0,[arch(0,.08,.12,.25,.32,3)],.012,"glass",math.pi/2) for i in range(5)]
            minaret(-.62,-.50,0,.060,1.62,"purewhite",c,b)
        return make
    out("Masjid1",768,masjid("tileblue","purewhite")); out("Masjid2",768,masjid("goldpaint","cream"))
    def office():         # Ruwi business district: stone fins, dark glass, an arch at the door
        box(0,0,0,1.2,.95,1.85,"sandhouse"); roof(1.2,.95,1.85,"sandhouse",2)
        def f(y,W,k):
            c=round(W/.17); [box(-W/2+W*(i+.5)/c,y,.42,W/c*.55,.016,1.30,"glass") for i in range(c)]; [box(0,y-.002,.42+.217*q,W*.96,.022,.03,"sandhouse") for q in range(1,6)]; [box(-W/2+W*i/c,y-.02,.38,.04,.05,1.40,"purewhite") for i in range(1,c)]; box(0,y-.02,1.76,W+.04,.06,.05,"purewhite"); [shape(-W/2+W*(i+.5)/3,y,0,[arch(0,W/3*.7,0,.22,.33,5)],.02,"dark") for i in range(3)]
        faces(1.2,.95,f)
    out("Office",768,office)
    def crag(): 
        at(S((2.7,2.6,2.5,1))); relief(0,0,1.15,1.0,.62,"rock",44,True,44,0); at(I); tower(.05,.1,.16,.50,"fort",z=.92,wins=3)
    out("Crag",512,crag)
    def bank():           # Central Bank of Oman, Ruwi: pink stone centre with clock and tall blue window, white columned wings
        P="pinkstone"; W="opera"; box(0,0,0,2.7,1.0,.07,"marble")
        for s in (-1,1):
            box(s*.86,.05,.07,.86,.80,1.02,W); box(s*.86,.05,1.09,.90,.84,.05,P); crenel(s*.86,.05,.86,.80,1.14,W,.05); box(s*.86,-.37,.07,.88,.04,.24,P)
            for i in range(4): x=s*.86-.315+.21*i; [win(x,-.352,z,.11,.17,"glass") for z in (.38,.62,.86)]; shape(x,-.37,0,[arch(0,.13,.07,.20,.27,4)],.05,"dark"); lathe(x+.105,-.40,[(.026,.31),(.020,.34),(.018,.98),(.030,1.02)],W,10)
            for q in range(3): [win(s*1.292 if False else 0,9,z,.1,.1) for z in ()]; [box(s*1.292,-.18+.2*q,z,.012,.10,.17,"glass") for z in (.38,.62,.86)]
        box(0,-.02,.07,.84,.94,1.22,P); box(0,-.02,1.29,.88,.98,.04,W); crenel(0,-.02,.84,.94,1.33,P,.05); box(0,-.36,1.33,.34,.20,.20,P); box(0,-.36,1.53,.38,.24,.03,W); Q.lathe([(.075,0),(.075,.012),(0,.012)],22,W,M@T((0,-.462,1.43))@R(math.pi/2,4,'X'),False); box(0,-.476,1.43,.008,.006,.05,"black"); box(.018,-.476,1.426,.036,.006,.008,"black")
        shape(0,-.49,0,[arch(0,.62,.07,.34,.50,8),arch(0,.46,.065,.28,.40,8)],.05,W); shape(0,-.485,0,[arch(0,.47,.07,.28,.40,8)],.02,"dark"); shape(0,-.492,0,[arch(0,.22,.56,1.00,1.10),arch(0,.17,.58,.99,1.08)],.03,W); shape(0,-.490,0,[arch(0,.18,.57,.99,1.08)],.02,"tileblue"); [box(s*.26,-.49,z,.07,.02,.12,"dark") for s in (-1,1) for z in (.60,.80,1.0)]; [box(s*.37,-.48,.07,.06,.06,1.2,W) for s in (-1,1)]
        text(0,-.500,1.16,.105,"CENTRAL BANK","black",.012); [box(0,-.56-.05*i,0,.9,.06,.07-.018*i,"stone2") for i in range(3)]; flag(0,.1,1.33,.50,1.6)
    out("Bank",1024,bank)
    def car4(k):
        def make():
            L,w,h=((.42,.19,.085),(.46,.21,.12),(.92,.24,.26))[k]; z=.045; m="purewhite"
            if k<2:
                Q.shape([[(-L/2,z),(L/2,z),(L/2,z+h*.75),(L*.30,z+h),(-L*.46,z+h),(-L/2,z+h*.8)]],w,m,M); c=[(L*.24,z+h),(L*.06,z+h+.075),(-L*(.26,.44)[k],z+h+.075),(-L*(.40,.48)[k],z+h)]; Q.shape([c],w*.88,"glass",M); Q.shape([[(L*.055,z+h+.068),(L*.05,z+h+.082),(-L*(.255,.44)[k],z+h+.082),(-L*(.26,.445)[k],z+h+.068)]],w*.80,m,M); [box(-L*.10,0,z+h-.004,.018,w*.90,.078,m)]
            else: box(0,0,z,L,w,h,m,0,.012); [box(-L/2+.10+.115*i,s*w/2,z+.12,.10,.008,.09,"glass") for i in range(7) for s in (-1,1)]; box(L/2,0,z+.10,.008,w*.86,.12,"glass"); box(0,0,z+.03,L+.004,w+.004,.035,"red")
            [rod((a*L*.31,-w/2-.004,.042),(a*L*.31,w/2+.004,.042),.042,"black",12) for a in (-1,1)]; [box(L/2,s*w*.34,z+h*(.55 if k<2 else .2),.008,.035,.022,"cream") for s in (-1,1)]; [box(-L/2,s*w*.36,z+h*(.6 if k<2 else .2),.008,.03,.024,"red") for s in (-1,1)]
        return make
    out("Sedan",256,car4(0)); out("Jeep",256,car4(1)); out("Coach",256,car4(2))
    def lantern():        # the black corniche lamp with its hanging lanterns
        lathe(0,0,[(.05,0),(.045,.06),(.022,.09),(.016,.50),(.012,.98),(0,1.0)],"black",10); [rod((0,0,.86),(.14*math.cos(a),.14*math.sin(a),.92),.007,"black",5) for a in [i*math.tau/3 for i in range(3)]]; [(lathe(.14*math.cos(a),.14*math.sin(a),[(.018,.90),(.032,.84),(.022,.77),(0,.76)],"cream",8),lathe(.14*math.cos(a),.14*math.sin(a),[(.036,.90),(.012,.94),(0,.945)],"black",8)) for a in [i*math.tau/3 for i in range(3)]]; lathe(0,0,[(.018,1.0),(.034,1.05),(.022,1.12),(0,1.14)],"cream",8)
    out("Lantern",128,lantern)
    def boat(): dhow(0,0,2.4,0,0,False)
    out("Dhow",256,boat)
elif PART=="props":       # small things drawn many times in the browser
    b=bmesh.new(); rings=[]
    for j in range(9):
        t=j/8; r=.036*(1-.35*t)*(1.2 if j%2 else 1); c=Vector((.07*t*t,0,t)); rings.append([b.verts.new(c+Vector((r*math.cos(a*math.tau/6),r*math.sin(a*math.tau/6),0))) for a in range(6)])
    for A,B in zip(rings,rings[1:]):
        for i in range(6): b.faces.new((A[i],A[(i+1)%6],B[(i+1)%6],B[i]))
    top=Vector((.07,0,1))
    for k in range(17):
        el=[.95,.40,-.15][k%3]; Lf=.54*random.uniform(.88,1.1); X=T(top)@R(k*2.39996,4,'Z'); p=Vector((0,0,0)); e=el; pts=[]
        for i in range(8): pts.append(p.copy()); p=p+Vector((math.cos(e),0,math.sin(e)))*Lf/7; e-=.27
        for i in range(7):
            u=(i+.4)/7; ln=.18*math.sin(math.pi*min(1,.16+u*.84))+.03; d=(pts[i+1]-pts[i]).normalized()
            for s in (-1,1): f=b.faces.new([b.verts.new(X@v) for v in (pts[i],pts[i].lerp(pts[i+1],.85),pts[i]+d*ln*.65+Vector((0,s*ln,-ln*.38)))]); f.material_index=1
    n0=len(b.faces)
    for k in range(4): bmesh.ops.create_icosphere(b,subdivisions=1,radius=.05,matrix=T(top+Vector((.07*math.cos(k*1.57),.07*math.sin(k*1.57),-.07)))@S((1,1,1.4,1)))
    b.faces.ensure_lookup_table()
    for f in b.faces[n0:]: f.material_index=2
    obs.append(mesh_obj("Palm",b,[plain("trunk",(.24,.15,.08),.95),plain("frond",(.12,.24,.05),.7),plain("dates",(.45,.17,.03),.6)]))
    def small(name): 
        o=Q.object(name); cycles(); bake(o,256 if name!="Resort" else 512); obs.append(o)
    # house: a small Omani home. resort: taller with domes and a pool
    at(I); G=0; box(0,0,0,.25,.21,.17,"purewhite"); [box(x,0,.17,.012,.21,.022,"purewhite") for x in (-.119,.119)]; [box(0,y,.17,.25,.012,.022,"purewhite") for y in (-.099,.099)]; box(.06,.03,.17,.09,.09,.055,"purewhite"); shape(0,-.105,0,[arch(0,.05,0,.06,.085)],.014,"wood2"); [shape(x,y,0,[arch(0,.034,.065,.10,.122,4)],.012,"glass") for x in (-.08,.08) for y in (-.105,.105)]; [shape(x,y,0,[arch(0,.034,.065,.10,.122,4)],.012,"glass",math.pi/2) for x in (-.125,.125) for y in (-.05,.05)]; small("House"); Q=Build()
    box(0,0,0,1.15,.35,.02,"marble"); W="purewhite"
    for x,w,h in ((-.36,.30,.24),(0,.42,.36),(.36,.30,.24)):
        box(x,.03,.02,w,.24,h,W); crenel(x,.03,w-.01,.23,.02+h,W,.022); n=round(w/.075); [shape(x-w/2+w*(i+.5)/n,y,0,[arch(0,.036,.045+.1*q,.085+.1*q,.105+.1*q,3)],.012,"glass") for i in range(n) for q in range(round(h/.115)) for y in (-.09,.15)]
    shape(0,-.10,0,[[(-.07,.02),(.07,.02),(.07,.27),(-.07,.27)],arch(0,.075,.022,.15,.205)],.05,W); dome(0,.03,.38,.09,"goldpaint",1,18); box(0,-.135,.012,.62,.05,.012,"sea"); small("Resort")
    # die, as approved in the preview
    d=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"die_part.txt")).read(); exec(d,globals()); obs.append(die)
if props:
    import json; json.dump([[n]+[round(v,3) for v in r] for n,*r in props],open(os.path.join(OUT,f"props-{PART}.json"),"w"))
export({"0":"side0","1":"side1","2":"side2","3":"side3"}.get(PART,PART),obs,export_animations=False)
