"""Trees, rocks and ground cover for Art/District.py, after the landscape sheet: oaks, birches, firs
with cones, a dead tree, saplings, flowering shrubs, ferns, bedded cliffs, boulders, stepping
stones, a log and stumps. It uses the helpers of Nature.py and Road.py.

The battle camera looks north from above, so something of height h hides what stands up to 1.7 h
behind it. Tall things therefore keep to the sides: west of x -7 and east of x 12.5."""
wild=random.Random(1444)
# Two rises with a rocky face and a few grassy mounds: x, y, half width, half depth, height, steepness of the rim.
rises=[(-14.2,-20.8,4.9,3.3,1.75,.80),(16.2,-18.6,3.9,2.6,1.45,.78)]
mounds=[(-7.0,-24.6,2.3,1.9,.75,0),(-4.7,-34.2,2.5,2.0,.95,0),(12.6,-23.0,1.9,1.6,.6,0),(-6.2,-8.6,1.8,1.4,.45,0)]
def swell(x,y,d):
    h=0
    for u,v,a,b,top,rim in rises+mounds:
        r=sqrt(((x-u)/a)**2+((y-v)/b)**2)
        if r<1:h=max(h,top*(1-ease(rim,1,r)))
    return h*ease(5.5,7.4,d)
def limb(out,line,radii,dark,light,sides=8,knots=.12,paint=None):
    """A branch or trunk along a bent line, with ridged bark."""
    line=[Vector(p) for p in line];points=[];nor=[];faces=[];tones=[]
    u=(line[1]-line[0]).normalized().orthogonal().normalized();grain=[(-1)**k*.6+wild.uniform(-.4,.4) if sides>9 else wild.uniform(-1,1) for k in range(sides)]
    for i,(p,r) in enumerate(zip(line,radii)):
        way=(line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized();u=(u-way*u.dot(way)).normalized();w=way.cross(u)
        for k in range(sides):
            a=k*2*pi/sides;d=u*cos(a)+w*sin(a)
            points.append(p+d*r*(1+knots*grain[k]+knots*.5*wild.uniform(-1,1)));nor.append(d)
    for i in range(len(line)-1):
        for k in range(sides):
            a,b=i*sides+k,i*sides+(k+1)%sides;faces.append((a,b,b+sides,a+sides))
            tones.append(paint(i,k) if paint else tone(dark,light,.5+.5*grain[k]+wild.uniform(-.2,.2)))
    add(points,faces,tones,nor,out)
def bend(a,b,steps,wander):
    """A crooked line from a to b."""
    a=Vector(a);b=Vector(b);k=(b-a).length*wander
    return [a.lerp(b,i/steps)+(Vector((wild.uniform(-k,k),wild.uniform(-k,k),wild.uniform(-k,k)*.6)) if 0<i<steps else Vector()) for i in range(steps+1)]
def taper(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
def roots(out,x,y,z,r,dark,light,count=6):
    for k in range(count):
        a=k*2*pi/count+wild.uniform(-.3,.3);far=r*wild.uniform(2.1,3.0)
        d=Vector((cos(a),sin(a),0));p=Vector((x,y,z))
        limb(out,[p+d*r*.35+Vector((0,0,r*1.5)),p+d*r*1.0+Vector((0,0,r*.55)),p+d*far*.68+Vector((0,0,r*.10)),p+d*far-Vector((0,0,r*.30))],[r*.50,r*.42,r*.24,r*.08],dark,light,6)
def leaves(out,mid,size,count,leaf,dark,light,lit,core='2b3d20',droop=0):
    """One cushion of a crown: a dark heart under a skin of leaves that catch the light on top."""
    mid=Vector(mid);size=Vector(size);heart,faces=ball(1)
    add([mid+Vector((p.x*size.x*.66,p.y*size.y*.66,p.z*size.z*.62)) for p in heart],faces,[tone(core,dark,.5+.4*lit)]*len(faces),heart,out)
    for i in range(count):
        v=Vector((wild.gauss(0,1),wild.gauss(0,1),wild.gauss(.25,.9))).normalized();k=wild.uniform(.70,1.06)
        at=mid+Vector((v.x*size.x,v.y*size.y,v.z*size.z))*k
        face=(v+Vector([wild.gauss(0,.35) for _ in range(3)])).normalized()
        down=Vector((v.x,v.y,-.55-droop));u=(down-face*down.dot(face)).normalized();w=face.cross(u);s=leaf*wild.uniform(.75,1.25)
        t=.30+.42*v.z+.30*lit+wild.uniform(-.16,.16)
        add([at-u*s*.55,at-w*s*.46-u*s*.05,at-w*s*.24+u*s*.42,at+u*s*.75,at+w*s*.24+u*s*.42,at+w*s*.46-u*s*.05],[(0,1,2,3,4,5)],[tone(dark,light,t)],[v+Vector((0,0,.35))]*6,out)
BARK=('4a3627','8a6c4c')
def oak_tree(out,x,y,z,h,wide=1.0):
    r=h*.058;lean=Vector((wild.uniform(-.05,.05)*h,wild.uniform(-.04,.04)*h,0));base=Vector((x,y,z));fork=base+lean+Vector((0,0,h*.36))
    limb(out,[base-Vector((0,0,.3)),base+Vector((0,0,h*.05)),base+lean*.4+Vector((0,0,h*.18)),fork],[r*1.75,r*1.35,r*.98,r*1.12],*BARK,16,.12)
    roots(out,x,y,z,r*1.15,*BARK)
    hue=wild.choice([('35502a','86a84c'),('324c2b','7c9f48'),('3a532a','90ad52')]);spin=wild.uniform(0,6.28)
    for count,level,reach,size in ((7,.55,.36,.165),(6,.73,.25,.175),(3,.89,.10,.165)):
        for k in range(count):
            a=spin+(k+.5*(count==6))*2*pi/count+wild.uniform(-.16,.16);q=reach*h*wide*wild.uniform(.88,1.1);s=size*h*wild.uniform(.9,1.12)
            mid=fork+Vector((cos(a)*q,sin(a)*q,(level-.36)*h*wild.uniform(.95,1.05)))
            if count>3:limb(out,bend(fork-Vector((0,0,h*.03)),mid,3,.07),taper(r*.62,r*.16,4),*BARK,6)
            leaves(out,mid,(s*1.12*wide,s*1.12*wide,s*.80),190,h*.031+.045,*hue,(level-.5)*2.1)
def birch(out,x,y,z,h):
    top=Vector((x+wild.uniform(-.3,.3),y+wild.uniform(-.2,.2),z+h*.95));line=bend((x,y,z-.2),top,26,.004)
    limb(out,line,taper(h*.026,h*.006,27),'e6dfd0','e6dfd0',9,.04,lambda i,k:rgb('3d3731') if wild.random()<(.6 if i<2 else .24) else tone('cfc6b2','efe8d8',wild.random()))
    for i in range(15):
        t=.34+.62*i/14;a=i*2.4;reach=h*.17*sin(min(1,(1.12-t)*1.5)*pi/2)*wild.uniform(.7,1.1)
        p=line[0].lerp(top,t);mid=p+Vector((cos(a)*reach,sin(a)*reach,h*.01))
        limb(out,[p,p.lerp(mid,.6)+Vector((0,0,h*.03)),mid],[h*.008,h*.006,h*.003],'8d8475','cfc6b2',4)
        s=h*.075*wild.uniform(.9,1.2);leaves(out,mid,(s,s,s*1.35),70,h*.020+.045,'53702f','b0c566',t*.8,'48602c',1.2)
def gnarled(out,x,y,z,h):
    """A dead tree: bare forking arms."""
    pale=('54473b','9c8a74')
    def fork(p,way,r,length,depth):
        end=p+way*length;limb(out,bend(p,end,3,.10),taper(r,r*.62,4),*pale,8 if depth>2 else 5,.16)
        if depth==0:return
        for k in range(3 if depth>2 else 2):
            turn=Vector((wild.gauss(0,.62),wild.gauss(0,.62),wild.uniform(-.05,.55)))
            fork(end,(way*.75+turn).normalized(),r*.60,length*wild.uniform(.62,.82),depth-1)
    r=h*.062
    limb(out,[(x,y,z-.3),(x+.06*h,y,z+h*.12),(x-.02*h,y,z+h*.24),(x+.03*h,y,z+h*.34)],[r*1.7,r*1.15,r*.95,r*1.0],*pale,14,.17)
    roots(out,x,y,z,r*1.15,*pale)
    for k in range(4):
        a=k*pi/2+.5;fork(Vector((x+.03*h,y,z+h*.33)),Vector((cos(a)*.8,sin(a)*.6,.85)).normalized(),r*.62,h*.20,3)
def sapling(out,x,y,z,h):
    line=bend((x,y,z-.1),(x+.1,y,z+h*.8),4,.03);limb(out,line,taper(.05,.02,5),'5d4a37','8a7256',5)
    for i in range(9):
        t=.35+.65*i/8;a=i*2.4;p=line[0].lerp(line[-1],t);q=p+Vector((cos(a)*h*.24*(1.2-t),sin(a)*h*.24*(1.2-t),h*.15))
        limb(out,[p,q],[.022,.008],'5d4a37','8a7256',4);s=h*.085;leaves(out,q,(s,s,s*.8),12,.15,'4f6f33','a5bf62',t,'4f6f33')
def blossom(out,at,face,s,c):
    u=face.orthogonal().normalized();w=face.cross(u);ring=[at+(u*cos(k*pi/5)+w*sin(k*pi/5))*s*(1 if k%2 else .55) for k in range(10)]
    add(ring+[at+face*s*.15],[(k,(k+1)%10,10) for k in range(10)],[rgb(c)]*10,[face]*11,out)
def flowering(out,x,y,z,r,c):
    bush(out,x,y,z,r,r*1.35,'35502c','85a350',round(110*r+60))
    for _ in range(round(26*r)):
        v=Vector((wild.gauss(0,1),wild.gauss(-.3,1),abs(wild.gauss(.5,.7)))).normalized()
        blossom(out,Vector((x+v.x*r*.92,y+v.y*r*.92,z+r*(.50+.95*v.z))),v,wild.uniform(.075,.11),c)
def fern(out,x,y,z,r):
    n=wild.randint(8,11);spin=wild.uniform(0,6)
    for k in range(n):
        a=spin+k*2*pi/n+wild.uniform(-.2,.2);d=Vector((cos(a),sin(a),0));s=Vector((-sin(a),cos(a),0));q=r*wild.uniform(.8,1.15);points=[];faces=[];tones=[]
        for j in range(8):
            t=j/7;mid=Vector((x,y,z-.03))+d*q*t+Vector((0,0,q*(1.15*t-.95*t*t)));w=q*.20*sin(min(1,.18+t)*pi)*(1.15 if j%2 else .5)+.005
            points+=[mid-s*w-Vector((0,0,w*.35)),mid,mid+s*w-Vector((0,0,w*.35))]
            if j:
                b=j*3
                for i in (0,1):faces.append((b-3+i,b-2+i,b+1+i,b+i));tones.append(tone('3c5a2b','8fae4e',.25+.6*t+wild.uniform(-.1,.1)))
        add(points,faces,tones,[Vector((0,0,1))+d*.3]*24,out)
def brush(out,x,y,z,h):
    """A leafless thicket."""
    for _ in range(11):
        a=wild.uniform(0,6.28);p=Vector((x,y,z-.05));q=p+Vector((cos(a)*h*.45,sin(a)*h*.45,h*wild.uniform(.5,.9)))
        limb(out,bend(p,q,2,.10),[.03,.02,.012],'5b3d30','94705a',3)
        for _ in range(3):
            m=p.lerp(q,wild.uniform(.45,.9));limb(out,[m,m+Vector((wild.uniform(-.3,.3),wild.uniform(-.3,.3),wild.uniform(.12,.4)))*h],[.014,.006],'6b4a3a','a07c64',3)
def clear(x,y,r):return y<-1.8-r and not wet(x,y,r)
rock=['b4ada1','a9a297','bdb6a9','9e988e','b0a797']
def chunk(out,outline,z0,z1,bevel,c):
    """A split block with hard edges: every face has its own points."""
    mid=sum((Vector(p) for p in outline),Vector((0,0)))/len(outline);n=len(outline);rings=[]
    for z,inset in ((z0,0),(z1-bevel,0),(z1,bevel)):
        ring=[]
        for p in outline:
            d=Vector(p)-mid;q=mid+d*(1-inset/d.length);ring.append(Vector((q.x,q.y,z)))
        rings.append(ring)
    for low,high,t in ((rings[0],rings[1],.90),(rings[1],rings[2],1.10)):
        for k in range(n):
            a,b,e,f=low[k],low[(k+1)%n],high[(k+1)%n],high[k];m=(b-a).cross(e-a)
            add([a,b,e,f],[(0,1,2,3)],[mul(c,t*wild.uniform(.93,1.05))],[m]*4,out)
    add(rings[2],[tuple(range(n))],[mul(c,1.06)],[(0,0,1)]*n,out)
def bedded(out,x,y,z,w,d,h,yaw):
    """A block of stone in two or three beds, each one set back or pushed out a little."""
    way=Vector((cos(yaw),sin(yaw)));beds=max(1,round(h/.55));low=z-.35;c=wild.choice(rock)
    for k in range(beds):
        top=z+h*(k+1)/beds;mid=Vector((x+wild.uniform(-.05,.05),y+wild.uniform(-.05,.05)));f=1-.05*k+wild.uniform(-.04,.04)
        chunk(out,slab(mid,way,w*f,d*f,.06,.16),low,top,min(.07,h*.2),mul(c,wild.uniform(.90,1.06)));low=top-.05
def cliff(out,u,v,a,b,top,rim):
    """The rocky face round the south of a rise. Its top stays grass."""
    n=round((a+b)*2.6)
    for row,(back,share) in enumerate(((.97,1),(1.05,.62),(1.15,.30))):
        for k in range(n):
            t=pi*(1.02+.96*(k+.5*(row%2))/n)+wild.uniform(-.03,.03) if u<0 else pi*(1.0+.98*(k+.5*(row%2))/n)
            x=u+a*back*cos(t);y=v+b*back*sin(t);w=wild.uniform(.75,1.35)
            if row and wild.random()<.25*row or not clear(x,y,.6):continue
            z=lawn(x,y)[1];high=(z+.15 if row==0 else 0);foot=lawn(u+a*1.12*cos(t),v+b*1.12*sin(t))[1]
            h=max(.3,top*share*wild.uniform(.82,1.06));bedded(out,x,y,foot-.05,w,wild.uniform(.7,1.05),h,t+pi/2+wild.uniform(-.25,.25))
def outcrop(out,x,y,r):
    # One leading rock, a few companions and a skirt of rubble.
    for size,n,level,spread in [(1,1,4,0),(.55,4,3,1.0),(.27,6,2,1.45),(.12,10,1,1.8)]:
        for i in range(n):
            a=wild.uniform(0,6.28);d=r*spread*wild.uniform(.75,1.1);w=r*.78*size*wild.uniform(.78,1.2)
            u=x+cos(a)*d*1.2;v=y+sin(a)*d*.9
            if clear(u,v,w):crag(out,u,v,lawn(u,v)[1]+w*.18,w,w*wild.uniform(.7,.95),w*wild.uniform(.62,1.05),wild.choice(rock),level)
def log(out,x,y,yaw,length,r):
    """A hollow trunk in the grass, broken at both ends."""
    d=Vector((cos(yaw),sin(yaw),0));a=Vector((x,y,0))-d*length/2;b=a+d*length
    a.z=lawn(a.x,a.y)[1]+r*.72;b.z=lawn(b.x,b.y)[1]+r*.66;line=[a.lerp(b,i/5) for i in range(6)];n=16
    first=len(verts);limb(out,line,[r*1.08,r,r*.97,r*.95,r*.9,r*.88],'48362a','87694b',n,.10)
    for end,back in ((0,1),(5,-1)):
        rim=[verts[first+end*n+k].copy() for k in range(n)];mid=line[end];inner=[mid.lerp(p,.68)+d*back*.05 for p in rim];deep=[mid.lerp(p,.6)+d*back*.55 for p in rim]
        add(rim+inner,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],[tone('a98556','cfae7c',wild.random()) for _ in range(n)],[-d*back]*(2*n),out)
        add(inner+deep,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],[rgb('3a2a1f')]*n,[-d*back]*(2*n),out);add(deep,[tuple(range(n))],[rgb('1f1712')],[-d*back]*n,out)
    side=Vector((-d.y,d.x,0))
    for t,s,k in ((.35,1,.9),(.7,-1,.6)):
        p=a.lerp(b,t);limb(out,[p,p+side*s*r*.9+Vector((0,0,r*1.0)),p+side*s*r*1.3+d*r*.5+Vector((0,0,r*(1.5+k)))],[r*.30,r*.22,r*.10],*BARK,6)
    for _ in range(9): # moss along the back
        p=a.lerp(b,wild.uniform(.1,.9))+Vector((0,0,r*.86));m,f=ball(1);k=wild.uniform(.12,.26)
        add([p+Vector((q.x*k*1.4,q.y*k,q.z*.07)) for q in m],f,[tone('5d7534','8a9f4a',wild.random())]*len(f),[q+Vector((0,0,1)) for q in m],out)
