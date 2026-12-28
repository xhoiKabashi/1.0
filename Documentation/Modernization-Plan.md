# Mbro Krujën — audit, installed tooling and modernization plan

Date: 2026-12-20

Scope: a visual/code audit of the current working tree, followed by installation of the
game-development skills and editor connectors needed to raise the art and animation quality.
No gameplay, shader or scene rewrite was started in this pass.

> **Status — completed 2026-12-20.** P0–P3 were implemented and verified after this audit.
> The backlog below is kept as the original audit record; see
> [Production-Readiness.md](Production-Readiness.md) for what shipped, the evidence pack,
> safe-area verification, benchmark numbers and the remaining limits, and
> [ArtBible.md](ArtBible.md) / [Audio-Mix.md](Audio-Mix.md) for the look and sound rules.

## 1. What was inspected

- `Review/Start.png`, `Battle.png`, `Skenderbeu.png`, `Ride284.png`, and frames extracted from
  `Review/Skenderbeu.mp4`, `MbroKrujen.mp4` and `Cavalry.mp4` (captured in the local
  `Library/ArtAuditFrames` scratch folder, which is not shipped).
- `README.md`, `ProjectSettings/ProjectVersion.txt`, `Packages/manifest.json` and
  `UpdatePlayer.ps1`.
- The runtime art and animation code under `Assets/Scripts/`, especially `ArtDirection.cs`,
  `Weathering.cs`, `Valley.cs`, `Cavalry.cs`, `EagleEffects.cs`, `EagleRig.cs` and `Hud.cs`.
- `git status --short` and the existing Unity/licensing logs.

The tree already has uncommitted changes. Everything here leaves those changes intact.

## 2. Snapshot assessment

### What is already working well

- A clear identity: crimson defenders, blue attackers, Albanian heraldry and a recognizable
  eagle-crest UI. The opening screen and battle view read well at 9:16.
- The hero (Skënderbeu) already has unusually rich production for a procedural prototype:
  articulated armour, two-bone IK, a deforming cape, a sampled blade wake, a wing/landing
  effect, a portrait camera and dedicated lighting grade.
- The cavalry has articulated horses, a charge follow camera, hoof dust and an authored
  formation. The procedural Blender pipeline makes broad changes feasible without a large
  artist team.
- Post-processing is present rather than absent: colour adjustments, film grain, vignette,
  shadows/midtones/highlights and bloom are configured in `ArtDirection.cs` (around lines
  194–214). FXAA was on the camera until 2026-12-28; 4× MSAA smooths the edges now.
- The project has real review tooling (`-showcase`, `-ride`, `-kastrioti`, `-portrait`,
  deterministic stills and encoded clips), which is exactly what a visual polish loop needs.

### Gaps that hold the look back

1. **Backdrop seam in close-follow shots.** A flat rectangular patch is visible in the sky
   behind the hero and cavalry follow cameras. It is clear in the extracted frames around
   2.5 s and later in `Review/Skenderbeu.mp4`, and in `Review/Cavalry.mp4`. The wide battle
   camera hides it. This is the first visual defect to fix because it breaks the otherwise
   convincing setting.
2. **Rigid, repeated character motion.** The game has no `Animator` usage; troop and horse
   poses come from per-frame procedural transforms (`Valley.Pose`, `Cavalry.Pose`). That
   scales well, but massed soldiers share the same silhouette and timing, and there are no
   authored hit, death, cheer or recovery variations. The README itself calls out stylized
   proportions and rigid joints.
3. **Material depth is layered, not lit.** Scanned surfaces are composited as
   `Sprites/Default` alpha overlays in `Weathering.cs` (for example lines 52, 169 and 184),
   above the original vertex-coloured meshes. This adds texture detail but no normal,
   roughness/AO response, so stone, cloth and steel still read as painted or plastic under
   the URP lighting.
4. **Effects coverage is thin.** Battlefield particles appear mainly as hoof dust in
   `Cavalry.cs`; the hero has hand-built ribbons and rings in `EagleEffects.cs`. Missing are
   arrow trails, gate debris, impact sparks, unit hit/death bursts, torch embers, drifting
   leaves/dust and other ambient life. The result is clean but static at normal battle scale.
5. **Lighting/camera finish is modest.** There is a working grade but no ACES tonemapping,
   ambient occlusion, depth of field in portrait mode, motion blur or cinematic depth. The
   follow cameras also expose the edge of the set, which is a framing problem as much as a
   backdrop problem.
