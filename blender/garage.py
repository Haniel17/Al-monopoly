# The garage: read by cars.py, one function a car. x is metres from the centre line, u runs nose (0) to tail (1), z is metres up.
CARS={}
def car(f): CARS[f.__name__]=lambda n:f().done(n); return f
def bar(c,view,x,z0,z1,mat,col,taper=.97,**k): return c.decal(view,[(-x,z0),(x,z0),(x*taper,z1),(-x*taper,z1)],mat,col,both=False,**k)
def box4(x0,x1,z0,z1,s=0): return [(x0,z0),(x1,z0+s),(x1,z1+s),(x0,z1)]
def slats(c,x,z0,z1,n,col=CHR,view="front",vert=False):
    for i in range(n):
        if vert: a=-x+2*x*(i+.5)/n; c.decal(view,box4(a-.012,a+.012,z0,z1),"shine",col,off=.02,both=False)
        else: z=z0+(z1-z0)*(i+.5)/n; c.decal(view,box4(-x,x,z-.011,z+.011),"shine",col,off=.02,both=False)
    return c
def scoops(c,x,u,z,size=(.24,.34,.05)): c.b.box((x,c.y(u),z),size,"matte",BLK,bevel=.02,both=True); return c
def vents(c,u,z0,z1,n=3,w=.012,gap=.022):
    for i in range(n): c.decal("side",[(u+i*gap,z0),(u+i*gap+w,z0),(u+i*gap+w,z1),(u+i*gap,z1)],"matte",BLK)
    return c
# ----- Dodge -----
def dodge_face(c,z0,z1,x=.78): bar(c,"front",x,z0,z1,"matte",BLK); c.decal("front",box4(-.025,.025,z0,z1),"shine",CHR,off=.02,both=False); m=(z0+z1)/2; c.decal("front",box4(-x,x,m-.02,m+.02),"shine",CHR,off=.02,both=False); return c
@car
def challenger():
    c=Car("E0560F",**spec(MUSCLE)); c.glass((.36,.475),(.67,.80),[(.40,.56),(.575,.70)]); bar(c,"front",.80,.63,.82,"matte",BLK); bar(c,"front",.46,.36,.52,"matte",BLK)
    for x in (.50,.70): c.round("front",(x,.725),.078)
    bar(c,"back",.80,.80,.95,"glass",BLK); c.decal("back",box4(.16,.76,.82,.93),"glow",RED_,off=.015); bar(c,"back",.6,.32,.46,"matte",BLK)
    for x in (.18,.34): c.stripe(x-.05,x+.05,.02,.36,BLK); c.stripe(x-.05,x+.05,.84,.985,BLK)
    return scoops(c,.26,.22,1.0).mirrors(.40).pipes([.55],.33).splitter().skirt().seam([.36,.62],.36,.92).handle(.59,.86).wing(.955,1.17,1.5,.20,post=.85,ends=False)
@car
def demon():
    c=Car("3A1160",**spec(MUSCLE,W=2.0,hips=(.05,.06),rimcol=GUN,wide=.33)); c.glass((.36,.475),(.67,.80),[(.40,.56),(.575,.70)]); bar(c,"front",.82,.63,.82,"matte",BLK); bar(c,"front",.60,.32,.54,"matte",BLK)
    c.round("front",(.72,.725),.078); c.disc("front",(.50,.725),.075,"shine",GUN); c.disc("front",(.50,.725),.055,"glow",AMB,off=.016)
    bar(c,"back",.82,.80,.95,"glass",BLK); c.decal("back",box4(.16,.78,.82,.93),"glow",RED_,off=.015); bar(c,"back",.6,.32,.46,"matte",BLK)
    c.b.box((0,c.y(.23),1.0),(.95,.80,.13),"paint",c.col,bevel=.05); c.b.box((0,c.y(.23)-.40,1.01),(.80,.04,.08),"matte",BLK); c.stripe(-.62,.62,.84,.985,BLK,"matte")
    return c.mirrors(.40).pipes([.55],.33,.055).splitter(out=.05).skirt().seam([.36,.62],.36,.92).handle(.59,.86).wing(.955,1.18,1.6,.24,post=.85,ends=False)
@car
def charger():
    c=Car("B00A12",**spec(SEDAN,rimcol=GUN,hips=(.01,.03))); c.glass((.32,.45),(.68,.82),[(.35,.505),(.52,.665),(.675,.74)]); dodge_face(c,.52,.72,.50); bar(c,"front",.62,.28,.44,"matte",BLK); c.lamp("front",[(.56,.60),(.86,.66),(.86,.78),(.56,.72)])
    bar(c,"back",.86,.80,.96,"glass",BLK); c.decal("back",box4(-.82,.82,.92,.945),"glow",RED_,off=.016,both=False); c.decal("back",box4(-.82,.82,.815,.84),"glow",RED_,off=.016,both=False); c.decal("back",box4(.77,.82,.82,.94),"glow",RED_,off=.016)
    return scoops(c,.32,.2,.985,(.12,.5,.04)).mirrors(.35).pipes([.60],.32).splitter().skirt().seam([.33,.515,.685],.36,.93).handle(.48,.88).handle(.65,.90).wing(.965,1.15,1.5,.18,post=.85,ends=False)
@car
def charger69():
    c=Car("0B0B0D",**spec(MUSCLE,L=5.28,W=1.95,rim="classic",rimcol=CHR,hips=(-.01,.05),top=[(0,.68),(.010,.80),(.04,.90),(.20,.95),(.36,1.0),(.415,1.17),(.47,1.33),(.54,1.38),(.62,1.35),(.76,1.16),(.86,1.03),(.985,1.02),(1,.92)])); c.glass((.37,.475),(.64,.74),[(.41,.555),(.57,.655)]); bar(c,"front",.86,.60,.80,"matte",BLK); c.decal("front",box4(-.86,.86,.795,.815),"shine",CHR,off=.02,both=False); c.decal("front",box4(-.86,.86,.585,.605),"shine",CHR,off=.02,both=False); c.decal("front",box4(-.02,.02,.60,.80),"shine",CHR,off=.02,both=False)
    c.b.box((0,c.y(0)-.02,.52),(1.80,.12,.13),"shine",CHR,bevel=.04); c.b.box((0,c.y(1)+.02,.60),(1.76,.12,.13),"shine",CHR,bevel=.04); bar(c,"back",.80,.74,.92,"matte",BLK); c.decal("back",box4(.12,.76,.79,.87),"glow",RED_,off=.016)
    for u in (.895,.915): c.decal("side",[(u,.36),(u+.013,.36),(u+.013,1.0),(u,1.0)],"paint",RED_); 
    c.stripe(-.70,.70,.893,.907,RED_); c.stripe(-.70,.70,.913,.927,RED_); return scoops(c,.36,.26,.95,(.10,.45,.05)).mirrors(.40,CHR,out=.06).pipes([.55],.32).seam([.36,.63],.36,.90)
