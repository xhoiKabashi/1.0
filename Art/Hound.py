"""Qeni i Sharrit, run by Art/Legends.py with its helpers and those of Soldiers.py in scope.

A huge charcoal mountain dog: broad skull, hanging ears (the right one torn), tan points, a pale
bib, a studded collar and a broken chain. Each joint is one smooth sculpted body under a coat of
separate locks. A lock takes the shading normal of the skin below it, so the coat catches the
light as one soft mass. +Y is forward; QeniRig.cs turns the joints about the pivots given here."""
import numpy as np
fur=random.Random(1907)
C_BACK,C_SIDE,C_TAN,C_BIB,C_SKIN='33302f','57504a','94703f','c3b399','1f1b1a'
NOSE='17120f';metals.add(NOSE)
def mix(a,b,t):
    t=min(1,max(0,t));return ''.join('%02x'%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (0,2,4))
def ease(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)

def sculpt(bones,k=.06,h=.029):
    """One smooth skin round tapered bones (a, radius, b, radius); returns points, normals, faces."""
    ends=np.array([[*a,r] for a,r,_,_ in bones]+[[*b,r] for _,_,b,r in bones])
    lo=(ends[:,:3]-ends[:,3:]).min(0)-.09;hi=(ends[:,:3]+ends[:,3:]).max(0)+.09
    axes=[np.arange(a,b,h) for a,b in zip(lo,hi)];P=np.stack(np.meshgrid(*axes,indexing='ij'),-1);d=None
    for a,r,b,q in bones:
        a,b=np.array(a,float),np.array(b,float);ab=b-a
        t=np.clip(((P-a)@ab)/max(ab@ab,1e-9),0,1)
        e=np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(r+(q-r)*t)
        if d is None:d=e
        else:w=np.clip(.5+.5*(d-e)/k,0,1);d=d*(1-w)+e*w-k*w*(1-w)
    # Surface nets: one point in every cell the skin passes through, one quad round every edge it cuts.
    inside=d<0;size=np.array(d.shape);hits=np.zeros(size-1);where=np.zeros((*(size-1),3));quad=[]
    def part_(a,o):return a[tuple(slice(k,n-1+k) for k,n in zip(o,size))]
    for ax in range(3):
        for o in np.ndindex(2,2,2):
            if o[ax]:continue
            e=list(o);e[ax]=1;u,v=part_(d,o),part_(d,e);cut=(u<0)!=(v<0)
            at=np.array(o,float)+np.zeros((*u.shape,3));at[...,ax]=np.where(cut,u/np.where(cut,u-v,1),0)
            where+=at*cut[...,None];hits+=cut
    cells=np.argwhere(hits>0);number=np.full(size-1,-1);number[tuple(cells.T)]=range(len(cells))
    p=(cells+where[tuple(cells.T)]/hits[tuple(cells.T)][:,None])*h+lo
    for ax in range(3):
        b,c=(ax+1)%3,(ax+2)%3;step=np.eye(3,dtype=int)
        cut=np.argwhere(np.take(inside,range(size[ax]-1),ax)!=np.take(inside,range(1,size[ax]),ax))
        quad+=np.stack([number[tuple((cut-i*step[b]-j*step[c]).T)] for i,j in ((0,0),(1,0),(1,1),(0,1))],1).tolist()
    slope=np.stack(np.gradient(d,h),-1)
    i=np.clip(np.round((p-lo)/h).astype(int),0,np.array(d.shape)-1);n=slope[i[:,0],i[:,1],i[:,2]]
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    out=[]
    for f in quad:
        a,b,c=(p[f[j]] for j in (0,1,2));out.append(f if np.cross(b-a,c-a)@n[f[0]]>0 else f[::-1])
    return [Vector(q) for q in p],[Vector(q) for q in n],out
