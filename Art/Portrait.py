"""Portrait, mail and mantle. Blender local space +Y is forward, Z is up.
Run through Legends.py. One joint per export block, each with 16-bit indices.
"""
from math import exp, sqrt
rng=random.Random(1451)
def sat(x):return max(0,min(1,x))
def bell(x,c,w):return exp(-((x-c)/w)**2)
def shadeHex(col,k):
    return ''.join('%02x'%min(255,max(0,round(int(col[i:i+2],16)*k))) for i in (0,2,4))
def mixHex(c,d,t):
    return ''.join('%02x'%round(int(c[i:i+2],16)*(1-t)+int(d[i:i+2],16)*t) for i in (0,2,4))
def grid(m,n,pt,pigment,wrap=False,flip=False):
    base=len(verts)
    width=m if wrap else m+1
    for j in range(n+1):
        for i in range(width):
            verts.append(Vector(pt(i/m,j/n))-piv)
            if i==m or j==0:continue
            v=base+(j-1)*width+i
            w=base+(j-1)*width+(i+1)%width
            col=pigment((i+.5)/m,(j-.5)/n) if callable(pigment) else pigment
            face([v,w,w+width,v+width] if flip else [v,v+width,w+width,w],col)
def curve(pt,r,c,n=6,m=9):
    # Parallel transport keeps a ridge continuous around a tightly curved section.
    axes=[]
    for i in range(m+1):
        t=i/m
        tangent=(Vector(pt(min(1,t+.001)))-Vector(pt(max(0,t-.001)))).normalized()
        v=tangent.orthogonal().normalized() if not axes else tangent.cross(axes[-1][0]).normalized()
        axes.append((v.cross(tangent).normalized(),v))
    def section(u,t):
        a,b=axes[round(m*t)]
        return Vector(pt(t))+(a*cos(u*2*pi)+b*sin(u*2*pi))*(r(t) if callable(r) else r)
    grid(n,m,section,c,True,True)
def profile(keys,t):
    for k in range(1,len(keys)):
        if t<=keys[k][0]:
            u=sat((t-keys[k-1][0])/(keys[k][0]-keys[k-1][0]))
            return [a+(b-a)*u for a,b in zip(keys[k-1][1:],keys[k][1:])]
    return keys[-1][1:]
def rose(p,normal,r):
    axis=Vector(normal).normalized()
    x=axis.cross(Vector((0,0,1))).normalized()
    y=x.cross(axis).normalized()
    def pos(a=0,d=0,h=0):return Vector(p)+r*(axis*h+d*(x*cos(a)+y*sin(a)))
    for h,w,depth,c in [(0,1,.1,'49311d'),(.099,.955,.05,wire),(.148,.88,.05,'493421'),(.195,.45,.087,'785332'),(.28,.31,.07,'221b17')]:
        bar(pos(h=h),pos(h=h+depth),r*w,c,n=32)
    for i in range(12):
        a=pi*i/6
        bar(pos(a,.39,.245),pos(a,.77,.226),r*.096,brass,r*.16,n=7)
        bead(pos(a,.72,.25),r*.12,wire)
    bead(pos(h=.349),r*.24,'99918a')
