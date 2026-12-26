"""The German soldier, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/NaziPaint.py
blender -b -P Art/Hero/NaziPaint.py -- chief

Reads   Library/Hero/Nazi[Chief]Parts.blend and Art/Source/Nazi-sheet.jpg
Writes  Library/Hero/Nazi[Chief].blend and Assets/StreamingAssets/Hero/Nazi[Chief]{Albedo,Normal,Mask}.png

The game is streamed: the eagle on the chest, the emblem on the buckle and the medal ribbon are
painted over on the page, before anything is projected. Keep it so.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

chief = 'chief' in sys.argv
name = 'NaziChief' if chief else 'Nazi'


def plain(page):
    rng = np.random.default_rng(3)
    rows, cols = np.mgrid[0:page.shape[0], 0:page.shape[1]]

    def cover(mask, patch):
        """Cloth over the mask: the average of a clean patch with its own unevenness."""
        (y0, y1), (x0, x1) = patch
        clean = page[y0:y1, x0:x1]
        weave = clean[rng.integers(0, y1 - y0, mask.shape), rng.integers(0, x1 - x0, mask.shape)]
        weave = (weave + np.roll(weave, 1, 0) + np.roll(weave, 1, 1)) / 3
        soft = mask.astype(np.float32)
        for _ in range(2):
            soft = np.maximum(soft, sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1)) / 4)
        page[:] = page * (1 - soft[..., None]) + weave * soft[..., None]

    box_ = lambda x0, x1, y0, y1: (cols >= x0) & (cols < x1) & (rows >= y0) & (rows < y1)
    cover(box_(624, 653, 253, 270), ((255, 268), (695, 714)))                         # chest, front
    strap = 635 + (rows - 221.7) * .809 - 7.5
    cover(box_(659, 675, 269, 288) & (cols < strap), ((255, 268), (695, 714)))        # ribbon
    cover(box_(237, 252, 255, 272) & (cols < 252), ((290, 300), (252, 262)))          # chest, side
    # The buckle: brushed steel between its own edges
    y0, y1, x0, x1 = 350, 364, 663, 682
    edge = np.concatenate([page[y0 - 1:y1 + 1, x0 - 1], page[y0 - 1:y1 + 1, x1]]).mean(0)
    light = np.linspace(1.10, .88, y1 - y0)[:, None, None] * (1 + .03 * rng.normal(size=(y1 - y0, 1, 1)))
    page[y0:y1, x0:x1] = edge * light


pieces = (('Gear', 5, 1.2), ('Rifle', 4, 1.3)) + ((('Cape', 3, .8),) if chief else ())
W, E = ARMS['Nazi'][-1], ARMS['Nazi'][ELBOW]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
crisp(me, 4)
flat, _ = views('Nazi', PAGE, VIEWS['Nazi'], SCALE, plain)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, caped, arms, gear = (t.part == i for i in range(6))
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 318, 350, 400, 430], [112, 112, 106, 108, 120, 170]))
trunk = cloth & ~arm & (row < 556)
leg = cloth & ~arm & ~trunk
boot = leg & (row > 803)

# ---------------------------------------------------------------------- project
wide = np.interp(row, [190, 212, 300, 340, 396, 490, 556], [84, 108, 106, 103, 104, 110, 114])
fx = np.where(trunk, np.sign(x) * np.minimum(ax, wide * .95), x)
fx = np.where(leg, np.sign(x) * np.maximum(ax, np.interp(row, [590, 640, 700, 750, 800, 870, 920], [4, 10, 19, 29, 32, 40, 45])), fx)
fx, fr, along = unrolled(t, 'Nazi', arm, fx, row.copy())
ahead = np.where(head & (z > 40), np.maximum(nz, .1), nz)
ws = np.where(leg, ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(leg & (row > 920), ease(.35, .65, np.abs(nx)) * 30, ws)
rim = np.interp(z, [-54, 24, 38, 52, 66, 104], [134, 129.5, 124, 113, 107.5, 104])
helmet = head & (row < rim + 1)
ws = np.where(head, ease(.55, .82, np.abs(nx)) * (1 - ease(50, 64, z)) * np.where(~helmet & (z > 36), ease(27, 35, ax), 1) * 30, ws)
ws = np.where(helmet, ease(.5, .8, np.abs(nx)) * 30, ws)
view = Projection(t, flat, fx, fr, ws, ahead)
col = view.col

# Wool where nothing is drawn: at the sides and behind the gear
wool = t.tone(.355, .375, .325, .30)
belt = trunk & (np.abs(row - 409) < 12.5)
hide = t.tone(.185, .165, .155)
free = np.maximum(1 - ease(.25, .5, np.abs(nz)), trunk * ease(.90, .95, ax / wide) * (row < 392)) * ((trunk & (row > 200)) | (arm & (along < 60) & (nu < .2)))
packed = trunk & ((nz > 0) & (ax > 32) & (row > 374) & (row < 436)
                  | (nz < .2) & (x < 6) & (x > -132) & (row > 372) & (row < 560) & (z < 0)
                  | (x > 82) & (nz < .3) & (row > 424) | (x < -94) & (row > 424))
col = mix(col, wool, np.maximum(free, packed))
col = put(col, hide, belt & (free + packed > .5))
trousers = leg & ~boot & (row < 700) & (x > 90) & (nz < .5) & (np.abs(col[:, 0] - col[:, 2]) > .09)
col = put(col, wool, trousers)
sole = leg & (nu < -.6) & (row > 978)
col = put(col, t.tone(.09, .085, .08), sole)
# Neck and throat
skin = t.tone(.74, .52, .41, .25)
throat = (cloth & (row < 226) & (np.hypot(ax, z + 3) < 40.5)) | (head & (row > 183) & ~helmet)
col = put(col, skin * .86, throat)
inside = helmet & ((nu < -.5) & (row > 95) | (nx * x + nz * (z - 3) < 0)) & ~chief
col = put(col, t.tone(.10, .095, .085), inside)

# ------------------------------------------------------------------------- gear
tin = np.array([[-76., Y(372), -92], [-7., Y(484), -100]])
d = (tin[1] - tin[0]) / np.linalg.norm(tin[1] - tin[0])
rel = np.stack([x, y, z], 1) - tin[0]
can = gear & (np.linalg.norm(rel - (rel @ d)[:, None] * d, axis=1) < 32) & (z < -58) & (x < 30)
pouch = gear & (z > -4) & (row < 440) & (ax < 124) & ~((x < -108) & (row > 432))
spade = gear & (x > 80) & ~pouch
bottle = gear & (x < -100) & (z > -40) & ~pouch
bag = gear & ~can & ~pouch & ~spade & ~bottle
handle = spade & (row > 531)
own = np.select([can[:, None], bag[:, None], bottle[:, None], handle[:, None]],
                [t.tone(.27, .31, .26), t.tone(.44, .41, .30), t.tone(.36, .25, .17), t.wood(.46, .32, .20)], t.tone(.215, .165, .145))
own = put(own, t.tone(.22, .23, .22), bottle & (row < 460))
own = put(own, t.tone(.20, .15, .125), bottle & (np.abs(z + 5) < 5) & (row > 460))
seen = np.where(pouch | bottle, ease(.3, .6, nz), 0) + np.where(bag | can | spade | bottle, ease(.3, .6, -nz), 0)
seen = seen * ~(bag & (row < 470)) * ~handle
col = np.where(gear[:, None], mix(own, col, seen), col)

# ----------------------------------------------------------------- hands, weapons
fist, bare = fists(t, hand, 'Nazi', wool * .6)
col = put(col, fist, hand)
worn = ease(.4, .8, noise(t.P, .7)) * .5
kinds = {0: mix(t.tone(.17, .175, .19), t.tone(.40, .40, .41), worn * .6), 1: t.wood(.42, .235, .13), 2: t.tone(.075, .07, .065), 3: t.tone(.58, .58, .58)}
for k, c in kinds.items():
    col = put(col, c, arms & (t.stuff == k))

# ------------------------------------------------------------------- the officer
cap = np.zeros(len(x), bool)
gloss_cap = np.full(len(x), .14)
silver = np.zeros(len(x), bool)
if chief:
    tilt_ = row + .16 * z
    fringe = z < np.interp(row, [90, 118, 132, 150], [46, 38, 6, -12])
    brown = t.tone(.20, .15, .115) * (.7 + .6 * noise(t.P * np.array([1, 1, .3]), .9))[:, None]
    reach = np.sqrt((x / 47) ** 2 + ((z - 30) / 64) ** 2)
    peak = head & (z > 33) & (reach > .8) & (np.abs(row - 97 - .20 * (z - 55) - .005 * x ** 2) < 4.5) & (np.hypot(x / 46.5, (z - 2) / 58) > .97)
    crown = head & (tilt_ < 81.5) & ~peak
    ribbon = head & (tilt_ >= 81.5) & (tilt_ < 104) & (((ax / 46.5) ** 2.1 + (np.abs(z - 2) / 58) ** 2.1) ** (1 / 2.1) > .965) & ~peak
    temple = head & (row < 134) & (ax > 33) & (nz < .8)
    line = np.abs(z - np.interp(row, [126, 172, 186], [8, 40, 58]))
    strap = head & (row > 112) & (row < 190) & ((line < 9) & (ax > 12) | (ax > 31) & (z > 20) & (z < 62) & (col.max(1) < .34))
    col = put(col, skin, temple | strap)
    col = put(col, skin * .8, head & (row < 104) & ~crown & ~ribbon & ~peak)
    col = put(col, brown, head & fringe & (row < 152) & ~((ax > 40) & (np.abs(z - 8) < 10) & (row > 118)))
    grey = t.tone(.30, .325, .29, .25)
    col = put(col, grey, crown)
    col = put(col, t.tone(.085, .15, .115, .2), ribbon)
    col = put(col, t.tone(.045, .045, .05, .2), peak)
    silver = head & (z > 16) & (np.abs(tilt_ - 99) < 2.8) & ribbon
    silver |= crown & (np.abs(tilt_ - 58.5) < 2)
    col = put(col, t.tone(.62, .62, .60), silver)
    cap = crown | ribbon | peak
    gloss_cap = np.where(peak, .72, np.where(silver, .5, .14))
    # His uniform is darker, and he wears his coat over the shoulders.
    dress = (trunk | arm | (leg & ~boot)) & (np.abs(col[:, 0] - col[:, 2]) < .09) & ~throat
    col = put(col, col * np.array([.72, .76, .78]), dress)
    v, u = cape_at(t, 'Nazi')
    coat = t.tone(.215, .235, .215, .30) * (1 - .25 * ease(.7, 1, v) * noise(t.P, .05))[:, None]
    coat = mix(coat, t.tone(.09, .15, .12, .2), 1 - ease(.050, .056, v))
    coat = mix(coat, t.tone(.55, .55, .53), np.maximum(band(v, .053, .060, .002), band(u, .955, .972, .004)))
    coat = mix(coat, coat * .6, band(v, .945, .950, .002))
    col = put(col, coat, caped)
print('painted', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
steel = (helmet & ~inside & ~cap) if not chief else np.zeros(len(x), bool)
buckle = trunk & (nz > .3) & (np.abs(row - 409) < 15) & (ax < 19.5) & (value > .3)
leather = boot | belt | pouch | (spade & ~handle) | ((trunk | arm) & (warmth > .035) & (value < .30))
flesh = bare | throat | (head & ~helmet & ~cap & (warmth > .15))
gloss = np.where(leather, .46, .10) + .15 * flesh
gloss = np.where(steel, .42, np.where(can, .40, np.where(buckle, .62, gloss)))
gloss = np.where(arms, np.where(t.stuff == 1, .46, .60), np.where(cap, gloss_cap, gloss))
metal = np.where(steel, .22, np.where(can, .25, np.where(buckle, .7, 0.)))
metal = np.where(arms & ((t.stuff == 0) | (t.stuff == 3)), .8, np.where(silver, .5, metal))
gain = np.where(steel, 1.15, np.where(flesh, 1.12, np.where(arms & (t.stuff == 0), 2.2, 1.0)))
drawn = np.where(gear, seen, (1 - free) * ~packed) * ~(hand | arms | caped | cap | throat | inside)
tilt = view.slopes() * (drawn * np.where(head, np.where(steel, .8, 1.1), 2.0))[:, None]
fine = np.where(arms | steel, .05, np.where(leather | cap, .12, np.where(flesh, .1, .36)))
finish(name, t, col, tilt, metal, gloss, gain, fine)
