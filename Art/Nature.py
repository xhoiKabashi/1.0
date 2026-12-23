"""Sculpted rocks, leaf bushes, firs and grass for Art/District.py, which runs this file with its
own helpers in scope. Every point also gets a shading normal: smooth on the rocks, and pointing out
of the crown on leaves, needles and blades, so that foliage takes the light as one soft mass."""
import bmesh
from mathutils import noise
shape=random.Random(1443)
puffs={}
def grow(label):
    """Start a group whose points carry their own normals."""
    group(label);puffs[label]=[]
    return puffs[label]
def add(points,faces,tones,normals,out):
    n=len(verts);verts.extend(Vector(p) for p in points)
    for f,c in zip(faces,tones):polys.append(tuple(i+n for i in f));tints.append(c)
    out.extend(Vector(v).normalized() for v in normals)
def tone(a,b,t,gain=1):
    t=min(1,max(0,t))
    return tuple(min(255,max(0,round((x+(y-x)*t)*gain))) for x,y in zip(rgb(a),rgb(b)))
balls={}
def ball(level):
    if level not in balls:
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=level,radius=1)
        balls[level]=([v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]);bm.free()
    return balls[level]
def smooth(points,faces):
    out=[Vector() for _ in points]
    for f in faces:
        a,b,c=(points[i] for i in f[:3]);n=(b-a).cross(c-a)
        for i in f:out[i]+=n
    return out
def crag(out,x,y,z,rx,ry,rz,pale,level=3):
    """A weathered limestone boulder: a ball split along random planes, then eroded."""
    base,faces=ball(level)
    cuts=[(Vector((shape.gauss(0,1),shape.gauss(0,1),shape.gauss(0,.75))).normalized(),shape.uniform(.55,.88)) for _ in range(11)]
    cuts.append((Vector((shape.uniform(-.25,.25),shape.uniform(-.25,.25),1)).normalized(),shape.uniform(.6,.8)))
    seed=Vector((shape.uniform(-90,90),shape.uniform(-90,90),shape.uniform(-90,90)));turn=shape.uniform(0,6.28)
    points=[]
    for p in base:
        p=p.copy()
        for n,d in cuts:
            over=p.dot(n)-d
            if over>0:p-=n*over*.94
        ledge=noise.noise(Vector((p.x*.8,p.y*.8,p.z*5.2))+seed)
        p*=1+.13*noise.noise(p*1.7+seed)+.055*noise.noise(p*4.6+seed)+.035*ledge
        q=Vector((p.x*rx,p.y*ry,p.z*rz))
        points.append(Vector((x+q.x*cos(turn)-q.y*sin(turn),y+q.x*sin(turn)+q.y*cos(turn),z+q.z)))
    n=smooth(points,faces);tones=[]
    for f in faces:
        c=(points[f[0]]+points[f[1]]+points[f[2]])/3
        up=(c.z-z)/rz*.5+.5
        grain=.93+.13*noise.noise(c*2.3+seed)+.05*noise.noise(Vector((c.x,c.y,c.z*7))+seed)
        tones.append(tone('6f6c69',pale,.18+.82*up,grain))
    add(points,faces,tones,n,out)
def bush(out,x,y,z,r,h,dark='2c4024',light='7f9450',leaves=150):
    core,faces=ball(1)
    add([(x+p.x*r*.72,y+p.y*r*.72,z+h*.42+p.z*h*.46) for p in core],faces,[rgb('24351f')]*len(faces),core,out)
    bumps=[(shape.uniform(0,6.28),shape.uniform(.1,.55),shape.uniform(.5,.75)) for _ in range(5)]
    for i in range(leaves):
        a,d,k=bumps[i%5]
        v=Vector((shape.gauss(0,1),shape.gauss(0,1),shape.gauss(.45,.8))).normalized()
        at=Vector((x+cos(a)*d*r+v.x*r*k,y+sin(a)*d*r+v.y*r*k,z+max(.02,h*(.38+.62*(v.z*k+.12)))))
        face=(v+Vector((shape.gauss(0,.45),shape.gauss(0,.45),shape.gauss(0,.45)))).normalized()
        u=face.orthogonal().normalized();w=face.cross(u);b=shape.uniform(0,6.28)
        u,w=u*cos(b)+w*sin(b),w*cos(b)-u*sin(b)
        s=shape.uniform(.10,.17)
        lit=(at.z-z)/h
        add([at-u*s,at-w*s*.55,at+u*s,at+w*s*.55],[(0,1,2,3)],[tone(dark,light,lit*.95+shape.uniform(-.22,.18))],[v+Vector((0,0,.35))]*4,out)
def spruce(out,x,y,z,h,whorls=12,arms=9):
    """A mountain fir: tiers of hanging boughs, each a folded, toothed strip."""
    beam((x,y,z-.3),(x,y,z+h*.93),h*.021,'4a3428',h*.005,7)
    out.extend((p-Vector((x,y,p.z))).normalized() for p in verts[len(out):])
    wide=h*shape.uniform(.20,.24)
    for i in range(whorls):
        t=i/(whorls-1);level=z+h*(.10+.86*t)
        reach=wide*(1-t)**.8+h*.018
        spin=shape.uniform(0,6.28)
        n=max(5,round(arms*(1-.4*t)))
        for k in range(n):
            a=spin+k*2*pi/n+shape.uniform(-.18,.18);r=reach*shape.uniform(.8,1.14)
            d=Vector((cos(a),sin(a),0));s=Vector((-sin(a),cos(a),0));sag=shape.uniform(.30,.48)
            points=[];nor=[];steps=5
            for j in range(steps+1):
                u=j/steps
                mid=Vector((x,y,level+h*.028))+d*r*u+Vector((0,0,-r*sag*u*u+r*.05*sin(u*3.1)))
                span=r*(.30*sin(min(1,u*1.25)*pi*.62)+.03)*(1-u)**.42*(1.18 if j%2 else .74)
                drop=Vector((0,0,-span*.62))
                points+=[mid-s*span+drop,mid,mid+s*span+drop]
                nor+=[d*.5-s*.4+Vector((0,0,.75)),d*.45+Vector((0,0,.95)),d*.5+s*.4+Vector((0,0,.75))]
            faces=[];tones=[]
            for j in range(steps):
                b=j*3
                for q in (0,1):
                    faces.append((b+q,b+q+1,b+q+4,b+q+3))
                    tones.append(tone('20352a','63804f',(j+.5)/steps*.72+.22*t+shape.uniform(-.09,.09)))
            add(points,faces,tones,nor,out)
def tuft(out,x,y,z,h,blades,dark,light):
    for i in range(blades):
        a=shape.uniform(0,6.28);d=Vector((cos(a),sin(a),0));s=Vector((-sin(a),cos(a),0))
        k=h*shape.uniform(.6,1.15);w=k*shape.uniform(.045,.075)+.008;lean=k*shape.uniform(.15,.62)
        o=Vector((x,y,z-.04))+d*shape.uniform(0,.13)
        m=o+d*lean*.35+Vector((0,0,k*.62));tip=o+d*lean+Vector((0,0,k))
        add([o-s*w,o+s*w,m-s*w*.8,m+s*w*.8,tip],[(0,1,3,2),(2,3,4)],[tone(dark,light,.2),tone(dark,light,shape.uniform(.55,1))],
            [Vector((0,0,1))+d*.25]*5,out)
