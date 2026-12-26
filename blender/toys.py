"""Toys and flowers. Usage: Blender -b -P toys.py -- [name ...]   Units are board units: a standing person is about .55 tall."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *
from math import sin, cos, pi, tau
X,Y,Z='X','Y','Z'; BLK=(.012,.012,.014); GLD="D9A53A"; RED="B8161C"; WHT="F3EFE6"; GRN="146B3A"; ALL={}
def piece(f): ALL[f.__name__]=f; return f
rx=lambda a:R(a,4,X); ry=lambda a:R(a,4,Y); rz=lambda a:R(a,4,Z)
def eyes(p,x,y,z,r,white=True):
    for s in (-1,1):
        if white: p.ball((s*x,y,z),(r,r*.6,r),"paint",WHT); p.ball((s*x*.97,y-r*.42,z),(r*.55,r*.35,r*.6),"paint",BLK); p.ball((s*x*.97+r*.2,y-r*.76,z+r*.25),r*.16,"glow",WHT)
        else: p.ball((s*x,y,z),(r,r*.6,r*1.1),"paint",BLK); p.ball((s*x+r*.3,y-r*.5,z+r*.4),r*.28,"glow",WHT)
def text_star(p,c,r,col,M=I,d=.01,n=5,k=.42): p.plate([((r if i%2==0 else r*k)*sin(i*pi/n),(r if i%2==0 else r*k)*cos(i*pi/n)) for i in range(2*n)],d,"paint",col,T(c)@M)
# ---------- toys ----------
@piece
def teddy():
    p=Part(); B="9A5B2A"; L="E2B57C"; p.ball((0,0,.20),(.135,.115,.150),"matte",B); p.ball((0,-.040,.19),(.095,.09,.110),"matte",L); p.ball((0,-.01,.405),(.125,.112,.112),"matte",B); p.ball((0,-.095,.375),(.055,.05,.044),"matte",L); p.ball((0,-.142,.392),(.020,.014,.014),"paint",BLK); eyes(p,.046,-.105,.425,.016,False)
    for s in (-1,1): p.ball((s*.098,.0,.492),(.046,.028,.046),"matte",B); p.ball((s*.098,-.018,.492),(.029,.018,.029),"matte",L); p.ball((s*.150,-.045,.245),(.050,.050,.095),"matte",B,rot=rz(s*.2)@ry(-s*.7)); p.ball((s*.095,-.10,.075),(.060,.105,.060),"matte",B); p.ball((s*.098,-.196,.078),(.042,.014,.044),"matte",L); p.ball((s*.045,-.105,.298),(.045,.022,.032),"paint",RED,rot=ry(s*.3))
    p.ball((0,-.115,.298),(.018,.018,.018),"paint",RED); p.tube([(.092*cos(a),-.008+.084*sin(a),.306) for a in np.linspace(0,tau,25)],.012,"paint",RED); p.tube([(-.02,-.147,.362),(0,-.150,.355),(.02,-.147,.362)],.004,"matte",BLK,6); return [p]
@piece
def duck():
    p=Part(); C="F7C410"; p.ball((0,.02,.15),(.165,.215,.150),"paint",C,u=28,v=18); p.ball((0,-.10,.345),(.115,.112,.112),"paint",C,u=26,v=16); p.ball((0,-.05,.25),(.095,.095,.085),"paint",C); p.ball((0,-.215,.325),(.062,.060,.019),"paint","F07A12"); p.ball((0,-.205,.308),(.050,.050,.014),"paint","C9540A"); eyes(p,.052,-.190,.378,.021,False)
    for s in (-1,1): p.ball((s*.155,.04,.175),(.035,.130,.080),"paint","F2B705",rot=rx(-.25)@rz(-s*.1))
    p.ball((0,.225,.235),(.055,.075,.055),"paint",C,rot=rx(.8)); p.tube([(.03,-.10,.448),(.0,-.115,.485),(-.03,-.09,.500)],[.014,.010,.003],"paint",C); return [p]
@piece
def robot():
    p=Part(); C="2C7DA0"; G=(.6,.62,.64); p.box((0,0,.245),(.22,.15,.20),"paint",C,bevel=.025); p.box((0,-.076,.255),(.15,.012,.11),"paint","E9EEF0",bevel=.004); [p.cyl((x,-.082,.285),(x,-.092,.285),.013,"glow",c) for x,c in ((-.045,"E03A2E"),(0,"F2B705"),(.045,"2FB45A"))]; p.box((0,-.084,.235),(.10,.006,.030),"matte",BLK); [p.box((-.04+i*.02,-.089,.225+.005*(i%3)),(.010,.004,.010+.010*(i%3)),"glow","5CF08A") for i in range(5)]
    p.cyl((0,0,.34),(0,0,.375),.035,"shine",G); p.box((0,0,.435),(.185,.145,.125),"paint",C,bevel=.03); p.box((0,-.070,.440),(.145,.02,.075),"glass",(.01,.02,.03),bevel=.012); [p.cyl((s*.036,-.078,.445),(s*.036,-.088,.445),.021,"glow","7FE9FF") for s in (-1,1)]; p.cyl((0,0,.495),(0,0,.545),.006,"shine",G); p.ball((0,0,.555),.017,"glow","E03A2E")
    for s in (-1,1): p.cyl((s*.092,0,.435),(s*.115,0,.435),.030,"shine",G); p.ball((s*.128,0,.315),.032,"shine",G); p.tube([(s*.130,0,.31),(s*.158,-.01,.25),(s*.150,-.045,.195)],.016,"shine",G); p.box((s*.150,-.055,.175),(.045,.050,.035),"paint","F07A12",bevel=.010); [p.box((s*.150+q*.016,-.085,.160),(.012,.030,.030),"paint","F07A12",bevel=.004) for q in (-1,1)]; p.cyl((s*.055,0,.15),(s*.055,0,.065),.027,"shine",G); p.box((s*.058,-.018,.035),(.085,.140,.065),"paint","1C5A75",bevel=.018)
    return [p]
@piece
def rocket():
    p=Part(); prof=smooth_prof([(.045,.09),(.085,.13),(.110,.24),(.108,.34),(.080,.45),(.040,.53),(0,.575)],5); lo=[q for q in prof if q[1]<=.435]; hi=[q for q in prof if q[1]>=.425]; p.lathe([(0,.09)]+lo,"paint",WHT,n=32); p.lathe([(r*1.015,z) for r,z in hi],"paint",RED,n=32); p.lathe([(.111,.225),(.114,.232),(.114,.252),(.111,.26)],"paint",RED,n=32); p.lathe([(.030,.09),(.050,.055),(.046,.055),(.026,.09)],"shine",(.4,.4,.42)); 
    for M in (T((0,-.103,.345))@rx(pi/2+.06),): p.lathe([(0,.0),(.040,.0),(.044,.008),(.036,.016),(.032,.010)],"shine",(.8,.65,.3),M); p.lathe([(.034,.009),(.02,.016),(0,.018)],"glass",(.03,.16,.28),M)
    for i in range(3): p.plate([(.085,.20),(.165,.10),(.175,.0),(.150,.0),(.095,.085),(.08,.12)],.018,"paint",RED,rz(i*tau/3+pi/6),bevel=.004)
    f=Part("spinflame"); f.lathe(smooth_prof([(.030,.075),(.042,.055),(.026,.025),(0,.0)],4),"glow","FF9A1F",n=10); f.lathe(smooth_prof([(.018,.075),(.024,.05),(0,.018)],4),"glow","FFE36B",n=10); return [p,f]
@piece
def train():
    p=Part(); C=GRN; p.box((0,.02,.105),(.150,.440,.035),"paint",RED,bevel=.008); M=T((0,.05,.205))@rx(pi/2); p.lathe([(0,.0),(.078,.0),(.080,.01),(.080,.225),(.074,.24),(0,.245)],"paint",C,M,n=28); [p.lathe([(.081,z),(.084,z+.003),(.084,z+.013),(.081,z+.016)],"shine",(.8,.55,.2),M,n=28) for z in (.03,.12,.20)]; p.cyl((0,-.194,.205),(0,-.201,.205),.058,"matte",BLK); p.ball((0,-.200,.205),(.016,.012,.016),"shine",(.8,.55,.2))
    p.lathe([(.022,.27),(.020,.34),(.036,.375),(.038,.385),(.026,.385),(.022,.36)],"paint",BLK,T((0,-.13,0))); p.lathe(smooth_prof([(.028,.275),(.028,.295),(.018,.312),(0,.318)],3),"shine",(.8,.55,.2),T((0,-.04,0))); p.box((0,.145,.235),(.155,.155,.235),"paint",C,bevel=.008); p.box((0,.145,.365),(.185,.195,.022),"paint",RED,bevel=.008)
    for s in (-1,1): p.box((s*.078,.145,.285),(.004,.085,.080),"glass",(.02,.05,.07)); p.box((s*.045,.066,.290),(.040,.004,.060),"glass",(.02,.05,.07)); p.tube([(s*.088,-.13,.075),(s*.088,.17,.075)],.008,"shine",(.6,.6,.62))
    p.plate([(-.085,.03),(.085,.03),(.06,.105),(-.06,.105)],.035,"paint",RED,T((0,-.215,0))@rx(-.35)); p.lathe([(0,0),(.022,0),(.024,.03),(.018,.034),(0,.030)],"glow","FFF2C0",T((0,-.17,.300))@rx(pi/2)); o=[p]
    for i,(y,r) in enumerate(((-.12,.042),(-.01,.042),(.135,.062))): w=Part(f"wheel{i}",(0,y,r)); M=T((0,y,r))@ry(pi/2); [ (w.lathe([(r*.72,z),(r,z),(r,z+.02),(r*.72,z+.02)],"paint",BLK,M,n=22), w.lathe([(0,z+.004),(r*.72,z+.004),(r*.72,z+.016),(0,z+.016)],"paint",RED,M,n=22), w.lathe([(0,z-.004),(r*.22,z-.004),(r*.22,z+.024),(0,z+.024)],"shine",(.8,.55,.2),M,n=10), w.box((0,y,r),(.0,0,0),"matte",BLK)) for z in (-.088,.068)]; w.F=[f for f in w.F]; o.append(w)
    return o
@piece
def plane():
    p=Part(); C="E8E4DA"; M=T((0,.22,.22))@rx(pi/2); p.lathe(smooth_prof([(.0,-.10),(.022,-.09),(.040,0),(.062,.14),(.070,.28),(.066,.40),(.050,.46),(0,.475)],4),"paint",C,M,n=26); p.lathe([(.0665,.395),(.069,.40),(.053,.462),(.050,.461)],"paint",RED,M,n=26); p.box((0,-.045,.255),(.62,.115,.016),"paint",RED,bevel=.007); p.box((0,-.045,.255),(.625,.030,.019),"paint",WHT,bevel=.005); p.box((0,.285,.235),(.235,.070,.012),"paint",RED,bevel=.005); p.plate([(-.0,.0),(.10,.0),(.075,.115),(.035,.115)],.012,"paint",RED,T((0,.235,.235))@rz(pi/2),bevel=.003); p.plate([(.0,.02),(.09,.02),(.082,.050),(.012,.050)],.014,"paint",WHT,T((0,.235,.235))@rz(pi/2))
    p.ball((0,.00,.285),(.040,.075,.040),"glass",(.03,.10,.14)); [ (p.tube([(s*.035,-.10,.17),(s*.085,-.115,.07)],.008,"shine",(.6,.6,.62)), p.cyl((s*.078,-.115,.045),(s*.100,-.115,.045),.040,"matte",BLK), p.cyl((s*.076,-.115,.045),(s*.102,-.115,.045),.018,"shine",(.6,.6,.62))) for s in (-1,1)]; p.tube([(0,.24,.19),(0,.29,.14)],.006,"shine",(.6,.6,.62)); p.ball((0,.295,.13),.016,"matte",BLK)
    q=Part("spinprop",(0,-.262,.22)); q.ball((0,-.262,.22),(.022,.030,.022),"shine",(.8,.55,.2)); [q.box((s*.075,-.262,.22),(.130,.006,.026),"paint",BLK,bevel=.002,rot=I) for s in (-1,1)]; return [p,q]
@piece
def helicopter():
    p=Part(); C="0F5E9C"; p.ball((0,-.05,.235),(.105,.165,.105),"paint",C,u=28,v=18); p.ball((0,-.115,.250),(.088,.120,.085),"glass",(.03,.10,.14)); p.tube([(0,.06,.255),(0,.20,.275),(0,.34,.285)],[.062,.030,.018],"paint",C,14); p.plate([(0,0),(.05,.0),(.075,.095),(.035,.095)],.010,"paint",RED,T((0,.305,.285))@rz(pi/2)); p.box((0,.32,.285),(.13,.035,.008),"paint",RED,bevel=.003); p.box((0,-.02,.165),(.14,.24,.020),"paint",RED,bevel=.008); p.cyl((0,-.03,.33),(0,-.03,.375),.013,"shine",(.6,.6,.62))
    for s in (-1,1): p.tube([(s*.088,-.23,.045),(s*.088,-.19,.022),(s*.088,.13,.022)],.009,"shine",(.6,.6,.62)); [p.tube([(s*.045,y,.16),(s*.088,y,.022)],.007,"shine",(.6,.6,.62)) for y in (-.11,.06)]
    q=Part("spinrotor",(0,-.03,.385)); q.ball((0,-.03,.383),(.024,.024,.014),"shine",(.6,.6,.62)); [q.box((0,-.03,.385),(.58,.032,.006),"paint",BLK,bevel=.002,rot=rz(a)) for a in (0,pi/2)]; t=Part("spintail",(.016,.345,.33)); [t.box((.016,.345,.33),(.004,.105,.014),"paint",BLK,rot=rx(a)) for a in (0,pi/2)]; return [p,q,t]
@piece
def dhow():
    p=Part(); b=bmesh.new(); G=[]; n=22 # a hull lofted from stern to a tall raked bow
    for i in range(n+1):
        u=i/n; y=.27-.54*u; w=.105*(1-abs(2*u-.85)**2.6*.62 if u<.92 else .30*(1-u)/.08); w=max(w,.004); top=.150+.10*abs(u-.42)**1.7*2.2; keel=.02+.12*max(0,u-.72)**1.5*4; G.append([b.verts.new((w*x,y,keel+(top-keel)*z)) for x,z in ((-1,1),(-.97,.72),(-.80,.40),(-.45,.12),(0,0),(.45,.12),(.80,.40),(.97,.72),(1,1))])
    for A,B in zip(G,G[1:]): [b.faces.new((A[j],A[j+1],B[j+1],B[j])) for j in range(8)]
    b.faces.new(G[0]); 
    for A,B in zip(G[1:-2],G[2:-1]): z=.118; k=[b.verts.new((v.co.x*.9,v.co.y,z+max(0,(v.co.z-.17)*.5))) for v in (A[0],A[8],B[8],B[0])]; b.faces.new(k)
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); p.add(b,"matte","7A4119",angle=30)
    for s in (0,8): p.tube([(g[s].co if False else (0,0,0)) for g in ()] or [(0,0,0),(0,0,.0001)],.0001,"matte","7A4119",3); 
    rail=[]; 
    for sgn in (-1,1): pts=[]; [pts.append((sgn*max(.004,.105*(1-abs(2*(i/n)-.85)**2.6*.62 if i/n<.92 else .30*(1-i/n)/.08)),.27-.54*i/n,.150+.10*abs(i/n-.42)**1.7*2.2)) for i in range(n+1)]; p.tube(pts,.008,"paint","E9DDBF",6); p.tube([(x*1.005,y,z-.028) for x,y,z in pts],.005,"paint","1F7A78",6)
    p.tube([(0,-.27,.17),(0,-.33,.235),(0,-.345,.275)],[.014,.010,.006],"matte","5A2E10"); p.box((0,.19,.165),(.13,.12,.075),"matte","8E5122",bevel=.008); p.box((0,.19,.207),(.155,.145,.012),"paint","E9DDBF",bevel=.004); p.tube([(0,-.03,.10),(0,-.055,.56)],[.012,.008],"matte","5A2E10"); p.tube([(0,-.30,.265),(0,-.05,.475),(0,.17,.60)],.008,"matte","5A2E10")
    b=bmesh.new(); G=[]; A,Bq,Cq=Vector((0,-.29,.262)),Vector((0,.165,.592)),Vector((0,.155,.225)) # one full lateen sail
    for i in range(13):
        r=[]
        for j in range(13-i): u,v=i/12,j/12; q=A*(1-u-v)+Bq*u+Cq*v; bel=27*u*v*(1-u-v); r.append(b.verts.new(q+Vector((.075*bel+.004,0,0))))
        G.append(r)
    for i in range(12):
        for j in range(12-i):
            b.faces.new((G[i][j],G[i+1][j],G[i][j+1])); 
            if j<11-i: b.faces.new((G[i+1][j],G[i+1][j+1],G[i][j+1]))
    d=b.copy(); bmesh.ops.reverse_faces(d,faces=d.faces[:]); bmesh.ops.translate(d,vec=(-.004,0,0),verts=d.verts[:]); p.add(b,"matte","F4ECD8"); p.add(d,"matte","EFE4CB")
    p.plate([(0,0),(.075,.0),(.075,.045),(0,.045)],.004,"matte",WHT,T((0,-.055,.555))@rz(pi/2)); p.plate([(0,0),(.022,.0),(.022,.045),(0,.045)],.005,"matte",RED,T((0,-.055,.555))@rz(pi/2)); p.plate([(.022,.015),(.075,.015),(.075,.030),(.022,.030)],.005,"matte",RED,T((0,-.055,.555))@rz(pi/2)); p.plate([(.022,.0),(.075,.0),(.075,.015),(.022,.015)],.005,"matte",GRN,T((0,-.055,.555))@rz(pi/2)); return [p]
@piece
def football():
    r=.20; c=Vector((0,0,r)); ph=(1+5**.5)/2; M=T(c)@rx(.5)@rz(.3); p=Part("wheelball",c); p.ball((0,0,r),r*.985,"matte",(.10,.10,.11),u=32,v=20)
    ico=[Vector(v).normalized() for v in [(0,s,t*ph) for s in (-1,1) for t in (-1,1)]+[(s,t*ph,0) for s in (-1,1) for t in (-1,1)]+[(t*ph,0,s) for s in (-1,1) for t in (-1,1)]]; near=lambda a,b:.1<(a-b).length<1.1
    third=lambda a,b:a*2/3+b/3; F=[([third(a,q) for q in ico if near(a,q)],BLK) for a in ico]+[([third(x,y) for x in t3 for y in t3 if x is not y],WHT) for t3 in [(a,q,w) for i,a in enumerate(ico) for j,q in enumerate(ico[i+1:],i+1) for w in ico[j+1:] if near(a,q) and near(q,w) and near(a,w)]]
    for pts,col in F:
        m=sum(pts,Vector())/len(pts); n=m.normalized(); x=(pts[0]-m).normalized(); y=n.cross(x); pts=sorted(pts,key=lambda v:math.atan2((v-m).dot(y),(v-m).dot(x))); b=bmesh.new(); V=[b.verts.new(m+(v-m)*.965) for v in pts]; o=b.verts.new(m)
        for k in range(len(V)): b.faces.new((o,V[k],V[(k+1)%len(V)]))
        bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=5,use_grid_fill=True)
        for v in b.verts: v.co=v.co.normalized()*r
        p.add(b,"paint",col,M)
    return [Part("body").ball((0,0,r),.02,"matte",BLK),p]
@piece
def spinningtop():
    p=Part("spintop",(0,0,.2)); pr=smooth_prof([(.0,.0),(.010,.02),(.030,.07),(.105,.16),(.175,.235),(.185,.262),(.170,.285),(.095,.325),(.035,.350),(.020,.375)],5); cols=[GLD,"146B3A",WHT,RED,GLD,"1F6D8C",RED,WHT,GRN]; k=len(pr)//9+1
    for i in range(0,len(pr)-1,k): p.lathe(pr[i:i+k+1],"paint",cols[(i//k)%9],n=36)
    p.lathe(smooth_prof([(.016,.37),(.014,.43),(.026,.455),(.026,.472),(0,.485)],3),"shine",(.8,.55,.2)); [text_star(p,(.145*sin(a),-.145*cos(a),.297),.018,GLD,rz(a)@rx(-1.05),n=8,k=.7) for a in np.linspace(0,tau,8,endpoint=False)]; return [p]
@piece
def dinosaur():
    p=Part(); C="3E9B4F"; L="CFE3A0"; p.ball((0,.03,.22),(.105,.155,.125),"matte",C,rot=rx(.35)); p.ball((0,-.03,.205),(.080,.110,.105),"matte",L,rot=rx(.35)); p.tube([(0,-.05,.27),(0,-.085,.36),(0,-.10,.42)],[.080,.068,.066],"matte",C,16); p.ball((0,-.135,.450),(.075,.105,.065),"matte",C); p.ball((0,-.150,.420),(.062,.090,.035),"matte",L); p.tube([(0,.13,.19),(0,.24,.11),(0,.34,.075),(0,.42,.11)],[.080,.052,.028,.006],"matte",C,16); eyes(p,.055,-.165,.490,.020)
    for s in (-1,1): p.ball((s*.075,.045,.115),(.052,.080,.085),"matte",C); p.ball((s*.080,.0,.025),(.040,.070,.026),"matte",C); [p.ball((s*.080+q*.022,-.062,.018),(.009,.014,.010),"paint",WHT) for q in (-1,0,1)]; p.tube([(s*.075,-.095,.285),(s*.095,-.150,.260),(s*.085,-.180,.275)],[.024,.018,.010],"matte",C); p.ball((s*.022,-.232,.468),.006,"matte",BLK)
    [p.box((x,-.225,.425),(.012,.008,.018),"paint",WHT,bevel=.003) for x in (-.03,-.01,.01,.03)]
    for i,(y,z,r) in enumerate(((-.075,.525,.030),(-.03,.475,.038),(.01,.415,.046),(.07,.365,.052),(.135,.300,.050),(.20,.215,.042),(.27,.145,.032),(.335,.110,.022))): p.plate([(-r*.8,-r*.4),(r*.8,-r*.4),(0,r)],.016,"paint","F07A12",T((0,y,z))@rz(pi/2)@ry(-.35+.09*i),bevel=.003)
    [p.ball((s*(.092+.006*(i%2)),y,z),(.012,.018,.018),"matte","2C7A3B") for s in (-1,1) for i,(y,z) in enumerate(((.02,.30),(.08,.27),(.05,.22),(.12,.21)))]; return [p]
@piece
def tophat():
    p=Part(); p.lathe(smooth_prof([(.0,.055),(.12,.055),(.215,.050),(.245,.072),(.250,.085),(.242,.086),(.205,.066),(.150,.068)],4)+smooth_prof([(.145,.075),(.138,.18),(.142,.30),(.158,.385),(.152,.396),(.10,.400),(.0,.400)],4),"matte",(.018,.018,.022),n=44,angle=50); p.lathe([(.1465,.078),(.147,.079),(.1405,.135),(.1395,.136)],"paint",RED,n=44); p.lathe([(.243,.084),(.253,.086),(.250,.090),(.243,.090)],"shine",(.8,.55,.2),n=44)
    p.box((.143,-.0,.108),(.012,.055,.050),"shine",(.8,.55,.2),bevel=.004,rot=I); p.box((.147,-.0,.108),(.012,.035,.030),"paint",RED); M=T((0,0,-.035)); p.V=[M@v for v in p.V]; return [p]
@piece
def rockinghorse():
    p=Part(); W="C98A48"; D="7A4119"
    for s in (-1,1): p.tube([(s*.075,.30*sin(a),.36-.35*cos(a)) for a in np.linspace(-.95,.95,20)],.014,"paint",RED,8); [p.tube([(s*.050,y*.75,.22),(s*.075,y,.062+abs(y)*.10)],[.024,.017],"matte",W) for y in (-.14,.14)]
    [p.tube([(-.075,y,z),(.075,y,z)],.010,"paint",GLD) for y,z in ((-.22,.105),(.22,.105))]; p.ball((0,0,.265),(.075,.170,.075),"matte",W); p.tube([(0,-.11,.28),(0,-.175,.38),(0,-.195,.44)],[.062,.050,.042],"matte",W,16); p.tube([(0,-.185,.455),(0,-.25,.420),(0,-.285,.392)],[.046,.036,.030],"matte",W,16); eyes(p,.036,-.215,.455,.012,False)
    [p.ball((s*.026,-.165,.500),(.012,.010,.026),"matte",W) for s in (-1,1)]; [p.ball((0,-.125+.004*i*i-.018*i+.03,.48-.030*i),(.018,.032,.026),"matte",D) for i in range(6)]; p.tube([(0,.155,.30),(0,.215,.29),(0,.235,.19)],[.022,.028,.006],"matte",D); p.ball((0,.01,.318),(.066,.082,.030),"paint",RED); p.ball((0,.065,.345),(.052,.016,.026),"paint",RED); p.tube([(.040*cos(a),-.262+.0*a,.408+.040*sin(a)) for a in np.linspace(0,tau,16)],.005,"paint",RED,6); p.tube([(-.095,-.165,.40),(.095,-.165,.40)],.009,"paint",GLD); p.tube([(.077*cos(a),-.055,.265+.077*sin(a)) for a in np.linspace(0,tau,20)],.007,"paint",GLD,6); return [p]
@piece
def skateboard():
    p=Part(); b=bmesh.new(); G=[]
    for i in range(25):
        u=sin((i/24-.5)*pi); y=.32*u; z=.105+.05*max(0,abs(u)-.72)**1.4*5; w=max(.012,.082*(1-(max(0,abs(u)-.72)/.302)**2)**.5); G.append([b.verts.new((w*x,y,z+.010*(x*w/.082)**2)) for x in np.linspace(-1,1,7)])
    for A,B in zip(G,G[1:]): [b.faces.new((A[j],A[j+1],B[j+1],B[j])) for j in range(6)]
    t=b.copy(); r=bmesh.ops.extrude_face_region(b,geom=b.faces[:]); bmesh.ops.translate(b,vec=(0,0,.012),verts=[v for v in r["geom"] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); p.add(b,"paint","E0560F"); bmesh.ops.translate(t,vec=(0,0,.0135),verts=t.verts[:]); bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); t.normal_update(); t.faces.ensure_lookup_table(); 
    if t.faces[60].normal.z<0: bmesh.ops.reverse_faces(t,faces=t.faces[:])
    p.add(t,"matte",(.03,.03,.034)); text_star(p,(0,0,.1225),.06,GLD,rx(-pi/2),.004); o=[p]
    for i,y in enumerate((-.19,.19)):
        p.box((0,y,.088),(.05,.07,.02),"shine",(.6,.6,.62),bevel=.005); p.cyl((-.075,y,.045),(.075,y,.045),.010,"shine",(.6,.6,.62)); p.box((0,y,.062),(.045,.03,.045),"shine",(.6,.6,.62),bevel=.006); w=Part(f"wheel{i}",(0,y,.036)); M=T((0,y,.036))@ry(pi/2); [ (w.lathe([(0,z),(.022,z),(.036,z+.008),(.036,z+.030),(.022,z+.038),(0,z+.038)],"paint","18A0A6",M,n=18),w.lathe([(0,z-.002),(.012,z-.002),(.012,z+.040),(0,z+.040)],"shine",(.7,.7,.7),M,n=8)) for z in (-.098,.060)]; o.append(w)
    return o
@piece
def blocks():
    p=Part(); rz_=[(0,0,.09,.18,"B8161C",.12),(.012,.0,.255,.15,"1F6D8C",-.25),(-.008,0,.395,.13,"F2B705",.35)]
    for k,(x,y,z,s,c,a) in enumerate(rz_):
        M=T((x,y,z))@rz(a); p.box((x,y,z),(s,s,s),"paint",c,bevel=.012,rot=rz(a))
        for q in range(4):
            F=M@rz(q*pi/2)@T((0,-s/2-.001,0)); p.plate([(-s*.36,-s*.36),(s*.36,-s*.36),(s*.36,s*.36),(-s*.36,s*.36)],.006,"paint",WHT,F)
            j=(q+k)%4; g=F@T((0,-.004,0)); r=s*.27
            if j==0: text_star(p,(0,0,0),r*1.05,c,g,.006)
            elif j==1: p.lathe([(r*.62,-.003),(r*.62,.003),(r,.003),(r,-.003)],"paint",c,g@rx(pi/2),n=24)
            elif j==2: p.plate([(-r,-r*.85),(r,-r*.85),(0,r)],.006,"paint",c,g)
            else: p.plate([(r*1.1*(16*sin(a)**3)/17,r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in np.linspace(0,tau,28,endpoint=False)],.006,"paint",c,g)
    return [p]
@piece
def drum():
    p=Part(); p.lathe([(.0,.03),(.165,.03),(.165,.27),(.0,.27)],"paint",RED,n=40); p.lathe([(0,.272),(.150,.272),(.160,.268)],"matte",WHT,n=40); [p.lathe([(.164,z),(.180,z),(.183,z+.012),(.180,z+.028),(.164,z+.028)],"shine",(.8,.55,.2),n=40) for z in (.022,.252)]; pts=[(.172*cos(i*tau/16),.172*sin(i*tau/16),.050 if i%2 else .252) for i in range(17)]; p.tube(pts,.005,"paint",WHT,6)
    [(p.tube([(s*.13,-.11*s,.300),(-s*.09,.09*s+.02,.345)],.009,"matte","C98A48"),p.ball((-s*.095,.095*s+.02,.346),(.019,.019,.017),"matte","C98A48")) for s in (-1,1)]; return [p]
# ---------- flowers: each grows from a small painted Omani pot ----------
def pot(p,col="B0532A",band=GLD,r=.105,h=.135):
    p.lathe(smooth_prof([(.0,0),(r*.62,0),(r*.70,.008),(r*.95,h*.45),(r*.98,h*.70),(r*.86,h*.90),(r*1.0,h),(r*.98,h*1.06),(r*.80,h*1.02)],4),"matte",col,n=36,angle=60); p.lathe([(0,h*.93),(r*.86,h*.94)],"matte","3A2415",n=24); p.lathe([(r*.965,h*.42),(r*.99,h*.44),(r*1.015,h*.70),(r*.985,h*.72)],"paint",band,n=36)
    for i in range(12): a=i*tau/12; text_star(p,(r*1.012*sin(a),-r*1.012*cos(a),h*.57),r*.13,col,rz(a),.006,4,.5)
def leaf(p,at,yaw,l,w,col="2E7D32",up=.5,droop=.9,mat="matte",cup=.25,tip=1.0,n=9,twist=0):
    """one curved leaf or petal growing from a point"""
    b=bmesh.new(); G=[]; pos=Vector((0,0,0)); a=up
    for i in range(n+1):
        t=i/n; ww=w*(sin(pi*min(1,t**.8*(1/(1+.0)) ))**.75 if tip>=1 else (sin(pi*(t*.5+.0))**.6*(1-max(0,t-.82)**2*18*tip))); ww=max(ww,.0008); d=Vector((0,-cos(a),sin(a))); nn=Vector((0,sin(a),cos(a))); G.append([b.verts.new(pos+Vector((x*ww,0,0))+nn*(cup*ww*x*x)) for x in (-1,-.5,0,.5,1)]); pos=pos+d*(l/n); a-=droop/n
    for A,B in zip(G,G[1:]): [b.faces.new((A[j],A[j+1],B[j+1],B[j])) for j in range(4)]
    d=b.copy(); bmesh.ops.reverse_faces(d,faces=d.faces[:]); bmesh.ops.translate(d,vec=(0,0,-.0012),verts=d.verts[:]); M=T(at)@rz(yaw)@(ry(twist) if twist else I); p.add(b,mat,col,M,angle=80); p.add(d,mat,col,M,angle=80)
def stem(p,pts,r=.009,col="3F7F2F"): p.tube(pts,r if hasattr(r,"__len__") else [r]*len(pts),"matte",col,8)
def tilt(f,at,M): # build on a scratch part, then place it
    q=Part(); f(q); q.V=[T(at)@M@v for v in q.V]; return q
def join(p,q): o=len(p.V); p.V+=q.V; p.F+=[[o+i for i in f] for f in q.F]; p.K+=q.K
def flower(p,at,M,f): join(p,tilt(f,at,M))
def rose_head(c1,c2,s=1):
    def f(q):
        q.ball((0,0,.035*s),(.030*s,.030*s,.045*s),"matte",c2)
        for ring,(n,l,w,up,dr,z) in enumerate(((4,.060,.032,1.55,-.45,.0),(5,.075,.042,1.40,-.10,.0),(6,.088,.050,1.10,.25,-.004),(7,.100,.055,.70,.75,-.010))): [leaf(q,(.012*ring*.4*s*sin(a),-.012*ring*.4*s*cos(a),z*s),a,l*s,w*s,tuple(np.array(C_(c2))*(1-ring/3)+np.array(C_(c1))*(ring/3)),up,dr,cup=.55,tip=.4) for a in [i*tau/n+ring*.5 for i in range(n)]]
        [leaf(q,(0,0,-.012*s),i*tau/5,.07*s,.012*s,"2E6B2A",.15,.6) for i in range(5)]
    return f
@piece
def rose():
    p=Part(); pot(p); stem(p,[(0,0,.13),(.01,0,.24),(0,-.01,.36)]); flower(p,(0,-.012,.372),rx(.35),rose_head("F27BA5","C21F58",1.25)); stem(p,[(0,0,.16),(-.06,.02,.24),(-.10,.02,.29)],.007); flower(p,(-.105,.02,.295),rx(.3)@ry(-.5),rose_head("F9A9C4","D8447A",.72)); stem(p,[(0,0,.16),(.06,.03,.22),(.095,.03,.27)],.007); flower(p,(.10,.03,.275),rx(.3)@ry(.5),rose_head("F27BA5","C21F58",.62)); [leaf(p,(0,0,.15+.02*i),i*2.2,.13,.034,"2E6B2A",.65,.9) for i in range(7)]; return [p]
def ray(n,l,w,c,mid,r,rings=2,up=.25,droop=.5,midcol2=None,tip=1.0,dome=.5):
    def f(q):
        for k in range(rings): [leaf(q,(r*.7*sin(a),-r*.7*cos(a),-.003*k),a,l*(1-.06*k),w,c,up-.12*k,droop,cup=.2,tip=tip) for a in [(i+k*.5)*tau/n for i in range(n)]]
        q.ball((0,0,0),(r,r,r*dome),"matte",mid); 
        if midcol2: [q.ball((r*.98*(i/90)**.5*cos(i*2.4),r*.98*(i/90)**.5*sin(i*2.4),r*dome*(1-(i/90))**.5),r*.085,"matte",midcol2,u=6,v=4) for i in range(90)]
    return f
@piece
def sunflower(): p=Part(); pot(p,"1F6D6C"); stem(p,[(0,0,.13),(.012,.012,.28),(0,.0,.405)],.012); flower(p,(0,-.02,.42),rx(1.05),ray(17,.105,.024,"F7B500","4A2508",.070,2,midcol2="7A4310")); [leaf(p,(0,0,.17+.05*i),1.2+i*2.5,.15,.050,"3A7D2C",.6,1.0) for i in range(4)]; return [p]
@piece
def daisy():
    p=Part(); pot(p,"2B5F9E",WHT); 
    for x,y,z,s,a in ((0,-.02,.40,1,.75),(-.09,.02,.32,.8,.6),(.095,.01,.335,.85,.65),(-.02,-.075,.285,.7,.8),(.04,.07,.37,.75,.4)): stem(p,[(x*.15,y*.2,.13),(x*.6,y*.6,z*.7),(x,y,z)],.006); flower(p,(x,y-.006,z+.004),rx(a)@ry(x*4),ray(14,.062*s,.013*s,"FBFAF5","F2B705",.026*s,2))
    [leaf(p,(0,0,.135),i*tau/9,.11,.018,"3A7D2C",.9,1.2) for i in range(9)]; return [p]
@piece
def tulip():
    p=Part(); pot(p,"E9E2D2",RED)
    def bud(c,c2):
        def f(q): [leaf(q,(.012*sin(a),-.012*cos(a),0),a,.115,.046,c if k else c2,.62+.12*k,-1.15-.12*k,cup=.8,tip=1,mat="paint") for k in (0,1) for a in [(i+k*.5)*tau/3 for i in range(3)]]; q.ball((0,0,.012),(.026,.026,.022),"paint",c)
        return f
    for x,y,z,c,d in ((0,-.02,.375,"D8202A","F0473F"),(-.075,.015,.32,"F2A50C","F7C644"),(.08,.01,.335,"7B2D8E","A04DB5"),(.02,.07,.35,"F1799E","F7A9C0")): stem(p,[(x*.3,y*.3,.13),(x*.7,y*.7,z*.7),(x,y,z)],.0075,"5B9A48"); flower(p,(x,y,z),ry(x*2.2)@rx(.08),bud(c,d))
    [leaf(p,(0,0,.13),i*tau/6+.3,.22,.024,"4C8F3C",1.35,.55,cup=.6) for i in range(6)]; return [p]
@piece
def lotus():
    p=Part(); p.lathe(smooth_prof([(0,.0),(.12,.0),(.19,.03),(.215,.075),(.205,.085),(.185,.075)],4),"matte","1F6D6C",n=40); p.lathe([(0,.066),(.19,.068)],"glass",(.02,.13,.17),n=36); [text_star(p,(.206*sin(a),-.206*cos(a),.052),.014,GLD,rz(a)@rx(.35),.006,4,.5) for a in np.linspace(0,tau,16,endpoint=False)]
    for a in (.8,2.6,4.5): p.lathe([(0,.0),(.066,.004),(.068,.007),(0,.006)],"matte","3E8E41",T((.125*sin(a),-.125*cos(a),.071)),n=20)
    def f(q):
        for n,l,w,up,dr,c in ((8,.150,.036,.30,-.45,"F39AB9"),(8,.140,.036,.70,-.45,"F7B4CB"),(7,.120,.032,1.05,-.40,"FACDDC"),(5,.095,.026,1.3,-.30,"FDE6EE")): [leaf(q,(.018*sin(a),-.018*cos(a),0),a,l,w,c,up,dr,cup=.7,mat="paint") for a in [(i+up)*tau/n for i in range(n)]]
        q.lathe([(0,.0),(.014,.0),(.030,.05),(.028,.056),(0,.056)],"matte","E8B92E",n=16)
    flower(p,(0,0,.085),I,f); return [p]
@piece
def hibiscus():
    p=Part(); pot(p,"146B3A")
    def f(q):
        [leaf(q,(.006*sin(a),-.006*cos(a),0),a,.110,.052,"D91E36",.62,.75,cup=.25,tip=.5,mat="paint") for a in [i*tau/5 for i in range(5)]]; [leaf(q,(0,0,.004),i*tau/5,.05,.018,"6E0A1C",.65,.6) for i in range(5)]; q.tube([(0,0,0),(0,-.012,.06),(0,-.03,.115)],[.006,.005,.004],"paint","F7C644"); [q.ball((.011*cos(i*2.4),-.014-.0017*i+.011*sin(i*2.4),.060+.0045*i),.0055,"paint","F7C644",u=6,v=4) for i in range(13)]
    for x,y,z,s,a,b in ((0,-.04,.36,1.15,.9,0),(-.10,.02,.28,.8,.7,-.7),(.10,.03,.30,.85,.7,.7)): stem(p,[(0,0,.13),(x*.6,y*.4+.02,z*.75),(x,y,z)],.008,"5A4A2A"); flower(p,(x,y-.004,z),rx(a)@ry(b)@S((s,s,s,1)),f)
    [leaf(p,(.03*sin(i*2.4),-.03*cos(i*2.4),.15+.016*i),i*2.4,.115,.040,"1F6B2D",.6,.9) for i in range(12)]; return [p]
@piece
def jasmine():
    p=Part(); pot(p,"8C2F6B",WHT); r=np.random.default_rng(3); star=ray(6,.040,.012,"FFFFFA","F5E7A0",.008,1,.3,.4)
    for i in range(26):
        a=i*2.4; t=(i/26)**.6; R_=.125*sin(pi*(.15+.8*t)); z=.17+.27*t; q=Vector((R_*sin(a),-R_*cos(a),z)); stem(p,[(0,0,.13),(q.x*.4,q.y*.4,z*.8),tuple(q)],.0035); leaf(p,tuple(q*.92),a+.6,.062,.020,"25702F",.5,.8); leaf(p,tuple(q*.85),a-.7,.055,.018,"2F8038",.3,.8)
        if i%3!=1: flower(p,tuple(q*1.02),rz(a)@rx(1.0-.7*t),star)
    return [p]
@piece
def orchid():
    p=Part(); pot(p,"EDE6D6","8C2F6B"); pts=[(0,.02,.13),(.02,.03,.28),(.0,.01,.42),(-.05,-.05,.50),(-.13,-.09,.50)]; stem(p,pts,.007,"4B7A35")
    def f(q):
        [leaf(q,(0,0,0),a,.066,w,"C063C8",.35,.5,cup=.2,mat="paint",tip=t) for a,w,t in ((pi,.022,1),(pi+tau/3,.022,1),(pi-tau/3,.022,1),(pi/2,.042,.5),(-pi/2,.042,.5))]; leaf(q,(0,0,.006),0,.045,.018,"7A1F8A",.9,1.4,mat="paint"); q.ball((0,0,.010),(.009,.009,.012),"paint","F7C644")
    for x,y,z,s,b in ((.015,-.01,.33,1.0,.4),(-.01,-.025,.42,1.05,-.2),(-.05,-.075,.485,.95,-.2),(-.105,-.105,.490,.8,-.4),(-.145,-.11,.475,.5,-.5)): flower(p,(x,y,z),rx(1.25)@ry(b)@S((s,s,s,1)),f)
    [leaf(p,(0,0,.135),a,.20,.036,"2B6B31",.55,1.0,cup=.5) for a in (.9,2.4,-.9,-2.5)]; return [p]
@piece
def lavender():
    p=Part(); pot(p,"C9A36A","6A4C9C")
    for i in range(17):
        a=i*2.4; r=.105*(i/17)**.5; x,y=r*sin(a),-r*cos(a); h=.40-.35*r+.02*(i%3); x2,y2=x*1.7,y*1.7; stem(p,[(x*.4,y*.4,.13),(x2*.8,y2*.8,h*.65),(x2,y2,h)],.0038,"6F8F5A")
        for k in range(7): t=k/6; q=(x2+(x2-x*.4)*.25*t,y2+(y2-y*.4)*.25*t,h-.02+.105*t); s=.017*(1-.55*t); p.ball(q,(s,s,s*.75),"matte",("7A57B5","9474CC")[k%2],u=8,v=5)
    [leaf(p,(0,0,.13),i*tau/12,.13,.008,"7E9B72",1.1,.8) for i in range(12)]; return [p]
@piece
def desertrose():
    p=Part(); pot(p,"2F6F8F"); W="A88A6A"; p.lathe(smooth_prof([(.02,.12),(.062,.14),(.070,.18),(.045,.23),(.022,.27),(.018,.30)],4),"matte",W,n=20)
    def f(q): [leaf(q,(.004*sin(a),-.004*cos(a),0),a,.055,.024,"EE4C80",.45,.5,cup=.25,mat="paint",tip=.7) for a in [i*tau/5 for i in range(5)]]; [leaf(q,(0,0,.003),i*tau/5,.026,.010,"FFF1D8",.5,.4) for i in range(5)]; q.ball((0,0,.004),.006,"paint","F7C644",u=8,v=5)
    for a,l,z in ((.0,.10,.40),(1.6,.12,.36),(3.1,.10,.41),(4.6,.12,.35)):
        x,y=l*sin(a),-l*cos(a); p.tube([(0,0,.24),(x*.5,y*.5,.29),(x,y,z)],[.020,.014,.009],"matte",W); [flower(p,(x+.030*sin(b),y-.030*cos(b),z+.015),rz(b)@rx(.85),f) for b in (a,a+2.1,a-2.1)]; [leaf(p,(x,y,z),a+j*1.26+.6,.070,.018,"2E7D32",.3,.7,tip=.6) for j in range(5)]
    return [p]
@piece
def cactus():
    p=Part(); pot(p,"D8743A",WHT); G="2F7D46"
    def arm(pts,r,n=12):
        p.tube(pts,r,"matte",G,24); 
    def rib(c,rad,h):
        b=bmesh.new(); N=40; R_=[]
        for z,k in smooth_prof([(0,.80),(.15,.97),(.5,1),(.8,.92),(.94,.62),(1,.18)],4): R_.append([b.verts.new((c[0]+rad*k*(1+.10*cos(a*10*tau/N))*cos(a*tau/N),c[1]+rad*k*(1+.10*cos(a*10*tau/N))*sin(a*tau/N),c[2]+h*z)) for a in range(N)])
        for A,B in zip(R_,R_[1:]): [b.faces.new((A[i],A[(i+1)%N],B[(i+1)%N],B[i])) for i in range(N)]
        b.faces.new(R_[-1]); p.add(b,"matte",G,angle=70); [p.ball((c[0]+rad*1.10*cos(a*tau/10),c[1]+rad*1.10*sin(a*tau/10),c[2]+h*z),.0042,"matte",WHT,u=5,v=4) for a in range(10) for z in (.2,.35,.5,.65,.8)]
    rib((0,0,.12),.066,.30); [(p.tube([(s*.05,0,.22+q),(s*.105,0,.225+q),(s*.118,0,.25+q)],[.026,.028,.028],"matte",G,14),rib((s*.118,0,.245+q),.031,.12)) for s,q in ((-1,.02),(1,-.02))]; bl=ray(9,.040,.013,"F0418A","F7C644",.010,2,1.0,.5); flower(p,(0,0,.415),I,bl); flower(p,(-.118,0,.380),S((.7,.7,.7,1)),bl); flower(p,(.118,0,.340),S((.7,.7,.7,1)),bl); return [p]
@piece
def frangipani():
    p=Part(); pot(p,"6B2B2B")
    def f(q): [ (leaf(q,(.003*sin(a),-.003*cos(a),0),a,.080,.032,"FFFDF3",.38,.4,cup=.15,mat="paint",tip=.6,twist=.25), leaf(q,(.003*sin(a),-.003*cos(a),.0035),a,.040,.018,"F9BE1E",.40,.3,cup=.15,mat="paint",tip=.8,twist=.25)) for a in [i*tau/5 for i in range(5)]]
    for x,y,z,b,s in ((0,-.05,.385,0,1.15),(-.095,-.015,.35,-.6,.95),(.095,-.015,.355,.6,1.0),(.03,.055,.42,.1,.9)): p.tube([(0,0,.13),(x*.5,y*.3,.24),(x,y,z)],[.018,.014,.008],"matte","8A7560"); flower(p,(x,y-.004,z),rx(.85 if y<0 else .3)@ry(b)@S((s,s,s,1)),f)
    [leaf(p,(.04*sin(i*2.4),-.04*cos(i*2.4),.26+.006*i),i*2.4,.15,.034,"2B7A35",.35,.9) for i in range(11)]; return [p]
@piece
def bougainvillea():
    p=Part(); pot(p,"E9E2D2","1F6D8C")
    def f(q): [leaf(q,(0,0,0),i*tau/3,.046,.026,"D4148C",.75,-.1,cup=.35) for i in range(3)]; q.ball((0,0,.022),.006,"matte",WHT,u=6,v=4)
    for i in range(44):
        a=i*2.4; t=((i+.5)/44); z=.19+.30*t; R_=.165*sin(pi*(.18+.72*t)); q=(R_*sin(a),-R_*cos(a),z); leaf(p,q,a+1,.05,.018,"2F7D32",.3,.8); flower(p,q,rz(a)@rx(1.05-.9*t),f)
        if i%6==0: p.tube([(0,0,.13),(q[0]*.4,q[1]*.4,z*.75),q],[.010,.007,.003],"matte","6B4F35")
    return [p]
for n,f in ALL.items():
    if wanted(n): ship(n,f(),1.12,yaw=28,pitch=16)
