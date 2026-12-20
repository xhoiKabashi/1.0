# Agent notes

For any game-development task, load the `router` skill first and follow the skill it points to.

This repository is **Mbro Krujën**, a Unity 6000.7.1f1 / URP 17.7.0 portrait siege-defense
game for Windows. Read [README.md](README.md) and
[Documentation/Modernization-Plan.md](Documentation/Modernization-Plan.md) before changing the
look, animation or build pipeline.

## Guardrails

- Preserve the current working tree: it already contains uncommitted art, script and review
  changes. Read `git status --short` before editing and do not revert unrelated work.
- `UpdatePlayer.ps1` only refreshes scripts, materials and the two mesh libraries in the
  existing `Realms` player. It cannot deliver scene or shader changes. A full editor build
  needs an active Unity license; do not claim a shader or scene edit reached the preview
  unless it was actually built.
- Prefer `Kruje -> Build Windows` or the documented capture modes for verification. Never run
  `Forge.AssembleAndBuild` for a normal visual tweak because it regenerates and overwrites the
  scene hierarchy.
- Blender masters are procedural sources. Edit the generator scripts and re-export; record new
  third-party assets in [Art/Credits.md](Art/Credits.md) with their license.
- Match the existing 9:16 composition and HUD safe zones. Check a still, a moving clip and the
  busiest combat moment before calling a visual change done.
