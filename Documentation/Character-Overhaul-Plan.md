# Character, animation and camera overhaul

Status, 2026-12-23: phase 2 is under way. Skënderbeu has a new skinned body, cape and motion clips. Isa Boletini and Adem Jashari have new skinned bodies from the owner's model sheets, with revolver and AK-47 movement of their own. Phase 1 is done: entrances for all heroes, the dog and the cavalry, follow cameras composed for the clear part of a TikTok LIVE picture, and bodies that fall and lie before they sink. By the owner's wish there are no close-ups: the cameras stand well back and high, show whole figures and push in by a fifth at most. The new enemy soldier and phases 3 and later have not started.

## What is wrong today

| Problem | Evidence |
|---|---|
| No skeletons. Every character is separate rigid pieces moved by sine formulas. | No `SkinnedMeshRenderer`, `Animator` or clip anywhere in `Assets/Scripts` |
| Enemies and archers have five moving pieces: body, two legs, two arms. No knees, elbows or neck. | `Actor` in `Valley.cs` |
| The dog's torso is a tube with ball joints. Spine and neck cannot bend, legs have two pieces and no paws. | `QeniRig.cs`, `Review/QeniDog_side.png` |
| Detail is in the wrong place. Skënderbeu's beard has 97,528 triangles, each upper arm 576. | `Legends.bytes` |
| Killed enemies tumble for 0.54 s while shrinking to nothing. | `Tumble()` in `Cavalry.cs` |
| Dog camera: shields and swords cover the dog. It also sways and rolls constantly. | `QeniCamera()` in `Qeni.cs`, `Review/Qeni/Qeni.mp4` |
| Hero camera: hero is small in the upper part of the frame, over empty road, with enemies cut off at the edge. | `DuelCamera()` in `BattleCamera.cs`, hero capture frames |
| Cavalry camera: riders leave through the bottom of the frame. | `Review/810x1440/Cavalry.mp4` |

Better sine formulas will not fix this. Characters need one continuous mesh, a skeleton and real clips.

## Tools

| Tool | Use | State |
|---|---|---|
| Unity 6000.7.1f1 | Humanoid import, clip blending, full build | Installed. A build succeeded on 2026-12-20 |
| Blender 5.2.3 | Retopology, UVs, texture baking, skin weights, dog rig | Installed |
| Mixamo | Human rigging and motion clips | 14 files in Downloads, about 11 distinct |
| `sk2_body_00001_.glb` | Skënderbeu sculpt in T-pose, 665,328 triangles, no texture or skeleton | In Downloads |
| ComfyUI 0.42.1 | Concept images, image-to-3D | Installed; no 3D model file in it now |
| TRELLIS.2 | Image-to-3D with textures | Needs download. 8 GB of video memory is tight, so test first |
| Rigged dog or wolf with clips | The hound | Must be chosen. Mixamo handles humans only |

Not needed: Unreal, Maya, Cinemachine, Animation Rigging. The existing leg/arm solver
(`EagleRig.Solve`) and camera code can be reused. The camera's fault is its shots, not its library.

## Technical approach

- Keep `Siege` in charge of movement, damage and timing. Replace only the visual rigs, so balance is unchanged.
- All humans share one Humanoid skeleton, so one clip works for heroes, soldiers and archers.
- Import as FBX prefabs. This needs a full editor build; `UpdatePlayer.ps1` cannot deliver it.
- Match each attack clip's impact frame to the existing `contact` times in `Kastrioti.cs`.
- Match step rate to ground speed and pin planted feet, so feet do not slide.
- Capes use a short bone chain with springs. Swords, shields and guns attach to hand bones.
- Starting budgets, to be measured: heroes 40–60k triangles, soldiers 10–15k near and 3k far, dog 25–35k.

## Phases

### 1. Camera and deaths (no new assets)
- Dog: lower side view, no idle sway or roll, fade or avoid enemies that block the lens.
- Hero: larger in frame, enemies fully visible, small push on heavy hits, steady otherwise.
- Cavalry: hold the whole group, then let it pass on purpose.
- Bodies fall, stay briefly, then sink or fade. No shrinking. Add a very short freeze on heavy hits.
- **Done when** no main subject is blocked or cropped in the dog, hero and cavalry captures.

### 2. Proof: Skënderbeu against one soldier type
- Retopologise the sculpt, bake detail, texture, rig, weight, then connect the existing clips.
- Build one new enemy soldier the same way.
- Extra clips: leap smash, turn, run start/stop, two hit reactions, three deaths.
- **Done when** a side-by-side video clearly beats the current one and `-smoke` passes. Stop and rethink if not.

### 3. Dog
- Continuous body with bending spine and neck, four-part legs, paws and a fur texture.
- Clips: idle, stalk, run, crouch, pounce, bite and shake, howl, turn.
- **Done when** the run reads as a real dog from the side and paws do not slide.

### 4. The rest of the cast
- Commander, standard bearer, three archer types, Isa and Adem, with varied clips and timing.
- Pistol, machine-gun and bow clips, with hands locked to the weapons.

### 5. Horses, riders and final pass
- Skinned horse with walk, canter and gallop, and a rider who moves with it.
- Benchmark wave 15 with 48 enemies, update captures, and record every asset in `Art/Credits.md`.

Every phase is checked with a still, a moving clip and the busiest fight, and can be reverted on its own.

## Risks

- **Hunyuan3D license.** Both Skënderbeu sculpts were made with Hunyuan3D 2.0, whose license excludes the EU, UK and
  South Korea. Whether that covers finished models is unclear. Read it before selling there, or remake the sculpt
  with TRELLIS.2 (MIT).
- **Mixamo files.** Fine inside a game, but raw FBX files must not be redistributed. Keep them out of git.
- **Earlier Mixamo attempt.** Logs from 2026-12-21 show clips loading, but no trace remains in the scripts or player.
  Motion clips on five-piece soldiers cannot look right, so meshes must come first.
- **Speed.** About 90 skinned characters may be on screen. Far soldiers need simpler meshes; measure before adding more.
