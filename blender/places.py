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
def palm(x,y,k=.62): p=M@Vector((x,y,G)); props.append(["palm",p.x,p.y,p.z,k*random.uniform(.88,1.12),random.uniform(0,6.28)])
def openings(x0,x1,y,z,h,n,mat="dark",gap=.42,rot=0,frame=None):
    """row of pointed openings on a front face"""
    s=(x1-x0)/n
    for i in range(n):
        x=x0+s*(i+.5); w=s*(1-gap); shape(x,y,0,[arch(0,w,z,z+h*.62,z+h)],.014,mat,rot)
        if frame: shape(x,y,0,[arch(0,w*1.32,z-.004,z+h*.66,z+h*1.12),arch(0,w,z-.002,z+h*.62,z+h)],.026,frame,rot)
def crenel(x,y,w,d,z,mat,k=.05):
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
        n=max(8,round(6.28*r2/.085))
        for i in range(n): a=i*math.tau/n; box(x+r2*math.cos(a),y+r2*math.sin(a),z+h-.004,.03,.05,.06,mat,a)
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
def dhow(x,y,k=1,rot=0,z=G,sail=True):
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
def relief(x,y,w,d,h,mat,seed=0,ridge=True,n=26,z=G,fn=None):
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

# ---------- one function per space ----------
def khasab(): ground("sea"); relief(-.02,.98,1.56,.86,1.15,"rock",1); relief(.62,.42,.34,.75,.5,"rock2",3); box(-.42,.28,0,.72,.52,.09,"sand"); keep(-.48,.36,.42,.30,.26,"mud2",2,door=.09); tower(-.62,.28,.10,.36,"mud2",wins=3); dhow(.22,.24,.62,.35)
def bukha():
    ground("sand"); relief(.1,1.18,1.5,.5,.75,"rock",5); box(0,.10,0,1.54,.2,.078,"sea"); keep(0,.68,.92,.62,.36,"mud2",4,door=.12)
    for sx,sy in ((-1,-1),(1,-1),(1,1)): tower(.44*sx,.68+.29*sy,.12,.46,"mud2",wins=3)
    lathe(-.44,.97,smooth_prof([(.17,G),(.19,G+.10),(.15,G+.34),(.10,G+.52),(.12,G+.56),(.12,G+.62),(.09,G+.62),(0,G+.60)]),"mud2",20); palm(.66,.34); palm(-.68,.30,.5)
def duqm():
    ground("sea"); box(0,.95,0,1.56,.95,.13,"curb")
    for x in (-.42,.30):
        for a in (-.13,.13):
            for y in (.62,.92): rod((x+a,y,.13),(x+a*.8,y,.88),.017,"red",6)
        box(x,.77,.86,.34,.36,.05,"red"); box(x,.50,.90,.06,1.05,.05,"red"); rod((x,.80,.9),(x,.80,1.18),.016,"red",6); rod((x,.80,1.18),(x,.02,.95),.007,"steel",5); rod((x,.80,1.18),(x,1.0,.95),.007,"steel",5); box(x,.22,.60,.10,.05,.05,"yellow"); rod((x,.22,.65),(x,.22,.9),.005,"steel",4)
    cs=["blue","orange","wgreen","red","yellow","teal"]; [box(-.62+.21*i,1.22,.13+.095*k,.19,.10,.09,cs[(i*2+k)%6]) for i in range(7) for k in range(1+(i*5)%3)]
    b=[(-.62,0),(.60,0),(.74,.17),(-.68,.17)]; shape(0,.24,.03,[b],.24,"blue"); box(0,.24,.19,1.3,.25,.012,"red"); box(-.52,.24,.2,.16,.20,.20,"white"); [box(-.28+.2*i,.24,.2,.18,.2,.08+.08*(i%2),cs[i]) for i in range(5)]