@car
def viper():
    c=Car("0A2F9E",**spec(GT,L=4.46,W=1.96,hips=(.05,.06),top=[(0,.50),(.012,.60),(.06,.72),(.20,.92),(.42,1.02),(.475,1.11),(.55,1.23),(.61,1.25),(.70,1.20),(.80,1.08),(.90,1.0),(.985,.98),(1,.88)],rim="five",wheels=(.17,.80,.36,.37))); c.glass((.43,.545),(.68,.80),[(.46,.68)]); bar(c,"front",.55,.36,.54,"matte",BLK); c.decal("front",box4(-.02,.02,.36,.54),"paint",c.col,off=.02,both=False); c.decal("front",box4(-.55,.55,.435,.465),"paint",c.col,off=.022,both=False)
    c.lamp("front",[(.56,.60),(.84,.66),(.80,.80),(.62,.72)]); c.decal("back",[(.55,.78),(.86,.76),(.84,.90),(.60,.90)],"glow",RED_,off=.014); bar(c,"back",.55,.36,.52,"matte",BLK)
    for x in (.20,): c.stripe(x-.12,x+.12,.02,.43,WHT); c.stripe(x-.12,x+.12,.555,.67,WHT); c.stripe(x-.12,x+.12,.81,.985,WHT)
    c.decal("side",[(.30,.42),(.345,.42),(.40,.86),(.335,.88)],"matte",BLK); return scoops(c,.52,.27,.90,(.14,.4,.05)).mirrors(.46).splitter().skirt().diffuser(5,.30).pipes([.12],.36).seam([.41,.64],.34,.84)
@car
def durango():
    c=Car("5B6168",**spec(SUV,L=5.1,rim="ten",rimcol=GUN)); c.glass((.28,.385),(.93,.965),[(.31,.475),(.49,.66),(.675,.885)]); dodge_face(c,.70,.92,.50); bar(c,"front",.70,.40,.60,"matte",BLK); c.lamp("front",[(.56,.80),(.88,.84),(.88,.97),(.56,.93)])
    bar(c,"back",.86,1.02,1.16,"glass",BLK); c.decal("back",box4(-.82,.82,1.06,1.10),"glow",RED_,off=.016,both=False); c.decal("back",box4(.60,.82,1.03,1.15),"glow",RED_,off=.018); c.b.box((.62,c.y(.63),1.79),(.04,2.0,.05),"shine",SIL,bevel=.01,both=True)
    return scoops(c,.3,.18,1.13,(.16,.4,.04)).mirrors(.31).pipes([.62],.42).skirt().seam([.29,.483,.668],.42,1.08).handle(.45,1.0).handle(.63,1.02).splitter()
def truck(col,L,W,H,face,rim="off",rimcol=GUN,clad=None,hips=(0,0),r=.42,bed=.58,cab=(.27,.33,.39,.50,.55),lift=0,**k):
    k0,k1,k2,k3,k4=cab; z=lift
    c=Car(col,L=L,W=W,top=[(0,.80+z),(.012,1.0+z),(.05,1.08+z),(k0-.01,1.16+z),(k0+.02,1.24+z),(k1,1.50+z),(k2,H-.03),(k2+.05,H),(k3,H),(k4,H-.06),(k4+.028,1.22+z),(k4+.04,1.16+z),(.985,1.16+z),(1,1.10+z)],belt=[(0,.76+z),(.05,1.0+z),(.25,1.09+z),(.6,1.12+z),(.95,1.13+z),(1,1.06+z)],low=[(0,.48+z),(.05,.38+z),(.14,.34+z),(.86,.36+z),(.95,.46+z),(1,.52+z)],plan=[(0,.84),(.015,.92),(.06,.97),(.16,.99),(.5,1),(.90,1),(.985,.985),(1,.96)],wheels=(.17,.775,r,r),roof=.72,box=.65,hips=hips,rim=rim,rimcol=rimcol,clad=clad,wide=.30)
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.transform(T((0,(c.y(bed)+c.y(.975))/2,1.2+z))@S((W*.80,c.y(.975)-c.y(bed),1.0,1))); c.cuts.append(b); return c
@car
def ram():
    c=truck("A30D10",5.9,2.12,1.95,0,clad=.07,hips=(.05,.05),r=.47,lift=.10,cab=(.26,.31,.36,.52,.555),bed=.60); c.glass((.275,.365),(.57,.60),[(.295,.415),(.43,.55)],back=False); bar(c,"front",.62,.72,1.06,"matte",BLK); c.decal("front",box4(-.62,.62,.86,.92),"matte",GUN,off=.02,both=False); c.lamp("front",[(.66,.86),(.95,.88),(.95,1.04),(.66,1.02)]); bar(c,"front",.80,.50,.66,"matte",DK)
    c.decal("back",box4(.86,1.02,.86,1.18),"glow",RED_,off=.014); bar(c,"back",.40,.96,1.10,"matte",BLK); c.b.box((0,c.y(1)+.05,.60),(1.9,.16,.18),"matte",DK,bevel=.03); return scoops(c,0,.16,1.22,(.70,.6,.09)).mirrors(.29,BLK,out=.16).seam([.285,.42,.56],.52,1.16).handle(.395,1.08).handle(.535,1.08)
@car
def hornet():
    c=Car("0E7FC2",**spec(SUV,L=4.55,W=1.86,top=[(0,.74),(.012,.90),(.05,.98),(.23,1.07),(.29,1.13),(.36,1.36),(.43,1.55),(.52,1.60),(.76,1.55),(.89,1.40),(.94,1.20),(.985,1.05),(1,.92)],wheels=(.19,.80,.37,.37),rimcol=GUN,clad=.045,box=.25)); c.glass((.30,.42),(.89,.95),[(.33,.51),(.525,.69),(.70,.84)]); bar(c,"front",.62,.66,.78,"matte",BLK); bar(c,"front",.70,.38,.56,"matte",BLK); c.lamp("front",[(.52,.78),(.84,.82),(.84,.92),(.60,.89)])
    bar(c,"back",.80,.98,1.07,"glass",BLK); c.decal("back",box4(-.78,.78,1.0,1.045),"glow",RED_,off=.016,both=False); return scoops(c,.28,.2,1.045,(.14,.3,.04)).mirrors(.34).pipes([.55],.40).seam([.32,.518,.70],.40,1.04).handle(.48,.98).handle(.66,1.0)
# ----- Bugatti -----
def bug_face(c,z0,z1,w=.17): p=[(-w,z0),(w,z0),(w*1.05,z0+(z1-z0)*.55),(w*.62,z1),(-w*.62,z1),(-w*1.05,z0+(z1-z0)*.55)]; c.decal("front",p,"shine",CHR,off=.016,both=False,round_=1); c.decal("front",[(x*.84,z0+(z-z0)*.86+.02) for x,z in p],"matte",BLK,off=.026,both=False,round_=1); return c
def bug_side(c,col,u=.475,z=(.24,.98)): # the big C behind the door
    a=np.linspace(-1.15,1.15,18); m=(z[0]+z[1])/2; h=(z[1]-z[0])/2; o=[(u+.10-.115*math.cos(t),m+h*1.0*math.sin(t)/math.sin(1.15)) for t in a]; i=[(q+.012,m+(w-m)*.93) for q,w in o]; c.decal("side",o+i[::-1],"shine",col,off=.02); return c
@car
def chiron():
    c=Car("0A3FA8",**spec(SUPER,L=4.54,W=2.04,col2="06112B",top=[(0,.46),(.012,.58),(.08,.70),(.22,.86),(.29,.93),(.36,1.05),(.45,1.18),(.52,1.21),(.62,1.18),(.75,1.09),(.88,1.0),(.985,.96),(1,.88)],hips=(.03,.05),rim="turbine")); lim=lambda z:.63 if z<.62 else .63-.12*math.sin(min(1,(z-.62)/.5)*1.5); c.two=lambda p:c.col2 if p.y/c.L+.5>(.555-.09*math.cos(((p.z-.60)/.40)*1.25)) else c.col
    c.glass((.30,.45),(.6,.7),[(.33,.565)],back=False); bug_face(c,.26,.58); c.decal("front",box4(.24,.80,.24,.42),"matte",BLK); bug_side(c,CHR)
    for k in range(4): x=.44+k*.115; c.decal("front",box4(x,x+.085,.585+k*.012,.655+k*.012),"glow",WHT,off=.016)
    c.stripe(-.015,.015,.04,.30,CHR,"shine"); c.b.box((0,c.y(.74),1.09),(.05,1.1,.05),"paint",c.col2,bevel=.02); bar(c,"back",.88,.60,.80,"matte",BLK); c.decal("back",box4(-.84,.84,.72,.745),"glow",RED_,off=.02,both=False); return c.mirrors(.35).splitter().skirt().diffuser(6,.32).pipes([.07],.42,.06)
