# Audio mix — Mbro Krujën

Date: 2026-12-20 · Engine: Unity 6000.7.1f1, URP 17.7.0, Windows player, C# 9, no packages.

This document describes the procedural audio layer added in `Assets/Scripts/AudioLayer.cs`:
its public API, the cue catalogue, the adaptive music score, the mix and limiter, the
offline measurements, the review-capture path, and the integration that is wired into
`Siege.cs`, `Kastrioti.cs`, `Cavalry.cs`, `Hud.cs` and `BattleHud.cs`.

Everything is synthesised in code at `Init` time. There are no audio assets, no AudioMixer
asset, no third-party samples and no new packages. The only project files owned by this pass
are `Assets/Scripts/AudioLayer.cs` and this document.

> **Status at a glance.** Compiles cleanly (C# 9, Unity 6000.7 managed DLLs) and all current
> scripts compile together against those DLLs in a scratch build. Cues, stems, loop seams,
> loudness and the limiter were measured offline with a scratch probe under `Library/`
> (git-ignored). It has **not** been listened to, and nothing was run through a Unity player,
> capture or `UpdatePlayer` in this pass — live playback, the listener-attached limiter and
> the review WAV still need the lead's runtime verification. See
> [Verification status](#verification-status) and [Known limits](#known-limits--follow-ups).

---

## 1. Design goals

- **Grounded late-medieval Balkan, not beeps.** A D Aeolian drone, frame-drum / darbuka
  groove, breathy ney-like melody, plucked çifteli-saz ostinato, a zurna-like reed riff and a
  war-horn call, built from decaying membranes, formant-filtered noise, inharmonic metal
  partials and plucked harmonics. No square-wave or pure-tone cues.
- **Distinct cues for each game event**, with round-robin variants plus per-shot pitch, gain
  and stereo-pan jitter so a volley or a gallop never repeats identically.
- **Adaptive music** built as vertical layers (one synchronised 4–8-bar loop, four stems)
  driven by an explicit `AudioState` — no restarts, no bar-quantised surprises, smooth
  crossfades and short music ducking under the largest impacts.
- **A script-managed mix with headroom.** Music, SFX pool and UI each have their own
  calibrated trims; a soft master limiter on the AudioListener is the safety net, not the
  mixer. Normal play peaks stay well below full scale.
- **Pre-generation only.** Every `AudioClip` and every PCM buffer is built once in `Init`;
  `Play` only selects a pooled `AudioSource`, sets scalar properties and calls `Play()`.
  There is no per-shot allocation and no per-frame GC in `Tick`, `Play`, `Pause` or mute.
- **Capture-safe.** In `-showcase`, `-ride`, `-kastrioti`, `-portrait`, `-review` and
  `-smoke` runs no `AudioSource` or `AudioClip` is created and nothing is played. A
  deterministic offline hook (`MixCue` / `MixMusic`) renders the same PCM into the review
  buffer on the fixed 30 fps clock.

---

## 2. Runtime architecture

```
AudioListener object (camera, created by Valley)
└── AudioMasterLimiter            OnAudioFilterRead -> linked block limiter + soft knee
                                    (last stage; covers every source in the scene)

Siege host GameObject
└── AudioLayer (child, runtime)
    ├── 20 × SFX AudioSource      2D, priority 100, round-robin pool for one-shots
    ├── 1 × UI AudioSource        2D, priority 32; UiClick stays audible while paused
    └── 4 × music AudioSource     2D, priority 0, loop = true, sample-aligned start
          stem 0  Drone   4 bars (10.667 s)   D2/A2/D3 partials, slow LFOs, air
          stem 1  Menu    8 bars (21.333 s)   ney melody + çifteli + soft frame drum
          stem 2  Battle  4 bars (10.667 s)   maqsum frame-drum groove + D/A bass pluck
          stem 3  High    8 bars (21.333 s)   shaker/ka 16ths + plucks + reed riff + horns
```

- All clips are **24 kHz mono** (`AudioLayer.SampleRate = 24000`), matching the existing review
  WAV pipeline. Unity resamples to the output rate. Stereo width comes from `panStereo` jitter
  on the 2D SFX pool (music is centred; dual-mono, no widening tricks).
- `Init` builds **40 cue variants** (15 cue kinds) and **4 music stems**, then attaches the
  limiter and starts the stems with `PlayScheduled(AudioSettings.dspTime + 0.12)` so the four
  layers are sample-aligned. Drone/Battle loop at 4 bars and Menu/High at 8 bars; the 4-bar
  stems therefore wrap exactly twice per 8-bar phrase.
- Loop seams are authored, not faded: melodic and percussive tails are folded back to the
  start (`FoldLoop`), the drone's partials are rounded to integer cycles per loop, and the
  LFOs are integer-cycle per loop. The offline seam check is in §6.
- **Memory:** ≈ 9.3 MB managed PCM (kept for `MixCue` / `MixMusic`) + ≈ 9.3 MB native
  `AudioClip` data + 25 `AudioSource` components. The managed PCM could be dropped in live
  runs if memory ever matters; it is only read by the offline review hooks.
- **Startup:** the offline probe measured **0.75–0.94 s** for `Init` synthesis on .NET 10
  (RyuJIT, no Unity). Unity Mono is usually slower, so budget roughly 1–2 s inside `Awake`.
  `Init` is the only expensive call; `Play`, `Tick`, `Pause`, `SetMuted` and `SetState` do
  not allocate or synthesise. If startup becomes a problem, the cheapest levers are
  parallelising the four stem builds, shortening the 8-bar stems to 4 bars, or starting
  audio one frame after the menu appears.

---

## 3. Public API

All types are in the global namespace (like the rest of the project's runtime scripts) and
live in `Assets/Scripts/AudioLayer.cs`.

```csharp
public enum AudioCue
{
    BowRelease = 0, ArrowImpact = 1, SteelHit = 2, GateHit = 3, GateCollapse = 4,
    CrowdCheer = 5, Horn = 6, Bell = 7, Hoof = 8, HeroSwing = 9, ThunderSlam = 10,
    UiClick = 11, Footstep = 12
}

public enum AudioState
{
    Menu = 0, Battle = 1, HighIntensity = 2, Boss = HighIntensity
}
```

`AudioState.Boss` is an alias for `HighIntensity`; `SetState` clamps any out-of-range value to
the three states.

```csharp
public sealed class AudioLayer
{
    public const int SampleRate = 24000;   // 24 kHz mono synthesis / offline mix rate
    public const int MusicLayers = 4;
    public const int MaxVoices = 20;

    public bool IsInitialized { get; }
    public bool IsSilent { get; }          // capture/smoke mode or explicit silent
    public bool IsMuted { get; }
    public bool IsPaused { get; }
    public AudioState State { get; }
    public bool HasLimiter { get; }
    public bool LimiterOnListener { get; } // true when attached to the AudioListener object

    public static bool DetectCaptureRun(); // -showcase -ride -kastrioti -portrait -review -smoke

    // --- required API ---
    public void Init(GameObject host, bool mute = false, bool silent = false);
    public void Play(AudioCue cue, float volume = 1f);
    public void SetState(AudioState state);
    public void SetMuted(bool mute);
    public void Pause(bool paused);
    public void Tick(float dt);

    // --- lifecycle / helpers ---
    public void Shutdown();                            // optional; called from Siege.OnDestroy
    public float CueSeconds(AudioCue cue);
    public float MusicLoopSeconds(int layer);          // seeds: 0 Drone, 1 Menu, 2 Battle, 3 High

    // --- deterministic offline review hooks (24 kHz mono destination) ---
    public bool MixCue(AudioCue cue, float volume, float[] destination, int startSample);
    public bool MixMusic(AudioState state, float seconds, float[] destination, int startSample, float gain = 1f);
}
```

`AudioMasterLimiter` is a second top-level type in the same file: a runtime-only
`MonoBehaviour` with `OnAudioFilterRead`, added to the AudioListener's GameObject with
`AddComponent` and configured by `AudioLayer` (`threshold = 0.84`, `knee = 0.76`,
`ceiling = 0.90`, `releaseSeconds = 0.14`). It is never serialised in the scene. Unity can
resolve `AddComponent` for a MonoBehaviour whose class name does not match the script file
name, but it cannot be attached from the Inspector — Unity may print a script-naming notice
on import; that is expected and harmless. Its `ProcessBlock(float[] data, int channels, int
sampleRate)` is public so the offline probe exercises the exact same DSP.

### 3.1 Semantic notes

- **`Init(host, mute, silent)`** — build everything once; attaches the limiter; starts the
  Menu bed unless muted. The host is `Siege`'s GameObject; the audio child is nested under it.
  `silent` forces silent mode. Even when `silent` is false, `DetectCaptureRun()` is consulted,
  so passing `capture || smoke` from `Siege` is explicit belt-and-braces rather than the only
  guard. Calling `Init` twice shuts the previous instance down first. In silent mode the PCM
  is still built (so `MixCue`/`MixMusic` work) but **no `AudioSource` / `AudioClip` and no
  limiter are created, and nothing plays**.
- **`Play(cue, volume)`** — `volume` is a 0..1 trim on top of the calibrated per-cue trim
  (the tree's existing calls use values like `.58`, `.8`, `.9`). Drops the call while muted,
  silent, or paused. `UiClick` is the exception: it plays on its own UI source while paused so
  the pause overlay stays audible. Variant selection is round-robin per cue; pitch (±0.12–1.3
  semitones depending on the cue), gain (±0.3–1.0 dB) and pan (±0–0.30) are deterministic from
  a seeded xorshift stream, so a given call sequence always produces the same variants.
  `Play` never allocates and never creates a clip. Large cues also set the music duck
  envelope (see §5).
- **`SetState(state)`** — no-op if unchanged. Records the state, selects a crossfade duration
  (1.5 s into/out of Menu, 0.8 s into HighIntensity/Boss, 1.6 s back down to Battle), starts
  the music if it has not started, and lets `Tick` move the stem weights. Safe before `Init`
  (stored, applied when the bed starts) and in silent mode (recorded only).
- **`SetMuted(bool)`** — muting stops the one-shot voices and UI source and pauses the music
  stems (loop position kept); unmuting resumes the bed with a fade-in driven by `Tick`.
  Safe before `Init`.
- **`Pause(bool)`** — pausing stops in-flight SFX and pauses the music stems (position kept);
  resuming unpauses them and fades the stems in from zero over the current state fade.
  `UiClick` is not paused. `Pause` composes with mute and state changes; `Tick` should keep
  running while paused (the tree calls it from `LateUpdate` with `Time.unscaledDeltaTime`).
- **`Tick(dt)`** — advances stem crossfades, the fade-in after start/unmute/unpause and the
  duck envelope, writes stem volumes, and retries attaching the limiter if the listener was
  not available at `Init`. Allocation-free. **Call it every frame, including while paused**
  (otherwise the bed cannot fade in on start/unmute/resume).
- **`Shutdown()`** — stops the sources, destroys the audio child, the limiter and the runtime
  clips, and resets the instance. Safe to call twice; `Siege.OnDestroy` calls it.
- **`MixCue` / `MixMusic`** — see §7. They advance the same variant/jitter stream as `Play`
  and ignore mute/pause/silence, so the review mix is deterministic and identical to what the
  live mix would select. `Play` returns before selecting a variant in silent mode, so the
  tree's pattern (`Play` live + `MixCue` in review) never double-advances.

### 3.2 Recommended state driver (as wired)

`Siege.LateUpdate` currently computes the state once per frame and calls `Tick` first:

```csharp
float udt = Time.unscaledDeltaTime;
audio.Tick(udt);
bool high = eagle != null || charging
         || (mode == Mode.March && wave % 3 == 0 && (army.Count > 0 || reserve > 0));
audio.SetState(mode == Mode.Ready ? AudioState.Menu
              : high ? AudioState.HighIntensity
              : AudioState.Battle);
```

This gives: Menu on the opening screen; Battle during normal waves; HighIntensity during
boss waves, while Skënderbeu is on the field and during the cavalry charge. Because state
changes crossfade over 0.8–1.6 s and repeated calls are ignored, the only thing to watch is
oscillation around a condition boundary (for example a boss wave ending); the existing
`army.Count > 0 || reserve > 0` test is stable for a whole wave. If a gate-health trigger is
added later, use hysteresis (enter below 30 %, leave above 40 %).

---

## 4. Cue catalogue

Clips are peak-normalised to 0.98, then scaled by a calibrated per-cue trim so
`Play(cue, 1f)` contributes the design peak below. The "measured" columns are the probe's
first-variant peak and RMS after jitter and resampling (`Library/AudioProbe`, `MixCue` at
volume 1); peaks vary ±jitter between shots.

| # | Cue | Var. | Len | Design trim | Probe peak v0 | Probe RMS v0 | Pitch ± | Gain ± | Pan ± | Music duck | Construction (all synthesised) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | `BowRelease` | 3 | 0.28 s | 0.146 | 0.150 | −37.6 dBFS | 1.0 st | 0.9 dB | 0.14 | — | falling bowstring thwip (560→160 Hz) + low body + string partials + short fletching whoosh |
| 1 | `ArrowImpact` | 3 | 0.30 s | 0.195 | 0.196 | −34.7 dBFS | 1.2 st | 0.9 dB | 0.22 | — | low thud 122→52 Hz, 3 woody modes, broadband punch, quiet 34 Hz shaft rattle |
| 2 | `SteelHit` | 4 | 0.58 s | 0.207 | 0.211 | −36.5 dBFS | 0.8 st | 0.8 dB | 0.18 | 0.14 s × 0.90 | 6 inharmonic metal modes (detuned pairs), bright transient, clank noise, low body; variants shift base pitch 1030–1330 Hz |
| 3 | `GateHit` | 3 | 0.78 s | 0.281 | 0.285 | −32.9 dBFS | 0.45 st | 0.6 dB | 0.06 | 0.22 s × 0.86 | heavy 92→44 Hz thud, damped beam modes 104–310 Hz, timber crack, faint iron-band ring, splinter rattle |
| 4 | `GateCollapse` | 2 | 2.70 s | 0.378 | 0.369 | −30.4 dBFS | 0.3 st | 0.4 dB | 0 | 1.30 s × 0.52 | sub boom 68→28 Hz, timber crash, 3 resonant beams, 9 cracking timbers, 2.5 s rumble, 12 debris crackles, echo |
| 5 | `CrowdCheer` | 2 | 2.70 s | 0.207 | 0.206 | −31.1 dBFS | 0.35 st | 0.5 dB | 0 | 1.00 s × 0.68 | 22 formant-filtered shouted "voices" (4 vowels, up/down contour), band-noise roar bed, 34 claps, echo |
| 6 | `Horn` | 2 | 1.90 s | 0.244 | 0.231 | −27.9 dBFS | 0.15 st | 0.3 dB | 0 | 0.70 s × 0.70 | war-horn rising fifth D3→A3 over a D2 pedal: 10 formant-weighted saw harmonics, scoop, vibrato, breath, echo |
| 7 | `Bell` | 2 | 2.20 s | 0.195 | 0.171 | −33.2 dBFS | 0.12 st | 0.3 dB | 0 | 0.40 s × 0.84 | bronze bell in D5: hum/prime/tierce/quint/nominal + 5 upper partials as detuned pairs, strike transient, echo |
| 8 | `Hoof` | 4 | 0.17 s | 0.116 | 0.113 | −40.2 dBFS | 1.3 st | 1.0 dB | 0.30 | — | low shod-hoof thump 135→72 Hz, clop modes 215/430/760 Hz, dirt scuff, tiny bright click; 4 pitch variants |
| 9 | `HeroSwing` | 3 | 0.34–0.42 s | 0.183 | 0.174 | −32.5 dBFS | 0.9 st | 0.8 dB | 0.12 | — | swept band-pass whoosh (peak at ~42 %), soft upper band, low air body, faint 2.1 kHz blade ring; 3 sweep timings |
| 10 | `ThunderSlam` | 2 | 2.50 s | 0.354 | 0.327 | −29.7 dBFS | 0.25 st | 0.4 dB | 0 | 0.95 s × 0.50 | sub drop 66→27 Hz, 120→48 Hz boom, impact crack, low wing/body noise, 2.3 s rumble, crackles, echo |
| 11 | `UiClick` | 3 | 0.10 s | 0.098 | 0.097 | −43.5 dBFS | 0.5 st | 0.5 dB | 0.05 | — | warm wooden/brass tick: 3 damped modes 820/1240/1810 Hz, 240 Hz thock, tiny click noise |
| 12 | `Footstep` | 3 | 0.18 s | 0.067 | 0.070 | −43.7 dBFS | 1.2 st | 1.0 dB | 0.16 | — | soft earth/stone step: 105→62 Hz thump, muffled scuff, short grit noise (the hero's boots; not a hoof) |
| 13 | `HoundRoar` | 2 | 1.05–1.35 s | 0.315 | not re-probed | not re-probed | 0.6 st | 0.8 dB | 0.10 | 0.55 s × 0.72 | rough glottal pulse train (86/74 Hz) through two moving throat formants, band-noise breath, low-pass body, 62→38 Hz sub pedal and a short echo; v0 short pounce growl, v1 longer rising summon/terror howl |
| 14 | `HoundFeast` | 2 | 0.82–0.92 s | 0.285 | not re-probed | not re-probed | 0.75 st | 0.85 dB | 0.14 | 0.28 s × 0.82 | wet tearing band, low growl bed, five uneven bone crunches (short 220–390→70 Hz thumps plus bright 2.5 kHz cracks) and a breath tail |

`Footstep` replaces the old `bootStep` cue without making the hero sound like a horse.
`HoundRoar` and `HoundFeast` were added with the Qeni i Sharrit pass; all other cues map
one-to-one to the original requested list. `CueSeconds(cue)` returns the first variant's
length. The new hound cues have not been through the offline probe table above yet.

Sound-design notes (verified by spectral peaks in §6):

- `Horn` peaks at 223/146/445 Hz → A3/D3 plus the D2 pedal, a rising fifth. `Bell` peaks at
  293/586/1166 Hz → D-bell partials in the score's key, so rewards and wave clears do not
  fight the bed. `SteelHit` peaks around 1.1–2.8 kHz (metal), `GateHit`/`GateCollapse` around
  90–160 Hz (timber mass), `HeroSwing` sits around 1.9–3.6 kHz (air/blade), `UiClick` at
  205/750/1107/1582 Hz (wood/brass tick).
- `CrowdCheer` is a designed distant swell (formant voices + roar + claps), not a recording;
  it is kept modest under the wave-clear `Bell` and should read as "the defenders raise a
  cheer", not as intelligible speech.

---

### 4.1 Tunes for heroes and gifts (2026-12-28)

Cues 18–27 are short tunes in D, built in `Assets/Scripts/Motifs.cs`. Each arrival has its own
instrument, so that it can be told apart with closed eyes.

| # | Cue | Plays when |
|---|---|---|
| 18 | `Skenderbeu` | Skënderbeu arrives |
| 19 | `Isa` | Isa Boletini arrives |
| 20 | `Adem` | Adem Jashari arrives |
| 21 | `Howl` | the wolf arrives |
| 22 | `Ride` | the riders arrive |
| 23 | `Squad` | the squad arrives |
| 24 | `GiftPetals` | show: rose petals |
| 25 | `GiftStars` | show: falling stars |
| 26 | `GiftGold` | show: gold rain |
| 27 | `Crown` | the best defender gets the crown |
| 28 | `GiftBells` | show: four strokes of the bells |
| 29 | `GiftDrums` | show: the tupan alone |
| 30 | `GiftHearts` | show: a shepherd's flute |
| 31 | `GiftFires` | show: flames and a horn that swells |
| 32 | `GiftDance` | show: a dance in seven eighths on the çifteli |
| 33 | `GiftCannon` | show: four cannon |
| 34 | `GiftRockets` | show: whistles, bursts and trumpets |
| 35 | `GiftEagle` | show: the cry of an eagle, then a wide chord |
| 36 | `GiftStorm` | show: wind, thunder and low brass |

The tune of a gift starts with its letters (`RunGifts` in `GiftShow.cs`), so two gifts never sound at once.

Viewers hear the game through a phone, which plays little below about 400 Hz. Gate hits, arrow
impacts, slams, hooves and the drone therefore got an upper knock or more upper tones. Loudest
50 ms, through a 400 Hz high-pass that stands in for a phone:

| Cue | Before | After |
|---|---|---|
| Gate hit | −32.9 dB | −28.0 dB |
| Arrow impact | −36.0 dB | −31.3 dB |
| Hoof | −43.3 dB | −39.3 dB |
| Ground slam | −29.0 dB | −27.8 dB |
| Gate collapse | −26.0 dB | −24.3 dB |

The most crowded moment tried (big gift, Adem, riders, two gate hits, slam, cheer and horn within
one second) peaks at 0.78, below the limiter. These are measurements: nobody has listened to the
new sounds yet. There are no spoken shouts; the crowd's "Hej!" is synthetic.

## 5. Adaptive music

**Score.** D Aeolian (D E F G A Bb C), 90 BPM, 4/4, 24 kHz. 16000 samples per beat, 64000 per
bar. The 8-bar phrase is 21.333 s; the 4-bar loop is 10.667 s. All stems share the same
timeline and key, so any vertical combination is consonant.

| Stem | Loop | Content |
|---|---:|---|
| 0 Drone | 4 bars (10.667 s) | D2/A2/D3 partials rounded to integer cycles/loop, two detuned D2 pairs for slow beating, integer-cycle LFOs, quiet moving air. The bed under every state. |
| 1 Menu | 8 bars (21.333 s) | Ney-style melody (D4 E4 F4 G4 A4 Bb4 C4, grace scoops on phrase starts, delayed vibrato, breath + chiff); soft plucked çifteli quarter-note ostinato (D3 A3 D4 A3, F3 variation in bars 5–6); gentle frame drum (dum bar start, soft tek on beat 3, small fill at bars 4 and 8); open-air echo. |
| 2 Battle | 4 bars (10.667 s) | Maqsum-family frame-drum groove: dum on beats 1 and 3, teks on the off-8ths, ghost kas, extra teks in bars 2 and 4, a rolling tek fill in bar 4; driving plucked bass ostinato on D2/A2 with a C3 turnaround in bar 4. |
| 3 High | 8 bars (21.333 s) | 16th-note shaker with accents, ghost ka clatter and extra teks on 4/12, 8th-note plucked ostinato (D3 A3 D4 A3 / F3), a zurna-like reed riff in D Aeolian that lifts to D5 in bars 5–6, and low D3+A3 horn stabs on bars 1/3/5/7. |

**Vertical mix.** `StateMix` in `AudioLayer.cs` is the steady-state stem volume on
peak-0.98-normalised stems. `Tick` crossfades `layerWeight` 0↔1 and applies the state's stem
trim; a stem with a non-zero trim in a state is "on", a zero trim is "off".

| State | Drone | Menu | Battle | High | Fades |
|---|---:|---:|---:|---:|---|
| `Menu` | 0.085 | 0.170 | — | — | 1.5 s in/out of Menu |
| `Battle` | 0.115 | — | 0.305 | — | 1.6 s when returning to Battle |
| `HighIntensity` / `Boss` | 0.125 | — | 0.260 | 0.335 | 0.8 s when entering |

So `Battle → High` keeps the drum/bass layer (lowered from 0.305 to 0.260) and fades the
high layer in on top; `High → Battle` fades the high layer out and restores the battle trim;
`Menu ↔ Battle` swaps the menu melody for drums/bass. Because the stems never restart, the
groove stays in time through every transition.

**Ducking.** Large cues briefly pull the music bed down (a sidechain substitute, no
compressor asset): `Tick` moves `duckGain` toward the active duck target in 90 ms and releases
toward 1 in 0.5 s. Duck windows and depths are in the cue table: `ThunderSlam` (0.95 s × 0.50),
`GateCollapse` (1.30 s × 0.52), `CrowdCheer` (1.00 s × 0.68), `Horn` (0.70 s × 0.70),
`Bell` (0.40 s × 0.84), `GateHit` (0.22 s × 0.86), `SteelHit` (0.14 s × 0.90). The deepest
active duck wins; the bed recovers within ~0.5 s. The offline `MixMusic` hook deliberately
does not model ducking (it renders the steady bed).

**Loop seam check.** The probe mixed each state for 24 s (so the loop wraps at least once)
and compared the largest adjacent-sample step within ±128 samples of the loop boundary with
the 99.9th percentile of all adjacent steps in the track:

| State | Loop boundary | max step near seam | 99.9th percentile step | ratio |
|---|---:|---:|---:|---:|
| Menu | 21.333 s | 0.066 | 0.073 | 0.91 |
| Battle | 10.667 s | 0.142 | 0.163 | 0.87 |
| HighIntensity | 21.333 s | 0.407 | 0.338 | 1.20 |

A ratio near or below 1 means the seam is no larger than ordinary waveform motion — no click
or gap. (The High ratio is 1.2 because its loop boundary falls inside a dense shaker/reed
passage, where the typical step is already large.)

---

## 6. Mix levels, limiter and offline measurements

### 6.1 Method

A scratch probe under `Library/AudioProbe/` (git-ignored, not shipped) compiles the real
`Assets/Scripts/AudioLayer.cs` against a minimal UnityEngine stub and runs it in silent mode.
It calls only the public offline hooks (`MixCue`, `MixMusic`) and the limiter's
`ProcessBlock`, writes 16-bit WAVs and a `report.txt`, then `ffmpeg` 9.0.2 `ebur128=peak=true`
measures integrated loudness and true peak. The probe's simulated "sessions" are synthetic
event schedules (three-arrow volleys every 0.8 s, gate hits, a 5-rider hoof run, hero
swings/steel/slams, horn/bell/cheer/collapse) — dense, not a recording of real play.
`Loudness` numbers are ITU-R BS.1770 integrated LUFS on **stereo dual-mono** buffers (the
centre-panned live output) except the review simulation, which is mono like the existing
`Review/Skenderbeu.wav`. True peak is ffmpeg's `True peak: Peak` value in dBFS.

Everything below is **offline analysis, not listening**. It proves levels, headroom, loop
continuity and gross spectral placement; it cannot prove that a cue "sounds good".

### 6.2 Music beds (24 s, stereo dual-mono, `MixMusic` at gain 1)

| State | Integrated | True peak | Per-bar RMS range | Spectral centroid | Dominant peaks |
|---|---:|---:|---|---:|---|
| Menu | −22.4 LUFS | −13.5 dBTP | −25.5 … −24.4 dBFS | 689 Hz | 293, 76, 352, 439 Hz |
| Battle | −24.6 LUFS | −8.6 dBTP | −27.1 … −24.3 dBFS | 387 Hz | 76, 111, 223, 146 Hz |
| HighIntensity | −22.0 LUFS | −6.2 dBTP | −25.7 … −23.3 dBFS | 1755 Hz | 76, 111, 223, 146 Hz |

The per-bar RMS shows the intended dynamics: Battle's bar-4 fill is ~2.8 dB hotter than its
quiet bars; High accents bars 4 and 8; Menu holds a steady bed. Spectra confirm D/A
fundamentals (76/111/146/223/293 Hz) with the high layer adding reed energy above 1.5 kHz.

### 6.3 Simulated sessions through the limiter

Each session is a steady music bed (the selected state) plus the synthetic SFX schedule,
processed block-wise (512 frames at 24 kHz = the same 21.3 ms block duration as 1024 frames
at 48 kHz) by a fresh `AudioMasterLimiter` on stereo dual-mono.

| Session | Length | Pre-limit peak | Post-limit peak | Integrated | True peak | Limiter-engaged blocks |
|---|---:|---:|---:|---:|---:|---:|
| Menu + 5 UI clicks | 12 s | 0.202 | 0.202 | −22.4 LUFS | −13.5 dBTP | 0 / 563 |
| Battle + full SFX schedule | 30 s | 0.513 | 0.513 | −21.0 LUFS | −5.8 dBTP | 0 / 1407 |
| HighIntensity + boss-weighted SFX | 30 s | 0.601 | 0.601 | −19.3 LUFS | −4.3 dBTP | 0 / 1407 |
| Deliberate stress stack (ThunderSlam + GateCollapse + Horn + 2×SteelHit + 2×GateHit + 2×Bow + 2×ArrowImpact on a High bed) | 8 s | 0.972 | 0.832 | −20.6 LUFS | −1.2 dBTP | 1 / 375 |

Reading: the music beds sit around −22 to −25 LUFS; a busy battle lands near −21 LUFS and a
boss/high-intensity fight near −19 LUFS, inside the usual −24 ±2 LUFS PC/TV reference band
for the bed and a little above it only at the busiest moments (which is a deliberate game-mix
choice). Normal play never reaches the limiter; a worst-case pile-up is caught, with the
post-limit sample peak at 0.832 (true peak −1.2 dBTP). The limiter's attack is per block (no look-ahead
buffer): it reads the block's peak and scales that same block before writing, so a block
cannot overshoot; release is exponential (~140 ms).

**Limiter ceiling check:** 3.2-amplitude (over-full-scale) sine bursts into both channels
through 200 blocks produced a worst output of **0.8323** (the soft knee compresses the
threshold-level 0.84 shoulder; the asymptotic ceiling is 0.90). Steady loud blocks no longer
drift upward during release (a bug caught by this check and fixed before the numbers above).

### 6.4 Hero review simulation

`Review/Skenderbeu.wav` is mono 24 kHz; the current `Siege.WriteReviewAudio` adds the
HighIntensity bed with `MixMusic(..., gain .88)` and writes `31500 · fade · tanh(x)`. The
probe simulated a plausible 14 s replay (Horn at start, 0.48 s arrow cadence with impacts,
Bell + summon horn at 5.67 s, hero swings/steel/footsteps from 6.25 s, heavy slam every fourth
swing):

| | Old `Review/Skenderbeu.wav` (measured) | Simulated new review |
|---|---:|---:|
| Integrated | −22.1 LUFS | −24.1 LUFS |
| True peak | −2.0 dBFS | −7.2 dBTP |
| Pre-tanh peak | — | 0.491 |

So the new review is about 2 dB quieter with ~5 dB more headroom. If exact parity with the
old clip is wanted, raise the `MixMusic` gain or the writer gain; it is not needed for
headroom. The real review depends on the actual event schedule, so measure the written WAV
after the lead's `-kastrioti` run.

### 6.5 Cue levels and spectral sanity (first variant, volume 1)

| Cue | Peak | RMS | Centroid | Strongest bins (Hz) |
|---|---:|---:|---:|---|
| BowRelease | 0.150 | −37.6 dBFS | 497 Hz | 217, 234, 252, 270 |
| ArrowImpact | 0.196 | −34.7 dBFS | 108 Hz | 164, 281, 650, 680 |
| SteelHit | 0.211 | −36.5 dBFS | 1469 Hz | 1078, 1629, 2139, 2842 |
| GateHit | 0.285 | −32.9 dBFS | 90 Hz | 94, 141, 451, 205 |
| GateCollapse | 0.369 | −30.4 dBFS | 157 Hz | 82, 135, 158, 205 |
| CrowdCheer | 0.206 | −31.1 dBFS | 1005 Hz | 521, 545, 574, 598 |
| Horn | 0.231 | −27.9 dBFS | 1628 Hz | 223, 445, 146, 662 |
| Bell | 0.171 | −33.2 dBFS | 574 Hz | 293, 586, 1166, 697 |
| Hoof | 0.113 | −40.2 dBFS | 111 Hz | 76, 146, 334, 1043 |
| HeroSwing | 0.174 | −32.5 dBFS | 3643 Hz | 1881, 2133, 3334, 2215 |
| ThunderSlam | 0.327 | −29.7 dBFS | 117 Hz | 152, 129, 205, 258 |
| UiClick | 0.097 | −43.5 dBFS | 502 Hz | 205, 750, 1107, 1582 |
| Footstep | 0.070 | −43.7 dBFS | 181 Hz | 668, 562, 750, 475 |

Cues are deliberately transient and peaky; the music carries the sustained RMS, and the
cue trims bring the sum into the session levels above. `CrowdCheer` and `Horn` are the
sustained cues and read correspondingly louder in RMS for their peak; `UiClick` and `Footstep`
are quiet by design.

---

## 7. Capture / review behaviour

`AudioLayer.DetectCaptureRun()` recognises `-showcase`, `-ride`, `-kastrioti`, `-portrait`,
`-review` and `-smoke`. `Init(host, mute, silent)` treats `silent || DetectCaptureRun()` as
silent mode, so captures stay quiet even if the caller forgets the flag.

In silent mode:

- no `AudioSource`, `AudioClip` or limiter is created; `Play`, `Pause`, `SetMuted`, `SetState`
  and `Tick` never touch audio hardware;
- PCM for all cues and stems is still built, so the review hooks work;
- `MixCue` / `MixMusic` are deterministic (seeded variants/jitter, fixed loop start) and do
  not consult mute, pause, ducking or state fades.

The current `Siege.cs` wiring is:

```csharp
// Awake
audio.Init(gameObject, mute, capture || smoke);
audio.SetState(AudioState.Menu);

// one wrapper used by every cue call
void Play(AudioCue cue, float volume = 1f)
{
    if (!mute && !capture && !smoke) audio.Play(cue, volume);
    if (reviewAudio != null && frame >= firstShot && frame <= lastShot)
        audio.MixCue(cue, volume, reviewAudio, (frame - firstShot) * samplesPerFrame);
}

// WriteReviewAudio, before the int16/tanh writer
audio.MixMusic(AudioState.HighIntensity, (lastShot - firstShot + 1) / 30f, reviewAudio, 0, .88f);
```

`audioRate` stays 24000 and `samplesPerFrame = audioRate / 30 = 800`, matching
`AudioLayer.SampleRate`. `MixCue` is pre-limiter; the existing `31500 · fade · tanh(x)` in
`WriteReviewAudio` is the final ceiling (as before). `MixMusic` applies a 0.3 s fade-in and a
0.5 s fade-out inside the 14 s review so the bed does not start or end abruptly.

If the lead later wants a different review character, `MixMusic` accepts any state
(`Battle` is a lighter alternative to `HighIntensity`) and a gain; `MixCue` accepts the same
relative volumes the live calls use. Omitting `MixMusic` would leave the hero review at the
cue-only level, quieter than the live mix.

---

## 8. Integration map (as currently wired in the tree)

The audio pass touched only `AudioLayer.cs` and this document; the lead wired the call
sites. Current mapping (line numbers approximate; search on the cue name if they shift):

| Event / old sound | Current call | Where |
|---|---|---|
| Start / restart match | `Play(AudioCue.Horn, .85f)` | `Siege.ResetMatch` |
| Boss wave start | `Play(AudioCue.Horn, .8f)` (+ `HudWaveBanner`) | `Siege.Begin` |
| Reward / upgrade / repair | `Play(AudioCue.Bell)` | `Siege.Award`, `Siege.Fire` repair |
| Wave cleared | `Play(AudioCue.Bell); Play(AudioCue.CrowdCheer, .8f)` + `Actor.Cheer` | `Siege.Tick` |
| Arrow release (old `twang`) | `Play(AudioCue.BowRelease, .8f)` | `Siege.Tick` arrow loop |
| Arrow hit (old `clash` on `Hit`) | `Play(AudioCue.ArrowImpact, .58f)` | `Siege.Hit` |
| Gate damaged (old `drum`) | `Play(AudioCue.GateHit)` | `Siege.Strike` |
| Gate collapses / defeat (old `drum`) | `Play(AudioCue.GateCollapse)` | `Siege.Defeat` |
| Hero swing (old `swish`) | `Play(AudioCue.HeroSwing, .9f / .7f / .75f)` | `Kastrioti.Engage`, `Kastrioti.Duel` |
| Hero heavy contact (old `thunder`) | `Play(AudioCue.ThunderSlam, 1f)` | `Kastrioti.BladeHit` |
| Hero steel contact (old `steel`) | `Play(AudioCue.SteelHit, .9f)` (+ `GateHit, .6f` on heavy) | `Kastrioti.BladeHit` |
| Hero footsteps (old `bootStep`) | `Play(AudioCue.Footstep, .5f / .28f)` | `Kastrioti.Duel` |
| Summon Skënderbeu | `Play(AudioCue.Horn, .9f)` | `Kastrioti.Summon` |
| Cavalry charge order | `Play(AudioCue.Horn, .9f)` | `Cavalry.DeployCharge` |
| Cavalry trample (old `drum` + `clash`) | `Play(AudioCue.GateHit, .7f); Play(AudioCue.SteelHit, .8f)` (throttled 85 ms) | `Cavalry.Trample` |
| Hoofbeats (old `hoofbeat`) | `Play(AudioCue.Hoof, lane==0 ? .7f : .42f)` | `Cavalry.UpdateCharge` |
| Lobby crest select (old `bell`) | `Play(AudioCue.UiClick, .8f)` | `Hud.Lobby` |
| Hound summon, howl, pounce growl | `Play(AudioCue.HoundRoar, .64f–1f)` | `Qeni.SummonQeni`, `Qeni.BeginQeniPounce`, `Qeni.QeniHowl` |
| Hound feed / crunch and mauling | `Play(AudioCue.HoundFeast, .68f–.95f)` (with `ThunderSlam` + `GateHit` on the crush) | `Qeni.QeniFeed`, `Qeni.QeniImpact` |
| Pause on/off | `audio.Pause(paused)` / `audio.Pause(true/false)` | `Siege.Update`, `Hud.Overlay`, `BattleHud`, `Siege.OnApplicationFocus` |
| Mute toggle | `Mute()` → `audio.SetMuted(mute)` | `Siege.Mute` (M key and HUD button) |
| Per-frame drive | `audio.Tick(Time.unscaledDeltaTime)` then `audio.SetState(...)` | `Siege.LateUpdate` |
| Cleanup | `audio.Shutdown()` | `Siege.OnDestroy` |

The old fields/helpers are gone from the scripts (`sound` AudioSource, `twang/clash/drum/horn/
bell`, `SwordSound`, `swish/steel/thunder/bootStep`, `hoofbeat`, `Cue(...)`). `Valley.cs`
still adds the single `AudioListener` on the camera; it is the limiter host.

### Notes for runtime verification

1. **Look for this line in the player log** after start-up:
   `[AudioLayer] ready: 15 cues, 4 music stems, 20 voices, limiter on AudioListener, synth N ms`.
   - `limiter on AudioListener` = the limiter found the camera's listener and should be
     processing the master mix.
   - `limiter on audio root` = no `AudioListener` was found at `Init` (the limiter then only
     sits on the audio child); `Tick` retries while it is null. If that appears, check the
     order of `new Valley()` vs `audio.Init` in `Awake`.
   - `limiter unavailable` = `AddComponent` failed; normal play still has headroom, but the
     stress-stack ceiling would be lost.
   - `AudioMasterLimiter` is a runtime-only component in `AudioLayer.cs`; a Unity script-naming
     notice on import is expected and not an error.
2. **Limiter on the listener is the one live-specific assumption.** Unity's documented use of
   `OnAudioFilterRead` on an AudioListener is to process the final mix, and 6000.7.1f1 is past
   the 6000.6 fix for enabling such a filter (UUM-116871). It could not be exercised without a
   player launch. Worst realistic session peak measured offline is 0.601; only the artificial
   stack reaches 0.972 pre-limiter, so even if the limiter were bypassed the audible mix would
   not clip in normal play.
3. **Music start / fades need `Tick`.** It is called from `LateUpdate` with unscaled dt, so
   pause-menu frames and the menu screen are covered. If `Tick` were removed, the bed would
   stay silent on start/unmute/resume.
4. **`-showcase` returns to the menu via `FinishDemo`.** `FinishDemo` clears `capture`, but
   `AudioLayer` latched silent mode at `Init` (it created no sources), so a process started
   with `-showcase` stays silent if the user keeps interacting after the capture. Normal play
   and all capture output are unaffected. If interactive audio after a showcase run matters,
   it needs a small `SetSilent(false)` toggle (builds clips/sources on demand); not added here
   to keep the pass scoped.
5. **`-smoke` and `-portrait`**: silent; no review mix is written. `-ride` is silent and has
   no review WAV. `-kastrioti` is the only mode that writes `Review/Skenderbeu.wav`, now with
   the music bed described above.
6. **Mute state**: `Awake` reads the `Muted` PlayerPref before `Init`; starting muted starts
   with no music and no sources playing; unmuting starts the bed with a fade-in. `M` and the
   pause-overlay button both go through `Mute()`.
7. **State driver**: currently `HighIntensity` = hero on field, cavalry charging, or a boss
   wave (`wave % 3 == 0` with enemies/reserve remaining). Adding low-gate-health intensity is a
   one-line change in `LateUpdate`, with hysteresis recommended.

### Suggested follow-ups (not required for the pass)

- Verify the limiter in the live player (log line + a loud stress moment); measure the
  generated `Review/Skenderbeu.wav` and `MbroKrujen.mp4` audio with `ebur128` after capture.
- Listen to the cues and stems on speakers/headphones; the main open questions are the
  synthetic `CrowdCheer` realism, the `HeroSwing` brightness (centroid ~3.6 kHz) and whether
  the HighIntensity reed riff is too busy under the steel/slam cues. Each is a small
  parameter change in `AudioLayer.cs` (no re-export needed).
- If startup needs to be shaved, parallelise the four stem builds or shorten the 8-bar stems;
  if memory matters, drop the managed PCM in live mode (it is only needed for `MixCue` /
  `MixMusic`).
- Consider a `Pan`/distance cue for future 3D sources; the current layer is entirely 2D with
  pan jitter, which matches the fixed 9:16 battle camera.

---

## 9. Verification status

**Verified in this pass**

- `AudioLayer.cs` compiles against the Unity 6000.7.1f1 managed DLLs with `-langversion:9`
  using Unity's own Roslyn `csc` (the same compiler `UpdatePlayer.ps1` uses): 0 errors,
  0 warnings. The earlier `FindFirstObjectByType` deprecation warning was replaced with
  `FindAnyObjectByType`.
- **All current scripts** (`Assets/Scripts/*.cs`, including the lead's audio wiring and the
  other teammates' edits as present at the time of writing) compile together against those
  DLLs into a scratch assembly: 0 errors, 0 warnings. No files were copied into `Realms/`;
  `UpdatePlayer.ps1` was not run.
- Offline probe: all 15 cues × 40 variants and all 4 stems synthesise without NaN/Inf; every
  cue is finite, peak-normalised and audible; no variant is silent.
- Spectra, per-bar RMS, loop-seam continuity, session loudness/true peak, limiter behaviour
  and the review simulation are measured as reported in §5–§6.
- `MixCue`/`MixMusic` deterministic hook exercised end-to-end in the review simulation.

**Not verified (needs runtime / ears)**

- No Unity editor, player launch, `UpdatePlayer`, capture or listening test was run in this
  pass (per the task boundary; the lead integrates and verifies).
- Live `AudioSource` playback, pitch/resample behaviour at the device rate, listener-attached
  `OnAudioFilterRead` limiter, `PlayScheduled` stem alignment after pause/unpause, and the
  actual `Review/Skenderbeu.wav` / `MbroKrujen.mp4` output.
- Startup time inside Unity Mono (probe: 0.75–0.94 s on .NET 10).
- Perceptual quality: whether the cues read as grounded late-medieval Balkan rather than
  synthetic is a listening judgement; the spectral and envelope measurements are consistent
  with the design but cannot replace it.

---

## 10. Known limits / follow-ups

- Audio is 2D only (no 3D positioning, occlusion, reverb zones or mixer snapshots). Music is
  centred mono; width comes from per-shot SFX pan jitter. This fits the fixed battle camera;
  it is not a general 3D audio system.
- `CrowdCheer` and the `Horn` are additive/formant synthesis: a distant crowd swell and a
  blown-horn call, not sampled performances. They are intentionally mixed low enough to be
  read as atmosphere.
- The limiter is a block limiter (≈21 ms blocks, instant per-block attack, 140 ms release)
  rather than a sample-accurate look-ahead limiter. It guarantees the block peak is scaled to
  the threshold; the soft knee handles the shoulder. No audible pumping was measurable in
  normal sessions (0 engaged blocks); only the artificial stress stack engaged it.
- Silent mode is latched at `Init`; see note 4 above about `-showcase` → `FinishDemo`.
- No volume sliders exist in the HUD yet; `Mute` is the only user control. Exposing separate
  music/SFX sliders would mean adding `SetMusicVolume` / `SetSfxVolume` (the StateMix and cue
  trims are the places to scale), which the current HUD does not ask for.
- Procedural music is a single 8-bar/4-bar phrase; there is no horizontal re-sequencing,
  bridge or stinger system. State changes are vertical crossfades plus cue stingers (horn,
  bell, cheer), which is the scope requested for the pass.

---

## 11. Provenance and references

- All audio is generated by `Assets/Scripts/AudioLayer.cs`; no external recordings, samples,
  fonts or libraries are used. No third-party licence entry is required.
- Technique references: the project's installed `audio-design` skill (bus/trim thinking,
  vertical adaptive layers, hysteresis, loudness targets, SFX variation) and its
  `adaptive-music` reference; Unity scripting API for `AudioSource.PlayScheduled`,
  `AudioClip.Create`/`SetData`, `AudioSettings.dspTime` and `MonoBehaviour.OnAudioFilterRead`.
- Existing project audio conventions preserved: 24 kHz mono cues, 30 fps review clock
  (`Review/Skenderbeu.wav`), `31500 · tanh` int16 writer, 2D `AudioSource` playback.
- Scratch evidence lives in `Library/AudioProbe/` (`probe.dll`, `out/*.wav`, `out/report.txt`,
  `analyze.py`) and is git-ignored; it is not part of the player or the repository history.
