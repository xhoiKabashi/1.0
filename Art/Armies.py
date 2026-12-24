"""The other armies on the road and the drones above it. Run with blender -b -P Art/Armies.py; it
writes Armies.blend and Assets/Resources/Armies.bytes, and leaves Legends alone.

Each army is told apart by its cut, its headgear and one strong colour, because viewers see it from
behind and from far away. No army carries a party symbol or a national flag."""
import bpy, math, struct, random
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
parts=[];furs={};shades={};skins={};palette={}
for tool in ('Library','Figure'):exec((root/'Art'/(tool+'.py')).read_text(encoding='utf-8'))
BLACK='23242a';GUN='3c434c';IVORY='e6dfcd';CORD='b3914c'
metals|={GUN}

def nape(c):
    """Cropped hair on the back and sides of the skull, under a cap."""
    tube([(0,-.012,2.02,.088,.095),(0,-.004,2.08,.112,.120),(0,.004,2.16,.123,.138),(0,.008,2.26,.122,.142),(0,.012,2.33,.09,.11)],
         lambda h,k:c,20)
def buttons(c,z0=1.22,z1=1.70,n=5):
    for j in range(n):
        z=z0+(z1-z0)*j/(n-1);ball(0,.190+.012*sin((z-1.1)*4),z,.014,c,n=6)
def strap(a,b,c,r=.017):
    """A belt over the shoulder, front and back; a and b are signs of the side it starts and ends."""
    for y in (1,-1):
        limb([((a*.20,y*.05,1.815),r),((a*.17,y*.185,1.68),r),((0,y*.205,1.44),r),((b*.19,y*.172,1.17),r)],c,6)
def pack(z,w,h,d,c,flap):
    """A knapsack on the back, softly rounded, with a flap and two straps."""
    tube([(0,-.27,z-h,w*.86,d*.8),(0,-.275,z-h*.8,w,d),(0,-.275,z+h*.7,w,d),(0,-.265,z+h,w*.82,d*.8)],[c,c,flap],16)
    for s in (-1,1):limb([((s*w*.5,-.275-d*1.0,z+h*.7),.013),((s*w*.5,-.28-d*1.04,z-h*.35),.013)],HIDEd,5)
def roll(points,r,c,tie):
    limb([(p,r*(.86 if i in (0,len(points)-1) else 1)) for i,p in enumerate(points)],c,12)
    for i in range(1,len(points)-1):
        a,b=Vector(points[i]),Vector(points[i+1]);d=(b-a).normalized()*.014
        limb([(a-d,r*1.07),(a+d,r*1.07)],tie,12)

# Both hands on one long gun, carried across the chest with the muzzle up. Valley.Actor turns both
# arms together about the shoulders to level it at the hip, so the hands never leave it.
GRIP=Vector((.235,.27,1.43));AIM=Vector((-.45,.58,.68)).normalized();FORE=GRIP+AIM*.34
def along(t,up=0):return GRIP+AIM*t+Vector((0,0,up))
def bend(s):
    """Shoulder, elbow and hand of an arm that holds the gun."""
    hand=(FORE if s<0 else GRIP)-Vector((0,0,.03));top=Vector((s*.36,.005,1.70))
    return top,(top+hand)/2+(Vector((-.13,-.02,-.16)) if s<0 else Vector((.17,-.17,-.10))),hand
def hold(role,s,sleeve,fore,cuff,glove=SK,shoulder=None):
    start(role+('Left' if s<0 else 'Right'),(s*.39,0,1.713))
    shoulder_,elbow,hand=bend(s)
    p=lambda t,a,b:a.lerp(b,t)
    limb([((s*.235,0,1.735),.098),((s*.315,0,1.708),.096),(p(.35,shoulder_,elbow),.087),(p(.8,shoulder_,elbow),.078),(elbow,.073),(p(.2,elbow,hand),.069),(p(.45,elbow,hand),.062)],sleeve,14)
    limb([(p(.38,elbow,hand),.065),(p(.65,elbow,hand),.058),(p(.90,elbow,hand),.050)],fore,12)
    limb([(p(.84,elbow,hand),.058),(p(.92,elbow,hand),.058)],cuff,12)
    ball(*hand,.050,glove,.058,.052,10)
    if shoulder:
        tube([(s*.325,0,1.735,.125,.135),(s*.325,0,1.79,.118,.125),(s*.315,0,1.83,.07,.08)],shoulder,14)
def rifle(stock,bayonet=True):
    limb([(along(-.36,-.075),.030),(along(-.34,-.07),.046),(along(-.18,-.035),.036),(along(-.06,-.01),.027),(along(.10,.004),.030),(along(.52,.012),.027),(along(.74,.016),.019)],stock,9)
    limb([(along(.08,.034),.017),(along(.96,.034),.013)],GUN,8)
    limb([(along(-.02,.03),.019),(along(.12,.034),.023)],STEELd,8)
    limb([(along(.02,.036)+Vector((.02,.01,0)),.010),(along(.0,.02)+Vector((.075,.03,0)),.013)],STEEL,6)
    for t in (.40,.70):limb([(along(t,.016),.031),(along(t+.03,.016),.030)],GUN,9)
    if bayonet:limb([(along(.90,.004),.013),(along(.98,.004),.018),(along(1.04,.006),.015),(along(1.38,.012),.002)],'d5dde2',5)