@car
def veyron():
    c=Car("7A0A0E",**spec(SUPER,L=4.46,W=2.0,col2="050506",top=[(0,.50),(.012,.62),(.08,.74),(.22,.88),(.29,.94),(.36,1.06),(.45,1.17),(.53,1.20),(.63,1.17),(.76,1.06),(.90,.95),(.985,.90),(1,.80)],hips=(.03,.04),rim="mesh",rimcol=CHR)); c.two=lambda p:c.col2 if (p.z>.60+.34*min(1,max(0,(p.y/c.L+.12)/.25)) or p.y/c.L+.5<.0) and abs(p.x)<c.half(p.y/c.L+.5)*.99 or p.z>1.0 else c.col
    c.glass((.30,.45),(.62,.74),[(.33,.60)],back=False); bug_face(c,.28,.62,.20); c.decal("front",box4(.27,.78,.26,.42),"matte",BLK); c.lamp("front",[(.50,.60),(.82,.62),(.80,.76),(.58,.74)]); c.b.box((.36,c.y(.60),1.16),(.20,.6,.14),"shine",CHR,bevel=.06,both=True)
    for x in (.48,.72): c.disc("back",(x,.72),.085,"glow",RED_,off=.016)
    c.decal("back",box4(-.30,.30,.62,.80),"matte",BLK,both=False); return c.mirrors(.35,CHR).splitter().skirt().diffuser(5,.30).pipes([.0],.38,.09).seam([.34,.555],.34,.80)
# ----- Lamborghini -----
def ytail(c,z,xs=(.36,.56,.76),col=RED_):
    for x in xs: c.decal("back",[(x-.09,z-.07),(x-.05,z-.07),(x+.02,z),(x-.02,z)],"glow",col,off=.018); c.decal("back",box4(x,x+.09,z,z+.026),"glow",col,off=.018); c.decal("back",[(x-.02,z+.02),(x+.02,z+.02),(x-.04,z+.07),(x-.08,z+.07)],"glow",col,off=.018)
    return c
@car
def aventador():
    c=Car("F2B705",**spec(SUPER,L=4.78,W=2.03,rim="y",rimcol=GUN,hips=(.01,.04))); c.glass((.265,.42),(.60,.60),[(.30,.56)],back=False); c.patch(.60,.93,8.6,10,"matte",BLK,14,8)
    for i in range(4): u=.64+i*.07; c.patch(u,u+.035,8.8,10,"glass",GUN,4,6,off=.03)
    c.decal("front",[(.18,.20),(.86,.18),(.90,.36),(.55,.40),(.30,.30)],"matte",BLK); c.lamp("front",[(.52,.50),(.88,.62),(.90,.52),(.70,.46)]); c.decal("side",[(.60,.40),(.70,.52),(.70,.78),(.655,.74)],"matte",BLK); bar(c,"back",.88,.60,.78,"matte",BLK); ytail(c,.70)
    return c.mirrors(.33,out=.13).splitter().skirt().diffuser(6,.32).pipes([.09],.42,.07).seam([.32,.585],.30,.76).wing(.965,1.06,1.55,.22,c.col,post=.6,ends=False)
@car
def huracan():
    c=Car("3FA71B",**spec(SUPER,L=4.46,W=1.93,rim="ten",rimcol=GUN)); c.glass((.265,.43),(.62,.80),[(.30,.58)]); c.decal("front",[(.10,.20),(.84,.18),(.88,.36),(.52,.40)],"matte",BLK); c.lamp("front",[(.50,.52),(.86,.64),(.88,.54),(.62,.47)]); c.decal("side",[(.60,.36),(.69,.44),(.685,.62),(.64,.60)],"matte",BLK); bar(c,"back",.86,.58,.80,"matte",BLK); ytail(c,.72,(.52,.74))
    for i in range(3): u=.69+i*.05; c.patch(u,u+.016,8.4,10,"paint",c.col,3,6,off=.022)
    return c.mirrors(.33,BLK,out=.12).splitter().skirt().diffuser(6,.32).pipes([.40],.44,.06).seam([.32,.60],.30,.76)
@car
def urus():
    c=Car("E9B200",**spec(SUV,L=5.1,W=2.02,rim="y",rimcol=GUN,clad=.05,wheels=(.19,.79,.41,.41),box=.2,roof=.62,hips=(.01,.03),top=[(0,.72),(.012,.88),(.05,.98),(.22,1.09),(.28,1.14),(.36,1.36),(.44,1.58),(.52,1.64),(.68,1.60),(.84,1.42),(.93,1.22),(.985,1.10),(1,.98)])); c.glass((.29,.425),(.80,.92),[(.32,.50),(.515,.68),(.69,.82)]); c.decal("front",[(-.42,.62),(.42,.62),(.62,.84),(-.62,.84)],"matte",BLK,both=False); c.decal("front",[(.46,.40),(.88,.42),(.90,.66),(.66,.64)],"matte",BLK); c.lamp("front",[(.62,.88),(.92,.94),(.92,.82),(.74,.80)])
    bar(c,"back",.86,.98,1.08,"matte",BLK); ytail(c,1.03,(.55,.76)); return c.mirrors(.33,BLK).pipes([.55,.68],.42).splitter().skirt().diffuser(5,.42).seam([.305,.508,.69],.42,1.05).handle(.475,.98).handle(.65,1.0).wing(.90,1.42,1.3,.2,BLK,ends=False)
@car
def countach():
    c=Car("E9E6DD",**spec(SUPER,wheels=(.205,.785,.32,.345),L=4.2,W=2.0,top=[(0,.38),(.012,.46),(.10,.58),(.24,.75),(.30,.82),(.38,.95),(.47,1.05),(.53,1.07),(.62,1.05),(.76,.99),(.90,.93),(.985,.90),(1,.80)],sharp=True,roof=.50,rim="classic",rimcol=GOLD,hips=(.02,.05))); c.glass((.305,.465),(.62,.62),[(.33,.60)],back=False); c.patch(.62,.90,8.6,10,"matte",BLK,10,6)
    for i in range(5): u=.64+i*.05; c.patch(u,u+.028,8.8,10,"paint",c.col,3,5,off=.03)
    c.decal("front",box4(-.80,.80,.24,.34),"matte",BLK,both=False); c.decal("front",box4(.48,.84,.36,.43),"glow",AMB); c.decal("side",[(.565,.52),(.665,.55),(.665,.66),(.58,.66)],"matte",BLK); c.b.box((.80,c.y(.66),.93),(.24,.42,.20),"paint",c.col,bevel=.03,both=True); c.b.box((.80,c.y(.66)-.21,.93),(.20,.02,.15),"matte",BLK,both=True)
    bar(c,"back",.84,.56,.76,"matte",BLK); c.decal("back",box4(.46,.80,.60,.72),"glow",RED_,off=.018); c.decal("back",box4(.30,.44,.60,.72),"glow",AMB,off=.018); return c.mirrors(.34,BLK).pipes([.22,.34],.34).splitter().skirt().wing(.93,1.18,1.75,.34,c.col,post=.75)