joint('Head',0,.035,1.926)
# Continuous cheek, orbit, bridge and jaw planes. The eyelid openings sit
# on the same curved surface as the orbital rim, including in profile.
def facePlane(x,z):
    X=abs(x)
    y=.06+.167*sqrt(max(0,1-(x/.15)**2))
    arch=2.179+.17*X-.8*(X-.073)**2
    y+=.023*bell(z,arch,.016)*bell(X,.064,.056)
    y-=.014*bell(z,2.159,.014)*bell(X,.061,.032)
    y+=.014*bell(z,2.129,.019)*bell(X,.083,.033)
    y-=.012*bell(z,2.089,.027)*bell(X,.105,.029)
    y-=.005*bell(z,2.15,.008)*bell(X,.112,.019)
    y+=.033*bell(z,2.062,.036)*bell(X,.022,.066)
    y-=.0035*bell(X,.034+.59*(2.107-z),.006)*bell(z,2.083,.026)
    # Round the bridge into a convex tip. The alar wings meet the upper lip
    # gradually, leaving a shallow nasolabial crease rather than a sharp cut.
    y+=bell(X,0,.025)*(.022*bell(z,2.162,.041)+.042*bell(z,2.127,.036))
    y+=.021*bell(X,.024,.014)*bell(z,2.109,.013)
    y+=.008*bell(X,.016,.04)*bell(z,2.083,.023)
    d=1-(X/.023)**2-((z-2.111)/.016)**2
    if d>0:
        tipY=.28+.022*sqrt(d)
        y+=sat(d*4)*max(0,tipY-y)
    for k in range(3):
        y-=.0018*bell(z,2.202+.01*k+.003*cos(x*51+k),.0019)
        y-=.0016*bell(z,2.15-(X-.084)*(.31*k)-.003*k,.0017)*bell(X,.102,.017)
    return y
def complexion(x,z):
    X=abs(x)
    light=1.052-.18*bell(z,2.159,.018)*bell(X,.062,.038)-.12*bell(z,2.099,.005)*bell(X,.021,.021)
    light-=.18*bell(X,.034+.59*(2.107-z),.006)*bell(z,2.083,.026)
    light-=.19*sat((z-2.19)/.033)+.12*sat((X-.094)/.046)
    light+=.113*bell(X,.082,.026)*bell(z,2.128,.012)+rng.uniform(-.017,.017)
    flush=.84*bell(z,2.113,.023)*bell(X,0,.04)+.45*bell(z,2.122,.021)*bell(X,.092,.035)
    return shadeHex(mixHex('be815e','af5040',flush),light)
grid(142,100,lambda u,t:((u-.5)*.298,facePlane((u-.5)*.298,2.008+.242*t),2.008+.242*t),
     lambda u,t:complexion((u-.5)*.298,2.008+.242*t))
orb(0,.024,2.139,.148,.154,.184,'714233',30)
for s in [-1,1]:
    # Almond shaped aperture, wet lower eyelid, dark limbal rim and catchlight.
    def eye(u,t):
        X=.034+.056*u
        f=max(0,sin(pi*u))**.72
        z=2.158+.002*u+(.015*t-.0068)*f
        return (X*s,facePlane(X,2.159)+.003+.008*f-.003*(t*2-1)**2,z)
    def iris(u,t):
        x,y,z=eye(u,t)
        d=math.hypot(abs(x)-.058,z-2.16)
        if d<.004:return '150f0c'
        if d<.0082:return shadeHex('704324',.65+.25*sin(u*156+t*41)+.3*(1-t))
        if d<.0096:return '312420'
        return shadeHex('bda895',.95-.46*t**3)
    grid(36,14,eye,iris,flip=s<0)
    for h,col,w in [(1,'3a211d',.0027),(0,'a16651',.0018)]:
        curve(lambda u:eye(u,h),lambda u:w*(.6+.45*sin(pi*u)),col,6,16)
    p=Vector(eye(.384,.68));p.y+=.0017
    bead(p,.0014,'f2cc92')
    for j in range(45):
        a=rng.random()
        def eyebrow(t):
            X=.015+.078*a+.019*t
            z=2.177+.011*sin(1.8*a)+.006*t+.002*sin(j*31)+.002*sin(j)-.006*a**6
            return (s*X,facePlane(X,z)+.004,z)
        curve(eyebrow,lambda t:.0036*(1-.88*t),rng.choice(['35261e','504035','705849','453128']),4,4)
    curve(lambda t:(s*(.011+.021*t),facePlane(.011+.021*t,2.099+.004*sin(pi*t))+.001,2.099+.004*sin(pi*t)),.0021,'4d271e',6,9)
    for k in range(2):
        def trough(t):
            X=.037+.064*t
            z=2.146-.006*k-.004*sin(pi*t)+t*.008
            return (s*X,facePlane(X,z)+.0004,z)
        curve(trough,lambda t:.0007*sin(t*pi)+.0001,'975f43',5,14)