def pelt(name,pivot,bones,count,flow,length,colour,k=.06,bare=None):
    """Start a joint: its skin, then its coat. flow(p,n), length(p) and colour(p) steer the locks."""
    start(name,pivot);p,n,f=sculpt(bones,k)
    coat=furs[name]=[];tones=shades[name]=[]
    verts.extend(q-piv for q in p);coat+=[tuple(q) for q in n];tones+=[.62]*len(p)
    area=[];total=0
    for q in f:
        c=sum((p[j] for j in q),Vector())/len(q);face(q,mix(C_SKIN,colour(c),.55))
        total+=(p[q[1]]-p[q[0]]).cross(p[q[2]]-p[q[0]]).length;area.append(total)
    skins[name]=len(f)
    import bisect
    for _ in range(round(count*1.2)):
        q=f[min(len(f)-1,bisect.bisect(area,fur.random()*total))];w=[fur.random() for _ in q];s=sum(w)
        o=sum((p[j]*(a/s) for j,a in zip(q,w)),Vector());up=sum((n[j]*a for j,a in zip(q,w)),Vector()).normalized()
        if bare and bare(o):continue
        lock(o,up,flow(o,up),length(o)*fur.uniform(.7,1.25),colour(o),coat,tones)
    return coat,tones
def lock(o,up,along,L,col,coat,tones):
    d=Vector(along)+Vector((fur.gauss(0,.16),fur.gauss(0,.16),fur.gauss(0,.16)));d-=up*d.dot(up)
    if d.length<1e-4:d=up.orthogonal()
    d.normalize();side=d.cross(up).normalized();W=min(.027,.009+L*.125)*fur.uniform(.8,1.2);i=len(verts)
    droop=Vector((0,0,-.16*L))
    m=o+d*L*.5+up*L*.20;t=o+d*L+up*L*.10+droop
    for q in (o-side*W-up*.006,o+side*W-up*.006,m-side*W*.85,m+up*W*.35,m+side*W*.85,t):verts.append(q-piv)
    lit=(up+d*.22).normalized()
    coat+=[tuple((lit+side*s).normalized()) for s in (-.25,.25,-.32,0,.32,0)]
    g=fur.uniform(.86,1.12);tones+=[.42,.42,.80*g,.92*g,.80*g,min(1.2,1.12*g)]
    root_=mix(col,'000000',.22);end=mix(col,'b9ab98',fur.uniform(.02,.16))
    face([i,i+1,i+4,i+3],root_);face([i,i+3,i+2],root_);face([i+3,i+4,i+5],end);face([i+2,i+3,i+5],end)
def plain(tone=1.):
    """Points added by the ordinary helpers since the coat ended get their own face normals."""
    name,_,v,f,_=parts[-1];coat,tones=furs[name],shades[name];first=len(coat);n=[Vector() for _ in v]
    for q in f:
        if min(q)<first:continue
        c=(v[q[1]]-v[q[0]]).cross(v[q[2]]-v[q[0]])
        for i in q:n[i]+=c
    for i in range(first,len(v)):
        coat.append(tuple(n[i].normalized() if n[i].length else Vector((0,0,1))));tones.append(tone)
def grain(p,f=5):return .5+.5*sin(p.x*f*2.1+sin(p.y*f*1.7)*1.6)*cos(p.z*f*1.9+p.y*f)
def body_colour(p):
    # A dark saddle that runs down into grey flanks, a pale bib under the throat.
    c=mix(C_SIDE,C_BACK,ease(.98,1.34,p.z)+.35*(grain(p)-.5))
    bib=ease(.42,.60,p.y)*(1-ease(1.18,1.36,p.z))*(1-ease(.12,.25,abs(p.x)))
    return mix(c,C_BIB,bib*(.75+.5*(grain(p,9)-.5)))
back=lambda p,n:(n.x*.15,-1,-.30-.55*(1-ease(1.0,1.3,p.z)))
def chest_flow(p,n):return (p.x*.5,-.35,-1) if p.y>.52 else back(p,n)
pelt('QeniTorso',(0,0,1.06),[
    ((0,.28,1.17),.345,(0,-.22,1.16),.305),((0,.48,1.18),.25,(0,.55,1.02),.16),((0,.20,1.36),.17,(0,-.2,1.32),.14),
    ((.16,.34,1.24),.20,(.20,.36,.98),.16),((-.16,.34,1.24),.20,(-.20,.36,.98),.16),
    ((0,.44,1.34),.25,(0,.86,1.55),.185)],3900,chest_flow,
    lambda p:.13+.12*ease(.34,.60,p.y)+.04*(1-ease(.85,1.05,p.z)),body_colour,.10)
