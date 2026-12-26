"""The rank and file, run by Art/Legends.py with its helpers in scope.

Proportions follow the heroes: seven and a half heads tall, natural shoulders, cloth that hangs
in folds. Colours are final; ArtDirection.Company() leaves them alone. The joints must stay where
Valley.Actor turns them: hips (.155, 0, 1.031), shoulders (.39, 0, 1.713), hands (.39, .53, 1.43).
The attackers are mostly seen from behind, so each kind has a back of its own."""
exec((root/'Art/Figure.py').read_text(encoding='utf-8'))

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
ranks=len(parts)
for r in ('Guard','GuardPike','GuardRaider','Chief'):attacker(r)
for r in ('Bow','Veteran','Hood'):defender(r)
wear(ranks)
