# Qeni i Sharrit — the Mountain Hound

## Why the old hound did not land

The old reward was the right idea with the wrong animal. It was a cream, round-bodied
sheepdog with a red collar and a curled tail; at game scale it read as a puppy. Its
behaviour was also generic: it trotted beside the front enemy and dealt an invisible
area-of-damage tick every 0.92 seconds. Nothing on screen said "this dog is a threat",
so the reward carried neither terror nor a memorable beat.

## The new animal

Qeni i Sharrit is now a huge, dark mountain dog of the Šarplaninac / shepherd type: broad
skull, long square muzzle, deep chest, tucked waist, heavy bone and a long low tail. The
palette is charcoal and umber with tan points, a pale ash chest bib, brown eyes, a healed
brow scar and dried blood on the chops. His ears hang, and the right one is torn. Thousands of small fur locks
break up the outline. He wears a heavy
studded leather collar with a square brass buckle and a broken chain hanging down the
chest.

Menace comes from **scale, posture and action**, not from fantasy anatomy: no horns, no
spiked armour, no rows of dorsal quills. The silhouette is that of a working guard dog
that happens to be as tall at the shoulder as the soldiers' chests and strong enough to
drag one down. The design is generated procedurally in `Art/Hound.py`, which `Art/Legends.py` runs, and exported in
`Assets/Resources/Legends.bytes`; the old `Hound`/`Paw0`/`Paw1` parts in `Foundry.bytes`
are no longer used by the reward.

## The beat: Stalk → Pounce → Crush → Devour → Howl

The hound arrives on Qeni i Sharrit rewards (the first is the 35,000-point milestone;
later non-upgrade milestones repeat it). One hound lasts 8.5 seconds, plus 1.1 seconds
for every soldier it eats, capped at 14.5 seconds. Every action is readable in the
battle view and in the F9 close-up.

| Beat | Length | What the player sees | What it does |
|---|---:|---|---|
| **Stalk** | until in range | Low head, measuring the front rank, loping bound | Picks the commander if one is within 3.6 m of the front, otherwise the lead soldier |
| **Crouch** | 0.24 s | Shoulders drop, hindquarters coil, tail lifts | Anticipation; commits only inside 8.6 m |
| **Pounce** | 0.50 s | Forelegs reach, hind legs drive, 1.5 m leap with a lead on the target's stride | None until landing |
| **Crush** | 0.27 s | Forepaws and chest slam down, dust ring, flint shards, screen shake and a short hit-stop | 4.1 m impact: 340 × tier multiplier + 4.2% max HP (1.8% on a commander) to everyone else. The chosen soldier is pinned and removed from the formation; a commander takes 600 × multiplier + 6% max HP instead |
| **Devour** | 0.94 s (0.74 s on a commander) | The soldier lies face-down under the jaws, shaking and shrinking. The hound braces, tears and chews, with blood-coloured particles and two crunch accents | The pinned soldier is swallowed at the end (one meal, +1.1 s). A commander takes a second 450 × multiplier + 5% hit instead. Arrows already in flight drop their target |
| **Howl** | 0.56 s | Chest up, muzzle raised, jaws wide, tail rigid, pulse of dust | **Terror** in 8.2 m for 2.4 s, plus a 1.7 m backward shove |

### Terror is a real status

Terror is stored on the enemy (`Fighter.terror`) and shown through a dedicated cowering
pose. While it lasts the soldier:

- stops advancing and backs away at 2.3 m/s (down to the spawn limit);
- cannot strike the gate, and its gate-attack timer is reset;
- drops its guard and leans away, with both arms raised around the head, until the
  envelope fades.

The Crush also applies 1.7 s of Terror in a 5.2 m radius, so the rank flinches before the
Howl lands. Commanders resist: they receive 34% of the duration and shove, and are never
swallowed, so a boss wave cannot be deleted by one dog. Repeated meals extend the
rampage but never past the 14.5 s cap.

At wave 16 with tier 7, the authored `-qeni` review finishes with **6 meals, 6 crushes
and 66 enemy panic events**: 6 of the 18 spawned soldiers are gone and the hound has
retired by clock 17.7 s, after its 14.5 s cap and its last action. The closing wide frame
shows the HUD back and no hound on the field. Commander resistance is covered separately
by `-qenitest` (below), which lands six commander hits.

