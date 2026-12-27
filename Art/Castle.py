"""The castle, for Art/District.py, which runs this file with its own helpers in scope. It follows the
castle sheet: a gatehouse with two round towers behind a moat, corner towers, curtain walls round a
paved courtyard, a covered timber gallery and a great keep with corner turrets.

Fifty people stand in it, each at a fixed place: on the towers and walls, in the courtyard, on the
terrace and in the gallery. The places are in Frame (Valley.cs) and the same numbers are here in
PLACES, so change both. The battle camera looks north and 30 degrees down: a thing h high hides what stands
up to 1.7 h behind it, so nothing tall stands in front of a place. The front galleries have no roof
for that reason, and the keep stands to the right of the battle panel.

The group names are the ones the saved Unity scene knows; a new name would not appear there without
rebuilding the scene."""
hand=random.Random(1443)
gate=30/36
WALK,DECK,YARD,SIDE,TERRACE,GALLERY=5.12,6.86,4.2,6.4,5.6,6.7
# Design-space x of everybody in the six rows from the back to the front, as in Frame.Columns.
PLACES=[[86,184,297,411,524,638,751,865,994],
        [86,216,329,443,556,670,783,897,994],
        [86,184,297,411,524,638,751,865,994],
        [86,216,329,443,556,670,783,897,994],
        [86,196,304,414,522,632,746,862,994],
        [200,306,518,622,857]]
FEET=[629,691,754,816,879,941]
def across(px):return (px-540)/36
def deep(row,h):return (1109-FEET[row]-31.176915*h)/18
wallstone=['d5b994','cfb48e','dabf9b','c9ad87']
footing=['a48f74','b09a7c','998468']
coping_='e6cca4'
dark='2b2529'
planks=['8a5836','7d4f2f','925d38','845432']  # redder than 3:2, or ArtDirection.cs takes them for stone
oldwood=['6b4429','744b2e','613d25']
def tint(c,t=.05):return mul(hand.choice(c) if isinstance(c,list) else c,hand.uniform(1-t,1+t))
def ashlar(lo,hi,y,z0,z1,depth=.5,long=1.5,tall=.62,stones=wallstone,rough=.03,edge=.035):
    """A coursed wall along x whose face looks to -y."""
    rows=max(1,round((z1-z0)/tall));t=(z1-z0)/rows
    for j in range(rows):
        x=lo-(long*.5 if j%2 else 0)*hand.uniform(.8,1.1)
        while x<hi-.02:
            w=long*hand.uniform(.72,1.28);a=max(lo,x);b=min(hi,x+w)
            if hi-b<.3:b=hi
            x=b if b==hi else x+w
            if b-a<.05:continue
            c=tint(footing if z0+j*t<.9 else stones,.045)
            block((a+b)/2,y+hand.uniform(-rough,rough),z0+(j+.5)*t,b-a-.03,depth,t-.03,c,edge)
def crenel(lo,hi,y,z,step=1.55,wide=.92,skip=()):
    """A row of merlons on a coping."""
    block((lo+hi)/2,y,z+.09,hi-lo,.66,.18,coping_,.03)
    n=max(1,round((hi-lo)/step))
    for k in range(n):
        x=lo+(k+.5)*(hi-lo)/n
        if any(abs(x-s)<.62 for s in skip):continue
        block(x,y,z+.50,wide,.52,.66,tint('d5b994',.03),.05);block(x,y,z+.88,wide+.12,.64,.13,coping_,.035)
def keepstone(x,y,z,w,h):
    """A narrow window with a pointed head, a sill and pale jambs."""
    panel([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h*.72),(x,y,z+h),(x-w/2,y,z+h*.72)],dark)
    block(x,y-.03,z-.07,w+.3,.16,.13,coping_,.025)
    for s in (-1,1):
        block(x+s*(w/2+.07),y-.02,z+h*.36,.14,.12,h*.72,coping_)
        a=Vector((x+s*(w/2+.07),y-.02,z+h*.72));b=Vector((x,y-.02,z+h+.08));beam(a,b,.085,coping_,n=4)
def twin(x,y,z,w,h):
    for s in (-1,1):keepstone(x+s*(w/2+.09),y,z,w,h)
    beam((x,y-.05,z),(x,y-.05,z+h*.72),.07,coping_,n=6)