def machinegun():
    limb([(along(-.42,-.05),.055),(along(-.30,-.03),.050),(along(-.12,0),.040)],WOOD,9)
    limb([(along(-.14,.01),.052),(along(.26,.02),.052)],GUN,8)
    limb([(along(.24,.024),.040),(along(.88,.024),.040)],STEELd,10)
    for j in range(7):limb([(along(.29+.085*j,.024),.045),(along(.31+.085*j,.024),.045)],GUN,10)
    limb([(along(.86,.024),.022),(along(1.02,.024),.030)],GUN,8)
    limb([(along(.08,-.02),.022),(along(.05,-.15),.020)],GUN,6)
    q=along(.12,-.03)+Vector((-.09,-.05,-.03));ball(*q,.085,'4d5a4a',.085,.085,12)
    for s in (-1,1):limb([(along(.80,0),.011),(along(.98,-.02)+Vector((s*.07,s*.04,-.17)),.008)],STEELd,5)

# The Serbs are medieval men-at-arms: pointed helmet, mail hood and short mail sleeves, a sleeveless
# red tunic slit at the front, back and sides over a longer quilted coat, bracers and tall boots.
RING,RINGd='666e76','4c535b';IRON,IRONl='737c85','8d99a3';PAD,PADd='454a48','30332f'
metals|={RING,RINGd,IRON}
def rings(h,k):return RING if (h+k)%2 else RINGd
def finer(levels,m):
    """The same profile with m bands between each pair of rings, so that a mail pattern is small."""
    out=[]
    for a,b in zip(levels,levels[1:]):out+=[tuple(p+(q-p)*t/m for p,q in zip(a,b)) for t in range(m)]
    return out+[levels[-1]]
def mail(levels,m,n=52):tube(finer(levels,m),rings,n,caps=False)
def mailsleeve(points,m,n=26):
    flat=finer([(*p,r) for p,r in points],m);limb([(q[:3],q[3]) for q in flat],rings,n)
def padded(points,c,seam):
    """A quilted sleeve: every other ring is drawn in by a seam."""
    flat=finer([(*p,r) for p,r in points],4)
    limb([(q[:3],q[3]*(.93 if h%2 else 1.03)) for h,q in enumerate(flat)],lambda h,k:c if h%4<3 else seam,12)
def bracer(a,b,r0,r1,plate,out):
    """Leather round the forearm from a to b, two straps, and a steel plate on the side facing out."""
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=(Vector(out)-d*Vector(out).dot(d)).normalized();w=d.cross(u)
    limb([(a-d*.012,r0*.96),(a,r0),(b,r1),(b+d*.012,r1*.96)],HIDE,14)
    for t in (.16,.84):q=a.lerp(b,t);r=r0+(r1-r0)*t;limb([(q-d*.012,r+.006),(q+d*.012,r+.006)],HIDEd,14)
    def f(x,y):
        t=.06+.88*y;q=(.5-x)*2.3;r=r0+(r1-r0)*t+.013
        return a.lerp(b,t)+(u*cos(q)+w*sin(q))*r
    drape(f,7,4,lambda x,y:HIDEd if x<.12 or x>.88 else plate)
def tunic(c,hem,z,rx,ry):
    """Four hanging panels; the slits between them open towards a worn hem."""
    for q in range(4):
        def f(u,v):
            gap=.015+.17*v**1.3;a=(q+1)*pi/2-gap-u*(pi/2-2*gap)
            fold=1+.030*v*cos(a*9+q)+.018*v*cos(a*17+2*q)
            z_=1.10-(1.10-z)*v+(.007*sin(a*13+q)+.004*sin(a*29))*v**6
            return (sin(a)*(.236+(rx-.236)*v**.8)*fold,cos(a)*(.186+(ry-.186)*v**.8)*fold-.008*v,z_)
        drape(f,18,10,lambda u,v:hem if v>.9 else c)
def lattice(z,rx,ry,c,top=.92,n=22):
    """Diamond stitching on the quilted coat below the tunic; the sizes are those of its skirt."""
    for s in (-1,1):
        for k in range(n):
            line_=[]
            for j in range(5):
                h=z+.05+(top-z-.05)*j/4;t=(h-z-.035)/(1.07-z-.035);a=2*pi*k/n+s*j*.155
                line_.append(((sin(a)*(rx+(.226-rx)*t**.8+.001),cos(a)*(ry+(.176-ry)*t**.8+.001)-.008*(1-t),h),.0055))
            limb(line_,c,4)
