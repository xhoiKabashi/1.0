"""The rank and file, run by Art/Legends.py with its helpers in scope.

Proportions follow the heroes: seven and a half heads tall, natural shoulders, cloth that hangs
in folds. Colours are final; ArtDirection.Company() leaves them alone. The joints must stay where
Valley.Actor turns them: hips (.155, 0, 1.031), shoulders (.39, 0, 1.713), hands (.39, .53, 1.43).
The attackers are mostly seen from behind, so each kind has a back of its own."""
SK='b98058';SKd='9c6846';HAIR='2b1f1b';GREY='8f8779'
STEEL='8d99a3';STEELl='b9c4cb';STEELd='56616c';MAIL='5f6770';BRASS='c39a52';BRASSl='e2c27f'
HIDE='6b4429';HIDEd='3e2a1f';WOOD='6e4a2e';LINEN='cfc3a8';LINENd='a99c82';FUR='6d5640';FURl='97805f'

def tube(levels,c,n=18,folds=0,depth=0,turn=0,caps=True):
    """Oval rings (x,y,z,rx,ry) with shared points, so the surface shades smoothly. Folds grow
    towards the first ring; c may be a colour, one per band, or a function of band and side."""
    i=len(verts);last=len(levels)-1
    for h,(x,y,z,rx,ry) in enumerate(levels):
        for k in range(n):
            a=k*2*pi/n
            q=1+depth*(1-h/last)**1.2*(cos(folds*a+turn)+.35*cos((folds*2+1)*a+turn*3)) if folds else 1
            verts.append(Vector((x+rx*q*sin(a),y+ry*q*cos(a),z))-piv)
    for h in range(last):
        for k in range(n):
            a=i+h*n+k;b=i+h*n+(k+1)%n
            col=c(h,k) if callable(c) else c[min(h,len(c)-1)] if isinstance(c,list) else c
            face([a,a+n,b+n,b] if levels[h+1][2]>=levels[h][2] else [a,b,b+n,a+n],col)
    if caps:
        up=levels[-1][2]>=levels[0][2]
        lo=list(range(i,i+n));hi=[last*n+k for k in lo]
        col=lambda h:c(h,0) if callable(c) else c[min(h,len(c)-1)] if isinstance(c,list) else c
        face(lo if up else lo[::-1],col(0));face(hi[::-1] if up else hi,col(last-1))
def limb(points,c,n=12):
    """A bent sleeve or leg through (point, radius) with shared rings."""
    i=len(verts);p=[Vector(q) for q,_ in points];last=len(p)-1;side=None
    for h in range(last+1):
        d=(p[min(h+1,last)]-p[max(h-1,0)]).normalized()
        u=(side-d*side.dot(d)).normalized() if side else d.orthogonal().normalized()
        side=u;v=d.cross(u);r=points[h][1]
        for k in range(n):
            a=k*2*pi/n;verts.append(p[h]+(u*cos(a)+v*sin(a))*r-piv)
    for h in range(last):
        for k in range(n):
            a=i+h*n+k;b=i+h*n+(k+1)%n
            face([a,b,b+n,a+n],c[min(h,len(c)-1)] if isinstance(c,list) else c)
    face(list(range(i+n-1,i-1,-1)),c[0] if isinstance(c,list) else c)
    face(list(range(i+last*n,i+last*n+n)),c[-1] if isinstance(c,list) else c)
def drape(f,nu,nv,c):
    """A cloth sheet f(u,v) with shared points; u runs left to right seen from outside, v down."""
    i=len(verts)
    for a in range(nu+1):
        for b in range(nv+1):verts.append(Vector(f(a/nu,b/nv))-piv)
    for a in range(nu):
        for b in range(nv):
            p=i+a*(nv+1)+b
            face([p,p+1,p+nv+2,p+nv+1],c(a/nu,(b+.5)/nv) if callable(c) else c)
def ball(x,y,z,r,c,ry=None,rz=None,n=12):
    ry=ry or r;rz=rz or r
    tube([(x,y,z+rz*sin(a),max(.002,r*cos(a)),max(.002,ry*cos(a))) for a in (-1.5,-1.05,-.6,-.15,.3,.75,1.15,1.5)],c,n)