def drum(x,y,r,base,top,teeth=9,slits=True,cut=()):
    """A round tower: coursed stone that spreads at the foot, a corbelled rim and merlons."""
    beam((x,y,base-.4),(x,y,top-.02),r*.95,'6b5f52',n=20)
    n=max(9,round(2*pi*r/1.35));rows=round((top-base)/.68);t=(top-base)/rows
    for j in range(rows):
        z=base+(j+.5)*t;R=r*(1+.13*max(0,1-j/4.5))
        for k in range(n):
            a=(k+(.5 if j%2 else 0))*2*pi/n;c=tint(footing if z<.9 else wallstone,.05)
            block(x+cos(a)*(R-.16),y+sin(a)*(R-.16),z,2*pi*R/n-.03,.40,t-.03,c,.035,a+pi/2)
    m=round(2*pi*r/.58)
    for k in range(m):
        a=k*2*pi/m;block(x+cos(a)*(r+.16),y+sin(a)*(r+.16),top-.30,.24,.46,.34,tint('b89d79',.04),.04,a+pi/2)
    R=r+.24;m=teeth*3
    for k in range(m):
        a=k*2*pi/m;block(x+cos(a)*R,y+sin(a)*R,top-.02,2*pi*R/m-.015,.50,.26,tint(coping_,.02),.03,a+pi/2)
    # Boards on the platform, in the round.
    for k in range(-4,5):
        u=k*r*2/9;half=sqrt(max(0,(r*.99)**2-(abs(u)+r/9)**2))
        if half>.1:block(x+u,y,top-.03,r*2/9-.02,half*2,.06,tint(paleboards,.04))
    for k in range(teeth):
        a=(k+.5)*2*pi/teeth-pi/2;w=2*pi*R/teeth*.60
        block(x+cos(a)*R,y+sin(a)*R,top+.42,w,.42,.64,tint('d5b994',.03),.05,a+pi/2)
        block(x+cos(a)*R,y+sin(a)*R,top+.80,w+.1,.52,.13,coping_,.03,a+pi/2)
    if slits:
        for a,h in ((-1.95,.66),(-1.2,.40),(-1.57,.80)):
            if a==-1.57 and cut:continue
            q=r*(1.02 if h>.5 else 1.05);z=base+(top-base)*h
            block(x+cos(a)*q,y+sin(a)*q,z,.17,.18,.95,dark,0,a+pi/2)
            block(x+cos(a)*q,y+sin(a)*q,z-.56,.5,.24,.13,coping_,.02,a+pi/2)
            block(x+cos(a)*q,y+sin(a)*q,z+.56,.5,.24,.13,coping_,.02,a+pi/2)
paleboards=['ead2ac','e2c89f','efd9b6']  # scrubbed, because people stand in front of them
def boards(lo,hi,y0,y1,z,run=.42,c=planks):
    """A floor of planks that run front to back."""
    n=max(1,round((hi-lo)/run))
    for k in range(n):
        a=lo+(hi-lo)*k/n;b=lo+(hi-lo)*(k+1)/n
        block((a+b)/2,(y0+y1)/2,z-.05,b-a-.025,y1-y0+hand.uniform(-.05,.05),.10,tint(c,.05))
def hoarding(lo,hi,z):
    """The timber fighting gallery outside the front wall, open to the sky."""
    out=-1.12
    boards(lo,hi,out,-.36,z)
    block((lo+hi)/2,out+.02,z-.15,hi-lo,.18,.22,tint(oldwood),.02)
    n=max(1,round((hi-lo)/.36))
    for k in range(n):
        a=lo+(hi-lo)*k/n;b=lo+(hi-lo)*(k+1)/n
        block((a+b)/2,out,z+.31,b-a-.03,.09,.74+hand.uniform(-.02,.03),tint(planks,.08))
    for h in (.12,.70):block((lo+hi)/2,out-.07,z+h,hi-lo,.08,.13,tint(oldwood),.015)
    m=max(2,round((hi-lo)/1.35)+1)
    for k in range(m):
        x=lo+.12+(hi-lo-.24)*k/(m-1)
        block(x,out-.03,z+.32,.17,.17,.92,tint(oldwood),.02)
        block(x,-.75,z-.20,.18,.85,.18,tint(oldwood),.02)
        beam((x,-.52,z-1.35),(x,out+.05,z-.24),.085,tint(oldwood),n=5)

# ---- The front: curtain wall, gate and the four towers of the first line ----
group('Ramparts / Terrace 06')
G=4.33            # from the middle of the gate to its towers
for s in (-1,1):
    lo,hi=sorted((gate+s*(G+1.1),s*13.0))
    block((lo+hi)/2,.75,2.4,hi-lo,1.9,5.0,'8c7a62')
    ashlar(lo,hi,-.28,0,WALK-.12,.55)
    block((lo+hi)/2,-.42,.28,hi-lo,.62,.62,tint(footing),.08)
    for k in range(2):
        for x in [lo+(hi-lo)*(j+.5)/max(2,round((hi-lo)/1.6)) for j in range(max(2,round((hi-lo)/1.6)))]:
            block(x,.12+k*1.05,WALK-.06,(hi-lo)/max(2,round((hi-lo)/1.6))-.03,1.02,.12,tint(wallstone,.03),.015)
    hoarding(lo+.55,hi-(.55 if s<0 else .9),WALK)
    # Buttresses under the gallery.
    for x in (lo+(hi-lo)*.36,lo+(hi-lo)*.72):
        for k in range(4):block(x,-.62+k*.05,.45+k*.72,.62-k*.05,.62-.1*k,.70,tint(footing if k<1 else wallstone),.05)
    for x in (lo+(hi-lo)*.54,):slit(x,-.60,2.35,.20,1.05)
    ivy(lo+(hi-lo)*.18,-.60,3.4,1.1)
