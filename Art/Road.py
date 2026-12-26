"""The road to the gate, for Art/District.py, which runs this file with its own helpers in scope.
Cross-section, from the middle out: a cobbled strip, packed earth with wheel ruts, a stone kerb, a
ditch and the grass bank. A stream passes under it through a small bridge.

Everyone walks at height 0 and their contact shadows lie at .019, so nothing on the carriageway
rises above CROWN. The group names are the ones the saved Unity scene knows; a new name would not
appear there without rebuilding the scene."""
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt
CROWN=.012
KERB=(3.44,3.80)   # inner and outer face
DITCH=-.42
BANK=5.3           # where the lawn begins
WATER=-.60
WIDE=1.45          # the breadth of the stream against its first width of three metres
MOAT=-2.35         # its middle, in front of the castle wall; the bridge is in Castle.py
mason=random.Random(1405)
def ease(a,b,v):
    t=min(1,max(0,(v-a)/(b-a)));return t*t*(3-2*t)
class Trail:
    """A smooth line on the map that knows its length and the distance to any point."""
    def __init__(self,knots,steps):
        knots=[Vector(k) for k in knots];self.line=[]
        for i in range(len(knots)-1):
            a,b,c,d=knots[max(i-1,0)],knots[i],knots[i+1],knots[min(i+2,len(knots)-1)]
            for j in range(steps):
                u=j/steps
                self.line.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
        self.at=[0]
        for a,b in zip(self.line,self.line[1:]):self.at.append(self.at[-1]+(b-a).length)
        self.length=self.at[-1]
        self.tree=KDTree(len(self.line))
        for i,v in enumerate(self.line):self.tree.insert((v.x,v.y,0),i)
        self.tree.balance()
    def dist(self,x,y):return self.tree.find((x,y,0))[2]
    def frame(self,s):
        """Position, direction and right-hand side at s metres along."""
        from bisect import bisect
        i=min(len(self.line)-2,max(0,bisect(self.at,s)-1))
        a,b=self.line[i],self.line[i+1];way=(self.line[min(i+2,len(self.line)-1)]-self.line[max(i-1,0)]).normalized()
        return a+(b-a)*((s-self.at[i])/(self.at[i+1]-self.at[i])),way,Vector((way.y,-way.x))
    def place(self,s,off):
        p,_,side=self.frame(s);return p+side*off
road=Trail([((x-540)/36,(1221-y)/18) for x,y in guide],56)
brook=Trail([(-70,-15),(-34,-14),(-22,-13.2),(-15,-10.6),(-9,-11.4),(-4,-12.8),(1,-12.1),(6.7,-12.4),(11.5,-12.0),(17,-14.4),(24,-13.5),(34,-15),(70,-16)],40)
dist=road.dist
ford=min(range(len(road.line)),key=lambda i:brook.dist(*road.line[i]))
bridge=road.at[ford]  # metres along the road
SPAN=3.0              # half the length of the bridge
def height(x,y,d):
    edge=min(1,max(0,(d-3.3)/4.1))*min(1,max(0,(-y-2)*.25))
    h=-.014+edge*(.456+.247*cos(x*.86+y*.5)+.225*sin(y*.744)+.102*cos(x*1.8)+max(0,abs(x)-10)*.231)+swell(x,y,d)
    deep=ease(-2.8,-5.2,y)
    if d<BANK:
        if d<KERB[1]:
            bed=-.062*(1-ease(1.2,1.5,d))
            bed-=.062*max(0,1-abs(d-1.74)/.24)+.045*max(0,1-abs(d-2.93)/.22)
            h=-.014+bed*ease(-1.4,-2.6,y)
        else:
            cut=-.03+(DITCH+.03)*ease(KERB[1],4.15,d) if d<4.42 else DITCH+(h-DITCH)*ease(4.42,BANK,d)
            h+=(cut-h)*deep
    if d>KERB[1]:
        s=brook.dist(x,y)
        if s<2.2*WIDE:h+=(-1-h)*(1-ease(.6*WIDE,2.2*WIDE,s))
    # The moat runs under the bridge, so it cuts through the road as well.
    return h+(-1.15-h)*(1-ease(1.1,1.45,abs(y-MOAT)))
def ground(x,y):return height(x,y,dist(x,y))
def lawn(x,y):
    # The hillside mesh south of -43 is pulled out eightfold by ArtDirection.cs.
    v=y if y>-43 else (y-301)/8
    r=dist(x,v);return r,height(x,v,r)
