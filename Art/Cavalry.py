"""Run with blender -b -t 4 -P Art/Cavalry.py. Local forward is Blender Y.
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

# One object per articulated joint. Local forward is +Y. All distances in metres.
brass='eab24f'; glint='ffe5a0';steel='687998';blue='273853';ebony='211723'
wine='71152b'; scarlet='d3222a'; satin='ff4931'
def cloth(a,b,c,d,color):
    i=len(verts);verts.extend([Vector(p)-piv for p in (a,b,c,d)])
    face([i,i+1,i+2],color);face([i,i+2,i+3],color)
def line(nodes,r,c,n=6):
    for a,b in zip(nodes,nodes[1:]):bar(a,b,r,c,n=n)
def haunch(levels,c,n=14):
    # Lenticular sections along the spine, from tail to chest.
    i=len(verts)
    rings([(0,-z,y,w,h) for y,z,w,h in levels],c,n)
    for k in range(i,len(verts)):
        p=verts[k]+piv;verts[k]=Vector((p.x,p.z,-p.y))-piv
def medallion(p,normal,r,c):
    p=Vector(p);d=Vector(normal).normalized()
    for a,b,k,color in [(0,.09,1,brass),(.08,.12,.86,c),(.11,.16,.52,glint),(.16,.32,.379,brass)]:
        bar(p+d*(r*a),p+d*(r*b),r*k,color,n=12)
def livery(code,coat,mane,hem,commander):
    def part(s,p=(0,0,0)):start(code+s,p)
    part('Barrel',(0,0,1.42))
    haunch([(-1.225,1.382,.091,.146),(-1.09,1.383,.364,.401),(-.79,1.39,.482,.523),(-.432,1.346,.407,.507),(-.08,1.29,.451,.516),(.28,1.33,.482,.549),(.68,1.412,.485,.566),(.963,1.436,.366,.413),(1.055,1.42,.19,.243)],coat)
    # Saddle and quilted housings
    orb(0,-.08,1.82,.527,.664,.193,boot)
    orb(0,-.179,1.918,.409,.467,.132,leather)
    for s in (-1,1):
        x=s*.432
        # Faceted drape, lining, piped hem and gold lozenges
        rows=[(-1.04,.425,1.706,1.156),(-.773,.509,1.798,.891),(-.41,.527,1.831,1.025),(.046,.517,1.764,.872),(.496,.498,1.743,1.128)]
        for k in range(4):
            a,b=rows[k:k+2]
            def fringe(v,q):return (s*(v[1]-.07*q),v[0],v[3]+(v[2]-v[3])*q)
            cloth(fringe(a,0),fringe(b,0),fringe(b,.089),fringe(a,.089),brass)
            cloth(fringe(a,.089),fringe(b,.089),fringe(b,1),fringe(a,1),hem if k%2 else wine)
            line([fringe(a,.96),fringe(b,.96)],.042,leather)
        medallion((s*.522,-.735,1.324),(s,0,0),.159,hem)
        line([(s*.45,-.23,1.839),(s*.507,-.178,1.433),(s*.4,-.121,.992)],.047,boot)
        line([(s*.39,.266,1.61),(s*.503,.682,1.529),(s*.369,.96,1.37),(0,1.085,1.223)],.092,leather)
        line([(s*.407,.471,1.601),(s*.491,.77,1.48),(s*.327,1.02,1.343),(0,1.132,1.209)],.032,brass)
        medallion((s*.44,.819,1.46),(s,.315,0),.122,hem)
        # Thigh, knee guard, stirrup, boot and spur
        bar((s*.19,-.14,2.042),(s*.517,.259,1.547),.18,blue,.149)
        orb(s*.532,.248,1.54,.169,.167,.164,steel)
        bar((s*.526,.193,1.466),(s*.563,-.034,1.04),.159,boot,.092)
        bar((s*.549,.182,1.438),(s*.554,.134,1.349),.15,brass,.142)
        orb(s*.558,.072,1.015,.144,.26,.116,boot,8)
        line([(s*.624,.16,1.357),(s*.68,.077,.93),(s*.481,.073,.921)],.027,brass)
    medallion((0,1.078,1.262),(0,1,0),.207,hem)
    part('Tail',(0,-1.091,1.642))
    rings([(0,-1.879,.628,.036,.12),(.063,-1.812,.868,.142,.184),(.108,-1.581,1.351,.182,.204),(0,-1.342,1.632,.145,.23),(0,-1.123,1.699,.091,.14)],mane,9)
    part('Neck',(0,.635,1.548))
    rings([(0,.617,1.314,.314,.349),(0,.699,1.694,.416,.453),(0,.822,1.955,.338,.455),(0,1.023,2.278,.248,.366),(0,1.189,2.468,.19,.211)],coat,14)
    # Mane, poll, long jaw and muzzle
    for k in range(8):
        t=k/7; y=.358+t*.711; z=1.753+.816*t
        bar((0,y+.08,z),(-.074,y-.242,z-.046),.153,mane,.036,7)
    bar((0,1.222,2.393),(0,1.753,1.894),.296,coat,.174,12)
    orb(0,1.328,2.274,.291,.305,.34,coat,12)
    orb(0,1.765,1.891,.187,.233,.163,'453237' if not commander else '897371')
    for s in (-1,1):
        bar((s*.146,1.203,2.541),(s*.237,1.149,2.85),.087,coat,.018,7)
        orb(s*.249,1.472,2.346,.064,.078,.057,ebony,8)
        orb(s*.289,1.505,2.363,.018,.026,.024,'ffffcc',6)
        orb(s*.112,1.941,1.927,.047,.028,.04,ebony,7)
        line([(s*.194,1.201,2.559),(s*.296,1.339,2.305),(s*.191,1.731,1.927)],.044,leather)
        line([(s*.212,1.728,1.951),(s*.393,.988,1.805),(s*.392,.518,2.21)],.022,boot)
        medallion((s*.207,1.719,1.928),(s,0,0),.079,hem)
    bar((0,1.568,2.068),(0,1.664,1.987),.221,leather,.223,12)
    bar((0,1.652,2.008),(0,1.688,1.971),.226,brass,.224,12)
    # Gilded chamfron and central ridge
    for s in [-1,1]:
        cloth((0,1.433,2.632),(s*.286,1.41,2.51),(s*.106,1.822,2.098),(0,1.862,2.072),brass if commander else steel)
        line([(s*.231,1.453,2.501),(s*.149,1.698,2.262),(0,1.861,2.076)],.029,glint)
    bar((0,1.488,2.626),(0,1.893,2.078),.071,glint,.019,6)
    medallion((0,1.666,2.438),(0,1,.6),.097,red)
    # Four separately hinged legs. Upper and lower joints point down at rest.
    for i in range(4):
        s=(-1,1)[i%2];front=i<2;x=s*.269;y=.662 if front else -.746
        part('Upper'+str(i),(x,y,1.413))
        bar((x,y,1.414),(x,y,.716),.223 if front else .247,coat,.114,9)
        orb(x,y,.721,.131,.148,.131,coat,7)
        part('Cannon'+str(i),(x,y,.718))
        bar((x,y,.718),(x,y,.135),.101,coat,.071)
        bar((x,y,.59),(x,y,.364),.109,blue,.087)
        bar((x,y,.41),(x,y,.365),.097,brass,.095)
        bar((x,y,.295),(x,y,.117),.09,'efd4af' if i%2 else coat,.094)
        part('Hoof'+str(i),(x,y,.121))
        bar((x,y,.172),(x,y+.036,.018),.101,boot,.135,8)
        bar((x,y+.029,.047),(x,y+.035,0),.138,iron,.14,8)
    part('Knight',(0,-.129,1.965))
    rings([(0,-.114+f*.182,1.886+f*.891,w,w*.69) for w,f in [(.34,0),(.284,.215),(.309,.34),(.447,.728),(.428,.846),(.276,1)]],[blue,leather,iron,steel,hem],12)
    for j in range(3):
        rings([(0,-.041+j*.011,2.14+j*.09+q,.323+.039*j,.234+j*.032) for q in [0,.038]],brass if commander else edge)
    orb(0,.042,2.72,.416,.342,.123,scarlet)
    for s in [-1,1]:
        x=s*.411
        orb(x,.05,2.604,.218,.258,.207,brass if commander else steel)
        bar((x,.046,2.565),(x,.046,2.507),.236,glint,.218)
        bar((x,.056,2.545),(x*1.214,.123,2.296),.148,hem,.117)
        bar((x*1.214,.123,2.296),(s*.389,.53,2.271),.128,iron,.095)
        orb(s*.386,.53,2.276,.115,.137,.106,boot)
    # Vented visor, flared cheek guards, crest and swept plume
    orb(0,.126,2.991,.316,.325,.369,blue)
    rings([(0,.121,z,w,w) for z,w in [(3.059,.358),(3.114,.363),(3.263,.312),(3.379,.154),(3.416,.059)]],[brass,steel if not commander else brass,iron if not commander else glint,brass],14)
    for s in [-1,1]:
        bar((s*.288,.219,3.089),(s*.232,.267,2.785),.093,brass,.072)
        bar((s*.219,.401,3.004),(s*.056,.453,2.973),.035,glint,.02)
        if commander:
            line([(s*.25,.098,3.19),(s*.447,.031,3.35),(s*.504,-.127,3.572)],.06,brass)
    bar((0,.456,3.065),(0,.483,2.837),.054,brass,.033)
    rings([(0,.12,3.39,.076,.076),(0,.027,3.598,.129,.196),(0,-.299,3.709,.118,.323),(0,-.641,3.533,.086,.214),(0,-.899,3.076,.018,.047)],['b81b27','ff432a',scarlet,wine],10)
    # Heater-red shield with gold bosses and a two-headed eagle in relief
    axis=Vector((-.655,.731,.19)).normalized();org=Vector((-.592,.442,2.291))
    right=Vector((axis.y,-axis.x,0)).normalized();up=right.cross(axis)
    for r,a,b,c in [(.522,-.05,.045,brass),(.468,.042,.07,hem),(.415,.068,.079,scarlet)]:
        bar(org+axis*a,org+axis*b,r,c,n=20)
    def pt(x,y):return org+axis*.096+right*x+up*y
    for i in range(12):
        a=i*pi/6
        orb(*pt(.484*cos(a),.484*sin(a)),.031,.031,.031,glint,6)
    # Raised twin eagles with stepped feathers, gilt beaks and talons.
    def relief(path,c=ebony,depth=.029):
        a=len(verts); n=len(path)
        for h in [0,depth]:
            for x,y in path:verts.append(pt(x,y)+axis*h-piv)
        for i in range(n):
            j=(i+1)%n
            face([a+i,a+j,a+n+j,a+n+i],'311724')
        face([a+n+i for i in range(n)],c)
    relief([(-.082,.089),(0,.142),(.082,.089),(.053,-.13),(0,-.2),(-.053,-.13)])
    for s in [-1,1]:
        def wing(*points,c=ebony,h=.031):relief([(s*x,y) for x,y in points],c,h)
        wing((0,.083),(.051,.208),(.124,.238),(.087,.131),(.034,.036))
        wing((.051,.217),(.116,.267),(.181,.23),(.16,.173),(.056,.177))
        wing((.151,.225),(.216,.18),(.17,.155),(.139,.188),c=brass,h=.037)
        orb(*(pt(.116*s,.221)+axis*.035),.014,.014,.014,glint,6)
        wing((.042,.056),(.221,.134),(.323,.228),(.321,.075),(.13,-.015),(.044,-.044))
        for j in range(4):
            y=.103-j*.055
            wing((.119,y-.061),(.29,y+.017),(.361-.013*j,y+.065),(.329-.013*j,y-.014),(.13,y-.11))
        wing((0,-.119),(.062,-.152),(.107,-.288),(.02,-.256))
        line([pt(.049*s,-.1),pt(.156*s,-.17),pt(.22*s,-.169)],.023,ebony)
        wing((.183,-.148),(.26,-.152),(.233,-.21),(.194,-.208),c=brass,h=.032)
    part('Mantle',(0,-.153,2.714))
    for k in range(10):
        def cape(u,v):
            return ((u-.5)*(.723+.61*v),-.118-1.796*v,2.768-.732*v+.093*sin(u*16+v*4)-.152*v*abs(u-.5))
        for j in range(8):
            a=k*.1;b=a+.1;t=j*.125
            cloth(cape(a,t),cape(a,t+.125),cape(b,t+.125),cape(b,t),brass if j==7 else [wine,scarlet,'c41d2c'][k%3])
    part('Lance',(.389,.53,2.271))
    def ln(t):return (.389+.167*t,.53+t,2.271+.079*t)
    bar(ln(-1.439),ln(2.773),.059,'8f4425',.039)
    for t in [-1.43,.21,.35,1.81,2.236,2.661]:
        bar(ln(t),ln(t+.079),.091,brass,.074)
    bar(ln(2.684),ln(3.285),.125,edge,.006,5)
    for j in range(9):
        def silk(k,f):
            t=k/9
            x,y,z=ln(2.565)
            return (x+.097*sin(8*t)+t*.432,y-1.051*t,z+.074*sin(t*5.15)-(.365-.221*t)*f-.156*t)
        cloth(silk(j,0),silk(j,1),silk(j+1,1),silk(j+1,0),scarlet if j!=0 else brass)
for code,color,hair,hem in [('Ivory','e8dfce','b5947d','93132a'),('Bay','9b4e2e','261c23','ae1822'),('Onyx','414056','1f1827','ae1822')]:
    livery(code,color,hair,hem,code=='Ivory')

random.seed(82)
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

_,origin,points,polygons,paints=parts.pop()
for s,name in [(-1,'DoorWest'),(1,'DoorEast')]:
    start(name,(s*1.987,0,0))
    verts.extend(q-piv for q in points)
    for indices,c in zip(polygons,paints):
        if s*sum(points[j].x for j in indices)>0:face(indices,c)
start('Flint')
rings([(0,0,-.53,.001,.001),(0,0,-.12,.05,.05),(0,0,.5,.001,.001)],['ffab21','fff6bc'],5)
with (root/'Assets/Resources/Lancers.bytes').open('wb') as f:
    def put(fmt,*v):f.write(struct.pack('<'+fmt,*v))
    def vec(v):put('3f',v.x,v.z,v.y)
    put('i',len(parts))
    for name,p,v,faces,cs in parts:
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        col=0 if name.startswith('Ivory') else (1 if name.startswith('Bay') else (4 if name.startswith('Door') else (5 if name=='Flint' else 2)))
        ob.location=p+Vector((col*3,0,0))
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
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Cavalry.blend'))