group('Gate / Coursed limestone')
r=2.016
for s in (-1,1):
    a,b=sorted((gate+s*r,gate+s*(G-.9)))
    block((a+b)/2,.95,2.488,b-a,1.6,5.0,'8c7a62')
    ashlar(a,b,.02,0,5.0,.42,.9,.56)
    for k in range(5):block(gate+s*(r+.30),-.24,.25+k*.498,.56,.52,.48,tint(coping_,.03),.045)
for j in range(24):
    a=pi*j/24;b=pi*(j+1)/24
    panel([(gate+r*cos(a),-.174,2.516+r*sin(a)),(gate+r*cos(b),-.174,2.516+r*sin(b)),(gate+r*cos(b),-.174,5.0),(gate+r*cos(a),-.174,5.0)],tint(wallstone,.02))
arch(gate,-.176,2.491,1.992,.614,.429)
arch(gate,-.21,2.501,1.922,.095,.244,23)
block(gate,.86,WALK-.29,2*G-2.6,1.9,.36,'9b876d')
for k in range(6):
    w=(2*G-2.6)/6;block(gate+(k-2.5)*w,.86,WALK-.05,w-.03,1.9,.10,tint(wallstone,.03),.015)
# Machicolation over the arch.
for k in range(9):block(gate+(k-4)*.66,-.32,4.93,.22,.55,.30,tint('b89d79'),.04)
crenel(gate-G+1.35,gate+G-1.35,-.42,WALK-.06,1.0,.60,[across(v) for v in PLACES[5]])
# The portcullis is drawn up. Isa and Adem come through 4.3 tall and the arch is 4.4 high, so the
# middle stays open and only the side teeth show, short enough for riders with their lances.
for k in (-4,-3,-2,2,3,4):
    u=k*.33;top=2.49+sqrt(1.95**2-u*u)
    beam((gate+u,-.33,top-.18),(gate+u,-.33,top),.055,iron,n=4);beam((gate+u,-.33,top-.18),(gate+u,-.33,top-.32),.055,iron,.008,4)
for s in (-1,1):
    x=gate+3.014*s
    beam((x,-.12,1.7),(x,-.884,2.62),.091,oldwood)
    beam((x,-.88,2.39),(x,-.88,2.74),.141,iron,.281)
    for i in range(5):
        beam((x+hand.uniform(-.1,.1),-.89,2.703),(x+hand.uniform(-.23,.23),-.88,3.24+hand.uniform(-.12,.18)),.149,hand.choice(['ffaf20','ffed7a','ff781a']),.01)
# The bridge over the moat is as wide as the troops: they fight right up to the gate.
BRIDGE=4.5
block(gate,-.66,-.32,2*BRIDGE+.3,.62,.66,tint(footing),.02)
# Bleached and dusty from the road, so that the men who crowd on it stand out.
deckboards=['d9b482','d0a975','e0bd8e']
y=-.98;k=0
while y>-3.92:
    d=hand.uniform(.27,.35);block(gate+hand.uniform(-.05,.05),y-d/2,-.085,2*BRIDGE+hand.uniform(-.12,.12),d-.02,.19,tint(deckboards,.05));y-=d;k+=1
for s in (-1,1):
    for x in (1.3,BRIDGE-.35):
        block(gate+s*x,-2.45,-.30,.30,3.0,.26,tint(oldwood),.03)
        for v in (-1.85,-3.05):beam((gate+s*x,v,-1.2),(gate+s*x,v,-.3),.14,tint(oldwood),n=7)
    block(gate+s*(BRIDGE-.02),-2.45,.03,.24,3.0,.20,tint(oldwood),.03)
    beam((gate+s*(BRIDGE-.02),-3.7,.05),(gate+s*(BRIDGE-.02),-3.7,.42),.10,iron,n=6)
    a=Vector((gate+s*2.72,-.15,4.72));b=Vector((gate+s*(BRIDGE-.02),-3.7,.36));n=26
    for i in range(n):
        p=a.lerp(b,i/n);q=a.lerp(b,(i+1.15)/n);sag=lambda t:Vector((0,0,-.35*4*t*(1-t)))
        beam(p+sag(i/n),q+sag((i+1.15)/n),.062 if i%2 else .04,'4a4d55',n=4)
