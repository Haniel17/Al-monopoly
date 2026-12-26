"""Twenty-five original heroes. Usage: Blender -b -P heroes.py -- [name ...]
Each has a "power" clip, played while the piece travels; public/world.js moves it to match."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import characters as C
from characters import *
import heropaint as HP; from heropaint import noise, fbm
C.ORB=(16,11)
H=hexc
def rgb(s): return tuple(H(s))
Z={}
def body(suit,limb=None,boot=None,glove=None,skin=SK,w=1.0,girl=False,hood=None,face=True,eye=None,iris=(.10,.045,.018),lips=True,brow=HB):
    """a tall figure with real shoulders; w widens the build. The suit itself is drawn by surface()"""
    Z.clear(); limb=limb or suit; bare=glove is None or glove==skin; sh=(.150 if girl else .172)*w; lw=(.92 if girl else 1.0)*(.5+.5*w)
    Z.update(suit=suit,limb=limb,boot=boot or suit,glove=glove or skin,bare=bare,skin=skin,w=w,girl=girl,hood=hood,face=face,eye=eye,iris=iris,lips=lips and face,brow=brow,mask=None,acc=None,lines=[],hair={HB},sh=sh,stone=0)
    bone("hips",(0,0,.50)); bone("legL",(.068*w,0,.49),"hips"); bone("legR",(-.068*w,0,.49),"hips"); bone("chest",(0,0,.60),"hips"); bone("head",(0,-.005,.875),"chest"); bone("cape",(0,.09,.82),"chest"); bone("cape2",(0,.14,.50),"cape")
    for s,n in ((1,"L"),(-1,"R")): bone("arm"+n,(sh*s,0,.80),"chest"); bone("fore"+n,((sh+.040*w)*s,.0,.635),"arm"+n)
    for s,n in ((1,"L"),(-1,"R")):
        x=.068*w*s; k="leg"+n; cap(k,(x,0,.48),(x*1.12,-.008,.29),.074*lw,.050*lw,limb,.025); cap(k,(x*1.12,-.006,.29),(x*1.15,.012,.09),.050*lw,.034*lw,limb,.015); ell(k,(x*1.12,.022,.215),(.040*lw,.040*lw,.075),limb,.02)
        ell(k,(x*1.10,-.030,.40),(.040*lw,.040*lw,.070),limb,.02); ell(k,(x*1.12,-.046*lw,.292),(.024,.014,.026),limb,.012); ell(k,(x*1.15,-.040,.030),(.036*lw,.074*lw,.030),limb,.026); ell(k,(x*1.15,.028,.030),(.030*lw,.030*lw,.030),limb,.026)
        a="arm"+n; f="fore"+n; ax=(sh+.040*w)*s; ell(a,(sh*s,0,.80),(.066*w,.064*w,.066*w),suit,.03); cap(a,(sh*s,0,.79),(ax,.0,.64),.044*w,.036*w,limb,.02); ell(a,((sh+.018*w)*s,-.016,.725),(.038*w,.044*w,.056),limb,.014); ell(a,((sh+.022*w)*s,.020,.720),(.036*w,.036*w,.058),limb,.014)
        cap(f,(ax,0,.635),(ax+.012*s,-.035,.495),.036*w,.026*w,limb,.015); ell(f,(ax+.004*s,-.010,.595),(.036*w,.036*w,.046),limb,.015)
        hx=ax+.014*s; g=.75+.25*w; ell(f,(hx,-.045,.452),(.023*g,.029*g,.030*g),limb,.010) # the hand: palm, four curled fingers and a thumb
        for i in range(4): y=-.066*g+.0145*g*i+(-.045+.045*g); cap(f,(hx+.004*s,y,.436),(hx-.002*s,y,.410+.003*abs(i-1.5)),.0082*g,.0076*g,limb,.0035); cap(f,(hx-.002*s,y,.410+.003*abs(i-1.5)),(hx-.017*s*g,y,.420),.0076*g,.0066*g,limb,.0035)
        cap(f,(hx-.010*s,-.064*g,.456),(hx-.020*s*g,-.074*g,.432),.0092*g,.0074*g,limb,.006)
    cap("hips",(-.035*w,0,.505),(.035*w,0,.505),.078*lw,.078*lw,suit,.04); cap("chest",(0,0,.58),(0,-.004,.66),(.080 if girl else .088)*lw,(.090 if girl else .094)*lw,suit,.04); ell("chest",(0,.002,.745),(.135*w*(.88 if girl else 1),.088*w,.105),suit,.04)
    for s in (-1,1):
        ell("chest",(.056*w*s,-.052*w,.755),(.060*w,.045*w,.052 if girl else .044),suit,.022); cap("chest",(.03*s,.01,.86),(sh*s*.8,.005,.82),.030*w,.040*w,suit,.03)
        if not girl: [ell("chest",(.024*w*s,-.074*lw-.004,z),(.0215*w,.020,.0165),suit,.010) for z in (.692,.655,.618)]; cap("chest",(.088*w*s,-.030,.70),(.062*w*s,-.052,.62),.020*w,.014,suit,.018)
    cap("chest",(0,0,.84),(0,-.006,.90),.042*(.6+.4*w),.038,skin if not hood else hood,.02)
    hd=hood or skin; fc=skin if face else hd; j=.93 if girl else 1.0
    ell("head",(0,.004,1.000),(.076,.086,.080),hd,.02); ell("head",(0,-.022,.948),(.060*j,.058,.055),fc,.018); ell("head",(0,-.064,.905),(.020*j,.017,.014),fc,.016)
    if face:
        sk=lambda *a,**k: ell("head",*a,**k)
        cap("head",(-.038,-.066,1.006),(.038,-.066,1.006),.0125 if girl else .0145,.0125 if girl else .0145,hd,.014); [sk((.040*s,-.058,.957),(.021,.021,.016),fc,.014) for s in (-1,1)]
        cap("head",(0,-.081,.997),(0,-.099,.964),.0062,.0098*j,fc,.008); [sk((.0095*s,-.092,.9605),(.0070,.0085,.0060),fc,.005) for s in (-1,1)]
        if lips: cap("head",(-.014,-.0795,.9345),(.014,-.0795,.9345),.0058,.0058,fc,.006); cap("head",(-.011,-.0785,.9255),(.011,-.0785,.9255),.0066*(1.15 if girl else 1),.0066*(1.15 if girl else 1),fc,.006)
        for s in (-1,1): sk((.031*s,-.0665,.984),(.0180,.0170,.0140),fc,.003); cap("head",(.017*s,-.0815,.9935),(.045*s,-.0735,.9920),.0042,.0042,fc,.004)
    elif eye: cap("head",(-.036,-.070,1.004),(.036,-.070,1.004),.014,.014,fc,.014); [ell("head",(.040*s,-.060,.955),(.022,.022,.018),fc,.014) for s in (-1,1)]
    if not hood: [(ell("head",(.080*s,.006,.975),(.009,.017,.022),skin,.007),ell("head",(.077*s,-.002,.958),(.007,.009,.009),skin,.005)) for s in (-1,1)]
    Z["n"]=len(prims)
def beard(c=HB,long=0):
    """follows the jaw and leaves the mouth clear"""
    Z["hair"].add(tuple(c)); ell("head",(0,-.058,.901-long*.4),(.034,.027,.021+long),c,.012)
    for s in (-1,1): cap("head",(.063*s,-.014,.975),(.050*s,-.038,.930),.012,.016,c,.010); cap("head",(.050*s,-.038,.930),(.022*s,-.066,.905),.016,.016,c,.012); cap("head",(.024*s,-.080,.9385),(.002*s,-.091,.9445),.0042,.0068,c,.006)
def hair(c,long=False,top=0): Z["hair"].add(tuple(c)); ell("head",(0,.020,1.018),(.087,.086,.074+top),c,.012); [ell("head",(.030*x,-.052+.010*abs(x),1.062+top*.5),(.034,.030,.020),c,.012) for x in (-1,0,1)]; long and (ell("head",(0,.070,.92),(.074,.036,.105),c,.02),ell("head",(0,.080,.84),(.058,.028,.075),c,.02))
def mask(c): Z["mask"]=c
def cape(c,edge=None,w=1.0,long=.14):
    for x0 in np.linspace(-.125,.125,9)*w: cap("cape",(x0*.80,.085,.835),(x0*1.10,.135,.50),.016,.019,c,.028); cap("cape2",(x0*1.10,.135,.50),(x0*1.5,.190,long),.019,.015,edge if edge and abs(x0)>.10*w else c,.028)
    cap("chest",(-.10*w,.045,.865),(.10*w,.045,.865),.028,.028,c,.02)
def sash(c,b=GO,z=.555,r=.092): Z["acc"]=c; hoop("hips",z,r-.004,.011,c); hoop("hips",z+.010,r-.004,.0045,b); hoop("hips",z-.010,r-.004,.0045,b); orb("hips",(0,-r-.004,z),(.022,.009,.018),b); orb("hips",(0,-r-.011,z),(.012,.006,.009),c)
def line(pts,c,r=.0062,y=0,b="chest"): Z["lines"].append((np.array(pts,float),c,r))
def sign(kind,c,z=.755,k=1.0):
    P={"peak":[(-.040,-.026),(-.012,.022),(0,.002),(.014,.030),(.042,-.026),(-.040,-.026)],"bolt":[(.012,.036),(-.016,-.004),(.010,.002),(-.012,-.036)],"wave":[(-.042,0),(-.026,.018),(-.010,0),(.008,-.016),(.024,0),(.042,.018)],"flame":[(0,.040),(.022,.004),(.014,-.030),(-.014,-.030),(-.022,.004),(0,.040)],"star":[((.042 if i%2==0 else .018)*sin(i*math.pi/5),(.042 if i%2==0 else .018)*cos(i*math.pi/5)) for i in range(11)],"fort":[(-.034,-.030),(-.034,.030),(-.018,.030),(-.018,.016),(-.008,.016),(-.008,.030),(.008,.030),(.008,.016),(.018,.016),(.018,.030),(.034,.030),(.034,-.030),(-.034,-.030)],"ring":[(.030*sin(a),.030*cos(a)) for a in np.linspace(0,math.tau,17)],"moon":[(.034*sin(a),.034*cos(a)) for a in np.linspace(.6,math.tau-.6,14)]+[(.020*sin(a)+.012,.026*cos(a)) for a in np.linspace(math.tau-.8,.8,12)],"wing":[(-.055,.022),(-.022,.004),(0,-.022),(.022,.004),(.055,.022)],"hook":[(0,.038),(0,-.018),(.010,-.032),(.026,-.028),(.032,-.010)],"leaf":[(0,-.040),(0,.036),(-.024,.008),(0,-.012),(.024,.008),(0,.036)],"gem":[(-.030,.010),(-.016,.030),(.016,.030),(.030,.010),(0,-.034),(-.030,.010),(.030,.010)]}[kind]
    line([(x*k,z+q*k) for x,q in P],c)
def pads(c,w=1.0,r=.075,sh=.172): [ell("arm"+n,(sh*w*s,0,.822),(r*w,.070*w,.048),c,.008) for s,n in ((1,"L"),(-1,"R"))]
def cuffs(c,sh=.172,w=1.0,z=.52): Z['cuff']=c
def hoop_at(b,c,r,w,col): tube(b,[(c[0]+r*cos(a*math.tau/14),c[1]+r*sin(a*math.tau/14),c[2]) for a in range(15)],[w]*15,col,6)
def tops(c,w=1.0): Z['top']=c
def feathers(c1,c2):
    """folded behind the back; they open when the arms go up"""
    for s,n in ((1,"L"),(-1,"R")):
        for i in range(7): f=i/6; b="arm"+n if i<4 else "fore"+n; z=.80-.33*f; x=(.172+.05*f)*s; cap(b,(x,.055,z),(x-(.17+.05*f)*s,.105+.004*i,z-.14-.05*f),.020,.011,c1 if i%2 else c2,.012)
def jetpack(c,c2):
    ell("chest",(0,.115,.76),(.075,.045,.095),c,.01); [cap("chest",(.050*s,.130,.80),(.050*s,.140,.62),.030,.024,c2,.008) for s in (-1,1)]
    for s in (-1,1): tube("chest",[(.05*s,.13,.80),(.19*s,.15,.735),(.29*s,.165,.665)],[.030,.018,.006],c,4); tube("chest",[(.050*s,.140,.62),(.050*s,.143,.590)],[.020,.028],(.10,.10,.11),10); orb("chest",(.050*s,.143,.588),(.020,.020,.008),(1,.55,.12))
MOVES={
 "fly":lambda t:{"hips":(.04*sin(t),.05*sin(t),.05*sin(t)),"armR":(-2.95+.05*sin(t),0,.10),"foreR":(-.12,0,0),"armL":(.28,0,.18+.04*sin(t)),"legL":(.16+.10*sin(t),0,.03),"legR":(.05-.10*sin(t),0,-.03),"head":(-.75,0,0),"cape":(.35+.22*sin(t),0,.05*sin(t)),"cape2":(.18+.30*sin(t-1),0,0)},
 "jet":lambda t:{"hips":(.02*sin(t),0,.06*sin(t)),"armL":(.42,0,.34+.03*sin(t)),"armR":(.42,0,-.34-.03*sin(t)),"legL":(.10+.05*sin(t),0,.02),"legR":(.10-.05*sin(t),0,-.02),"head":(-.80,0,0),"cape":(.3+.2*sin(t),0,0)},
 "glide":lambda t:{"hips":(.03*sin(t),0,.07*sin(t)),"armL":(.05,0,1.42+.22*sin(t)),"armR":(.05,0,-1.42-.22*sin(t)),"foreL":(0,0,.12*sin(t-.6)),"foreR":(0,0,-.12*sin(t-.6)),"legL":(.12,0,.02),"legR":(.12,0,-.02),"head":(-.75,0,0),"cape":(.3+.2*sin(t),0,0),"cape2":(.2+.2*sin(t-1),0,0)},
 "swing":lambda t:{"hips":(.10*sin(t),.12*sin(t),0),"armR":(-2.85,0,.08),"foreR":(-.10,0,0),"armL":(-.9+.7*sin(t),0,.30),"foreL":(-.5,0,0),"legL":(-.75+.45*sin(t),0,.05),"legR":(.25+.45*sin(t+.5),0,-.05),"head":(-.12,0,0),"cape":(.3+.2*sin(t),0,0)},
 "smash":lambda t:{"loc":(0,0,.030*abs(cos(t))-.02),"hips":(.16,.18*sin(t),.05*cos(t)),"legL":(.55*sin(t),0,.06),"legR":(-.55*sin(t),0,-.06),"chest":(.14,-.38*sin(t),.05*cos(t)),"head":(-.22,.18*sin(t),0),"armL":(-1.25*sin(t)-.75,0,.30),"armR":(1.25*sin(t)-.75,0,-.30),"foreL":(-.75,0,0),"foreR":(-.75,0,0)},
 "dash":lambda t:{"loc":(0,0,.02*abs(cos(t))),"hips":(.30,.14*sin(t),0),"legL":(1.05*sin(t)-.1,0,0),"legR":(-1.05*sin(t)-.1,0,0),"chest":(.16,-.24*sin(t),0),"head":(-.35,0,0),"armL":(-1.15*sin(t),0,.10),"armR":(1.15*sin(t),0,-.10),"foreL":(-1.35,0,0),"foreR":(-1.35,0,0),"cape":(.7+.2*sin(2*t),0,0),"cape2":(.3+.3*sin(2*t-1),0,0)},
 "surf":lambda t:{"loc":(0,0,-.015+.010*sin(t)),"hips":(.10,1.05+.06*sin(t),.06*sin(t)),"legL":(-.42,0,.26),"legR":(.30,0,-.26),"chest":(.05,-.55,.08*sin(t)),"head":(-.05,-.45,0),"armL":(-.15,0,1.15+.18*sin(t)),"armR":(.15,0,-1.05+.18*sin(t)),"foreL":(-.25,0,0),"foreR":(-.25,0,0),"cape":(.4+.2*sin(t),0,0)},
 "leap":lambda t:{"hips":(.18+.08*sin(t),0,0),"legL":(-.95+.25*sin(t),0,.05),"legR":(.35+.25*sin(t),0,-.05),"armR":(-2.45+.3*sin(t),0,-.10),"foreR":(-.35,0,0),"armL":(.75,0,.35),"foreL":(-.4,0,0),"head":(-.15,0,0),"cape":(.6+.2*sin(t),0,0),"cape2":(.3+.3*sin(t-1),0,0)},
 "hover":lambda t:{"loc":(0,0,.02*sin(t)),"hips":(.05,.05*sin(t),0),"legL":(-.35+.05*sin(t),0,-.04),"legR":(.12,0,.05),"armL":(-.55,0,.85+.12*sin(t)),"armR":(-.55,0,-.85-.12*sin(t)),"foreL":(-.65,0,0),"foreR":(-.65,0,0),"head":(-.05,.10*sin(t),0),"cape":(.18+.12*sin(t),0,.05*sin(t)),"cape2":(.1+.2*sin(t-1),0,0)}}
METAL={GO,STL}; GLOW={}
def lum(c): return c@np.array([.3,.6,.1])
def seam(d,w=.0022,deep=.0016): return -deep*np.exp(-(d/w)**2)
def surface(paint,glow,gleam,seeds):
    """what each point of the hero looks like"""
    cols=np.array([p[3] for p in prims],float); bs=np.array([p[0] for p in prims]); n0=Z["n"]; w=Z["w"]; acc=np.array(Z["acc"] or GO); hairs=np.array([tuple(p[3]) in Z["hair"] for p in prims]); metal=np.array([tuple(p[3]) in METAL for p in prims]); shine={tuple(c) for c in gleam}; polished=np.array([tuple(p[3]) in shine for p in prims]); dim=lambda c,k:np.array(c)*k
    suit,limb,boot,glove,sk=[np.array(Z[k],float) for k in ("suit","limb","boot","glove","skin")]
    if tuple(boot)==tuple(limb): boot=boot*.62+.004
    if Z["stone"]: acc=limb*.75
    def f(q,nr,hc,hard):
        x,y,z=q.T; ax=np.abs(x); D=np.stack([sdf(p,q) for p in prims],1); near=D.argmin(1); base=(near<n0)&~hard; b=bs[near]; c=cols[near].copy(); N=len(q); rough=np.full(N,.74); met=np.zeros(N); h=np.zeros(N); em=np.zeros((N,3)); grain=fbm(q,34); fine=noise(q,260,3)
        tor=base&np.isin(b,["chest","hips"]); arm=base&np.isin(b,["armL","armR"]); fore=base&np.isin(b,["foreL","foreR"]); leg=base&np.isin(b,["legL","legR"]); head=base&(b=="head"); ns=.6+.4*w; nr_=np.sqrt(x**2+.6*(y+.004)**2+(1.15*np.maximum(0,.878-z))**2); neck=tor&(z>.80)&(nr_<.0535*ns); two=tuple(suit)!=tuple(limb); cloth=(tor|arm|fore|leg)
        # torso, trousers, sleeves
        c[tor|arm]=suit; c[fore|leg]=limb; low=tor&(z<.555); c[low]=limb; xs=w*np.interp(z,[.55,.60,.68,.77,.84],[.052,.050,.068,.108,.20]); side=tor&~low&(ax>xs)
        if two: c[side]=limb
        h+=np.where(tor&~low,seam(ax-xs),0); edge=(tor&~low)&(np.abs(ax-xs)<.0032)&two; c[edge]=acc
        sl=.765+.10*(ax-Z["sh"]); lowarm=arm&(z<sl); c[lowarm]=limb; h+=np.where(arm,seam(z-sl),0); c[arm&(np.abs(z-sl)<.0040)]=acc if two else suit*.55
        h+=np.where(tor&(ax<.05)&(y>0),seam(x),0); h+=np.where(leg,seam((np.arctan2(y,ax-.075*w)-.0)*.05)*(z>.29),0)
        if Z.get('apron'): wide=np.interp(z,[.55,.62,.80],[.100,.092,.058])*w; ap=tor&(y<0)&(ax<wide)&(z<.805); c[ap]=np.array(Z['apron'])*(.75+.5*grain[ap])[:,None]; rough[ap]=.5; h[ap]+=.0026; st=ap&((np.abs(ax-wide+.007)<.0016)|(np.abs(z-.797)<.0016))&(np.sin(z*900+x*900)>-.2); c[st]=(.75,.55,.30)
        # gloves and boots with a rolled edge
        gz=.565+.35*(y+.03); g=fore&(z<gz)
        if Z["bare"]: g=fore&(z<.482); c[g]=sk; h+=np.where(fore,seam(z-.482,.003,.002),0); cl=fore&(z>.482)&(z<.494); c[cl]=np.array(Z.get("cuff") or suit*.5); h[cl]+=.0022
        else: c[g]=glove; cu=fore&(np.abs(z-gz)<.0075); c[cu]=np.array(Z.get("cuff") or acc); h[cu]+=.0028; h+=np.where(g,seam(z-.482,.003,.0012),0)
        bz=.275-.9*np.minimum(0,y+.02)-.35*np.maximum(0,y+.02); bz=np.clip(bz,.245,.315); bt=leg&(z<bz); c[bt]=boot; tp=leg&(np.abs(z-bz)<.0080); c[tp]=np.array(Z.get("top") or acc); h[tp]+=.0028; sole=leg&(z<.013); c[sole]=boot*.25; h+=np.where(leg,seam(z-.013,.002),0)+np.where(bt,seam(z-.075-.3*(y+.02)*0,.0025,.0012),0); pl=bt&(y<-.03)&(z>.10)&(z<.235); h[pl]+=.0016; h+=np.where(bt&(y<-.02),seam(ax-.076*w-.020)+seam(ax-.076*w+.020),0)
        if not Z["hood"]: c[neck]=sk
        else: c[neck]=np.array(Z["hood"])
        col=tor&(z>.80)&(nr_>=.0535*ns)&(nr_<.0635*ns)&(not Z["stone"]); c[col]=acc; h[col]+=.0022
        knit=cloth&~neck&~(g&Z["bare"]); u=(x+y)*150; v=z*170; h[knit]+=(.00022*np.sin(u+v)*np.sin(u-v))[knit]; rough[knit]=.62; rough[bt|(g&(not Z["bare"]))]=.42; rough[tp]=.35
        # badge and stripes: a raised plate with a dark rim
        front=tor&(y<-.02)
        for pts,lc,r in Z["lines"]:
            A,B=pts[:-1],pts[1:]; P=np.stack([x,z],1)[front]; AB=B-A; t=np.clip(((P[:,None]-A)*AB).sum(2)/np.maximum((AB*AB).sum(1),1e-12),0,1); d=np.linalg.norm(P[:,None]-A-t[...,None]*AB,axis=2).min(1); i=np.nonzero(front)[0]; rim=i[d<r+.0030]; c[rim]=c[rim]*.22; on=i[d<r]; c[on]=lc; h[i]+=.0030*np.clip((r+.0008-d)/.0016,0,1); rough[on]=.28; met[on]=.55
        # skin
        flesh=(head&~(cols[near]==np.array(Z["hood"] if Z["hood"] else (9,9,9))).all(1) if Z["face"] else head&False)|(neck&(not Z["hood"]))|(g&Z["bare"]); c[flesh]*=(.90+.20*grain[flesh])[:,None]; rough[flesh]=.52+.10*fine[flesh]; h[flesh]+=(.00010*fine)[flesh]
        if Z.get('crop'): cr_=flesh&head&(y>.004+.10*np.maximum(0,.985-z))&(z>.925); c[cr_]=np.array(Z['crop'])*(.6+.8*fine[cr_])[:,None]; h[cr_]+=.0010*fine[cr_]
        fz=head&(y<-.030)
        if Z["face"]:
            blush=np.exp(-((ax-.040)**2+(z-.957)**2)/.00022)+.8*np.exp(-(x**2+(z-.962)**2)/.00007); m=fz&flesh; c[m]*=1-.15*blush[m][:,None]*np.array([-.15,.55,.45]); socket=np.exp(-(((ax-.031)/.021)**2+((z-.990)/.014)**2)**2); c[m]*=1-.32*socket[m][:,None]; c[m]*=(1-.35*np.exp(-((ax-.0085)**2+(z-.9535)**2)/.000012)[m])[:,None]
            if not Z["girl"] and Z["lips"]: beard=m&(z<.945); c[beard]*=1-.20*np.clip((.945-z[beard])/.02,0,1)[:,None]
            if Z["lips"]:
                k=np.clip(1-(x/.0205)**2,0,1); up=.9305+.0085*k*(1-.22*np.exp(-(x/.0035)**2)); dn=.9300-(.0125 if Z["girl"] else .0105)*k; lp=m&(z<up)&(z>dn)&(ax<.0205); tone=np.array([.40,.075,.07]) if Z["girl"] else sk*np.array([.85,.52,.50]); c[lp]=c[lp]*.35+tone*.65*(.9+.3*(z[lp]<.929))[:,None]; rough[lp]=.34; ml=m&(np.abs(z-.9302+.0008*k)<.0011)&(ax<.0200); c[ml]=c[ml]*.18
            if Z["lips"] and not Z["eye"] or Z["lips"]:
                t=np.clip((ax-.012)/.040,0,1); mid=1.0085+.0085*np.sin(t*2.4)-.004*t; th=(.0026 if Z["girl"] else .0042)*(1.15-t)*np.clip(t*9,0,1); br=m&(np.abs(z-mid)<th)&(ax>.012)&(ax<.052); hairy=.55+.75*noise(np.stack([ax*3+z*2,y*0,z*.6],1),240,5); c[br]=np.array(Z["brow"])*hairy[br][:,None]; h[br]+=.0008
        if Z.get("wrap"): top=.9755-.10*np.maximum(0,.02-ax)*0+.12*np.maximum(0,ax-.03); wr=head&(z<top); c[wr]=np.array(Z["wrap"])*(.8+.3*grain[wr])[:,None]; rough[wr]=.8; fold=np.sin(z*520+ax*190+5*noise(q,30,3)); h[wr]+=(.0022+.0010*fold)[wr]; c[wr]*=(1-.18*np.clip(-fold,0,1))[wr][:,None]
        if Z["mask"] is not None:
            t=np.clip((ax-.031)/.05,-1,1); mk=fz&(z<1.012+.012*np.clip(t,0,1))&(z>.968-.004*np.cos(ax*70)+.010*np.clip(t,0,1)); mk|=head&(y>=-.030)&(np.abs(z-.998)<.017); c[mk]=Z["mask"]; rough[mk]=.38; h[mk]+=.0026
        if Z["face"] or Z["eye"]:
            ex=ax-.031; r_=.0175; k=np.clip(1-(ex/r_)**2,0,1); topz=.984+.0090*k**.8+.0012*ex/r_; botz=.984-.0072*k**.9+.0012*ex/r_; ins=fz&(np.abs(ex)<r_)&(z<topz)&(z>botz); lash=fz&(np.abs(ex)<r_+.0022)&(z>botz-.0011)&(z<topz+(.0036 if Z["girl"] else .0026))&~ins
            if Z["mask"] is not None or not Z["face"]: lash|=fz&(((ex/.0215)**2+((z-.985)/.0135)**2)<1)&~ins
            c[lash]=(.012,.008,.007); rough[lash]=.5
            if Z["eye"]:
                e=np.array(Z["eye"]); g_=np.clip(1.25-(np.hypot(ex,(z-.985)*1.6)/.0175),.45,1); c[ins]=e*g_[ins][:,None]; em[ins]=e*(.95*g_[ins])[:,None]; core=ins&(np.hypot(ex,z-.985)<.0042); c[core]=np.minimum(1,e*.4+.6); em[core]=c[core]; rough[ins]=.2
            else:
                look=np.hypot(ax-.0305,z-.9855); c[ins]=np.array([.82,.80,.77]); c[ins]*=(.60+.40*np.clip((topz-z)/.006,0,1))[ins][:,None]; ir=ins&(look<.0078); c[ir]=np.array(Z["iris"])*(.6+1.6*np.clip(look/.0078,0,1)*(z<.9855)+.35*noise(np.stack([np.arctan2(z-.9855,ax-.0305),look*0,look*0],1),5))[ir][:,None]; c[ins&(look<.0078)&(look>.0066)]*=.30; c[ins&(look<.0036)]=.004; hi=ins&(np.hypot(x-np.sign(x)*.0305+.0026,z-.9885)<.0019); c[hi]=1; em[hi]=.5; rough[ins]=.12
        # hair, plates, hats and the rest
        other=~base&~hard; hr=other&hairs[near]&(b=="head"); sw_=np.stack([np.arctan2(x,.02-y)*.09,z*.10,y*.05],1); strand=.65*noise(sw_,420,7)+.35*noise(sw_,1100,8); c[hr]=c[hr]*(.55+.95*strand[hr]*grain[hr]*1.4)[:,None]+.004; h[hr]+=.0016*strand[hr]; rough[hr]=.46
        gear=other&~hr; c[gear]*=(.90+.20*grain[gear])[:,None]; rough[gear]=.50; ml=gear&metal[near]|gear&polished[near]; rough[ml]=.30+.16*grain[ml]; met[ml]=.72; cp=other&np.isin(b,["cape","cape2"]); rough[cp]=.82; h[cp]+=(.0009*np.sin(x*260+3*noise(q,9)))[cp]
        S2=np.sort(D,1)[:,:2]; j=np.argsort(D,1)[:,:2]; diff=(np.abs(cols[j[:,0]]-cols[j[:,1]]).sum(1)>.05)&~(base&(j[:,1]<n0)); h+=np.where(diff&~hard,seam(S2[:,1]-S2[:,0],.0022,.0014),0) # a groove wherever two pieces meet
        # the hero's own pattern
        if paint is not None:
            o=c.copy(); c=paint(q,c,b); ch=(np.abs(c-o).sum(1)>.02)&~hard
            if glow is not None: gl=ch&(np.abs(c-np.array(glow))<1e-4).all(1); em[gl]=np.array(glow)*(.55+.45*fine[gl])[:,None]; h[gl]-=.0022
            else: h[ch]+=.0009
        if Z["stone"]: m=cloth|(other&~hr&(cols[near].max(1)<.35))|head&~(fz&(np.abs(ax-.031)<.02)&(np.abs(z-.985)<.012)); r=fbm(q,30,4); cr=np.abs(fbm(q,14,9)-.5); h[m]+=(Z["stone"]*(r+.6*np.clip(cr/.04,0,1)))[m]; c[m]*=(.62+.55*r+.25*np.clip(cr/.03,0,1))[m][:,None]; rough[m]=.88
        c[hard]=hc[hard]
        if hard.any():
            hm=np.zeros(N,bool); hg=np.zeros(N,bool)
            for k in METAL|shine: hm|=hard&(np.abs(hc-np.array(k,float)).sum(1)<.02)
            rough[hard]=.45; rough[hm]=.26; met[hm]=.8; gl=hard&(hc.max(1)>.93)&((hc.max(1)-hc.min(1))>.25); em[gl]=hc[gl]*.85
        # light sinks into the folds
        oc=np.zeros(N)
        for d in (.012,.030,.060): p=np.min([sdf(P_,q+nr*d) for P_ in prims],0); oc+=np.clip(1-p/d,0,1)/3
        c*=(1-.55*np.clip(oc,0,1)*(em.max(1)<.05))[:,None]; c*=(1-np.clip(-h/.0016,0,1)*.45*(em.max(1)<.05))[:,None]
        return np.clip(c,0,1),rough[:,None],met[:,None],np.clip(em,0,1),h[:,None]
    return f
def grow(ob,k):
    g=ob.vertex_groups["head"].index; c=Vector((0,-.004,.885))
    for v in ob.data.vertices:
        w=sum(e.weight for e in v.groups if e.group==g); v.co=v.co+(v.co-c)*(k-1)*w
def finish(how,s=.52,sw=.42,paint=None,voxel=.0068,glow=None,gleam=()):
    w=Z["w"]; r=build(voxel*(.7+.3*w),s,None,.12,24000); rig,ob=r; HP.coat(ob,surface(paint,glow,gleam,None),lambda v:v[2]>.885 and v[1]<.01 and abs(v[0])<.085); grow(ob,1.13); human_moves(rig,sw); animate(rig,"power",24,MOVES[how]); return r
LEG=["legL","legR"]; ARM=["armL","armR","foreL","foreR"]
def cracks(col,lvl=.11,f=17,also=None):
    def p(v,c,b):
        x,y,z=v.T; n=np.sin(x*f+1.7*np.sin(z*f*.8))+np.sin(y*f*1.1+1.9*np.sin(x*f*.7))+np.sin(z*f+1.3*np.sin(y*f)); m=(np.abs(n)<lvl)&~((b=="head")&(y<-.05)); c[m]=col; return also(v,c,b) if also else c
    return p

def jabal():  # the mountain: a giant of brown rock with copper veins
    R1,R2=rgb("5c4231"),rgb("7a5a42"); w=1.62; body(R1,R2,R1,R1,skin=R2,w=w,eye=(1,.62,.12)); [ell("arm"+n,(.29*s,.0,.86),(.10,.09,.07),R1,.01) for s,n in ((1,"L"),(-1,"R"))]; [ell("fore"+n,(.345*s,-.015,.56),(.072,.070,.062),R1,.012) for s,n in ((1,"L"),(-1,"R"))]
    for x,y,z,r in ((.10,.06,.93,.05),(-.12,.07,.91,.055),(0,.10,.90,.06),(.20,.05,.90,.045),(-.21,.04,.90,.04)): ell("chest",(x,y,z),(r,r,r*.9),R1,.008)
    for x,y,z,r in ((0,.0,1.075,.040),(.045,.01,1.055,.036),(-.048,.005,1.060,.038),(.01,.05,1.06,.050),(-.02,-.035,1.062,.030)): ell("head",(x,y,z),(r,r*1.1,r),R1,.005)
    cap("head",(-.056,-.066,1.014),(-.004,-.090,1.004),.013,.015,R1,.006); cap("head",(.056,-.066,1.014),(.004,-.090,1.004),.013,.015,R1,.006); sash(rgb("8a2f20"),GO,.555,.142); Z["stone"]=.0060; return finish("smash",.66,.34,cracks(rgb("ff7a1c"),.085,15),glow=rgb("ff7a1c"))
def sakhra():  # rose granite
    G1,G2=rgb("a85f66"),rgb("c98d8c"); w=1.36; body(G1,G2,rgb("5b3a4c"),G1,skin=G2,w=w,girl=True,eye=(1,.62,.42)); hair(rgb("4b2f3f"),True); pads(rgb("5b3a4c"),w,.08,.15); sash(rgb("5b3a4c"),(.9,.9,.95),.555,.115); sign("peak",(.95,.90,.92)); Z["stone"]=.0030; return finish("smash",.60,.32,cracks((.95,.86,.85),.06,21))
def hadid():  # the blacksmith
    I,A=rgb("3a3f46"),rgb("7a3b1c"); w=1.40; body(rgb("54301d"),I,I,I,skin=DK,w=w); beard(HB,.016); hair(HB); Z["apron"]=A; ell("hips",(0,-.028,.455),(.108,.070,.100),A,.030); pads(I,w); sash((.12,.07,.04),STL,.565,.120)
    for s,n in ((1,"L"),(-1,"R")): ell("fore"+n,(.298*s,-.016,.555),(.058,.056,.056),I,.006); orb("fore"+n,(.300*s,-.070,.552),(.020,.010,.020),(1,.42,.08)); hoop_at("fore"+n,(.302*s,-.024,.512),.046,.008,STL)
    return finish("smash",.60,.34,gleam=[I])
def raad():  # storm-caller with a bronze staff
    B1,B2=rgb("1c3f5e"),rgb("dfe7ea"); body(B1,B1,B2,B2); ell("head",(0,.004,1.045),(.092,.094,.032),B2,.006); ell("head",(0,.004,1.075),(.078,.080,.028),rgb("2f86b5"),.006); ell("head",(.075,.055,1.0),(.030,.036,.060),rgb("2f86b5"),.012); beard(); Z["crop"]=HB; cape(rgb("6d8fa3"),B2); sign("bolt",(.98,.92,.55),.755,1.15); sash(B2); cuffs(GO); tube("foreR",[(-.224,-.075,.08),(-.224,-.072,.98)],[.009,.009],(.42,.25,.08),8); orb("foreR",(-.224,-.072,1.01),(.030,.030,.036),(.55,.90,1)); return finish("fly")
def najma():  # star
    V1=rgb("2b1c57"); body(V1,V1,rgb("d9dcef"),rgb("d9dcef"),skin=LT,girl=True); hair(rgb("d9dcef"),True); mask(rgb("c9a94a")); cape(rgb("7b63c9"),rgb("d9dcef"),.9); sign("star",(.98,.86,.45)); sash(rgb("c9a94a")); return finish("fly",.50,.36,lambda v,c,b:(c.__setitem__(np.isin(b,["cape","cape2"])&(np.sin(v[:,0]*90)*np.sin(v[:,2]*80)>.86),(.98,.92,.7)),c)[1])
def shams():  # sun
    Y,W2=rgb("e8a020"),rgb("fbf3df"); body(W2,W2,Y,Y,skin=BR); hair(HB); cape(Y,rgb("d9631e")); sign("ring",Y,.755,1.1); [line([(.042*sin(a),.755+.042*cos(a)),(.060*sin(a),.755+.060*cos(a))],Y,.005) for a in np.linspace(0,math.tau,9)[:-1]]; pads(Y); sash(rgb("d9631e")); tube("head",[(.090*cos(a),.004+.092*sin(a),1.045+.006*(i%2)) for i,a in enumerate(np.linspace(0,math.tau,25))],[.010]*25,Y,6); return finish("fly")
def jamra():  # ember
    K,F=rgb("241816"),rgb("e2521a"); body(K,K,F,F,skin=LT,girl=True,eye=(1,.75,.25)); [ell("head",(x,.02+abs(x)*.2,1.075+h),(.030,.034,.050),F if i%2 else rgb("f6a02c"),.014) for i,(x,h) in enumerate(((-.055,0),(-.028,.022),(0,.040),(.028,.020),(.055,0)))]; ell("head",(0,.035,1.02),(.086,.070,.070),F,.012); sign("flame",rgb("f6a02c"),.755,1.2); sash(F); tops(rgb("f6a02c")); return finish("fly",.50,.40,cracks(rgb("ff5a14"),.07,19),glow=rgb("ff5a14"))
def shihab():  # jet pilot in teal and white
    T1,W2=rgb("0f6d70"),rgb("eef0ec"); body(W2,T1,W2,rgb("e07b28"),hood=W2,face=False,eye=None); ell("head",(0,-.035,.985),(.074,.070,.046),(.03,.05,.07),.004); cap("head",(0,-.066,1.052),(0,.070,1.060),.010,.016,rgb("e07b28"),.004); [cap("head",(.074*s,-.020,.985),(.080*s,.030,.985),.016,.020,T1,.004) for s in (-1,1)]; [cap("head",(.052*s,-.030,.940),(.030*s,-.062,.905),.013,.012,T1,.006) for s in (-1,1)]; cap("head",(-.030,-.062,.905),(.030,-.062,.905),.012,.012,T1,.006); jetpack(T1,rgb("c9ccc8")); pads(T1); sign("wing",rgb("e07b28"),.76,1.2); sash(T1,rgb("e07b28")); return finish("jet",gleam=[T1,rgb("c9ccc8")])
def nahas():  # a walking coffee pot of copper
    U,B1=rgb("b4683a"),rgb("6d3a20"); w=1.15; body(U,B1,U,U,w=w,hood=U,face=False,eye=(.45,.95,.85)); cap("head",(0,.0,1.06),(0,0,1.115),.062,.012,U,.008); orb("head",(0,0,1.140),(.016,.016,.018),GO); tube("head",[(0,-.080,.950),(0,-.130,.965),(0,-.165,1.0)],[.022,.016,.010],U,8); ell("chest",(0,-.02,.72),(.13,.110,.10),U,.03); orb("chest",(0,-.128,.745),(.030,.010,.030),(.45,.95,.85)); hoop("chest",.665,.112,.010,GO); hoop("chest",.835,.095,.010,GO); [tube("chest",[(.055*s,.09,.78),(.055*s,.135,.70),(.055*s,.135,.60)],[.028,.030,.022],B1,8) for s in (-1,1)]; cuffs(GO,.172,w); tops(GO,w); return finish("jet",.53,.36,gleam=[U,B1])
def marsa():  # the sailor, with a ship's rope and hook
    N,O,W2=rgb("17324f"),rgb("df7324"),rgb("efe9da"); body(W2,N,N,O); ell("head",(0,.004,1.040),(.090,.090,.040),O,.006); cap("head",(.02,.075,1.02),(.07,.135,.94),.022,.010,O,.012); mask(N); Z["crop"]=HB; line([(-.085,.80),(0,.80),(.085,.80)],N,.009); line([(-.09,.70),(0,.70),(.09,.70)],N,.009); sign("hook",O,.750,.8); sash(O)
    tube("chest",[(.115*cos(a),.02+.115*sin(a)*.95,.745+.115*cos(a)) for a in np.linspace(0,math.tau,25)],[.013]*25,(.62,.45,.24),7); tube("hips",[(.110,-.03,.56),(.125,-.05,.50),(.115,-.075,.475),(.098,-.075,.49)],[.008,.008,.007,.003],STL,8); return finish("swing",.52,.46)
def nakhla():  # palm grove, swings on palm rope
    L1,L2=rgb("2f7a3b"),rgb("7a4e26"); body(L1,L2,L2,L1,skin=BR,girl=True); hair(rgb("2a1a10"),True); [tube("head",[(.03*sin(a),.03*cos(a),1.07),(.085*sin(a),.085*cos(a),1.125),(.140*sin(a),.140*cos(a),1.080)],[.010,.013,.003],rgb("4fa552"),4) for a in np.linspace(0,math.tau,8)[:-1]]; sign("leaf",(.92,.80,.40)); sash(rgb("d99a2b"),L2); [orb("hips",(.05*x,-.098+.02*abs(x),.525),(.012,.012,.018),rgb("8c3a12")) for x in (-1,-.3,.4,1)]; tops(rgb("4fa552")); return finish("swing",.50,.42)
def layl():  # the owl
    I,Cc=rgb("4a3b52"),rgb("d8c7a2"); body(I,I,Cc,Cc,skin=SK,hood=I); [ell("head",(.032*s,-.055,.990),(.040,.040,.036),Cc,.005) for s in (-1,1)]; [orb("head",(.032*s,-.093,.990),(.019,.008,.019),(1,.70,.15)) for s in (-1,1)]; [orb("head",(.032*s,-.100,.990),(.009,.005,.010),BK) for s in (-1,1)]; [cap("head",((.014+.014*i)*s,-.084+.012*i,1.022+.012*i),((.082+.006*i)*s,-.040+.020*i,1.092-.016*i),.012,.0062,Cc if i==0 else I,.008) for s in (-1,1) for i in range(3)]; ell("head",(0,-.092,.965),(.010,.018,.016),(.85,.55,.15),.005); feathers(I,Cc); sign("moon",Cc); sash(Cc); return finish("glide",.52,.40,lambda v,c,b:(c.__setitem__((b=="chest")&(v[:,1]<-.03)&(np.sin(v[:,0]*85)*np.sin(v[:,2]*70)>.55),(.72,.64,.50)),c)[1])
def saqr():  # the falcon
    B1,W2=rgb("6b4a30"),rgb("efe6d2"); body(W2,B1,rgb("e0a52e"),B1,skin=LT,hood=B1); ell("head",(0,-.098,.968),(.013,.026,.018),rgb("e0a52e"),.006); mask(rgb("33221a")); feathers(B1,W2); sign("wing",B1,.755,1.3); sash(rgb("a32a22")); return finish("glide",.52,.42,lambda v,c,b:(c.__setitem__((b=="chest")&(v[:,1]<-.02)&(np.sin(v[:,2]*110+3*np.sin(v[:,0]*60))>.80),(.35,.22,.14)),c)[1])
def wamid():  # a flash of light
    A,W2=rgb("12a6a0"),rgb("f2f4f1"); body(W2,W2,A,A,hood=W2); ell("head",(0,-.040,.988),(.078,.062,.022),(.02,.10,.12),.003); line([(-.10,.83),(-.02,.74),(.03,.76),(.09,.66)],A,.010); sash(A,W2); [tube("head",[(.082*s,-.01,1.0),(.098*s,.05,1.02),(.090*s,.10,1.05)],[.010,.008,.002],A,6) for s in (-1,1)]; return finish("dash",.51,.52)
def nimr():  # the leopard scout of Dhofar
    S1,W2=rgb("c08a3e"),rgb("f0dfba"); body(S1,S1,W2,W2,skin=S1,hood=S1,eye=(.65,.85,.25),lips=False); [ell("head",(.058*s,.0,1.062),(.024,.014,.026),S1,.008) for s in (-1,1)]; ell("head",(0,-.075,.945),(.034,.030,.024),W2,.012); orb("head",(0,-.106,.955),(.010,.007,.007),BK); cap("cape",(0,.09,.52),(0,.17,.38),.018,.016,S1,.02); cap("cape2",(0,.17,.38),(.04,.26,.42),.016,.015,S1,.02); sash(rgb("20675f")); cap("chest",(-.10,.02,.862),(.10,.02,.862),.030,.030,rgb("20675f"),.02)
    def spots(v,c,b):
        rs=np.random.default_rng(3); g=np.stack(np.meshgrid(*[np.arange(-9,10)]*2,np.arange(0,32),indexing='ij'),-1).reshape(-1,3)*.036+rs.uniform(-.011,.011,(19*19*32,3)); g=g[np.abs(field(g))<.022]
        d=np.sqrt(np.min([((v-s)**2).sum(1) for s in g],0)); n=noise(v,75,2); m=(d>.0045+.003*n)&(d<.0115+.004*n)&(noise(v,95,6)>.36)&(v[:,2]>.24)&~((b=="head")&(v[:,1]<-.03)&(np.abs(v[:,0])<.056)&(v[:,2]<1.016)); c[m]=(.05,.03,.02); return c
    return finish("dash",.51,.52,spots)
def mawj():  # the wave
    A,F=rgb("0e6f95"),rgb("dff3f0"); body(A,A,F,F,skin=SK); hair(rgb("bfe7e6"),False,.012); sign("wave",F,.765,1.2); sign("wave",F,.735,1.2); sash(F); cuffs(F); return finish("surf",.52,.44,lambda v,c,b:(c.__setitem__(np.isin(b,LEG+ARM)&(np.sin(v[:,2]*70+4*np.sin(v[:,0]*30))>.80),rgb("3fb4c9")),c)[1])
def marjan():  # coral
    O,T1=rgb("e8685a"),rgb("0c4f5c"); body(T1,T1,O,O,skin=LT,girl=True); hair(O,True); [tube("head",[(x,.0,1.07),(x*1.7,.0,1.12),(x*1.5+.012,.0,1.16)],[.011,.009,.004],O,6) for x in (-.05,-.018,.022,.055)]; sign("leaf",O); pads(O,.9); sash(rgb("f3c9a5")); return finish("surf",.50,.40,cracks(rgb("e8685a"),.06,14))
def rimal():  # sand
    S1,S2=rgb("d2a566"),rgb("8b5a2b"); body(S1,S2,S1,S2,skin=BR,eye=None); ell("head",(0,.010,1.030),(.092,.092,.062),S1,.008); Z["wrap"]=S1; cap("head",(-.030,-.020,.892),(.030,-.020,.892),.034,.034,S2,.008); cape(S1,S2); sash(rgb("a03c22")); return finish("surf",.52,.40,lambda v,c,b:(c.__setitem__(np.isin(b,["chest","cape","cape2"])&(np.sin(v[:,2]*75+5*np.sin(v[:,0]*18))>.72),S2),c)[1])
def thalj():  # frost of Jabal Shams
    I1,I2=rgb("a9d5ea"),rgb("3d6f9c"); body(I2,I1,I2,I1,skin=rgb("b9d3e2"),eye=(.95,1,1)); [cap("head",(x,.02,1.05),(x*1.35,.03,1.12+.02*(i%2)),.024,.004,(.92,.97,1),.008) for i,x in enumerate((-.06,-.03,0,.03,.06))]; [cap("arm"+n,(.172*s,0,.84),(.215*s,.01,.93),.030,.004,(.92,.97,1),.008) for s,n in ((1,"L"),(-1,"R"))]; sign("gem",(.95,.99,1)); sash(I1,(.95,.99,1)); return finish("surf",.52,.42,cracks((.92,.97,1),.06,18))
def dira():  # the shield of Nizwa fort
    Z,G=rgb("8a6a35"),rgb("7b1f28"); w=1.12; body(G,Z,Z,Z,w=w,hood=Z); cap("head",(0,.01,1.055),(0,.02,1.10),.060,.018,Z,.01); [ell("head",(.070*s,-.035,.955),(.018,.040,.045),Z,.01) for s in (-1,1)]; pads(Z,w,.085); ell("chest",(0,-.03,.755),(.125,.082,.075),Z,.012); sign("fort",(.95,.80,.40),.76,1.0); sash(Z); hoopz=[(.262+.004,-.115+.0,.52)]
    b="foreL"; ell(b,(.268,-.100,.52),(.115,.018,.135),Z,.006); tube(b,[(.268+.110*sin(a),-.110,.52+.130*cos(a)) for a in np.linspace(0,math.tau,25)],[.011]*25,GO,6); orb(b,(.268,-.122,.52),(.034,.014,.034),GO); return finish("leap",.53,.38,gleam=[Z])
def sada():  # echo, who jumps on sound
    P_,L=rgb("6a2a86"),rgb("f0b63a"); body(P_,P_,L,L,skin=DK,girl=True); hair(HB,False,.03); [ell("head",(.088*s,.0,.985),(.022,.036,.038),L,.006) for s in (-1,1)]; tube("head",[(.090*cos(a),.0,.985+.105*sin(a)) for a in np.linspace(.2,math.pi-.2,13)],[.009]*13,L,6); [sign("ring",L,.755,k) for k in (.5,1.0,1.5)]; sash(L,P_); return finish("leap",.50,.46)
def zujaj():  # glass, coloured like a window
    c0=rgb("2a8f9e"); body(c0,c0,c0,c0,skin=c0,hood=c0,face=False,eye=(1,1,.9)); cap("head",(0,.01,1.05),(0,.02,1.13),.055,.006,c0,.01); [cap("arm"+n,(.17*s,.0,.82),(.225*s,.0,.90),.040,.006,c0,.01) for s,n in ((1,"L"),(-1,"R"))]
    pal=np.array([rgb("c8323a"),rgb("e8a628"),rgb("2f8f57"),rgb("2463a8"),rgb("7a3f9e"),rgb("2aa3a8")])
    def panes(v,c,b): k=np.stack([v[:,0],v[:,1]*.8,v[:,2]],1); s=np.random.default_rng(8).uniform((-.32,-.16,0),(.32,.20,1.15),(230,3)); d=np.stack([np.linalg.norm(k-q,axis=1) for q in s],1); o=np.argsort(d,1)[:,:2]; e=np.take_along_axis(d,o,1); c[:]=pal[o[:,0]%6]; c[(e[:,1]-e[:,0])<.0065]=(.03,.03,.035); return c
    return finish("leap",.52,.42,panes)
def zill():  # shadow
    K,V1=rgb("1b1a22"),rgb("8e86b8"); body(K,K,K,V1,hood=K,skin=K,face=False,eye=(.80,.75,1)); ell("head",(0,.02,1.02),(.096,.094,.090),K,.01); cap("head",(0,.06,1.07),(0,.15,1.05),.040,.010,K,.02); cape(K,V1); sash(V1); return finish("hover",.52,.38,lambda v,c,b:(c.__setitem__(np.isin(b,["cape2"])&(v[:,2]<.24),V1),c)[1])
def luban():  # frankincense smoke
    W2,G=rgb("ece3cf"),rgb("b98a3a"); body(W2,W2,G,LT,skin=LT); ell("head",(0,.004,1.042),(.090,.092,.034),W2,.006); ell("head",(0,.004,1.072),(.074,.076,.026),G,.006); beard(rgb("d9d5cc"),.030); Z["crop"]=rgb("bdb9b0"); ell("hips",(0,0,.36),(.125,.105,.17),W2,.04); cape(G,W2,.85); sash(rgb("5f7f5a")); tube("foreL",[(.224,-.065,.44),(.224,-.080,.36)],[.004,.004],GO,5); ell("foreL",(.224,-.080,.325),(.034,.034,.036),G,.004); orb("foreL",(.224,-.080,.357),(.022,.022,.010),(1,.45,.12)); return finish("hover",.52,.26)
def qamar():  # moon
    S1,N=rgb("c9d2dc"),rgb("22304a"); body(N,N,S1,S1,skin=DK,girl=True); hair(S1,True); tube("head",[(.050*sin(a),-.060,1.120-.044*cos(a)) for a in np.linspace(-1.75,1.75,25)],[.0015+.0125*max(0,1-abs(i-12)/12)**.6 for i in range(25)],(.95,.95,.90),6); cape(S1,N,.95); sign("moon",S1,.755,1.1); pads(S1,.9); sash(S1); return finish("hover",.50,.36)
HEROES=["jabal","raad","shihab","marsa","layl","wamid","sakhra","najma","nahas","nakhla","saqr","nimr","hadid","shams","jamra","mawj","marjan","rimal","thalj","dira","sada","zujaj","zill","luban","qamar"]
if __name__=="__main__":
    for n in HEROES:
        if not wanted(n): continue
        C.NAME=n; prims.clear(); hard.clear(); bones.clear(); order.clear(); rig,ob=globals()[n](); scene.frame_set(0)
        export("pieces/"+n,[rig,ob],export_animations=True,export_animation_mode="NLA_TRACKS",export_force_sampling=True)
        rig.data.pose_position="REST"; bpy.context.view_layer.update(); portrait(n,[ob],yaw=24,pitch=8,crop=.52)
        if CHECK:
            portrait(n,[ob],yaw=20,pitch=5,crop=.30,out=os.path.join(CHECK,n+"-f.png")); portrait(n,[ob],yaw=25,pitch=8,out=os.path.join(CHECK,n+"-a.png")); rig.data.pose_position="POSE"
            for t in rig.animation_data.nla_tracks: t.mute=t.name!="power"
            scene.frame_set(5); bpy.context.view_layer.update(); portrait(n,[ob],yaw=65,pitch=8,out=os.path.join(CHECK,n+"-b.png"))
        for o in (ob,rig): bpy.data.objects.remove(o)
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