# The grey beard follows the cheek line first, flows forward under the chin,
# then parts into two wavy ends. Low relief ridges break up the highlights.
joint('Beard',0,.035,1.926)
def hairline(a,t):
    k=sin(a);b=cos(a)
    # Taper and sweep outward at the jaw, with a curl at the extremity.
    fade=sat(1-t**3.9)
    x=(.143+.015*sin(t*pi))*k*(.48+.52*fade)
    x+=.012*sin(t*10+6*k)*sin(t*pi)+.007*sin(21*a+7*t)*t
    z=2.049+.069*k*k-(.289-.044*k*k)*t+.012*sin(11*a+.6)*t*t+.01*t**7
    z+=.019*bell(k,0,.17)*t**3
    y=.074+.174*b+.088*t+.017*sin(t*12+2*k)-.026*t*k*k
    y+=.004*cos(a*31+9*t)+.005*sin(19*a+5*t)+.027*t**6
    return Vector((x,y,z))
def beardWrap(u,t):
    a=(u-.5)*pi
    pos=hairline(a,t*.948)
    return pos
grid(126,32,beardWrap,lambda u,t:shadeHex('9e917e',.51+.13*cos(u*87+9*t)+.15*t),flip=True)
def underside(u,t):
    a=(u-.5)*pi
    v=hairline(a,t*.948)
    v.y-=cos(a)*(.173-.17*t**2)
    v.z-=.04*sin(pi*t)*cos(a)
    return v
grid(54,20,underside,'766657')
for s in [-1,1]:
    for k in range(68):
        a=s*rng.uniform(.96,1.52)
        width=rng.uniform(.003,.007)
        def jaw(t):
            p=hairline(a,t**.93)
            p.y-=.063*sin(pi*t)*(1.51-abs(a))+.015*sin(4*t+8*a)
            p.z-=.024*sin(t*pi)
            p.x+=s*.012*sin(t*pi)
            return p
        curve(jaw,lambda t:width*(.4+.56*sin(t*pi)-.32*t**4),rng.choice(['b9a790','867666','91806c','60554c']),4,13)
# Several widths of taper blend the grey and ivory strands into larger locks.
for j in range(339):
    a=(j%173)/172*3.05-1.525+rng.uniform(-.013,.013)
    length=rng.uniform(1.008,1.085)
    fine=j>=173
    r=rng.uniform(.0011,.0022) if fine else rng.uniform(.0038,.0057)
    c=rng.choice(['cabea4','b3a68e','a99e8b','998977','dbd0b4','817666'])
    def strand(t):
        d=a+.038*sin(11*t+23*a)*t
        p=hairline(d,t*length)
        p.y+=(.009 if fine else .004)+.005*cos(23*a+4*t)
        p.z+=.006*sin(a*110+t*3)
        return p
    curve(strand,lambda t:r*(1-.975*t**4)*(.09+.91*sat(t*9)),lambda u,t:shadeHex(c,(.63+.42*sat(t*3))*(.94+.08*cos(2*pi*u))),4,19)
# Wisps curl around the underside and taper away from the main beard.
for j in range(208):
    a=rng.uniform(-1.49,1.49)
    phase=rng.random()*pi*2
    length=rng.uniform(.96,1.124)
    def curl(t):
        v=hairline(a,.37+t*(length-.37))
        v.y-=.048*(1-t)+.028*sin(pi*t)+.012*cos(8*t+phase)
        v.z-=.033*sin(pi*t)+.014*sin(7*t+phase)
        v.x+=.015*sin(10*t+phase)
        return v
    curve(curl,lambda t:.0048*(1-.993*t*t),rng.choice(['c2af94','b0a08a','978674','756453','897663']),4,13)