def crossbow():
    limb([(along(-.30,-.05),.036),(along(-.26,-.045),.046),(along(-.08,-.012),.036),(along(.14,.0),.034),(along(.60,.010),.030)],WOOD,9)
    limb([(along(.0,-.03),.012),(along(-.16,-.10),.010)],STEELd,6);ball(*along(.12,.036),.030,IVORY,n=8)
    side=AIM.cross(Vector((0,0,1))).normalized();tip=along(.56,.022)
    prod=[tip+side*(.44*t)-AIM*(.17*t*t) for t in (-1,-.75,-.5,-.25,0,.25,.5,.75,1)]
    limb([(q,.013+.014*(1-abs(k-4)/4)) for k,q in enumerate(prod)],STEELd,8)
    nut=along(.13,.042);limb([(prod[0],.006),(nut,.006),(prod[-1],.006)],LINEN,4)
    for t in (-1,1):limb([(tip+side*.03*t-AIM*.05,.016),(tip+side*.03*t+AIM*.02,.016)],HIDEd,6)
    limb([(along(.60,.0)-side*.055,.010),(along(.70,.0)-side*.05,.010),(along(.70,.0)+side*.05,.010),(along(.60,.0)+side*.055,.010)],STEELd,6) # stirrup
    limb([(along(.14,.045),.009),(along(.62,.045),.009)],'b99b6c',6);limb([(along(.62,.045),.016),(along(.70,.045),.002)],STEELl,6)
def broadsword(length,guard):
    x=.39;limb([((x,.53,1.29),.022),((x,.53,1.53),.021)],HIDEd,8);ball(x,.53,1.265,.040,guard,n=10)
    limb([((x,.36,1.545),.016),((x,.53,1.535),.022),((x,.70,1.545),.016)],guard,8)
    i=len(verts)
    for z,w in ((1.54,.050),(1.54+length*.82,.036),(1.54+length,.002)):
        for q in ((x,.53-w,z),(x+.011,.53,z),(x,.53+w,z),(x-.011,.53,z)):verts.append(Vector(q)-piv)
    for j in range(2):
        for k in range(4):a=i+j*4+k;b=i+j*4+(k+1)%4;face([a,b,b+4,a+4],'d5dde2' if k%2 else 'a5b1ba')
def serb(role,chief):
    red,hem=('8e2f38','c39a52') if chief else ('78363c','54282c');trim=BRASSl if chief else STEEL
    start(role+'Body',(0,0,.94));torso(red,HIDE)
    # The hanging cloth catches more sun than the chest, so its dye is a little deeper.
    skirt(.69,.325,.265,PAD,5,.02,0,PADd);lattice(.69,.325,.265,PADd);tunic('74232c' if chief else '622a30',hem,.80,.350,.280 if chief else .295)
    # The belt: a buckle and its long end hanging down.
    limb([((-.045,.198,1.062),.011),((-.045,.200,1.135),.011),((.045,.200,1.135),.011),((.045,.198,1.062),.011),((-.045,.198,1.062),.011)],trim,6)
    drape(lambda u,v:(-.075-.045*(u-.5)-.01*v,.205+.10*v,1.10-.24*v),1,4,HIDEd)
    head(HAIR)
    # Mail: a collar over the shoulders and a hood that leaves the face open.
    collar=[(0,.0,1.655,.318,.212),(0,.0,1.735,.306,.200),(0,.0,1.805,.262,.182),(0,.004,1.870,.212,.176),(0,.010,1.935,.178,.170)]
    mail(collar[chief:],4)
    def hood(u,v):
        z=2.27-.36*v;wide=.66-.50*max(0,v-.45)/.55;a=2*pi-wide-u*(2*pi-2*wide)
        return (sin(a)*(.150+.036*v**1.6),.012+cos(a)*(.160+.018*v**1.6),z)
    drape(hood,44,16,lambda u,v:rings(int(u*44+.5),int(v*16)))
    ball(0,.118,1.985,.078,HAIR,.075,.062)
    # The helmet: a riveted brow band, four ribs that meet under the spike, a small dip over the nose.
    steel=IRONl if chief else IRON;bowl=[(.03,2.225,.163,.186),(.03,2.30,.160,.182),(.03,2.38,.139,.158),(.03,2.46,.099,.112),(.03,2.52,.054,.060),(.03,2.56,.022,.024)]
    tube([(0,*q) for q in bowl]+[(0,.03,2.66,.004,.004)],[steel]*5+[trim],24)
    tube([(0,.03,2.205,.164,.187),(0,.03,2.212,.170,.193),(0,.03,2.268,.169,.192),(0,.03,2.275,.163,.186)],BRASS if chief else STEELd,24)
    for k in range(4):
        a=k*pi/2;limb([((sin(a)*rx,y+cos(a)*ry,z),.011) for y,z,rx,ry in bowl],BRASS if chief else STEELd,6)
    for k in range(12):a=(k+.5)*pi/6;ball(sin(a)*.171,.03+cos(a)*.194,2.24,.010,trim,n=6)
    ball(0,.03,2.565,.030,trim,n=10);limb([((0,.222,2.235),.020),((0,.222,2.175),.008)],BRASS if chief else STEELd,6)
    if chief:cape('6f2029',CORD,1.28,.27,.13)
    else:               # a case of bolts at the right hip
        limb([((.262,-.10,.80),.050),((.258,-.09,1.08),.062)],HIDE,10);limb([((.258,-.09,1.07),.066),((.258,-.09,1.095),.066)],HIDEd,10)
        for j in range(6):
            x,y=.258+.034*cos(j*2.4),-.09+.034*sin(j*2.4);limb([((x,y,1.07),.007),((x,y,1.19),.007)],'b99b6c',4);limb([((x,y,1.13),.016),((x,y,1.19),.013)],'d9d2c2',4)
    boots(role,'4d463d','54382a',None,-.014,'4d463d')
    for s in (-1,1):    # loose trousers tucked into tall boots, a buckled strap over each instep
        x=.135*s;name=role+('Heel' if s<0 else 'Toe');globals().update(zip(('piv','verts','faces','colors'),next(m for m in parts if m[0]==name)[1:]))
        limb([((x*1.05,.014,.66),.088),((x*1.07,.014,.54),.094),((x*1.08,.0,.45),.092)],'4d463d',14)
        limb([((x*1.08,-.004,.47),.098),((x*1.08,-.004,.435),.100),((x*1.08,-.004,.42),.094),((x*1.09,-.012,.28),.079),((x*1.10,-.008,.14),.066),((x*1.10,.0,.06),.068)],['4a3022','4a3022','664430'],16)
        limb([((x*1.10,-.006,.150),.075),((x*1.10,-.006,.175),.077)],HIDEd,12);ball(x*1.10+s*.070,.01,.163,.017,trim,n=6)
    for s in (-1,1):
        if chief:
            arm(role,s,PAD,PAD,HIDEd,None);out=(s,0,.6)
            mailsleeve([(Vector(p),r+.016) for p,r in (((s*.195,0,1.745),.004),((s*.225,0,1.738),.070),((s*.262,0,1.726),.100),((s*.315,0,1.712),.104),((s*.378,.010,1.61),.092),((s*.405,.025,1.50),.090))],4)
            bracer((s*.428,.21,1.335),(s*.400,.435,1.40),.074,.064,IRONl,out)
        else:
            hold(role,s,PAD,PAD,HIDEd);shoulder,elbow,hand=bend(s)
            q=lambda t:shoulder.lerp(elbow,t);e=lambda t:elbow.lerp(hand,t)
            padded([(q(.60),.084),(elbow,.080),(e(.34),.072)],PAD,PADd)
            mailsleeve([(Vector((s*.15,-.005,1.69)),.085),(Vector((s*.235,0,1.722)),.110),(Vector((s*.315,0,1.708)),.114),(q(.35),.108),(q(.74),.104)],4)
            bracer(e(.36),e(.88),.074,.060,IRON,(s,-.5,.4))
    if chief:broadsword(1.12,BRASSl)
    else:crossbow()