def head(beard,skin=SK):
    tube([(0,.02,1.84,.082,.085),(0,.025,1.98,.075,.08)],skin,14)
    tube([(0,.082,1.985,.045,.05),(0,.062,2.012,.082,.095),(0,.05,2.065,.104,.122),(0,.044,2.14,.116,.137),
          (0,.036,2.22,.118,.142),(0,.028,2.30,.102,.122),(0,.022,2.352,.058,.07)],skin,20)
    limb([((0,.178,2.185),.013),((0,.20,2.135),.02),((0,.192,2.112),.022)],skin,8)
    for s in (-1,1):
        limb([((s*.018,.186,2.196),.012),((s*.082,.158,2.203),.010)],HAIR if beard!=GREY else GREY,6)
        ball(s*.046,.172,2.172,.017,'2a1c17',.010,.010,8)
        ball(s*.118,.03,2.145,.018,skin,.032,.038,8)
        limb([((s*.004,.198,2.092),.016),((s*.05,.176,2.082),.015),((s*.084,.145,2.052),.007)],beard,7)
    if beard==GREY:
        tube([(0,.125,1.90,.022,.02),(0,.115,1.96,.07,.06),(0,.085,2.03,.098,.105),(0,.07,2.07,.108,.115)],beard,14)
    else:tube([(0,.105,1.975,.03,.035),(0,.082,2.0,.076,.088),(0,.066,2.045,.102,.112)],beard,14)
def torso(c,belt,wide=1):
    tube([(0,0,1.02,.222*wide,.172*wide),(0,0,1.14,.218*wide,.165*wide),(0,.004,1.30,.246*wide,.180*wide),(0,.008,1.48,.284*wide,.196*wide),
          (0,.004,1.62,.304*wide,.190*wide),(0,0,1.73,.286*wide,.168*wide),(0,0,1.81,.205,.135),(0,.01,1.88,.105,.10)],c,22)
    tube([(0,0,1.045,.236*wide,.186*wide),(0,0,1.075,.244*wide,.194*wide),(0,0,1.125,.242*wide,.192*wide),(0,0,1.15,.230*wide,.180*wide)],belt,20)
def skirt(z,rx,ry,c,folds=9,depth=.075,turn=0,hem=None,n=44):
    levels=[(0,-.01,z,rx,ry),(0,-.01,z+.035,rx*.985,ry*.985)]+[(0,-.008*(1-t),z+.035+(1.07-z-.035)*t,rx+(.226-rx)*t**.8,ry+(.176-ry)*t**.8) for t in (.25,.5,.75,1)]
    tube(levels,[hem or c]+[c]*5,n,folds,depth,turn,caps=False)
def quilt(c,wide=1,step=11):
    """Stitched channels down the front and back of a padded coat."""
    for k in range(step):
        a=(k+.5)*2*pi/step
        limb([((sin(a)*rx*wide,cos(a)*ry*wide,z),.007) for z,rx,ry in ((1.16,.222,.169),(1.30,.249,.183),(1.48,.287,.199),(1.62,.306,.192),(1.72,.29,.171))],c,5)
def cape(c,edge,length,wide,flare=.10,lining=None,folds=5):
    def f(u,v):
        a=(u-.5)*2;w=.235+wide*v**.8
        wave=cos(a*folds*pi+.7)*.5+.28*cos(a*folds*1.9*pi+2)
        return (a*(w+.02*wave*v),-.135-.085*(1-a*a)-flare*v-.055*wave*(.15+v)+.10*abs(a)**2.4,1.80-.035*a*a-length*v+.018*wave*v)
    drape(f,40,12,lambda u,v:edge if v>.93 or u<.03 or u>.97 else c)
def helm(c,rim,tipz=2.56,spike=None):
    tube([(0,.03,2.205,.146,.170),(0,.03,2.235,.147,.171),(0,.03,2.30,.138,.160),(0,.03,2.375,.112,.130),(0,.028,2.44,.070,.080),(0,.026,2.50,.030,.034),(0,.026,tipz,.008,.008)],[rim,c,c,c,c,spike or c],22)
    limb([((0,.200,2.225),.012),((0,.208,2.13),.013)],rim,6)