# Collar round the neck, over the fur: leather, brass studs, a buckle and what is left of a chain.
axis=Vector((0,.42,.21)).normalized();mid_=Vector((0,.70,1.462));up_=Vector((1,0,0)).cross(axis)
def ring(a,r=.262,off=0):return mid_+Vector((1,0,0))*r*cos(a)+up_*r*1.04*sin(a)+axis*off
i=len(verts);N=36
for a in range(N):
    for r,off in ((.262,-.045),(.276,-.03),(.276,.03),(.262,.045)):verts.append(ring(a*2*pi/N,r,off)-piv)
for a in range(N):
    for q in range(3):
        b=(a+1)%N;f=[i+a*4+q,i+b*4+q,i+b*4+q+1,i+a*4+q+1]
        c=(verts[f[1]]-verts[f[0]]).cross(verts[f[2]]-verts[f[0]])
        face(f if c.dot(verts[f[0]]+piv-mid_)>0 else f[::-1],'5b3420')
for a in range(12):ball(*ring((a+.5)*2*pi/12,.280),.022,BRASSl,n=8)
buckle=ring(-pi/2+.35,.285);ball(*buckle,.05,BRASS,.02,.05,8)
link=ring(-pi/2-.1,.29)
for j in range(6):
    q=link+Vector((.012*sin(j*2),.01*j,-.058*j))
    pts_=[q+Vector((.022*cos(t)*(1 if j%2 else .35),.022*cos(t)*(.35 if j%2 else 1),.036*sin(t))) for t in [k*pi/4 for k in range(9)]]
    limb([(p,.0095) for p in pts_],STEEL,5)
plain()
pelt('QeniRump',(0,-.12,1.16),[
    ((0,-.02,1.15),.295,(0,-.42,1.17),.262),((0,-.40,1.24),.245,(0,-.70,1.19),.205),
    ((.13,-.52,1.12),.20,(.15,-.50,.98),.16),((-.13,-.52,1.12),.20,(-.15,-.50,.98),.16)],2300,back,
    lambda p:.13+.05*(1-ease(.9,1.1,p.z)),body_colour,.10)

def head_colour(p):
    c=mix(C_SIDE,C_BACK,ease(1.50,1.66,p.z)+.25*(grain(p,9)-.5))
    x=abs(p.x)
    cheek=ease(.07,.13,x)*(1-ease(1.50,1.60,p.z))*ease(1.0,1.15,p.y);muzzle=ease(1.30,1.42,p.y)*ease(.045,.085,x)*(1-ease(1.52,1.58,p.z))
    brow=1 if (x-.085)**2+(p.y-1.245)**2+(p.z-1.745)**2<.036**2 else 0
    return mix(c,C_TAN,max(.85*cheek,.8*muzzle,brow))
def head_flow(p,n):return (p.x*1.2,-1,-.15) if p.y>1.15 or p.z>1.6 else (p.x*1.5,-.8,-.7)
pelt('QeniHead',(0,.84,1.50),[
    ((0,.96,1.625),.20,(0,1.13,1.625),.182),((.09,1.04,1.64),.155,(.085,1.17,1.62),.13),((-.09,1.04,1.64),.155,(-.085,1.17,1.62),.13),
    ((.125,1.09,1.54),.13,(.08,1.25,1.525),.10),((-.125,1.09,1.54),.13,(-.08,1.25,1.525),.10),
    ((0,1.20,1.585),.14,(0,1.59,1.54),.094),((.062,1.32,1.51),.070,(.055,1.55,1.495),.058),((-.062,1.32,1.51),.070,(-.055,1.55,1.495),.058),
    ((.085,1.19,1.715),.045,(.05,1.25,1.705),.038),((-.085,1.19,1.715),.045,(-.05,1.25,1.705),.038),
    ((0,.80,1.53),.165,(0,.98,1.58),.18)],2600,head_flow,
    lambda p:.020+.085*(1-ease(.98,1.32,p.y))+.05*ease(.11,.19,abs(p.x))*(1-ease(1.5,1.62,p.z)),head_colour,.045,
    lambda p:p.y>1.60 or (abs(abs(p.x)-.098)<.032 and abs(p.z-1.668)<.026 and p.y>1.2))
