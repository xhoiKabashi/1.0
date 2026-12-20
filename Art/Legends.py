"""Run with blender -b -t 4 -P Art/Legends.py. Local forward is Blender Y.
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

# Krujë, a late-medieval fantasy interpretation. Dimensions in a 2.40 unit figure.
gilt='986535';light='deaf6d';shade='332433';carbon='22232b';steel='485265';silver='98a7ad';night='242b37'
blood='621221';silk='901e22';blue='123842';russet='5d3023'; hide='362125';fine='cb9461'
def band(x,y,z,w,d,h,c,n=12):
    rings([(x,y,z,w,d),(x,y,z+h,w,d)],c,n)
def patch(pts,c):
    i=len(verts);verts.extend([Vector(v)-piv for v in pts]); face(list(range(i,i+len(pts))),c)
def loop(x,y,z,w,d,r,c):
    line([(x+w*sin(j*pi/8),y+d*cos(j*pi/8),z) for j in range(17)],r,c)
def tip(a,b,w,c):bar(a,b,w,c,.002,7)
def portrait():
    # Continuous malar, nasal, orbital and temporal planes on one surface.
    # Sculpt in circumferential sections to keep the profile continuous.
    grid=len(verts)
    def bell(x,a,w):return math.exp(-((x-a)/w)**2)
    n=88
    for j in range(63):
        z=2.008+.303*j/62
        for i in range(n):
            a=i*2*pi/n
            x=(.146+.009*bell(z,2.133,.028)-.013*bell(z,2.017,.04))*sin(a)
            X=abs(x)
            y=.073+.161*cos(a)
            brow=bell(z,2.186+.115*X,.013)*bell(X,.064,.056)
            eyes=bell(z,2.166,.013)*bell(X,.061,.027)
            nose=bell(X,0,.021)*(.058*bell(z,2.112,.024)+.028*bell(z,2.148,.043))
            wing=bell(X,.024,.013)*bell(z,2.109,.013)
            cheek=bell(z,2.137,.026)*bell(X,.083,.039)
            fold=bell(X,.033+(2.12-z)*.68,.008)*bell(z,2.096,.029)
            y+=max(0,cos(a))*min(1,max(0,cos(a)*4))*(.017*brow-.016*eyes+nose+.023*wing+.022*cheek-.008*fold+.015*bell(z,2.076,.026))
            verts.append(Vector((x,y,z))-piv)
            if j:
                a=grid+(j-1)*n+i;b=grid+(j-1)*n+(i+1)%n
                light=.94+.11*cheek-.39*eyes-.22*fold+.04*brow-.19*bell(z,2.097,.006)*bell(X,.012,.03)
                c=''.join('%02x'%int(k*light) for k in (191,126,86))
                face([a,a+n,b+n,b],c)
    for s in [-1,1]:
        # Eyelid margins, visible iris and short brow hairs.
        bar((s*.03,.233,2.166),(s*.088,.217,2.169),.007,'45302b',.009)
        orb(s*.054,.23,2.166,.021,.009,.006,'ba9e81',10)
        orb(s*.055,.239,2.167,.007,.004,.007,'2a201f',9)
        orb(s*.052,.243,2.17,.0019,.002,.002,'f1e5db',6)
        for j in range(28):
            u=j/28
            y=.252-.048*u**1.7
            z=2.18+.02*u+random.uniform(-.005,.004)
            tip((s*(.014+.081*u),y,z),(s*(.041+.076*u),y-.014,z+.009),.006,random.choice(['35231f','543934','483029']))
        orb(s*.018,.261,2.101,.009,.008,.004,'432921',8)

def faceplate(hero,ally,chief,hood,sculpt=False):
    # Anatomical planes of forehead, cheek, jaw and brow
    skin='b27856' if hero else '956447'
    cheek='c38a65' if hero else 'b17a52'
    hair='332124' if not hero else '493535'
    if hero:portrait()
    else:rings([(0,.084,z,w,d) for z,w,d in [(2.009,.073,.079),(2.077,.124,.122),(2.175,.149,.15),(2.27,.145,.148),(2.381,.108,.112)]],[russet,skin,cheek,skin],14)
    rings([(0,y,z,w,d) for y,z,w,d in [(.139,1.81 if hero else 1.98,.019,.035),(.136,1.992,.128,.125),(.113,2.072,.159,.147),(.092,2.154,.161,.104)]],[hair,hair,hide],12)
    for s in [-1,1]:
        orb(s*.144,.081,2.154,.031,.027,.061,skin,8)
        bar((s*.13,.126,2.22),(s*.143,.137,2.07),.036,hair,.044)
        if not hero:
            # inset eyes under a heavy brow
            bar((s*.018,.232,2.172),(s*.108,.193,2.189),.019,'462b26',.014)
            bar((s*.028,.24,2.172),(s*.086,.214,2.176),.008,'ceae86',.004)
            orb(s*.05,.232,2.174,.009,.006,.01,carbon,6)
            bar((s*.016,.235,2.181),(s*.121,.18,2.21),.016,hair,.009)
            patch([(s*.107,.204,2.152),(s*.065,.218,2.125),(s*.133,.158,2.099),(s*.151,.14,2.156)],skin)
        if sculpt:continue
        bar((s*.01,.249,2.078),(s*.089,.228,2.046),.023,hair,.036)
        tip((s*.089,.228,2.046),(s*.134,.215,1.983),.035,hair)
        if hero:
            # Individual tapered locks flow around the jaw into the grey beard.
            for j in range(111):
                t=random.uniform(.02,1.38);a=random.uniform(0,6.283)
                q=Vector((s*.163*sin(t),.102+.177*cos(t),2.012+.074*sin(t)+.007*cos(a)))
                b=Vector((s*(.036+.096*sin(t)),.117+.155*cos(t),1.926+.063*sin(t)))
                p=Vector((s*.113*sin(t),.119+.158*cos(t),1.807+.124*sin(t)+random.uniform(-.031,.044)))
                c=random.choice(['493529','34261e','634a39','856c55','4a352a','281e1a','988472'])
                bar(q,b,.009,c,.007,4)
                tip(b,p,.007,c)
            for j in range(24):
                x=random.uniform(.008,.044)
                tip((s*x,.277,2.085+random.uniform(-.007,.007)),(s*.142,.225+random.uniform(-.012,.019),1.995+random.uniform(-.018,.035)),.006,random.choice(['483129','946f54','6d5344']))
            for j in range(32):
                q=random.uniform(-.1,.091)
                tip((s*.141,q,2.187),(s*random.uniform(.151,.194),q-.036,1.873+random.uniform(-.07,.091)),.022,random.choice(['35241e','514032','48332c']))
            for k in range(6):
                x=s*(.012+.022*k);base=2.046+.004*k
                y=.26-.046*(k/5)**2
                col=['4b3631','725346','3d2927','674e43','867062','5d4842'][k]
                tip((x,y,base),(x*.54,.263-.027*k,1.774+.032*k),.021,col)
            tip((s*.013,.274,2.088),(s*.129,.238,2.011),.021,'795743')
            bar((s*.102,-.014,2.19),(s*.182,-.074,1.887),.079,hair,.046)
    if not hero:rings([(0,y,z,w,d) for z,y,w,d in [(2.094,.235,.038,.024),(2.112,.254,.031,.037),(2.19,.226,.015,.018),(2.207,.223,.017,.009)]],[skin,cheek,skin],7)
    if hero:
        bar((-.049,.265,2.044),(.049,.265,2.044),.007,'241719')
        # Burnished iron cap, gilded etched circlet, herringbone seams
        rings([(0,.052,z,w,d) for z,w,d in [(2.206,.195,.222),(2.255,.19,.214),(2.326,.169,.19),(2.397,.098,.111),(2.416,.055,.062)]],[gilt,night,steel,carbon],24)
        for z in [2.21,2.254]:loop(0,.052,z,.193,.22,.009,light)
        for j in range(24):
            a=pi*j/12
            orb(.194*sin(a),.052+.222*cos(a),2.234,.009,.009,.011,light,6)
            if j%3==0:line([(.185*sin(a),.052+.216*cos(a),2.253),(.16*sin(a),.052+.19*cos(a),2.33),(.081*sin(a),.052+.095*cos(a),2.404)],.009,gilt)
        # Cast bronze goat head, hanging beard, ears and ribbed, recurved horns.
        crestBase=len(verts)
        band(0,.05,2.399,.098,.106,.029,gilt)
        rings([(0,y,z,w,d) for y,z,w,d in [(.067,2.418,.078,.076),(.095,2.503,.066,.081),(.124,2.579,.092,.102),(.112,2.629,.063,.061)]],[gilt,light,gilt],10)
        bar((0,.162,2.572),(0,.302,2.483),.079,gilt,.044)
        tip((0,.27,2.477),(0,.242,2.388),.029,light)
        for s in [-1,1]:
            tip((s*.059,.082,2.569),(s*.172,.011,2.599),.032,gilt)
            orb(s*.063,.195,2.565,.014,.011,.012,carbon,7)
            def horn(t):
                return (s*(.049+.201*t+.038*sin(pi*t)),.108-.401*t,2.591+.216*sin(pi*t*.98)+.017*t)
            for j in range(18):
                bar(horn(j/18),horn((j+1)/18),.044-.0023*j,light if j%3==0 else gilt,.042-.0023*j)
        for side in [-1,1]:
            orb(.039*side,.306,2.488,.009,.012,.011,'4b3521',7)
            line([(.068*side,.186,2.588),(.055*side,.255,2.534),(.035*side,.315,2.501)],.008,light)
        for i in range(crestBase,len(verts)):
            q=verts[i]+piv-Vector((0,.05,2.4))
            verts[i]=Vector((0,.05,2.4))+q*.79-piv
    elif hood:
        rings([(0,-.042,1.845,.276,.235),(0,-.108,2.175,.201,.194),(0,-.041,2.341,.177,.179),(0,.033,2.451,.04,.068)],['451523',blood,'721626'])
        for s in [-1,1]:
            line([(0,.272,2.25),(s*.144,.166,2.221),(s*.168,.122,2.054),(s*.214,.055,1.902)],.038,blood)
        band(0,.077,2.077,.157,.17,.08,hide)
    else:
        rings([(0,.044,z,w,w*1.1) for z,w in [(2.193,.201),(2.218,.207),(2.244,.176),(2.34,.148),(2.425,.052),(2.481,.013)]],[gilt if chief else silver,night,steel,night,gilt],16)
        for s in [-1,1]:
            bar((s*.169,.071,2.206),(s*.171,.063,1.954),.045,night,.066)
            line([(s*.15,.174,2.217),(s*.126,.198,2.121),(s*.143,.149,2.018)],.015,gilt if chief else steel)
        bar((0,.26,2.22),(0,.265,2.103),.018,gilt if chief else steel,.012)
        if not ally:
            bar((0,.042,2.397),(0,.042,2.54),.035,gilt)
            tip((0,.041,2.537),(0,-.293,2.378),.064,blue)
def soldier(role):
    archer=role in ['Bow','Veteran','Hood']
    hero=role=='Kastrioti'
    chief=role in ['Lord','Chief','Veteran'] or hero
    ally=role not in ['Chief','Guard']
    fabric=(blood if role!='Veteran' else '512335') if ally else blue
    hem=silk if ally else '286674'
    trim=light if hero else gilt if chief else '826044'
    plate='3c404d' if hero else ('484c54' if ally else '344856')
    start(role+'Body',(0,0,.94))
    # Fluted fauld, fitted cuirass and wrapped belt
    rings([(0,0,z,x,y) for z,x,y in [(.667,.34,.251),(.709,.344,.253),(1.053,.24,.171),(1.236,.227,.155),(1.55,.321,.196),(1.709,.386,.223),(1.839,.286,.162),(1.888,.172,.142)]],[trim,fabric,hide,plate,steel,plate,night],16)
    for j in range(12):
        a=j*pi/6
        def seg(b,t):return ((.288+.07*t)*sin(b),(.223+.069*t)*cos(b),1.092-.329*t+.046*cos(2*b)*t)
        cloth(seg(a,0),seg(a+.48,0),seg(a+.48,1),seg(a,1),plate if j%2==0 else night)
        line([seg(a,1),seg(a+.48,1)],.009,trim)
    for i in range(4):
        z=1.166+.079*i
        band(0,0,z,.257+i*.016,.192+i*.012,.063,plate,16)
        band(0,0,z,.26+i*.016,.192+i*.012,.012,trim if hero else steel,16)
    band(0,0,1.041,.279,.207,.11,russet,16)
    block(0,.216,1.094,.151,.044,.109,gilt)
    block(0,.246,1.092,.105,.018,.059,hide)
    band(0,0,1.858,.159,.149,.191,hide)
    for s in [-1,1]:
        line([(0,.235,1.398),(s*.227,.184,1.504),(s*.322,.102,1.703)],.017,trim)
        bar((s*.228,.132,1.781),(0,.23,1.568),.025,trim,.016)
        orb(s*.273,.146,1.762,.066,.038,.068,trim)
        orb(s*.273,.181,1.762,.038,.016,.039,night)
        # overlapping spaulders
        for j in range(3):
            x=s*(.344+.034*j);z=1.827-.078*j
            w=.178-.023*j
            rings([(x,0,z-.062,w,.205),(x,0,z-.039,w+.003,.214),(x,0,z+.035,w*.88,.182),(x,0,z+.098,w*.39,.106)],[trim,plate,steel],10)
        if hero:
            # Articulated golden shoulders, rivets and small embossed ribs
            for j in range(3):
                x=s*(.344+.034*j);z=1.827-.078*j
                for n in range(5):
                    a=(n-2)*.54
                    orb(x+(.178-.023*j)*sin(a),.205*cos(a),z-.025,.012,.012,.012,light,6)
            for j in range(13):
                x=s*(.099+.029*j);y=.112*cos(j*.21);z=1.893+.048*sin(j*.29)
                tip((x,y,z),(x+s*.047,y+.092,z-.17-random.random()*.083),.068,random.choice(['493832','756053','392f2b','685145']))
    orb(0,0,1.863,.279,.21,.078,fabric)
    if hero or not archer:
        def fold(u,t):
            return ((u-.5)*(.73+.55*t),-.16-t*(.58 if hero else .258)+.074*sin(u*33+t*2)*(.41+t)+.23*(u-.5)**2,1.833-t*(1.572 if hero else 1.032)+t*.142*abs(u-.5)+.051*t*sin(11*u))
        for j in range(22):
            for k in range(6):
                a=j/22;b=(j+1)/22;t=k*.18
                cloth(fold(a,t),fold(a,t+.18),fold(b,t+.18),fold(b,t),('77261e' if ally else '28383f') if k==5 or j in [0,21] else [fabric,hem,fabric][j%3])
        if not ally:
            for s in [-1,1]:
                line([(0,-.34,1.648),(s*.222,-.425,1.367),(0,-.494,1.051)],.019,light)
    if archer:
        bar((-.183,-.173,1.071),(.238,-.237,1.948),.124,russet)
        for j in range(4):
            bar((.214+j*.032,-.224,1.837),(.313+j*.034,-.26,2.146+.021*j),.013,fine)
    if hero:
        # Arms of Kastrioti worked onto the breastplate.
        for s in [-1,1]:
            line([(0,.251,1.57),(s*.083,.237,1.632),(s*.131,.227,1.605)],.016,gilt)
            for i in range(4):
                x=.055+i*.035
                tip((s*x,.238-.16*x,1.563+i*.024),(s*(x+.014),.231-.16*x,1.447+i*.022),.018,light)
            for j in range(5):
                x=s*(.06+j*.043)
                orb(x,.213-1.47*x*x,1.097,.012,.014,.014,gilt,6)
            for j in range(7):
                tip((s*(.155+.036*j),.158,1.912),(s*(.18+.039*j),.207,1.807+.034*sin(j)),.037,random.choice(['513d32','896d52','3c2a24']))
        orb(0,.237,1.523,.043,.022,.089,gilt,9)
        orb(0,.243,1.537,.035,.028,.055,'6b1620',8)
    if hero:
        # Gilt mail links, sallet straps, tooled leather and sewn edging.
        for i in range(5):
            for j in range(24):
                a=(j+.5*(i%2))*pi/12
                x=.265*sin(a);y=.192*cos(a)
                z=.757+.052*i
                bar((x,y,z),(x*.99,y*.99,z+.026),.012,'938269' if j%3 else '4c402f',.009,5)
        for s in [-1,1]:
            line([(s*.203,.202,1.805),(s*.136,.242,1.684),(s*.029,.248,1.584)],.022,russet)
            for j in range(8):
                t=j/8
                orb(s*(.204-.168*t),.226+.041*t,1.807-.221*t,.008,.008,.008,light,5)
            for j in range(56):
                q=random.uniform(.067,.461)
                tip((s*q,.156,1.878+random.uniform(-.011,.053)),(s*(q+.06),.194,1.758+random.uniform(-.097,.091)),.014,random.choice(['76523a','896e50','412e24','382720']))
    faceplate(hero,ally,chief,role=='Hood')

    for s in [-1,1]:
        x=.155*s
        start(role+('Heel' if s<0 else 'Toe'),(x,0,1.031))
        rings([(x+q*s,y,z,r,r*1.12) for q,y,z,r in [(.041,0,.082,.08),(.047,-.025,.195,.074),(.037,-.018,.362,.107),(.032,.054,.516,.094),(.028,.055,.576,.106),(0,0,.937,.14),(0,0,1.05,.126)]],[hide,plate,steel,hide,night,night],9)
        # A square heel, stitched sole and a tapered, articulated sabaton
        rings([(x+.042*s,y,z,w,d) for y,z,w,d in [(.086,.003,.104,.213),(.086,.033,.109,.218),(.093,.066,.108,.211),(.032,.116,.09,.133),(.008,.178,.081,.093)]],['211716','492d23',hide,'35211e'],14)
        for j in range(4):
            y=.099+j*.045
            bar((x+.042*s-.089,y,.109-j*.012),(x+.042*s+.089,y,.109-j*.012),.026,plate if j%2 else night,.021,7)
        for j in range(5):
            z=.203+j*.048
            band(x+.045*s,-.016,z,.094+j*.004,.105+j*.004,.01,hide,12)
        orb(x+.032*s,.124,.534,.102,.078,.113,plate,8)
        for z in [.176,.447,.609]:band(x+s*.036,.023,z,.109,.121,.023,trim,9)
        x=.39*s
        start(role+('Left' if s<0 else 'Right'),(x,0,1.713))
        bar((x,0,1.736),(s*.494,.109,1.314),.125,fabric,.098)
        bar((s*.494,.109,1.314),(x,.532,1.43),.103,plate,.071)
        rings([(s*.486,.11,z,w,w*1.15) for z,w in [(1.213,.07),(1.266,.114),(1.333,.126),(1.386,.108),(1.41,.093)]],[plate,night,steel,trim],12)
        for j in range(4):
            bar((s*.453,.066,1.567-j*.052),(s*.463,.074,1.539-j*.052),.126-.003*j,hide if j%2 else night,.119-.003*j,12)
        if hero:
            for j in range(8):
                y=.181+.028*j
                x0=s*(.52-.245*y)
                bar((x0+s*.076,y,1.295+.28*y),(x0+s*.098,y,1.312+.28*y),.009,gilt,.006,5)
        for y in [.196,.387,.459]:
            bar((s*(.52-.245*y),y,1.281+.28*y),(s*(.52-.245*y),y+.033,1.292+.28*y),.113-.043*y,trim)
        orb(x,.53,1.431,.077,.085,.103,hide)
        if hero:
            for j in range(4):
                bar((x-.063,.555,1.367+j*.039),(x+.044,.618,1.372+j*.039),.023,'754830',.019)
                bar((x+.044,.618,1.372+j*.039),(x+.079,.546,1.372+j*.039),.02,'613523',.018)
            bar((x+.062,.55,1.481),(x-.029,.591,1.476),.03,russet,.027)
        if s<0 and archer:
            for v in [-1,1]:
                a=(x,.557,1.43);b=(x+.045,.764,1.43+v*.556);c=(x+.105,.501,1.43+v*.902)
                line([a,b,c],.035,russet)
                bar(c,(x+.515,.151,1.43),.008,'c0b496')
                bar(c,Vector(c).lerp(Vector(b),.14),.038,gilt)
        elif s<0 and not hero:
            a=Vector((-.529,.509,1.329));n=Vector((-.734,.68,.061))
            for d,r,c in [(0,.51,gilt),(.042,.472,fabric),(.078,.365,plate),(.098,.19,gilt),(.139,.151,steel)]:
                bar(a+n*d,a+n*(d+.046),r,c,n=18)
            for j in range(12):
                b=j*pi/6
                orb(*(a+n*.091+Vector((.68,.734,0))*.424*sin(b)+Vector((0,0,.424*cos(b)))),.024,.024,.024,light,6)
        elif not archer and s>0:
            bar((x,.53,1.146),(x,.53,1.631),.046,russet)
            orb(x,.53,1.159,.069,.061,.076,gilt)
            for j in [-1,1]:
                bar((x,.53,1.602),(x+j*.229,.566,1.657),.045,light,.025)
            for j in range(10):
                def blade(t,u):
                    w=(.068 if t<.91 else 0)
                    return (x+w*u,.53+t*.366-.224*t*t*t+(.028 if u==0 else 0),1.624+t*(1.405 if hero else 1.16))
                for u in [-1,0]:
                    a=j/10;b=a+.1
                    cloth(blade(a,u),blade(a,u+1),blade(b,u+1),blade(b,u),silver if u else 'e6eef3')
                    line([blade(a,u),blade(b,u)],.009,light if u==0 and hero else 'c6d2df')
for r in ['Kastrioti','Guard','Chief','Bow','Veteran','Hood','Lord']:soldier(r)

# Hammered bronze standard and a stitched, wind-swept split pennon.
start('Standard')
bar((0,-.313,.91),(0,-.313,3.73),.031,'51372c',.023)
for i in range(4):
    band(0,-.313,3.39+.092*i,.044,.044,.048,gilt,9)
rings([(0,-.313,z,w,w) for z,w in [(3.725,.019),(3.778,.113),(3.851,.084),(4.059,.002)]],[gilt,light,gilt],6)
def sail(t,f,d=0):
    return (.029+1.451*t,-.313-.18*t+.108*sin(7.1*t+.64*f)+d,3.653-.169*t+.06*sin(6*t)-f*(.943-.131*t-.297*t**5*(1-abs(2*f-1))))
for i in range(28):
    a=i/28;b=(i+1)/28
    for k in range(12):
        t=k/12
        cloth(sail(a,t),sail(a,t+1/12),sail(b,t+1/12),sail(b,t),blue if k%3 else '154451')
    for k in [.045,.949]:line([sail(a,k),sail(b,k)],.012,gilt)
for sign in [-1,1]:
    for i in range(24):
        def mark(t,r):return sail(.376+r*cos(t),.5+r*1.58*sin(t),sign*.014)
        a=i*pi/12;b=(i+1)*pi/12
        cloth(mark(a,.142),mark(b,.142),mark(b,.161),mark(a,.161),light)
    for i in range(8):
        a=i*pi/4
        patch([mark(a,.221 if i%2==0 else .133),mark(a+.4,.051),mark(a-.4,.051)],light)
# Cut and split the foliage into layered sprays, leaving daylight between the boughs.
guide=[(344,2110),(300,1916),(286,1860),(318,1790),(390,1720),(495,1655),(620,1595),(718,1535),(774,1475),(783,1420),(754,1372),(692,1324),(633,1280),(592,1247),(570,1221),(570,1130)]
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

rnd=random.uniform
for i in range(3):
    start('Fir'+str(i))
    bar((0,0,-.12),(0,0,6.9),.168,'452d25',.025)
    for k in range(114):
        a=k*2.399;t=k/114;z=1+t*5.96;length=(1-t)**.66*rnd(1.15,2.15)+.06
        f=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
        o=Vector((0,0,z))
        def frond(u):return o+f*length*u+Vector((0,0,length*(.24*u*u-.55*u)+.38*t*u))
        bar(o,frond(.94),.046,'382928',.006,5)
        c=random.choice(['162f2a','244437','304a36','1e3d33','435d41'])
        for j in range(5):
            u=j/6;w=.156*(1.56-u)*length
            for s in [-1,1]:
                r=frond(u);p=frond(u+.33)+side*w*s
                tip(r,p-Vector((0,0,.18)),w*.54,c)
                tip(r+Vector((0,0,.052)),p+f*.095,w*.29,random.choice(['466140','3a553c','345142','587046']))
start('Masonry')
for s in [-1,1]:
    cx=.833
    # iron studs, carved tracery and a shallow projecting arch
    for j in range(32):
        def rim(a,r):return (cx+r*cos(a),-.64,2.491+r*sin(a))
        a=j*pi/32;b=(j+1)*pi/32
        for r,w,c in [(2.065,.046,'453738'),(2.476,.042,'6b5b4a'),(2.552,.045,'c2a677')]:
            if s==1:bar(rim(a,r),rim(b,r),w,c)
        if s==1:orb(*rim((a+b)/2,2.277),.036,.036,.036,'96713d',6)
    for i in range(3):
        x=cx+s*(2.09+i*.216)
        bar((x,-.628,.196),(x,-.628,2.48),.045,'aa9370',.058)
    for k in range(7):
        x=cx+s*(4.03+k*1.6)
        if k in [0,1,2]:continue
        block(x,-.28,3.345,.187,.22,2.637,'706150')
        block(x,-.315,3.661,.244,.25,.106,'99805a')
        bar((x,-.115,2.17),(x,-.522,4.48),.11,'594e42')
    for j in range(26):
        x=cx+s*(4.02+rnd(0,.68) if j<13 else 6.22+rnd(0,.595))
        y=-2.12;h=rnd(.182,2.92)
        for f in range(int(h*6)):
            x+=rnd(-.093,.093)
            tip((x,y,4.923-f*.157),(x+rnd(-.167,.166),y-.063,4.67-f*.157),rnd(.054,.127),random.choice(['3d4624','48502a','292f21','656532']))
for group in range(6):
    start('Underbrush'+str(group))
    for j in range(115):
        x=rnd(-16,16);y=rnd(-43,-3.84)
        if dist(x,y)<4.22:continue
        z=ground(x,y)
        h=rnd(.15,.492)
        for f in range(10):
            a=2.4*f;r=h*rnd(.62,1.355)
            o=Vector((x,y,z));v=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
            p=o+r*v+Vector((0,0,h*rnd(.31,1.24)))
            mid=(o+p)*.5+Vector((0,0,.121))
            for s in [-1,1]:
                patch([o,mid+u*s*.065,p,mid],random.choice(['75804b','9b9053','748332','64713c','5f7137','898237']))

# Coppiced oak, angled branches, lighter terminal sprays. Each cluster is a
# separate set of folded leaves, with a sunlit crown and shaded base.
for treeID in range(2):
    start('OakTree'+str(treeID))
    bar((0,0,-.52),(.17,0,1.68),.173,'382b27',.098,9)
    for i in range(15):
        a=i*2.4
        f=Vector((sin(a),cos(a),0));z=Vector((0,0,1));side=f.cross(z)
        trunk=Vector((.09,0,rnd(.65,1.49)))
        hip=trunk+f*rnd(.25,1.13)+z*rnd(.42,.89)
        crown=hip+z*rnd(.4,1.59)+f*rnd(.12,.74)
        bar(trunk,hip,.075,'493329',.052,6)
        bar(hip,crown,.053,'362421',.018,6)
        for j in range(10):
            o=hip.lerp(crown,rnd(.41,1))
            b=o+side*rnd(-.75,.75)+z*rnd(-.19,.62)+f*rnd(-.31,.73)
            bar(o,b,.018,'382620',.003,5)
            for k in range(39):
                w=rnd(.04,.127);u=rnd(0,6.28)
                l=Vector((cos(u),sin(u),rnd(-.69,.47)))
                q=b+Vector((rnd(-.379,.379),rnd(-.39,.39),rnd(-.28,.26)))
                d=l.cross(z)*w*.53
                h=q+l*w+z*w*.34
                c=random.choice(['687638','364a27','59652c','394d29','7d802b'] if q.z>2.62 else ['2f4028','3a4b23','283b22','4f5d2e'])
                patch([q,h+d,q+2*l*w,h],c);patch([q,h,q+2*l*w,h-d],c)

# Qeni i Sharrit — a huge, dark, brindled mountain dog. He is a dog: broad
# shepherd skull, hanging ears, deep chest, a long tail and a studded leather
# collar with a broken chain. Menace comes from scale, scars, bared teeth and
# posture, not horns or armour. Local +Y is forward.
q_fur=random.Random(1907)
q_black='141214'; q_dark='292421'; q_umber='3a322c'; q_brindle='4d4037'; q_tan='9c7751'; q_rust='7e5a39'
q_ash='b3a089'; q_pale='cdbb9f'; q_scar='6e4740'; q_gum='6a1b20'; q_tongue='a23239'
q_nose='120d0f'; q_tooth='e8dbb7'; q_eye='a9651f'; q_glint='ffe1a1'; q_leather='4a2c1c'; q_leatherDark='2f1c14'
q_brass='b68644'; q_chain='778087'; q_blood='5a1218'

def q_tuft(a,b,r,c):
    tip(a,b,r,c)

start('QeniTorso',(0,0,1.06))
haunch([(-.82,1.02,.15,.19),(-.64,1.06,.28,.30),(-.30,1.04,.32,.31),(.02,1.09,.35,.36),
        (.36,1.19,.43,.44),(.60,1.28,.34,.38),(.76,1.36,.27,.31)],
       [q_dark,q_umber,q_dark,q_umber,q_dark,q_umber],16)
# Deep chest with the lighter bib of a mountain dog.
orb(0,.60,1.08,.29,.10,.32,q_ash,12)
orb(0,.57,1.04,.22,.08,.22,q_pale,11)
orb(0,.44,1.32,.30,.26,.23,q_umber,12)
# A soft throat ruff: short, overlapping locks, not spikes.
for i in range(14):
    u=(i+.5)/14
    x=(u*2-1)*.27
    z=1.31-.10*q_fur.uniform(0,1)
    q_tuft((x*.82,.60,z),(x*1.08,.72,z-.12-q_fur.uniform(0,.07)),.062,
           q_pale if i%4==0 else q_ash if i%2 else q_umber)
# Heavy studded leather collar, brass buckle and a shortened broken chain.
def q_collar(a):
    return Vector((.36*sin(a),.745+.085*cos(a),1.385+.16*cos(a)))
for i in range(24):
    a=i*pi/12;b=(i+1)*pi/12
    bar(q_collar(a),q_collar(b),.052,q_leather,.040,7)
    if i%3==0:
        p=q_collar(a)
        orb(p.x,p.y+.015,p.z,.030,.018,.030,q_brass,7)
for i in range(6):
    a=i*pi/3+pi/6
    p=q_collar(a)
    orb(p.x,p.y+.01,p.z,.036,.022,.036,q_leatherDark,7)
box=q_collar(pi*.5)
block(box.x,box.y+.055,box.z,.105,.035,.12,q_brass)
block(box.x,box.y+.075,box.z,.052,.018,.066,q_leatherDark)
link=[(-.24,.78,1.30),(-.285,.84,1.18),(-.27,.86,1.05),(-.31,.83,.93),(-.29,.78,.84)]
for a,b in zip(link,link[1:]):
    bar(a,b,.028,q_chain,.023,7)
for p in link[1:]:
    orb(p[0],p[1],p[2],.044,.03,.044,q_chain,7)

# Head: broad shepherd skull, long muzzle, brown eyes, tan brows and hanging ears.
start('QeniHead',(0,.84,1.50))
haunch([(.82,1.565,.19,.185),(1.00,1.625,.26,.23),(1.18,1.61,.24,.20),
        (1.33,1.55,.195,.165),(1.49,1.505,.158,.13),(1.64,1.475,.128,.095)],
       [q_dark,q_umber,q_dark,q_brindle,q_umber],14)
orb(0,1.06,1.63,.265,.245,.205,q_umber,14)
orb(0,1.69,1.485,.100,.055,.072,q_nose,10)
for s in [-1,1]:
    orb(s*.060,1.731,1.497,.030,.012,.022,q_black,7)
    # Tan cheek and brow marks sit over the dark mask.
    orb(s*.160,1.345,1.475,.050,.085,.055,q_tan,9)
    orb(s*.140,1.300,1.738,.060,.070,.022,q_tan,8)
    # Deep-set brown eyes under a level, serious brow.
    orb(s*.135,1.30,1.675,.050,.028,.032,q_eye,9)
    orb(s*.132,1.324,1.675,.016,.011,.026,q_black,8)
    orb(s*.127,1.335,1.685,.008,.006,.007,q_glint,6)
    bar((s*.035,1.30,1.722),(s*.235,1.245,1.752),.040,q_dark,.032,7)
    # Tan muzzle sides, black lips, modest fangs and a row of small teeth.
    orb(s*.128,1.46,1.48,.060,.115,.055,q_tan,9)
    bar((s*.02,1.60,1.435),(s*.155,1.47,1.455),.030,q_black,.020,6)
    q_tuft((s*.103,1.555,1.44),(s*.112,1.615,1.325),.034,q_tooth)
    for j in range(4):
        x=s*(.025+j*.022)
        q_tuft((x,1.665-j*.008,1.415),(x,1.678-j*.008,1.35+.008*j),.017,q_tooth)
    # Upright shepherd ears, the right one torn shorter in a fight.
    q_tuft((s*.17,1.00,1.77),(s*.215,.95,2.00-(.08 if s>0 else 0)),.105,q_dark)
    q_tuft((s*.19,1.05,1.80),(s*.21,1.01,1.945-(.06 if s>0 else 0)),.048,q_umber)
    if s<0:
        q_tuft((s*.225,.95,1.99),(s*.31,.91,1.91),.045,q_dark)
# Muzzle folds, a healed scar over the right eye and blood from the last meal.
for i in range(3):
    bar((-.13+i*.014,1.45+i*.045,1.585-i*.004),(.13-i*.014,1.45+i*.045,1.585-i*.004),.015,q_black,.012,6)
bar((.185,1.36,1.79),(.150,1.42,1.62),.008,q_scar)
bar((.200,1.32,1.75),(.180,1.36,1.66),.006,q_scar)
for i in range(6):
    orb(.085+q_fur.uniform(0,.085),1.52+q_fur.uniform(0,.10),1.46+q_fur.uniform(0,.06),
        q_fur.uniform(.016,.032),q_fur.uniform(.016,.032),q_fur.uniform(.016,.032),q_blood,6)

# Lower jaw: tan chin, tongue, modest lower fangs.
start('QeniJaw',(0,1.10,1.40))
haunch([(1.08,1.385,.155,.11),(1.26,1.375,.17,.105),(1.44,1.37,.14,.09),(1.60,1.365,.108,.068)],
       [q_tan,q_dark,q_umber],12)
bar((0,1.26,1.402),(0,1.585,1.39),.052,q_tongue,.026,7)
orb(0,1.30,1.30,.14,.20,.055,q_ash,9)
bar((-.115,1.56,1.388),(.115,1.56,1.388),.032,q_gum,.019,6)
for s in [-1,1]:
    q_tuft((s*.098,1.535,1.385),(s*.104,1.58,1.49),.030,q_tooth)
    for j in range(4):
        x=s*(.024+j*.022)
        q_tuft((x,1.63-j*.008,1.392),(x,1.645-j*.008,1.44),.015,q_tooth)
    for j in range(3):
        q_tuft((s*(.135-j*.012),1.24+j*.08,1.30),(s*(.165-j*.018),1.17+j*.09,1.18),.04,q_tan if j==0 else q_dark)

# Forelegs and hind legs: solid, muscular, tan lower legs and broad dark paws.
for s in (-1,1):
    side='L' if s<0 else 'R'
    start('QeniFore'+side+'Upper',(s*.31,.36,1.13))
    orb(s*.315,.34,1.05,.19,.235,.27,q_umber,12)
    bar((s*.325,.37,1.10),(s*.345,.41,.60),.150,q_dark,.120,10)
    q_tuft((s*.36,.28,1.04),(s*.405,.22,.78),.055,q_umber)
    start('QeniFore'+side+'Lower',(s*.345,.41,.60))
    orb(s*.36,.39,.59,.12,.13,.13,q_umber,9)
    bar((s*.36,.405,.60),(s*.36,.44,.18),.105,q_umber,.085,9)
    bar((s*.36,.42,.38),(s*.36,.44,.20),.100,q_tan,.086,9)
    orb(s*.36,.49,.13,.10,.125,.12,q_tan,9)
    orb(s*.36,.545,.078,.138,.185,.072,q_black,10)
    for j in (-1,0,1):
        q_tuft((s*.36+j*.075,.66,.085),(s*.36+j*.085,.74,.024),.036,q_ash)
    for j in (-1,0,1):
        orb(s*.36+j*.062,.48,.055,.038,.045,.035,q_black,6)
    start('QeniHind'+side+'Upper',(s*.29,-.52,1.10))
    orb(s*.305,-.50,.99,.205,.265,.32,q_umber,12)
    bar((s*.315,-.53,1.02),(s*.335,-.70,.60),.170,q_dark,.115,10)
    q_tuft((s*.37,-.44,1.17),(s*.42,-.33,1.04),.06,q_umber)
    start('QeniHind'+side+'Lower',(s*.335,-.70,.60))
    orb(s*.345,-.735,.56,.105,.12,.11,q_umber,9)
    bar((s*.34,-.70,.59),(s*.34,-.47,.17),.10,q_umber,.08,9)
    bar((s*.34,-.62,.44),(s*.34,-.50,.22),.095,q_tan,.08,9)
    orb(s*.34,-.50,.13,.098,.12,.11,q_tan,9)
    orb(s*.34,-.44,.078,.135,.18,.072,q_black,10)
    for j in (-1,0,1):
        q_tuft((s*.34+j*.073,-.315,.082),(s*.34+j*.082,-.235,.02),.036,q_ash)
    q_tuft((s*.36,-.79,.51),(s*.39,-.88,.36),.055,q_umber)

# Tail: thick, slightly bushy, carried low, with two soft locks instead of spikes.
start('QeniTail0',(0,-.82,1.09))
bar((0,-.82,1.09),(0,-1.16,1.02),.110,q_dark,.092,10)
start('QeniTail1',(0,-1.16,1.02))
bar((0,-1.16,1.02),(0,-1.51,.93),.095,q_dark,.055,9)
orb(0,-1.46,.94,.075,.08,.10,q_dark,9)
orb(0,-1.36,1.0,.085,.12,.085,q_umber,9)
exec((root/'Art/Eagle.py').read_text(encoding='utf-8'))
exec((root/'Art/Marksmen.py').read_text(encoding='utf-8'))
assert all(len(mesh[2])<65536 for mesh in parts)
with (root/'Assets/Resources/Legends.bytes').open('wb') as f:
    def put(fmt,*v):f.write(struct.pack('<'+fmt,*v))
    def vec(v):put('3f',v.x,v.z,v.y)
    put('i',len(parts))
    for name,p,v,faces,cs in parts:
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        col=next((i for i,key in enumerate(['Kastrioti','Guard','Chief','Bow','Veteran','Hood','Lord','Fir0','Fir1','Fir2','Isa','Adem']) if name.startswith(key)),12)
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
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Legends.blend'))