@car
def revuelto():
    c=Car("E4570A",**spec(SUPER,L=4.95,W=2.03,rim="y",rimcol=GUN,hips=(.03,.05))); c.glass((.265,.42),(.60,.60),[(.30,.56)],back=False); c.patch(.60,.90,8.9,10,"matte",BLK,12,6); c.b.box((0,c.y(.72),1.0),(.05,1.0,.06),"paint",c.col,bevel=.02); c.decal("front",[(.10,.20),(.88,.18),(.92,.40),(.60,.34)],"matte",BLK)
    c.decal("front",[(.50,.44),(.70,.50),(.90,.44),(.90,.48),(.72,.55),(.50,.48)],"glow",WHT,off=.016); c.decal("front",[(.68,.52),(.73,.52),(.76,.62),(.71,.62)],"glow",WHT,off=.016); c.decal("side",[(.58,.30),(.70,.50),(.70,.80),(.62,.76)],"matte",BLK); bar(c,"back",.90,.50,.80,"matte",BLK); ytail(c,.72,(.50,.74))
    for x in (.12,.30): c.b.lathe([(0,0),(.09,0),(.10,.08),(.07,.08),(.06,.03),(0,.03)],"shine",SIL,T((x,c.y(1)-.02,.68))@R(-math.pi/2,4,'X'),6,both=True)
    return c.mirrors(.33,BLK,out=.13).splitter().skirt().diffuser(8,.32).seam([.32,.575],.30,.76)
# ----- Ferrari -----
FER="B8060B"
def rtail(c,xs,z,r=.085):
    for x in xs: c.disc("back",(x,z),r,"matte",BLK,off=.01); c.disc("back",(x,z),r*.82,"glow",RED_,off=.018); c.disc("back",(x,z),r*.34,"matte",BLK,off=.024)
    return c
@car
def f488():
    c=Car(FER,**spec(SUPER,L=4.57,W=1.95,rim="five")); c.glass((.265,.43),(.60,.76),[(.30,.58)]); c.decal("front",[(.12,.20),(.78,.18),(.80,.34),(.16,.36)],"matte",BLK); c.lamp("front",[(.56,.50),(.74,.56),(.88,.74),(.80,.74),(.66,.62)]); c.decal("side",[(.585,.42),(.69,.52),(.69,.80),(.655,.78)],"matte",BLK); c.decal("side",[(.61,.60),(.69,.64),(.69,.665),(.61,.625)],"paint",c.col,off=.02)
    bar(c,"back",.60,.30,.50,"matte",BLK); return rtail(c,(.66,),.72,.10).mirrors(.33,out=.12).splitter().skirt().diffuser(6,.30).pipes([.42],.46,.06).seam([.32,.575],.30,.76)
@car
def f40():
    c=Car(FER,**spec(SUPER,wheels=(.205,.785,.32,.345),L=4.36,W=1.97,box=.25,rim="five",top=[(0,.42),(.012,.50),(.08,.60),(.24,.76),(.31,.82),(.38,.95),(.46,1.08),(.53,1.12),(.62,1.09),(.78,1.0),(.90,.95),(.985,.93),(1,.84)])); c.glass((.315,.45),(.62,.86),[(.34,.56)]); c.decal("front",box4(.14,.80,.24,.36),"matte",BLK); c.lamp("front",box4(.52,.84,.46,.54,.02)); 
    for i in range(6): u=.65+i*.034; c.patch(u,u+.008,8.4,10,"paint",c.col,2,6,off=.02)
    c.decal("side",[(.585,.50),(.65,.56),(.65,.70),(.60,.70)],"matte",BLK); c.decal("side",[(.36,.30),(.44,.34),(.44,.44),(.38,.44)],"matte",BLK); bar(c,"back",.86,.52,.82,"matte",BLK); rtail(c,(.52,.74),.68,.075); y=c.y(.95)
    c.b.box((.93,y,1.09),(.05,.50,.42),"paint",c.col,bevel=.015,both=True); c.b.box((0,y,1.29),(1.90,.36,.05),"paint",c.col,bevel=.015); return c.mirrors(.35,out=.10).splitter().skirt().pipes([.0,.09],.34,.05).seam([.33,.575],.30,.78)
@car
def laferrari():
    c=Car("F0C000",**spec(SUPER,L=4.70,W=1.99,rim="y",rimcol=BLK,hips=(.05,.05))); c.glass((.265,.42),(.60,.74),[(.30,.56)]); c.patch(.44,.60,8.2,10,"paint",BLK,8,8); c.decal("front",[(.03,.18),(.80,.16),(.84,.36),(.30,.38),(.03,.30)],"matte",BLK); c.lamp("front",[(.60,.48),(.72,.52),(.90,.72),(.82,.73),(.68,.62)]); c.decal("side",[(.56,.28),(.69,.44),(.69,.80),(.64,.78),(.60,.50)],"matte",BLK); c.decal("top",[(.20,.10),(.56,.08),(.50,.20),(.24,.20)],"matte",BLK)
    bar(c,"back",.80,.34,.62,"matte",BLK); return rtail(c,(.62,),.75,.09).mirrors(.33,out=.14).splitter(out=.03).skirt().diffuser(6,.30).pipes([.36],.52,.055).seam([.32,.56],.30,.76)
@car
def testarossa():
    c=Car("C10A0E",**spec(SUPER,wheels=(.205,.785,.32,.345),L=4.48,W=1.98,box=.2,rim="classic",rimcol=SIL,hips=(-.03,.05),top=[(0,.44),(.012,.52),(.08,.61),(.24,.75),(.31,.81),(.38,.94),(.46,1.08),(.53,1.12),(.62,1.08),(.76,.98),(.90,.94),(.985,.92),(1,.82)])); c.glass((.315,.45),(.61,.74),[(.34,.58)]); c.decal("front",box4(-.60,.60,.30,.40),"matte",BLK,both=False); c.decal("front",box4(.64,.86,.32,.39),"glow",WHT); c.decal("front",box4(.50,.82,.50,.51),"matte",BLK)
    c.decal("side",[(.40,.36),(.68,.36),(.68,.72),(.44,.72)],"matte",BLK)
    for i in range(5): z=.39+i*.078; c.decal("side",[(.385,z),(.69,z),(.69,z+.03),(.385,z+.03)],"paint",c.col,off=.035)
    bar(c,"back",.88,.56,.80,"matte",BLK); c.decal("back",box4(-.84,.84,.62,.75),"glow",(.30,.01,.01),off=.014,both=False)
    for i in range(5): z=.58+i*.05; c.decal("back",box4(-.88,.88,z,z+.016),"matte",BLK,off=.025,both=False)
    return c.mirrors(.35,out=.12).splitter().skirt().pipes([.44,.56],.34)
# ----- more supercars -----
@car
def porsche911():
    c=Car("B9BEC4",**spec(SUPER,L=4.52,W=1.87,rim="five",top=[(0,.52),(.012,.64),(.06,.76),(.20,.90),(.30,.97),(.36,1.09),(.45,1.27),(.53,1.31),(.64,1.26),(.80,1.05),(.92,.90),(.985,.82),(1,.70)],belt=[(0,.48),(.05,.66),(.18,.86),(.35,.86),(.6,.90),(.8,.93),(.93,.86),(1,.66)],low=LOW,plan=[(0,.62),(.015,.72),(.06,.87),(.16,.96),(.45,.96),(.78,1),(.93,.93),(.985,.84),(1,.74)],wheels=(.20,.755,.34,.36),roof=.56,hips=(.01,.04))); c.glass((.31,.44),(.65,.78),[(.345,.54),(.555,.68)])
    c.disc("front",(.62,.72),(.125,.135),"glass",GUN,off=.012); c.disc("front",(.62,.72),(.10,.11),"glow",WHT,off=.02); c.decal("front",box4(.36,.78,.32,.46),"matte",BLK); c.decal("front",box4(-.30,.30,.30,.38),"matte",BLK,both=False)
    bar(c,"back",.80,.74,.80,"glass",BLK); c.decal("back",box4(-.80,.80,.755,.785),"glow",RED_,off=.016,both=False); 
    for i in range(6): x=.08+i*.07; c.decal("top",[(x,.82),(x+.03,.82),(x+.03,.90),(x,.90)],"matte",BLK)
    bar(c,"back",.60,.30,.44,"matte",BLK); return c.mirrors(.36).pipes([.40],.36,.06).skirt().seam([.34,.565],.32,.82).handle(.54,.80)