joint('Whiskers',0,.035,1.926)
# Mustache curls along the cheek and merges into the sideburns.
for s in [-1,1]:
    for j in range(94):
        a=rng.random()
        def whisker(t):
            return (s*(-.003+.113*t-.022*a*t+.012*sin(pi*t)),.256+.022*a+.023*sin(3.2*t)-.05*t**2+.004*sin(15*a+t),
                    2.092-.033*a-.09*t*t+.008*sin(4*t)-.015*a*t+.004*sin(37*a+4*t))
        curve(whisker,lambda t:.0048*(1-.94*t**3),rng.choice(['bfb092','8c7962','d3c7ac','a49984','847362']),4,11)
# The Vienna helm has a low steel skull with a gilt circlet, six rosettes,
# a riveted lower rim and a repoussé goat above the crown.
joint('Helm',0,.035,1.926)
def metal(t):
    return profile([(0,.18,.221),(.2,.184,.22),(.55,.166,.198),(.74,.141,.165),(.86,.109,.127),(.96,.07,.083),(1,.038,.045)],t)
def cap(a,t,offset=0):
    w,d=metal(t)
    return Vector(((w+offset)*sin(a),.044+(d+offset)*cos(a),2.2+.233*t+.034*cos(a)*(1-t)))
grid(96,36,lambda u,t:cap(u*2*pi,t),lambda u,t:shadeHex('857f78',.82+.16*sin(2*pi*u*4)+rng.uniform(-.035,.035)))
for a,b,r,col in [(0,.024,.005,'241c19'),(.024,.144,.009,'99632a'),(.39,.733,.008,'875524')]:
    grid(96,8,lambda u,t:cap(u*2*pi,a+(b-a)*t,r),lambda u,t:shadeHex(col,.87+.13*sin(pi*t)+.06*sin(2*pi*u*8)))
    for h in [a,b]:curve(lambda t:cap(t*2*pi,h,r),.0028,wire,6,96)
for k in range(16):
    a=k*pi/8
    bead(cap(a,.081,.009),.013 if k%2==0 else .008,wire)
for k in range(6):
    a=(k+.5)*pi/3
    rose(cap(a,.56,.008),(sin(a),cos(a),.31),.043)
for h in [.411,.678]:
    curve(lambda t:cap(2*pi*t,h+.023*abs(sin(t*pi*108)),.0092),.0019,'cca35c',4,432)
# Raised cheek planes, ridges above the eyes and an elongated tapered muzzle.
joint('Crest',0,.035,1.926)
rings([(0,.042,2.391,.128,.152),(0,.042,2.4,.134,.155),(0,.031,2.432,.098,.102)],['775027',brass],40)
loop(0,.042,2.4,.136,.156,.004,wire)
rings([(0,y,z,w,d) for z,y,w,d in [(2.409,.006,.063,.07),(2.467,.003,.053,.061),(2.537,.026,.062,.074),(2.584,.057,.074,.078),(2.624,.052,.065,.062),(2.65,.032,.042,.037)]],[brass,'8b5c26','ab7834',brass,wire],36)
haunch([(y,z,w,h) for y,z,w,h in [(.026,2.561,.06,.061),(.076,2.561,.071,.074),(.104,2.555,.065,.066),(.158,2.522,.044,.049),(.211,2.495,.033,.032),(.226,2.493,.028,.023),(.235,2.489,.009,.015)]],[brass,'b2894b',brass,'9e6f34','c59045',brass],32)
for s in [-1,1]:
    bar((.051*s,.025,2.57),(.128*s,-.065,2.599),.021,brass,.009,16)
    bar((.066*s,.024,2.575),(.127*s,-.056,2.592),.009,'704720',.001)
    orb(s*.063,.094,2.568,.007,.017,.009,'61401f',14)
    orb(s*.069,.098,2.567,.004,.009,.004,'31281e')
    curve(lambda t:(s*(.071-.008*t),.071+.049*t,2.578+.003*sin(pi*t)-.008*t),.0038,wire,7,9)
    curve(lambda t:(s*(.066-.047*t*t),.078+.155*t,2.587-.089*t+.011*sin(2*pi*t)),lambda t:.006-.004*t,wire,7,16)
    orb(s*.027,.219,2.491,.006,.008,.005,'3e2a1a')
    curve(lambda t:(s*(.043-.019*t),.156+.071*t,2.508-.036*t),.0016,'664622',5,12)
    def horn(t):
        return (s*(.038+.13*t+.025*sin(t*pi)),.029-.354*t,2.618+.132*sin(t*pi*.76)+.04*t)
    curve(horn,lambda t:(.025*(1-t)**1.28+.0049)*(1+.031*sin(91*t)),lambda u,t:shadeHex('bd904a',.84+.21*cos(u*6.28)+.04*sin(t*91)),16,60)
    for k in range(3):bead(Vector(horn(.075+k*.075))+Vector((s*.021,0,.011)),.006,wire)