def greek(role,chief):
    navy,dark='22345f','18254a'
    start(role+'Body',(0,0,.94));torso(IVORY,'9c2b2b')
    # The jacket: open in front, with gold braid, and empty sleeves that hang down the back.
    tube([(0,-.012,1.24,.262,.200),(0,-.004,1.36,.280,.208),(0,.002,1.48,.302,.216),(0,.002,1.62,.322,.210),(0,0,1.74,.302,.188),(0,.0,1.815,.220,.150)],lambda h,k:IVORY if min(k,31-k)<4 else BRASSl if min(k,31-k)==4 else navy,32,caps=False)
    for s in (-1,1):
        drape(lambda u,v:(s*(.30+.05*v)+(u-.5)*.15,-.15-.09*sin(pi*min(1,v*1.2))-.05*v,1.74-.60*v),5,8,lambda u,v:BRASSl if v>.9 or u<.12 or u>.88 else dark)
    limb([((-.15,-.205,1.68),.010),((0,-.222,1.46),.012),((.15,-.205,1.68),.010)],BRASSl,6)
    # The fustanella: a wide kilt of many narrow pleats.
    skirt(.60 if chief else .70,.46,.42,'f1ecdf',20,.075,0,BRASSl if chief else 'd9d2c0',80)
    tube([(0,0,1.02,.250,.200),(0,0,1.075,.262,.210),(0,0,1.16,.246,.195)],'9c2b2b',22)
    head(HAIR);nape(HAIR)
    tube([(0,.02,2.215,.146,.168),(0,.012,2.30,.143,.164),(0,-.004,2.40,.120,.136),(0,-.012,2.43,.07,.08)],'b5302c',20)
    # Its long black tassel falls to the middle of the back.
    limb([((0,-.01,2.43),.018),((.05,-.10,2.44),.018),((.075,-.19,2.33),.020)],BLACK,7)
    for j in range(9):
        a=j*2*pi/9;limb([((.075+.02*cos(a),-.19+.02*sin(a),2.35),.012),((.085+.045*cos(a),-.265+.035*sin(a),2.02),.014),((.09+.06*cos(a),-.30+.04*sin(a),1.70),.004)],BLACK,5)
    if chief:cape('d8cdb4',CORD,1.18,.28,.15)
    else:strap(-1,1,HIDE)
    boots(role,IVORY,IVORY,None,.004)
    for s in (-1,1): # garters, and the clogs with their pompoms
        x=.135*s;piv_=[m for m in parts if m[0]==role+('Heel' if s<0 else 'Toe')][0]
        globals().update(piv=piv_[1],verts=piv_[2],faces=piv_[3],colors=piv_[4])
        tube([(x*1.07,.012,.53,.088,.090),(x*1.07,.012,.575,.090,.092)],BLACK,14)
        limb([((x*1.07+s*.09,.0,.55),.018),((x*1.07+s*.10,-.01,.36),.020)],BLACK,6)
        tube([(x*1.15,.066,.0,.078,.175),(x*1.15,.066,.04,.080,.176),(x*1.14,.05,.085,.070,.150),(x*1.12,.02,.125,.058,.10)],'8f2f28',16)
        limb([((x*1.15,.20,.05),.05),((x*1.15,.262,.105),.02)],'8f2f28',8);ball(x*1.15,.232,.115,.056,BLACK,n=10)
    if chief:
        arm(role,-1,navy,navy,BRASSl,None);arm(role,1,navy,navy,BRASSl,None);sabre(1.18,BRASSl,.050)
    else:
        for s in (-1,1):hold(role,s,IVORY,IVORY,BRASS)
        rifle('7d4e2c')