for s,name in ((1,'East'),(-1,'West')):
    group('Gate / Forward bastion '+name)
    drum(gate+s*G,.9,1.7,-.3,DECK,9,True,(1,))
    drum(across(994 if s>0 else 86),.9,2.0,-.6,DECK,11)
    flag(gate+s*G,-1.30,DECK-.52,2.7) # above the ivy of Art/Legends.py

# ---- The courtyard and its walls ----
group('Ramparts / Terrace 05')
for s in (-1,1):
    x=s*12.61
    block(x,9.2,2.9,1.55,16.0,6.8,'8c7a62')
    orient(0,0,0,0)
    # Its inner and outer face, seen when the camera swings round, and the walk on top.
    for side in (-1,1):
        rows=4 if side*s<0 else 11
        for j in range(rows):
            z=SIDE-.36-j*.6
            for k in range(8):
                y0=1.6+k*1.95+(.9 if j%2 else 0);block(x+side*.82,min(16.6,y0+.95),z,.32,1.9,.57,tint(footing if z<.9 else wallstone,.045),.03)
    for k in range(13):block(x,1.85+k*1.24,SIDE-.06,1.86,1.21,.12,tint(wallstone,.03),.015)
    block(x+s*.86,9.2,SIDE+.08,.5,16.0,.18,coping_,.03)
    for k in range(10):
        y=2.75+k*1.5;block(x+s*.86,y,SIDE+.46,.46,.88,.62,tint('d5b994',.03),.05);block(x+s*.86,y,SIDE+.82,.58,1.0,.13,coping_,.03)
group('Ramparts / Terrace 01')
block(0,8.2,1.9,24,13.6,4.46,'9a876a')
y=1.95;j=0
while y<13.1:
    d=hand.uniform(.80,1.02);x=-11.85-hand.uniform(0,.9);j+=1
    while x<11.8:
        w=hand.uniform(.9,1.7);a=max(x,-11.8);b=min(x+w,11.8);x+=w
        if b-a<=.12:continue
        mid,far=(a+b)/2,y+d/2
        # Feet have worn two lanes from the gate to the steps; elsewhere the slabs keep their own colour.
        lane=min(abs(mid-gate-(across(354)-gate)*far/12),abs(mid-gate-(across(695)-gate)*far/12))
        t=.90+.10*(1-ease(.6,2.0,lane))+hand.uniform(-.075,.045)+.07*noise.noise(Vector((mid*.35,far*.35,4)))
        if hand.random()<.045 and lane>1.2: # a slab is gone: trodden earth, a few chips of it left
            block(mid,far,YARD-.12,b-a,d,.10,tint('8a5a33',.05))
            for _ in range(4):lump(mid+hand.uniform(-.3,.3)*(b-a),far+hand.uniform(-.3,.3)*d,YARD-.05,.10,.08,.05,tint(wallstone),5)
            continue
        block(mid,far,YARD-.06-hand.uniform(0,.022),b-a-.035,d-.035,.12,mul(hand.choice(['e9d2aa','e0c597','eed8b2','d8bd90']),t),.02,hand.uniform(-.012,.012))
    y+=d
group('Ramparts / Terrace 04')
# The terrace before the keep, and two flights of steps up to it.
edge=13.05
block(0,15.2,3.4,23.6,4.1,4.36,'8c7a62')
ashlar(-11.8,11.8,edge+.18,YARD-.05,TERRACE-.14,.36,1.5,.63,stones=['fdeccb','f8e5c2','fff0d2'])
for k in range(17):
    w=23.6/17;block((k-8)*w,edge+.62,TERRACE-.07,w-.03,1.3,.15,tint(coping_,.03),.03)
flights=[across((PLACES[2][k]+PLACES[2][k+1])/2) for k in (2,5)]
for x in flights:
    for k in range(4):
        h=(TERRACE-YARD)*(4-k)/5;block(x,edge-.14-k*.30,YARD+h/2,1.7,.34,h,tint(wallstone,.04),.025)
    for s in (-1,1):block(x+s*.98,edge-.55,YARD+.42,.24,1.15,.95,tint(wallstone),.05)
# Things that soldiers leave about, all lower than a knee is high on the picture.
def cask(x,y,z,r):
    beam((x,y,z),(x,y,z+r),r*.86,tint(planks),r,9);beam((x,y,z+r),(x,y,z+2*r),r,tint(planks),r*.86,9)
    for h in (.4,1.5):beam((x,y,z+h*r),(x,y,z+(h+.2)*r),r*.98,iron,n=9)
    beam((x,y,z+2*r),(x,y,z+2*r+.02),r*.76,'a1703f',n=9)
