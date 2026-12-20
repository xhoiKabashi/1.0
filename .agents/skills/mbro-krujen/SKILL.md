---
name: mbro-krujen
description: >
  Use for any work on Mbro Krujën, the Unity 6000.7.1f1 portrait siege-defense game in this
  folder. Routes art, animation, UI, audio, performance and build tasks through the installed
  game-dev skills while preserving this project's procedural and preview-build constraints.
---

# Mbro Krujën

Start by loading the `router` skill. Then use the specialist it selects:

- Art and look: `game-visuals`, `create-game-assets`, `shader-programming`
- Character and cavalry motion: `unity-animation`, `game-feel`
- HUD and screen flow: `game-ui-ux`
- Combat impact and readability: `game-feel`, `tower-defense`
- Builds and scripting: `unity-build-pipeline`, `unity-csharp-scripting`
- Measurement before effect tuning: `performance-optimization`

## Project facts

- Engine: Unity **6000.7.1f1**, URP **17.7.0**, Windows player, portrait 9:16 reference.
- Scene: `Assets/Kruje.unity`; playable preview: `Realms/MbroKrujen.exe`.
- The district, characters, cavalry, horses and gate are generated from Blender scripts under
  `Art/` and imported as mesh libraries. Read `README.md` before opening a Blender master.
- `Assets/Scripts/Valley.cs` owns camera, road sampling and procedural troop poses.
- `Assets/Scripts/Cavalry.cs` owns lancer motion, collisions and hoof dust.
- `Assets/Scripts/EagleRig.cs`, `EagleEffects.cs` and `Kastrioti.cs` own the hero's procedural
  rig, blade wake, wings and attack effects.
- `Assets/Scripts/ArtDirection.cs` and `Weathering.cs` own the grade, backdrop, vegetation,
  scanned-surface overlay and pigment treatment.
- `Assets/Scripts/Hud.cs` and `BattleHud.cs` draw the interface; `Hud.cs` uses IMGUI.

## Working rules

1. Check `git status --short` first; this tree often has in-progress changes.
2. Keep the current "realism experiment" direction unless the user asks for a style pivot.
   Favor grounded late-medieval Balkan materials, readable silhouettes and warm daylight;
   avoid adding saturated plastic-looking accents.
3. `UpdatePlayer.ps1` only updates scripts, materials and mesh libraries in the existing
   player. Scene and shader changes need a full Unity editor build, which currently requires
   an active license. If the license or editor is unavailable, say exactly what was and was
   not exercised.
4. Regenerating Blender output overwrites hand edits. Keep the generator script and its
   exported `.bytes` in sync.
5. Verify with game captures, not code inspection alone. The documented modes are
   `-showcase`, `-ride`, `-kastrioti` and `-portrait`; encode through `Review/Encode.ps1`.
6. New assets must have a redistribution-compatible license and an entry in
   `Art/Credits.md`.

## Current visual risks

- Close-follow camera shots can reveal a rectangular seam in the backdrop sky; check frames
  from the hero and cavalry clips before approving camera or backdrop changes.
- Troops and horses use rigid procedural joints; massed units repeat the same silhouette and
  pose. Animation quality is the largest remaining gap.
- Surface detail is layered with `Sprites/Default` alpha overlays rather than a full PBR
  pipeline. Treat material look-dev and lighting as one change, not independent tweaks.
