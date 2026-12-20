"""Boletini and Jashari. Built after Eagle.py by Legends.py.
Axes: +Y forward, +Z up. Weapons pivot at the palm. All other joints use
the same shoulder, pelvis and eye heights as the Kastrioti figure.
"""
def marksman(heavy):
    prefix='Adem' if heavy else 'Isa'
    def part(k,p=(0,0,0)):
        global piv
        start(prefix+k,p)
        if k not in ("Head","Jacket","Sash","Drape"):piv=Vector((0,0,0))
    wool='622632'; cord='321d23'; brass='bd904f'; seam='846042'
    black='1c1920'; boot='392a26'; skin='bd7752'; palm='a96349'
    green='525947'; wood='884426'; gun='293039'; rim='677079'
    hair='302221' if heavy else '46312a'
    rng=random.Random(372 if heavy else 711)
    def camo(x,y,z):
        v=sin(x*38+y*9+2*cos(z*52))+cos(z*33-3*sin(y*21)+x*19)+.62*sin(y*53-x*63+sin(z*98))
        return '31332b' if v<-.94 else '827453' if v>1.29 else '485a38' if v>0 else '596142'
    def fabric(keys,color,n=32,m=26):
        def pt(u,t):
            z=keys[0][0]+(keys[-1][0]-keys[0][0])*t
            w,d=profile(keys,z)
            a=2*pi*u
            ripple=1+.018*sin(8*a-5*t)+.019*sin(17*a+4*t)+.022*cos(37*t-2*cos(a*3))
            return (w*sin(a)*ripple,d*cos(a)*ripple,z)
        def dye(u,t):
            x,y,z=pt(u,t)
            return shadeHex(color or camo(x,y,z),.95+.07*sin(17*u*2*pi+4*t)+.06*cos(37*t-2*cos(6*pi*u))+.05*t)
        grid(n,m,pt,dye,True)
    # Sculpt two distinct profiles on the portrait topology. Warp eyelids,
    # nostrils and brows with the face to preserve their contact.
    _,origin,base,polys,paint=next(p for p in parts if p[0]=='KastriotiHead')
    part('Head',origin)
    def reshape(v):
        x,y,z=v
        jaw=bell(z,2.035,.066)
        nose=bell(x,0,.036)*bell(z,2.118,.055)*sat((y-.17)*20)
        if heavy:return Vector((x*(1.09+.065*jaw),y-.009*nose,z+.005*jaw))
        # Roll the lower face under the jaw. Extend the last rows of the
        # cheek grid instead of stacking separate primitives around the mouth.
        jawT=sat((2.076-z)/.068)
        chin=jawT**3
        temple=sat((z-2.214)/.036)
        z2=z-.009*nose-.004*jaw-.049*jawT**2+.043*chin*abs(x)/.15
        y2=y+.017*nose+.006*jaw-.026*temple
        if z<2.076 and y>.04:
            y2+=bell(x,0,.081)*(.024*bell(z2,1.997,.028)-.008*bell(z2,2.023,.009))
            y2-=.092*jawT**9
        return Vector((x*(.958-.043*jaw-.43*chin-.07*temple),y2,z2))
    verts.extend(reshape(v+origin)-origin for v in base)
    faces.extend(polys);colors.extend(paint)
    orb(0,.046,2.027,.119,.135,.071,'b67956',32)
    if not heavy:
        def lip(t):
            x=(t-.5)*.107
            return (x,.269-.024*(2*t-1)**2,2.046-.007*(2*t-1)**2)
        curve(lambda t:Vector(lip(t))+Vector((0,-.004,-.006)),lambda t:.009*(.22+.78*sin(pi*t)),'a5624a',9,19)
        curve(lip,lambda t:.0034*(.21+.79*sin(pi*t)),'4a2522',7,22)
    for s in [-1,1]:
        orb(s*.145,.033,2.126,.029,.047,.061,'ae644b',16)
        orb(s*.161,.043,2.124,.014,.027,.038,'77372c')
        curve(lambda t:(s*.167,.034+.029*sin(t*4),2.128+.045*cos(t*4)),.007,'ce8663')
        for j in range(19):
            a=j/19
            curve(lambda t:reshape((s*(.017+.096*t+.009*a),facePlane(.018+.089*t,2.178+.012*t)+.006,2.174+.012*a+.012*sin(2.8*t)+.004*t*sin(17*j))),lambda t:.003*(1-.85*t**3),shadeHex(hair,.74+.46*a),5,10)
        # Layer the moustache in tapered locks from the philtrum outward.
        for j in range(44):
            a=j/43
            def whisk(t):
                return (s*(-.004+.107*t+.006*a),.275+.006*sin(pi*t)-.067*t*t+.008*sin(3*a),
                    2.09-.031*a-.041*t*t+.003*sin(j*3)*t+(.032 if heavy else .003)*sin(t*pi*2)*t)
            curve(whisk,lambda t:.008*(1-.88*t**4),shadeHex(hair,rng.uniform(.66,1.44)),5,11)
    if not heavy:
        for s in (-1,1):
            orb(s*.133,-.019,2.183,.017,.074,.053,'67544b',14)
        rings([(0,.036,z,w,d) for z,w,d in [(2.213,.157,.205),(2.224,.16,.208),(2.293,.148,.178),(2.331,.104,.123),(2.349,.05,.063),(2.353,.004,.006)]],
            ['b5a082','ebdec2','efe3c9','f4e8d2','efe3c9'],46)
        loop(0,.036,2.223,.156,.205,.004,'d5c6aa')
    else:
        # Curled side hair and a dense, rounded beard with a broken edge.
        for i in range(30):
            a=1.15+4*i/29
            orb(.158*sin(a),.035+.163*cos(a),2.12+.023*sin(7*a),.043,.056,.083,shadeHex(hair,.69+rng.random()*.42))
        for j in range(89):
            a=1.19+3.91*j/88
            def curl(t):
                b=a+.09*sin(7*t+j)
                r=.196+.011*sin(t*8+j)
                return (r*sin(b),.034+r*cos(b),2.206-.17*t+.017*sin(a*11))
            curve(curl,lambda t:.018*(1-.86*t*t),shadeHex(hair,rng.uniform(.67,1.67)),6,10)
        def locks(a,t):
            z=2.063+.086*abs(a/1.65)**3-t*(.195-.043*abs(a)+.009*sin(11*a))
            return Vector(((.17-.049*t*t)*sin(a),.042+(.222-.054*t*t)*cos(a),z))
        grid(80,19,lambda u,t:locks((u-.5)*3.56,t),hair,flip=True)
        orb(0,.088,1.987,.148,.146,.115,hair,24)
        for j in range(305):
            a=rng.uniform(-1.77,1.77);b=rng.uniform(.82,1.05)
            curve(lambda t:locks(a+.03*sin(9*t+j)+.04*sin(4*t),t*b)+Vector((sin(a),cos(a),0))*(.009+.006*sin(t*12+j)),
                lambda t:.008*(1-.93*t**3),shadeHex(hair,rng.uniform(.62,1.42)),5,12)
        def hat(u,t):
            a=u*2*pi
            w,d=profile([(0,.21,.254),(.25,.169,.2),(.8,.131,.155),(1,.012,.012)],t)
            return (w*sin(a),.038+d*cos(a),2.206+.177*t+.012*cos(4*a)*(1-t)**4)
        grid(58,22,hat,lambda u,t:shadeHex(camo(*hat(u,t)),1.21),True)
        curve(lambda t:hat(t,0),.006,'36382e',6,60)
        curve(lambda t:hat(t,.24),.009,'56503c',6,60)
    part('Jacket',(0,0,1.07))
    rings([(0,.023,z,w,d) for z,w,d in [(1.72,.172,.147),(1.86,.114,.107),(2.036,.101,.105)]],palm,24)
    chest=[(1.02,.24,.18),(1.21,.267,.199),(1.46,.298,.225),(1.62,.32,.211),(1.73,.31,.188),(1.806,.204,.145),(1.84,.11,.12)]
    fabric(chest,green if heavy else wool,56,40)
    def front(x,z):
        w,d=profile(chest,z)
        return d*sqrt(max(.01,1-(x/w)**2))+.009
    for s in [-1,1]:
        if heavy:
            def flap(u,t):
                z=1.01+.79*t
                x=s*(.089+.22*u-.045*t+.022*sin(5*t))
                return (x,front(x,z)+.026+.018*sin(4*pi*u+2*t),z)
            grid(22,35,flap,lambda u,t:camo(*flap(u,t)),flip=s<0)
            curve(lambda t:flap(0,t),.009,'262d23')
            for z in [1.25,1.53]:
                block(s*.177,.217,z,.154,.071,.165,'39422d')
                block(s*.177,.236,z+.054,.162,.063,.067,'68704a')
                bead((s*.177,.27,z+.05),.012,black)
            curve(lambda t:(s*(.15-.111*t),.143+.154*sin(1.69*t),1.824-.43*t),.011,boot)
            bar((s*.044,.294,1.465),(s*.053,.33,1.292),.042,gun,.054,14)
            bar((s*.053,.33,1.3),(s*.053,.337,1.274),.057,black,n=16)
            bead((s*.053,.338,1.27),.024,'374451')
            orb(s*.287,-.047,1.745,.174,.211,.107,'382831',24)
            curve(lambda t:(s*(.18+.235*t),.15-.099*t,1.811-.053*t+.025*sin(pi*t)),.017,'50363a')
            curve(lambda t:(s*(.10+.14*t),.118+.084*t,1.836-.121*t),lambda t:.038*(1-.85*t),'677050',9,10)
            for j in range(4):
                x=s*(.026+.018*j)
                curve(lambda t:(x,.232+.035*t,1.44+.12*t),.006,'34382d')
        else:
            def edging(t):
                z=1.142+t*.645;x=s*(.19+.049*sin(t*3.7)-.013*t)
                return (x,front(x,z)+.018,z)
            curve(edging,.046,cord,12,25)
            for dx in [-.033,.033]:
                curve(lambda t:Vector(edging(t))+Vector((dx,.031,0)),.0055,seam,6,25)
            for j in range(14):
                x,y,z=edging((j+.5)/14)
                orb(x,y+.046,z,.024,.012,.017,'54392b',10)
                bead((x,y+.057,z),.005,brass)
            for j in range(4):
                x=s*.105;z=1.279+.133*j
                bead((x,front(x,z)+.007,z),.013,'3e2624')
            curve(lambda t:(s*.112,front(.112,1.18+.59*t),1.18+.59*t),.004,'42191e')
    if not heavy:
        band(0,.018,1.798,.135,.137,.092,cord,26)
        loop(0,.018,1.886,.135,.137,.005,'866044')
    part('Sash',(0,0,1.07))
    orb(0,0,.989,.271,.199,.19,black if not heavy else green,24)
    for j in range(4):
        band(0,0,.99+j*.044,.287,.225,.046,boot if heavy else [cord,wool,cord,'411822'][j],32)
    band(0,0,1.045,.294,.233,.094,'432820',36)
    for z in (1.047,1.137):loop(0,0,z,.293,.232,.006,seam)
    if not heavy:rose((-.066,.233,1.093),(0,1,0),.075)
    else:block(0,.235,1.087,.113,.024,.086,rim)
    for s in (-1,1):
        block(s*.26,.108,1.073,.105,.108,.136,boot)
        bead((s*.26,.168,1.092),.01,brass)
    # Coat tails hang from the shoulder seam, jacket vents from the waist.
    part('Drape',(0,0,1.76 if heavy else 1.07))
    def fold(u,t):
        a=(u-.5)*(3.83 if heavy else 4.43)
        w=(.415+.2*t if heavy else .265+.068*t)+.034*sin(a*9+3*t)
        z=(1.819-.068*abs(a)-t*(1.33-.091*cos(a*3)) if heavy else 1.08-.276*t)
        return (w*sin(a),-(.247+.153*t if heavy else .22+.026*t)*cos(a)-.044*t+.026*sin(11*a+t*4),z)
    grid(74,28,fold,lambda u,t:shadeHex(('34232c' if heavy else cord) if .022<u<.978 and t<.957 else seam,.91+.16*cos(69*u+3*t)))
    for s,k in [(-1,'L'),(1,'R')]:
        def bone(key,x,z):part(k+key,(s*x,0,z))
        bone('Arm',.308,1.72)
        fabric([(-.438,.082,.079),(-.355,.107,.102),(-.147,.113,.122),(.006,.123,.125),(.084,.081,.082),(.116,.004,.004)],green if heavy else wool)
        bone('Cuff',.308,1.294)
        fabric([(-.431,.068,.073),(-.246,.091,.099),(-.102,.104,.106),(0,.096,.091),(.082,.025,.027)],green if heavy else wool)
        band(0,0,-.424,.077,.079,.082,'343c32' if heavy else cord,20)
        bead((s*.077,0,-.381),.012,brass)
        bone('Hand',.308,.866)
        orb(s*.023,-.023,0,.062,.083,.096,palm,15)
        for j in range(4):
            z=.053-j*.036
            orb(0,.04,z,.066-j*.003,.035,.023,skin,12)
        bar((s*.058,-.025,.068),(-s*.021,.026,.057),.029,skin,.024,10)
        bone('Thigh',.15,1.003)
        fabric([(-.49,.111,.111),(-.415,.133,.134),(-.174,.159,.161),(0,.139,.139),(.044,.089,.097)],None if heavy else black)
        if not heavy:
            curve(lambda t:(s*(.155-.026*t),.034,-.04-.316*t),lambda t:.034*(1-t)+.004,'ded1b8')
        else:block(s*.136,0,-.22,.067,.187,.169,green)
        bone('Calf',.15,.525)
        fabric([(-.439,.079,.077),(-.329,.101,.096),(-.225,.114,.117),(0,.113,.112),(.084,.076,.078)],None if heavy else black)
        for j in range(4):band(0,0,-.41+j*.055,.109,.107,.052,boot if j%2 else '302221',18)
        bone('Boot',.15,.107)
        for z,w,d,h,c in [(-.073,.116,.198,.034,'191619'),(-.023,.113,.191,.068,boot),(.036,.096,.117,.101,'3e2c27')]:
            orb(0,.069 if z<0 else .011,z,w,d,h,c,18)
        for j in range(4):bar((-.063,.113+j*.019,.091-j*.015),(.063,.113+j*.019,.091-j*.015),.007,seam)
    for s,k in ([(1,'R')] if heavy else [(-1,'L'),(1,'R')]):
        part(k+'Gun',(s*.41,.3,1.26))
        def tube(a,b,z,r,c):bar((0,a,z),(0,b,z),r,c,n=16)
        bar((0,-.04,-.128),(0,0,.088),.049,wood,.044,12)
        if heavy:
            haunch([(-.361,.072,.051,.12),(-.327,.072,.055,.124),(-.171,.085,.038,.07),(-.092,.103,.036,.043)],['262228',wood,'63321e'])
            block(0,.098,.104,.115,.467,.145,gun)
            tube(-.123,.38,.165,.051,'39424a')
            tube(.28,1.04,.134,.033,gun)
            tube(.29,.811,.077,.027,'353538')
            tube(.325,.62,.102,.073,wood)
            for j in range(9):tube(.626+.028*j,.638+.028*j,.134,.043,rim if j==0 else gun)
            for a in [.32,.594,.876,.995]:tube(a,a+.04,.132,.055,black)
            block(0,.914,.186,.036,.052,.123,gun)
            block(0,.192,-.078,.189,.211,.235,'424634')
            block(0,.192,-.18,.199,.223,.038,gun)
            for j in range(9):
                x=.062+.022*j
                bar((x,.11,.086-.002*j*j),(x,.239,.086-.002*j*j),.013,brass,.01)
            for side in [-1,1]:
                bar((side*.049,.817,.081),(side*.087,.421,-.029),.013,rim)
                for j in range(4):bead((side*.059,.002+.082*j,.122),.008,rim)
        else:
            block(0,.079,.094,.069,.227,.075,gun)
            tube(.122,.424,.111,.032,'424a53')
            tube(.151,.355,.07,.019,rim)
            tube(.405,.435,.111,.037,gun)
            tube(.435,.437,.111,.021,black)
            tube(.013,.149,.087,.061,'51535a')
            for j in range(8):
                a=j*pi/4
                bar((.058*cos(a),.038,.087+.058*sin(a)),(.058*cos(a),.132,.087+.058*sin(a)),.009,gun)
            block(0,.391,.15,.014,.022,.028,brass)
            bar((0,-.015,.119),(0,-.064,.162),.015,rim)
            for side in (-1,1):bead((side*.044,-.03,-.084),.011,brass)
        curve(lambda t:(0,.054+.058*cos(t*pi),.05-.065*sin(pi*t)),.008,brass)
marksman(False)
marksman(True)