def stump(out,x,y,r):
    z=lawn(x,y)[1];h=r*1.7;n=14
    first=len(verts);limb(out,[(x,y,z-.2),(x,y,z+h*.35),(x,y,z+h)],[r*1.35,r*1.05,r],*BARK,n,.10);roots(out,x,y,z,r*.95,*BARK,7)
    rim=[verts[first+2*n+k].copy() for k in range(n)];mid=Vector((x,y,z+h))
    for q0,q1,c in ((1,.86,'6b5139'),(.86,.55,'c9a873'),(.55,.48,'a98556'),(.48,.22,'d3b380'),(.22,.0,'b18d5c')):
        add([mid.lerp(p,q0) for p in rim]+[mid.lerp(p,q1) for p in rim],[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],[rgb(c)]*n,[(0,0,1)]*(2*n),out)
def footpath(out,line):
    """Stepping stones, also through the stream."""
    way=Trail(line,12);s=0
    while s<way.length:
        p=way.place(s,wild.uniform(-.14,.14));_,d,_=way.frame(s);w=wild.uniform(.42,.66);s+=w+wild.uniform(.22,.38)
        z=max(lawn(p.x,p.y)[1],WATER);boulder(out,slab(p,d.lerp(Vector((1,0)),wild.uniform(0,.5)).normalized(),w*.85,w*1.25,.14,.3),z-.5,z+wild.uniform(.05,.10),.05,wild.choice(rock),.015)
