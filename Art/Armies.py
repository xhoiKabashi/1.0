"""The banners of the armies and the drones above the road. Run with blender -b -P Art/Armies.py; it
writes Armies.blend and Assets/Resources/Armies.bytes, and leaves Legends alone.

No banner carries a party symbol or a national flag."""
import bpy, math, struct, random
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
parts=[];furs={};shades={};skins={};palette={}
for tool in ('Library','Figure'):exec((root/'Art'/(tool+'.py')).read_text(encoding='utf-8'))
BLACK='23242a';GUN='3c434c';IVORY='e6dfcd';CORD='b3914c'
metals|={GUN}

VIOLET,VIOLETd='6b3f8e','4c2b69'
def pennon(name,kind,a,b,c=BRASSl):
    start('Standard'+name)
    limb([((0,-.313,.91),.031),((0,-.313,3.73),.023)],WOOD,8);ball(0,-.313,3.78,.062,c);limb([((0,-.313,3.8),.03),((0,-.313,4.02),.003)],c,8)
    if kind=='square':      # a cloth hung from a cross-bar
        limb([((-.55,-.30,3.58),.022),((.55,-.30,3.58),.022)],WOOD,8)
        for s in (-1,1):ball(s*.56,-.30,3.58,.036,c)
        def f(u,v):return ((u-.5)*.98,-.29-.05*sin(u*9+v*3)*v-.05*v,3.55-.98*v)
        for back in (0,1):drape(lambda u,v:tuple(Vector(f(1-u if back else u,v))+Vector((0,.006 if back else -.006,0))),20,16,lambda u,v:c if v>.90 or abs(v-.10)<.03 or (abs(math.hypot((u-.5),(v-.5))-.24)<.035) else a)
        return
    def f(u,v):return (.03+1.40*u,-.313-.16*u+.10*sin(7*u+.6*v),3.64-.15*u+.05*sin(6*u)-v*(.90-.10*u-.28*u**5*(1-abs(2*v-1))))
    def dye(u,v):
        return b if v<.10 or v>.90 or u<.05 else a
    for back in (0,1):drape(lambda u,v:tuple(Vector(f(1-u if back else u,v))+Vector((0,.006 if back else -.006,0))),28,20,lambda u,v:dye(1-u if back else u,v))

# The soldiers themselves are made like the heroes: see SerbSculpt.py, NaziSculpt.py, OttomanSculpt.py,
# GreekSculpt.py, ItalianSculpt.py and RomanSculpt.py in Art/Hero.
pennon('Serb','edge','d98f24','4a3a2c',STEEL);pennon('Greek','edge','2f4f86','d9b45a');pennon('Italian','edge','c2ab7c','3f6240')
pennon('Nazi','edge','4a504e','23242a',STEEL);pennon('Roman','square',VIOLET,VIOLETd)
wear(0)

# The drones, after the model sheet of the project owner: a delta wing with a fin on each tip and a
# propeller that pushes. One unit is a metre of the sheet, 2.5 wide and 3.5 long. Forward is +Y; the origin
# hangs in the middle of the hull. The propeller is a part of its own, which Valley.Actor spins about Y.
SPAN,ROOT=1.24,.16
def nose(x):return .66-(x-ROOT)/(SPAN-ROOT)*1.80 # the leading edge
TAIL=-1.60
def lift(x,y):
    """Half the thickness of the wing, x out from the middle and y along the hull."""
    v=min(1,max(0,(nose(x)-y)/(nose(x)-TAIL)))
    return (.125-.095*(x-ROOT)/(SPAN-ROOT))*(sin(pi/2*min(1,v/.28))**.8 if v<.28 else .10+.90*cos((v-.28)/.72*pi/2))