@car
def mclaren():
    c=Car("F26A00",**spec(SUPER,L=4.54,W=1.93,rim="ten",rimcol=GUN,hips=(.04,.05),top=[(0,.42),(.012,.52),(.08,.66),(.20,.80),(.255,.86),(.32,.99),(.42,1.15),(.50,1.19),(.60,1.16),(.72,1.06),(.86,.97),(.985,.88),(1,.78)])); c.glass((.265,.42),(.60,.80),[(.30,.60)]); c.patch(.43,.59,8.2,10,"paint",BLK,8,8)
    c.decal("front",[(.50,.46),(.66,.42),(.90,.62),(.86,.76),(.70,.70)],"matte",BLK,round_=2); c.decal("front",[(.58,.56),(.84,.66),(.84,.69),(.58,.59)],"glow",WHT,off=.02); c.decal("front",box4(-.70,.70,.18,.28),"matte",BLK,both=False); bar(c,"back",.84,.42,.74,"matte",BLK); c.decal("back",[(.42,.76),(.86,.70),(.86,.72),(.42,.785)],"glow",RED_,off=.02)
    return c.mirrors(.33,BLK,out=.13).splitter().skirt().diffuser(6,.30).pipes([.22],.60,.07).seam([.31,.60],.30,.78).wing(.95,.98,1.6,.22,c.col,ends=False)
@car
def jesko():
    c=Car("E8ECEF",**spec(SUPER,L=4.61,W=2.03,rim="turbine",rimcol=BLK,hips=(.03,.04))); c.glass((.24,.42),(.60,.60),[(.29,.58)],back=False); c.patch(.24,.42,7.2,8.3,"glass",GLS,10,3); c.patch(.62,.90,9.1,10,"matte",BLK,10,6); c.decal("front",[(.10,.18),(.86,.16),(.88,.32),(.20,.32)],"matte",BLK); c.lamp("front",[(.56,.50),(.84,.56),(.86,.70),(.74,.66)]); c.decal("side",[(.57,.36),(.70,.42),(.70,.78),(.62,.74)],"matte",BLK)
    for x in (.0,): c.stripe(-.20,-.14,.03,.24,"D98A00"); c.stripe(.14,.20,.03,.24,"D98A00")
    bar(c,"back",.86,.48,.78,"matte",BLK); c.decal("back",box4(.50,.82,.68,.72),"glow",RED_,off=.02); c.wing(.97,1.36,1.85,.40,BLK,post=.55); return c.mirrors(.33,out=.13).splitter(out=.08).skirt().diffuser(8,.32).pipes([.0],.62,.09)
@car
def huayra():
    c=Car("5C6470",**spec(SUPER,L=4.60,W=2.03,rim="y",rimcol=GUN,hips=(.05,.05))); c.glass((.26,.42),(.60,.76),[(.30,.57)]); c.decal("front",[(-.62,.22),(.62,.22),(.40,.36),(-.40,.36)],"matte",BLK,both=False)
    for q in ((.60,.60),(.73,.67)): c.disc("front",q,(.075,.085),"glass",BLK,off=.012); c.disc("front",q,(.05,.058),"glow",WHT,off=.02)
    c.stripe(-.10,.10,.03,.27,BLK); c.stripe(-.012,.012,.03,.27,CHR,"shine"); c.decal("side",[(.58,.34),(.69,.46),(.69,.76),(.62,.72)],"matte",BLK); bar(c,"back",.80,.42,.62,"matte",BLK)
    for k in range(3): c.disc("back",(.56+k*.115,.74+k*.03),.05,"glow",RED_,off=.018)
    for x,z in ((.055,.56),(.055,.67)): c.pipes([x],z,.05)
    for s_ in (-1,1): c.b.tube([(s_*(c.half(.30)*.9),c.y(.31),.78),(s_*(c.half(.3)+.10),c.y(.29),1.0)],[.02,.015],"matte",BLK); c.b.ball((s_*(c.half(.3)+.13),c.y(.285),1.05),(.12,.07,.055),"paint",c.col)
    return c.splitter().skirt().diffuser(6,.30).seam([.32,.57],.30,.76)
@car
def corvette():
    c=Car("1257C9",**spec(SUPER,L=4.63,W=1.93,rim="five",rimcol=GUN,top=[(0,.46),(.012,.56),(.08,.68),(.22,.84),(.285,.90),(.35,1.03),(.44,1.18),(.52,1.22),(.62,1.19),(.76,1.09),(.90,1.0),(.985,.98),(1,.88)])); c.glass((.29,.44),(.62,.80),[(.32,.59)]); c.decal("front",[(.30,.22),(.84,.22),(.86,.38),(.50,.36)],"matte",BLK); c.lamp("front",[(.54,.60),(.86,.70),(.86,.58),(.70,.54)]); c.decal("side",[(.555,.38),(.69,.50),(.69,.82),(.62,.86),(.60,.70)],"matte",BLK); bar(c,"back",.86,.56,.70,"matte",BLK)
    for x in (.44,.66): c.decal("back",[(x-.09,.73),(x+.10,.73),(x+.08,.83),(x-.07,.83)],"glow",RED_,off=.016)
    return c.mirrors(.34).splitter().skirt().diffuser(5,.32).pipes([.55,.68],.40).seam([.33,.59],.32,.82).wing(.96,1.06,1.6,.2,BLK,ends=False)
@car
def gtr():
    c=Car("6E747B",**spec(GT,L=4.71,W=1.93,box=.25,rim="ten",rimcol=GUN,top=[(0,.60),(.012,.72),(.05,.82),(.22,.96),(.33,1.02),(.40,1.19),(.48,1.34),(.55,1.37),(.65,1.32),(.80,1.14),(.88,1.08),(.985,1.06),(1,.96)])); c.glass((.34,.47),(.66,.82),[(.375,.56),(.575,.69)]); c.decal("front",[(-.42,.34),(.42,.34),(.50,.66),(-.50,.66)],"matte",BLK,both=False); c.decal("front",box4(-.48,.48,.54,.58),"paint",c.col,off=.02,both=False); c.lamp("front",[(.56,.60),(.80,.62),(.88,.82),(.76,.84)]); vents(c,.29,.52,.72,2)
    rtail(c,(.48,.72),.86,.085); bar(c,"back",.62,.32,.46,"matte",BLK); return scoops(c,.3,.24,.94,(.12,.2,.05)).mirrors(.38).splitter().skirt().pipes([.42,.57],.36,.06).seam([.345,.59],.34,.88).wing(.95,1.28,1.62,.24,c.col,post=.85)
@car
def astonmartin():
    c=Car("0E3B2A",**spec(GT,rim="ten")); c.glass((.39,.51),(.66,.82),[(.42,.70)]); p=[(-.46,.40),(.46,.40),(.52,.50),(.30,.66),(-.30,.66),(-.52,.50)]; c.decal("front",p,"shine",CHR,off=.012,both=False); c.decal("front",[(x*.94,.405+(z-.40)*.92) for x,z in p],"matte",BLK,off=.02,both=False); slats(c,.42,.43,.60,4); c.lamp("front",[(.60,.62),(.84,.70),(.80,.82),(.66,.76)])
    c.decal("back",[(.44,.88),(.84,.80),(.86,.84),(.48,.94)],"glow",RED_,off=.016); c.decal("side",[(.295,.60),(.36,.62),(.36,.65),(.295,.66)],"shine",CHR); return c.mirrors(.42).splitter().skirt().diffuser(5,.30).pipes([.50],.34).seam([.385,.655],.34,.84)
