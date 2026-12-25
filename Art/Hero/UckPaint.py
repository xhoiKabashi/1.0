"""The five men of Skuadra e Lirisë, stage 2: join the parts, unwrap them and paint them.

blender -b -P Art/Hero/UckPaint.py -- Leader       (or Rifleman, Veteran, Scout, Recon)

Reads   Library/Hero/Uck<name>Parts.blend and Art/Flag/al.svg
Writes  Library/Hero/Uck<name>.blend and Assets/StreamingAssets/Hero/Uck<name>{Albedo,Normal,Mask}.png

Art/Source/Uck-sheet.jpg shows each man only 200 pixels high, too few to lay on him. The colours
are taken from it and everything is painted here. The badges carry the eagle of the flag, as on
the castle's defenders, and no letters: the game is streamed. Keep it so.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path += [str(Path.cwd() / 'Art/Hero'), str(Path.cwd() / 'Art')]
import Sheet
Sheet.SIZE = 1024
from Soldier import *
import Soldier
from Flag import eagle

Soldier.SOFT = 512              # they stand far away

who = next(n for n in ('Leader', 'Rifleman', 'Veteran', 'Scout', 'Recon') if n in sys.argv)
name = 'Uck' + who
fighter = who != 'Rifleman'
SKIN = {'Leader': (.70, .49, .38), 'Rifleman': (.79, .58, .47), 'Veteran': (.72, .50, .40), 'Scout': (.76, .55, .44), 'Recon': (.68, .48, .36)}[who]
HAIR = {'Leader': (.13, .095, .075), 'Rifleman': (.25, .15, .09), 'Veteran': (.40, .385, .37), 'Scout': (.14, .10, .08), 'Recon': (.09, .07, .06)}[who]


def bird(u, v):
    """Is the point inside the eagle of the flag, in a circle of radius 1?"""
    out = np.zeros(len(u), bool)
    for outline, holes in eagle(Path.cwd()):
        for k, loop in enumerate([outline, *holes]):
            odd = np.zeros(len(u), bool)
            for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
                if y0 != y1:
                    odd ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
            mine = odd if k == 0 else mine & ~odd
        out |= mine
    return out


W, E = ARMS['Uck'][-1], ARMS['Uck'][ELBOW]
pieces = (('Vest', 8, 1.15), ('Gear', 5, .9), ('Rifle', 4, 1.1)) + ((('Holster', 9, .9),) if fighter else ())
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
crisp(me, 4)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, gun, belt, vest, holster = (t.part == i for i in (0, 1, 2, 4, 5, 8, 9))
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 318, 350, 400, 430], [112, 112, 106, 108, 120, 170]))
trunk = cloth & ~arm & (row < 556)
leg = cloth & ~arm & ~trunk
boot = leg & (row > 859)
along, across, ahead, *_ = Limb('Uck').at(ax, y, z)

# ----------------------------------------------------------------------- cloth
P = t.P + 9 * np.stack([noise(t.P + d, .035) for d in (0., 40., 80.)], 1)
blob = lambda f, d: noise(P * np.array([1, 1, 1.7]) + d, f) * .72 + noise(P * np.array([1, 1, 1.5]) + d, f * 2.6) * .28


def camouflage():
    c = t.tone(.50, .48, .33, .22)
    c = put(c, t.tone(.33, .355, .22, .25), blob(.030, 11) > .50)
    c = put(c, t.tone(.355, .265, .18, .25), blob(.033, 200) > .56)
    return put(c, t.tone(.155, .165, .115, .3), blob(.040, 400) > .635)


camo, sage = camouflage(), t.tone(.435, .455, .335, .26)
plain = who in ('Leader', 'Scout')
shirt = sage if plain else camo
col = np.where((trunk | arm)[:, None], shirt, camo)
seam = lambda k, c=.62: np.where(k[:, None], col * c, col)
front = nz > .15
col = seam(trunk & front & (np.abs(x + 7) < 1.1) & (row > 210))
u = ax - 55
col = seam(trunk & front & ((np.abs(np.abs(u) - 24) < 1) & (row > 261) & (row < 330) | (np.abs(row - 282 + np.abs(u) * .16) < 1.1) & (np.abs(u) < 25) | (np.abs(row - 330) < 1) & (np.abs(u) < 25)))
u = ax - 68 - (row - 480) * .10
col = seam(trunk & front & ((np.abs(np.abs(u) - 31) < 1.1) & (row > 439) & (row < 527) | (np.abs(row - 462 + u * .16) < 1.2) & (np.abs(u) < 32)))
col = seam(leg & (ax > 84) & (np.abs(nx) > .4) & ((np.abs(row - 655) < 1.3) | (np.abs(row - 707) < 1.2)) & (z > -34) & (z < 28))
col = seam((trunk & (np.abs(row - 543) < .9)) | leg & (np.abs(row - 845) < 1.3))
web = t.tone(.115, .118, .115, .35) * (.88 + .18 * (np.sin(row * 2.2) > 0))[:, None]
black = t.tone(.105, .108, .108, .4)
olive = t.tone(.345, .335, .215, .35)
kit = black if fighter else olive
col = put(col, (web if fighter else olive * .9), trunk & (np.abs(row - 409) < 14))
if fighter:
    pads = leg & (nz > .05) & (((ax - 63) / 41) ** 2 + ((row - 738) / 48) ** 2 < 1.02)
    straps = leg & ((np.abs(row - 716) < 6.5) | (np.abs(row - 762) < 6.5))
    slant = row - .22 * x
    straps |= leg & (x < 0) & ((np.abs(slant - 642) < 8.5) | (np.abs(slant - 690) < 8.5))
    col = put(col, web, straps)
    col = put(col, t.tone(.205, .21, .215, .3) * (.9 + .2 * ease(20, 45, np.hypot(ax - 63, row - 738)))[:, None], pads)
hide = t.tone(.105, .10, .10, .4) if who == 'Rifleman' else t.tone(.285, .215, .16, .45)
col = put(col, hide, boot)
col = put(col, hide * .55, boot & (nz > .3) & (np.abs(ax - 66) < 12) & (np.sin(row * .55) < -.2) & (row < 925))
col = put(col, t.tone(.085, .08, .075), leg & (row > 975))
throat = cloth & (row < 236) & (np.hypot(ax, z + 3) < 40.5)
undershirt = throat & (row > 192)
skin = t.tone(*SKIN, .16)
col = put(col, skin * .84, throat)
col = put(col, t.tone(.16, .17, .13), undershirt)

# The badge on the arms: red with a black edge and the black eagle
u, v = ahead / 18., (69 - along) / 21.
badge = arm & (across > 2) & (np.abs(u) < 1) & (np.abs(v) < 1 - .16 * np.abs(u) * (v < 0))
red = t.tone(.66, .085, .085, .2)
col = put(col, t.tone(.08, .07, .07), badge)
inside = badge & (np.abs(u) < .86) & (np.abs(v) < .86)
col = put(col, red, inside)
k = inside.copy()
k[k] = bird(u[k] * 18 / 14.5, v[k] * 21 / 14.5)
col = put(col, t.tone(.05, .045, .05), k)

# ------------------------------------------------------------------------ gear
webbing = kit * (.90 + .16 * (np.sin(row * .74) > .2) * (nz < 0))[:, None]
col = put(col, webbing, vest | belt | holster)
if who == 'Veteran':
    col = put(col, t.tone(.22, .23, .23) * .8, vest & (np.abs(x) < 3) & (nz > .3) & (row < 388))
gloved = hand & (who in ('Scout', 'Recon'))
fist, bare = fists(t, hand, 'Uck', shirt * .55)
fist = np.where(bare[:, None], fist * np.array(SKIN) / np.array([.76, .53, .42]), fist)
col = put(col, fist, hand)
if gloved.any():
    wrist = np.array([W[0], Y(W[1]), W[2]], float)
    d = wrist - np.array([E[0], Y(E[1]), E[2]])
    far = (np.stack([ax, y, z], 1) - wrist) @ (d / np.linalg.norm(d))
    glove = bare & ((far < 58) | (who == 'Scout'))          # the other one has cut off the fingers
    col = put(col, t.tone(.12, .125, .12, .5) * (.55 + .45 * t.AO)[:, None], glove)
    bare &= ~glove
wear = ease(.4, .8, noise(t.P, .7)) * .5
for kind, c in {0: mix(t.tone(.15, .155, .165), t.tone(.38, .38, .39), wear * .5), 1: t.wood(.47, .25, .13), 2: t.tone(.075, .07, .065), 3: t.tone(.56, .56, .56)}.items():
    col = put(col, c, gun & (t.stuff == kind))

# ------------------------------------------------------------------------ face
tilt = row + .16 * z
oval = lambda a, b, c=0: ((ax / a) ** 2.1 + (np.abs(z - c) / b) ** 2.1) ** (1 / 2.1)
face = head & (nz > -.2) & (z > 8)
soft = lambda px, r, w, h: np.exp(-((ax - px) / w) ** 2 - ((row - r) / h) ** 2)
c = skin * (1 - .12 * soft(19, 113, 13, 8) * face)[:, None]
c = c * (1 + .10 * soft(26, 131, 10, 9) * face)[:, None]                                    # cheekbones
c = mix(c, t.tone(.72, .36, .29), .28 * (soft(27, 136, 12, 11) + soft(0, 133, 7, 7)) * face)
stubble = {'Leader': 0, 'Rifleman': .05, 'Veteran': .22, 'Scout': .26, 'Recon': .16}[who]
jaw = ease(140, 150, row + .25 * (z < 40) * (40 - z) * .3) * (1 - ease(180, 192, row)) * (z > 6)
c = mix(c, t.tone(.30, .25, .22), stubble * jaw * head)
hair_ = np.array(HAIR, np.float32) * (.62 + .76 * noise(t.P * np.array([1, 1, .3]), .95))[:, None]
line = np.interp(z, [-6, 10, 36, 52, 66], [196, 118, 142, 143, 142])
lips = face & (ax < 14.5 - 1.1 * np.abs(row - 153)) & (np.abs(row - 153) < 5)
if who == 'Leader':
    c = mix(c, hair_, ease(-3, 4, row - line + 4 * (noise(t.P, .5) - .5)) * (1 - ease(184, 194, row)) * ease(-8, 2, z) * ~lips)
if who in ('Leader', 'Veteran'):
    c = mix(c, hair_, face & (np.abs(row - 146 - .012 * ax ** 2) < 4.8) & (ax < 22) & (z > 50))
c = mix(c, t.tone(.60, .31, .27), lips * .75)
c = np.where((face & (ax < 12) & (np.abs(row - 153) < .8))[:, None], c * .45, c)
c = np.where((face & (np.hypot((ax - 5) / 3.2, (row - 138) / 1.9) < 1) & (nu < .2))[:, None], c * .35, c)
# Brows, then the eyes: white, iris, pupil and a dark upper lid
c = mix(c, hair_, .75 * (face & (z > 30) & (np.abs(row - 102.5 + .03 * (ax - 14) - .010 * (ax - 20) ** 2) < 2.1 - .05 * np.abs(ax - 17)) & (ax > 6) & (ax < 33)))
eye = face & (z > 40) & (((ax - 19) / 9.2) ** 2 + ((row - 113.6) / 3.9) ** 2 < 1)
c = put(c, t.tone(.64, .61, .57, .1), eye)
iris = eye & (np.hypot(ax - 18.6, row - 113) < 4)
c = put(c, t.tone(.22, .15, .10, .3), iris)
c = put(c, t.tone(.03, .03, .03), eye & (np.hypot(ax - 18.6, row - 113) < 1.9))
c = put(c, t.tone(.13, .09, .08), face & (z > 40) & (np.abs(row - 110 - .045 * (ax - 19) ** 2) < 1.1) & (np.abs(ax - 19) < 10))
fringe = z < np.interp(row, [90, 118, 132, 150], [44, 36, 4, -14])
ear = (ax > 40) & (np.abs(z - 8) < 11) & (row > 112)
c = put(c, hair_, fringe & (row > 78) & (row < 149) & ~ear)

# ---------------------------------------------------------------------- headgear
if who in ('Leader', 'Veteran'):
    band_ = (np.abs(tilt - 95) < 9) & (oval(46.5, 58, 2) > .955)
    lean = np.radians(20)
    px, py = (x + 11) * np.cos(lean) + (row - 77) * np.sin(lean), (row - 77) * np.cos(lean) - (x + 11) * np.sin(lean)
    hat = band_ | (tilt < 87) | (np.sqrt((px / 64) ** 2 + (z / 68) ** 2 + (py / 18) ** 2) < 1.14) & (tilt < 96)
    felt = t.tone(.105, .108, .115, .3) if who == 'Leader' else t.tone(.50, .065, .075, .3)
    felt = put(felt, t.tone(.07, .065, .065), band_ & (tilt > 88))
    u, v = (x - 19) / 10.5, (77 - row) / 12.
    disc = hat & (nz > .2) & (z > 44) & (np.hypot(u, v) < 1)
    felt = put(felt, t.tone(.70, .56, .27) if who == 'Veteran' else red, disc)
    disc &= np.hypot(u, v) < .84
    felt = put(felt, red, disc)
    disc[disc] = bird(u[disc] / .78, v[disc] * 12 / 10.5 / .78)
    felt = put(felt, t.tone(.05, .045, .05), disc)
elif who == 'Rifleman':
    q = np.sqrt((x / 45) ** 2 + ((z - 32) / 63) ** 2)
    peak = (z > 33) & (q > .78) & (np.abs(row - 91.5 - .20 * (z - 55) - .006 * x ** 2) < 5) & (oval(47.5, 58.5, 1) > .96)
    hat = (tilt < 104) & (oval(47.5, 58.5, 1) > .955) | (tilt < 80) | peak | (z > 20) & (row < 97)
    felt = np.where((np.abs(tilt - 87.5) < .9)[:, None], camo * .6, camo)
    felt = put(felt, camo * .5, peak & (nu < -.3))
elif who == 'Scout':
    hat = (tilt < 81) | (tilt < 103.5) & (oval(50.5, 62) > .93)
    felt = t.tone(.125, .13, .135, .3) * (.86 + .22 * np.sin(np.arctan2(x, z) * 44))[:, None]
else:
    hat = (tilt < 103.5) & (np.sqrt((x / 47) ** 2 + ((z - 1) / 58.5) ** 2 + ((row - 92) / 46) ** 2) > .95) | (z < -53) & (row > 96) & (row < 184) & (np.hypot(ax - 11, z + 66) < 24)
    felt = t.tone(.205, .215, .20, .3) * (.93 + .07 * np.sin(tilt * .5 + ax * .05))[:, None]
hat &= head
col = put(col, put(c, felt, hat), head)
print('painted', clock())

# --------------------------------------------------------------------- materials
flesh = bare | (throat & ~undershirt) | (head & ~hat)
gloss = np.where(boot, .42, np.where(vest | belt | holster, .20, .10)) + .15 * flesh
if fighter:
    gloss = np.where(pads, .42, gloss)
gloss = np.where(eye & head, .75, np.where(gun, np.where(t.stuff == 1, .46, .60), gloss))
metal = np.where(gun & ((t.stuff == 0) | (t.stuff == 3)), .8, 0.)
gain = np.where(flesh, 1.10, np.where(gun & (t.stuff == 0), 2.2, 1.0))
fine = np.where(gun, .05, np.where(boot, .15, np.where(flesh, .10, .34)))
finish(name, t, col, np.zeros((len(x), 3)), metal, gloss, gain, fine)
