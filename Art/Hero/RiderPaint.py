"""The Albanian horseman, stage 2: join the parts, unwrap them and lay the model sheet on them.

blender -b -P Art/Hero/RiderPaint.py

Reads   Library/Hero/RiderParts.blend, Art/Source/Rider-sheet.jpg and the eagle in Art/Flag
Writes  Library/Hero/Rider.blend and Assets/StreamingAssets/Hero/Rider{Albedo,Normal,Mask}.png

On the sheet the cape hides his back, and an arm, the sabre and its scabbard hide his left side. There he is
painted here: steel, mail, cloth and leather with the tones of the drawing.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
import RiderSculpt as made
from Sheet import eagle_over
from WallSculpt import sweep

name = 'Rider'
W, E = ARMS[name][-1], ARMS[name][ELBOW]
PARTS = (('Cape', 3, 1.05), ('Sabre', 4, 1.2), ('Gear', 5, 1.1), ('Lance', 6, .7), ('Flag', 7, 1.1), ('Brooch', 8, 1.4), ('Case', 9, 1.), ('Pauldrons', 10, 1.15), ('Hilt', 11, 1.))
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), PARTS)
for k in (4, 6, 8, 11):
    crisp(me, k)
flat, _ = views(name, GROUND[name], VIEWS[name], SCALE, None, -1)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
body, head, hand, caped, sabre, gear, lance, flag, brooch, case, plates, hilt = (t.part == i for i in range(12))

# ------------------------------------------------------------- which layer is it
trunk_, over, limb, along, across, ahead, rad = made.under(t)
wide = np.hypot(across, ahead)
arm = body & (row < 505) & (ax > np.interp(row, [170, 200, 240, 318, 350, 400, 430], [96, 106, 104, 106, 112, 122, 170]))
top, low, way = made.mantle_rows(t, row, ax)
neck = np.hypot(x, z + 2) - 34
mantle = body & (row > top - 7) & (row < low + 7) & (ax < 125) & (np.minimum(over, neck - 6) > 5.5)
arm &= ~mantle
trunk = body & ~arm & ~mantle & (row < 474)
throat = trunk & (row < 240) & (neck < 3.2)
collar = trunk & ~throat & (row < 234) & (neck < 22) & (ax < 58)
armour = trunk & ~throat & ~collar & (row < 412) & (trunk_ > 2.2) & (ax < made.arm_hole(row) + 3)
sash = trunk & (row > 405) & (trunk_ > 1.5) & ~armour
belt = sash & (trunk_ > 10.8)
mail = trunk & ~throat & ~collar & ~armour & ~sash
skirt_ = sweep(t, made.SKIRT, 2.3)
split = np.where(z > 0, np.interp(row, *made.GAP), np.interp(row, [462, 540, 692], [-4, 4, 14])) - ax
low_part = body & ~arm & ~trunk & ~mantle
skirts = low_part & (row < 694) & (skirt_ > -4)
hoops = skirts & (row < 609) & (skirt_ > 2.2)
hem = skirts & ~hoops & ((row > 656) | (split > -8) & (z > 0))
rings = skirts & ~hoops & ~hem
leg = low_part & ~skirts
boot = leg & (row > 765)
bend, wrist = limb.s[ELBOW], limb.s[-1]
bracer = arm & (along > bend + 4) & (np.cos(np.arctan2(ahead, across) - .2) > .06) & (wide > np.interp(along, [bend + 4, bend + 44, wrist - 21, wrist + 4], [33.5, 33.0, 21.5, 23]))
cuffed = arm & ~bracer & (along > bend + 12)
strap = arm & (np.abs(along - 91) < 8.5) & (wide > np.minimum(rad, 40) + .4)
sleeve = arm & ~bracer & ~cuffed & ~strap

# ---------------------------------------------------------------------- project
fx = np.where(trunk, np.clip(x, -90, 90), x)
fx = np.where(skirts, -np.minimum(ax, 118), fx)                                  # the sabre hides his left thigh
fx = np.where(leg, np.sign(x) * np.clip(ax, np.interp(row, [585, 620, 650, 700, 764, 800, 850, 900, 988], [4, 14, 22, 38, 42, 44, 53, 61, 66]),
                                        np.interp(row, [500, 700, 764, 825, 840, 900, 940, 965], [104, 110, 116, 116, 104, 104, 108, 132])), fx)
fx = np.where(mantle, np.clip(x, -104, 104), fx)
fx, fr, _ = unrolled(t, name, arm | plates, fx, np.minimum(row, 978.))
ws = np.where(leg & (nx * np.sign(x) > 0) & (row > 700), ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(head, ease(.55, .82, np.abs(nx)) * (1 - ease(50, 62, z)) * 30, ws)
ws = np.where(plates, ease(.45, .75, nx * np.sign(x)) * 30, ws)
fx = np.where(caped, x / np.interp(row, *made.CAPE_WIDE) * np.interp(row, [200, 400, 610, 706], [113, 133, 156, 156]) * .97, fx)
view = Projection(t, flat, fx, fr, ws, np.where(caped, -1., nz))
col, drawn = view.col, np.ones(len(x))


def paint(k, own, amount=1.):
    """Paint own over the drawing at the places k."""
    global col, drawn
    k = np.clip(k * amount, 0, 1).astype(np.float32)
    col, drawn = mix(col, own, k), drawn * (1 - k)


shade = (.62 + .42 * t.AO)[:, None]
steel, dull = t.tone(.50, .505, .51, .4), t.tone(.40, .40, .41, .3)
red, wine, leather = t.tone(.545, .125, .125, .3), t.tone(.44, .095, .10, .3), t.tone(.345, .21, .145, .4)
brown, dark, gold = t.tone(.34, .185, .155, .3), t.tone(.185, .178, .165, .3), t.tone(.66, .515, .275, .35)
skin = t.tone(.79, .56, .43, .16)
turn = np.arctan2(x, z)


def woven(u, v):
    """Rings of mail: rows of links, each shifted by half a link. u and v run across and down in sheet units."""
    a, b = u / 6.2, v / 4.6
    a = a + .5 * (np.floor(b) % 2)
    d = np.hypot((a % 1 - .5) * 1.1, (b % 1 - .5))
    return .56 + .70 * band(d, .22, .46, .09)


links = woven(np.where(arm, np.arctan2(ahead, across) * 34, turn * 100), np.where(arm, along, row))
steel_mail = t.tone(.43, .43, .435, .25) * links[:, None]
side_on = 1 - ease(.42, .62, np.abs(nz))
behind = ease(.10, -.10, nz)

# What the sheet hides or shows from too flat an angle
paint(mail, steel_mail * shade)
paint(armour, steel * shade, np.maximum.reduce([side_on, behind, ease(80, 90, ax)]))
paint(armour & (np.abs(z - 4) < 18) & (np.abs((row - 338 + 12) % 24 - 12) < 5) & (row > 330) & (row < 392) & (trunk_ > 8), leather)
paint(collar, t.tone(.27, .265, .265), np.maximum(side_on, behind))
paint(sash, red * (.72 + .3 * np.sin(row * .55 + 1.4 * np.sin(turn * 2)))[:, None] * shade, np.maximum.reduce([side_on, behind, ease(20, 40, x), ease(-30, -45, x)]))
paint(belt, leather * shade, np.maximum.reduce([side_on, behind, ease(20, 40, x), ease(-30, -45, x)]))
step = (row - 470) / 27.5
part_of = step - np.clip(np.floor(step), 0, 4)
plate_tone = steel * (.60 + .46 * part_of)[:, None] * (1 - .45 * band(part_of, -.05, .07, .03))[:, None]
strip = np.abs(x + 63) < 17                                                       # the hanging belt is a piece of its own
paint(hoops, plate_tone, np.maximum.reduce([side_on, behind, ease(108, 116, ax), ease(20, 14, np.abs(ax - 63)) * (row < 575), ease(484, 474, row)]))
paint(hoops & (skirt_ < 1), plate_tone * .5)
paint(rings, steel_mail * .92 * shade, np.maximum.reduce([.35 + 0 * x, side_on, behind]))
paint(hem, brown * shade, np.maximum.reduce([.3 + 0 * x, side_on, behind]))
trouser = leg & ~boot
paint(trouser, dark * shade, np.maximum.reduce([.35 + 0 * x, side_on, ease(702, 690, row), ease(-.2, -.5, nx * np.sign(x))]))
hide = t.tone(.37, .245, .18, .4) * shade
paint(boot, hide, np.maximum(.25, ease(-.2, -.5, nx * np.sign(x))))
paint(boot & (np.abs(row - 942 + .12 * (z + 10)) < 5.5), leather * .8)
spur = boot & (z < -52) & (row > 924) & (row < 952) & (np.abs(ax - 79) < 14)
paint(spur, t.tone(.6, .6, .6))
paint(leg & (row > 977), t.tone(.13, .10, .08))
paint(mantle, red * (.70 + .32 * np.sin(way * 13 + .9 * np.sin(turn * 2 + .8) + .02 * x + 1.2))[:, None] * shade, np.maximum.reduce([.25 + 0 * x, side_on, behind, ease(94, 106, ax)]))
paint(throat, skin * .72)

# Arms and shoulder plates
paint(sleeve, steel_mail * shade, np.maximum.reduce([.45 + 0 * x, side_on, ease(74, 60, along)]))
paint(strap, leather, .6)
paint(bracer, steel * shade, .35)
paint(cuffed, leather * .9 * shade, .6)
pale = ease(.62, .72, col.min(1)) * 1.
paint(arm | plates, steel * shade, pale)
lame = np.maximum.reduce([band(along + .0030 * (z + 18) ** 2, k - 4, k + 3, 1) for k in (32, 48, 64, 80)])
reddish = ease(.10, .18, col[:, 0] - col[:, 2])
paint(plates, steel * shade * (1 - .35 * lame)[:, None], np.maximum.reduce([.55 + 0 * x, reddish, ease(.55, .8, nu), ease(.0, -.3, nx * np.sign(x))]))

# ------------------------------------------------------------------------ head
helmet = head & ((row < 90) | (row < 114.5) & (np.hypot(x, z - 9) > 45))
nasal = head & (z > 66) & (row > 90) & (row < 153) & (ax < 11) & (z > np.interp(row, [92, 112, 150], [66, 68.5, 76.5]))
cross = helmet & ((ax < 9.5) | (np.abs(z - 9) < 9.5) & (row < 92))
rim = helmet & (row > 87.5)
hood = head & ~helmet & ~nasal & (sweep(t, made.HOOD, 2.2) > -7.8) & (np.hypot(x, z + 2) > 34.5) & (row < 226) & ((z < 17) | (row > 200) | (ax > np.interp(row, [104, 150, 190], [38, 37, 42])))
face = head & ~helmet & ~nasal & ~hood
chased = .74 + .34 * noise(t.P, .42)
paint(helmet, steel * 1.02 * (.9 + .12 * nu)[:, None], np.maximum(.45, pale))
paint(cross | rim | nasal, gold * (chased * (1 - .4 * (np.abs(row - 101) > 8.5) * rim))[:, None], np.where(nasal, .8, .6))
paint(hood, t.tone(.42, .42, .425, .25) * (woven(turn * 56, row) * (.55 + .5 * t.AO))[:, None], .5)
paint(face, skin * (.45 + .6 * t.AO)[:, None], np.maximum.reduce([.12 + 0 * x, ease(196, 204, row), ease(9, 5.5, ax) * (row < 152), ease(27, 34, ax), pale]))
strands = .6 + .7 * noise(t.P * np.array([1., 1., .3]), .8)
tash = face & (np.abs(row - np.interp(ax, [0, 10, 20, 29, 35], [154, 155.5, 160, 160.5, 155])) < np.interp(ax, [0, 10, 20, 29, 36], [4.5, 6, 5.6, 3.8, 2])) & (ax < 37) & (z > 40)
paint(tash, np.array([.15, .10, .075], np.float32) * strands[:, None], .8)
eye = face & (np.hypot(ax - 19, row - 122.3) < 4) & (z > 40)
paint(eye, np.array([.10, .065, .045], np.float32) * np.ones((len(x), 1), np.float32), .55)

# ------------------------------------------------------------- cape, flag, gear
u = x / np.interp(row, *made.CAPE_WIDE)
end = made.CAPE_HEM - (made.CAPE_HEM - made.CAPE_SIDE) * np.minimum(np.abs(u), 1) ** 1.7
border = caped & ((np.abs(u) > .925) | (row > end - 17))
line = caped & ((np.abs(np.abs(u) - .925) < .009) | (np.abs(row - end + 17) < 1.5))
yellow = ease(.02, .10, col[:, 1] - col[:, 2]) * ease(.25, .40, col[:, 1])        # its border on the sheet lies a little beside mine
paint(caped, red * (.62 + .45 * t.AO)[:, None], np.maximum.reduce([yellow * (np.abs(u) > .74), ease(214, 204, row), ease(.80, .88, np.abs(u)), ease(end - 60, end - 36, row) * (np.abs(u) > .3)]))
paint(border, gold * (.88 + .22 * (np.sin(row * .8 + x * .3) * np.sin(x * .8 - row * .3) > 0))[:, None])
paint(line, gold * .45)
mid = sum(made.FLAG[:2]) / 2
paint(flag, red * (.86 + .12 * np.sin(y * .07))[:, None])
paint(flag & eagle_over((y + 72) / 34, (z - mid) / 34), t.tone(.06, .055, .055))
metal_piece = sabre | lance | hilt
kinds = {STEEL: t.tone(.66, .67, .68, .25), WOOD: t.wood(.42, .27, .175), BRIGHT: gold}
for k, c in kinds.items():
    paint((metal_piece | brooch) & (t.stuff == k), c * (.55 + .5 * t.AO)[:, None] if k == BRIGHT else c)
paint(metal_piece & (t.stuff == WOOD) & ~lance, t.wood(.28, .165, .11))
paint(gear, leather * shade)
buckle = gear & (np.abs(x - 2) < 17) & (np.abs(row - 438) < 15)
tag_ = gear & (np.abs(x + 62) < 13) & (row > 538)
paint(buckle | tag_, gold)
chape = case & ((row > 740) | (row < 502) | (np.abs(row - 540) < 7) | (np.abs(row - 588) < 7))
paint(case, t.tone(.30, .185, .135, .35) * shade)
paint(chape, gold * .92)
fist, bare = fists(t, hand, name, leather)
paint(hand, fist)
print('painted', clock())

# --------------------------------------------------------------------- materials
plate = armour | hoops | bracer | plates | (helmet & ~cross & ~rim) | spur
chain_ = mail | rings | sleeve | hood
gilt = cross | rim | nasal | brooch | buckle | tag_ | chape
iron = metal_piece & (t.stuff == STEEL)
flesh = bare | throat | (face & ~tash)
hides = boot | belt | gear | case | cuffed | strap | hem
metal = np.select([gilt, iron, plate, chain_], [.62, .72, .58, .36], 0.)
gloss = np.select([gilt, iron, plate, chain_, hides, flesh], [.55, .62, .58, .46, .36, .30], .13)
gain = np.select([iron, plate, chain_, flesh], [1.35, 1.5, 1.4, 1.1], 1.05)
links_ = chain_ & (drawn < .8)
relief_ = view.slopes() * (drawn * np.where(chain_, 2.2, np.where(plate, .9, np.where(flesh, .8, 1.4))))[:, None] * (~(hand | metal_piece | caped | flag | brooch | gear | case))[:, None]
fine = np.select([metal_piece | brooch | plate, hides, flesh, caped | flag, links_], [.05, .14, .1, .3, .5], .24)
finish(name, t, np.clip(col, 0, 1), np.clip(relief_, -.8, .8), metal, gloss, gain, fine)
