"""Kastrioti's articulated armor. Executed by Legends.py with its mesh builder."""
random.seed(641)
parts[:]=[p for p in parts if not p[0].startswith('Kastrioti')]
brass='906630'; wire='c19b57'; glint='dfc888'; ink='171820'; shadow='1e2430'
plate='525351'; bright='83827d'; wine='4b151b'; crimson='661b1c'
def joint(key,x=0,y=0,z=0):start('Kastrioti'+key,(x,y,z))
def form(levels,colors,n=28):
    rings([(0,0,z,w,d) for z,w,d in levels],colors,n)
def bead(p,r,c):orb(*p,r,r,r,c,7)
def ellipse(z,w,d,r,c):
    line([(w*sin(k*pi/20),d*cos(k*pi/20),z) for k in range(41)],r,c)
exec((root/'Art/Portrait.py').read_text(encoding='utf-8'))
joint('Belt',0,0,1.058)
form([(.721,.321,.241),(.752,.331,.246),(1.059,.26,.176),(1.15,.252,.183)],[brass,wine,hide])
for j in range(16):
    a=j*pi/8
    def skirt(u,v):return ((.271+v*.106)*sin(u),(.2+.079*v)*cos(u),1.084-v*(.296+.043*sin(2*u)**2))
    for k in range(4):
        t=k/4
        cloth(skirt(a,t),skirt(a+.379,t),skirt(a+.379,t+.25),skirt(a,t+.25),[shadow,plate,shadow,plate][k])
        line([skirt(a,t+.25),skirt(a+.379,t+.25)],.005,wire if k==3 else bright)
    bead(skirt(a+.185,.86),.009,brass)
for j in range(3):ellipse(1.042+j*.044,.281,.212,.024,russet)
for j in range(22):
    a=j*pi/11;bead((.298*sin(a),.228*cos(a),1.085),.013,wire)
orb(0,.227,1.084,.105,.031,.077,brass)
orb(0,.255,1.084,.083,.023,.055,ink)
rose((0,.27,1.084),(0,1,0),.061)
# A folded train sampled by a constrained cloth grid in Unity.
joint('Cloak',0,-.148,1.835)
def drape(u,v):
    x=u-.5
    return (x*(.895+.73*v),-.148-.544*v+.087*sin(37*u-4*v+sin(9*u+4*v))*(.57+v)+.27*x*x,1.835-v*(1.572-.433*x*x+.056*sin(18*u)+.021*sin(72*u)))
for j in range(56):
    u=j/56;du=1/56
    for k in range(26):
        v=k/26;dv=1/26
        col=shadeHex('89111a',.6+.22*cos(37*u-4*v+sin(9*u+4*v))+.085*sin(68*u+v*7)+.096*v)
        cloth(drape(u,v),drape(u,v+dv),drape(u+du,v+dv),drape(u+du,v),col)