def crate(x,y,z,w,a):
    orient(x,y,z,a);block(0,0,w/2,w,w,w,tint(planks),.02)
    for s in (-1,1):block(0,0,w/2+s*w*.42,w*1.07,w*1.07,w*.14,tint(oldwood),.01)
    orient()
def butt(x,y,z):
    """An archery target on a trestle."""
    for s in (-1,1):beam((x+s*.34,y+.1,z),(x+s*.1,y+.25,z+1.05),.045,tint(oldwood),n=4)
    for r,c,d in ((.44,'d9bf83',0),(.34,'b23a30',.02),(.23,'eadfc6',.04),(.11,'b23a30',.06)):
        beam((x,y+.12,z+.62),(x,y-.02-d,z+.66),r,c,n=14)
def well(x,y,z):
    for j in range(2):
        for k in range(10):
            a=(k+.5*j)*2*pi/10;block(x+cos(a)*.62,y+sin(a)*.62,z+.17+j*.31,.40,.24,.30,tint(wallstone),.03,a+pi/2)
    beam((x,y,z),(x,y,z+.40),.55,'2f4148',n=12)
between=lambda row,k:across((PLACES[row][k]+PLACES[row][k+1])/2)
well(between(3,4),deep(3,YARD)+.3,YARD)
butt(between(3,1),deep(3,YARD)+.5,YARD);butt(between(3,6),deep(3,YARD)+.5,YARD)
for x,y,q in ((-11.2,3.6,.34),(-11.3,4.4,.30),(11.3,7.2,.34),(11.2,3.4,.30),(-11.2,10.8,.33)):cask(x,y,YARD,q)
crate(-11.2,6.5,YARD,.55,.2);crate(11.2,10.9,YARD,.62,-.15);crate(11.25,11.7,YARD,.5,.3)

straw=['c89c38','b98c2e','d2a840'] # less blue than a third of the red, or ArtDirection.cs takes it for stone
def strewn(x,y,r,n):
    """Trodden straw, thickest in the middle."""
    for _ in range(n):
        a=hand.uniform(0,2*pi);q=r*sqrt(hand.random())*hand.uniform(.5,1);u,v=x+cos(a)*q,y+sin(a)*q*.8
        b=hand.uniform(0,pi);l=hand.uniform(.12,.26);w=.022;z=YARD+hand.uniform(.012,.035);c,s=cos(b),sin(b)
        panel([(u-c*l-s*w,v-s*l+c*w,z),(u-c*l+s*w,v-s*l-c*w,z),(u+c*l+s*w,v+s*l-c*w,z),(u+c*l-s*w,v+s*l+c*w,z)],tint(straw,.10))
def bale(x,y,z,a):
    orient(x,y,z,a)
    block(0,0,.21,.86,.46,.40,tint(straw),.06)
    for s in (-.22,.22):block(s,0,.21,.035,.485,.425,'6b4429')
    orient()
def rack(x,y):
    """Spears, two axes and a shield on a trestle."""
    for s in (-1,1):
        beam((x+s*.72,y-.22,YARD),(x+s*.72,y+.06,YARD+1.02),.045,tint(oldwood),n=5);beam((x+s*.72,y+.34,YARD),(x+s*.72,y+.06,YARD+1.02),.045,tint(oldwood),n=5)
    for z in (.36,.98):beam((x-.82,y+.02,YARD+z),(x+.82,y+.02,YARD+z),.042,tint(oldwood),n=5)
    for k in range(5):
        u=x-.58+k*.29;h=1.72+hand.uniform(-.1,.1)
        beam((u,y-.20,YARD+.02),(u+hand.uniform(-.04,.04),y+.10,YARD+h),.028,tint(planks),n=5)
        beam((u,y+.10,YARD+h),(u,y+.15,YARD+h+.26),.055,'8d949e',.006,4)
    beam((x+.28,y-.30,YARD+.42),(x+.28,y-.24,YARD+.45),.33,'9a2f2a',n=14);beam((x+.28,y-.36,YARD+.41),(x+.28,y-.29,YARD+.44),.10,'8d949e',n=10)
def tent(x,y,w,d,h):
    """A soldier's ridge tent, open to the south."""
    canvas=['d9cdb6','cfc2a8','e0d5c0'];lo=YARD
    for v in (y-d/2,y+d/2):beam((x,v,lo),(x,v,lo+h+.12),.04,tint(oldwood),n=5)
    beam((x,y-d/2-.1,lo+h),(x,y+d/2+.1,lo+h),.035,tint(oldwood),n=5)
    n=6
    for s in (-1,1):
        for k in range(n):
            a,b=y-d/2+d*k/n,y-d/2+d*(k+1)/n
            for i in range(4):
                def at(t,v):return (x+s*w/2*t,v,lo+h*(1-t)+.02-.13*sin(pi*t))
                panel([at(i/4,a),at((i+1)/4,a),at((i+1)/4,b),at(i/4,b)],mul(tint(canvas,.03) if k not in (0,n-1) else '9a2f2a',.80 if s<0 else 1))
    panel([(x-w/2,y+d/2-.03,lo),(x+w/2,y+d/2-.03,lo),(x,y+d/2-.03,lo+h)],'4a3c30')
    for s in (-1,1):panel([(x+s*w/2,y-d/2,lo),(x+s*w*.27,y-d/2-.16,lo+.02),(x,y-d/2,lo+h)],mul('cfc2a8',.92))
    block(x,y+.1,lo+.05,w*.55,d*.7,.10,'7a2a26',.03)