def wet(x,y,r=0):
    """Is a plant or rock of this radius in the way of the ditch or the stream?"""
    return lawn(x,y)[0]<BANK-.35+r or brook.dist(x,y)<1.75*WIDE+r or abs(y-MOAT)<1.55+r
def pigment(x,y,d):
    """The Road attribute: where the shader paints earth or grass. It is the distance to the middle
    of the road, bent so that the stream has bare banks and the lawn meets the kerb at the gate."""
    if d<=KERB[0]:return d
    d+=1.5*(1-ease(-2.8,-5.2,y))
    return min(d,4.35+1.1*max(0,min(brook.dist(x,y)-.95*WIDE,abs(y-MOAT)-1.3)))
def hillside():
    """Coarse lawn, with fine points along the road and the stream. Returns the Road attribute."""
    points=[];taken=set()
    def put(x,y,gap):
        key=(round(x/gap),round(y/gap))
        if gap and key in taken:return
        taken.add(key);points.append(Vector((x,y)))
    nx=230;top,low=1.4,1.4-.284*167
    for s in range(int(road.length/.3)):
        for off in (0,.6,1.15,1.35,1.5,1.62,1.74,1.86,2,2.35,2.71,2.82,2.93,3.04,3.2,3.6,3.8,3.95,4.15,4.42,4.7,5,5.3,5.7):
            for sign in (-1,1) if off else (1,):
                p=road.place(s*.3,off*sign)
                if low<p.y<top and dist(p.x,p.y)>off-.03:put(p.x,p.y,.09)
    for s in range(int(brook.length/.35)):
        for off in [v*WIDE for v in (0,.3,.6,.95,1.3,1.7,2.2,2.8)]:
            for sign in (-1,1) if off else (1,):
                p=brook.place(s*.35,off*sign)
                if abs(p.x)<32 and dist(p.x,p.y)>5.8 and brook.dist(p.x,p.y)>off-.03:put(p.x,p.y,.09)
    for i in range(178):
        for off in (0,.6,1.1,1.27,1.45,1.6):
            for sign in (-1,1) if off else (1,):put((i-88.5)*.35,MOAT+off*sign,.09)
    for j in range(168):
        for i in range(nx):
            x=(i-nx/2)*.28+rnd(-.09,.09);y=1.4-.284*j+rnd(-.09,.09)
            if abs(y-MOAT)<1.75 and abs(x)<31:continue
            if dist(x,y)>5.85 and (brook.dist(x,y)>2.95*WIDE or abs(x)>31.8):points.append(Vector((x,y)))
    # Outside a bend the fine rows fan out; fill what they leave open.
    near=KDTree(len(points))
    for i,p in enumerate(points):near.insert((p.x,p.y,0),i)
    near.balance()
    for j in range(168):
        for i in range(nx):
            x=(i-nx/2)*.28;y=1.4-.284*j
            if 3.9<dist(x,y)<6.3 and near.find((x,y,0))[2]>.21:points.append(Vector((x,y)))
    flat,_,tris,*_=delaunay_2d_cdt(points,[],[],0,1e-5)
    tags=[]
    for p in flat:
        d=dist(p.x,p.y);verts.append(Vector((p.x,p.y,height(p.x,p.y,d))));tags.append(pigment(p.x,p.y,d))
    for t in tris:poly(t,'96a34d')
    # The stream. A tag of 100 tells the shader that this is water.
    last=None
    for s in range(int(brook.length/.5)):
        a,b=brook.place(s*.5,-1.5*WIDE),brook.place(s*.5,1.5*WIDE);mid=(a+b)/2
        if abs(mid.x)>31 or dist(mid.x,mid.y)<KERB[0]+.1:last=None;continue
        n=pts([(a.x,a.y,WATER),(b.x,b.y,WATER)]);tags.extend((100,100))
        if last is not None:poly((last,last+1,n+1,n),'5d7d80')
        last=n
    last=None
    for i in range(125):
        x=(i-62)*.5;n=pts([(x,MOAT-1.35,WATER),(x,MOAT+1.4,WATER)]);tags.extend((100,100))
        if last is not None:poly((last,n,n+1,last+1),'5d7d80')
        last=n
    return tags