@car
def mustang():
    c=Car("0D3D99",**spec(MUSCLE,L=4.79,rim="ten",rimcol=GUN,top=[(0,.68),(.012,.80),(.05,.88),(.20,.98),(.35,1.03),(.41,1.17),(.48,1.34),(.55,1.39),(.64,1.36),(.78,1.17),(.86,1.10),(.985,1.08),(1,.98)])); c.glass((.36,.48),(.66,.81),[(.40,.57),(.585,.69)]); c.decal("front",[(-.52,.52),(.52,.52),(.60,.76),(-.60,.76)],"matte",BLK,both=False); bar(c,"front",.62,.30,.44,"matte",BLK); c.lamp("front",[(.64,.68),(.88,.72),(.86,.80),(.66,.80)]); bar(c,"back",.78,.78,.98,"matte",BLK)
    for x in (.42,.54,.66): c.decal("back",box4(x,x+.075,.79,.97),"glow",RED_,off=.018)
    for x in (.15,): c.stripe(x-.10,x+.10,.02,.36,WHT); c.stripe(x-.10,x+.10,.555,.655,WHT); c.stripe(x-.10,x+.10,.82,.985,WHT)
    return c.mirrors(.40).splitter().skirt().pipes([.56,.68],.32).seam([.365,.62],.36,.92).handle(.59,.86).wing(.955,1.16,1.5,.2,post=.85,ends=False)
@car
def bmwm4():
    c=Car("9AA61A",**spec(GT,L=4.79,W=1.89,rim="mesh",rimcol=GUN,top=[(0,.68),(.012,.80),(.05,.88),(.22,.98),(.33,1.04),(.40,1.21),(.47,1.37),(.55,1.41),(.66,1.37),(.80,1.17),(.87,1.11),(.985,1.09),(1,.98)],belt=[(0,.62),(.05,.80),(.2,.89),(.45,.92),(.65,.96),(.8,1.0),(.95,1.0),(1,.90)])); c.glass((.34,.465),(.67,.82),[(.375,.555),(.57,.71)])
    for g in (0,): c.decal("front",[(.035,.36),(.27,.36),(.30,.74),(.10,.80),(.035,.78)],"matte",BLK,round_=1); 
    for z in (.44,.52,.60,.68): c.decal("front",box4(.05,.27,z,z+.018),"shine",SIL,off=.022)
    c.lamp("front",[(.42,.72),(.84,.74),(.84,.84),(.46,.84)]); c.decal("front",box4(.42,.80,.32,.48),"matte",BLK); c.decal("back",[(.40,.86),(.84,.86),(.84,.96),(.50,.96)],"glow",RED_,off=.016); bar(c,"back",.64,.28,.44,"matte",BLK); c.stripe(-.45,.45,.50,.66,BLK)
    return c.mirrors(.38,BLK).splitter().skirt().pipes([.36,.50],.34,.055).seam([.345,.60],.34,.90).handle(.575,.86).wing(.96,1.13,1.4,.14,BLK,ends=False)
@car
def bentley():
    c=Car("1B2F55",**spec(GT,L=4.85,W=1.96,rim="mesh",top=[(0,.70),(.012,.82),(.05,.90),(.22,.99),(.34,1.04),(.41,1.20),(.48,1.36),(.56,1.40),(.67,1.36),(.82,1.15),(.90,1.08),(.985,1.05),(1,.95)],belt=[(0,.64),(.05,.82),(.2,.90),(.45,.92),(.65,.98),(.8,1.03),(.95,.98),(1,.90)])); c.glass((.35,.475),(.68,.84),[(.385,.57),(.585,.72)]); c.decal("front",[(-.42,.42),(.42,.42),(.46,.78),(-.46,.78)],"shine",CHR,both=False,round_=1); c.decal("front",[(-.39,.45),(.39,.45),(.42,.755),(-.42,.755)],"matte",DK,off=.018,both=False,round_=1); slats(c,.38,.47,.74,9,vert=True)
    c.round("front",(.60,.72),.10); c.round("front",(.78,.70),.065); c.disc("back",(.64,.84),(.17,.075),"shine",CHR,off=.01); c.disc("back",(.64,.84),(.15,.058),"glow",RED_,off=.018); return c.mirrors(.39).splitter().pipes([.58],.34,.07).seam([.355,.62],.36,.92).handle(.59,.88)
@car
def phantom():
    c=Car("14161C",**spec(SEDAN,L=5.7,W=2.02,H=0) if False else spec(SEDAN,L=5.6,W=2.02,col2="A9AEB6",box=.5,roof=.66,rim="disc",rimcol=CHR,wheels=(.165,.80,.41,.41),top=[(0,.86),(.010,1.06),(.03,1.12),(.24,1.16),(.33,1.20),(.38,1.38),(.44,1.57),(.52,1.64),(.68,1.62),(.78,1.46),(.86,1.22),(.97,1.14),(1,.98)],belt=[(0,.80),(.04,1.04),(.25,1.08),(.6,1.10),(.85,1.08),(.96,1.02),(1,.9)],low=[(0,.40),(.05,.28),(.14,.22),(.86,.23),(.95,.32),(1,.42)],plan=[(0,.84),(.015,.90),(.06,.96),(.16,.99),(.5,1),(.86,.98),(.95,.93),(.988,.87),(1,.80)])); c.planes=[((0,0,1.0),(0,0,1)),((0,c.y(.012),0),(0,1,0))]; c.two=lambda p:c.col2 if p.z>1.0 and p.y/c.L+.5>.012 else c.col
    c.glass((.335,.455),(.71,.84),[(.37,.53),(.545,.72)]); c.b.box((0,c.y(0)+.03,.84),(.80,.12,.56),"shine",CHR,bevel=.02); [c.b.box((-.33+i*.066,c.y(0)-.035,.83),(.018,.02,.48),"matte",DK) for i in range(11)]; c.b.cyl((0,c.y(0)+.04,1.12),(0,c.y(0)+.04,1.16),.03,"shine",CHR); c.b.ball((0,c.y(0)+.06,1.22),(.022,.055,.07),"shine",CHR,rot=R(-.5,4,'X'))
    c.lamp("front",box4(.54,.88,.86,.96)); c.decal("back",box4(.68,.84,.62,.94),"glow",RED_,off=.014); c.b.box((0,c.y(1)-.02,.52),(1.5,.08,.07),"shine",CHR,bevel=.02); return c.mirrors(.37).seam([.345,.54,.72],.36,1.06).handle(.52,.94,CHR).handle(.56,.94,CHR).pipes([.6],.36)