def firebasket(x,y):
    """Lamps in Daylight.cs has the same places."""
    for k in range(3):
        a=k*2*pi/3+.5;beam((x+cos(a)*.34,y+sin(a)*.34,YARD),(x+cos(a)*.13,y+sin(a)*.13,YARD+.86),.035,iron,n=5)
    for r,z in ((.17,.62),(.27,.82),(.32,1.0)):
        for k in range(9):
            a,b=k*2*pi/9,(k+1)*2*pi/9;beam((x+cos(a)*r,y+sin(a)*r,YARD+z),(x+cos(b)*r,y+sin(b)*r,YARD+z),.028,iron,n=4)
    for k in range(6):
        a=k*1.1;beam((x+cos(a)*.18,y+sin(a)*.18,YARD+.74),(x-cos(a)*.16,y-sin(a)*.16,YARD+1.04),.055,'3a2a20',n=5)
    print('BEACON new(%.2ff,%.2ff,%.2ff)'%(x,YARD+1.15,y),flush=True)
rack(between(3,2),deep(3,YARD)+.7);rack(between(3,5),deep(3,YARD)+.7)
tent(-10.72,9.7,1.55,2.1,1.35);tent(11.2,8.9,1.05,1.7,1.10)
firebasket(between(2,1),deep(2,YARD)-.25);firebasket(between(2,6),deep(2,YARD)-.25)
for x,y,r,n in ((-10.7,8.2,1.3,70),(11.0,7.6,1.0,45),(between(4,1),6.9,1.5,90),(between(3,3),deep(3,YARD)+.4,1.1,60),(between(2,3),deep(2,YARD)+.1,1.0,50),(6.6,7.2,1.2,60),(9.0,11.6,1.1,50)):strewn(x,y,r,n)
bale(between(4,1)-.1,7.35,YARD,.12);bale(between(4,1)+.65,7.75,YARD,-.5);bale(between(4,1)+.05,7.38,YARD+.41,-.16)
bale(between(2,3),deep(2,YARD)+.25,YARD,.1);bale(9.05,11.9,YARD,.3)

# ---- The covered gallery along the back ----
group('Ramparts / Terrace 03')
front,back=14.42,17.0
block(0,(front+back)/2+.25,GALLERY-.75,23.4,back-front-.3,1.3,'d8c19c') # light, behind the heads of the terrace
boards(-11.75,11.75,front,back,GALLERY,.46,paleboards)
ashlar(-11.7,11.7,front+.16,TERRACE,GALLERY-.12,.24,1.5,.5,stones=['fdeccb','f8e5c2','fff0d2'])
block(0,front+.0,GALLERY-.10,23.6,.2,.16,tint(paleboards),.02)
stands=[across(v) for v in PLACES[0][1:-1]]
posts=[-11.6]+[(a+b)/2 for a,b in zip(stands,stands[1:])]+[11.6]
posts=[posts[0]]+[(-11.6+stands[0]-.3)/2-.9]+posts[1:-1]+[(stands[-1]+11.6)/2]+[posts[-1]]
eave=9.98
for x in posts:
    block(x,front+.18,(GALLERY+eave)/2,.20,.20,eave-GALLERY,tint(oldwood),.02)
for a,b in zip(posts,posts[1:]):
    n=5;arc=[Vector((a+(b-a)*k/n,front+.18,eave-.06-.42*abs(2*k/n-1)**2.2)) for k in range(n+1)]
    for p,q in zip(arc,arc[1:]):beam(p,q,.075,tint(oldwood),n=4)
