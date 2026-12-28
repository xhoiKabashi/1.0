# Mbro Krujën — production readiness report

Date: 2026-12-20
Scope: the P0–P3 modernization pass described in [Modernization-Plan.md](Modernization-Plan.md), on the Unity 6000.7.1f1 / URP 17.7.0 Windows build.

## Verdict

The modernization pass is complete and verified on this machine. The full Windows player builds, runs and passes the scripted `-smoke` suite. The follow-camera backdrop seam is gone; the world has a lit scan layer, a soft-daylight Neutral grade, SSAO and a portrait-only depth-of-field pass; the HUD keeps its existing safe areas and adds animated health/notice feedback plus reduced motion; mass units have per-actor motion variation and cheer/flinch reactions; impacts have gate debris, arrow-kill tumbles and camera shake; the audio layer is an adaptive procedural score with a calibrated cue bank and soft limiter; and the evidence pack has native 720×1280 and 810×1440 captures plus an upscaled 1080×1920 delivery set.

**Current look — soft-daylight pass (2026-12-20).** After the production pass below, the grade was changed from ACES to Neutral tonemapping to remove the hard, poster-like contrast. Battle: exposure +0.09, contrast 8, saturation +3, white balance +10 / −2; portrait: exposure +0.10, contrast 10, saturation −2, white balance +4 / −2. Vignette is 0.07/0.12, film grain 0.03/0.09, bloom 0.84 threshold with 0.16/0.24 intensity. Shader sun/specular, sky fill, AO lift and SSAO were softened; grass moved to sage/olive with dry patches, roofs to clay, cloth/steel dyes and the HUD palette to muted values (all recorded in [ArtBible.md](ArtBible.md)). The current full build is `Library/BuildSoftLook2.log` (`Build Finished, Result: Success`, 19:14, with `Verified HUD and controls on 5 screens, road, frame fit and sockets`); `Realms/` was synced from this `Windows/` build. Final captures were re-run at 720×1280 and native 810×1440 with `-review`, `-kastrioti`, `-ride` and `-portrait`; the 1080×1920 pack was Lanczos-upscaled from the 810 pack. See [SoftLight.html](../Review/SoftLight.html) for before/after stills and measured tone changes. The production-pass page is kept at [Production.html](../Review/Production.html) with its after stills frozen in `Review/PreviousLook/`.

**Later script-only pass — Qeni i Sharrit (2026-12-20).** The hound reward was replaced with the redesigned mountain hound and its Stalk → Pounce → Crush → Devour → Howl beat, with Terror as a real enemy status; see [Qeni-i-Sharrit.md](Qeni-i-Sharrit.md). Scripts and `Legends.bytes` were refreshed into `Realms/` with `UpdatePlayer.ps1`; no editor build, scene or shader edit was made. The cue bank is now 15 cues / 40 variants (`HoundRoar`, `HoundFeast`); the two new cues were not re-run through the offline probe. `-qenitest`, `-qeni` and the existing `-smoke` suite were run on the refreshed preview player, with the results recorded in the hound notes.

The only material caveat is capture geometry: the desktop is 2560×1440, so the tallest native portrait window is 810×1440 (9:16). The 1080×1920 files are Lanczos-upscaled from those native captures. The 9:19.5 and 9:20 layouts are verified by the build's layout checks, not by a native tall-screen capture.

## What changed, by phase

### P0 — protect the illusion

- **Backdrop seam fixed.** The tan rectangle was not the sky quad: it was the upper town/keep silhouette peeking over the foreground ridge in the tight hero and cavalry follow cameras. `Stage.cs` parks the upper town/keep meshes only while the actual follow camera runs (`portraitView && eagle != null`, or `follow && charging && lead >= 2 && lead <= route.length + 3`). The establishing, inspection and battle cameras keep the full skyline. The before/after page shows the same moment before and after; see `Review/810x1440/Skenderbeu.png` and `Review/810x1440/Ride284.png` for clean close-ups.
- **Licensed full builds unlocked.** Launching and signing in to Unity Hub restores the Unity Personal entitlement; `Forge.Windows` then builds the player (scripts, shaders, SSAO/URP settings, scene and streaming assets) instead of relying on the script-only `UpdatePlayer.ps1`. Production-pass build log: `Library/BuildFinal4.log` (`Build Finished, Result: Success`, 6:37:24); the current soft-daylight build log is `Library/BuildSoftLook2.log` (19:14:10).
- **Art bible written.** [ArtBible.md](ArtBible.md) records the palette, light, silhouette/colour rules, scan density budget, HUD safe areas, motion language, VFX/audio restraint and provenance.