def plume(base,out,n,c,length,drop):
    """Cock feathers: a thick bunch that rises and spills over one side."""
    b=Vector(base);o=Vector(out).normalized();side=o.cross(Vector((0,0,1)))
    for j in range(n):
        t=(j+.5)/n;w=(j*.618%1-.5)*2;l=length*(.72+.4*(j*.382%1))
        p=b+side*(.10*w)+Vector((0,0,.03*(j%3)))
        q=p+o*l*.42+side*.09*w+Vector((0,0,.13+.05*(j%4)))
        r=p+o*l*.86+side*.17*w+Vector((0,0,-drop*(.35+.65*t)))
        limb([(p,.016),(p.lerp(q,.6)+Vector((0,0,.03)),.034),(q,.040),(q.lerp(r,.55),.034),(r,.004)],c[j%len(c)],5)
FEATHER=['1f2a28','26423a','1c2230','2c4a3c']
def italian(role,chief):
    green,dark='7b8a62','606f4b'
    start(role+'Body',(0,0,.94));torso(green,HIDE);buttons(BRASS if chief else dark)
    skirt(.62 if chief else .82,.312,.262,green,7,.045,.3,dark)
    for s in (-1,1):limb([((s*.05,.13,1.86),.030),((s*.12,.165,1.75),.020)],'a02c4a',7) # crimson collar flames
    head('3a2a20' if chief else SKd);nape(HAIR)
    if chief:           # round black hat, worn aslant, and a long cape
        tube([(0,.03,2.245,.265,.285),(0,.03,2.262,.268,.288),(0,.03,2.285,.158,.178)],BLACK,26)
        tube([(0,.03,2.27,.152,.172),(0,.025,2.37,.142,.160),(0,.02,2.43,.10,.115),(0,.02,2.45,.03,.03)],['b08a3e',BLACK,BLACK],22)
        plume((.13,.04,2.33),(.75,-.65,0),30,FEATHER,.52,.42)
        cape('56664a',CORD,1.30,.28,.13)
    else:               # steel helmet with the feathers on the right, a haversack and rolled cape
        tube([(0,.03,2.205,.176,.205),(0,.03,2.235,.168,.194),(0,.028,2.31,.156,.176),(0,.02,2.40,.118,.135),(0,.015,2.455,.05,.06),(0,.015,2.465,.01,.01)],'56633f',22)
        limb([((0,.16,2.36),.012),((0,.03,2.475),.018),((0,-.11,2.38),.012)],dark,6)
        plume((.155,.03,2.30),(.72,-.70,0),22,FEATHER,.40,.34)
        pack(1.46,.17,.17,.085,'a99a70','8f8159')
        roll([(-.22,-.27,1.42),(-.20,-.28,1.66),(0,-.285,1.73),(.20,-.28,1.66),(.22,-.27,1.42)],.052,dark,HIDEd)
        ball(.24,-.12,1.05,.075,'71805a',.045,.085,10)
        for s in (-1,1):limb([((s*.17,.12,1.80),.017),((s*.15,.205,1.55),.017),((s*.13,.19,1.18),.017)],HIDE,6)
    boots(role,green,BLACK if chief else HIDEd,None,.020 if chief else .034,None if chief else dark)
    if chief:
        arm(role,-1,green,green,'a02c4a',None,HIDEd);arm(role,1,green,green,'a02c4a',None,HIDEd);sabre(1.12,BRASS,.042)
    else:
        for s in (-1,1):hold(role,s,green,green,dark)
        rifle(WOOD)