def aventail(c):
    tube([(0,-.012,1.835,.205,.175),(0,-.012,1.90,.162,.158),(0,0,2.02,.140,.142),(0,.012,2.14,.143,.150),(0,.02,2.22,.143,.156)],
         lambda h,k:c if min(k,22-k)>3 or h<1 else SK if h>1 else c,22,caps=False)
def boots(role,hose,boot,cuff=None,baggy=0,greave=None):
    for s in (-1,1):
        x=.135*s;start(role+('Heel' if s<0 else 'Toe'),(.155*s,0,1.031))
        limb([((x*.88,0,1.06),.100),((x*.96,.004,.90),.108+baggy),((x*1.04,.012,.72),.100+baggy*1.2),((x*1.06,.018,.56),.080+baggy*.7),((x*1.07,.01,.50),.074)],hose,14)
        limb([((x*1.07,.014,.56),.083),((x*1.08,-.006,.42),.086),((x*1.09,-.012,.28),.068),((x*1.10,-.008,.14),.060),((x*1.10,.0,.06),.064)],greave or boot,14)
        if cuff:tube([(x*1.07,.012,.505,.090,.092),(x*1.07,.014,.58,.097,.099)],cuff,14)
        tube([(x*1.15,.060,.0,.068,.158),(x*1.15,.060,.028,.071,.162),(x*1.14,.050,.062,.064,.146),(x*1.12,.022,.105,.056,.100),(x*1.10,.004,.15,.052,.062)],[HIDEd,boot,boot,boot],16)
def arm(role,s,sleeve,fore,cuff,shoulder=None,glove=SK):
    start(role+('Left' if s<0 else 'Right'),(s*.39,0,1.713))
    limb([((s*.235,0,1.735),.105),((s*.315,.0,1.712),.104),((s*.378,.010,1.61),.090),((s*.410,.030,1.48),.076),((s*.430,.070,1.365),.072),((s*.432,.16,1.328),.069),((s*.418,.27,1.35),.062)],sleeve,14)
    limb([((s*.428,.21,1.335),.065),((s*.412,.33,1.365),.058),((s*.398,.45,1.405),.052)],fore,12)
    limb([((s*.402,.435,1.40),.058),((s*.394,.47,1.412),.058)],cuff,12)
    ball(s*.39,.53,1.43,.050,glove,.062,.058,10)
    limb([((s*.36,.50,1.45),.018),((s*.352,.555,1.462),.015)],glove,6)
    if shoulder:
        for j in range(3):
            q=.118-.008*j;z=1.745-.062*j;x=s*(.335+.032*j)
            tube([(x,0,z-.055,q+.012,q+.022),(x,0,z-.03,q+.014,q+.024),(x,0,z+.03,q*.82,q*.88),(x,0,z+.055,q*.35,q*.4)],[BRASS if j==2 else STEELd,shoulder,shoulder],14)
def bow():
    a=[(-.39,.55,1.43),(-.375,.60,1.60),(-.355,.665,1.82),(-.33,.66,2.02),(-.30,.56,2.19),(-.285,.50,2.25)]
    top=[(Vector(p),r) for p,r in zip(a,(.024,.024,.020,.016,.012,.007))]
    limb(top,WOOD,8);limb([(Vector((p.x,p.y,2.86-p.z)),r) for p,r in top],WOOD,8)
    limb([((-.39,.55,1.36),.030),((-.39,.55,1.50),.030)],HIDEd,8)
    p=top[-1][0];q=Vector((p.x,p.y,2.86-p.z));hold=Vector((-.27,.33,1.43))
    limb([(p,.0045),(hold,.0045),(q,.0045)],'d8cfb8',4)
def quiver():
    limb([((-.12,-.215,1.12),.062),((.02,-.225,1.42),.070),((.165,-.215,1.72),.076)],[HIDE,HIDE],12)
    limb([((.155,-.215,1.70),.081),((.172,-.215,1.735),.081)],BRASS,12)
    for j in range(7):
        x=.17+.05*sin(j*2.4);y=-.215+.045*cos(j*2.4)
        limb([((x,y,1.72),.007),((x+.075,y-.008,1.90),.006)],'b99b6c',4)
        for t in (-1,1):drape(lambda u,v:(x+.055+.028*v+t*.026*u,y-.006,1.835+.075*v),1,1,'d9d2c2' if j%3 else 'a8322c')
    limb([((.20,-.17,1.76),.018),((.0,.205,1.50),.018),((-.19,.13,1.20),.018)],HIDEd,6)