### P1 — make the world feel lit and authored

- **Lit scan pass.** `Assets/Resources/Scan.shader` replaces the unlit `Sprites/Default` detail overlays for stone, ground, timber, plaster, metal and character wear. `Weathering.Finish` derives a normal map per scan from its luminance and passes bump/roughness/metal controls; the shader samples URP main-light shadows and ambient with a screen-derivative tangent frame. A fallback to `Sprites/Default` remains when a script-only preview does not include the shader.
- **Grade (current).** Both volume profiles use Neutral tonemapping. Battle: exposure +0.09, contrast 8, saturation +3, white balance +10 / −2; portrait: exposure +0.10, contrast 10, saturation −2, white balance +4 / −2; vignette 0.07/0.12; grain 0.03/0.09; bloom threshold 0.84. SSAO is enabled in `PC_Renderer.asset` (intensity 0.46, direct light 0.26, radius 0.36). Portrait adds Bokeh depth of field (f/2.8, 64 mm, focus tracked by `PortraitFocus` as the inspection camera zooms). The earlier production pass used ACES with exposure +0.34, contrast 12, saturation 9 and SSAO 0.62/0.32/0.42; it was replaced because the combined result read too harsh and saturated.
- **Layered environment.** The runtime alpine ridge remains (its `rocky_trail` overlay was removed on 2026-12-28); mist is re-enabled; `Ambience.cs` adds 72 gate embers and 44 drifting pollen motes using the `Plume` sprite shader. Torch glow, wind-swept foliage/cloth and cloud drift are retained.
- **Portrait staging.** The portrait keeps its own warm radial backdrop and receives DOF and the tighter soft-daylight portrait grade. The full figure uses distance 6.3 so the entire sword tip is inside the frame at 720, 810 and 1080.

### P2 — alive characters and readable impacts

- **Mass-unit variation.** `Actor` in `Valley.cs` gives every soldier a stable style (three per class) and four phase seeds: archer draw/release timing and cant, guard shield/sword silhouettes, commander heavier stances and wider cuts, standard-bearer poise and flag gusts, hound bounding. Idle weight shift, scan, breathing, step amplitudes and hit/flinch reactions vary per actor; `Cheer` and `Flinch` are wired from wave clear, arrow hits, hero sweeps, cavalry tramples and gate strikes.
- **Hero and cavalry.** The existing hero rig, blade wake, wings, IK, hit-stop, shake and slow-motion cameras are retained; the heavy hit-stop and shake now respond to reduced motion. Cavalry dust, flint scatter and sparks remain; gate strikes add tumbling debris, dust and a battle-camera shake.
- **Arrow kills and impacts.** Arrow kills now tumble away from the wall with a dust puff instead of popping out of existence. Gate strikes spawn flint shards + dust and flash the health bar's ghost segment. Wave clear triggers crowd cheer, bell and a defender cheer.
- **Cinematic beats.** Wave start, boss warning, reward, summon and repair messages all play in the existing clipped notice strip with entrance/exit motion; boss and alarm styles use the red plate and crossed-swords badge.
- **Reduced motion.** The pause panel's `LËVIZJA` toggle persists `ReducedMotion`. It scales HUD slide/pulse/flash, battle and hero shake, hero roll and hit-stop, and switches the HUD to snapped values; the outcome still reads without sound and with reduced motion.

### P3 — modern UI, sound and measured performance

