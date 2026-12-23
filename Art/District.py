"""Build the editable castle district in Blender. X east, Y uphill, Z elevation."""
from pathlib import Path
import bpy, random, math, os, struct, time
from mathutils import Vector, Matrix
from math import sin, cos, pi, sqrt, exp, atan2
from random import uniform as rnd, choice
random.seed(5513)
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
models=[]
# Viewers watch on a phone: one stone colour, large blocks, and only a hint of difference.
stone=['d5b994','d0b48f','d9bd98']
cap=['ecd0a6','e8cba2']
slate=['8d806e','aa927a','a79b87','9a8b7c']
tiles=['b74c2a','cf582d','b34427','d36139','cd4f28','e07242']
timber=['693425','96572f','834425','754026']
plaster=['f2cda3','fff2ce','f7ddb0','f3ddbf']
green=['507234','638135','647d3a','536728','81913a','9ba744']
pine=['244b3c','284638','2d5444','446339','345b39']
brass='efad42';red='c9232d'; shade='372632'; iron='323543'; light='f9dd98'
identity=Matrix.Identity(4)
xf=identity
def orient(x=0,y=0,z=0,yaw=0):
    global xf
    xf=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')
def group(label):
    global verts,polys,tints
    orient()
    verts=[];polys=[];tints=[]
    models.append((label,verts,polys,tints))
def rgb(c):
    if isinstance(c,list):c=choice(c)
    if isinstance(c,str):return tuple(bytes.fromhex(c))
    return c