## Camera and feedback

- **F9** follows the hound when it is the active reward. Other combat continues.
- During the close-up the enemy standards are hidden and the HUD steps aside.
- The follow camera uses a high three-quarter angle while stalking and howling so the
  cowering shields around the dog cannot hide it, and drops to a low front-quarter view
  for the pounce and feed so the jaws, the pinned soldier and the landing all read.
- Crush sets a short hit-stop (45% duration under Reduced Motion), a medium shake and
  dust, flint and blood particles. Blood uses the existing dust system with a dark
  red-brown tint; no new shader, renderer feature or particle asset is introduced.
- Two procedural cues were added to `AudioLayer.cs`: `HoundRoar` (rough glottal roar /
  rising howl, 2 variants) and `HoundFeast` (tearing noise, growl bed and uneven bone
  crunches, 2 variants). The audio bank is now 15 cues / 40 variants.

## Rig

`QeniRig.cs` builds the dog from eighteen exported meshes: torso (with collar and chain),
rump, head, jaw, two tail joints, four two-bone legs and four paws. The hind legs and tail
hang from the rump so the back can arch, and the paws are kept level. Every part turns about
its bind pivot, so the pose is a small set of local rotations rather
than skinned animation. `Qeni.cs` owns the beat state machine, targeting, damage, Terror
and camera, and follows the same 60 Hz `Siege.Tick` clock as every other actor.

## Verification and limits

- `-qeni` (720×1280, 720 frames, 30 fps) captures the whole rampage and writes
  `Review/Qeni/q000.png … q719.png`. `Review/Encode.ps1` then encodes
  `Review/Qeni/Qeni.mp4`. The run asserts at least three meals, three crushes, at least
  one panic event and that the hound has retired by the end.
- Key stills: [stalk](../Review/Qeni-Stalk.png), [pounce](../Review/Qeni-Pounce.png),
  [feed](../Review/Qeni-Feed.png), [howl](../Review/Qeni-Howl.png),
  [wide battle view](../Review/Qeni-Wide.png), and the
  [four-beat sheet](../Review/Qeni-Beat.png).
- The isolated workbench views [front](../Review/QeniDog_front.png),
  [side](../Review/QeniDog_side.png) and [face](../Review/QeniDog_face.png) are the model
  reference; [the three-view sheet](../Review/Qeni-Design.png) collects them. They are not
  in-game captures.
- `-qenitest` runs a fixed-tick probe with live archery on a wave-15 formation (including a
  commander) and asserts the reward mapping, at least one meal and crush, at least one
  panic event, a clean meal root and retirement, plus at least one commander hit. The
  probe reports `meals=1 crushes=4 terrorized=29 army=17 qeni=False meal=False
  retired=True clock=9.77 bossHits=6` with no regression lines. The lower meal count
  against live archery is expected: arrows in flight kill some targets before the pounce
  lands, the commander soaks several mauls, and the hound still lands area damage and
  Terror.
- Verification used `UpdatePlayer.ps1` against the Windows Mono player and the existing
  scene. **No Unity editor build was run** (the editor has no active licence on this
  machine), so this pass adds no scene, shader or renderer work; it only refreshes
  scripts, the existing mesh library and the preview player.
- After the final `UpdatePlayer.ps1 -Player Realms` refresh, the existing `-smoke` suite
  finished with `Review complete` and no regression lines (recovery, defeat, restart,
  commander charge, queue, portrait return, pursuit, both formation clears, duel, hero
  expiry and reset), and the Realms `-qenitest` run repeated the probe numbers above.
  The `-qeni` capture was made with an identical temporary `QeniPreview` copy of the same
  scripts and mesh library before the Realms refresh; the copy was then removed. Logs:
  `Library/QeniTest.log`, `Library/QeniReview.log`, `Library/SmokeQeni.log`.
- Balance not yet checked across a full manual match: the extension cap and the
  commander's 34% Terror resistance are the intended guardrails, but the hound is a
  reward, not a tower, and its power should be judged against wave-15+ play.