@car
def tesla():
    c=Car("8F9396",L=5.68,W=2.03,top=[(0,.98),(.04,1.06),(.18,1.22),(.44,1.79),(.99,1.18),(1,1.14)],belt=[(0,.94),(.04,1.02),(.5,1.12),(.97,1.15),(1,1.12)],low=[(0,.62),(.05,.42),(.9,.44),(1,.66)],plan=[(0,.90),(.04,.95),(.3,1),(.8,1),(1,.93)],wheels=(.165,.80,.44,.44),roof=.60,sharp=True,box=1,rim="disc",rimcol=DK,clad=.06,wide=.30); c.two=lambda p:c.col
    c.glass((.185,.435),(.45,.45),[(.215,.445),(.46,.66)],vb=6.2,vt=7.9,edge=8.1,back=False); c.patch(.445,.62,8.1,10,"glass",GLS,6,4); c.patch(.62,.98,8.2,10,"matte",DK,8,4); c.decal("front",box4(-.90,.90,.985,1.005),"glow",WHT,off=.014,both=False); bar(c,"front",.90,.62,.78,"matte",DK); c.decal("back",box4(-.90,.90,1.08,1.105),"glow",RED_,off=.014,both=False); bar(c,"back",.90,.68,.84,"matte",DK); return c.mirrors(.22,DK).seam([.255,.452,.64],.5,1.1)
# ----- four by fours, and cars seen every day in Oman -----
@car
def gclass():
    c=Car("0C0D0F",**spec(SUV,L=4.75,W=1.93,box=1,roof=.80,rim="ten",rimcol=SIL,clad=.05,wheels=(.18,.785,.42,.42),top=[(0,1.0),(.012,1.12),(.04,1.15),(.285,1.20),(.30,1.24),(.345,1.60),(.38,1.92),(.42,1.96),(.94,1.95),(.965,1.90),(.985,1.30),(1,1.10)],belt=[(0,.98),(.04,1.10),(.3,1.14),(.95,1.16),(1,1.06)],low=[(0,.52),(.05,.40),(.86,.40),(1,.52)],plan=[(0,.90),(.02,.96),(.1,.98),(.3,1),(.97,1),(1,.96)])); c.glass((.305,.372),(.96,.985),[(.335,.50),(.52,.68),(.70,.93)],vb=6.3,vt=7.8); c.decal("front",box4(-.40,.40,.80,1.04),"shine",CHR,both=False); c.decal("front",box4(-.37,.37,.83,1.01),"matte",BLK,off=.02,both=False); slats(c,.36,.84,1.0,3); c.round("front",(.62,.92),.125); c.b.box((.70,c.y(.05),1.19),(.14,.24,.06),"glow",AMB,bevel=.02,both=True)
    c.b.box((0,c.y(0),.62),(1.8,.14,.20),"matte",DK,bevel=.03); c.b.lathe([(0,-.12),(.36,-.12),(.38,-.06),(.38,.06),(.36,.12),(.30,.13),(0,.13)],"paint",c.col,T((0,c.y(1)+.08,1.12))@R(-math.pi/2,4,'X')); c.b.lathe([(.22,.132),(.24,.14),(.20,.14)],"shine",CHR,T((0,c.y(1)+.08,1.12))@R(-math.pi/2,4,'X')); c.decal("back",box4(.74,.86,.70,.86),"glow",RED_,off=.014); return c.mirrors(.31).seam([.32,.51,.69],.46,1.14).handle(.49,1.02,DK).handle(.66,1.02,DK)
@car
def landcruiser():
    c=Car("E9E8E3",**spec(SUV,L=5.0,W=1.98,box=.7,roof=.72,rim="steel",clad=None,wheels=(.18,.76,.43,.43),top=[(0,.92),(.012,1.10),(.04,1.18),(.26,1.24),(.29,1.29),(.345,1.58),(.40,1.86),(.46,1.92),(.86,1.90),(.94,1.82),(.965,1.50),(.985,1.22),(1,1.08)])); c.glass((.295,.39),(.94,.97),[(.33,.49),(.505,.675),(.69,.90)]); c.decal("front",box4(-.60,.60,.80,1.06),"shine",CHR,both=False); c.decal("front",box4(-.56,.56,.83,1.03),"matte",BLK,off=.018,both=False); slats(c,.56,.83,1.03,4); c.lamp("front",box4(.62,.92,.88,1.06)); bar(c,"front",.70,.50,.68,"matte",DK); c.b.box((0,c.y(0)-.0,.60),(1.86,.14,.12),"paint",c.col,bevel=.04)
    c.decal("back",box4(.70,.92,.98,1.20),"glow",RED_,off=.014); c.b.box((0,c.y(1)+.01,.62),(1.84,.14,.16),"paint",c.col,bevel=.03); c.decal("side",[(.27,.70),(.68,.70),(.68,.76),(.27,.76)],"shine",SIL); c.b.box((.66,c.y(.65),1.96),(.05,2.1,.05),"shine",SIL,bevel=.01,both=True); c.b.box((.98,c.y(.47),.46),(.16,1.9,.05),"shine",SIL,bevel=.01,both=True); return c.mirrors(.32,CHR).seam([.31,.497,.68],.48,1.14).handle(.465,1.04,CHR).handle(.645,1.04,CHR)
@car
def patrol():
    c=Car("B79A6B",**spec(SUV,L=5.15,W=2.0,box=.6,roof=.70,rim="ten",wheels=(.18,.77,.43,.43),top=[(0,.94),(.012,1.12),(.04,1.20),(.25,1.27),(.285,1.32),(.345,1.60),(.41,1.86),(.48,1.92),(.86,1.89),(.945,1.76),(.97,1.46),(.988,1.22),(1,1.08)])); c.glass((.29,.40),(.945,.975),[(.33,.49),(.505,.67),(.685,.90)]); c.decal("front",[(-.50,.72),(.50,.72),(.62,1.12),(-.62,1.12)],"matte",BLK,both=False); c.decal("front",[(.40,.72),(.50,.72),(.62,1.12),(.52,1.12)],"shine",CHR,off=.02); c.decal("front",box4(-.42,.42,.71,.76),"shine",CHR,off=.02,both=False); c.lamp("front",box4(.66,.94,.98,1.10)); c.decal("front",box4(.70,.92,.70,.94),"glow",WHT)
    c.decal("back",box4(-.90,.90,1.10,1.16),"glow",RED_,off=.014,both=False); c.b.box((0,c.y(1)+.01,.62),(1.84,.14,.16),"paint",c.col,bevel=.03); c.b.box((.66,c.y(.66),1.94),(.05,2.1,.05),"shine",SIL,bevel=.01,both=True); return c.mirrors(.32,CHR).seam([.31,.497,.68],.48,1.18).handle(.465,1.06,CHR).handle(.645,1.06,CHR).pipes([.7],.44)
@car
def hilux():
    c=truck("C8C9C6",5.3,1.86,1.82,0,rim="off",clad=.055,r=.41,cab=(.26,.32,.385,.52,.565),bed=.605); c.glass((.275,.39),(.57,.60),[(.31,.43),(.445,.565)],back=False); bar(c,"front",.55,.70,.92,"matte",BLK); slats(c,.52,.72,.90,3); c.lamp("front",[(.58,.78),(.88,.82),(.88,.96),(.58,.94)]); bar(c,"front",.72,.46,.62,"matte",DK); c.decal("back",box4(.76,.90,.78,1.08),"glow",RED_,off=.014); c.b.box((0,c.y(1)+.05,.56),(1.66,.16,.14),"shine",SIL,bevel=.03)
    y=c.y(.615); c.b.tube([(-.76,y,1.10),(-.74,y,1.66),(-.62,y,1.76),(.62,y,1.76),(.74,y,1.66),(.76,y,1.10)],.045,"shine",SIL,10); [c.b.tube([(s_*.70,y,1.68),(s_*.74,c.y(.80),1.14)],.04,"shine",SIL,10) for s_ in (-1,1)]; c.b.lathe([(0,-.12),(.34,-.12),(.37,0),(.34,.12),(.18,.12),(.16,.04),(0,.04)],"matte",BLK,T((0,c.y(.86),1.02))@R(.25,4,'X')) 
    for z,col in ((.70,"B3121A"),(.775,"0B6B33")): c.decal("side",[(.29,z),(.62,z),(.62,z+.05),(.29,z+.05)],"paint",col)
    return c.mirrors(.30,out=.13).seam([.285,.44,.575],.44,1.08).handle(.415,1.0).handle(.55,1.0)