6. **HUD implementation limits iteration.** `Hud.cs` draws through IMGUI (`OnGUI` at line
   193). The layout is readable and protected by tests, but transitions, animated bars,
   focus flow and safe-area handling are harder to evolve than with a retained UI layer.
7. **Audio has little room for feedback.** Audio is present in the captured flow, but there
   are only two `AudioSource` references in the runtime scripts. An impact/ambience layer
   should be added alongside the visual feedback, not after it.
8. **Build and editor access are the current bottleneck.** This machine's Unity licensing
   client currently reports no active entitlement. `UpdatePlayer.ps1` can refresh scripts,
   materials and the two mesh libraries in the existing player, but it cannot deliver scene
   or shader changes. Any material-pipeline or lighting work needs a licensed editor build.

## 3. Skills installed for this project

Installed under `.agents/skills/` from the Apache-2.0
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)
pack, with its `LICENSE` and `NOTICE` kept beside them. DSH discovers these project skills
without a restart; a project-specific routing skill, `mbro-krujen`, was added as well.

| Skill | Why it is installed |
|---|---|
| `router` | Picks the right game-dev skill for each request and preserves the Unity target. |
| `mbro-krujen` | Project-local router with the exact Unity version, file map, build limits and known visual risks. |
| `unity-csharp-scripting` | Correct MonoBehaviour work, allocations, `.meta` discipline and command-line checks. |
| `unity-animation` | Animator/blend-tree/IK patterns for the character and cavalry motion pass. |
| `unity-build-pipeline` | Player builds, scripted builds and the editor-license/build constraints. |
| `game-visuals` | Turns look requests into lighting, material, particle and renderer work. |
| `create-game-assets` | Asset briefs, style guides, texture/material production and provenance. |
| `game-feel` | Impact hierarchy: screen shake, hit-stop, flash, particles and reduced-motion options. |
| `game-ui-ux` | HUD scaling, safe areas, focus flow and event-driven presentation. |
| `shader-programming` | The shader math behind rim, dissolve, outline and post effects when needed. |
| `audio-design` | Mixing, loudness, ducking, adaptive music and SFX variation for the feedback pass. |
| `camera-systems` | Follow-camera framing, shake offsets, bounds and transition structure. |
| `performance-optimization` | Measure first before adding particles, post effects or draw calls. |
| `level-design` | Composition, readable space and pacing for the citadel and approach. |
| `tower-defense` | Wave pacing, lane readability and defense-game balance context. |
| `game-loop` | Optional autonomous build → playtest → polish loop for a later multi-pass art sprint. |

The already available user skill `ui-ux-pro-max` was left in place. It is most useful for
web-style UI audits; the Unity HUD work should start with `game-ui-ux` and then borrow
only the relevant accessibility and visual-hierarchy checks.

## 4. Plugins installed

### DSH-side

- **`@local/unity-mcp`** (`.dsh/plugins/unity-mcp`) — a local DSH bundle that configures
  the official MCP manager with a `unity` server. Tools load on demand, so the 34 editor
  tools do not sit in every prompt. The DSH↔MCP-server link was verified: 13 resources and
  the full 34-tool catalog were returned.
- **`dsh-unity-mcp` 1.1.0** (Git commit
  `fd7e5843ddd59daca431f21d8fedad8bd819f612`) — installed for its vendored mcp-unity 1.4.0
  server. Its own plugin row is disabled because it predates the current MCP-manager API;
  activating it alongside the local bundle would duplicate the `unity` server name.

The live MCP server is running, but the Unity editor is not, so the editor round-trip is
**not yet verified**. To finish it: open the project in a licensed Unity editor, let
`com.gamelovers.mcp-unity` import, then use **Tools → MCP Unity → Server Window → Start
Server** and ask the agent to load the `mcp__unity__*` tools.

### Unity-side

- **`com.gamelovers.mcp-unity` 1.4.0** is pinned in `Packages/manifest.json` at commit
  `bbfb1c0681519ced5b357ce7cc3c1ee68c9dc64e`. This exact version matters: the vendored
  server is 1.4.0, and mcp-unity 1.5.0 rejects 1.4.x servers. Upgrade both sides together,
  never one side alone.

### Not installed now

No gameplay-facing Unity package was added beyond the editor bridge. Animation Rigging,
Cinemachine 3, Shader Graph/URP effects or UI Toolkit should be added only in the pass that
uses them, so the project does not accumulate idle dependencies. The current URP setup
already supports post-processing; a new render pipeline is not needed.