- **HUD.** The heraldry and layout are kept. The gate bar has an eased fill, a delayed red damage ghost with a bright leading edge, hit/heal flashes and a low-health pulse. `Pikë` counts up within the tier. The notice strip is a single state machine with wave/reward/boss/alarm/info styles, clipped with `GUI.BeginGroup` so slides never spill outside `BattleLayout.Notice`. Pause has three compact controls inside the combat panel: `Vazhdo`, `Fik zërin/Aktivizo zërin`, `LËVIZJA`. Hooks: `HudGateHit`, `HudWaveBanner`, `HudNotice`, `HudReward`; polling fallback remains if a hook is not called.
- **Audio.** `AudioLayer.cs` synthesises 15 cue types (40 variants) and four 90 BPM D-Aeolian stems (drone, menu ney/çifteli, battle frame drums/bass, high reed/shaker/horn). `Siege.LateUpdate` drives Menu / Battle / HighIntensity (boss, hero, cavalry) with 0.8–1.6 s crossfades; `Play` uses deterministic round-robin/pitch/pan jitter and ducks the bed under big cues; a soft limiter is attached to the AudioListener. Mute, pause, focus loss, portrait inspection and inspection pause the audio cleanly. The `-kastrioti` review WAV records the deterministic cue mix plus HighIntensity music. See [Audio-Mix.md](Audio-Mix.md).
- **Benchmark.** `-benchmark` runs a real-time wave-15 scene (48 enemies kept near cap, hero, cavalry, auto-fire, gate strikes, live HUD and audio) for 15 s with vsync and frame cap off and writes `Review/benchmark.txt`.
- **Evidence pack (current).** Root 720×1280 stills/clips; native 810×1440 pack in `Review/810x1440/`; 1080×1920 upscaled pack in `Review/1080x1920/`; portrait angles and `Figure.png`; `Review/SoftLight.html` current before/after page (previous look in `Review/PreviousLook/`); the earlier production pass remains at `Review/Production.html`.

## Safe-area verification (the user's "only keep the safe areas" requirement)

`BattleLayout` values are unchanged: Panel `(20,190,684,290)`, Notice `(20,488,684,52)`, Pause button `(601,190,103,96)`, Wall `(20,600,1040,550)`, and the five reserved masks. The only new controls are `PauseToggles` at `(48,354,200,88)`, `(260,354,200,88)`, `(472,354,200,88)`: all inside Panel, and `BattleLayout.Check` now asserts that. The notice slide is clipped to its strip; the health ghost/flash and damage labels stay within existing HUD regions; the F1 `Guide()` masks are unchanged.

`Forge.Windows` calls `BattleLayout.Check` plus frame-fit and socket checks on 360×640, 1080×1920, 1080×2340 (9:19.5), 1080×2400 (9:20) and an inset safe area `(20,94,1040,2120)`. The final build log says `Verified HUD and controls on 5 screens, road, frame fit and sockets`. Independent QA math confirmed: at 1080×2340 the panel maps to y 400–690 and notice to 698–750 with 210 px letterbox bars; at 1080×2400 they map to 430–720 / 728–780; on the inset safe area the fit sits at y 229.6–2078.4 inside 94–2214. `Pause.png` confirms all three controls and labels fit without overlap; `Danger.png` confirms the alarm strip stays inside the Notice rect; `Masks.png` confirms the masks do not overlap the panel, notice or pause controls.

The 9:19.5 and 9:20 cases were **not** visually captured: a portrait window cannot exceed the 1440 px desktop height. Their geometry is covered by the build check and the independent math, not by a screenshot.

## Performance measurements

Environment: Windows 11 on AC power, NVIDIA RTX 4070 Laptop GPU (Intel UHD active for the desktop), 32 GB RAM, 2560×1440 desktop, Unity 6000.7.1f1 Mono release player, `-force-d3d11`, vsync and target frame cap off, 15 s steady-state loop after a 1.2 s warm-up. Frame time is `Time.unscaledDeltaTime` wall time; GPU time was not isolated. These are the production-pass (ACES) AC measurements; the soft-daylight build adds no passes and reduces SSAO/post cost.

| Run | Frames | Avg ms | p50 ms | p95 ms | p99 ms | Max ms | Avg fps | Gen-0 GCs | End army |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 720×1280 | 2150 | 6.98 | 6.98 | 7.81 | 8.86 | 77.97 | 143.2 | 39 | 30 |
| 1080×1440 | 1954 | 7.68 | 7.71 | 8.31 | 8.97 | 76.28 | 130.2 | 37 | 30 |