def sabre(length=1.02,guard=BRASS,wide=.040):
    x=.39;limb([((x,.53,1.30),.024),((x,.53,1.52),.021)],HIDEd,8);ball(x,.518,1.285,.033,guard,n=8)
    limb([((x,.43,1.535),.015),((x,.53,1.525),.019),((x,.64,1.54),.014)],guard,7)
    i=len(verts);n=14
    for j in range(n+1):
        t=j/n;y=.53+.10*t-.34*t**2.4;z=1.53+length*t;w=wide*(1+.22*sin(pi*min(1,t*1.15)))*(1 if t<.8 else max(.04,(1-t)/.2)**.6)
        for p in ((x,y-w,z),(x+.008,y-w*.1,z),(x,y+w,z),(x-.008,y-w*.1,z)):verts.append(Vector(p)-piv)
    for j in range(n):
        for k in range(4):
            a=i+j*4+k;b=i+j*4+(k+1)%4;face([a,b,b+4,a+4],'d5dde2' if k in (1,2) else 'a5b1ba')
def spear():
    x=.39;limb([((x,.55,.20),.017),((x,.53,1.43),.018),((x,.51,2.86),.014)],WOOD,8)
    limb([((x,.51,2.82),.024),((x,.51,2.90),.022)],BRASS,8)
    i=len(verts)
    for z,w in ((2.88,.012),(2.96,.050),(3.06,.040),(3.24,.003)):
        for p in ((x-w,.51,z),(x,.51-.012,z),(x+w,.51,z),(x,.51+.012,z)):verts.append(Vector(p)-piv)
    for j in range(3):
        for k in range(4):a=i+j*4+k;b=i+j*4+(k+1)%4;face([a,b,b+4,a+4],'c9d3d9')
    for j in range(9):
        a=j*2*pi/9;limb([((x+.02*cos(a),.51+.02*sin(a),2.83),.012),((x+.055*cos(a),.51+.055*sin(a),2.68),.004)],'2f5d9a',5)
def shield(o,normal,r,rim,fieldc,ring,boss):
    """A round cane shield, dished, with a banded pattern and a riveted rim."""
    o=Vector(o);d=Vector(normal).normalized();u=d.cross(Vector((0,0,1))).normalized();v=u.cross(d);n=30;i=len(verts)
    rows=[(1.0,-.02),(.985,.02),(.90,.028),(.70,.055),(.62,.062),(.34,.085),(.27,.088),(.24,.115),(.12,.16),(.01,.172)]
    cols=[rim,rim,fieldc,ring,fieldc,ring,rim,boss,boss]
    for q,h in rows:
        for k in range(n):a=k*2*pi/n;verts.append(o+d*h+(u*cos(a)+v*sin(a))*q*r-piv)
    for h in range(len(rows)-1):
        for k in range(n):a=i+h*n+k;b=i+h*n+(k+1)%n;face([a,a+n,b+n,b][::-1],cols[h])
    face([i+k for k in range(n)][::-1],HIDE)
    for k in range(10):
        a=k*2*pi/10;p=o+d*.032+(u*cos(a)+v*sin(a))*.945*r;ball(*p,.016,BRASSl,n=6)