def mul(c,t):return tuple(min(255,max(0,int(u*t))) for u in rgb(c))
def blend(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def poly(p,c):
    polys.append(tuple(p));tints.append(rgb(c))
def pts(points):
    n=len(verts);verts.extend(xf@Vector(v) for v in points);return n
def panel(points,c):
    n=pts(points);poly(range(n,n+len(points)),c)
def loft(layers,c):
    N=len(layers[0]);i=pts(v for ring in layers for v in ring)
    c=rgb(c);poly(range(i+N-1,i-1,-1),c)
    for j in range(len(layers)-1):
        for k in range(N):
            a=i+k;b=i+(k+1)%N
            poly((a,b,b+N,a+N),c)
        i+=N
    poly(range(i,i+N),c)
def block(x,y,z,w,d,h,c,b=0,yaw=0):
    b=min(b,w*.24,d*.24,h*.29)
    layers=[]
    for dz,inset in ([(-h/2,b),(-h/2+b,0),(h/2-b,0),(h/2,b)] if b else [(-h/2,0),(h/2,0)]):
        a=w/2-inset;v=d/2-inset
        corners=[(-a,-v),(a,-v),(a,v),(-a,v)]
        if b:
            e=max(.001,b-inset*.94)
            corners=[(-a+e,-v),(a-e,-v),(a,-v+e),(a,v-e),(a-e,v),(-a+e,v),(-a,v-e),(-a,-v+e)]
        layers.append([(x+u*cos(yaw)-t*sin(yaw),y+t*cos(yaw)+u*sin(yaw),z+dz) for u,t in corners])
    loft(layers,c)
def beam(a,b,r,c,r2=None,n=7):
    a=Vector(a);b=Vector(b);up=(b-a).normalized()
    u=up.orthogonal().normalized();v=up.cross(u)
    loft([[p+s*(cos(i*pi*2/n)*u+sin(i*pi*2/n)*v) for i in range(n)] for p,s in [(a,r),(b,r if r2 is None else r2)]],c)
def lump(x,y,z,rx,ry,rz,c,n=7,rough=.2):
    a=rnd(0,pi);layers=[]
    for h,r in [(-.86,.57),(-.14,1),(.51,.8),(.91,.39)]:
        a+=rnd(.05,.4)
        layers.append([(x+rx*r*rnd(1-rough,1+rough)*cos(a+k*2*pi/n),y+ry*r*rnd(1-rough,1+rough)*sin(a+k*2*pi/n),z+rz*(h+rnd(-.08,.08))) for k in range(n)])
    loft(layers,c)
def course(lo,hi,y,z,d,h,material,width=1.17,b=.043,depth=.044):
    n=max(1,round((hi-lo)/width))
    knots=[lo]+[lo+(hi-lo)*(i+rnd(-.24,.24))/n for i in range(1,n)]+[hi]
    for a,e in zip(knots,knots[1:]):
        block((a+e)*.5,y+rnd(-depth,depth),z,e-a-.02,d,h-.016,mul(material,rnd(.965,1.025)),b*rnd(.8,1.3),rnd(-.016,.016))
def merlon(x,y,h,w=.82,d=.78):
    block(x,y,h+.38,w,d,.78,stone,.058)
    block(x,y,h+.82,w+.106,d+.09,.175,cap,.032)
def flag(x,y,z,w,h):
    # A fork-tailed red standard. The two eagle silhouettes and trim follow each fold.
    def at(u,v,delta=0):
        return (x+u*w*.5,y+.065*cos(8*u+v*1.7)+.03*sin(u*18)-delta,z-h*v)
    def stripe(u0,u1,v0,v1,c,offset):
        panel([at(u0,v0,offset),at(u0,v1,offset),at(u1,v1,offset),at(u1,v0,offset)],c)
    for i in range(24):
        a=i/12-1;b=a+1/12
        e=.995-.155*(1-abs(a));f=.995-.155*(1-abs(b))
        panel([at(a,0),at(a,e),at(b,f),at(b,0)],red)
        panel([at(a,e-.038,.012),at(a,e-.012,.012),at(b,f-.012,.012),at(b,f-.038,.012)],brass)
        stripe(a,b,.035,.057,brass,.014)
    for sign in [-1,1]:
        stripe(.91*sign,.953*sign,0,.937,brass,.012)
        emblem='241922'
        def mark(a,b,c):
            panel([at(sign*u,.435+v*w/h,.085) for u,v in (a,b,c)],emblem)
        mark((0,.205),(.23,-.04),(0,-.117))
        mark((0,.052),(.819,-.235),(.515,.105))
        mark((.038,-.039),(.115,-.266),(.254,-.252))
        mark((.099,-.254),(.295,-.271),(.417,-.207))
        for j in range(4):mark((.23+j*.116,-.063),(.425+j*.124,-.16),(.54+j*.093,.178-j*.04))
        mark((0,.067),(.04,.272),(.32,.292))
        mark((.049,.1),(.374,.147),(.391,.207))
    beam((x-w*.65,y,z+.02),(x+w*.65,y,z+.02),.068,brass)
    for s in [-1,1]:beam((x+s*w*.622,y,z+.02),(x+s*w*.75,y,z+.02),.135,light,.008)
def arch(x,y,z,r,thick,depth,n=15):
    for j in range(n):
        angles=(pi*j/n+.004,pi*(j+1)/n-.004)
        key=j==n//2
        radii=(r-(.09 if key else 0),r+thick+(.092 if key else 0))
        sections=[]
        for dy in [-depth*(1.19 if key else 1),.12]:
            sections.append([(x+R*cos(a),y+dy,z+R*sin(a)) for a,R in [(angles[0],radii[0]),(angles[1],radii[0]),(angles[1],radii[1]),(angles[0],radii[1])]])
        loft(sections,light if key else cap)
def slit(x,y,z,w,h):
    block(x,y,z,w,.05,h,'2e2730')
    block(x,y-.055,z-h/2,w+.25,.205,.12,cap,.023)
    for s in [-1,1]:block(x+s*(w/2+.058),y-.037,z,.115,.116,h,'ac8a66')
    block(x,y-.04,z+h/2,w+.29,.177,.153,cap,.024)
def ivy(x,y,z,r):
    for j in range(5):
        length=rnd(.27,1.2)*r;u=x+rnd(-.48,.48)*r
        for k in range(int(length*5)):
            u+=rnd(-.12,.12)
            w=rnd(.066,.189)
            lump(u,y+rnd(-.07,.07),z-k*.18,w,w*.72,w,green,4)
exec((ROOT/'Art/Nature.py').read_text(encoding='utf8'))
# Foundation and stepped terraces. The rows match Frame.Rows in Valley.cs.
ys=[713,777,841,905,969,1033]
# The archers' wall. They stand at fixed places (Frame.Slot) with a name under each of them, so
# this is a quiet backdrop: a light walk, a darker plain face, and merlons only where the outline
# of the castle shows, along the front and on the wall behind the top row.
def worn(c,x,z,t=1):
    return mul(c,t*(.985+.03*noise.noise(Vector((x*.21,z*.5,4)))))
def slots(row):
    out=[]
    for col in range(16):
        u=59+63*col+15*(row%2);out.append((u+min(24,max(-24,.08*(u-540)))-540)/36)
    return out
def gaps(row):
    v=slots(row);step=v[8]-v[7]
    return [v[0]-step*.5]+[(a+b)/2 for a,b in zip(v,v[1:])]+[v[-1]+step*.5]
face=['a88f72','a48b6e']
for row in range(6):
    group('Ramparts / Terrace %02d'%(row+1))
    z=5.12+(5-row)*.79
    y=(1221-ys[row]-20-31.176915*z)/18
    front=y-.76;rear=y+2.08
    block(0,(front+rear)/2,z-.49,33,rear-front,.922,'8d765d')
    course(-16.5,16.5,front+.10,z-.47,.5,.70,face,2.9,.012)
    for j in range(2):course(-16.5,16.5,front+.98+j*1.02,z-.085,1.01,.17,stone,2.6,.012,.004)
    if row==5:
        course(-16.5,16.5,front,z-.02,.74,.24,cap,2.8,.02,.01)
        for x in gaps(row):
            if abs(x-.83)<2.5:continue
            block(x,front,z+.42,.98,.62,.70,stone[0],.05)
            block(x,front,z+.83,1.10,.74,.15,cap[0],.04)
    else:
        course(-16.5,16.5,front,z-.05,.62,.24,cap,2.8,.02,.01)
    if row==0:
        for k in range(2):course(-16.5,16.5,rear+.05,z+.36+k*.66,.6,.65,stone,2.4,.02)
        course(-16.5,16.5,rear+.02,z+1.42,.8,.17,cap,2.8,.02,.01)
        for k in range(-8,9):
            block(k*1.95,rear+.02,z+1.86,1.12,.6,.74,stone[0],.05)
            block(k*1.95,rear+.02,z+2.29,1.24,.72,.14,cap[0],.04)
def tower(x,y,r,base,top,roof=False):
    # A round flanking tower in coursed stone, slightly battered at the foot.
    beam((x,y,base-.4),(x,y,top),r*.93,'65594f',n=20)
    n=round(2*pi*r/1.7);rows=round((top-base)/.95)
    for j in range(rows):
        z=base+(j+.5)*(top-base)/rows;flare=r*(1+.12*max(0,1-j/5))
        for k in range(n):
            a=(k+(.5 if j%2 else 0))*2*pi/n
            c=stone
            block(x+cos(a)*flare,y+sin(a)*flare,z,2*pi*flare/n-.03,.42,(top-base)/rows-.025,worn(choice(c),a*3+x,z),.04,a+pi/2)
    m=round(2*pi*r/.62)
    for k in range(m):
        a=k*2*pi/m
        block(x+cos(a)*(r+.18),y+sin(a)*(r+.18),top-.12,.26,.5,.3,worn(stone[0],a,top,.9),.04,a+pi/2)
    R=r+.34
    for k in range(m//2*2):
        a=k*2*pi/(m//2*2);block(x+cos(a)*R,y+sin(a)*R,top+.14,2*pi*R/(m//2*2)-.02,.52,.24,worn(cap[0],a,top),.04,a+pi/2)
    for k in range(9):
        a=(k+.5)*2*pi/9
        block(x+cos(a)*R,y+sin(a)*R,top+.60,1.02,.46,.72,worn(stone[0],a,top),.06,a+pi/2)
        block(x+cos(a)*R,y+sin(a)*R,top+1.0,1.12,.56,.13,worn(cap[0],a,top),.04,a+pi/2)
    for k in range(4):
        a=-pi/2+(k-1.5)*.62
        block(x+cos(a)*r*1.10,y+sin(a)*r*1.10,base+(top-base)*(.66 if k%2 else .42),.17,.10,.92,'2e2730',0,a+pi/2)
    if roof:
        for k in range(8):
            a=k*2*pi/8;beam((x+cos(a)*r*.8,y+sin(a)*r*.8,top),(x+cos(a)*r*.8,y+sin(a)*r*.8,top+2.1),.09,timber)
        for j in range(9):
            t=j/9;q=(r+.75)*(1-t)+.04;h=top+2.0+t*2.7;N=max(6,round(2*pi*q/.42))
            for k in range(N):
                a=(k+(.5 if j%2 else 0))*2*pi/N;b=2*pi/N*.98;f=(r+.75)*(1-t-1/8.4)+.02
                panel([(x+cos(a)*q,y+sin(a)*q,h),(x+cos(a+b)*q,y+sin(a+b)*q,h),(x+cos(a+b)*max(.02,f),y+sin(a+b)*max(.02,f),h+.36),(x+cos(a)*max(.02,f),y+sin(a)*max(.02,f),h+.36)],mul(tiles,rnd(.86,1.05)))
        beam((x,y,top+4.5),(x,y,top+5.3),.05,'6f523a',.03)
group('Gate / Coursed limestone')
cx=30/36
for s in [-1,1]:
    a,b=sorted([cx+s*2.08,19*s])
    block((a+b)*.5,1.126,2.488,b-a,1.85,5.02,'856653')
    for j in range(9):course(a,b,.237,j*.555+.278,.659,.555,slate if j<2 else stone,rnd(1.06,1.69))
    course(a,b,.18,.368,.94,.74,slate,1.7,.06)
    for k in range(3):
        block(cx+s*2.374,-.24,k*.857+.431,.638,.61,.849,cap,.05)
    block(cx+s*2.37,-.29,.234,.83,.8,.48,slate,.034)
    block(cx+s*2.37,-.285,2.55,.824,.753,.26,cap,.045)
    for j in range(4):
        x=cx+s*(3.45+3.29*j)
        if j in (0,2):slit(x,-.179,2.84,.27,1.183)
        if j==1:ivy(x+.9,-.494,4.7,1.32)
block(cx,.302,4.876,4.4,.838,.459,'876852')
for j in range(24):
    a=pi*j/24;b=pi*(j+1)/24
    panel([(cx+2.016*cos(a),-.174,2.516+2.016*sin(a)),(cx+2.016*cos(b),-.174,2.516+2.016*sin(b)),(cx+2.016*cos(b),-.174,5.07),(cx+2.016*cos(a),-.174,5.07)],stone)
arch(cx,-.176,2.491,1.992,.614,.429)
arch(cx,-.21,2.501,1.922,.095,.244,23)
for j in range(5):block(cx,-.62-j*.31,.025,4.13,.304,.1,slate,.02)
for s in [-1,1]:
    group('Gate / Forward bastion '+('East' if s==1 else 'West'))
    tower(16.7*s,3.6,2.35,-.1,8.6)
    tower(16.9*s,10.6,2.2,3,11.6,True)
    for j,x in enumerate([cx+s*5.462,14.5*s]):
        depth=1.72 if j==0 else 2.43;w=2.76 if j==0 else 3.69;h=5.19 if j==0 else 6.34
        block(x,-depth*.406,h*.5,w-.23,depth+.179,h,'8c7159')
        for k in range(9):
            end=depth+.2
            course(x-w*.5,x+w*.5,-depth+.098,h*(k+.5)/9,.43,h/9,stone if k>=2 else slate,1.02,.036)
            for side in [-1,1]:
                block(x+side*(w*.5-.081),-depth*.42,h*(k+.5)/9,.22,depth*1.134,h/9-.012,stone,.029)
        block(x,-depth*.44,.28,w+.4,depth*1.37,.61,slate,.079)
        block(x,-depth*.44,.63,w+.21,depth*1.29,.17,cap,.036)
        for k in [-1,0,1]:
            block(x+k*(w/2-.272),-depth-.076,h-.6,.346,.699,.843,stone,.06)
        block(x,-depth*.52,h-.138,w+.526,depth*1.41,.328,cap,.049)
        for k in [-1,1]:merlon(x+k*(w*.43),-depth+.052,h)
        if j:merlon(x,-depth,h)
        flag(x,-depth-.565,h-.273,1.71 if not j else 2.26,3.72 if not j else 4.253)
        ivy(x-s*w*.43,-depth-.341,h-.336,1.34)
    course(*sorted((cx+s*2.6,cx+s*13.4)),-.33,4.86,.78,.17,cap,1.7,.04,.01)
    x=cx+3.014*s
    beam((x,-.12,1.7),(x,-.884,2.62),.091,timber)
    beam((x,-.88,2.39),(x,-.88,2.74),.141,iron,.281)
    for i in range(5):
        beam((x+rnd(-.1,.1),-.89,2.703),(x+rnd(-.23,.23),-.88,3.24+rnd(-.12,.18)),.149,choice(['ffaf20','ffed7a','ff781a']),.01)
def roof(w,d,z,h):
    # Overlapping clay tile courses with ridge caps.
    w=w/2+.34;d=d/2+.34
    block(0,0,z-.129,w*2,d*2,.248,'68372a',.047)
    count=max(4,round(h*3.5))
    for i in range(count):
        a=1-i/count;b=1-(i+1)/count
        r=w-min(w,d);s=d-min(w,d)
        def ring(t,zz,offset):
            u=r+min(w,d)*t+offset;v=s+min(w,d)*t+offset
            return [(-u,-v,zz),(u,-v,zz),(u,v,zz),(-u,v,zz)]
        base=ring(a,z+(1-a)*h,.077)
        end=ring(b,z+(1-b)*h+.028,.022)
        for k in range(4):
            a1,a2,b1,b2=[Vector(p) for p in (base[k],base[(k+1)%4],end[k],end[(k+1)%4])]
            n=max(1,round((a2-a1).length/.379))
            for j in range(n):
                def tile(pt,fin,idx):return pt.lerp(fin,idx/n)
                panel([tile(a1,a2,j),tile(a1,a2,j+1),tile(b1,b2,j+1),tile(b1,b2,j)],tiles)
            beam(a1,a2,.069,'a13923',n=5)
    for sx in [-1,1]:
        for sy in [-1,1]:beam((sx*w,sy*d,z+.04),(sx*r,sy*s,z+h+.07),.117,'e76a38')
    if r+s>.01:beam((-r,-s,z+h),(r,s,z+h),.146,'d55a31')
def house(x,y,z,w,d,h,yaw):
    orient(x,y,z,yaw);block(0,0,h*.5,w,d,h,plaster,.042)
    for side in [-1,1]:
        block(0,side*d*.502,h-1.83,w+.11,.18,.167,timber)
        n=max(1,round(w/1.25))
        for j in range(n):
            xx=(j-(n-1)*.5)*w/n
            block(xx,side*(d/2+.012),h-1.018,.542,.082,.972,timber)
            block(xx,side*(d/2+.058),h-1.009,.384,.043,.81,shade)
            block(xx,side*(d/2+.114),h-1.478,.636,.273,.113,cap)
        for j in [-1,1]:block(side*(w/2+.031),j*d*.255,h-1,.123,.504,.902,shade)
    roof(w,d,h,min(w,d)*.364)
    block(w*.3,0,h+1.079,.575,.568,2.276,stone,.055)
    block(w*.3,0,h+2.184,.721,.748,.19,cap,.025)
    orient()
def cypress(x,y,z,h):
    beam((x,y,z),(x,y,z+h*.69),h*.036,timber)
    for k in range(5):
        w=h*(.119-.014*k)
        lump(x+rnd(-.1,.1),y,z+h*(.329+k*.121),w,w,h*.227,pine,7,.259)
group('Town / Upper quarter')
block(0,24,3.95,63,15.7,8.6,'a48f71')
for x in range(-30,32,5):
    for j in range(2):
        house(x+rnd(-.81,.7),19.9+j*6,7.507,rnd(3.8,5.35),rnd(3.18,4.53),rnd(2.5,4.665)+1.03*j,rnd(-.38,.38))
for i in range(36):cypress(rnd(-26,26),choice([17.31,22.52,28.4]),8.3,rnd(3.41,6.578))
for x,y,h,w,yaw in [(8.58,20.89,9.4,5.69,-.195),(-10.965,23.041,6.18,4.66,.206)]:
    group('Keep / Gallery '+str(x));orient(x,y,8.436,yaw)
    block(0,0,h*.5,w,w,h,stone,.105)
    for k in range(10):
        course(-w*.5,w*.5,-w*.5, k*.511+.26,.21,.52,stone,1,.031)
    for s in [-1,1]:
        slit(s*w*.283,-w/2-.134,3.381,.412,1.11)
        block(0,s*w*.32,h-3.2,w+.21,.346,.92,shade)
        if x>0:slit(s*w*.301,-w/2-.043,6.128,.489,1.348)
    block(0,0,h-1.939,w+.927,w+.927,.43,timber,.065)
    block(0,0,h-.919,w+.41,w+.41,1.773,shade)
    for side in [-1,1]:
        for j in range(7):
            u=(w+.726)*(j-3)/6
            for axis in range(2):
                def swap(v,z):return (u,v,z) if axis==0 else (v,u,z)
                v=side*(w+.687)/2
                block(*swap(v,h-.93),.166,.17,1.886,timber,.023)
                beam(swap(v*.81,h-2.973),swap(v*1.059,h-1.88),.113,timber,n=5)
                if j<6:
                    a=Vector(swap(v,h-1.81));b=Vector(swap(v,h-1.24))
                    b[axis]+=(w+.726)/6
                    beam(a,b,.066,'b36d37',n=5)
        for z in [h-1.286,h-.153]:
            block(0,side*(w+.75)*.5,z,w+1.02,.18,.178,timber)
            block(side*(w+.75)*.5,0,z,.18,w+1.02,.18,timber)
    flag(0,-w*.5-.654,h-1.342,2.164,h*.669)
    top=w*.557
    roof(w+.73,w+.73,h,top)
    z=h+top
    beam((0,0,z),(0,0,z+2.807),.071,timber)
    lump(0,0,z+2.77,.145,.145,.159,brass)
    group('Pennant / '+str(x));orient(x,y,8.436,yaw)
    for i in range(22):
        def knot(j,k):
            t=j/22
            return (-t*3.64,.244*sin(7*t),z+2.59-.19*t+.137*sin(7*t)-k*(1.062-.684*t**3))
        panel([knot(i,0),knot(i+1,0),knot(i+1,1),knot(i,1)],red)
# Ridge lines. Each ridge extends behind town and around the sides of the valley.
for row in range(3):
    group('Range / Ridge '+str(row))
    y=33.5+row*4.76
    for j in range(3):
        x0=rnd(-6,8);phase=rnd(0,7)
        dx=1.52
        strips=[]
        for i in range(-58,59):
            x=i*dx
            peak=(3.8+row*.21+1.67*cos(.243*x+phase)+1.12*cos(.593*x+phase)+.593*cos(x*1.781+2*phase)+rnd(-.79,.79))
            line=[]
            for k in range(8):
                u=k/7
                line.append((x+rnd(-.69,.69)+u*1.97,y+j*1.52-7*(1-u)+rnd(-.58,.58),-4+(peak+4)*u+rnd(-.62,.62)+.24*j))
            strips.append(line)
        for a,b in zip(strips,strips[1:]):
            for k in range(7):
                base=['477569','557785','8696a8'][row]
                if k>=5:base=['718574','7c9292','b2baba'][row]
                if k>=6 and row>=1 and b[k+1][2]>6.32:base='f8e9ca'
                for tri in [(a[k],b[k],a[k+1]),(a[k+1],b[k],b[k+1])]:
                    panel(tri,mul(base,rnd(.9,1.07)))
group('Range / Northern Alps')
for row in range(3):
    last=None
    for i in range(160):
        x=i*1.32-117
        top=25.8+3.49*cos(.204*x+row)+1.411*sin(.51*x+row)+rnd(-1.326,1.555)+row*3.12
        line=[(x+rnd(-1,1)+k*.45,82+row*9.6+k*1.224+rnd(-.72,1.024),2+(top-2)*k/7+rnd(-.7,.7)) for k in range(8)]
        if last:
            for j in range(7):
                tint=['355879','5f7b96','809bb4'][row]
                if j==6 and line[7][2]>31:tint='fff3dc'
                panel([last[j],line[j],last[j+1]],mul(tint,rnd(.87,1.07)))
                panel([last[j+1],line[j],line[j+1]],mul(tint,rnd(.89,1.026)))
        last=line
# The track is integrated into the terrain. Grass is scattered by distance to the path.
guide=[(812,2110),(812,1985),(800,1905),(745,1830),(617,1765),(525,1690),(621,1610),(718,1535),(774,1475),(783,1420),(754,1372),(692,1324),(633,1280),(592,1247),(570,1221),(570,1130)]
knots=[Vector(((x-540)/36,(1221-y)/18)) for x,y in guide]
curve=[]
for i in range(len(knots)-1):
    a,b,c,d=knots[max(i-1,0)],knots[i],knots[i+1],knots[min(i+2,len(knots)-1)]
    for j in range(14):
        u=j/14
        p=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
        curve.append(p)
from mathutils.kdtree import KDTree
tree=KDTree(len(curve))
for i,v in enumerate(curve):tree.insert((v.x,v.y,0),i)
tree.balance()
def dist(x,y):return tree.find((x,y,0))[2]
def height(x,y,d):
    edge=min(1,max(0,(d-3.3)/4.1))*min(1,max(0,(-y-2)*.25))
    return -.014+edge*(.456+.247*cos(x*.86+y*.5)+.225*sin(y*.744)+.102*cos(x*1.8)+max(0,abs(x)-10)*.231)
def ground(x,y):return height(x,y,dist(x,y))
group('Pass / Hillside')
# A triangulated surface with a continuous distance attribute. The shader mixes mineral and vegetation pigments.
landtags=[]
nx=230
for j in range(168):
    for i in range(nx):
        x=(i-nx/2)*.28+rnd(-.09,.09);y=1.4-.284*j+rnd(-.09,.09)
        r=dist(x,y)
        verts.append(Vector((x,y,height(x,y,r))))
        landtags.append(r)
        if i*j:
            n=j*nx+i
            poly((n-nx-1,n-1,n),'96a34d');poly((n,n-nx,n-nx-1),'96a34d')
group('Pass / Rut stones')
for i in range(720):
    j=random.randrange(3,len(curve)-16)
    tangent=(curve[j+1]-curve[j-1]).normalized()
    sd=choice([-1,1])
    r=rnd(3.34,4.24) if i<430 else rnd(.4,3.77)
    x,y=curve[j]+Vector((tangent.y,-tangent.x))*sd*r
    if dist(x,y)<2 and i<430:continue
    w=rnd(.06,.314) if i<430 else rnd(.036,.155)
    block(x,y,ground(x,y)+.006,w,w*rnd(.57,1.46),w*.332,choice(['c49a68','e8c18c','bb9361','dfb07c','a68563']),0,rnd(0,pi))
def lawn(x,y):
    # The hillside mesh south of -43 is pulled out eightfold by ArtDirection.cs.
    v=y if y>-43 else (y-301)/8
    r=dist(x,v);return r,height(x,v,r)
out=grow('Pass / Limestone outcrops')
pales=['b9b3a8','c4bcae','aaa69f','bdb09c']
def outcrop(x,y,r):
    # One leading rock, a few companions and a skirt of rubble.
    for size,n,level,spread in [(1,1,4,0),(.55,4,3,1.0),(.27,7,3,1.45),(.12,13,2,1.8)]:
        for i in range(n):
            a=shape.uniform(0,6.28);d=r*spread*shape.uniform(.75,1.1);w=r*.78*size*shape.uniform(.78,1.2)
            u=x+cos(a)*d*1.2;v=y+sin(a)*d*.9
            r0,z0=lawn(u,v)
            if v>-1.8-w or r0<3.75+w:continue
            crag(out,u,v,z0+w*.18,w,w*shape.uniform(.7,.95),w*shape.uniform(.62,1.05),shape.choice(pales),level)
for x,y,r in [(-14,-4.6,2.3),(-9.2,-5.2,1.35),(-12,-17,2.2),(14,-19,2.3),(13,-29.5,2.5),(-14,-33,1.9),(-5.5,-40,2.3),(14.5,-9.6,1.6),(1,-38,1.6),(-3.6,-9.6,.95),(-7.5,-27.5,1.9),(-11.5,-41,2.2),(9.6,-13.6,.9),(-6.6,-34,1.2),(-1.6,-14.2,.7),(-4,-50,2.2),(-12,-54,2.4),(1.4,-58,1.4),(14.4,-50,2),(-8,-62,1.8),(13.6,-60,2.2)]:
    outcrop(x,y,r)
out=grow('Pass / Pines')
for x,y,h in [(-14,-14,8),(-12.1,-15.6,5.4),(-15.4,-20,6.6),(-14,-26,5),(15,-26.4,7.4),(12.6,-33.4,5.4),(-14.6,-37.6,7.4),(12.6,-40.6,7),(-7.6,-42,5.6),(-13.5,-6.6,6.4),(13.4,-6.6,6.8),(15.4,-13,6.6),(-10.6,-31.4,4),(16.5,-20.6,7.6),(-17,-11,7.6),(16.4,-34,8),(-9.4,-37.4,4.6)]:
    if dist(x,y)>4.7:spruce(out,x,y,ground(x,y),h*1.05)
for i in range(26):
    x=i*2.05-26+shape.uniform(-.7,.7)
    spruce(out,x,24.4+3*shape.random(),6.2,shape.uniform(6.4,9.6),9,7)
for s in (-1,1):
    for i in range(16):
        x=s*shape.uniform(18.5,31);y=shape.uniform(-41,-1)
        spruce(out,x,y,ground(x,y),shape.uniform(5,9),9,7)
out=grow('Pass / Meadow')
patches=noise.noise
for j in range(13500):
    x=shape.uniform(-21,21);y=shape.uniform(-66,-.6);r,z=lawn(x,y)
    verge=3.75<r<5.1
    if r<3.7+shape.uniform(-.25,.3):continue
    if not verge and patches(Vector((x*.33,y*.33,3)))+.35*patches(Vector((x*1.3,y*1.3,8)))<.02:continue
    if verge and shape.random()<.45:continue
    tuft(out,x,y,z,shape.uniform(.20,.42) if verge else shape.uniform(.26,.62),shape.randint(5,8),'4d6030',shape.choice(['8b9c4f','96a358','7f9449','a3a55e']))
# A few poppies and daisies in small companies.
for x,y in [(-6.4,-7.4),(-8.8,-12.4),(9.8,-8.2),(11,-16.6),(-10.4,-22.6),(8.8,-31.6),(-4.4,-24.6),(10.4,-25.4)]:
    c,k=shape.choice([('c8372c',9),('e9e2cf',11)])
    core,faces=ball(1)
    for i in range(k):
        u=x+shape.gauss(0,.75);v=y+shape.gauss(0,.6)
        if dist(u,v)<4:continue
        z=ground(u,v)+shape.uniform(.24,.4)
        add([(u+p.x*.07,v+p.y*.07,z+p.z*.05) for p in core],faces,[rgb(c)]*len(faces),core,out)
group('Pass / Split rail fences')
def fence(path):
    last=None
    for x,y in path:
        z=ground(x,y)
        block(x,y,z+.61,.211,.236,1.39,timber,.028,rnd(-.31,.31))
        block(x,y,z+1.155,.227,.25,.115,iron,.014)
        if last:
            for h in [.53,1.01]:
                beam((last[0],last[1],last[2]+h),(x,y,z+h+rnd(-.081,.081)),.124,timber,n=4)
        last=(x,y,z)
fence([(-13,-26),(-11,-23.73),(-9,-21.82),(-6.72,-20.3),(-4.32,-19.5),(-1.74,-18.43)])
fence([(15,-22.4),(12.4,-23.2),(10,-24.5),(7.9,-26.2)])
group('Pass / Supply yard')
def barrel(x,y,r):
    z=ground(x,y)
    for i in range(12):
        a=i*pi/6;b=(i+1)*pi/6
        layers=[]
        for h,t in [(0,.85),(.9,1),(1.97,.87)]:
            layers.append([(x+cos(u)*v*r,y+sin(u)*v*r,z+h*r) for u,v in [(a,t),(b,t),(b,.1),(a,.1)]])
        loft(layers,timber)
    for h,t in [(.16,.92),(.89,1.044),(1.76,.962)]:
        beam((x,y,z+h*r),(x,y,z+(h+.14)*r),r*t,iron,n=12)
    beam((x,y,z+1.856*r),(x,y,z+1.947*r),r*.81,'a15f30',n=12)
for x,y in [(-7.61,-4.44),(-6.416,-4.32),(-7.54,-5.68),(10.18,-3.474),(10.88,-4.606)]:
    barrel(x,y,.589)
for x,y,a in [(-9.34,-5.52,.235),(-8.79,-6.86,-.082),(11.5,-5.582,.127)]:
    orient(x,y,ground(x,y)+.626,a)
    block(0,0,0,1.36,1.23,1.26,timber,.017)
    for s in [-1,1]:
        block(0,0,s*.57,1.495,1.369,.158,'b97942')
        block(.65*s,0,0,.18,1.38,1.249,'b17846')
        beam((s*.661,-.682,-.586),(-s*.661,-.682,.586),.092,'bc7e4b',n=4)
    orient()
out=grow('Town / Cypress garden')
for x,y,n in [(-9.6,-7.4,5),(-15.6,-9.4,4),(-11,-12.4,4),(-14.6,-23,5),(-8.8,-20.4,3),(9.8,-6.4,4),(12.2,-11,5),(12.8,-15.6,4),(15.4,-23.4,3),(10.8,-28.4,4),(9.4,-36,4),(-4,-29.6,4),(-9.8,-34,5),(-2.6,-41,4),(-12.6,-29.6,4),(-5.2,-11.4,3),(-6.6,-3.4,3),(8.9,-3.3,3),(-3.4,-21.6,3),(15.4,-37.6,4),(-7,-47,5),(-1.4,-53,4),(12,-46.6,4),(-14.4,-48,4),(-5,-58,4),(-8.4,-25,4),(-3,-34.6,3),(9.2,-19.8,3)]:
    for i in range(n):
        u=x+shape.gauss(0,1.05);v=min(-2.6,y+shape.gauss(0,.8));r=shape.uniform(.42,.92)
        r0,z0=lawn(u,v)
        if r0<4+r:continue
        dark,light=shape.choice([('2b3f24','7d9350'),('33472a','90a05a'),('283d28','6c8a52')])
        bush(out,u,v,z0-.05,r,r*shape.uniform(1.0,1.45),dark,light,round(90+120*r))
def material():
    m=bpy.data.materials.new('Local stone, enamel & cloth')
    m.use_nodes=True
    nodes=m.node_tree.nodes
    v=nodes.new('ShaderNodeVertexColor');v.layer_name='Pigment'
    v.location=(-540,210)
    shader=nodes.get('Principled BSDF')
    m.node_tree.links.new(v.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value=.83
    return m
# Keep the closed door visible in both editors. At play time the dynamic gate replaces it.
with bpy.data.libraries.load(str(ROOT/'Art/Foundry.blend'),link=False) as (_,dst):
    dst.objects=['Oak']
oak=dst.objects[0]
oak.name='Gate / Oak editor view'
scene.collection.objects.link(oak)
oak.location=(30/36,0,0)
oak.rotation_euler.z=pi
pigment=oak.data.color_attributes.new('Pigment','BYTE_COLOR','CORNER')
for poly in oak.data.polygons:
    shade=tuple(bytes.fromhex(oak.data.materials[poly.material_index].name))
    for loop in poly.loop_indices:pigment.data[loop].color_srgb=tuple(k/255 for k in shade)+(1,)
mat=material()
for name,v,faces,colors in models:
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],faces);m.update()
    ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob)
    m.materials.append(mat)
    col=m.color_attributes.new('Pigment','BYTE_COLOR','CORNER')
    colors_v=[]
    for p,c in zip(faces,colors):
        colors_v.extend([k for k in (*[v/255 for v in c],1)]*len(p))
    col.data.foreach_set('color_srgb',colors_v)
    if name in puffs:
        assert len(puffs[name])==len(v),(name,len(puffs[name]),len(v))
        m.attributes.new('Puff','FLOAT_VECTOR','POINT').data.foreach_set('vector',[k for n in puffs[name] for k in n])
    if name=='Pass / Hillside':
        m.attributes.new('Road','FLOAT','POINT').data.foreach_set('value',landtags)
    ob.select_set(False)
    print(name,len(v),len(faces),flush=True)
sun=bpy.data.lights.new('Afternoon','SUN');sun.energy=3.2;sun.angle=.082
s=bpy.data.objects.new('Afternoon',sun);scene.collection.objects.link(s)
s.rotation_euler=Vector((.69,-.313,1)).to_track_quat('Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Sky');scene.world.color=(.43,.56,.73)
cam=bpy.data.cameras.new('Review');cam.type='ORTHO';cam.ortho_scale=53.333
ob=bpy.data.objects.new('Review',cam);scene.collection.objects.link(ob)
ob.location=(0,14.5-80*.8660254,40);ob.rotation_euler=(math.radians(60),0,0);scene.camera=ob
scene.render.resolution_x=1080;scene.render.resolution_y=1920
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.shading.color_type='VERTEX';sp.shading.show_cavity=True
        sp.overlay.show_overlays=False
        sp.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Art/District.blend'))
exec((ROOT/'Art/ExportDistrict.py').read_text())