# Seat the muzzle on the crown. Keep the animal's jaw longer than the forehead.
for i,p in enumerate(verts):
    q=p+piv
    y=sat((q.y-.074)/.159)
    if q.z>2.447:
        q.z-=.053*y
        q.x*=1-.078*y
        q.y-=.015*y
    q.y-=.022*sat((q.z-2.47)/.05)*sat((.12-q.y)/.07)
    # Compress the neck to bring the muzzle against the mounting plate.
    q.z-=.034*sat((q.z-2.4)/.042)
    verts[i]=q-piv
# Incised ridges and chased locks under the animal's jaw.
for s in [-1,1]:
    for k in range(9):
        u=k/8
        curve(lambda t:(s*(.023+.028*u-.021*t),.095-.031*u-.048*t,2.48-.057*t-.028*u),
              lambda t:.005*(1-.95*t),brass,5,7)
    for k in range(7):
        a=k/6
        curve(lambda t:(s*(.061-.008*t),-.006-.018*a+.036*t,2.523-.009*a-.073*t),
              lambda t:.0037*(1-.96*t),wire,4,6)
# Mail hangs from the lower rim in alternating rows. The dark backing fills
# subpixel gaps in wide shots. Separate joints keep each mesh below 65536 points.
joint('Mail',0,.035,1.926)
def mail(a,t):
    r=.169+.063*t**3+.009*cos(a*8+3*t)
    return Vector((r*sin(a),.034+r*1.16*cos(a),2.216-t*(.439-.034*cos(3*a))))
grid(54,22,lambda u,t:mail(1.055+u*(2*pi-2.11),t),'201f21',flip=True)
for j in range(27):
    t=j/26
    for k in range(36):
        a=1.06+(k+.48*(j%2))*(2*pi-2.12)/36
        center=mail(a,t)
        axis=Vector((sin(a),cos(a),0));along=Vector((cos(a),-sin(a),0))
        right=along*.83+axis*(.56 if j%2 else -.56)
        normal=Vector((-right.y,right.x,0))
        def link(u,v):
            out=right*cos(2*pi*u)+Vector((0,0,1))*sin(2*pi*u)
            return center+out*(.012+.0027*cos(2*pi*v))+normal*(.0027*sin(2*pi*v))
        grid(9,4,link,lambda u,v:shadeHex('464343',.73+.44*cos(6.28*(u+.16))+.12*cos(6.28*v)),True,True)
# A rounded Italian-style breastplate with a central arris and articulated fauld.
joint('Body',0,0,1.07)
def chest(a,t):
    w,d=profile([(0,.237,.157),(.27,.242,.178),(.38,.272,.204),(.56,.329,.242),(.64,.339,.242),(.83,.348,.199),(.92,.245,.172),(1,.169,.154)],t)
    return (w*sin(a),d*cos(a)+.018*bell(sin(a),0,.046)*max(0,cos(a)),1.032+.875*t)
grid(80,42,lambda u,t:chest(u*2*pi,t),lambda u,t:shadeHex('686662',.72+.24*sin(pi*t)+.115*cos(u*7*pi)+rng.uniform(-.022,.022)))
for j in range(4):
    def lame(u,t):
        a=2*pi*u
        h=.056+.075*j+.084*t+.076*abs(sin(a))**1.6
        p=Vector(chest(a,h))
        return p+Vector((sin(a),cos(a),0))*(.019-.015*t)
    grid(64,9,lame,lambda u,t:shadeHex('4e5053',.6+.41*sin(pi*t)))
    curve(lambda u:lame(u,0),.0056,'9a8969',6,64)
    for s in [-1,1]:
        bead(lame((s*.09)%1,.23),.008,brass)