def drone(name,skin,light,line,ring,engine,blade):
    start(name+'Body')
    hull=((1.75,.006),(1.735,.045),(1.68,.088),(1.58,.128),(1.44,.163),(1.28,.187),(1.10,.202),(.875,.206),(.865,.210),(.81,.210),(.80,.206),(.55,.205),(.1,.190),(-.4,.180),(-.9,.190),(-1.25,.200),(-1.46,.180),(-1.50,.150))
    limb([((0,y,0),r) for y,r in hull],[light]*6+[skin]*2+[ring]+[skin]*8,28)
    for s in (-1,1):
        for up in (-1,1):
            def f(u,v):
                x=ROOT+(SPAN-ROOT)*u;y=nose(x)+(TAIL-nose(x))*v**1.5
                return (s*x,y,up*lift(x,y))
            drape((lambda u,v:f(u,v)) if s==up else (lambda u,v:f(1-u,v)),12,14,skin)
        face_at=[(s*x,TAIL,z*lift(x,TAIL)) for x,z in ((ROOT,1),(SPAN,1),(SPAN,-1),(ROOT,-1))]
        i=len(verts);verts.extend(Vector(q)-piv for q in face_at);face([i,i+1,i+2,i+3][::s],line)
        # The fin: a plate with a chamfered edge, taller below the wing than above.
        side=[(-1.12,-.02),(-1.33,.27),(-1.68,.26),(-1.68,-.37),(-1.33,-.40),(-1.16,-.12)]
        mid=(-1.45,-.05);i=len(verts)
        for x,q in ((SPAN-.012,.94),(SPAN,1),(SPAN+.034,1),(SPAN+.046,.94)):
            for y,z in side:verts.append(Vector((s*x,mid[0]+(y-mid[0])*q,mid[1]+(z-mid[1])*q))-piv)
        for h in range(3):
            for k in range(6):
                q=[i+h*6+k,i+h*6+(k+1)%6,i+h*6+6+(k+1)%6,i+h*6+6+k];face(q[::-s],light)
        face([i+k for k in range(6)][::s],skin);face([i+18+k for k in range(6)][::-s],skin)
        ball(s*(SPAN+.03),-1.09,-.02,.028,EYE,n=8)
        limb([((s*.68,-.20,0),.016),((s*.68,.02,0),.013),((s*.68,.13,0),.006)],line,6)
        # Seams: the elevons and the hatches, on both faces of the wing.
        for up in (-1,1):
            def seam(points,w=.007,c=line):
                for (x0,y0),(x1,y1) in zip(points,points[1:]):
                    d=math.hypot(x1-x0,y1-y0);a,b=(y0-y1)/d*w,(x1-x0)/d*w;n=max(1,round(d/.14))
                    def g(u,v):
                        x=x0+(x1-x0)*u+a*(1-2*v);y=y0+(y1-y0)*u+b*(1-2*v);return (s*x,y,up*(lift(x,y)+.004))
                    drape((lambda u,v:g(u,v)) if s==up else (lambda u,v:g(1-u,v)),n,1,c)
            seam([(.27,-1.42),(1.22,-1.42)],.012);seam([(.27,-1.42),(.27,-1.59)],.010);seam([(.68,-1.42),(.68,-1.59)],.010)
            seam([(.68,-.26),(.68,-1.40)]);seam([(.24,-.34),(1.08,-1.12)])
            for box in ([(.34,-.90),(.62,-.90),(.62,-1.32),(.34,-1.32)],[(.26,.16),(.44,-.12),(.44,-.30),(.26,-.16)],[(.78,-1.06),(.90,-1.13),(.98,-1.32),(.78,-1.32)]):seam(box+box[:1])
    # The dome of the aerial, the air scoop below, and the hatches along the back.
    ball(0,.52,.195,.085,light,.20,.085,14);ball(0,-1.05,-.17,.10,skin,.24,.09,12)
    def back(points):
        for p,q in zip(points,points[1:]):
            n=max(1,round(math.dist(p,q)/.06));at=[]
            for k in range(n+1):
                a,y=(p[0]+(q[0]-p[0])*k/n),(p[1]+(q[1]-p[1])*k/n);r=next(r0+(r1-r0)*(y0-y)/(y0-y1) for (y0,r0),(y1,r1) in zip(hull,hull[1:]) if y>=y1);at.append(((r*sin(a),y,r*cos(a)),.0065))
            limb(at,line,4)
    for y0,y1,a in ((.74,.24,.75),(.18,-.16,.65),(-.62,-.76,.35),(-.86,-1.16,.60)):back([(-a,y0),(a,y0),(a,y1),(-a,y1),(-a,y0)])
    # Its number, on the back and on the outside of both fins.
    strokes={'M':[(0,0),(0,1),(.35,.4),(.7,1),(.7,0)],'2':[(0,.8),(.2,1),(.5,1),(.65,.75),(0,0),(.7,0)],'1':[(.15,.75),(.4,1),(.4,0)],'4':[(.55,0),(.55,1),(0,.3),(.75,.3)]}
    def write(place,size):
        for k,sign in enumerate('M214'):
            limb([(place((k*1.0-1.85+x)*size,(y-.5)*size),size*.075) for x,y in strokes[sign]],'2b3036',4)
    for s in (-1,1):write(lambda x,y:(s*(SPAN+.047),-1.49+s*x,.10+y),.082)
    write(lambda x,y:(.198*sin(x/.198),-1.27+y,.198*cos(x/.198)),.062)
    # Four cylinders round the crankcase.
    limb([((0,-1.46,0),.125),((0,-1.60,0),.115),((0,-1.70,0),.085),((0,-1.80,0),.045)],engine,14)
    for k in range(4):
        d=Vector((sin(k*pi/2),0,cos(k*pi/2)));o=Vector((0,-1.60,0))
        limb([(o+d*r,w) for r,w in ((.09,.050),(.12,.050),(.125,.066),(.14,.066),(.145,.050),(.16,.050),(.165,.066),(.18,.066),(.185,.050),(.215,.045))],engine,10)
    start(name+'Propeller',(0,-1.84,0))
    limb([((0,-1.78,0),.070),((0,-1.84,0),.078),((0,-1.90,0),.062),((0,-1.95,0),.036),((0,-1.985,0),.004)],light,14)
    for s in (-1,1):
        def f(u,v):
            w=.052*(.55+1.5*u-1.75*u**3)*(2*v-1);t=1.0-.72*u
            return (s*w*cos(t),-1.84+w*sin(t),s*(.05+.47*u))
        for turn in (0,1):drape((lambda u,v:f(u,1-v)) if turn else f,8,2,blade)