# Paired upper and lower bones. Bind axis points down.
for s,key in [(-1,'L'),(1,'R')]:
    def limb(id,x,z,y=0):joint(key+id,s*x,y,z)
    limb('Pauldron',.37,1.745)
    for j in range(3):
        x=s*(.354+j*.041);z=1.806-j*.069
        w=.195-j*.023;d=.221-j*.009
        rings([(x,0,z+h,w*r,d*r) for h,r in [(-.052,1),(-.034,1.013),(.024,.947),(.084,.743),(.111,.452),(.123,.061)]],[hide,plate,plate,'686763',plate],32)
        for i in range(12):
            a=i*pi/6;bead((x+w*sin(a),d*cos(a),z-.017),.006,brass)
    limb('Arm',.39,1.72)
    rings([(s*.39,0,z,r,r) for z,r in [(1.251,.091),(1.311,.101),(1.422,.125),(1.516,.114),(1.65,.134),(1.735,.114)]],[hide,crimson,wine,crimson,shadow],20)
    for j in range(5):
        a=1.327+j*.043
        band(s*.39,0,a,.122,.119,.017,russet if j%2 else hide,18)
    limb('Bracer',.39,1.294)
    rings([(s*.39,0,z,r,r*.94) for z,r in [(.859,.062),(.9,.071),(.939,.084),(1.141,.112),(1.226,.119),(1.27,.094),(1.313,.098)]],[hide,brass,plate,shadow,brass,hide],24)
    orb(s*.39,0,1.294,.108,.109,.104,plate,14)
    for i in range(10):
        a=i*pi/5
        line([(s*.39+.082*cos(a),.078*sin(a),.939),(s*.39+.115*cos(a+.24),.107*sin(a+.24),1.161),(s*.39+.116*cos(a),.115*sin(a),1.208)],.007,wire if i%2==0 else bright)
    limb('Hand',.39,.862)
    orb(s*.39,.019,.838,.086,.106,.093,hide,16)
    for j in range(4):
        z=.783+j*.037
        bar((s*.452,.038,z),(s*.399,.128,z),.022,russet,.023)
        bar((s*.399,.128,z),(s*.337,.096,z),.023,'563320',.016)
        bead((s*.4,.126,z),.022,plate)
    bar((s*.332,.041,.89),(s*.38,.114,.848),.032,russet,.026)
    limb('Thigh',.172,1.029)
    rings([(s*.172,0,z,r,r*1.08) for z,r in [(.49,.084),(.583,.103),(.797,.151),(.971,.138),(1.069,.119)]],[hide,night,shadow,night],20)
    for j in range(3):
        z=.583+j*.072
        rings([(s*.172,0,z+d,w,w*1.08) for d,w in [(.038,.128+j*.009),(.056,.133+j*.009),(.128,.137+j*.009)]],[bright,plate],20)
    for z in [.605,.662]:band(s*.172,0,z,.133,.136,.024,russet,16)
    limb('Greave',.172,.551)
    rings([(s*.172,0,z,w,d) for z,w,d in [(.082,.071,.074),(.147,.077,.082),(.207,.074,.086),(.33,.11,.121),(.427,.115,.116),(.51,.094,.096),(.557,.087,.091)]],[hide,brass,plate,steel,plate,shadow],22)
    orb(s*.172,.051,.538,.115,.111,.113,plate,16)
    line([(s*.172,.083,.193),(s*.172,.129,.394),(s*.172,.163,.537)],.009,wire)
    for z in [.222,.448]:band(s*.172,0,z,.107 if z>.3 else .092,.13 if z>.3 else .105,.018,hide,19)
    for i in range(6):
        a=i*pi/3
        bead((s*.172+.087*sin(a),.124,.538+.085*cos(a)),.011,brass)
    orb(s*.172,.154,.538,.057,.017,.073,bright,12)
    orb(s*.172,.165,.538,.035,.015,.056,shadow,12)
    bead((s*.172,.18,.538),.019,wire)
    limb('Boot',.172,.109)
    rings([(s*.172,y,z,w,d) for z,y,w,d in [(0,.084,.1,.207),(.028,.084,.105,.214),(.073,.086,.102,.211),(.139,.016,.083,.135),(.176,0,.079,.102)]],[ink,hide,russet,hide],20)
    # Instep laces and stitched welt.
    for j in range(4):
        y=.098+j*.041;h=.162-j*.017
        for d in [-1,1]:
            line([(s*.172-d*.063,y,h-.018),(s*.172,y+.017,h),(s*.172+d*.063,y+.034,h-.029)],.0065,'37261b')
            bead((s*.172+d*.062,y,h-.018),.008,brass)
    loop(s*.172,.084,.029,.104,.212,.005,'8c6141')

# Shallow curved blade with two ground bevels, gilded fuller and split quillons.
joint('Sabre',.39,.071,.862)
def edgePoint(t,u):
    return (.39+u*(.059-.016*t)*(1-max(0,(t-.861)/.139))-.221*t**3,.071+.022*(1-abs(u)),1.059+1.495*t)
bar((.39,.071,.563),(.39,.071,1.073),.038,hide)
for j in range(16):band(.39,.071,.59+.028*j,.042,.041,.009,brass if j in [0,1,14,15] else russet,14)
orb(.39,.071,.551,.058,.062,.086,brass,16)
for s in [-1,1]:
    line([(.39,.071,1.027),(.39+s*.117,.071,1.071),(.39+s*.213,.071,1.032),(.39+s*.244,.071,.977)],.019,brass)
    bead((.39+s*.244,.071,.977),.034,brass)
    for j in range(32):
        a=j/32;b=(j+1)/32
        cloth(edgePoint(a,0),edgePoint(a,s),edgePoint(b,s),edgePoint(b,0),'f3faff' if s>0 else '8298b3')
        line([edgePoint(a,s),edgePoint(b,s)],.004,'fff9df')
        if j<27:line([edgePoint(a,.23*s),edgePoint(b,.23*s)],.004,gilt)
orb(.39,.071,1.056,.086,.049,.089,brass,14)
orb(.39,.113,1.056,.038,.021,.042,'392517',13)