def nazi(role,chief):
    grey,dark,collar=('3a3d42','2b2d32','4d5a52') if chief else ('66746c','505d57','3a4742')
    start(role+'Body',(0,0,.94));torso(grey,BLACK,1.05 if chief else 1);buttons(STEEL)
    skirt(.34 if chief else .82,.335 if chief else .312,.285 if chief else .262,grey,6,.045,.2,dark)
    tube([(0,-.01,1.79,.20,.155),(0,-.005,1.87,.135,.130),(0,0,1.92,.125,.122)],collar,18)
    head(SKd);nape('8a7048' if chief else HAIR)
    if chief:           # leather greatcoat and a high-peaked cap, without any badge
        for s in (-1,1):limb([((s*.13,.13,1.82),.030),((s*.10,.198,1.70),.034),((s*.012,.222,1.44),.012)],dark,8)
        tube([(0,.03,2.215,.150,.172),(0,.03,2.285,.150,.172)],collar,22)
        tube([(0,.03,2.285,.152,.174),(0,.035,2.36,.205,.225),(0,.03,2.385,.198,.215),(0,.0,2.40,.10,.11)],['4f5b55','566560','4a5650'],24)
        drape(lambda u,v:((u-.5)*.27,.165+.095*v-.12*(u-.5)**2*v,2.225-.045*v),8,2,BLACK)
        limb([((-.13,.12,2.27),.012),((0,.205,2.265),.012),((.13,.12,2.27),.012)],STEEL,6)
        limb([((-.24,-.10,1.12),.060),((-.27,-.03,1.12),.055)],BLACK,8)
    else:               # deep steel helmet, black straps, gas-mask tin and a rolled cloth
        tube([(0,.0,2.10,.205,.215),(0,.006,2.13,.196,.208),(0,.02,2.215,.170,.200),(0,.026,2.30,.158,.182),(0,.02,2.385,.122,.140),(0,.015,2.445,.055,.065),(0,.015,2.458,.01,.01)],
             lambda h,k:'46504b',24,caps=False)
        for s in (-1,1):
            limb([((s*.17,.10,1.82),.016),((s*.14,.20,1.52),.016),((s*.12,.188,1.17),.016)],BLACK,6)
            limb([((s*.18,-.09,1.82),.017),((s*.06,-.208,1.56),.017),((0,-.215,1.44),.017)],BLACK,6)
            tube([(s*.125,.205,1.07,.070,.036),(s*.125,.21,1.15,.070,.038)],BLACK,10)
        limb([((0,-.215,1.46),.018),((0,-.195,1.16),.018)],BLACK,6)
        limb([((-.21,-.215,1.10),.062),((.10,-.255,1.22),.062)],'56635c',14)
        for t in (.12,.3,.5,.7,.88):
            q=Vector((-.21,-.215,1.10)).lerp(Vector((.10,-.255,1.22)),t);limb([(q-Vector((.008,0,.003)),.067),(q+Vector((.008,0,.003)),.067)],'46504b',14)
        roll([(-.19,-.25,1.36),(0,-.27,1.36),(.19,-.25,1.36)],.060,'7a7a55',BLACK)
        ball(.22,-.15,1.06,.075,'a08d63',.05,.08,10)
    boots(role,dark if chief else '596660',BLACK,BLACK,.016)
    for s in (-1,1):hold(role,s,grey,grey,collar,BLACK if chief else SK,dark if chief else None)
    machinegun() if chief else rifle(WOOD,False)

VIOLET,VIOLETd='6b3f8e','4c2b69'
def scutum(gold):
    """A tall curved shield, held at the left; the face is painted with rays and a boss."""
    o=Vector((-.44,.60,1.22));d=Vector((-.50,.866,0)).normalized();u=Vector((d.y,-d.x,0));n,m=16,12
    def at(a,b,h):
        q=(a-.5)*2;return tuple(o+u*(.36*q)+d*(.17*(1-q*q)+h)+Vector((0,0,(b-.5)*1.34)))
    drape(lambda a,b:at(1-a,1-b,.02),n,m,lambda a,b:VIOLET if .2<b<.8 else VIOLETd)
    edge=[at(a/8,0,.012) for a in range(9)]+[at(1,b/4,.012) for b in range(1,5)]+[at(1-a/8,1,.012) for a in range(1,9)]+[at(0,1-b/4,.012) for b in range(1,5)]
    limb([(q,.022) for q in edge],gold,6)
    for line_ in ([(.5,.62),(.5,.94)],[(.5,.38),(.5,.06)],[(.60,.60),(.93,.90)],[(.40,.60),(.07,.90)],[(.60,.40),(.93,.10)],[(.40,.40),(.07,.10)]):
        (a0,b0),(a1,b1)=line_;limb([(at(a0+(a1-a0)*t/4,b0+(b1-b0)*t/4,.026),.024-.003*t) for t in range(5)],gold,6)
    drape(lambda a,b:at(a,1-b,-.012),n,m,lambda a,b:HIDE)
    ball(*(o+d*.21),.085,STEELl,.085,.10,14)
def gladius():
    x=.39;limb([((x,.53,1.33),.024),((x,.53,1.52),.022)],IVORY,8);ball(x,.53,1.30,.044,BRASS,n=9)
    tube([(x,.53,1.52,.055,.075),(x,.53,1.555,.055,.075)],BRASS,10)
    i=len(verts)
    for z,w in ((1.55,.046),(1.80,.038),(2.02,.048),(2.16,.036),(2.32,.002)):
        for q in ((x,.53-w,z),(x+.010,.53,z),(x,.53+w,z),(x-.010,.53,z)):verts.append(Vector(q)-piv)
    for j in range(4):
        for k in range(4):a=i+j*4+k;b=i+j*4+(k+1)%4;face([a,b,b+4,a+4],'d5dde2' if k%2 else 'a5b1ba')