block(0,front+.18,eave,23.7,.24,.22,tint(oldwood),.02)
rise=(1.62,3.05) # the roof goes up this much over this depth
# Hand-split shingles that have weathered unevenly, with moss from the ridge down. A storm has torn open the eastern
# end: there the laths and rafters show. The moss is olive, because the shader takes anything greener for leaves.
shingles=['875433','7f4e2e','8d5937','744628','9a6440','6b4128']
def slope(u):return front-.42+rise[1]*u,eave+.12+rise[0]*u
def torn(x,u):return (x-9.3)/2.5+.55*noise.noise(Vector((x*1.3,u*3,5)))+.45*abs(u-.42)*-1.6>.0 and x<11.55
courses=7
for j in range(courses):
    x=-11.95-hand.uniform(0,.3)
    while x<11.95:
        w=hand.uniform(.30,.62);a,b=max(x,-11.95),min(x+w,11.95);x+=w
        if b-a<.08:continue
        u=j/courses;mid=(a+b)/2;gone=torn(mid,u+.07)
        if gone and hand.random()<.86:continue
        slip=hand.uniform(-.022,.012)-(.05 if hand.random()<.06 else 0);v=(j+1.22)/courses
        p,q=slope(max(-.02,u+slip)),slope(min(1.01,v+slip));lift=.05+hand.uniform(0,.035);yaw=hand.uniform(-.02,.02)
        damp=noise.noise(Vector((mid*.42,u*1.6,2)))+.45*noise.noise(Vector((mid*1.7,u*4,9)))+.30*(u-.5)
        c=tint(shingles,.09)
        if damp>.10:c=blend(c,'5f571c',min(.62,(damp-.10)*1.7))
        quad=[(a+.01,p[0],p[1]+lift),(b-.01,p[0]+yaw,p[1]+lift),(b-.01,q[0]+yaw,q[1]+.02),(a+.01,q[0],q[1]+.02)]
        panel(quad,c);panel([(quad[0][0],quad[0][1],quad[0][2]-.09),(quad[1][0],quad[1][1],quad[1][2]-.09),quad[1],quad[0]],mul(c,.50))
        if damp>.34 and hand.random()<.35: # a cushion of moss
            r=hand.uniform(.07,.15);t=slope(hand.uniform(u,min(1,v)));lump(mid,t[0],t[1]+.06,r*1.3,r,r*.5,tint('6e6622',.12),6)
for k in range(24): # rafters and laths, seen through the hole
    x=-11.7+23.4*k/23;p,q=slope(0),slope(1);beam((x,p[0],p[1]-.10),(x,q[0],q[1]-.10),.06,tint(oldwood),n=4)
for k in range(1,7):
    p=slope(k/7);beam((7.2,p[0],p[1]-.02),(11.5,p[0],p[1]-.02),.032,tint(oldwood),n=4)
panel([(-11.9,front-.40,eave-.12),(-11.9,front-.42+rise[1],eave-.12+rise[0]),(11.9,front-.42+rise[1],eave-.12+rise[0]),(11.9,front-.40,eave-.12)],'2f211a')
block(0,front-.42+rise[1],eave+rise[0]+.16,24,.26,.22,tint(oldwood),.03)
group('Ramparts / Terrace 02')
block(0,17.75,5.2,24,1.3,11.4,'8c7a62')
ashlar(-11.8,11.8,17.06,GALLERY,10.9,.24,1.5,.62,stones=['fff6e4','fbf0dc','fff8ea'])
for a,b in zip(posts[1:],posts[2:-1]):slit((a+b)/2+.75,16.94,GALLERY+1.75,.17,.8)
for s in (-1,1):drum(s*12.75,18.7,2.0,4.4,9.5,11)

# ---- The great keep ----
# Only the front has worn edges: the battle camera sees nothing else, and they cost five times as much.
def turret(x,y,w,z0,z1):
    block(x,y,(z0+z1)/2,w-.2,w-.2,z1-z0,'8c7a62')
    for yaw in (0,pi/2,pi,-pi/2):
        orient(X,Y,0,0)
        base=xf@Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z')
        globals()['xf']=base;ashlar(-w/2,w/2,-w/2+.1,z0 if yaw==0 and y<0 else z1-3.2,z1,.24,.95,.62,edge=0 if yaw else .035)
        for k in range(4):block((k-1.5)*w/3.6,-w/2-.10,z1-.18,.2,.36,.3,tint('b89d79'),.03)
        block(0,-w/2-.10,z1+.09,w+.42,.44,.22,coping_,.03)
        for k in (-1,0,1):
            block(k*w*.46,-w/2-.10,z1+.50,w*.29,.40,.62,tint('d5b994',.03),.045);block(k*w*.46,-w/2-.10,z1+.86,w*.29+.1,.5,.13,coping_,.03)
    orient(X,Y,0,0)