ball(0,1.672,1.566,.058,NOSE,.040,.044,12)
for s in (-1,1):
    ball(s*.028,1.706,1.560,.013,'050404',.010,.010,8)
    ball(s*.099,1.268,1.668,.030,'120d0b',.018,.024,10);ball(s*.099,1.276,1.668,.021,'b06a1c',.017,.019,10)
    ball(s*.099,1.2885,1.669,.010,NOSE,.008,.013,8);ball(s*.094,1.294,1.676,.004,'fff3d6',n=6)
    limb([((s*.052,1.275,1.690),.014),((s*.100,1.283,1.703),.016),((s*.148,1.235,1.692),.012)],C_BACK,7) # a level, heavy lid
    limb([((s*.012,1.655,1.475),.012),((s*.062,1.60,1.462),.017),((s*.088,1.46,1.452),.016),((s*.092,1.32,1.462),.010)],'16100f',7)
    limb([((s*.050,1.612,1.475),.017),((s*.053,1.622,1.42),.013),((s*.054,1.618,1.372),.002)],'e6dcc2',8)
    for j in range(5):
        y=1.565-.045*j;limb([((s*(.064+.004*j),y,1.468),.013),((s*(.064+.004*j),y,1.432-.006*(j%2)),.003)],'ddd2b6',6)
    for j in range(2):limb([((s*(.014+.018*j),1.645-.006*j,1.475),.009),((s*(.014+.018*j),1.650-.006*j,1.442),.003)],'e6dcc2',6)
limb([((0,1.30,1.462),.075),((0,1.55,1.468),.05)],'4a1719',10)
for j in range(3):limb([((.115+.012*j,1.17-.02*j,1.765+.004*j),.007),((.090+.02*j,1.31,1.60-.012*j),.005)],'8c5f58',5)
plain()
def ear(s):
    # A soft triangle that folds at its root and hangs beside the cheek.
    torn=s>0;i=len(verts);name=parts[-1][0];coat,tones=furs[name],shades[name];R,Q=9,8
    def at(u,v):
        w=(.112*(1-v**1.9)+.012)*(1 if not torn or v<.6 else .55)
        y=1.045+.065*v+(u-.5)*2*w;long_=.29 if not torn else .21
        return Vector((s*(.150+.135*sin(min(1,v*1.9)*pi/2)+.018*cos((u-.5)*pi)-.02*v),y,1.775+.030*sin(min(1,v*2.4)*pi)-long_*v**1.25))
    for a in range(R):
        for b in range(Q):verts.append(at(a/(R-1),b/(Q-1))-piv);coat.append((s*.85,.1,.5));tones.append(.8)
    for a in range(R-1):
        for b in range(Q-1):p=i+a*Q+b;face([p,p+1,p+Q+1,p+Q],'2a2523')
    for _ in range(480):
        u,v=fur.random(),fur.random()**.8;o=at(u,v)+Vector((s*.004,0,0));n=Vector((s*.85,.12,.45*(1-v)+.12)).normalized()
        lock(o,n,(0,(u-.5)*.5,-1) if v>.18 else (s,0,.1),.055+.035*v,mix('1f1c1b','37302c',fur.random()*.6),coat,tones)
for s in (-1,1):ear(s)

pelt('QeniJaw',(0,1.10,1.46),[((0,1.08,1.445),.095,(0,1.32,1.405),.078),((0,1.32,1.405),.078,(0,1.575,1.415),.050)],520,
    lambda p,n:(p.x,-1,-.5),lambda p:.022+.060*(1-ease(1.2,1.5,p.y)),lambda p:mix(C_TAN,C_BACK,ease(1.40,1.56,p.y)),.04,lambda p:p.z>1.43)