## 5. Recommended art and animation roadmap

### P0 — protect the illusion

1. **Remove the sky/backdrop rectangle** from the follow-camera framing. Check whether it is
   the edge of a backdrop/sky mesh, a clipped billboard or a far-plane issue; extend or
   reposition the backdrop and clamp the follow-camera pitch/yaw. Re-capture `-kastrioti`
   and `-ride` clips from the same moments as `sk_02` and `cav_03`.
2. **Unlock a licensed full build** (or explicitly accept script-only preview iterations
   until one is available). Without it, do not plan material or scene-lighting changes that
   depend on a new shader.
3. **Write a one-page art bible** before producing assets: grounded late-medieval Balkan
   setting, warm daylight and cool shadow, restrained palette (limestone, cypress, oxblood,
   steel blue, brass), silhouette rules for defenders/attackers/cavalry, and a texture
   density budget. The current `create-game-assets` brief template is a suitable starting
   point.

### P1 — make the world feel lit and authored

1. **Move the scanned-surface treatment from unlit overlays into lit URP materials**:
   albedo + normal + roughness/AO for stone, timber, ground and cloth, while keeping the
   existing vertex-colour identity. Generate normal maps from the available texture set and
   validate the result under the existing sun and torches. This is the single biggest
   change for making the game less plastic.
2. **Extend both URP grades** with ACES tonemapping, ambient occlusion, a carefully tuned
   bloom and a portrait-only depth of field/focal falloff. Keep battle readability first;
   keep the bright accents local.
3. **Layer the environment**: extend the sky/backdrop past every valid follow-camera angle,
   add distant ridge layers, cloud shadows or drifting mist, torch embers, fluttering
   banners and light foliage motion. Do not rely on more particles to hide weak materials.
4. **Give the hero a staged portrait backdrop** that matches the battlefield without
   competing with the face and armour. The portrait camera is the showcase; it deserves a
   deliberate background and light setup.

### P2 — alive characters and readable impacts

1. **Adopt a real animation layer for the mass units**, keeping the procedural generation
   where it is stronger: Animator states/blend trees for archers and foot soldiers (idle,
   ready, loose, hit, fall, cheer), and a locomotion blend for horses. Author two or three
   silhouettes/timings per class and drive them from phase and squad state instead of one
   global pose.
2. **Polish the hero as a fighter**: anticipation before each cut, weight transfer, planted
   feet, recovery after the follow-through, cape and banner overlap, secondary trim motion,
   and a clean transition between patrol, guard and strike. The existing IK and blade
   sampling make this feasible without replacing the rig.
3. **Build one shared impact kit** using the `game-feel` tiers: light hit = flash + few
   particles + small sound; medium = short hit-stop + shake; heavy = stronger shake,
   debris/sparks, slow-motion accent. Add arrow trails, gate-hit splinters, horse dust
   bursts and unit death puffs. Add shake/flash reduction toggles.
4. **Add cinematic beats**: summon reveal, boss warning and end-of-wave transition. Keep
   them short and skippable; do not let them interrupt the player's firing rhythm.

### P3 — modern UI, sound and measured performance

1. **Prototype an event-driven HUD** (UI Toolkit or UGUI) with the same heraldry and tests:
   animated health bars, wave banners, delayed damage ghosts, cleaner panel grouping and
   focus navigation. Keep the current layout tests passing and re-check 9:16, 9:19.5 and
   9:20 screens.
2. **Add a small audio layer**: distinct bow release, sword impact, gate hits, crowd
   reactions and one adaptive music state per phase. Vary pitch/round-robin samples to
   avoid repetition.
3. **Profile before adding more effects**: capture CPU/GPU frame time on the target
   machine, budget overdraw and draw calls, pool projectiles/particles and keep the 60 fps
   target. `performance-optimization` should precede the VFX expansion, not follow it.
4. **Finish with a before/after evidence pack**: the same battle still, hero still, ride
   still and three short clips at 720×1280 and 1080×1920.

## 6. Suggested order for the next working session

1. Resolve the editor/license blocker and verify the Unity MCP round-trip.
2. Fix the backdrop seam; re-capture hero/cavalry views.
3. Draft the art bible and the material conversion plan.
4. Implement the material/lighting pass behind the existing script and capture gates.
5. Start the animation pass with mass-unit variants, then impacts, then UI/audio polish.

The fastest visible improvement is not more post-processing: it is removing the set-edge
bug, replacing flat overlay materials with lit ones and giving the ranked soldiers
independent motion.