@car
def wrangler():
    c=Car("D9500B",**spec(SUV,L=4.3,W=1.86,box=1,roof=.78,rim="off",rimcol=GUN,wheels=(.18,.78,.45,.45),col2="0B0B0C",top=[(0,1.0),(.012,1.12),(.04,1.16),(.29,1.22),(.325,1.27),(.355,1.60),(.38,1.83),(.42,1.86),(.95,1.84),(.97,1.78),(.985,1.30),(1,1.16)],belt=[(0,.98),(.04,1.10),(.3,1.15),(.95,1.16),(1,1.10)],low=[(0,.62),(.05,.50),(.86,.50),(1,.60)],plan=[(0,.70),(.02,.74),(.28,.82),(.33,.88),(.97,.88),(1,.86)])); c.planes=[((0,0,1.24),(0,0,1)),((0,c.y(.385),0),(0,1,0))]; c.two=lambda p:c.col2 if p.z>1.24 and p.y/c.L+.5>.385 else c.col
    c.glass((.33,.372),(.96,.985),[(.36,.55),(.565,.76),(.775,.94)],vb=6.3,vt=7.8); [c.decal("front",box4(-.30+i*.10-.03,-.30+i*.10+.03,.74,1.06),"matte",BLK,both=False) for i in range(7)]; c.round("front",(.49,.94),.115); c.b.box((0,c.y(0)-.10,.64),(1.7,.20,.18),"matte",DK,bevel=.03); c.b.box((0,c.y(1)+.06,.64),(1.7,.16,.18),"matte",DK,bevel=.03)
    for u,r in ((.18,.45),(.78,.45)): c.b.box((.82,c.y(u),1.02),(.36,1.12,.06),"matte",DK,bevel=.025,both=True)
    c.b.lathe([(.22,-.13),(.42,-.13),(.45,-.06),(.45,.06),(.42,.13),(.22,.13),(.16,.02),(0,.02)],"matte",BLK,T((.05,c.y(1)+.16,1.14))@R(-math.pi/2,4,'X')); c.decal("back",box4(.62,.76,.96,1.12),"glow",RED_,off=.014); return c.mirrors(.35,DK).seam([.34,.56,.765],.56,1.14).handle(.53,1.06,DK).handle(.735,1.06,DK)
@car
def defender():
    c=Car("5E6B4A",**spec(SUV,L=4.75,W=1.98,box=.85,roof=.74,rim="steel",rimcol="E8E6DE",clad=.055,wheels=(.18,.79,.43,.43),col2="EDEBE3",top=[(0,.98),(.012,1.14),(.04,1.20),(.27,1.25),(.30,1.30),(.35,1.62),(.395,1.92),(.44,1.96),(.94,1.94),(.965,1.86),(.985,1.30),(1,1.12)])); c.planes=[((0,0,1.86),(0,0,1))]; c.two=lambda p:c.col2 if p.z>1.86 else c.col; c.glass((.305,.385),(.96,.985),[(.335,.50),(.515,.68),(.76,.94)]); c.decal("front",box4(-.86,.86,.86,1.06),"matte",BLK,both=False); c.round("front",(.70,.96),.085,rim=GUN); c.decal("front",box4(.50,.58,.92,1.0),"glow",WHT,off=.018); bar(c,"front",.74,.52,.70,"matte",DK)
    c.b.lathe([(.22,-.11),(.40,-.11),(.43,0),(.40,.11),(.22,.11),(.16,.02),(0,.02)],"matte",BLK,T((0,c.y(1)+.09,1.10))@R(-math.pi/2,4,'X')); [c.decal("back",box4(.78,.88,z,z+.10),"glow",RED_,off=.014) for z in (.86,1.02)]; y0,y1=c.y(.46),c.y(.92); [c.b.box((x,(y0+y1)/2,2.04),(.03,y1-y0,.03),"matte",BLK) for x in (-.62,-.31,0,.31,.62)]; [c.b.box((0,y,2.04),(1.28,.03,.03),"matte",BLK) for y in (y0,(y0+y1)/2,y1)]; c.b.box((0,c.y(.60),2.14),(.7,.55,.18),"matte","6B4A2A",bevel=.05)
    return c.mirrors(.32,BLK).seam([.315,.508,.695],.48,1.16).handle(.475,1.06,BLK).handle(.655,1.06,BLK)
@car
def mini():
    c=Car("B0121B",**spec(SUV,L=3.8,W=1.72,box=.15,roof=.64,rim="five",col2="F2F1EC",wheels=(.17,.83,.33,.33),top=[(0,.66),(.014,.82),(.05,.92),(.20,1.0),(.28,1.05),(.34,1.22),(.41,1.38),(.50,1.43),(.76,1.40),(.89,1.32),(.94,1.10),(.985,.96),(1,.80)],belt=[(0,.60),(.05,.84),(.25,.94),(.6,.97),(.9,.98),(1,.76)],low=LOW)); c.planes=[((0,0,1.30),(0,0,1))]; c.two=lambda p:c.col2 if p.z>1.30 else c.col; c.glass((.285,.40),(.90,.955),[(.32,.545),(.565,.86)]); c.decal("front",[(-.40,.46),(.40,.46),(.46,.66),(.34,.74),(-.34,.74),(-.46,.66)],"shine",CHR,both=False); c.decal("front",[(-.36,.485),(.36,.485),(.42,.65),(.31,.715),(-.31,.715),(-.42,.65)],"matte",BLK,off=.018,both=False); slats(c,.36,.50,.70,3); c.round("front",(.60,.76),.125)
    c.stripe(.20,.34,.03,.27,c.col2); c.decal("back",box4(.60,.76,.66,.92),"shine",CHR,off=.01); c.decal("back",box4(.62,.74,.68,.90),"glow",RED_,off=.018); return c.mirrors(.33,c.col2).pipes([.06],.30,.045).skirt().seam([.30,.57],.32,.92).handle(.53,.86,CHR)
@car
def taxi(): # Muscat's white and orange
    c=Car("EFEEEA",**spec(SEDAN,L=4.85,W=1.82,rim="steel",col2="E87C0C")); c.planes=[((0,c.y(.13),0),(0,1,0)),((0,c.y(.88),0),(0,1,0)),((0,0,.30),(0,0,1))]; c.two=lambda p:c.col2 if (p.y/c.L+.5<.13 or p.y/c.L+.5>.88) and p.z>.30 else c.col; c.glass((.32,.45),(.68,.82),[(.35,.505),(.52,.665),(.675,.74)]); bar(c,"front",.44,.50,.66,"matte",BLK); slats(c,.42,.52,.65,3); bar(c,"front",.62,.28,.42,"matte",BLK); c.lamp("front",[(.50,.62),(.84,.68),(.84,.80),(.52,.74)]); c.decal("back",[(.50,.80),(.84,.80),(.84,.96),(.58,.96)],"glow",RED_,off=.014)
    c.decal("side",[(.30,.56),(.70,.56),(.70,.66),(.30,.66)],"paint",c.col2); c.b.box((0,c.y(.55),1.54),(.62,.22,.17),"glow","F6C21A",bevel=.03); 
    [c.b.box((-.24+i*.12,c.y(.55),1.54+(.03 if i%2 else -.03)),(.06,.226,.06),'matte',BLK) for i in range(5)]
    return c.mirrors(.35).pipes([.6],.30).seam([.33,.515,.685],.36,.93).handle(.48,.86).handle(.65,.88)