def roman(role,chief):
    plate=BRASS if chief else STEEL
    start(role+'Body',(0,0,.94));torso(VIOLET,HIDE);skirt(.62,.325,.275,VIOLET,11,.075,.3,BRASSl if chief else VIOLETd)
    # Hoops of plate round the chest, four broad ones over the shoulders.
    for j in range(5):
        z=1.17+.092*j;w=(.248,.262,.282,.298,.310)[j];e=(.192,.200,.208,.212,.206)[j]
        tube([(0,0,z,w,e),(0,0,z+.012,w+.012,e+.012),(0,0,z+.082,w+.004,e+.004)],[BRASSl if chief else STEELd,plate],22,caps=False)
    tube([(0,0,1.62,.318,.205),(0,0,1.76,.285,.172),(0,0,1.83,.19,.135)],plate,22,caps=False)
    for s in (-1,1):
        for j in range(3):limb([((s*(.13+.07*j),.18-.03*j,1.68-.02*j),.034),((s*(.135+.07*j),.02,1.845-.035*j),.036),((s*(.13+.07*j),-.17+.03*j,1.68-.02*j),.034)],plate if j%2 else STEELl if not chief else BRASSl,8)
    for j in range(11): # studded leather straps over the tunic
        a=j*2*pi/11;b=Vector((sin(a),cos(a)*.80,0))
        limb([(b*.245+Vector((0,0,1.06)),.026),(b*.315+Vector((0,0,.76)),.030)],HIDE,5);ball(*(b*.335+Vector((0,0,.78))),.024,BRASSl,n=6)
    head(SK);aventail_=[(0,-.05,2.06,.175,.150),(0,-.02,2.11,.158,.158),(0,.02,2.20,.150,.172)]
    tube(aventail_,lambda h,k:SK if min(k,22-k)<4 else plate,22,caps=False) # neck guard
    helm(plate,BRASSl,2.47)
    for s in (-1,1):limb([((s*.135,.10,2.22),.040),((s*.128,.125,2.10),.036),((s*.09,.155,2.03),.018)],plate,7)
    crest=[((0,.03+.215*sin(t),2.27+.235*cos(t)) if not chief else (.225*sin(t),.02,2.27+.225*cos(t))) for t in [(-1.75+3.0*k/20) if not chief else (-1.45+2.9*k/20) for k in range(21)]]
    for k,q in enumerate(crest):
        q=Vector(q);c=Vector((0,.03,2.27));d=(q-c).normalized()
        limb([(q-d*.02,.026),(q+d*.10,.036),(q+d*.165,.016)],('8a55b5' if k%2 else VIOLET) if not chief else (IVORY if k%2 else 'd8cdb4'),6)
    if chief:cape(VIOLETd,CORD,1.26,.27,.13)
    else:strap(1,-1,HIDEd,.014)
    boots(role,SK,HIDE,BRASS if chief else HIDEd,0,BRASS if chief else None)
    arm(role,-1,VIOLET,SK,HIDE,plate);scutum(BRASSl);arm(role,1,VIOLET,SK,HIDE,plate);gladius()

def pennon(name,kind,a,b,c=BRASSl):
    start('Standard'+name)
    limb([((0,-.313,.91),.031),((0,-.313,3.73),.023)],WOOD,8);ball(0,-.313,3.78,.062,c);limb([((0,-.313,3.8),.03),((0,-.313,4.02),.003)],c,8)
    if kind=='square':      # a cloth hung from a cross-bar
        limb([((-.55,-.30,3.58),.022),((.55,-.30,3.58),.022)],WOOD,8)
        for s in (-1,1):ball(s*.56,-.30,3.58,.036,c)
        def f(u,v):return ((u-.5)*.98,-.29-.05*sin(u*9+v*3)*v-.05*v,3.55-.98*v)
        for back in (0,1):drape(lambda u,v:tuple(Vector(f(1-u if back else u,v))+Vector((0,.006 if back else -.006,0))),20,16,lambda u,v:c if v>.90 or abs(v-.10)<.03 or (abs(math.hypot((u-.5),(v-.5))-.24)<.035) else a)
        return
    def f(u,v):return (.03+1.40*u,-.313-.16*u+.10*sin(7*u+.6*v),3.64-.15*u+.05*sin(6*u)-v*(.90-.10*u-.28*u**5*(1-abs(2*v-1))))
    def dye(u,v):
        return b if v<.10 or v>.90 or u<.05 else a
    for back in (0,1):drape(lambda u,v:tuple(Vector(f(1-u if back else u,v))+Vector((0,.006 if back else -.006,0))),28,20,lambda u,v:dye(1-u if back else u,v))

builders={'Serb':serb,'Greek':greek,'Italian':italian,'Nazi':nazi,'Roman':roman}
for r,build in builders.items():build(r,False);build(r+'Chief',True)
pennon('Serb','edge','4a5058','8e2f38',STEEL);pennon('Greek','edge','2f4f86','d9b45a');pennon('Italian','edge','3f6240','2a2f2c')
pennon('Nazi','edge','4a504e','23242a',STEEL);pennon('Roman','square',VIOLET,VIOLETd)
wear(0)

# The drones. Forward is +Y; the origin hangs in the middle of the hull. Valley.Actor puts a rotor on
# each arm and spins it.
SHELL,SHELLl,HAZARD,EYE='4a525c','707a86','f0a02c','ff4a34'
def hub(x,y,z):
    limb([((x,y,z-.10),.050),((x,y,z+.02),.055)],BLACK,10);limb([((x,y,z-.03),.060),((x,y,z-.015),.060)],HAZARD,10)