X,Y,W,D,TOP=8.58,22.6,7.0,7.6,16.5
group('Keep / Gallery 8.58');orient(X,Y,0,0)
block(0,0,TOP/2+2,W-.3,D-.3,TOP-4,'8c7a62');block(0,0,TOP-.1,W-.4,D-.4,.2,'b09a7c')
for yaw,w,d in ((0,W,D),(pi/2,D,W),(-pi/2,D,W),(pi,W,D)):
    xf=Matrix.Translation((X,Y,0))@Matrix.Rotation(yaw,4,'Z')
    ashlar(-w/2,w/2,-d/2+.12,8.5,TOP,.4,1.35,.62,edge=0 if yaw else .035)
    for k in range(round(w/.62)):block((k+.5)*w/round(w/.62)-w/2,-d/2-.14,TOP-.22,.22,.42,.32,tint('b89d79'),.03)
    crenel(-w/2+.7,w/2-.7,-d/2-.12,TOP-.05,1.18,.68)
    for x in (-1.78,1.78):
        twin(x,-d/2-.10,13.1,.40,1.35)
        keepstone(x,-d/2-.10,11.0,.26,1.0)
    for k in range(9):block(0,-d/2-.16+k*.012,8.8+k*.62,.92-.03*k,.62-.03*k,.6,tint(wallstone),.05)
orient(X,Y,0,0)
for u in (-1,1):
    for v in (-1,1):turret(u*(W/2-.42),v*(D/2-.42),1.75,8.5,TOP+1.55)
flag(0,-D/2-.66,TOP-.75,2.6)
orient(X,Y,0,0);roof(W-2.6,D-2.6,TOP+.35,2.35)
z=TOP+2.7;beam((0,0,z),(0,0,z+2.5),.071,oldwood);lump(0,0,z+2.5,.145,.145,.159,brass)
def pennon(at):
    # The flag flies from the pole to the left; Enamel.shader waves it. The eagle is on both sides.
    for side in (1,-1):
        def place(u,v,out):
            t=.5-u*side;return (-t*3.0,.244*sin(7*t)-out*side,at-.19*t+.137*sin(7*t)-(.5-v)*3.0*5/7)
        banner(place,side<0)
group('Pennant / 8.58');orient(X,Y,0,0);pennon(z+2.35)
# The chapel wing beside the keep.
group('Keep / Gallery -10.965');orient(X+W/2+1.0,Y+.2,0,0)
block(0,0,8.8,2.2,4.4,6.4,'8c7a62');ashlar(-1.1,1.1,-2.2,6,12,.3,1.1,.62);twin(0,-2.38,10.2,.32,1.1)
orient(X+W/2+1.0,Y+.2,0,0);roof(2.2,4.4,12.1,1.5)
orient(-10.965,18.2,0,0);beam((0,0,9.4),(0,0,14.0),.071,oldwood);lump(0,0,14.0,.145,.145,.159,brass)
group('Pennant / -10.965');orient(-10.965,18.2,0,0);pennon(13.85)
orient()
def flanks(out):
    """The grassy hill outside the side walls. The close cameras look past the castle, so it runs on
    beyond what they see. Behind the town it falls away under the battle camera's skyline."""
    wide=[13.2+1.4*i for i in range(11)]+[31,37,46,60,80]
    far=[.9+.9*j for j in range(24)]+[24,27,30,33,37,42,48,56];n=len(far)
    def rise_(x,y):
        t=ease(1.0,21,y);return min(8.0*t*(.75+.25*min(1,y/21)),25.6-.577*y)-.05+.35*noise.noise(Vector((x*.4,y*.4,2)))*ease(1.4,4,y)
    for s in (-1,1):
        grid=[]
        for u in wide:
            for y in far:
                x=s*u;grid.append(Vector((x,y,rise_(x,y))))
        faces=[];tones=[]
        for i in range(len(wide)-1):
            for j in range(n-1):
                a=i*n+j;q=(a,a+n,a+n+1,a+1);faces.append(q if s>0 else q[::-1])
                p=grid[a];tones.append(tone('4d6538','7d8e54',.5+.5*noise.noise(Vector((p.x*.35,p.y*.35,7)))+hand.uniform(-.08,.08)))
        add(grid,faces,tones,[(0,-.35,1)]*len(grid),out)
        for x,y,h in ((14.9,4.4,3.1),(15.6,8.6,4.2),(14.8,12.6,3.6),(16.6,2.6,4.6),(17.6,12,6),(19.5,6,6),(15.4,17,4.4)):
            spruce(out,s*x,y,rise_(s*x,y)-.1,h,10,8)
        for x,y,h in ((21,11,6.4),(23.5,4,7),(24,16,6),(20.5,18,5),(27,9,7.4),(29,18,6.6),(31,3,7.8),(33,12,7),(36,20,7.6),(38,7,8),(42,14,8),(35,27,7),(41,30,8),(47,22,8.4)):
            x*=hand.uniform(.97,1.03);spruce(out,s*x,y,rise_(s*x,y)-.2,h,9,7)
        for x,y in ((14.3,2.2),(14.5,6.4),(14.4,10.4),(14.6,14.8)):bush(out,s*x,y,rise_(s*x,y),.55,.7,'35502b','8fa855',110)