def cones(out,x,y,z,h):
    m,f=ball(1)
    for _ in range(10):
        t=wild.uniform(.30,.80);a=wild.uniform(0,6.28);r=h*.20*(1-t)**.8;p=Vector((x+cos(a)*r,y+sin(a)*r,z+h*(.09+.86*t)-r*.32))
        add([p+Vector((q.x*h*.011,q.y*h*.011,q.z*h*.022)) for q in m],f,[tone('5a3826','91613e',wild.random()) for _ in f],m,out)
def landscape():
    out=grow('Pass / Limestone outcrops')
    for rise in rises:cliff(out,*rise)
    for x,y,r in [(-14,-4.6,2.0),(-9.4,-5.6,1.1),(14,-24.2,1.7),(13.4,-30.4,2.3),(-11.9,-30.2,1.5),(-6.0,-40,2.1),(14.7,-9.6,1.6),(.6,-39,1.4),(-3.4,-9.4,.7),(-8.4,-29.4,1.5),(-11.5,-41,2.2),(10.2,-14.2,.7),(-10.2,-15.6,.9),(-4,-50,2.2),(-12,-54,2.4),(1.4,-58,1.4),(14.4,-50,2),(-8,-62,1.8),(13.6,-60,2.2)]:
        outcrop(out,x,y,r)
    footpath(out,[(-5.4,-6.4),(-5.0,-9.0),(-5.6,-11.4),(-4.9,-13.8),(-3.6,-16.2),(-3.9,-18.6)])
    # Everything that grows. Shading, shadows and the close cameras treat the group as leaves and wood.
    out=grow('Pass / Pines')
    for x,y,h,wide in [(-13.9,-5.4,4.7,.9),(13.9,-5.8,4.6,.9),(-15.6,-6.4,6.8,1),(15.6,-6.6,6.6,1),(-13.8,-35.4,6.0,1.1),(15.4,-36.3,7.3,1),(-13.4,-47,7,1),(16.2,-55,7,1)]:
        oak_tree(out,x,y,lawn(x,y)[1],h,wide)
    for x,y,h in [(-15.6,-19.6,6.6),(-13.1,-20.4,5.2),(-14.9,-21.8,4.2),(16.6,-18.0,6.6),(14.9,-18.4,4.8),(-14.2,-13.4,7.4),(-16.8,-15.4,6.6),(15.8,-27.4,7.2),(12.9,-33.6,5.4),(-16.4,-40.6,7.4),(12.8,-41,7),(-8.2,-42.6,5.6),(16.4,-12.4,6.4),(-10.4,-37.4,4.8),(17,-32,8)]:
        if not wet(x,y,.3):z=ground(x,y);spruce(out,x,y,z,h*1.05,14,10);cones(out,x,y,z,h*1.05)
    for s in (-1,1):
        for i in range(14):
            x=s*wild.uniform(19.5,31);y=wild.uniform(-41,-1)
            if not wet(x,y,.3):spruce(out,x,y,ground(x,y),wild.uniform(5,9),9,7)
    for x,y,h in [(-10.0,-8.7,5.0),(-11.2,-9.4,4.2),(-9.0,-33.8,4.8),(-10.2,-34.8,5.6),(13.7,-13.4,4.6)]:
        if clear(x,y,.2):birch(out,x,y,lawn(x,y)[1],h)
    gnarled(out,-9.2,-17.4,lawn(-9.2,-17.4)[1],4.6)
    for x,y,h in [(-7.4,-15.2,1.7),(12.6,-20.6,1.8),(-3.2,-28.8,1.6),(-6.6,-31.6,1.9),(10.6,-37.6,1.8),(-11.6,-24.9,1.8)]:
        if clear(x,y,.2):sapling(out,x,y,lawn(x,y)[1],h)
    log(out,-6.1,-20.2,.42,2.9,.42);log(out,-2.6,-41.2,-.5,2.6,.40)
    stump(out,-7.9,-22.0,.42);stump(out,12.2,-25.6,.40);stump(out,-3.0,-37.0,.38)
    for x,y,n in [(-9.6,-7.0,3),(-15.6,-10.0,3),(-11,-13.2,3),(-11.8,-25.4,4),(9.8,-6.4,3),(12.2,-11,4),(12.8,-15.4,3),(15.4,-23.4,3),(11.4,-28.4,3),(10.6,-35,3),(-4.6,-30.6,3),(-10.6,-31,4),(-2.6,-43,3),(-6.6,-3.4,3),(8.9,-3.3,3),(-5.2,-23.2,2),(15.4,-39.6,3),(-7,-47,5),(-1.4,-53,4),(12,-46.6,4),(-5,-58,4),(-8.4,-26.4,3)]:
        for i in range(n):
            u=x+wild.gauss(0,1.05);v=min(-2.6,y+wild.gauss(0,.8));r=wild.uniform(.42,.88)
            if not clear(u,v,r*.8):continue
            z=lawn(u,v)[1]-.05;kind=wild.random()
            if kind<.24:flowering(out,u,v,z,r*.95,wild.choice(['e79ab0','f0c0cb','f3e6dc']))
            else:
                dark,light=wild.choice([('2f4526','7f9a52'),('35502b','8fa855'),('2c4229','6f9152')]);bush(out,u,v,z,r,r*wild.uniform(.95,1.3),dark,light,round(90+120*r))
    for _ in range(170):
        x=wild.uniform(-17,17);y=wild.uniform(-46,-3);b=brook.dist(x,y)
        if not clear(x,y,.15) or b>4 and noise.noise(Vector((x*.3,y*.3,21)))<.10:continue
        fern(out,x,y,lawn(x,y)[1],wild.uniform(.38,.72))
    for x,y in [(-8.0,-13.2),(11.6,-17.4),(-2.4,-31.0),(-12.6,-31.2),(9.9,-31.4),(-7.6,-36.2),(13.3,-26.4)]:
        if clear(x,y,.3):brush(out,x,y,lawn(x,y)[1],wild.uniform(.8,1.2))
