"""Run with blender -b -t 4 -P Art/Foundry.py. Local forward is Blender Y.
Each named joint exports one indexed, vertex-painted mesh for the fixed camera."""
import bpy, math, struct, random
from mathutils import Vector, Matrix
from pathlib import Path
from math import sin, cos, pi
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
random.seed(82)
parts=[]
palette={}
iron='425068'; edge='b8ced8'; gold='eca53e'; sun='ffe698'; boot='39202a'; leather='824328'; dark='211622'; red='bb1721'; plum='67102a'; jade='08706b'; teal='123a48'; skin='e69c61'
def start(name,p=(0,0,0)):
    global verts,faces,colors,piv
    verts=[]; faces=[]; colors=[]; piv=Vector(p)
    parts.append((name,piv,verts,faces,colors))
def face(indices,c):
    faces.append(indices); colors.append(c)
def rings(levels,c,n=12):
    j=len(verts)
    for h,(x,y,z,rx,ry) in enumerate(levels):
        for k in range(n):
            a=(k+.5)*pi*2/n
            verts.append(Vector((x+rx*cos(a),y+ry*sin(a),z))-piv)
        if h:
            for k in range(n):
                a=j+(h-1)*n+k; b=j+(h-1)*n+(k+1)%n
                face([a,b,b+n,a+n],c[h-1] if type(c)==list else c)
    face(list(reversed(range(j,j+n))),c[0] if type(c)==list else c)
    face(list(range(j+h*n,j+(h+1)*n)),c[-1] if type(c)==list else c)
def orb(x,y,z,w,d,h,c,n=10):
    rings([(x,y,z+h*sin(a),w*cos(a),d*cos(a)) for a in (-1.45,-.79,-.25,.28,.82,1.45)],c,n)
def bar(a,b,r,c,w=None,n=8):
    a,b=Vector(a),Vector(b)
    i=len(verts)
    rings([(0,0,0,r,r),(0,0,(b-a).length,w if w!=None else r,w if w!=None else r)],c,n)
    rot=(b-a).to_track_quat('Z','Y')
    for k in range(i,len(verts)):verts[k]=rot@(verts[k]+piv)+a-piv
def block(x,y,z,w,d,h,c):
    rings([(x,y,z+t*h/2,w*.7071,d*.7071) for t in [-1,1]],c,4)
def blade(x,y,z):
    bar((x,y,z-.24),(x,y,z+.18),.059,leather)
    bar((x-.22,y,z+.17),(x+.22,y,z+.17),.052,gold)
    bar((x,y,z+.18),(x,y+.27,z+1.2),.117,edge,.067,4)
    bar((x,y+.27,z+1.2),(x,y+.33,z+1.4),.067,'ffffff',.001,4)