EYE,HAZARD='ff4a34','f0a02c'
drone('Shahed','7f878e','8f979d','5d656c','4b535b','434a51','7c848c')
drone('HeavyShahed','535d66','616c75','2e353b',HAZARD,'2d3338','4d565e')
def bomb(x,y,z):
    limb([((x,y,z+.02),.026),((x,y,z-.04),.066),((x,y,z-.20),.076),((x,y,z-.30),.042),((x,y,z-.34),.008)],['59643f',HAZARD,'59643f','59643f'],12)
    for k in range(4):a=k*pi/2+pi/4;limb([((x+.02*cos(a),y+.02*sin(a),z+.0),.016),((x+.075*cos(a),y+.075*sin(a),z+.09),.010)],GUN,4)
start('DroneBomb');bomb(0,0,.15)
start('Bolt') # shot by a crossbow; it flies towards +Y
limb([((0,-.24,0),.014),((0,.20,0),.014)],'b99b6c',6);limb([((0,.18,0),.030),((0,.34,0),.002)],STEELl,6)
for t in (0,pi/2,pi):drape(lambda u,v:(cos(t)*.055*(u*2-1),-.24+.13*v,sin(t)*.055*(u*2-1)),2,1,'d9d2c2')

assert all(len(m[2])<65536 for m in parts)
for name in ('Shahed','HeavyShahed','DroneBomb','Bolt','Standard'):soft.update(occlusion(name,.42))
save(root/'Assets/Resources/Armies.bytes',['Shahed','HeavyShahed','Drone','Bolt','Standard'])
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Armies.blend'))