def defender(role):
    # Crimson padded coats over linen; the third kind wears mail, the second a cowl.
    red,dark,hem={'Bow':('a12a2c','761e22','b8955a'),'Hood':('8a2428','651a1f','761e22'),'Veteran':('aa2f2d','7e2024','c39a52')}[role]
    start(role+'Body',(0,0,.94))
    torso(red,HIDE);skirt(.60 if role!='Veteran' else .52,.325,.275,red,10,.07,.4,hem);ball(.02,.195,1.10,.034,BRASS,.018,.034,8)
    if role=='Veteran':
        head(GREY);aventail(MAIL);helm(STEELl,BRASS,2.60)
        # An open surcoat over mail, bound in gold.
        drape(lambda u,v:((.5-u)*.21,.182+.020*sin(pi*v)+.012*cos((u-.5)*3),1.80-.64*v),6,8,MAIL)
        for s in (-1,1):limb([((s*.106,.180,1.79),.013),((s*.112,.214,1.48),.013),((s*.100,.190,1.16),.013)],hem,6)
    elif role=='Hood':
        quilt(dark);head('3a2a20')
        def cowl(h,k):return SKd if h in (3,4,5) and min(k,24-k)<4 else dark if h<2 else red
        tube([(0,-.01,1.66,.335,.235),(0,-.01,1.70,.325,.228),(0,-.01,1.80,.235,.185),(0,.005,1.93,.150,.150),(0,.012,2.06,.146,.152),(0,.012,2.20,.152,.160),(0,0,2.32,.132,.146),(0,-.03,2.40,.080,.095),(0,-.07,2.44,.02,.03)],lambda h,k:cowl(h,k),24)
        for s in (-1,1):limb([((0,.178,2.31),.020),((s*.095,.150,2.24),.022),((s*.112,.142,2.10),.022),((s*.075,.160,1.97),.022)],red,7)
        ball(0,.187,2.14,.050,SK,.022,.060,10)
    else:
        quilt(dark);head(HAIR);helm(STEEL,STEELd,2.47);aventail(MAIL)
        tube([(0,.03,2.20,.215,.245),(0,.03,2.215,.218,.248),(0,.03,2.255,.148,.172)],STEEL,22) # brimmed war hat
    quiver()
    boots(role,LINENd if role!='Veteran' else '4a3a34',HIDE,HIDEd if role!='Hood' else None)
    for s in (-1,1):
        arm(role,s,red if role!='Hood' else LINEN,LINEN if role=='Bow' else HIDE if role=='Hood' else MAIL,HIDEd,STEEL if role=='Veteran' else None)
        if s<0:bow()