def ibri():
    ground("sandpath"); relief(0,1.14,1.5,.58,.80,"rock",9)
    for x,y,k in ((-.55,.62,1),(-.20,.46,1.15),(.18,.60,1.05),(.52,.42,.9),(-.02,.82,.8),(.60,.80,.7)):
        h=.36*k; r=.15*k; lathe(x,y,[(r*1.02,G)]+[(r*(1-(t/8)**2.6*.5)*(1.0 if j else .965),G+h*(t+.12*j)/8) for t in range(8) for j in (0,1)]+[(r*.42,G+h),(0,G+h*1.0)],"mud2",18,False); shape(x,y-r*.99,0,[[(-.022*k,G),(.022*k,G),(.016*k,G+.10*k),(-.016*k,G+.10*k)]],.03,"dark")
    rocks(-.1,.2,.2,4,"rock2")
def yanqul():
    ground("sandpath"); relief(0,.92,1.55,.98,1.25,"rock",12,fn=lambda u,v:.45+1.15*math.exp(-((u-.6)**2)*28)); keep(-.42,.40,.42,.32,.32,"mud2",2,door=.09); tower(-.20,.30,.09,.40,"mud2",wins=3); palm(.20,.28); palm(.42,.36,.55); palm(.62,.22,.6); box(.4,.24,.0,.62,.34,.078,"grass")
def buraimi():
    ground("sand"); box(0,.74,.0,1.44,1.24,.085,"mud"); box(0,.74,.03,1.30,1.10,.062,"sea"); box(0,.74,.03,1.06,.88,.075,"sandpath"); keep(0,.74,.86,.70,.24,"cream",5,door=.12)
    for sx in (-1,1):
        for sy in (-1,1): tower(.43*sx,.74+.35*sy,.125,.36,"cream",wins=3)
    keep(.1,.84,.34,.28,.42,"cream",2); box(0,.24,.04,.16,.34,.055,"wood2"); palm(-.7,.12,.5); palm(.7,.12,.5)
def bidiyah():
    ground("sand"); relief(0,.86,1.56,1.12,.62,"sand",4,False,34); tent(-.40,.34,.56,.34,.26); tent(.34,.30,.44,.30,.22,"cloth",-.15); animal(.0,.20,.55,.4,"cream",False); rod((-.02,.42,G),(.02,.42,.13),.012,"wood"); ball(0,.42,.12,.03,"orange",sub=1)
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
def sur():
    ground("sea"); box(.12,1.06,0,1.32,.76,.10,"sand"); box(-.25,.62,0,.5,.3,.09,"sand"); house(.24,1.16,.34,.3,.26,"white",2,1,"blue"); house(.60,1.10,.28,.3,.36,"white",2,2,"blue")
    lathe(-.52,1.10,[(.13,.02),(.125,.16),(.10,.18),(.075,.70),(.11,.72),(.11,.75),(.06,.75),(.06,.86),(.085,.87),(.05,.93),(0,.97)],"white",18); lathe(-.52,1.10,[(.062,.76),(.062,.85)],"glass",12); [lathe(-.52,1.10,[(.1-.035*(a-.18)/.52+.002,a),(.1-.035*(a+.07-.18)/.52+.002,a+.07)],"red",18) for a in (.28,.46)]
    dhow(.40,.72,.72,.12,.11,False); [rod((.40+dx,.72+dy,.09),(.40+dx*.9,.72+dy*.6,.24),.01,"wood",5) for dx in (-.2,0,.2) for dy in (-.16,.16)]; dhow(-.15,.28,.70,-.2,.06); dhow(.52,.20,.45,.4,.06)
def taqah():
    ground("sand"); box(0,.72,0,1.3,1.1,.10,"grass"); keep(0,.82,.78,.58,.34,"white",3,door=.12); 
    for sx,sy,h in ((-1,-1,.44),(1,-1,.44),(1,1,.56),(-1,1,.50)): tower(.38*sx,.82+.27*sy,.115,h,"white",wins=3)
    keep(.06,.92,.30,.26,.52,"white",2); palm(-.66,.38,.7); palm(.66,.36,.7); palm(.66,1.2,.7); house(-.58,1.2,.24,.24,.2,"cream",1)