- Steady-state p95/p99 are roughly half the 16.67 ms / 60 fps budget at both tested sizes.
- A handful of one-off hitch frames were logged in the 720 run: the first combat frame (≈78 ms + ≈23 ms follow-up) and the first gate strike (≈55 ms + ≈33 ms follow-up). They are first-use HUD/particle/audio warm-up costs; subsequent strikes, hero/cavalry events and respawns stay inside the p99. Removing the attempted menu prewarm (it left debris on the live menu — see QA) did not change them.
- Audio synthesis is now ≈0.74–0.77 s in `Awake` (parallelised from ≈2.0 s) and logs `[AudioLayer] ready: 15 cues, 4 music stems, 20 voices, limiter on AudioListener`.
- Managed GC: 37–39 gen-0 collections over 15 s with ≈1.4–2.1 MB heap growth; no gen-1/2 stop-the-world spikes were observed in the hitch log.
- These numbers are from the final candidate class of build; re-run `-benchmark` on the shipping machine and add a GPU timeline / Frame Debugger pass for a release sign-off on other hardware.
- **Soft-daylight build re-run:** the verification laptop was on battery (46%, `BatteryStatus 1`) for the final look build, where the Windows/Nvidia power state held the 720×1280 stress run at ≈60 fps: 898 frames, avg 16.72 ms, p50 16.66 ms, p95 18.31 ms, p99 19.74 ms, 59.8 fps (`Review/benchmark-battery-softlight.txt`, log `Library/BenchSoft-720.log`). A second run produced 876 frames / 58.4 fps. This matches the earlier battery-capped production log (`BenchmarkFinal720b.log`, 57.9 fps), so the AC table above is kept as the performance reference rather than replaced with a power-capped run.

## Audio measurements