def attacker(role):
    start(role+'Body',(0,0,.94))
    if role=='Guard':       # armoured horseman on foot: conical helm, mail and a navy cape
        blue,dark='284f8a','1c3763'
        torso(STEELd,HIDE);skirt(.56,.32,.27,blue,9,.07,0,BRASS);quilt('6f7b86',1,16)
        head(HAIR);aventail(MAIL);helm(STEELl,BRASS,2.58,BRASS)
        cape(blue,BRASS,.98,.20)
        limb([((0,.026,2.55),.018),((0,-.03,2.66),.036),((0,-.14,2.65),.034),((0,-.23,2.54),.008)],'3f78bd',8)
        boots(role,dark,HIDE,None,.012,STEELd)
        arm(role,-1,blue,STEELd,BRASS,STEEL);shield((-.50,.56,1.36),(-.62,.78,.05),.40,BRASS,'2c5897',STEELl,STEEL)
        arm(role,1,blue,STEELd,BRASS,STEEL);sabre()
    elif role=='GuardPike': # foot soldier: tall white felt cap with its fold down the back, long coat
        blue,dark='3d6f9c','2b5479'
        torso(blue,'d8cdb4');skirt(.40,.345,.295,blue,8,.085,.9,'e0d6bf')
        head(HAIR)
        tube([(0,.03,2.20,.142,.164),(0,.03,2.275,.146,.168)],BRASS,20)
        tube([(0,.028,2.27,.136,.156),(0,.02,2.42,.132,.140),(0,-.01,2.56,.126,.112),(0,-.05,2.64,.10,.075)],'d2c9b4',20)
        drape(lambda u,v:((u-.5)*(.25+.06*v),-.115-.075*sin(pi*min(1,v*1.3))-.03*v-.02*cos((u-.5)*3),2.635-.74*v),8,10,lambda u,v:'c9a25c' if v>.93 else 'd2c9b4')
        for s in (-1,1):limb([((s*.02,.206,1.76),.010),((s*.03,.21,1.45),.010),((s*.02,.19,1.16),.010)],'e0d6bf',5)
        limb([((-.23,-.12,1.70),.022),((.0,-.205,1.42),.022),((.225,-.10,1.16),.022)],HIDEd,6)
        limb([((-.17,-.205,1.06),.052),((.10,-.215,1.16),.052)],HIDE,10)
        boots(role,'d3c8ae','8c3a2c',None,.022)
        for s in (-1,1):arm(role,s,blue,dark,'e0d6bf')
        spear()
    elif role=='GuardRaider': # light raider: turban, fur vest, shield slung on the back
        blue,dark='35607a','25465a'
        torso(FUR,'9a3f30');skirt(.66,.31,.26,dark,7,.09,2,FURl)
        for k in range(46):
            a=k*2.399;z=1.20+.56*((k*.618)%1);rx=.30;d=Vector((sin(a),cos(a)*.66,0))
            p=Vector((0,0,z))+d*rx*(.93 if z>1.4 else .84);limb([(p,.040),(p+d*.03+Vector((0,0,-.10)),.006)],FURl if k%3 else FUR,5)
        head('4a3323')
        tube([(0,.025,2.22,.150,.170),(0,.025,2.26,.188,.205),(0,.02,2.32,.196,.212),(0,.015,2.38,.165,.178),(0,.01,2.43,.085,.092)],'cfc4ab',20,7,.05,1)
        tube([(0,.01,2.40,.082,.088),(0,.005,2.50,.05,.054),(0,0,2.54,.01,.01)],blue,14)
        limb([((.09,-.14,2.28),.040),((.12,-.19,2.10),.034),((.10,-.20,1.90),.012)],'cfc4ab',7)
        shield((0,-.235,1.42),(0,-1,.10),.36,HIDEd,'35607a','c8bda2',BRASS)
        boots(role,'a6865e',HIDE,FURl,.048)
        for s in (-1,1):arm(role,s,blue,blue,HIDEd)
        sabre(1.08,STEELd,.044)
    else:                   # the commander: gilt armour, plumed turban helm, long fur-collared cloak
        blue,dark='1f3a74','172a55'
        torso('86693c','7a2f2a',1.06);skirt(.46,.345,.29,dark,9,.07,.3,BRASSl);quilt(BRASSl,1.06,18)
        head(HAIR);aventail(BRASS)
        tube([(0,.025,2.22,.158,.180),(0,.025,2.27,.205,.225),(0,.02,2.34,.214,.232),(0,.02,2.40,.170,.186)],'d6cdb8',22,8,.045,.5)
        tube([(0,.02,2.38,.135,.15),(0,.02,2.48,.108,.118),(0,.018,2.58,.052,.056),(0,.018,2.70,.008,.008)],[BRASSl,BRASS,BRASSl],20)
        for s in (-1,0,1):
            limb([((s*.03,.0,2.50),.014),((s*.08,-.05,2.72),.040),((s*.13,-.17,2.84),.046),((s*.17,-.30,2.80),.034),((s*.19,-.38,2.70),.006)],'f0ece0' if s else '3f78bd',8)
        cape(blue,BRASSl,1.42,.30,.16)
        for k in range(26):
            t=(k/25-.5)*2;p=Vector((.285*sin(t*2.35),-.175*cos(t*2.35)+.02,1.80-.03*abs(t)))
            for q in range(2):limb([(p,.066),(p+Vector((.09*sin(t*2.35),-.08*cos(t*2.35),-.13-.05*q)),.012)],FURl if (k+q)%2 else FUR,6)
        boots(role,dark,'5a2a22',BRASSl,.02,BRASS)
        arm(role,-1,blue,BRASS,BRASSl,BRASS);shield((-.51,.56,1.36),(-.62,.78,.05),.45,BRASSl,'1f3a74',BRASS,BRASSl)
        arm(role,1,blue,BRASS,BRASSl,BRASS);sabre(1.22,BRASSl,.052)
def wear(first):
    # Hand-dyed, road-worn cloth: small shifts of tone, and dust that climbs from the hem.
    dye=random.Random(911)
    for name,p,v,faces_,cs in parts[first:]:
        for i,f in enumerate(faces_):
            if cs[i] in metals:continue
            z=sum(v[k].z for k in f)/len(f)+p.z
            t=.40*max(0,1-z/.85)**1.3;g=dye.uniform(.93,1.06)
            cs[i]=''.join('%02x'%min(255,round((int(cs[i][k:k+2],16)*(1-t)+d*t)*g)) for k,d in ((0,142),(2,118),(4,90)))
metals={STEEL,STEELl,STEELd,MAIL,BRASS,BRASSl,'d5dde2','a5b1ba','c9d3d9','6f7b86','86693c'}
ranks=len(parts)
for r in ('Guard','GuardPike','GuardRaider','Chief'):attacker(r)
for r in ('Bow','Veteran','Hood'):defender(r)
wear(ranks)