def mirbat():
    ground("sea"); box(-.05,1.02,0,1.42,.80,.10,"sand"); relief(.1,1.26,1.4,.34,.55,"rock2",15); keep(-.38,.92,.50,.40,.36,"cream",3,door=.10); tower(-.60,.76,.10,.44,"cream",wins=3); house(.18,.94,.30,.28,.30,"white",2,2,"teal"); house(.50,.90,.28,.28,.24,"cream",2,1,"teal"); dhow(-.36,.32,.62,.1,.06); dhow(.32,.26,.72,-.25,.06); [box(.02,.52-.0,.07,.05,.34,.02,"wood2")]
def salalah():
    ground("grass"); relief(0,1.24,1.56,.42,.62,"leaf",17); box(0,.34,0,1.56,.16,.080,"sandpath")
    for x,y,k in ((-.66,.62,.95),(-.40,.88,1.05),(-.10,.70,.9),(-.62,1.05,.9),(.05,1.02,1),(-.30,.55,.75)): palm(x,y,k)
    for x,y,k in ((.34,.62,1),(.62,.84,.85),(.40,1.0,.8)):          # frankincense trees
        for a in range(5): t=a*1.256; e=(x+.13*k*math.cos(t),y+.13*k*math.sin(t),.30*k+.06); rod((x,y,G-.01),e,.020*k,"rock2",6,.010*k); ball(e[0],e[1],e[2]+.03,.075*k,"leaf",(1,1,.6),1)
    box(.48,.20,G,.42,.20,.12,"wood2"); [rod((.48+a,.20+b,G),(.48+a,.20+b,.40),.008,"wood",5) for a in (-.2,.2) for b in (-.09,.09)]
    for i in range(6): box(.305+.07*i,.18,.40,.07,.30,.014,"red" if i%2 else "sail")
    [ball(.32+.06*(i%6),.14+.06*(i//6),.215,.026,["orange","yellow","wgreen"][i%3],sub=1) for i in range(12)]
def rustaq():
    ground("sandpath"); relief(.1,1.26,1.5,.36,.7,"rock",19); keep(0,.76,1.1,.70,.26,"mud2",6,door=.12); keep(-.08,.88,.62,.46,.50,"mud2",3); tower(.34,.72,.20,.80,"mud2",.9); tower(-.50,.50,.13,.42,"mud2",wins=3); keep(-.30,.96,.24,.24,.70,"mud2",1); palm(.68,.22,.7); palm(-.70,.16,.6)
def barka():
    ground("sand"); box(0,1.3,0,1.56,.24,.079,"sea"); keep(0,.74,.74,.58,.28,"cream",4,door=.13); lathe(-.42,.60,[(.21,G),(.19,.50),(.205,.51),(.205,.56),(.17,.56),(0,.54)],"cream",8,False,math.pi/8); [box(-.42+.185*math.cos(a*.7854),.60+.185*math.sin(a*.7854),.555,.035,.06,.06,"cream",a*.7854) for a in range(8)]; tower(.40,.50,.13,.42,"cream",wins=3); tower(.40,1.0,.13,.42,"cream",wins=3); dhow(.1,1.28,.4,0,.05); palm(.68,.24,.75); palm(-.02,.22,.6); palm(-.68,.24,.65)
def sohar():
    ground("grass"); box(0,.75,0,1.36,1.16,.09,"sandpath"); keep(0,.76,.98,.74,.26,"white",5,door=.14)
    for sx in (-1,0,1):
        for sy in (-1,1):
            if sx or sy>0: tower(.48*sx,.76+.36*sy,.12,.40,"white",wins=3)
    keep(0,.86,.40,.34,.56,"white",3); lathe(0,.86,smooth_prof([(.11,.63),(.12,.67),(.08,.74),(0,.78)]),"teal",16); palm(-.7,.16,.7); palm(.7,.16,.7)
def hamra():
    ground("sandpath"); relief(0,1.05,1.56,.76,1.05,"rock",23)
    for r,(y,z,n) in enumerate(((.34,G,4),(.58,.26,5),(.82,.48,4),(1.02,.70,3))):
        box(0,y+.14,0,1.42-.2*r,.34,z,"mud"); [house(-.56+.14*r+(1.12-.28*r)*i/(n-1),y+random.uniform(.05,.12),.24,.20,random.uniform(.16,.27),["mud2","mud","cream"][(i+r)%3],2,1,z=z) for i in range(n)]
    palm(-.68,.14,.6); palm(-.3,.13,.55); palm(.32,.13,.55); palm(.68,.14,.6)
def bahla():
    ground("sandpath"); box(0,.82,0,1.40,1.06,.14,"terr"); keep(0,.80,1.24,.86,.20,"mud",7,door=.13,z=.14); keep(-.26,.94,.50,.44,.52,"mud",3,z=.14); keep(.30,.98,.38,.36,.42,"mud",2,z=.14)
    tower(-.48,1.08,.13,.86,"mud",.80,.14); tower(.50,1.12,.12,.68,"mud",.8,.14); tower(-.60,.44,.11,.36,"mud",z=.14,wins=3); tower(.60,.44,.11,.40,"mud",z=.14,wins=3); keep(.02,1.12,.20,.2,.76,"mud",1,z=.14); palm(-.72,.12,.6); palm(.70,.12,.65)
def nizwa():
    ground("sandpath"); lathe(-.22,.86,[(.47,G),(.45,.12),(.405,.72),(.425,.74),(.425,.80),(.38,.80),(.38,.74),(0,.74)],"mud2",48); [box(-.22+.405*math.cos(i*math.tau/30),.86+.405*math.sin(i*math.tau/30),.795,.035,.06,.07,"mud2",i*math.tau/30) for i in range(30)]
    [shape(-.22+.425*math.cos(a),.86+.425*math.sin(a),0,[arch(0,.05,.54,.60,.64)],.05,"dark",a+math.pi/2) for a in [-math.pi/2+(i-3)*.42 for i in range(7)]]; rod((-.22,.86,.74),(-.22,.86,1.14),.010,"steel",6); box(-.13,.86,1.03,.18,.008,.10,"red")
    keep(.48,.94,.50,.56,.38,"mud2",3); 
    for i in range(4): x=-.60+.40*i; box(x,.26,G,.36,.22,.20,"cream"); shape(x,.148,0,[arch(0,.24,G,.17,.24)],.02,"dark"); box(x,.10,.275,.36,.12,.012,["red","sail","teal","sail"][i]); [ball(x-.08+.055*k,.12,.10,.022,["orange","wgreen","yellow","red"][(i+k)%4],sub=1) for k in range(4)]
    palm(.70,.52,.6)
def qurum():      # Royal Opera House
    ground("marble"); box(0,.80,0,1.50,1.16,.11,"marble"); z=.11
    for i in range(5): box(0,.19-.035*i+.03,0,.62,.06,.11-.018*i,"stone2")
    box(0,.92,z,1.40,.80,.36,"white"); box(0,1.02,z+.36,1.02,.56,.22,"white"); box(0,1.10,z+.58,.62,.40,.24,"white"); crenel(0,1.10,.60,.38,z+.82,"white",.035); crenel(0,1.02,1.0,.54,z+.58,"white",.035); crenel(0,.92,1.38,.78,z+.36,"white",.035)
    shape(0,.42,0,[[(-.70,z),(.70,z),(.70,z+.31),(-.70,z+.31)]]+[arch(-.6+.133*i,.095,z+.004,z+.15,z+.22,5) for i in range(10) if i not in (4,5)],.03,"stone2"); box(0,.47,z+.30,1.42,.13,.02,"stone2")
    shape(0,.38,0,[[(-.16,z),(.16,z),(.16,z+.52),(-.16,z+.52)],arch(0,.19,z+.004,z+.26,z+.38)],.12,"white"); shape(0,.40,0,[arch(0,.19,z,z+.26,z+.38)],.05,"gold"); shape(0,.385,0,[arch(0,.10,z,z+.14,z+.21)],.05,"wood"); crenel(0,.38,.31,.11,z+.52,"white",.035)
    openings(-.46,.46,.739,z+.40,.13,7,"glass",.5,frame="stone2"); openings(-.26,.26,.899,z+.62,.14,3,"glass",.5,frame="stone2")
    for s in (-1,1): openings(-.3,.3,0,0,0,0) if False else None; palm(s*.62,.20,.6); lamp(s*.38,.12,.34)
def muttrah():
    ground("sea"); box(0,1.0,0,1.56,.86,.11,"curb"); relief(.12,1.26,1.3,.34,.75,"rock",27)
    for i,(w,h,f) in enumerate(((.25,.36,2),(.27,.46,3),(.24,.34,2),(.27,.42,3),(.25,.36,2))): house(-.60+.265*i,.90,w,.28,h,["white","cream"][i%2],3,f,["teal","blue"][i%2],z=.11)
    box(0,.60,.11,1.54,.05,.04,"white"); [lamp(-.66+.22*i,.62,.33) for i in range(7)]; burner(.50,1.20,.95,.52); dhow(-.36,.28,.66,.15,.05); dhow(.36,.24,.55,-.3,.05)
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
def muscat():
    ground("sea"); relief(-.52,.98,.62,.86,.62,"rock",31); relief(.54,.98,.58,.86,.58,"rock",33); box(0,1.0,0,.72,.84,.11,"sandpath")
    keep(-.50,.98,.46,.34,.30,"mud2",3,z=.36); tower(-.68,.88,.11,.42,"mud2",z=.34,wins=3); tower(-.30,.92,.10,.34,"mud2",z=.32,wins=3); keep(.52,1.0,.42,.32,.30,"mud2",3,z=.33); tower(.70,.90,.11,.44,"mud2",z=.32,wins=3); tower(.34,.94,.10,.36,"mud2",z=.30,wins=3)
    for s in (-1,1): keep(s*.17,.74,.12,.16,.40,"white",0,z=.11)
    shape(0,.74,0,[[(-.13,.11),(.13,.11),(.13,.44),(-.13,.44)],arch(0,.17,.115,.27,.36)],.12,"white"); crenel(0,.74,.26,.10,.44,"white",.04); house(0,1.14,.40,.24,.26,"white",3,1,"blue",z=.11); dhow(0,.30,.7,.1,.05); [rod((-.75+.1*i,.60,.06),(-.75+.1*i,.60,.10),.01,"wood",4) for i in range(3)]
def text(x,y,z,size,t,mat,d=.012,bevel=0):
    """raised lettering facing the road, centred on x, standing on z"""
    cu=bpy.data.curves.new("t","FONT"); cu.body=t; cu.size=size; cu.align_x="CENTER"; cu.extrude=d/2; cu.resolution_u=8 if bevel else 1; cu.bevel_depth=bevel; cu.bevel_resolution=2; cu.offset=.03 if bevel else 0
    ob=bpy.data.objects.new("t",cu); scene.collection.objects.link(ob); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    b=bmesh.new(); b.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); Q.take(b,M@T((x,y,z))@R(math.pi/2,4,'X'),mat)
def bus(x,y,z=G):
    box(x,y,z+.012,.34,.12,.10,"yellow"); box(x,y,z+.11,.32,.11,.012,"white"); [box(x-.12+.06*i,y-.062,z+.055,.045,.006,.035,"glass") for i in range(5)]; [rod((x+a,y-.065,z+.024),(x+a,y+.065,z+.024),.022,"black",10) for a in (-.11,.11)]
def disc(x,y,z,r,mat,d=.014): Q.lathe([(r,0),(r,d),(0,d)],20,mat,M@T((x,y,z))@R(math.pi/2,4,'X'),False)
def ghubra():     # stylised: no photo to work from
    ground("grass"); box(0,.30,0,1.5,.5,.085,"sandpath"); Z=.08; h=.48; c="teal"
    house(0,1.04,1.40,.34,h,"white",11,3,c,Z,door=False,win="glass"); [house(s*.56,.74,.28,.42,h-.08,"white",3,2,c,Z,door=False,win="glass") for s in (-1,1)]
    box(0,.82,Z,.34,.16,h+.12,"white"); shape(0,.735,0,[arch(0,.20,Z,Z+.16,Z+.26)],.02,c); box(0,.70,Z+.27,.40,.12,.018,c); [rod((s*.17,.66,Z),(s*.17,.66,Z+.27),.012,"white",8) for s in (-1,1)]
    disc(0,.74,Z+.43,.062,c); disc(0,.727,Z+.43,.046,"white",.006); box(0,.717,Z+.43,.006,.004,.036,"black"); box(.012,.717,Z+.43,.03,.004,.006,"black")
    lathe(0,.82,smooth_prof([(.10,Z+h+.12),(.11,Z+h+.15),(.07,Z+h+.21),(0,Z+h+.25)]),c,16); bus(-.05,.22)
    rod((.36,.40,.08),(.36,.40,.62),.008,"steel",6); box(.43,.40,.53,.14,.006,.08,c); palm(-.70,.34,.55); palm(.70,.34,.55); [box(s*.52,.06,.07,.44,.05,.06,"hedge") for s in (-1,1)]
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
    at(T((4.9,-4.35,.07))@R(-math.pi/2,4,'Z')); box(0,0,0,4.0,2.9,.05,"grass"); box(0,-.95,.0,4.0,.9,.06,"marble"); box(0,.25,.03,3.5,1.3,.09,"marble")
    for s in (-1,1): house(s*1.18,.36,.98,.72,.62,"white",5,2,"blue",z=.12); house(s*1.62,.10,.20,.40,.50,"white",1,2,"blue",z=.12); box(s*1.18,.36,.76,1.04,.78,.03,"gold")
    box(0,.40,.12,1.36,.80,.86,"white"); shape(0,-.01,0,[arch(0,.40,.12,.46,.66)],.03,"blue"); shape(0,-.02,0,[arch(0,.28,.12,.38,.54)],.03,"wood2"); openings(-.62,-.24,0,.40,.30,2,"glass",frame="gold"); openings(.24,.62,0,.40,.30,2,"glass",frame="gold")
    for x in (-.60,-.34,.34,.60): lathe(x,-.20,smooth_prof([(.075,.12),(.06,.16),(.048,.40),(.055,.66),(.10,.84),(.19,.96)]),"blue",20); lathe(x,-.20,smooth_prof([(.108,.835),(.196,.95),(.20,.98),(0,.98)]),"gold",20); lathe(x,-.20,[(.062,.40),(.062,.44),(.05,.45)],"gold",16)
    box(0,.16,.98,1.66,1.30,.07,"white"); box(0,.16,1.05,1.72,1.36,.035,"gold"); box(0,.16,1.085,1.60,1.24,.05,"blue"); [box(s*.78,-.45,.98,.02,.02,.08,"gold") for s in (-1,1)]
    [box(s*1.0,-1.0,.05,1.2,.5,.03,"grass") for s in (-1,1)]; [box(s*1.0,-1.0+d,.07,1.24,.05,.06,"hedge") for s in (-1,1) for d in (-.26,.26)]; lathe(0,-1.0,[(.24,.05),(.24,.12),(.20,.12),(.20,.10),(0,.10)],"marble",20); lathe(0,-1.0,[(.19,.10),(.19,.115),(0,.115)],"sea",20); [palm(x,y,.85) for x in (-1.75,-1.35,-.75,.75,1.35,1.75) for y in (-1.32,)]; [palm(s*1.8,1.1,.9) for s in (-1,1)]
    at(T((-5.2,-4.3,.07))); box(0,0,0,2.7,3.9,.05,"grass"); box(0,0,.02,.66,3.92,.06,"stone2"); box(0,0,.03,.40,3.94,.058,"sea"); box(0,0,.02,2.72,.5,.058,"stone2"); box(0,0,.03,2.74,.26,.056,"sea"); lathe(0,0,[(.52,.05),(.52,.13),(.45,.13),(.45,.10),(0,.10)],"stone2",8,False,math.pi/8); lathe(0,0,[(.44,.10),(.44,.12),(0,.12)],"sea",8,False,math.pi/8); dallah(0,0,1.7,.12); [palm(s*(.58+.55*(i%2)),-1.65+.47*i,1.0) for s in (-1,1) for i in range(8) if i not in (3,4)]
    [box(s*.85,t*1.05,.05,.9,1.3,.03,"leaf") for s in (-1,1) for t in (-1,1)]
    [ (at(T((x,y,.07))), palm(0,0,1.05)) for x,y in ((-6.4,1.2),(-6.4,2.4),(-6.4,3.6),(-6.4,4.8),(6.4,1.2),(6.4,2.4),(6.4,3.6),(6.4,4.8),(-6.4,6.4),(6.4,6.4),(-3.2,6.5),(0,6.55),(3.2,6.5))]
    cycles(); ob=Q.object("Palace"); bake(ob,2048); obs=[ob]
elif PART=="hajar":
    b=bmesh.new(); NS,NR=300,22; g=[]
    for j in range(NR):
        row=[]
        for i in range(NS):
            a=i*math.tau/NS; r=46+j*2; p=Vector((math.cos(a)*r,math.sin(a)*r,0)); f=math.sin(math.pi*min(1,j/(NR-1)*1.05))
            n=noise.ridged_multi_fractal(p*.075,1.0,2.1,6,1.0,2.0); lo=.5+.5*noise.noise(p*.03+Vector((9,2,0)))
            row.append(b.verts.new((p.x,p.y,-1.6+f*(n*4.2*(.35+lo)))))
        g.append(row)
    for j in range(NR-1):
        for i in range(NS): b.faces.new((g[j][i],g[j+1][i],g[j+1][(i+1)%NS],g[j][(i+1)%NS]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); obs.append(mesh_obj("Hajar",b,[plain("rock",(.33,.22,.15),1)]))
    for f in obs[0].data.polygons: f.use_smooth=True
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
    at(I); G=0; house(0,0,.25,.21,.17,"white",2,1,"wood2",0,True); box(.06,.03,.17,.10,.10,.07,"white"); small("House"); Q=Build()
    box(0,0,0,1.15,.35,.02,"marble"); house(0,.04,.34,.24,.40,"white",3,3,"gold",.02,True,win="glass"); [house(s*.30,.05,.26,.20,.27,"white",3,2,"gold",.02,True,win="glass") for s in (-1,1)]; lathe(0,.04,smooth_prof([(.10,.44),(.11,.48),(.07,.55),(0,.60)]),"gold",18); [lathe(s*.30,.05,smooth_prof([(.06,.31),(.066,.34),(.04,.38),(0,.41)]),"teal",14) for s in (-1,1)]; box(0,-.12,.012,.60,.07,.012,"sea"); small("Resort")
    # die, as approved in the preview
    d=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"die_part.txt")).read(); exec(d,globals()); obs.append(die)
if props:
    import json; json.dump([[n]+[round(v,3) for v in r] for n,*r in props],open(os.path.join(OUT,f"props-{PART}.json"),"w"))
export({"0":"side0","1":"side1","2":"side2","3":"side3"}.get(PART,PART),obs,export_animations=False)
