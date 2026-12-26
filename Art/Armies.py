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
pennon('Serb','edge','4a5058','8e2f38',STEEL);pennon('Greek','edge','2f4f86','d9b45a');pennon('Italian','edge','3f6240','2a2f2c')
pennon('Nazi','edge','4a504e','23242a',STEEL);pennon('Roman','square',VIOLET,VIOLETd)
wear(0)

# The drones. Forward is +Y; the origin hangs in the middle of the hull. Valley.Actor puts a rotor on
# each arm and spins it.
SHELL,SHELLl,HAZARD,EYE='4a525c','707a86','f0a02c','ff4a34'
def hub(x,y,z):
    limb([((x,y,z-.10),.050),((x,y,z+.02),.055)],BLACK,10);limb([((x,y,z-.03),.060),((x,y,z-.015),.060)],HAZARD,10)
start('ScoutBody') # a racing quadcopter with a warhead strapped under it
tube([(0,-.02,-.085,.12,.30),(0,0,-.05,.17,.37),(0,0,.03,.17,.37),(0,-.02,.085,.11,.28),(0,-.04,.10,.05,.16)],[SHELL,SHELL,SHELLl,SHELLl],20)
for sx in (-1,1):
    for sy in (-1,1):limb([((sx*.08,sy*.15,0),.056),((sx*.56,sy*.52,.03),.040)],HAZARD,8);hub(sx*.56,sy*.52,.06)
    ball(sx*.40,-.38,.055,.03,EYE if sx<0 else '58d06a',n=8)
tube([(0,-.08,.095,.085,.17),(0,-.08,.175,.080,.16)],'2c3138',4);limb([((0,-.18,.18),.014),((0,-.32,.42),.006)],BLACK,5)
ball(0,.345,.0,.085,BLACK,.07,.085,14);ball(0,.40,.0,.045,EYE,.03,.045,12)
limb([((0,-.40,-.16),.028),((0,-.28,-.16),.032),((0,-.02,-.16),.036),((0,.06,-.16),.075),((0,.22,-.16),.082),((0,.46,-.155),.016),((0,.50,-.155),.012)],['59643f']*4+['6d7a4c',BRASS],14)
for sx in (-1,0,1):limb([((sx*.05,-.40,-.16),.012),((sx*.13,-.46,-.16 if sx else -.05),.006)],'59643f',4)
for t in (-.18,.02):limb([((0,t,-.16),.050),((0,t+.03,-.16),.050)],HAZARD,10)
start('ScoutRotor')
def blades(n,r,w):
    limb([((0,0,.0),.032),((0,0,.035),.022)],HAZARD,8)
    for k in range(n):
        a=k*2*pi/n
        def f(u,v):
            q=.03+(r-.03)*u;h=(v-.5)*w*(1.1-.55*u);return (cos(a)*q-sin(a)*h,sin(a)*q+cos(a)*h,.02+h*.28)
        drape(lambda u,v:f(u,1-v),6,2,lambda u,v:HAZARD if u>.84 else 'b9c1c9')
blades(3,.40,.085)
start('BomberBody') # a heavy six-armed carrier: skids, battery case, and a rack of bombs
tube([(0,0,-.16,.26,.36),(0,0,-.11,.33,.45),(0,0,.05,.33,.45),(0,0,.13,.25,.36),(0,0,.16,.12,.18)],['59643f','59643f','6d7a4c','6d7a4c'],24)
tube([(0,-.05,.15,.20,.27),(0,-.05,.27,.18,.25)],'2c3138',4);limb([((0,.10,.20),.018),((0,.10,.52),.010)],BLACK,6);ball(0,.10,.55,.055,IVORY,.055,.03,12)
for k in range(6):
    a=k*pi/3+pi/6;x,y=.98*sin(a),.98*cos(a)
    limb([((.24*sin(a),.30*cos(a),0),.062),((x,y,.05),.040)],'59643f',10);hub(x,y,.09)
    limb([((x*.62,y*.62,.03),.058),((x*.68,y*.68,.032),.058)],HAZARD,10)
for s in (-1,1):
    for y in (-.26,.26):limb([((s*.22,y,-.10),.026),((s*.40,y*1.1,-.52),.020)],GUN,7)
    limb([((s*.40,-.46,-.52),.024),((s*.40,.46,-.52),.024)],GUN,8)
    ball(s*.20,.40,.03,.035,EYE,n=8)
ball(0,.42,-.12,.105,BLACK,n=14);ball(0,.50,-.14,.055,'7fc4ff',.03,.055,12)
def bomb(x,y,z):
    limb([((x,y,z+.02),.026),((x,y,z-.04),.066),((x,y,z-.20),.076),((x,y,z-.30),.042),((x,y,z-.34),.008)],['59643f',HAZARD,'59643f','59643f'],12)
    for k in range(4):a=k*pi/2+pi/4;limb([((x+.02*cos(a),y+.02*sin(a),z+.0),.016),((x+.075*cos(a),y+.075*sin(a),z+.09),.010)],GUN,4)
for x in (-.15,.15):
    for y in (-.17,.17):bomb(x,y,-.20)
start('BomberRotor');blades(2,.46,.11)
start('DroneBomb');bomb(0,0,.15)
start('Bolt') # shot by a crossbow; it flies towards +Y
limb([((0,-.24,0),.014),((0,.20,0),.014)],'b99b6c',6);limb([((0,.18,0),.030),((0,.34,0),.002)],STEELl,6)
for t in (0,pi/2,pi):drape(lambda u,v:(cos(t)*.055*(u*2-1),-.24+.13*v,sin(t)*.055*(u*2-1)),2,1,'d9d2c2')

assert all(len(m[2])<65536 for m in parts)
for name in ('ScoutBody','ScoutRotor','BomberBody','BomberRotor','DroneBomb','Bolt','Standard'):soft.update(occlusion(name,.42))
save(root/'Assets/Resources/Armies.bytes',['Scout','Bomber','Drone','Bolt','Standard'])
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Art/Armies.blend'))