for j in range(3):
    z=1.773+.058*j
    rings([(0,0,z,.286-.037*j,.208-.022*j),(0,0,z+.054,.241-.029*j,.179-.018*j)],'7b7a75',36)
    ellipse(z,.286-.037*j,.208-.022*j,.006,'372e21')
# Suspended leather clasp strap with double rows of saddle stitching.
def strap(t):
    return Vector(((t-.5)*.502,.248-.048*(2*t-1)**2,1.704+.051*(2*t-1)**2))
grid(44,8,lambda u,t:strap(u)+Vector((0,.004*sin(pi*t),(t-.5)*.063)),lambda u,t:shadeHex('613622',.62+.41*sin(pi*t)))
for s in [-1,1]:
    for i in range(24):
        a=Vector((0,.004,.023*s))
        bar(strap(i/24)+a,strap((i+.58)/24)+a,.0016,'ba8e58',n=4)
    bead(strap(.5+.22*s)+Vector((0,.006,0)),.008,brass)
    for k in range(9):
        t=k/8
        bead((s*(.286-.07*t),.133+.033*t,1.687-.265*t),.006,'ae8751')
# The cloak wraps the shoulder with a continuous hem. The angle of the
# ridges fans out from the pin, tapering into the folds across the back.
joint('Mantle',0,0,1.07)
def mantle(s,u,t):
    a=u*pi
    w=.213+(.114+.227*t)*sin(a*.875)**.82+.118*t*(1-u)**3
    y=.278*cos(a)-.014-.026*t*sin(a)
    z=1.778+.142*sin(a)-.041*u-.19*t**2.5+.084*t
    # Ease the shoulder into the clasp and let the fabric rest on the steel.
    z-=.064*t*(1-u)**3
    f=16.5*t-3.2*u+1.3*sin(6*u+3*t)+.26*cos(13*u)
    fold=.015*cos(f)+.004*sin(2*f+.34)+.005*cos(11*t-6*u)
    fold+=.0028*cos(41*t+11*u)*sin(t*7-3*u)+.0017*sin(57*t-18*u)
    y+=fold*cos(a)
    z+=fold*sin(a)
    g=(1-u)**5
    w+=g*t*.11
    z+=g*(.01-.024*t+.038*sin(pi*t))
    y+=g*(.041+.011*sin(19*t+2*u))
    return Vector((s*(w+fold*t),y,z))
for s in [-1,1]:
    def clothColor(u,t):
        f=16.5*t-3.2*u+1.3*sin(6*u+3*t)+.26*cos(13*u)
        return shadeHex('bb1820',.695+.179*cos(f)+.085*sin(2*f+.34)+rng.uniform(-.036,.036))
    grid(94,72,lambda u,t:mantle(s,u,t),clothColor,flip=s>0)
    for k in [0,1]:
        grid(94,10,lambda u,t:mantle(s,u,k)+Vector((-s*.12*t,0,-.13*t)),'77121b',flip=(s<0)==k)
    for k in [0,1]:
        grid(32,50,lambda u,t:mantle(s,k,t)+Vector((-s*.06*u,(1 if k else -1)*.107*u,-.081*u)),'79151d',flip=(s>0)==k)
# Draped yoke across the upper back.
grid(78,22,lambda u,t:((u-.5)*.76,-.22-.1*t-.022*cos(23*u+2*t),1.885-.405*t-.062*(u-.5)**2),lambda u,t:shadeHex('77131c',.76+.18*cos(23*u+2*t)))
joint('Clasps',0,0,1.07)
for s in [-1,1]:
    rose((s*.245,.321,1.768),(s*.31,1,.13),.071)