def boulder(out,outline,z0,z1,bevel,c,dome=.0,lean=None,foot=.60):
    """A worn stone standing on the outline: dark where it meets the ground, light and rounded on top."""
    mid=sum((Vector(p) for p in outline),Vector((0,0)))/len(outline);n=len(outline)
    points=[];normals=[]
    for z,inset,up in ((z0,0,.0),(z1-bevel,0,.35),(z1,bevel,2.4)):
        for p in outline:
            d=Vector(p)-mid;q=mid+d*(1-inset/max(d.length,.001))
            points.append(Vector((q.x,q.y,z)));normals.append(Vector((d.x,d.y,0)).normalized()+Vector((0,0,up)))
    points.append(Vector((mid.x,mid.y,z1+dome)));normals.append(Vector((0,0,1)))
    if lean:points=[lean(p) for p in points]
    faces=[];tones=[]
    for r,t in ((0,foot),(n,.5+foot*.667)):
        for k in range(n):
            faces.append((r+k,r+(k+1)%n,r+n+(k+1)%n,r+n+k));tones.append(mul(c,t))
    for k in range(n):faces.append((2*n+k,2*n+(k+1)%n,3*n));tones.append(mul(c,1.03))
    add(points,faces,tones,normals,out)
def slab(mid,way,length,width,ragged=.1,corner=.22):
    """The outline of a hewn stone with broken corners."""
    side=Vector((way.y,-way.x));out=[]
    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
        k=corner*min(length,width)
        for da,db in ((0,1),(1,0)) if a*b>0 else ((1,0),(0,1)):
            u=a*(length/2-da*k);v=b*(width/2-db*k)
            f=1+mason.uniform(-ragged,ragged)
            out.append(mid+way*u*f+side*v*f)
    area=sum(p.x*q.y-q.x*p.y for p,q in zip(out,out[1:]+out[:1]))
    return out if area>0 else out[::-1]
# Warm enough that the shader leaves the setts free of moss and grows only a little on the hewn stone.
# The setts stay close to each other and to the earth: soldiers must be the only strong marks on the road.
setts=['bca888','c1ae8e','b8a484','beab8c','b5a181','c4b192']
hewn=['b9ab93','ad9f88','c2b49c','a4977f']
coping='cabda6'
def reach():
    """Metres along the road, on past the end of the guide to the edge of what a low camera sees."""
    first=next(s for s in (i*.05 for i in range(9999)) if road.frame(s)[0].y>-43)
    return first-22,road.length
def spot(s,off):
    """Like road.frame, also for the straight stretch before the guide begins."""
    first=spot.first
    if s<first:
        p,way,side=road.frame(first);way=Vector((0,1));side=Vector((1,0));p=p+way*(s-first)
    else:p,way,side=road.frame(s)
    return p+side*off,way
spot.first=reach()[0]+22
def walk(s,hi,off,step):
    """Pairs of points a true step apart on a line beside the road, however sharp the bend. Where the
    inside of a bend would fold the line over itself it is cut short."""
    a=spot(s,off)[0]
    while s<hi:
        long=step();t=s
        while t<hi:
            t+=.04;b=spot(t,off)[0]
            if (b-a).length>=long and beside(b)>abs(off)-.1:break
        else:return
        yield s,a,b
        s,a=t,b