start('ScoutBody') # a racing quadcopter with a warhead strapped under it
tube([(0,-.02,-.085,.12,.30),(0,0,-.05,.17,.37),(0,0,.03,.17,.37),(0,-.02,.085,.11,.28),(0,-.04,.10,.05,.16)],[SHELL,SHELL,SHELLl,SHELLl],20)
for sx in (-1,1):
    for sy in (-1,1):limb([((sx*.08,sy*.15,0),.056),((sx*.56,sy*.52,.03),.040)],HAZARD,8);hub(sx*.56,sy*.52,.06)
    ball(sx*.40,-.38,.055,.03,EYE if sx<0 else '58d06a',n=8)
tube([(0,-.08,.095,.085,.17),(0,-.08,.175,.080,.16)],'2c3138',4);limb([((0,-.18,.18),.014),((0,-.32,.42),.006)],BLACK,5)
ball(0,.345,.0,.085,BLACK,.07,.085,14);ball(0,.40,.0,.045,EYE,.03,.045,12)
limb([((0,-.40,-.16),.028),((0,-.28,-.16),.032),((0,-.02,-.16),.036),((0,.06,-.16),.075),((0,.22,-.16),.082),((0,.46,-.155),.016),((0,.50,-.155),.012)],['59643f']*4+['6d7a4c',BRASS],14)
for sx in (-1,0,1):limb([((sx*.05,-.40,-.16),.012),((sx*.13,-.46,-.16 if sx else -.05),.006)],'59643f',4)
for t in (-.18,.02):limb([((0,t,-.16),.050),((0,t+.03,-.16),.050)],HAZARD,10)
start('ScoutRotor')
def blades(n,r,w):
    limb([((0,0,.0),.032),((0,0,.035),.022)],HAZARD,8)
    for k in range(n):
        a=k*2*pi/n
        def f(u,v):
            q=.03+(r-.03)*u;h=(v-.5)*w*(1.1-.55*u);return (cos(a)*q-sin(a)*h,sin(a)*q+cos(a)*h,.02+h*.28)
        drape(lambda u,v:f(u,1-v),6,2,lambda u,v:HAZARD if u>.84 else 'b9c1c9')
blades(3,.40,.085)
start('BomberBody') # a heavy six-armed carrier: skids, battery case, and a rack of bombs
tube([(0,0,-.16,.26,.36),(0,0,-.11,.33,.45),(0,0,.05,.33,.45),(0,0,.13,.25,.36),(0,0,.16,.12,.18)],['59643f','59643f','6d7a4c','6d7a4c'],24)
tube([(0,-.05,.15,.20,.27),(0,-.05,.27,.18,.25)],'2c3138',4);limb([((0,.10,.20),.018),((0,.10,.52),.010)],BLACK,6);ball(0,.10,.55,.055,IVORY,.055,.03,12)
for k in range(6):
    a=k*pi/3+pi/6;x,y=.98*sin(a),.98*cos(a)
    limb([((.24*sin(a),.30*cos(a),0),.062),((x,y,.05),.040)],'59643f',10);hub(x,y,.09)
    limb([((x*.62,y*.62,.03),.058),((x*.68,y*.68,.032),.058)],HAZARD,10)
for s in (-1,1):
    for y in (-.26,.26):limb([((s*.22,y,-.10),.026),((s*.40,y*1.1,-.52),.020)],GUN,7)
    limb([((s*.40,-.46,-.52),.024),((s*.40,.46,-.52),.024)],GUN,8)
    ball(s*.20,.40,.03,.035,EYE,n=8)
ball(0,.42,-.12,.105,BLACK,n=14);ball(0,.50,-.14,.055,'7fc4ff',.03,.055,12)
def bomb(x,y,z):
    limb([((x,y,z+.02),.026),((x,y,z-.04),.066),((x,y,z-.20),.076),((x,y,z-.30),.042),((x,y,z-.34),.008)],['59643f',HAZARD,'59643f','59643f'],12)
    for k in range(4):a=k*pi/2+pi/4;limb([((x+.02*cos(a),y+.02*sin(a),z+.0),.016),((x+.075*cos(a),y+.075*sin(a),z+.09),.010)],GUN,4)
for x in (-.15,.15):
    for y in (-.17,.17):bomb(x,y,-.20)
start('BomberRotor');blades(2,.46,.11)
start('DroneBomb');bomb(0,0,.15)
start('Bolt') # shot by a crossbow; it flies towards +Y
limb([((0,-.24,0),.014),((0,.20,0),.014)],'b99b6c',6);limb([((0,.18,0),.030),((0,.34,0),.002)],STEELl,6)
for t in (0,pi/2,pi):drape(lambda u,v:(cos(t)*.055*(u*2-1),-.24+.13*v,sin(t)*.055*(u*2-1)),2,1,'d9d2c2')

assert all(len(m[2])<65536 for m in parts)
order=[r+c for r in builders for c in ('Chief','')]
for r in order:soft.update(occlusion(tuple(r+q for q in ('Body','Heel','Toe','Left','Right')),.42))
for name in ('ScoutBody','ScoutRotor','BomberBody','BomberRotor','DroneBomb','Bolt','Standard'):soft.update(occlusion(name,.42))
save(root/'Assets/Resources/Armies.bytes',order+['Scout','Bomber','Drone','Bolt','Standard'])
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Armies.blend'))