for role in ('Guard','Bow','Chief','Lord','Hood','Veteran'):
    archer=role in ('Bow','Hood','Veteran')
    ally=archer or role=='Lord'; heavy=role in ('Chief','Lord')
    cape,shade=(red,plum) if ally else (jade,teal)
    plate=gold if heavy else iron
    if role=='Hood':plate='972024';cape='862431'
    if role=='Veteran':plate='946546';cape='72203a'
    start(role+'Body',(0,0,.94))
    rings([(0,0,z,w,w*.71) for z,w in [(.61,.51),(.67,.5),(.98,.35),(1.15,.38),(1.54,.52),(1.65,.38)]],[gold,cape,leather,iron,plate])
    block(0,.284,1.055,.195,.04,.13,gold)
    for s in (-1,1):
        orb(.45*s,0,1.48,.244,.29,.22,plate)
        bar((.46*s,0,1.36),(.46*s,0,1.41),.24,gold)
    # pleated cloak with gold edging
    for k in range(7):
        i=(k-3)/3
        y=-.49+.14*i*i+.035*(k%2)
        z=.54+.2*abs(i)
        rings([(.46*i,y,z,.099,.055),(.46*i,y,z+.047,.1,.058),(.36*i,-.29,1.6,.085,.095)],[gold,cape if k%2==0 else ('e92c22' if ally else '139589')],6)
    orb(0,0,1.65,.45,.393,.146,cape)
    orb(0,0,1.923,.346,.34,.373,skin)
    orb(0,.12,1.815,.34,.269,.226,'968481' if role=='Veteran' else boot)
    orb(0,.31,1.929,.267,.098,.124,skin)
    for s in (-1,1):orb(.125*s,.39,1.99,.043,.023,.035,dark,6)
    rings([(0,0,z,w,w) for z,w in [(2.045,.397),(2.06,.42),(2.11,.38),(2.27,.31),(2.36,.15),(2.4,.04)]],[gold,edge,plate,plate,gold],14)
    for s in [-1,1]:
        bar((s*.319,.11,2.02),(s*.319,.103,1.776),.096,plate,.08)
        if heavy:
            bar((s*.26,0,2.15),(s*.55,-.02,2.37),.139,gold,.097)
            bar((s*.55,-.02,2.37),(s*.6,.07,2.72),.097,sun,.005)
    if role=='Hood':
        orb(0,-.11,2.057,.431,.433,.426,'b51d28')
        for s in (-1,1):bar((s*.325,.172,2.133),(s*.328,.181,1.681),.086,'be2d21',.113)
    elif role=='Veteran':
        bar((0,0,2.31),(0,0,2.611),.113,gold,.009)
        bar((0,.411,2.093),(0,.424,1.922),.041,gold)
    else:
        rings([(0,0,2.34,.08,.08),(0,-.084,2.53,.12,.21),(0,-.36,2.46,.09,.201),(0,-.56,2.17,.044,.04)],cape,8)
    if not ally:
        for s in [-1,1]:
            bar((0,-.461,1.424),(s*.243,-.459,1.15),.031,sun)
            bar((s*.243,-.459,1.15),(0,-.534,.804),.031,gold)
            bar((s*.327,-.172,2.039),(s*.248,-.115,1.756),.098,plate)
        orb(0,-.482,1.138,.103,.044,.141,gold,6)
    if archer:
        bar((-.25,-.25,1.14),(.48,-.23,2.02),.156,leather)
        for i in range(3):bar((.35+i*.075,-.23,1.93),(.58+i*.075,-.24,2.25),.027,sun)
    for s in [-1,1]:
        x=s*.205
        start(role+('Heel' if s<0 else 'Toe'),(x,0,.902))
        bar((x,0,.91),(x,.045,.453),.188,teal if not ally else plum,.135)
        bar((x,.045,.5),(x,0,.118),.155,boot,.113)
        bar((x,.042,.49),(x,.042,.441),.16,leather)
        orb(x,.09,.122,.146,.24,.122,boot,8)
        x=s*.5
        start(role+('Left' if s<0 else 'Right'),(x,0,1.49))
        bar((x,0,1.49),(x*1.15,.19,1.218),.157,shade,.124)
        bar((x*1.15,.19,1.218),(x,.53,1.35),.139,leather,.105)
        orb(x,.538,1.35,.123,.123,.121,skin)
        if s<0 and archer:
            for j in [-1,1]:
                bar((x,.59,1.35),(x+.131,.494,1.35+j*.56),.057,gold,.043)
                bar((x+.131,.494,1.35+j*.56),(x+.428,.24,1.35+j*.859),.05,sun,.031)
                bar((x+.428,.24,1.35+j*.859),(x+.431,.114,1.35),.013,'fffad8')
        elif s<0:
            # Shield slants outward to stay readable from behind
            org=Vector((-.653,.38,1.204)); normal=Vector((-.836,.549,.06))
            for r,t,l,c in [(.64,-.08,.09,gold),(.565,.09,.129,shade),(.31,.129,.16,gold),(.24,.16,.23,iron),(.57,-.09,-.08,cape),(.26,-.125,-.09,gold)]:
                bar(org+normal*t,org+normal*l,r,c,n=14)
        elif not archer:blade(x,.54,1.35)
start('Standard')
bar((0,-.42,.8),(0,-.42,3.91),.048,leather)
bar((0,-.42,3.84),(0,-.42,4.18),.106,gold,.005)
for k in range(11):
    x=.075+.132*k
    y=-.43-.29*x+.092*sin(4*x)
    z=3.86-.119*x+.07*sin(5*x)
    block(x,y,z-.47,.148,.068,.94-.24*(k==10),teal if k%4==1 else jade)
    block(x,y,z,.149,.072,.053,gold)
    block(x,y,z-.47,.15,.09,.077+.149*abs(4-k) if 1<=k<=7 else .038,sun)
start('Steed')
orb(0,0,1.08,.47,1.01,.537,leather)
orb(0,0,1.27,.51,.58,.401,red)
bar((0,.51,1.07),(0,.978,2.07),.393,leather,.26)
bar((0,.99,2.048),(0,1.565,1.77),.285,leather,.2)
for s in [-1,1]:
    bar((s*.14,.97,2.193),(s*.194,.844,2.461),.102,boot,.012)
    bar((s*.197,1.38,1.89),(s*.453,.19,1.32),.034,gold)
bar((0,-.75,1.33),(0,-1.346,.373),.156,boot,.1)
for i in range(2):
    start('Trot'+str(i),(0,0,1))
    for s in [-1,1]:
        x=s*.254;y=s*(1-2*i)*.65
        bar((x,y,1.128),(x,y,.138),.138,leather,.09)
        bar((x,y,.218),(x,y,.022),.117,boot)

