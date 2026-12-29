"""The war horse, stage 2: join the parts, unwrap them and paint them after the model sheet.

blender -b -P Art/Hero/HorsePaint.py

Reads   Library/Hero/WarhorseParts.blend, Art/Source/Mounted-sheet.jpg and the eagle in Art/Flag
Writes  Library/Hero/Warhorse.blend and Assets/StreamingAssets/Hero/Warhorse{Albedo,Normal,Mask}.png

Head, haunches and legs take the drawing of the side view on both sides. The rider, the reins and the far
legs cover the rest of it, so the coat there is painted here in the same tones.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
import Sheet
import HorseSculpt as made
from HorseSculpt import Place, lump

name = 'Warhorse'
PARTS = [('Horse', 1.), ('Mane', .9), ('Tail', .8), ('Blanket', 1.), ('Saddle', .9), ('StirrupL', .8), ('StirrupR', .8), ('Studs', 1.2), ('Reins', .7)]
done = work / f'{name}.blend'
if not done.exists() or done.stat().st_mtime < (work / f'{name}Parts.blend').stat().st_mtime:
    bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}Parts.blend'))
    for i, (n, _) in enumerate(PARTS):
        tag(bpy.data.objects[n], i)
    lay_out(name, [(bpy.data.objects[n], d) for n, d in PARTS])
else:
    bpy.ops.wm.open_mainfile(filepath=str(done))
me = bpy.data.objects['Hero'].data
for k in (5, 6, 7):
    crisp(me, k)

# The side view, three times as large: one pixel is one unit
img = bpy.data.images.load(str(root / 'Art/Source/Mounted-sheet.jpg'))
w_, h_ = img.size
page = np.empty(w_ * h_ * 4, np.float32)
img.pixels.foreach_get(page)
page = page.reshape(h_, w_, 4)[::-1, :, :3].copy()
r, c = np.mgrid[0:1800, 0:1380].astype(np.float32)
view = cubic(page, 350 + c.ravel() / 3, 110 + r.ravel() / 3).reshape(1800, 1380, 3).astype(np.float32)
flat = grown_out(view, view.min(2) < .72)

t = Texels(me)
q = Place(t)
q.row = made.GROUND - t.y
x, ax, col_, row, nx, nz, nu = t.x, q.ax, q.col, q.row, t.nx, t.nz, t.nu
coat, mane, tail_, cloth, saddle, left_, right_, studs, reins = (t.part == i for i in range(9))
head = coat & (col_ < 262) & (row < 990)

# ------------------------------------------------------------------------ coat
bay, deep, black = t.tone(.475, .315, .215, .22), t.tone(.33, .215, .155, .25), t.tone(.150, .128, .118, .25)
own = bay * (.80 + .20 * nu)[:, None]
own = mix(own, deep, ease(.1, -.8, nu) * .7)                                          # darker below
soft = noise(t.P * np.array([1, .35, 1.]), .018)
own = own * (.88 + .24 * soft)[:, None]
own = own * (.70 + .32 * t.AO)[:, None]
leg = coat & (row > 1200)
dark_leg = ease(1300, 1500, row) * (row > 1200)
seen = cubic(flat, np.clip(col_, 2, 1376), np.clip(row, 2, 1796)).astype(np.float32)
side_on = ease(.35, .70, np.abs(nx))
# Where the drawing shows him without anything before him
k = np.zeros(len(x), np.float32)
k = np.where(head, .85, k)
k = np.where(coat & (col_ > 1142) & (row < 1240), .6, k)
k = np.where(leg & (col_ > 1040) & (row > 1230), .7, k)
k = np.where(leg & (col_ < 640) & (row > 1200), .7, k)
k = k * (1 - ease(.50, .60, seen.min(1)) * (np.ptp(seen, axis=1) < .12)) * (1 - ease(845, 865, row) * ease(205, 225, col_))      # the page shows between jaw and neck
own = mix(own, black, dark_leg)
own = mix(own, black * .9, ease(140, 88, col_ - .25 * (row - 900)) * head * (row > 850) * .75)      # the dark muzzle
own = mix(own, seen, k * side_on)
# A white star between his eyes and a thin blaze, on the front of his face
star = head & (nz + nu > .55)
blaze = np.maximum(ease(19, 12, ax) * band(row, 700, 760, 10), ease(9, 4, ax) * band(row, 740, 850, 16))
own = mix(own, t.tone(.84, .80, .74, .12), star * blaze)
hoof = coat & (row > 1709)
own = put(own, t.tone(.30, .262, .235, .4) * (.8 + .2 * np.sin(row * .5))[:, None], hoof)
own = put(own, own * .45, coat & (row > 1761) & (nu < -.5))
inside_ear = head & (row < 662) & (nz > .35)
own = mix(own, t.tone(.20, .14, .12), inside_ear * .8)
eye = coat & (lump(q, made.EYE[0], made.EYE[1] + 1, made.EYE[2] - 11, 15.6, 14.6, 18.6) < 0) & (ax > 56) & (np.hypot((col_ - 166) / 15, (row - 750) / 10) < 1)
own = put(own, t.tone(.055, .04, .035, .1), eye)
nostril = coat & (lump(q, 62, 912, 44, 12, 16, 17) < 0)
own = mix(own, t.tone(.07, .055, .05), nostril * .85)
leather = t.tone(.315, .195, .135, .4)
bridle, breast, crupper = made.straps(q)
straps_ = coat & (np.minimum(np.minimum(bridle, breast), crupper) < 1.2) & (row < 1330)
edge = np.minimum(np.minimum(bridle, breast), crupper)
own = put(own, leather * (.86 + .22 * ease(-1, -4, edge))[:, None], straps_)
col = np.where(coat[:, None], own, 0)

# -------------------------------------------------------- hair, saddle and cloth
hair = noise(t.P * np.array([1., 1., .12]) + (t.P[:, 1:2] * .9) * np.array([0, 0, 1.]) * mane[:, None], .16)
col = put(col, t.tone(.135, .122, .118, .2) * (.60 + 1.05 * hair)[:, None] * (.55 + .5 * t.AO)[:, None], mane | tail_)
wood = t.tone(.375, .235, .16, .45) * (.55 + .5 * t.AO)[:, None]
b = made.barrel(q)
frame_ = lambda c, r, hc, hr, k: smax(np.abs(col_ - c) - hc, np.abs(row - r) - hr, k)
seams = np.minimum.reduce([np.abs(frame_(692, 1010, 84, 100, 46) + 9), np.abs(frame_(738, 860, 112, 90, 40) + 9)])
col = put(col, wood * (1 - .35 * ease(2.6, 1.2, seams))[:, None], saddle)
seat = saddle & (b > 32) & (row < 900)
col = put(col, wood * np.array([1.12, 1.08, 1.02], np.float32), seat)
red, gold = t.tone(.545, .125, .125, .3), t.tone(.66, .515, .275, .35)
hem = np.interp(col_, *made.HEM)
rim = np.minimum.reduce([col_ - 540, 1138 - col_, hem - row])
cloth_ = red * (.82 + .2 * np.sin(col_ * .035 + row * .012))[:, None]
bird = eagle_over((col_ - 1022) / 76, (1040 - row) / 76)
cloth_ = put(cloth_, t.tone(.06, .055, .055), bird)
cloth_ = put(cloth_, gold * (.86 + .24 * (np.sin(row * .5 + col_ * .3) * np.sin(col_ * .5 - row * .3) > 0))[:, None], rim < 21)
cloth_ = put(cloth_, gold * .45, (np.abs(rim - 21) < 1.8) | (np.abs(rim - 4) < 1.4))
col = put(col, cloth_, cloth)
irons = left_ | right_
col = put(col, np.where((t.stuff == STEEL)[:, None], t.tone(.60, .60, .61, .3), leather), irons)
col = put(col, gold * (.6 + .5 * t.AO)[:, None], studs)
col = put(col, leather * .9, reins)
print('painted', clock())

# --------------------------------------------------------------------- materials
iron = irons & (t.stuff == STEEL)
hide = coat & ~straps_ & ~hoof & ~eye
metal = np.select([studs, iron], [.62, .70], 0.)
gloss = np.select([studs, iron, eye, straps_ | saddle | reins | irons, mane | tail_, hide], [.55, .6, .8, .38, .34, .32], .12)
fine = np.select([studs | iron | eye, hide, mane | tail_, cloth], [.03, .10, .5, .34], .16)
finish(name, t, np.clip(col, 0, 1), np.zeros((len(x), 3), np.float32), metal, gloss, np.where(iron, 1.35, 1.05), fine)