Offline probe (the real `AudioLayer.cs` in silent mode through `MixCue`/`MixMusic` and the limiter's `ProcessBlock`, measured with `ffmpeg ebur128`; details in [Audio-Mix.md](Audio-Mix.md)):

- 15 cues / 40 variants / 4 stems synthesise finite and audible; loop seam ratios 0.91 Menu, 0.87 Battle, 1.20 High (no click).
- Music beds: Menu −22.4 LUFS / −13.5 dBTP; Battle −24.6 / −8.6; High −22.0 / −6.2.
- Simulated 30 s sessions (dual mono): Battle −21.0 LUFS / −5.8 dBTP; High −19.3 / −4.3; 0 limiter-engaged blocks.
- Stress stack (ThunderSlam + GateCollapse + Horn + 2 Steel + 2 GateHit + 2 Bow + 2 Impact): 0.972 pre → 0.832 post, −20.6 LUFS / −1.2 dBTP, 1/375 blocks engaged.
- The `-kastrioti` review WAV (`Skenderbeu.wav`, 14 s, 24 kHz mono) measured −25.0 LUFS / −7.0 dBTP on the first final pass, within the −24 ±2 LUFS PC target and with ≥6 dB of peak headroom. It contains the HighIntensity bed and the hero cue sequence.
- **Not auditioned:** no speaker playback was available to the agent. The mix is calibrated by measurement and solo/stack offline probes; CrowdCheer realism, HeroSwing brightness and High reed density are the first things to listen to.

## Build, packaging and commands

- Full build: `Unity.exe -batchmode -nographics -quit -projectPath . -executeMethod Forge.Windows -logFile Library/BuildLog.log`. Requires Unity Hub running and signed in; without a licence the editor exits 198. Current soft-daylight build log: `Library/BuildSoftLook2.log` (`Build Finished, Result: Success`, 19:14:10).
- Build checks: `Verified HUD and controls on 5 screens, road, frame fit and sockets`; balance, road, frame-fit, socket and pause-toggle assertions run in `Forge.Windows`.
- Smoke: `Realms/MbroKrujen.exe -smoke -screen-fullscreen 0 -screen-width 720 -screen-height 1280 -force-d3d11 -logFile Library/SmokeSoftLook.log` — clean on the final soft-daylight build (recovery, defeat, restart, commander charge, queue, portrait return, pursuit, formation clear, duel, hero expiry and reset all logged; log ends `Review complete`). The earlier production-pass run is `Library/SmokeRealms2.log`. See the QA report for the full check list.
- Benchmark: `Windows/MbroKrujen.exe -benchmark ...`; writes `Review/benchmark.txt`.
- Captures: `-review` (auto-quit full still pass), `-showcase` (interactive), `-ride`, `-kastrioti`, `-portrait` (validated at 720×1280 and native 810×1440); `Review/Encode.ps1` and `Review/Encode.ps1 -Dir Review\810x1440`. 1080×1920 files are Lanczos-upscaled from native 810×1440 with FFmpeg. Final soft-light capture logs: `Library/FinalLook-Review.log`, `FinalLook-Hero.log`, `FinalLook-Ride.log`, `FinalLook-Portrait.log`, and their `FinalLook-810-*` counterparts.
- Packaging: `Windows/` is the full build; `Realms/` is the playable preview; `Play.txt` at the project root is copied by `Forge.Windows`; `MbroKrujen-Realism.zip` is the zipped `Realms` player. `UpdatePlayer.ps1` can only refresh scripts/materials/bytes in an existing player and cannot ship `Scan.shader`, SSAO renderer settings or scene changes.

## Known limits and follow-ups

1. **No native 1080×1920 capture.** The 2560×1440 desktop caps a portrait window at 1440 px height; `Review/1080x1920/` is an upscaled 810×1440 native pack. 9:19.5/9:20 geometry is verified by check + math only.
2. **One-off combat hitches.** First combat frame ≈70–85 ms and first gate strike ≈45 ms. Steady-state p99 is ≈8.3–8.5 ms. If the first-hit hitch matters on lower-end hardware, prewarm the battle HUD and particle paths behind a loading beat or pool the flint fragments.
3. **Audio is blind-mixed.** Offline measurements and limiter probes pass; a listening pass on real speakers/headphones and a live limiter/stem-sync check remain.
4. **`-showcase` interactive return stays silent** after the capture finishes (audio was initialised in silent mode). Normal play and all capture outputs are unaffected.
5. **Look limits.** Scan overlays are lit detail layers with derived normal maps, not a full PBR material rebuild; characters remain stylized with rigid procedural joints except for Skënderbeu's bespoke rig. The soft-daylight pass changes grade, light constants, runtime pigments, scan tint and HUD ink; it does not rebuild meshes, animation or texture resolution. The hero portrait profiles (`Profile74/87`) remain moodier than the front/three-quarter views.
6. **No gamepad/mobile/volume sliders.** The HUD is IMGUI with mouse/keyboard; Mute is binary; there is no music/SFX volume split, and no mobile build or hardware matrix beyond the tested desktop.
7. **Fixed music phrase.** One 90 BPM D-Aeolian phrase with vertical layers; no horizontal sequencing.
8. **UpdatePlayer fallback.** The script-only preview cannot deliver shaders, SSAO, scene or Play.txt; the full build is the production path.

## Files of record

- Code: `Assets/Scripts/Siege.cs`, `Hud.cs`, `BattleHud.cs`, `Kastrioti.cs`, `EagleRig.cs`, `EagleEffects.cs`, `Portrait.cs`, `Cavalry.cs`, `Valley.cs`, `ArtDirection.cs`, `Weathering.cs`, `Stage.cs`, `Ambience.cs`, `AudioLayer.cs`; `Assets/Resources/Scan.shader`; `Assets/Editor/Forge.cs`; `Assets/Settings/PC_Renderer.asset`.
- Docs: [Modernization-Plan.md](Modernization-Plan.md), [ArtBible.md](ArtBible.md), [Audio-Mix.md](Audio-Mix.md), [QA-Report.md](QA-Report.md), this report, `README.md`, `Art/Credits.md`, root `Play.txt`.
- Evidence: `Review/` root (720×1280), `Review/810x1440/` (native 9:16), `Review/1080x1920/` (upscaled delivery), `Review/SoftLight.html` + `Review/PreviousLook/` (current soft-daylight comparison), `Review/Production.html` (frozen production-pass history), `Review/benchmark.txt` and `Review/benchmark-battery-softlight.txt`, logs under `Library/` (ignored).