# Heavy mountain sheepdog and wall firearm
start('Hound')
fur='c8b6a0'
orb(0,0,.76,.36,.707,.36,fur)
orb(0,.43,.91,.46,.45,.48,'f4dfba')
orb(0,.73,1.224,.334,.31,.32,'947968')
orb(0,1.007,1.146,.215,.208,.156,boot)
orb(0,1.183,1.182,.145,.107,.09,dark)
for s in [-1,1]:
    orb(s*.24,.71,1.342,.14,.16,.149,boot)
    orb(s*.156,.997,1.29,.044,.041,.051,dark,7)
bar((0,.419,1.017),(0,.55,1.11),.425,red)
bar((0,-.43,.78),(0,-.819,1.255),.118,fur,.14)
bar((0,-.819,1.255),(0,-.622,1.413),.14,'fff5d6',.038)
for i in range(2):
    start('Paw'+str(i),(0,0,.696))
    for s in [-1,1]:
        x=s*.216;y=s*(1-2*i)*.451
        bar((x,y,.78),(x,y,.105),.138,fur,.087)
        orb(x,y+.04,.09,.112,.157,.086,boot,7)
start('Musket',(0,0,1.48))
bar((.46,-.16,1.416),(-.36,.888,1.452),.138,leather,.094)
bar((.242,.129,1.52),(-.838,1.58,1.54),.082,iron)
bar((-.78,1.49,1.54),(-.848,1.59,1.54),.094,gold)
# gate faces local +Y
start('Oak')
for i in range(12):
    x=(i-5.5)*.333
    h=2.59+1.93*math.sqrt(1-(x/2)**2)
    block(x,0,h/2,.32,.17,h,random.choice(['9f4c22','884122','77341c','a45629']))
    block(x-.14,.095,h/2,.019,.024,h,'de8641')
    for j in range(6):
        block(x+random.uniform(-.14,.14),.094,random.uniform(.5,h-.5),.013,.019,random.uniform(.22,.97),'55261b')
for s in [-1,1]:
    for x in [.064,1.895]:block(s*x,.134,1.54,.111,.114,3.08,boot)
    for z in [.48,1.85,2.92]:
        block(s,.163,z,1.974,.12,.202,dark)
        block(s,.221,z+.079,1.948,.036,.03,iron)
        for i in range(5):orb(s*(.19+i*.4),.245,z,.044,.042,.044,gold,6)
    for i in range(12):
        a=i*pi/6;b=a+pi/6
        bar((s*.37+.162*cos(a),.302,1.54+.184*sin(a)),(s*.37+.162*cos(b),.302,1.54+.184*sin(b)),.039,gold)
    orb(s*.37,.267,1.72,.094,.085,.102,gold)
start('Fracture')
for i in range(6):
    x,z=-.91+i*.176,2.86-i*.39
    bar((x,.292,z),(x+.236,.292,z-.445),.064,dark,.029)
start('Breach')
block(.864,.292,1.44,.58,.074,2.55,dark)
for z in [.64,2.29]:bar((.45,.359,z), (1.28,.359,z+.206),.133,leather)
# Keep distinct origins in the .blend. Export a compact binary mesh stream with flat normals.
with (root/'Assets/Resources/Foundry.bytes').open('wb') as f:
    def put(fmt,*v):f.write(struct.pack('<'+fmt,*v))
    def vec(v):put('3f',v.x,v.z,v.y)
    put('i',len(parts))
    for name,p,v,faces,cs in parts:
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        col=next((i for i,r in enumerate(['Guard','Bow','Chief','Lord','Steed','Oak']) if name.startswith(r)),0)
        if name.startswith('Hood'):col=7
        if name.startswith('Veteran'):col=8
        if name.startswith('Trot'):col=4
        if name.startswith(('Hound','Paw')):col=6
        if name.startswith('Musket'):col=9
        if name in ['Fracture','Breach']:col=5
        ob.location=p+Vector((col*3,0,0))
        if name in ('Breach','Fracture'):ob.hide_set(True)
        for c in dict.fromkeys(cs):
            if c not in palette:
                m=bpy.data.materials.new(c);m.diffuse_color=tuple((int(c[t:t+2],16)/255)**2.2 for t in (0,2,4))+(1,);palette[c]=m
            mesh.materials.append(palette[c])
        put('B',len(name));f.write(name.encode());vec(p)
        put('ii',len(v),len(faces))
        for a in v:vec(a)
        for poly,c in zip(mesh.polygons,cs):
            poly.material_index=mesh.materials.find(c)
            f.write(bytes.fromhex(c));vec(poly.normal)
            put('B',len(poly.vertices))
            for a in poly.vertices:put('H',a)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Foundry.blend'))