limb([((0,1.25,1.445),.050),((0,1.45,1.462),.046),((0,1.58,1.458),.030)],'a8454a',10)
for s in (-1,1):
    limb([((s*.040,1.585,1.435),.014),((s*.044,1.600,1.50),.003)],'e6dcc2',7)
    for j in range(5):limb([((s*(.052+.004*j),1.55-.045*j,1.44),.011),((s*(.052+.004*j),1.55-.045*j,1.474),.003)],'ddd2b6',6)
plain()

leg_down=lambda p,n:(n.x*.1,-.35,-1)
def leg_colour(p):return mix(mix(C_TAN,C_BIB,.25*(1-ease(.05,.2,p.z))),mix(C_SIDE,C_BACK,.35+.5*(grain(p,8)-.5)),ease(.30,.62,p.z))
def paw(name,pivot,x,y):
    toes=[((x+t*.040,y+.075,.068),.040,(x+t*.046,y+.150-.018*abs(t),.042),.034) for t in (-1.5,-.5,.5,1.5)]
    pelt(name,pivot,[((x,y-.01,.135),.060,(x,y+.05,.078),.070)]+toes,420,lambda p,n:(0,1,-.3),lambda p:.034,leg_colour,.022)
    for t in (-1.5,-.5,.5,1.5):limb([((x+t*.046,y+.175-.018*abs(t),.045),.011),((x+t*.048,y+.215-.018*abs(t),.014),.003)],'2a2320',6)
    plain()
for s in (-1,1):
    e='L' if s<0 else 'R';x=s*.225
    pelt('QeniFore'+e+'Upper',(s*.21,.36,1.10),[((s*.20,.36,1.10),.155,(x,.36,.86),.125),((x,.36,.86),.125,(x,.37,.60),.088)],900,leg_down,lambda p:.10,lambda p:mix(C_SIDE,C_BACK,ease(.7,1.2,p.z)+.4*(grain(p)-.5)),.07)
    pelt('QeniFore'+e+'Lower',(x,.37,.60),[((x,.37,.60),.088,(x,.385,.36),.064),((x,.385,.36),.066,(x,.405,.15),.060)],620,leg_down,lambda p:.055+.035*ease(.35,.6,p.z),leg_colour,.04)
    paw('QeniFore'+e+'Paw',(x,.40,.14),x,.42)
    pelt('QeniHind'+e+'Upper',(s*.18,-.50,1.10),[((s*.18,-.52,1.08),.195,(s*.215,-.42,.80),.140),((s*.215,-.42,.80),.140,(s*.22,-.36,.68),.112)],1000,leg_down,lambda p:.115,lambda p:mix(C_SIDE,C_BACK,ease(.7,1.2,p.z)+.4*(grain(p)-.5)),.07)
    pelt('QeniHind'+e+'Lower',(s*.22,-.37,.69),[((s*.22,-.37,.69),.108,(s*.225,-.62,.47),.070),((s*.225,-.62,.47),.070,(s*.225,-.73,.41),.052),((s*.225,-.73,.41),.052,(s*.225,-.70,.14),.052)],700,leg_down,lambda p:.055+.05*ease(.4,.65,p.z),leg_colour,.035)
    paw('QeniHind'+e+'Paw',(s*.225,-.70,.13),s*.225,-.69)
# A long plume of a tail, carried low.
def plume(p,n):return (n.x*.55,-1,-.35+n.z*.25)
pelt('QeniTail0',(0,-.84,1.24),[((0,-.80,1.25),.085,(0,-1.12,1.12),.066)],620,plume,lambda p:.17,lambda p:mix(C_BACK,C_SIDE,.4*grain(p)),.04)
pelt('QeniTail1',(0,-1.12,1.12),[((0,-1.12,1.12),.066,(0,-1.42,1.00),.050),((0,-1.42,1.00),.050,(0,-1.58,.99),.030)],760,plume,lambda p:.20,lambda p:mix(mix(C_BACK,C_SIDE,.4*grain(p)),C_BIB,ease(1.45,1.62,-p.y)*.6),.04)