def beside(p):return lawn(p.x,p.y)[0]
def onbridge(s,more=0):return abs(s-bridge)<SPAN+more
def paving():
    out=grow('Pass / Rut stones')
    lo,hi=reach();s=lo;row=0
    while s<hi:
        deep=mason.uniform(.40,.48);p,way=spot(s,0)
        if p.y>-4.05:break
        wide=3.3 if onbridge(s) else 1.18+.42*noise.noise(Vector((s*.45,2,0)))
        u=-wide+(row%2)*.26
        while u<wide:
            w=mason.uniform(.44,.60)
            mid,way=spot(s,u+w/2);rim=abs(u+w/2)/wide
            u+=w
            if u>wide+.12:break
            if not onbridge(s) and mason.random()<.03+.30*max(0,rim-.72):continue
            z=CROWN-mason.uniform(0,.022)-(.014 if rim>.8 else 0)
            boulder(out,slab(mid,way,deep-.045,w-.045,.07),-.12,z-.012,.045,mul(mason.choice(setts),mason.uniform(.98,1.02)),.012,foot=.80)
        s+=deep;row+=1
    # Setts that have worked loose, half sunk in the earth beside the strip.
    for _ in range(300):
        s=mason.uniform(lo,hi);off=mason.choice((-1,1))*mason.uniform(1.45,3.25);mid,way=spot(s,off)
        if mid.y>-4.15 or onbridge(s,.3) or abs(abs(off)-1.74)<.3:continue
        a=mason.uniform(0,pi);w=mason.uniform(.12,.40)
        boulder(out,slab(mid,Vector((cos(a),sin(a))),w*1.2,w,.16),-.12,mason.uniform(-.012,.004),.04,mason.choice(setts),.008)
    # Kerb stones, a few of them pushed out of line.
    for sign in (-1,1):
        for s,a,b in walk(lo,hi,sign*sum(KERB)/2,lambda:mason.uniform(.62,1.02)):
            mid=(a+b)/2;way=(b-a).normalized();side=Vector((way.y,-way.x))
            if mid.y>-4.25:break
            if onbridge(s+.4,-.1):continue
            mid+=side*mason.uniform(-.025,.025);way=(way+side*mason.uniform(-.05,.05)).normalized()
            boulder(out,slab(mid,way,(b-a).length-.035,KERB[1]-KERB[0],.03,.12),DITCH-.05,mason.uniform(.115,.175),.05,mul(mason.choice(hewn),mason.uniform(.94,1.05)),.012)
    # Rubble washed into the ditches and along the water.
    for _ in range(420):
        s=mason.uniform(lo,hi);off=mason.choice((-1,1))*mason.uniform(3.95,5.0);mid,way=spot(s,off)
        if mid.y>-4.6 or lawn(mid.x,mid.y)[0]<3.9:continue
        a=mason.uniform(0,pi);w=mason.uniform(.08,.30);z=lawn(mid.x,mid.y)[1]
        boulder(out,slab(mid,Vector((cos(a),sin(a))),w*1.3,w,.2,.3),z-.1,z+w*.34,w*.2,mason.choice(hewn+setts),w*.07)
    for _ in range(620):
        x=mason.uniform(-22,22);y=mason.uniform(-18,-8);b=brook.dist(x,y)/WIDE
        if not .75<b<1.75 or dist(x,y)<4.2:continue
        a=mason.uniform(0,pi);w=mason.uniform(.14,.62)*(1.3-.3*b);z=ground(x,y)
        boulder(out,slab(Vector((x,y)),Vector((cos(a),sin(a))),w*1.3,w,.2,.32),z-.2,z+w*.42,w*.22,mason.choice(hewn),w*.1)
    crossing(out)
    for s,off,miles in stones:milestone(out,s,off,miles)
def crossing(out):
    """A low arch over the stream, with a parapet on both sides."""
    base,way,side=road.frame(bridge)
    def wall(u,v,length,width,z0,z1,c,bevel=.05,dome=.01):
        boulder(out,slab(base+way*u+side*v,way,length,width,.02,.1),z0,z1,bevel,mul(c,mason.uniform(.94,1.05)),dome)
    for sign in (-1,1):
        face=sign*3.70
        for z0,z1,shift in ((.0,.30,0),(.29,.56,.4)):
            u=-SPAN+shift*.6
            while u<SPAN-.1:
                long=min(mason.uniform(.62,.95),SPAN-u)
                wall(u+long/2,face,long-.03,.40,z0-.03,z1,mason.choice(hewn),.03);u+=long
        u=-SPAN-.12
        for k in range(6):
            long=(2*SPAN+.24)/6;wall(u+long/2,face,long-.03,.54,.55,.70,coping,.04,.015);u+=long
        for end in (-1,1):
            wall(end*(SPAN+.22),face,.62,.66,DITCH-.2,.80,mason.choice(hewn),.05)
            wall(end*(SPAN+.22),face,.74,.78,.79,.93,coping,.05,.05)
        # The outer face: abutments, a dark mouth and the ring of the arch.
        outer=sign*3.86
        def on(u,z,v=0):
            p=base+way*u+side*(outer+sign*v);return Vector((p.x,p.y,z))
        out_way=Vector((side.x*sign,side.y*sign,0))
        ring=[(1.12*WIDE*cos(pi*k/11),-.95+.80*sin(pi*k/11)) for k in range(12)]
        add([on(0,-1,.02)]+[on(u,z,.02) for u,z in ring],[(0,k,k+1) for k in range(1,12)],[rgb('2a2622')]*11,[out_way]*13,out)
        for k in range(11):
            a,b=(pi*(k+.04)/11,pi*(k+.96)/11);t=mul(mason.choice(hewn),mason.uniform(.9,1.04))
            corners=[(r*WIDE*cos(q),-.95+r*sin(q)*.78) for r,q in ((1.08,a),(1.40,a),(1.40,b),(1.08,b))]
            near=[on(u,min(z,.02),.16) for u,z in corners];far=[on(u,min(z,.02),-.1) for u,z in corners]
            add(near,[(0,1,2,3)],[t],[out_way]*4,out)
            for i in range(4):
                j=(i+1)%4;n=(near[j]-near[i]).cross(far[i]-near[i])
                if n.dot(near[i]-on(0,-.95,.16))*(1 if i==1 else -1)<0:n=-n
                add([near[i],near[j],far[j],far[i]],[(0,1,2,3)],[mul(t,.72)],[n]*4,out)
        for end in (-1,1):
            for k in range(3):wall(end*1.86*WIDE,outer-sign*.12,.92,.42,-1+k*.34,-.67+k*.34,mason.choice(hewn),.03)