# Round shield for the left arm. The red field and black double-headed eagle
# follow the same banner and horse-shield heraldry already used in the game.
# The pivot is the shield's centre; EagleRig places it on the forearm each frame.
joint('Shield')
def buildShield():
    R,F=.44,.352
    def fieldY(r):return .052-.018*(r/F)**2
    def panel(points,color):
        i=len(verts);verts.extend(points);face(list(range(i,i+len(points))),color)
    field=['b61d24','b31b22','ad1a21','a5181f','9b161d','8f141b']
    radii=[0,.07,.14,.21,.27,.315,F]
    n=48
    for band in range(len(radii)-1):
        r0,r1=radii[band],radii[band+1]
        for k in range(n):
            a0=2*pi*k/n;a1=2*pi*(k+1)/n
            if r0==0:
                q=[(0,0),(r1*cos(a1),r1*sin(a1)),(r1*cos(a0),r1*sin(a0))]
            else:
                q=[(r0*cos(a0),r0*sin(a0)),(r0*cos(a1),r0*sin(a1)),
                   (r1*cos(a1),r1*sin(a1)),(r1*cos(a0),r1*sin(a0))]
            panel([Vector((x,fieldY(sqrt(x*x+z*z)),z)) for x,z in q],field[band])
    def rim(r0,y0,r1,y1,color):
        for k in range(n):
            a0=2*pi*k/n;a1=2*pi*(k+1)/n
            p0=Vector((r0*cos(a0),y0,r0*sin(a0)));p1=Vector((r0*cos(a1),y0,r0*sin(a1)))
            p2=Vector((r1*cos(a1),y1,r1*sin(a1)));p3=Vector((r1*cos(a0),y1,r1*sin(a0)))
            panel([p0,p1,p2,p3],color)
    # Gilded bevel, outer wall and dark backing.
    rim(F,fieldY(F),.372,.047,'765627')
    rim(.372,.047,.402,.056,'c89943')
    rim(.402,.056,.425,.056,'ddb96f')
    rim(.425,.056,R,.041,'b18a48')
    for k in range(n):
        a0=2*pi*k/n;a1=2*pi*(k+1)/n
        top0=Vector((R*cos(a0),.041,R*sin(a0)));top1=Vector((R*cos(a1),.041,R*sin(a1)))
        bot1=Vector((R*cos(a1),-.034,R*sin(a1)));bot0=Vector((R*cos(a0),-.034,R*sin(a0)))
        panel([top0,top1,bot1,bot0],'3a2a21')
        c=Vector((0,-.034,0))
        panel([c,bot0,bot1],'2b1b18')
    # Gold-studded rim.
    for k in range(16):
        a=2*pi*k/16+.11
        orb(.413*cos(a),.057,.413*sin(a),.0125,.0125,.0125,'f0d59a',8)
    # Leather arm loops and grip on the unseen back.
    bar((-.2,-.048,.1),(.2,-.048,.1),.024,'4a2b1f',n=8)
    bar((-.2,-.048,-.1),(.2,-.048,-.1),.024,'4a2b1f',n=8)
    bar((0,-.055,-.17),(0,-.055,.17),.025,'3b221a',n=8)
    # The horse shields' double-headed eagle, scaled up for the hero.
    E=R/.522
    def pt(x,y):
        xx=x*E;zz=y*E
        return Vector((xx,fieldY(sqrt(xx*xx+zz*zz))+.004,zz))
    def relief(path,c='211723',depth=.029*E):
        a=len(verts);m=len(path)
        for h in [0,depth]:
            for x,y in path:verts.append(pt(x,y)+Vector((0,h,0)))
        for i in range(m):
            j=(i+1)%m
            face([a+i,a+j,a+m+j,a+m+i],'311724')
        face([a+m+i for i in range(m)],c)
    relief([(-.082,.089),(0,.142),(.082,.089),(.053,-.13),(0,-.2),(-.053,-.13)])
    for s in [-1,1]:
        def wing(*points,c='211723',h=.031*E):relief([(s*x,y) for x,y in points],c,h)
        wing((0,.083),(.051,.208),(.124,.238),(.087,.131),(.034,.036))
        wing((.051,.217),(.116,.267),(.181,.23),(.16,.173),(.056,.177))
        wing((.151,.225),(.216,.18),(.17,.155),(.139,.188),c='d7ad5b',h=.037*E)
        q=pt(.116*s,.221)+Vector((0,.035*E,0))
        orb(q.x,q.y,q.z,.014*E,.014*E,.014*E,'f7e4b2',6)
        wing((.042,.056),(.221,.134),(.323,.228),(.321,.075),(.13,-.015),(.044,-.044))
        for j in range(4):
            y=.103-j*.055
            wing((.119,y-.061),(.29,y+.017),(.361-.013*j,y+.065),(.329-.013*j,y-.014),(.13,y-.11))
        wing((0,-.119),(.062,-.152),(.107,-.288),(.02,-.256))
        line([pt(.049*s,-.1),pt(.156*s,-.17),pt(.22*s,-.169)],.023*E,'211723')
        wing((.183,-.148),(.26,-.152),(.233,-.21),(.194,-.208),c='d7ad5b',h=.032*E)
buildShield()