def milestone(out,s,off,miles):
    """A leaning marker with a rounded head. The strokes count the miles to Krujë."""
    mid,way=spot(s,off);z=lawn(mid.x,mid.y)[1]
    yaw=mason.uniform(-.3,.3);roll=mason.uniform(-.07,.07);w,t,h=.62,.40,1.22
    u=Vector((cos(yaw),sin(yaw),0));front=Vector((sin(yaw),-cos(yaw),0));foot=Vector((mid.x,mid.y,z-.2))
    def at(a,b,c):return foot+u*(a+roll*c)+front*b+Vector((0,0,c))
    head=[(-1,0),(-.93,.72),(-.70,.90),(-.36,.985),(0,1),(.36,.985),(.70,.90),(.93,.72),(1,0)]
    line=[(a*w*(.5-.05*c),c*(h+.2)) for a,c in head];c=mason.choice(hewn);bev=.05
    middle=Vector((0,.6))
    near=[at(a*.88,t/2,b-(.05 if b>.6 else 0)) for a,b in line];rim=[at(a,t/2-bev,b) for a,b in line];back=[at(a,-t/2,b) for a,b in line]
    n=len(line);facing=[front]*n
    outward=[(u*a*3+Vector((0,0,max(0,b-.7)*2))).normalized() for a,b in line]
    add(near,[tuple(range(n))],[rgb(c)],facing,out)
    add(near+rim,[(i,i+1,n+i+1,n+i) for i in range(n-1)],[mul(c,1.05)]*(n-1),[front+o*.6 for o in outward]+outward,out)
    add(rim+back,[(i,i+1,n+i+1,n+i) for i in range(n-1)],[mul(c,.92)]*(n-1),outward*2,out)
    add(back,[tuple(range(n))],[mul(c,.8)],[-front]*n,out)
    for k in range(miles):
        a=(k-(miles-1)/2)*.12
        add([at(a+i,t/2+.006,j) for i,j in ((-.022,.76),(.022,.76),(.022,1.08),(-.022,1.08))],[(0,1,2,3)],[rgb('4a4540')],[front]*4,out)
    for b in (.70,1.14):
        add([at(i,t/2+.006,b+j) for i,j in ((-.2,-.014),(.2,-.014),(.2,.014),(-.2,.014))],[(0,1,2,3)],[rgb('5b554e')],[front]*4,out)
def seen(y):
    """Metres along the road at this height of the map."""
    i=min(range(len(road.line)),key=lambda i:abs(road.line[i].y-y));return road.at[i]
stones=[(seen(-5.6),-5.75,1),(seen(-17.4),5.7,2),(seen(-27.5),-5.8,3),(seen(-37.5),-5.8,4)]
oak=['836348','927253','745740','9c7d5e','89694a']
def rails():
    """Post-and-rail fences on the bank, in short runs with gaps, following the bends."""
    group('Pass / Split rail fences')
    def run(y0,y1,sign,broken=-1):
        a,b=sorted((seen(y0),seen(y1)));last=None
        posts=[p for _,p,_ in walk(a,b,sign*5.95,lambda:1.95)]
        for k,p in enumerate(posts):
            p=p+Vector((mason.uniform(-.07,.07),mason.uniform(-.07,.07)))
            z=lawn(p.x,p.y)[1];tip=Vector((mason.uniform(-.06,.06),mason.uniform(-.06,.06),1.38+mason.uniform(-.08,.1)))
            foot=Vector((p.x,p.y,z-.25));top=Vector((p.x,p.y,z))+tip;c=mason.choice(oak)
            beam(foot,top,.135,c,.118,6);beam(top,top+Vector((0,0,.09)),.118,mul(c,1.2),.05,6)
            if last:
                for j,h in enumerate((.50,1.03)):
                    s,e=(q+Vector((0,0,h+mason.uniform(-.05,.05))) for q in (last,Vector((p.x,p.y,z))))
                    if k-1==broken and j:e=Vector((e.x,e.y,z+.08)) # one end has dropped into the grass
                    d=(e-s).normalized()*.16
                    beam(s-d,e+d,.082,mason.choice(oak),.070,5)
            last=Vector((p.x,p.y,z))
    run(-15.6,-26,-1,3)
    run(-17.2,-27,1,2)
    run(-28.6,-38.5,1,1)
    run(-6.8,-10.6,1)
    run(-31,-36.5,-1)
