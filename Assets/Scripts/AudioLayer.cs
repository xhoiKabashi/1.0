// Mbro Krujën — procedural audio layer (Mbro Krujën, Unity 6000.7.1f1, C# 9, no packages).
//
// Self-contained: every sound is synthesised from code at Init time (no external clips, no
// AudioMixer asset). The module owns all AudioSources it creates, a four-stem adaptive music
// bed (D Aeolian, 90 BPM: drone / menu ney + çifteli / battle frame drums + bass / high reed +
// shaker + horn) and a soft master limiter attached to the scene AudioListener.
//
// Public surface used by Siege:
//     AudioCue, AudioState, AudioLayer
//     layer.Init(GameObject host, bool mute, bool silent = false)
//     layer.Play(AudioCue cue, float volume = 1f)
//     layer.SetState(AudioState state)
//     layer.SetMuted(bool mute)
//     layer.Pause(bool paused)
//     layer.Tick(float dt)                      // every frame, unscaled dt, even while paused
//     layer.MixCue(...) / layer.MixMusic(...)   // deterministic offline review mix hooks
//
// See Documentation/Audio-Mix.md for the mix, cue table, integration mapping and limits.
// Only this file and Documentation/Audio-Mix.md belong to the audio pass; existing scripts,
// the scene and project settings are untouched.
//
// NOTE: AudioMasterLimiter is a second top-level MonoBehaviour in this file. Unity can resolve
// runtime AddComponent for a MonoBehaviour whose class name does not match the file name, but
// it cannot be attached or serialised from the Inspector (Unity's documented script-naming
// limitation). That is intentional: the component is created by AudioLayer at runtime and is
// never stored in a scene or prefab.

using System;
using System.Threading.Tasks;
using UnityEngine;

/// <summary>One-shot cues understood by <see cref="AudioLayer.Play"/>.</summary>
public enum AudioCue
{
    BowRelease = 0,
    ArrowImpact = 1,
    SteelHit = 2,
    GateHit = 3,
    GateCollapse = 4,
    CrowdCheer = 5,
    Horn = 6,
    Bell = 7,
    Hoof = 8,
    HeroSwing = 9,
    ThunderSlam = 10,
    UiClick = 11,
    Footstep = 12,
    HoundRoar = 13,
    HoundFeast = 14,
    Revolver = 15,
    Burst = 16,
    Drone = 17,
    // Tunes, see Motifs.cs: who has come, the shows of the gifts, the best defender.
    Skenderbeu = 18,
    Isa = 19,
    Adem = 20,
    Howl = 21,
    Ride = 22,
    Squad = 23,
    GiftPetals = 24,
    GiftStars = 25,
    GiftGold = 26,
    Crown = 27,
    // The other shows of the gifts, see GiftShow.cs. Every one has a tune of its own.
    GiftBells = 28,
    GiftDrums = 29,
    GiftHearts = 30,
    GiftFires = 31,
    GiftDance = 32,
    GiftCannon = 33,
    GiftRockets = 34,
    GiftEagle = 35,
    GiftStorm = 36
}

/// <summary>Adaptive music states. <see cref="Boss"/> is an alias for <see cref="HighIntensity"/>.</summary>
public enum AudioState
{
    Menu = 0,
    Battle = 1,
    HighIntensity = 2,
    Boss = HighIntensity
}

/// <summary>
/// Master soft limiter for the 2D mix. Added by <see cref="AudioLayer"/> to the GameObject that
/// owns the scene AudioListener (or, if none is found, to the audio root). Unity feeds the
/// listener filter the partially mixed master signal, so this is the last stage before the
/// output device; it is the only component in the project that touches the audio thread.
/// The callback does not allocate, does not call Unity APIs and is safe to run on the audio
/// thread. Peak detection is linked across channels and acts on the whole block before it is
/// written, so a block can never overshoot the threshold. Release is exponential (about
/// 140 ms); the soft knee rounds anything between the knee and the ceiling.
/// </summary>
[DisallowMultipleComponent]
public sealed class AudioMasterLimiter : MonoBehaviour
{
    public float threshold = 0.84f;       // linear; block peak above this is scaled down to it
    public float knee = 0.76f;            // below the knee the signal is passed untouched
    public float ceiling = 0.90f;         // asymptote of the soft-knee saturation
    public float releaseSeconds = 0.14f;
    public int outputSampleRate = 0;       // cached on the main thread by AudioLayer.AttachLimiter

    float gain = 1f;
    int cachedRate = 0;

    void OnEnable() { gain = 1f; }
    void OnDisable() { gain = 1f; }

    // Called by Unity on the audio thread. Keep this method allocation-free and do not call
    // Unity APIs here; the output rate is cached on the main thread before playback starts.
    void OnAudioFilterRead(float[] data, int channels)
    {
        if (data == null || channels <= 0) return;
        if (cachedRate <= 0)
        {
            int rate = outputSampleRate;
            cachedRate = rate > 0 ? rate : 48000;
        }
        ProcessBlock(data, channels, cachedRate);
    }

    /// <summary>
    /// Process one interleaved audio block. Public so the offline probe can exercise the exact
    /// same DSP without a running audio device; the live path calls it from OnAudioFilterRead.
    /// </summary>
    public void ProcessBlock(float[] data, int channels, int sampleRate)
    {
        if (data == null || data.Length == 0 || channels <= 0) return;
        float peak = 0f;
        for (int i = 0; i < data.Length; i++)
        {
            float a = data[i] < 0f ? -data[i] : data[i];
            if (a > peak) peak = a;
        }

        float target = peak > threshold ? threshold / peak : 1f;
        if (target < gain)
        {
            // Instant attack: this block's own peak is already known, so scale the whole block
            // down to the threshold before writing it. No look-ahead buffer is needed.
            gain = target;
        }
        else if (target > gain)
        {
            // Release toward the current block's target (1 when it is below the threshold).
            // Releasing when target == gain would let a steady loud signal drift back up and
            // overshoot the next block, so that case is deliberately left alone.
            int frames = data.Length / channels;
            float blockSeconds = frames / (float)(sampleRate > 0 ? sampleRate : 48000);
            float release = releaseSeconds > 0.001f ? releaseSeconds : 0.14f;
            gain += (target - gain) * (1f - Mathf.Exp(-blockSeconds / release));
            if (gain > 0.9995f) gain = 1f;
        }

        if (gain < 0.9999f)
        {
            for (int i = 0; i < data.Length; i++) data[i] *= gain;
        }

        // Soft knee above `knee`, asymptotic to `ceiling`. The gain stage normally keeps the
        // block below `threshold`; this rounds the shoulder and catches anything unexpected.
        if (peak * gain > knee)
        {
            float span = ceiling - knee;
            if (span < 0.001f) span = 0.001f;
            float inv = 1f / span;
            for (int i = 0; i < data.Length; i++)
            {
                float x = data[i];
                float a = x < 0f ? -x : x;
                if (a > knee)
                {
                    float y = knee + span * (float)Math.Tanh((a - knee) * inv);
                    data[i] = x < 0f ? -y : y;
                }
            }
        }
    }
}

/// <summary>
/// Procedural audio for Mbro Krujën: synthesised cues with round-robin variants and pitch /
/// gain / pan jitter, four synchronised adaptive music stems, pause / mute handling and a
/// soft-limited master. Plain C# class; instantiate once in Siege and drive it from Update.
/// </summary>
public sealed partial class AudioLayer
{
    // ------------------------------------------------------------------------------------
    // Public constants and read-only state
    // ------------------------------------------------------------------------------------

    /// <summary>Synthesis and offline-mix sample rate. Live AudioClips are created at this rate and resampled by Unity.</summary>
    public const int SampleRate = 24000;

    /// <summary>Number of music stems (Drone, Menu, Battle, High).</summary>
    public const int MusicLayers = 4;

    /// <summary>Maximum simultaneous one-shot voices in the SFX pool.</summary>
    public const int MaxVoices = 20;

    public bool IsInitialized { get { return initialized; } }
    public bool IsSilent { get { return silent; } }
    public bool IsMuted { get { return muted; } }
    public bool IsPaused { get { return paused; } }
    public AudioState State { get { return state; } }
    public bool HasLimiter { get { return limiter != null; } }
    public bool LimiterOnListener { get { return limiterOnListener; } }

    /// <summary>
    /// True when the process was started with one of the review / smoke flags used by Siege
    /// (-showcase, -ride, -kastrioti, -qeni, -qenitest, -portrait, -review, -smoke). Public so the caller can log it.
    /// </summary>
    public static bool DetectCaptureRun()
    {
        try
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length; i++)
            {
                string a = args[i];
                if (a == "-showcase" || a == "-ride" || a == "-isa" || a == "-adem" || a == "-kastrioti" || a == "-qeni" || a == "-qenitest" || a == "-portrait" || a == "-review" || a == "-smoke") return true;
            }
        }
        catch
        {
            // Argument inspection must never break audio start-up.
        }
        return false;
    }

    // ------------------------------------------------------------------------------------
    // Mix tables
    // ------------------------------------------------------------------------------------

    // Per-cue design trim at Play(cue, 1). Clips are peak-normalised to ~0.98, so `Gain` is the
    // cue's nominal peak contribution to the master mix. PitchSemis / GainDb / Pan are +/- jitter
    // ranges. DuckSeconds + DuckGain briefly pull the music bed down under a large event.
    struct CueSpec
    {
        public readonly float Gain;
        public readonly float PitchSemis;
        public readonly float GainDb;
        public readonly float Pan;
        public readonly float DuckSeconds;
        public readonly float DuckGain;

        public CueSpec(float gain, float pitchSemis, float gainDb, float pan, float duckSeconds = 0f, float duckGain = 1f)
        {
            Gain = gain;
            PitchSemis = pitchSemis;
            GainDb = gainDb;
            Pan = pan;
            DuckSeconds = duckSeconds;
            DuckGain = duckGain;
        }
    }

    // Order MUST match AudioCue. VariantCounts below MUST match the same order.
    static readonly CueSpec[] Specs =
    {
        // cue              gain   pitch±  dB±   pan±   duck s  duck×
        new CueSpec(0.146f, 1.00f, 0.90f, 0.14f),                 // 0  BowRelease
        new CueSpec(0.195f, 1.20f, 0.90f, 0.22f),                 // 1  ArrowImpact
        new CueSpec(0.207f, 0.80f, 0.80f, 0.18f, 0.14f, 0.90f),   // 2  SteelHit
        new CueSpec(0.281f, 0.45f, 0.60f, 0.06f, 0.22f, 0.86f),   // 3  GateHit
        new CueSpec(0.378f, 0.30f, 0.40f, 0.00f, 1.30f, 0.52f),   // 4  GateCollapse
        new CueSpec(0.207f, 0.35f, 0.50f, 0.00f, 1.00f, 0.68f),   // 5  CrowdCheer
        new CueSpec(0.244f, 0.15f, 0.30f, 0.00f, 0.70f, 0.70f),   // 6  Horn
        new CueSpec(0.195f, 0.12f, 0.30f, 0.00f, 0.40f, 0.84f),   // 7  Bell
        new CueSpec(0.116f, 1.30f, 1.00f, 0.30f),                 // 8  Hoof
        new CueSpec(0.183f, 0.90f, 0.80f, 0.12f),                 // 9  HeroSwing
        new CueSpec(0.354f, 0.25f, 0.40f, 0.00f, 0.95f, 0.50f),   // 10 ThunderSlam
        new CueSpec(0.098f, 0.50f, 0.50f, 0.05f),                 // 11 UiClick
        new CueSpec(0.067f, 1.20f, 1.00f, 0.16f),                 // 12 Footstep
        new CueSpec(0.315f, 0.60f, 0.80f, 0.10f, 0.55f, 0.72f),   // 13 HoundRoar
        new CueSpec(0.285f, 0.75f, 0.85f, 0.14f, 0.28f, 0.82f),   // 14 HoundFeast
        new CueSpec(.28f,.6f,.7f,.12f), // Revolver
        new CueSpec(.21f,.9f,.6f,.08f), // Burst
        new CueSpec(.17f,1.1f,.6f,.20f), // Drone
        // The tunes keep their pitch, or they would leave the key of the music.
        new CueSpec(.36f,0f,.2f,0f,3.0f,.42f), // Skenderbeu
        new CueSpec(.50f,0f,.2f,0f,2.0f,.42f), // Isa
        new CueSpec(.38f,0f,.2f,0f,3.2f,.40f), // Adem
        new CueSpec(.32f,.2f,.2f,0f,2.4f,.45f), // Howl
        new CueSpec(.33f,0f,.2f,0f,2.2f,.50f), // Ride
        new CueSpec(.33f,0f,.2f,0f,1.4f,.55f), // Squad
        new CueSpec(.28f,0f,.5f,.10f), // GiftPetals
        new CueSpec(.34f,0f,.3f,.05f,.8f,.70f), // GiftStars
        new CueSpec(.37f,0f,.2f,0f,2.4f,.45f), // GiftGold
        new CueSpec(.38f,0f,.2f,0f,4.0f,.30f), // Crown
        new CueSpec(.30f,0f,.3f,.05f,1.2f,.70f), // GiftBells
        new CueSpec(.33f,0f,.3f,.05f,1.2f,.70f), // GiftDrums
        new CueSpec(.27f,0f,.3f,.05f,1.2f,.70f), // GiftHearts
        new CueSpec(.35f,0f,.3f,0f,1.8f,.55f), // GiftFires
        new CueSpec(.36f,0f,.3f,0f,2.4f,.45f), // GiftDance
        new CueSpec(.38f,0f,.3f,0f,2.0f,.50f), // GiftCannon
        new CueSpec(.37f,0f,.2f,0f,3.2f,.45f), // GiftRockets
        new CueSpec(.38f,0f,.2f,0f,3.2f,.42f), // GiftEagle
        new CueSpec(.38f,0f,.2f,0f,3.2f,.42f) // GiftStorm
    };

    static readonly int[] VariantCounts = { 3, 3, 4, 3, 2, 2, 2, 2, 4, 3, 2, 3, 3, 2, 2, 3, 3, 2, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 };

    // Adaptive vertical mix: rows = AudioState, columns = stems [Drone, Menu, Battle, High].
    // Values are AudioSource.volume for a stem normalised to ~0.98 peak.
    static readonly float[,] StateMix =
    {
        // Drone  Menu   Battle High
        { 0.085f, 0.170f, 0.000f, 0.000f }, // Menu
        { 0.115f, 0.000f, 0.305f, 0.000f }, // Battle
        { 0.125f, 0.000f, 0.260f, 0.335f }  // HighIntensity / Boss
    };

    static readonly string[] MusicNames = { "drone", "menu", "battle", "high" };

    // Music grid: 90 BPM, 4/4, 24 kHz -> 16000 samples per beat, 64000 per bar.
    const int SR = SampleRate;
    const float Bpm = 90f;
    const int BeatSamples = 16000;
    const int BarSamples = BeatSamples * 4;
    const int ShortLoopSamples = BarSamples * 4;   // 10.667 s — Drone, Battle
    const int LongLoopSamples = BarSamples * 8;    // 21.333 s — Menu, High
    const int TailSamples = SR * 2;                 // decay / echo room folded back into the loop

    // Limiter settings mirrored onto AudioMasterLimiter when it is attached.
    const float LimiterThreshold = 0.84f;
    const float LimiterKnee = 0.76f;
    const float LimiterCeiling = 0.90f;
    const float LimiterRelease = 0.14f;

    // ------------------------------------------------------------------------------------
    // Runtime state
    // ------------------------------------------------------------------------------------

    bool initialized;
    bool silent;
    bool muted;
    bool paused;
    bool contentBuilt;
    bool musicStarted;
    bool limiterOnListener;

    AudioState state = AudioState.Menu;
    float fadeSeconds = 1.5f;

    GameObject host;
    GameObject audioRoot;
    AudioSource[] sfx;
    AudioSource[] music;
    AudioSource uiSource;
    AudioMasterLimiter limiter;
    int nextVoice;

    readonly float[] layerWeight = new float[MusicLayers]; // 0..1 crossfade weights
    float duckGain = 1f;
    float duckTarget = 1f;
    float duckHold;

    // Content (allocated once at Init; PCM is kept for the deterministic review mix hooks).
    sealed class CueData
    {
        public float[][] Variants;
        public AudioClip[] Clips;
    }

    CueData[] cues;
    float[][] musicPcm;
    AudioClip[] musicClips;
    int[] variantCursor;
    uint jitterState;

    // ------------------------------------------------------------------------------------
    // Public API
    // ------------------------------------------------------------------------------------

    /// <summary>
    /// Build every clip once and wire the playback graph. Idempotent: a second call shuts the
    /// previous instance down first. Pass <paramref name="mute"/> for the saved Mute preference.
    /// <paramref name="silent"/> forces silent mode; even when false, capture/smoke command
    /// lines are detected and no AudioSource is created or played (PCM is still built so the
    /// offline review hooks work).
    /// </summary>
    public void Init(GameObject host, bool mute = false, bool silent = false)
    {
        if (initialized) Shutdown();

        var watch = new System.Diagnostics.Stopwatch();
        watch.Start();

        this.silent = silent || DetectCaptureRun();
        this.muted = mute;
        this.paused = false;
        if (host == null && !this.silent)
        {
            this.silent = true;
            Debug.LogWarning("[AudioLayer] Init called without a host GameObject; running silent.");
        }
        this.host = host;

        jitterState = 0x51F15EEDu;
        duckGain = 1f;
        duckTarget = 1f;
        duckHold = 0f;
        for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
        fadeSeconds = 1.5f;
        nextVoice = 0;
        limiter = null;
        limiterOnListener = false;

        BuildContent();

        if (!this.silent)
        {
            BuildPlayers(host);
            AttachLimiter();
            if (!muted && !paused) EnsureMusicStarted();
        }

        initialized = true;
        watch.Stop();
        if (!this.silent)
        {
            string limiterState = limiter != null ? (limiterOnListener ? "on AudioListener" : "on audio root") : "unavailable";
            Debug.Log("[AudioLayer] ready: " + cues.Length + " cues, " + MusicLayers + " music stems, " + MaxVoices + " voices, limiter " + limiterState + ", synth " + watch.ElapsedMilliseconds + " ms");
        }
    }

    /// <summary>
    /// Play a cue. <paramref name="volume"/> is a 0..1 trim on top of the calibrated per-cue gain;
    /// call with the default (or a value near 1) for the designed mix. Dropped while muted, in
    /// capture/smoke mode, or while paused — except <see cref="AudioCue.UiClick"/>, which stays
    /// audible on the pause overlay's own source. The voice choice, jitter and pan are
    /// deterministic for a given call order.
    /// </summary>
    public void Play(AudioCue cue, float volume = 1f)
    {
        if (!initialized || silent || muted || sfx == null) return;
        if (volume <= 0f) return;
        int ci = (int)cue;
        if (ci < 0 || ci >= cues.Length) return;

        bool isUi = cue == AudioCue.UiClick;
        if (paused && !isUi) return;

        SelectVariant(ci, out int variant, out float pitch, out float gainTrim, out float pan);
        CueData data = cues[ci];
        if (data.Clips == null || variant < 0 || variant >= data.Clips.Length) return;
        AudioClip clip = data.Clips[variant];
        if (clip == null) return;

        AudioSource s;
        if (isUi)
        {
            s = uiSource;
        }
        else
        {
            int voice = nextVoice;
            nextVoice = (nextVoice + 1) % sfx.Length;
            s = sfx[voice];
        }
        if (s == null) return;

        CueSpec spec = Specs[ci];
        s.Stop();
        s.clip = clip;
        s.pitch = pitch;
        s.panStereo = pan;
        s.volume = spec.Gain * volume * gainTrim;
        s.Play();

        if (spec.DuckSeconds > 0f)
        {
            if (duckHold <= 0f || spec.DuckGain < duckTarget) duckTarget = spec.DuckGain;
            if (spec.DuckSeconds > duckHold) duckHold = spec.DuckSeconds;
        }
    }

    /// <summary>
    /// Change the adaptive music state. Crossfades the vertical stems on the next Tick():
    /// 1.5 s into or out of Menu, 0.8 s into HighIntensity/Boss, 1.6 s back down to Battle.
    /// Repeated calls with the current state are ignored. Safe to call before Init (the state is
    /// remembered) or in silent mode (recorded only).
    /// </summary>
    public void SetState(AudioState state)
    {
        AudioState next = (AudioState)StateIndex(state);
        if (next == this.state) return;
        float fade;
        if (next == AudioState.Menu || this.state == AudioState.Menu) fade = 1.5f;
        else if (next == AudioState.HighIntensity) fade = 0.8f;
        else fade = 1.6f;
        this.state = next;
        fadeSeconds = fade;
        if (!initialized || silent) return;
        if (!muted && !paused) EnsureMusicStarted();
        ApplyMusicVolumes();
    }

    /// <summary>
    /// Mute / unmute. Muting stops the one-shot voices and pauses the music bed (position is
    /// kept); unmuting resumes it with a short fade-in driven by Tick(). Safe before Init.
    /// </summary>
    public void SetMuted(bool mute)
    {
        if (muted == mute) return;
        muted = mute;
        if (!initialized || silent) return;

        if (muted)
        {
            StopVoices(true);
            if (musicStarted && music != null)
            {
                for (int i = 0; i < music.Length; i++)
                {
                    if (music[i] != null) music[i].Pause();
                }
            }
            ApplyMusicVolumes();
        }
        else
        {
            if (!paused)
            {
                EnsureMusicStarted();
                if (musicStarted && music != null)
                {
                    for (int i = 0; i < music.Length; i++)
                    {
                        if (music[i] != null) music[i].UnPause();
                    }
                }
                for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
            }
            ApplyMusicVolumes();
        }
    }

    /// <summary>
    /// Game pause. Pausing immediately silences in-flight SFX and pauses the music stems
    /// (keeping their loop position); resuming unpauses them and fades the stems back in on
    /// the next Tick(). UI clicks are not paused so the pause overlay stays audible.
    /// </summary>
    public void Pause(bool pause)
    {
        if (paused == pause) return;
        paused = pause;
        if (!initialized || silent) return;

        if (paused)
        {
            StopVoices(false);
            if (musicStarted && music != null)
            {
                for (int i = 0; i < music.Length; i++)
                {
                    if (music[i] != null) music[i].Pause();
                }
            }
        }
        else
        {
            if (muted) return;
            EnsureMusicStarted();
            if (musicStarted && music != null)
            {
                for (int i = 0; i < music.Length; i++)
                {
                    if (music[i] != null) music[i].UnPause();
                }
            }
            for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
            ApplyMusicVolumes();
        }
    }

    /// <summary>
    /// Advance music crossfades, the duck envelope and the fade-in after start / unmute /
    /// unpause. Call every frame with an unscaled delta time (including while the game is
    /// paused) so fades and limiter fallback stay current. Cheap: no allocations.
    /// </summary>
    public void Tick(float dt)
    {
        if (!initialized || silent) return;
        if (!(dt > 0f)) dt = 0f;
        if (dt > 0.1f) dt = 0.1f;

        if (limiter == null && !muted) AttachLimiter();

        int si = StateIndex(state);
        float step = fadeSeconds > 0.01f ? dt / fadeSeconds : 1f;
        for (int i = 0; i < MusicLayers; i++)
        {
            float target = StateMix[si, i] > 0.0001f ? 1f : 0f;
            layerWeight[i] = Mathf.MoveTowards(layerWeight[i], target, step);
        }

        if (duckHold > 0f)
        {
            duckHold -= dt;
            if (duckHold <= 0f)
            {
                duckHold = 0f;
                duckTarget = 1f;
            }
        }
        float targetDuck = duckHold > 0f ? duckTarget : 1f;
        float duckStep = dt / (targetDuck < duckGain ? 0.09f : 0.5f);
        duckGain = Mathf.MoveTowards(duckGain, targetDuck, duckStep);

        ApplyMusicVolumes();
    }

    /// <summary>
    /// Stop everything and release the objects created by Init. Optional: the layer also cleans
    /// up when the host is destroyed, but calling this from Siege.OnDestroy avoids leaving the
    /// limiter component on the camera. Safe to call more than once.
    /// </summary>
    public void Shutdown()
    {
        if (!silent)
        {
            if (sfx != null)
            {
                for (int i = 0; i < sfx.Length; i++) if (sfx[i] != null) sfx[i].Stop();
            }
            if (uiSource != null) uiSource.Stop();
            if (music != null)
            {
                for (int i = 0; i < music.Length; i++) if (music[i] != null) music[i].Stop();
            }
            if (audioRoot != null)
            {
                UnityEngine.Object.Destroy(audioRoot);
                audioRoot = null;
            }
            if (limiter != null)
            {
                UnityEngine.Object.Destroy(limiter);
                limiter = null;
            }
        }

        DestroyClips();
        sfx = null;
        music = null;
        uiSource = null;
        musicClips = null;
        musicPcm = null;
        cues = null;
        host = null;
        initialized = false;
        contentBuilt = false;
        musicStarted = false;
        limiterOnListener = false;
        nextVoice = 0;
        state = AudioState.Menu;
        fadeSeconds = 1.5f;
        paused = false;
        duckGain = 1f;
        duckTarget = 1f;
        duckHold = 0f;
        for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
    }

    // ------------------------------------------------------------------------------------
    // Deterministic offline review hooks
    // ------------------------------------------------------------------------------------

    /// <summary>
    /// Mix the next deterministic variant of a cue into a 24 kHz mono buffer at
    /// <paramref name="startSample"/> (for example `(frame - firstShot) * (AudioLayer.SampleRate / 30)`).
    /// Uses the same round-robin / jitter sequence that Play() would use, resamples the jittered
    /// pitch with linear interpolation and applies the same calibrated per-cue gain. It ignores
    /// mute / pause / silent state, is not affected by ducking, and never touches AudioSources.
    /// Buffers are pre-limiter; Siege's existing tanh in WriteReviewAudio is the final ceiling.
    /// </summary>
    public bool MixCue(AudioCue cue, float volume, float[] destination, int startSample)
    {
        if (!contentBuilt || destination == null || destination.Length == 0 || volume <= 0f) return false;
        int ci = (int)cue;
        if (ci < 0 || ci >= cues.Length) return false;
        if (startSample < 0 || startSample >= destination.Length) return false;

        SelectVariant(ci, out int variant, out float pitch, out float gainTrim, out _);
        CueData data = cues[ci];
        if (data.Variants == null || variant < 0 || variant >= data.Variants.Length) return false;
        float[] src = data.Variants[variant];
        if (src == null || src.Length < 2) return false;

        float gain = Specs[ci].Gain * volume * gainTrim;
        double step = pitch > 0.01f ? pitch : 1.0;
        double pos = 0.0;
        int end = startSample + (int)(src.Length / step) + 2;
        if (end > destination.Length) end = destination.Length;
        int last = src.Length - 1;
        for (int n = startSample; n < end; n++)
        {
            if (pos >= last) break;
            int i0 = (int)pos;
            float fr = (float)(pos - i0);
            float a = src[i0];
            float b = src[i0 + 1];
            destination[n] += (a + (b - a) * fr) * gain;
            pos += step;
        }
        return true;
    }

    /// <summary>
    /// Mix a deterministic, steady-state music bed for <paramref name="state"/> into a 24 kHz
    /// mono buffer, starting at loop position 0 with a short fade-in and fade-out. No live
    /// crossfade, ducking or mute state is consulted. Use it to give review clips (for example
    /// Review/Skenderbeu.wav) a music bed; the live mix and review mix stay musically identical
    /// because both read the same stem PCM and StateMix table.
    /// </summary>
    public bool MixMusic(AudioState state, float seconds, float[] destination, int startSample, float gain = 1f)
    {
        if (!contentBuilt || destination == null || musicPcm == null || seconds <= 0f || gain <= 0f) return false;
        if (startSample < 0 || startSample >= destination.Length) return false;
        int si = StateIndex(state);
        int total = (int)(seconds * SR);
        if (total <= 0) return false;
        if (startSample + total > destination.Length) total = destination.Length - startSample;
        if (total <= 0) return false;

        float[] g = new float[MusicLayers];
        int[] idx = new int[MusicLayers];
        for (int i = 0; i < MusicLayers; i++) g[i] = StateMix[si, i] * gain;

        int fadeIn = Mathf.Min(total / 2, S(0.30f));
        int fadeOut = Mathf.Min(total / 2, S(0.50f));
        for (int n = 0; n < total; n++)
        {
            float env = 1f;
            if (n < fadeIn) env = Smooth01(n / (float)fadeIn);
            int rem = total - 1 - n;
            if (rem < fadeOut)
            {
                float f = Smooth01(rem / (float)fadeOut);
                if (f < env) env = f;
            }
            float s = 0f;
            for (int i = 0; i < MusicLayers; i++)
            {
                if (g[i] <= 0f || musicPcm[i] == null) continue;
                float[] pcm = musicPcm[i];
                int j = idx[i];
                s += pcm[j] * g[i];
                j++;
                if (j >= pcm.Length) j = 0;
                idx[i] = j;
            }
            destination[startSample + n] += s * env;
        }
        return true;
    }

    /// <summary>Length in seconds of the first variant of a cue (0 before Init).</summary>
    public float CueSeconds(AudioCue cue)
    {
        int ci = (int)cue;
        if (!contentBuilt || ci < 0 || ci >= cues.Length) return 0f;
        float[][] v = cues[ci].Variants;
        return v != null && v.Length > 0 && v[0] != null ? v[0].Length / (float)SR : 0f;
    }

    /// <summary>Length in seconds of a music stem's loop (0 before Init).</summary>
    public float MusicLoopSeconds(int layer)
    {
        if (!contentBuilt || musicPcm == null || layer < 0 || layer >= MusicLayers || musicPcm[layer] == null) return 0f;
        return musicPcm[layer].Length / (float)SR;
    }

    // ------------------------------------------------------------------------------------
    // Playback plumbing
    // ------------------------------------------------------------------------------------

    static int StateIndex(AudioState s)
    {
        int i = (int)s;
        return i < 0 ? 0 : i > 2 ? 2 : i;
    }

    void BuildPlayers(GameObject parent)
    {
        audioRoot = new GameObject("AudioLayer");
        audioRoot.transform.SetParent(parent.transform, false);

        sfx = new AudioSource[MaxVoices];
        for (int i = 0; i < sfx.Length; i++)
        {
            AudioSource s = audioRoot.AddComponent<AudioSource>();
            ConfigureSource(s, 100);
            sfx[i] = s;
        }

        uiSource = audioRoot.AddComponent<AudioSource>();
        ConfigureSource(uiSource, 32);

        music = new AudioSource[MusicLayers];
        for (int i = 0; i < MusicLayers; i++)
        {
            AudioSource s = audioRoot.AddComponent<AudioSource>();
            ConfigureSource(s, 0);
            s.loop = true;
            s.clip = musicClips[i];
            music[i] = s;
        }

        nextVoice = 0;
        musicStarted = false;
        for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
    }

    static void ConfigureSource(AudioSource s, int priority)
    {
        s.playOnAwake = false;
        s.loop = false;
        s.spatialBlend = 0f;
        s.panStereo = 0f;
        s.volume = 0f;
        s.pitch = 1f;
        s.priority = priority;
        s.dopplerLevel = 0f;
    }

    // Start all four stems on the same DSP timestamp so they stay sample-aligned. Called when
    // music is allowed to play for the first time (after Init, or after an unmute/unpause).
    void EnsureMusicStarted()
    {
        if (silent || musicStarted || muted || paused || music == null || music[0] == null) return;
        double startAt = AudioSettings.dspTime + 0.12;
        for (int i = 0; i < MusicLayers; i++)
        {
            AudioSource s = music[i];
            if (s == null) continue;
            s.clip = musicClips[i];
            s.loop = true;
            s.volume = 0f;
            s.PlayScheduled(startAt);
        }
        musicStarted = true;
        for (int i = 0; i < MusicLayers; i++) layerWeight[i] = 0f;
    }

    void ApplyMusicVolumes()
    {
        if (music == null) return;
        int si = StateIndex(state);
        for (int i = 0; i < MusicLayers; i++)
        {
            AudioSource s = music[i];
            if (s == null) continue;
            float v = muted ? 0f : layerWeight[i] * StateMix[si, i] * duckGain;
            if (s.volume != v) s.volume = v;
        }
    }

    void StopVoices(bool includeUi)
    {
        if (sfx != null)
        {
            for (int i = 0; i < sfx.Length; i++)
            {
                if (sfx[i] != null) sfx[i].Stop();
            }
        }
        if (includeUi && uiSource != null) uiSource.Stop();
    }

    // Attach the master limiter to the object that owns the AudioListener so it sees the final
    // mix (all AudioSources, including any other 2D/3D source left in the scene). Falls back to
    // the audio root if the listener has not been created yet. Returns true when a limiter is
    // available; Tick retries if it was not.
    bool AttachLimiter()
    {
        if (limiter != null) return true;
        if (silent) return false;
        AudioListener listener = UnityEngine.Object.FindAnyObjectByType<AudioListener>();
        GameObject target = listener != null ? listener.gameObject : (audioRoot != null ? audioRoot : null);
        if (target == null) return false;

        AudioMasterLimiter existing = target.GetComponent<AudioMasterLimiter>();
        if (existing != null) limiter = existing;
        else limiter = target.AddComponent<AudioMasterLimiter>();
        if (limiter == null) return false;

        limiter.threshold = LimiterThreshold;
        limiter.knee = LimiterKnee;
        limiter.ceiling = LimiterCeiling;
        limiter.releaseSeconds = LimiterRelease;
        limiter.outputSampleRate = AudioSettings.outputSampleRate;
        limiterOnListener = listener != null && target == listener.gameObject;
        return true;
    }

    // Deterministic round-robin variant + per-play jitter. Shared by Play() and MixCue() so the
    // offline review hears the same variant / pitch / trim sequence the live mix would use.
    void SelectVariant(int ci, out int variant, out float pitch, out float gainTrim, out float pan)
    {
        CueSpec spec = Specs[ci];
        int count = VariantCounts[ci];
        int cur = variantCursor[ci];
        variant = cur % count;
        variantCursor[ci] = (cur + 1) % count;

        float r1 = NextJitter();
        float r2 = NextJitter();
        float r3 = NextJitter();
        pitch = Mathf.Pow(2f, ((r1 * 2f - 1f) * spec.PitchSemis) / 12f);
        gainTrim = Mathf.Pow(10f, ((r2 * 2f - 1f) * spec.GainDb) * 0.05f);
        pan = (r3 * 2f - 1f) * spec.Pan;
    }

    float NextJitter()
    {
        jitterState ^= jitterState << 13;
        jitterState ^= jitterState >> 17;
        jitterState ^= jitterState << 5;
        return (jitterState & 0xFFFFFFu) * (1f / 16777216f);
    }

    void BuildContent()
    {
        contentBuilt = false;
        int count = Specs.Length;
        if (VariantCounts.Length != count)
        {
            Debug.LogError("[AudioLayer] Cue spec / variant table mismatch.");
        }
        cues = new CueData[count];
        // Cue and stem synthesis are pure math with only immutable tables
        // (SineTable, melodies, specs), so build them on the thread pool and
        // create the Unity AudioClips on the main thread afterwards. This
        // cuts the Mono startup cost from ~2 s to roughly a quarter of that.
        var cueTasks = new Task<float[][]>[count];
        for (int c = 0; c < count; c++)
        {
            AudioCue cue = (AudioCue)c;
            int vc = VariantCounts[c];
            cueTasks[c] = Task.Run(() =>
            {
                var variants = new float[vc][];
                for (int v = 0; v < vc; v++) variants[v] = SynthCue(cue, v);
                return variants;
            });
        }
        var stems = new[]
        {
            Task.Run((Func<float[]>)SynthDrone),
            Task.Run((Func<float[]>)SynthMenuStem),
            Task.Run((Func<float[]>)SynthBattleStem),
            Task.Run((Func<float[]>)SynthHighStem)
        };
        Task.WaitAll(cueTasks);
        Task.WaitAll(stems);
        for (int c = 0; c < count; c++)
        {
            AudioCue cue = (AudioCue)c;
            float[][] variants = cueTasks[c].Result;
            AudioClip[] clips = silent ? null : new AudioClip[variants.Length];
            if (!silent)
                for (int v = 0; v < variants.Length; v++) clips[v] = MakeClip("audio_" + cue + "_" + v, variants[v]);
            cues[c] = new CueData { Variants = variants, Clips = clips };
        }
        variantCursor = new int[count];
        jitterState = 0x51F15EEDu;

        musicPcm = new float[MusicLayers][];
        musicClips = silent ? null : new AudioClip[MusicLayers];
        for (int i = 0; i < MusicLayers; i++) musicPcm[i] = stems[i].Result;
        if (!silent)
        {
            musicClips = new AudioClip[MusicLayers];
            for (int i = 0; i < MusicLayers; i++) musicClips[i] = MakeClip("audio_music_" + MusicNames[i], musicPcm[i]);
        }
        contentBuilt = true;
    }

    static AudioClip MakeClip(string name, float[] pcm)
    {
        if (pcm == null || pcm.Length == 0) return null;
        AudioClip clip = AudioClip.Create(name, pcm.Length, 1, SR, false);
        if (clip != null) clip.SetData(pcm, 0);
        return clip;
    }

    void DestroyClips()
    {
        if (cues != null)
        {
            for (int c = 0; c < cues.Length; c++)
            {
                CueData d = cues[c];
                if (d == null || d.Clips == null) continue;
                for (int v = 0; v < d.Clips.Length; v++)
                {
                    if (d.Clips[v] != null) UnityEngine.Object.Destroy(d.Clips[v]);
                }
            }
        }
        if (musicClips != null)
        {
            for (int i = 0; i < musicClips.Length; i++)
            {
                if (musicClips[i] != null) UnityEngine.Object.Destroy(musicClips[i]);
            }
        }
        musicClips = null;
    }

    // ------------------------------------------------------------------------------------
    // Cue synthesis
    // ------------------------------------------------------------------------------------

    static float[] SynthCue(AudioCue cue, int variant)
    {
        switch (cue)
        {
            case AudioCue.BowRelease: return SynthBowRelease(variant);
            case AudioCue.ArrowImpact: return SynthArrowImpact(variant);
            case AudioCue.SteelHit: return SynthSteelHit(variant);
            case AudioCue.GateHit: return SynthGateHit(variant);
            case AudioCue.GateCollapse: return SynthGateCollapse(variant);
            case AudioCue.CrowdCheer: return SynthCrowdCheer(variant);
            case AudioCue.Horn: return SynthHorn(variant);
            case AudioCue.Bell: return SynthBell(variant);
            case AudioCue.Hoof: return SynthHoof(variant);
            case AudioCue.HeroSwing: return SynthHeroSwing(variant);
            case AudioCue.ThunderSlam: return SynthThunderSlam(variant);
            case AudioCue.UiClick: return SynthUiClick(variant);
            case AudioCue.Footstep: return SynthFootstep(variant);
            case AudioCue.HoundRoar: return SynthHoundRoar(variant);
            case AudioCue.HoundFeast: return SynthHoundFeast(variant);
            case AudioCue.Revolver: return SynthReport(false,variant);
            case AudioCue.Burst: return SynthReport(true,variant);
            case AudioCue.Drone: return SynthDrone(variant);
            case AudioCue.Skenderbeu: return SynthSkenderbeu();
            case AudioCue.Isa: return SynthIsa();
            case AudioCue.Adem: return SynthAdem();
            case AudioCue.Howl: return SynthHowl();
            case AudioCue.Ride: return SynthRide();
            case AudioCue.Squad: return SynthSquad();
            case AudioCue.GiftPetals: return SynthGiftPetals(variant);
            case AudioCue.GiftStars: return SynthGiftStars(variant);
            case AudioCue.GiftGold: return SynthGiftGold();
            case AudioCue.Crown: return SynthCrown();
            case AudioCue.GiftBells: return SynthGiftBells();
            case AudioCue.GiftDrums: return SynthGiftDrums();
            case AudioCue.GiftHearts: return SynthGiftHearts();
            case AudioCue.GiftFires: return SynthGiftFires();
            case AudioCue.GiftDance: return SynthGiftDance();
            case AudioCue.GiftCannon: return SynthGiftCannon();
            case AudioCue.GiftRockets: return SynthGiftRockets();
            case AudioCue.GiftEagle: return SynthGiftEagle();
            case AudioCue.GiftStorm: return SynthGiftStorm();
            default: return SynthUiClick(0);
        }
    }

    // Four small motors a few hertz apart, rising as they come and falling as they pass.
    static float[] SynthDrone(int variant)
    {
        const float seconds=1.5f;
        float[] b=new float[S(seconds)];
        float low=variant==0?172:128;
        for(int motor=0;motor<4;motor++){
            float turn=motor*.27f;
            for(int i=0;i<b.Length;i++){
                float t=i/(float)SR,u=t/seconds;
                turn+=(low+motor*3.7f)*(1+.16f*Mathf.Sin(u*3.1416f)+.012f*Mathf.Sin(t*(31+7*motor)))/SR;
                float saw=0;
                for(int k=1;k<=12;k++)saw+=Mathf.Sin(6.2831853f*k*turn)/(k<3?2.2f:.8f*k); // the whine is in the upper tones
                b[i]+=.2f*saw*Mathf.Sin(u*3.1416f)*Mathf.Sin(u*3.1416f);
            }
        }
        AddNoiseLayer(b,0,seconds,2600f,1900f,.8f,0,.16f,.5f,.5f,0xE80+variant);
        return FinishCue(b);
    }

    static float[] SynthReport(bool rapid,int variant)
    {
        float[] b=new float[S(rapid?.29f:.61f)];
        int seed=0x420+17*variant;
        AddNoiseLayer(b,0,.08f,5900f,1560f,.85f,0,.86f,.0004f,.013f,seed);
        AddNoiseLayer(b,0,.24f,1200f,340f,.92f,0,.76f,.001f,rapid?.033f:.065f,seed+1);
        AddDecayTone(b,0,.21f,rapid?194:141,54,.022f,.85f,.0008f,.049f);
        AddDecayTone(b,S(.044f),.06f,870,460,.014f,.14f,.0004f,.011f);
        if(!rapid)AddNoiseLayer(b,S(.104f),.48f,830,270,1f,0,.27f,.01f,.134f,seed+2);
        return FinishCue(b);
    }

    // Bow release: a falling bowstring thwip (tension + low body) under a short fletching whoosh.
    // No bright beep: the pitched part glides down from ~560 Hz to ~160 Hz and is mostly noise
    // and body by the time it decays.
    static float[] SynthBowRelease(int variant)
    {
        float[] b = new float[S(0.28f)];
        float tune = variant == 0 ? 1f : variant == 1 ? 0.94f : 1.07f;
        AddDecayTone(b, 0, 0.25f, 560f * tune, 160f * tune, 0.045f, 0.60f, 0.0015f, 0.052f);
        AddDecayTone(b, 0, 0.20f, 290f * tune, 95f * tune, 0.050f, 0.30f, 0.0020f, 0.044f);
        AddDecayTone(b, 0, 0.10f, 1380f * tune, 1160f * tune, 0.030f, 0.15f, 0.0008f, 0.024f);
        AddDecayTone(b, 0, 0.10f, 2050f * tune, 1780f * tune, 0.030f, 0.09f, 0.0008f, 0.018f);
        AddNoiseLayer(b, 0, 0.22f, 3000f, 820f, 1.1f, 0, 0.38f, 0.007f, 0.060f, 0x100 + variant * 13);
        AddNoiseLayer(b, 0, 0.07f, 1600f, 2500f, 1.4f, 0, 0.13f, 0.002f, 0.018f, 0x140 + variant);
        return FinishCue(b);
    }

    // Arrow impact: a low thud (throaty pitch drop) plus woody body modes, a short broadband
    // punch and a quiet 34 Hz shaft rattle in the tail.
    static float[] SynthArrowImpact(int variant)
    {
        float[] b = new float[S(0.30f)];
        float tune = variant == 0 ? 1f : variant == 1 ? 0.90f : 1.08f;
        AddDecayTone(b, 0, 0.26f, 122f * tune, 52f * tune, 0.034f, 0.85f, 0.0015f, 0.056f);
        AddDecayTone(b, 0, 0.16f, 190f * tune, 165f * tune, 0.030f, 0.34f, 0.0010f, 0.036f);
        AddDecayTone(b, 0, 0.13f, 320f * tune, 288f * tune, 0.024f, 0.24f, 0.0010f, 0.027f);
        AddDecayTone(b, 0, 0.10f, 470f * tune, 425f * tune, 0.020f, 0.14f, 0.0010f, 0.019f);
        AddNoiseLayer(b, 0, 0.12f, 2700f, 1500f, 0.9f, 0, 0.48f, 0.0012f, 0.020f, 0x210 + variant * 7);
        AddNoiseLayer(b, 0, 0.22f, 820f, 520f, 1.2f, 0, 0.20f, 0.006f, 0.068f, 0x230 + variant * 5);

        // Shaft rattle: narrow band noise gated at ~34 Hz (an arrow shivering in timber).
        var rng = new Rng(0x250 + variant);
        var f = new Svf();
        int total = S(0.24f);
        float env = 1f;
        float step = Mathf.Exp(-1f / (0.085f * SR));
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float nz = f.Band(rng.Bi(), 950f, 2.2f) * 1.8f;
            float rattle = nz * env * (0.55f + 0.45f * Mathf.Sin(t * 6.2831853f * 34f));
            env *= step;
            b[i] += rattle * 0.085f;
        }
        AddTimber(b, 0.36f, 1.35f * tune, 0x270 + variant * 11);
        return FinishCue(b);
    }

    // Steel hit: inharmonic damped metal modes (each a slightly detuned pair for shimmer), a
    // bright transient, a mid "clank" noise burst and a low body thump. Variants shift the base
    // pitch so a run of hits never sits on one ringing frequency.
    static float[] SynthSteelHit(int variant)
    {
        float[] b = new float[S(0.58f)];
        var rng = new Rng(0x300 + variant * 19);
        float baseHz = variant == 0 ? 1120f : variant == 1 ? 1240f : variant == 2 ? 1030f : 1330f;
        float[] ratio = { 1.00f, 1.51f, 1.98f, 2.63f, 3.24f, 4.12f };
        float[] amp = { 0.50f, 0.40f, 0.31f, 0.24f, 0.16f, 0.10f };
        float[] dec = { 0.24f, 0.20f, 0.16f, 0.12f, 0.09f, 0.06f };
        int modes = ratio.Length;
        float[] ph1 = new float[modes];
        float[] ph2 = new float[modes];
        float[] env = new float[modes];
        float[] step = new float[modes];
        for (int k = 0; k < modes; k++)
        {
            ph1[k] = rng.Next();
            ph2[k] = rng.Next();
            env[k] = 1f;
            step[k] = Mathf.Exp(-1f / (dec[k] * SR));
        }
        float detune = 1.0045f + 0.002f * (variant & 1);
        int total = S(0.56f);
        for (int i = 0; i < total; i++)
        {
            float s = 0f;
            for (int k = 0; k < modes; k++)
            {
                float inc1 = baseHz * ratio[k] / SR;
                float p1 = ph1[k] + inc1;
                if (p1 >= 1f) p1 -= 1f;
                ph1[k] = p1;
                float p2 = ph2[k] + inc1 * detune;
                if (p2 >= 1f) p2 -= 1f;
                ph2[k] = p2;
                s += (Wave(p1) + 0.55f * Wave(p2)) * amp[k] * env[k];
                env[k] *= step[k];
            }
            float edge = i < 18 ? i / 18f : 1f;
            b[i] += s * 0.62f * edge;
        }
        AddNoiseLayer(b, 0, 0.07f, 5200f, 2600f, 0.8f, 0, 0.85f, 0.0008f, 0.016f, 0x330 + variant * 11);
        AddNoiseLayer(b, 0, 0.22f, 1900f, 1100f, 1.1f, 0, 0.24f, 0.002f, 0.045f, 0x350 + variant * 7);
        AddDecayTone(b, 0, 0.20f, 330f, 170f, 0.030f, 0.42f, 0.0010f, 0.045f);
        AddDecayTone(b, 0, 0.12f, 760f, 620f, 0.025f, 0.20f, 0.0010f, 0.030f);
        return FinishCue(b);
    }

    // Gate hit: a heavy low thud under a short timber crack, damped beam modes, a faint iron
    // band ring and a few splinters. Used when the attackers strike the gate.
    static float[] SynthGateHit(int variant)
    {
        float[] b = new float[S(0.78f)];
        var rng = new Rng(0x400 + variant * 23);
        float tune = variant == 0 ? 1f : variant == 1 ? 0.93f : 1.06f;
        AddDecayTone(b, 0, 0.70f, 92f * tune, 44f * tune, 0.070f, 0.95f, 0.002f, 0.130f);
        AddDecayTone(b, 0, 0.50f, 104f * tune, 92f * tune, 0.060f, 0.50f, 0.002f, 0.110f);
        AddDecayTone(b, 0, 0.32f, 152f * tune, 136f * tune, 0.040f, 0.36f, 0.002f, 0.070f);
        AddDecayTone(b, 0, 0.24f, 225f * tune, 200f * tune, 0.030f, 0.26f, 0.0015f, 0.050f);
        AddDecayTone(b, 0, 0.18f, 310f * tune, 275f * tune, 0.025f, 0.16f, 0.0015f, 0.035f);
        AddNoiseLayer(b, 0, 0.18f, 1400f, 600f, 0.9f, 0, 0.72f, 0.0015f, 0.030f, 0x420 + variant * 9);
        AddNoiseLayer(b, 0, 0.10f, 3400f, 2000f, 0.8f, 0, 0.32f, 0.0010f, 0.014f, 0x440 + variant * 5);
        AddDecayTone(b, 0, 0.45f, 470f * tune, 440f * tune, 0.050f, 0.09f, 0.002f, 0.200f);
        AddDecayTone(b, 0, 0.40f, 705f * tune, 660f * tune, 0.050f, 0.07f, 0.002f, 0.160f);
        for (int j = 0; j < 3; j++)
        {
            float at = 0.07f + j * 0.055f + (float)rng.Next() * 0.02f;
            AddNoiseLayer(b, S(at), 0.06f, 1100f + j * 250f, 700f, 1.4f, 0, 0.13f, 0.002f, 0.018f, 0x460 + variant * 17 + j);
        }
        AddTimber(b, 0.85f, tune, 0x480 + variant * 11);
        return FinishCue(b);
    }

    // Gate collapse: sub boom + timber crash + resonant beams + cracking timbers + rumble tail
    // and debris crackle. The longest cue (2.7 s), with a short echo for the open square.
    static float[] SynthGateCollapse(int variant)
    {
        float[] b = new float[S(2.70f)];
        var rng = new Rng(0x500 + variant * 29);
        AddDecayTone(b, 0, 2.40f, 68f, 28f, 0.120f, 1.00f, 0.004f, 0.420f);
        AddDecayTone(b, 0, 1.60f, 112f, 52f, 0.090f, 0.62f, 0.003f, 0.260f);
        AddNoiseLayer(b, 0, 0.90f, 1300f, 260f, 0.7f, 1, 0.95f, 0.004f, 0.220f, 0x520 + variant * 13);
        AddNoiseLayer(b, 0, 0.55f, 2300f, 700f, 0.8f, 0, 0.70f, 0.002f, 0.100f, 0x540 + variant * 7);
        AddDecayTone(b, 0, 0.90f, 96f, 82f, 0.080f, 0.40f, 0.004f, 0.240f);
        AddDecayTone(b, 0, 0.70f, 148f, 128f, 0.060f, 0.34f, 0.004f, 0.170f);
        AddDecayTone(b, 0, 0.50f, 236f, 205f, 0.050f, 0.22f, 0.003f, 0.120f);
        for (int j = 0; j < 9; j++)
        {
            float at = 0.02f + (float)rng.Next() * 0.85f;
            float hz = 900f + (float)rng.Next() * 1300f;
            float a = 0.26f + 0.20f * (float)rng.Next();
            float d = 0.025f + 0.020f * (float)rng.Next();
            AddNoiseLayer(b, S(at), 0.16f, hz, 500f, 1.3f, 0, a, 0.0015f, d, 0x560 + variant * 31 + j);
        }
        AddNoiseLayer(b, S(0.05f), 2.50f, 130f, 70f, 0.8f, 1, 0.55f, 0.120f, 0.950f, 0x5A0 + variant * 11);
        for (int j = 0; j < 12; j++)
        {
            float at = 0.50f + (float)rng.Next() * 1.50f;
            float hz = 1800f + (float)rng.Next() * 1800f;
            float a = 0.07f + 0.07f * (float)rng.Next();
            AddNoiseLayer(b, S(at), 0.08f, hz, 900f, 1.6f, 0, a, 0.002f, 0.016f, 0x5C0 + variant * 37 + j);
        }
        AddTimber(b, 0.90f, 0.72f, 0x5F0 + variant * 11);
        AddEcho(b, S(0.17f), 0.16f, 1f);
        return FinishCue(b, 24, 1400);
    }

    // Crowd cheer: a distant roar bed plus 22 formant-filtered "voices" (band-limited saw
    // glottal source through two vowel bandpasses, with an up/down shout contour and vibrato),
    // 34 scattered hand claps and an open-air echo. Not a recorded crowd; a layered swell built
    // to sit under the wave-clear bell.
    static float[] SynthCrowdCheer(int variant)
    {
        float duration = 2.70f;
        int n = S(duration);
        float[] b = new float[n];
        var rng = new Rng(0x800 + variant * 41);

        // Distant roar bed.
        {
            var f1 = new Svf();
            var f2 = new Svf();
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)SR;
                float x = rng.Bi();
                float band = f1.Band(x, 850f, 0.7f) + f2.Band(x, 2200f, 0.8f) * 0.5f;
                float env = Swell(t, duration, 0.38f, duration * 0.82f);
                b[i] += band * 1.5f * env;
            }
        }

        // Shouting voices.
        for (int v = 0; v < 22; v++)
        {
            float start = 0.03f + rng.Next() * 0.72f;
            float dur = 0.70f + rng.Next() * 0.85f;
            if (start + dur > duration - 0.15f) dur = duration - 0.15f - start;
            if (dur < 0.25f) continue;

            float f0 = 150f + rng.Next() * 200f;
            float f1, f2;
            float vowel = rng.Next();
            if (vowel < 0.3f) { f1 = 800f; f2 = 1250f; }       // "ah"
            else if (vowel < 0.58f) { f1 = 560f; f2 = 1750f; } // "eh"
            else if (vowel < 0.82f) { f1 = 480f; f2 = 900f; }  // "oh"
            else { f1 = 700f; f2 = 1500f; }                    // "ay"

            float rise = rng.Next() < 0.6f ? 1f : -1f;
            float contour = 0.10f + 0.16f * rng.Next();
            float amp = 0.5f + 0.5f * rng.Next();
            float attack = 0.10f + 0.14f * rng.Next();
            float vibHz = 4.2f + 1.8f * rng.Next();
            float vibP = rng.Next();
            float p1 = rng.Next(), p2 = rng.Next(), p3 = rng.Next(), p4 = rng.Next();
            var bf1 = new Svf();
            var bf2 = new Svf();
            int i0 = S(start);
            int total = S(dur);
            for (int i = 0; i < total; i++)
            {
                float t = i / (float)SR;
                float u = t / dur;
                float env = Swell(t, dur, attack, dur * 0.62f) * (1f - 0.35f * u);
                float f = f0 * (1f + contour * rise * Smooth01(u * 1.35f) + 0.012f * Mathf.Sin((vibHz * t + vibP) * 6.2831853f));
                float inc = f / SR;
                p1 += inc; if (p1 >= 1f) p1 -= 1f;
                p2 += inc * 2f; if (p2 >= 1f) p2 -= 1f;
                p3 += inc * 3f; if (p3 >= 1f) p3 -= 1f;
                p4 += inc * 4f; if (p4 >= 1f) p4 -= 1f;
                float src = Wave(p1) + 0.55f * Wave(p2) + 0.34f * Wave(p3) + 0.20f * Wave(p4);
                float form1 = bf1.Band(src, f1, 3.2f);
                float form2 = bf2.Band(src, f2, 4.0f);
                float nz = rng.Bi() * 0.12f;
                int idx = i0 + i;
                if (idx >= 0 && idx < n) b[idx] += (form1 + 0.65f * form2 + nz) * env * amp * 0.5f;
            }
        }

        // Claps.
        for (int c = 0; c < 34; c++)
        {
            float at = 0.18f + rng.Next() * 1.65f;
            float a = 0.10f + 0.16f * rng.Next();
            float hz0 = 2600f + 900f * rng.Next();
            float hz1 = 1500f + 500f * rng.Next();
            AddNoiseLayer(b, S(at), 0.09f, hz0, hz1, 1.3f, 0, a, 0.0008f, 0.012f, 0x880 + variant * 17 + c);
        }

        // Global swell and open-air echo.
        for (int i = 0; i < n; i++)
        {
            float t = i / (float)SR;
            b[i] *= Swell(t, duration, 0.22f, duration - 0.80f);
        }
        AddEcho(b, S(0.11f), 0.18f, 1f);
        AddHej(b, 0.02f, 1.2f, 16, 0x8C0 + variant * 7);
        AddCourt(b, 0.25f, 0.9f);
        return FinishCue(b, 48, 800);
    }

    // War horn: a rising fifth call (D3 -> A3) over a low D2 pedal, built from a formant-shaped
    // sawtooth stack with scoop, breath, vibrato and a soft echo. Sounds like a blown horn
    // rather than a synth lead.
    static float[] SynthHorn(int variant)
    {
        float[] b = new float[S(1.90f)];
        var rng = new Rng(0x600 + variant * 31);
        AddHornVoice(b, 0, 0.62f, 50f, 0.58f, 0.10f, 0.16f, 0.60f, ref rng);          // D3
        AddHornVoice(b, S(0.55f), 1.05f, 57f, 0.68f, 0.085f, 0.20f, 0.70f, ref rng); // A3
        AddHornVoice(b, 0, 1.65f, 38f, 0.30f, 0.16f, 0.28f, 0.40f, ref rng);         // D2 pedal
        AddEcho(b, S(0.18f), 0.17f, 1f);
        return FinishCue(b, 24, 700);
    }

    // Bell: bronze partial set on D5 (hum, prime, tierce, quint, nominal and upper partials),
    // detuned pairs for shimmer, a small strike transient and an echo. Used for rewards and
    // wave clears; pitched in the music's key so it does not fight the bed.
    static float[] SynthBell(int variant)
    {
        float[] b = new float[S(2.20f)];
        var rng = new Rng(0x700 + variant * 17);
        float baseHz = 587.33f;
        float[] ratio = { 0.50f, 1.00f, 1.19f, 1.50f, 2.00f, 2.52f, 2.66f, 3.01f, 4.10f, 5.40f };
        float[] amp = variant == 0
            ? new[] { 0.45f, 0.62f, 0.30f, 0.26f, 0.40f, 0.18f, 0.20f, 0.15f, 0.09f, 0.06f }
            : new[] { 0.50f, 0.56f, 0.36f, 0.30f, 0.42f, 0.22f, 0.24f, 0.18f, 0.12f, 0.08f };
        float[] dec = { 1.70f, 1.40f, 1.00f, 0.90f, 0.80f, 0.55f, 0.50f, 0.42f, 0.32f, 0.24f };
        int modes = ratio.Length;
        float[] ph1 = new float[modes];
        float[] ph2 = new float[modes];
        float[] env = new float[modes];
        float[] step = new float[modes];
        float[] det = new float[modes];
        for (int k = 0; k < modes; k++)
        {
            ph1[k] = rng.Next();
            ph2[k] = rng.Next();
            env[k] = 1f;
            step[k] = Mathf.Exp(-1f / (dec[k] * SR));
            det[k] = 1.0012f + 0.0026f * (float)rng.Next();
        }
        int total = S(2.15f);
        for (int i = 0; i < total; i++)
        {
            float s = 0f;
            for (int k = 0; k < modes; k++)
            {
                float inc = baseHz * ratio[k] / SR;
                float p1 = ph1[k] + inc;
                if (p1 >= 1f) p1 -= 1f;
                ph1[k] = p1;
                float p2 = ph2[k] + inc * det[k];
                if (p2 >= 1f) p2 -= 1f;
                ph2[k] = p2;
                s += (Wave(p1) + 0.45f * Wave(p2)) * amp[k] * env[k];
                env[k] *= step[k];
            }
            float edge = i < 24 ? i / 24f : 1f;
            b[i] += s * 0.42f * edge;
        }
        AddNoiseLayer(b, 0, 0.08f, 4200f, 2400f, 0.8f, 0, 0.55f, 0.0008f, 0.012f, 0x720 + variant * 9);
        AddDecayTone(b, 0, 0.30f, 175f, 120f, 0.025f, 0.38f, 0.0010f, 0.050f);
        AddEcho(b, S(0.16f), 0.16f, 1f);
        return FinishCue(b, 24, 900);
    }

    // Hoof beat: low shod-hoof thump, quick clop modes, a dirt scuff and a tiny bright click.
    // Four variants so a galloping file never repeats on the beat.
    static float[] SynthHoof(int variant)
    {
        float[] b = new float[S(0.17f)];
        float tune = 0.90f + 0.07f * variant;
        AddDecayTone(b, 0, 0.15f, 135f * tune, 72f * tune, 0.030f, 0.90f, 0.0012f, 0.034f);
        AddDecayTone(b, 0, 0.09f, 215f * tune, 150f * tune, 0.020f, 0.42f, 0.0010f, 0.024f);
        AddDecayTone(b, 0, 0.06f, 430f * tune, 350f * tune, 0.012f, 0.24f, 0.0008f, 0.013f);
        AddDecayTone(b, 0, 0.05f, 760f * tune, 620f * tune, 0.010f, 0.12f, 0.0008f, 0.009f);
        AddNoiseLayer(b, 0, 0.12f, 1900f, 700f, 1.0f, 0, 0.36f, 0.0015f, 0.027f, 0xA20 + variant * 7);
        AddNoiseLayer(b, 0, 0.10f, 3400f, 2000f, 1.2f, 0, 0.11f, 0.0010f, 0.009f, 0xA40 + variant * 5);
        AddDecayTone(b, 0, 0.08f, 560f * tune, 470f * tune, 0.012f, 0.46f, 0.0008f, 0.020f);
        AddDecayTone(b, 0, 0.06f, 980f * tune, 860f * tune, 0.010f, 0.30f, 0.0006f, 0.012f);
        return FinishCue(b, 12, 160);
    }

    // Hero sword swing: a swept band-pass whoosh (up then down) with a second bright band for
    // the edge, a low air body and a faint blade ring. Three sweep timings / centres.
    static float[] SynthHeroSwing(int variant)
    {
        float dur = variant == 0 ? 0.38f : variant == 1 ? 0.34f : 0.42f;
        float[] b = new float[S(dur)];
        var rng = new Rng(0xB00 + variant * 13);
        var f1 = new Svf();
        var f2 = new Svf();
        var f3 = new Svf();
        float centre = variant == 0 ? 1f : variant == 1 ? 1.12f : 0.90f;
        float peakAt = 0.42f + 0.05f * variant;
        int n = b.Length;
        for (int i = 0; i < n; i++)
        {
            float u = i / (float)(n - 1);
            float sweep = u < peakAt ? Smooth01(u / peakAt) : 1f - Smooth01((u - peakAt) / (1f - peakAt));
            float hz1 = 340f + 1750f * centre * sweep;
            float hz2 = 1100f + 2300f * centre * sweep;
            float shape = Mathf.Sin(Mathf.PI * Mathf.Pow(u, 0.82f));
            if (shape < 0f) shape = 0f; // guard the rounding residue at u = 1 before Pow
            float env = Mathf.Pow(shape, 1.35f);
            float x = rng.Bi();
            // Main air band dominates; the upper band is kept low and soft so the swing reads as
            // a heavy blade through air rather than a hiss.
            float s = f1.Band(x, hz1, 1.5f) * 2.4f + f2.Band(x, hz2, 1.8f) * 0.8f + f3.Band(x, 160f + 240f * sweep, 1.2f) * 1.4f;
            b[i] += s * env;
        }
        AddDecayTone(b, S(0.05f), 0.28f, 2100f * centre, 1500f * centre, 0.080f, 0.05f, 0.030f, 0.090f);
        return FinishCue(b, 48, 300);
    }

    // Thunder / winged slam: sub drop + mid boom, an impact crack, a low body noise, a long
    // rumble tail, scattered crackle and an echo. The biggest cue after the gate collapse.
    static float[] SynthThunderSlam(int variant)
    {
        float[] b = new float[S(2.50f)];
        var rng = new Rng(0xC00 + variant * 29);
        AddDecayTone(b, 0, 2.20f, 66f, 27f, 0.100f, 1.00f, 0.003f, 0.460f);
        AddDecayTone(b, 0, 1.60f, 120f, 48f, 0.080f, 0.68f, 0.002f, 0.240f);
        AddNoiseLayer(b, 0, 0.35f, 3600f, 900f, 0.7f, 0, 0.95f, 0.0015f, 0.075f, 0xC20 + variant * 13);
        AddNoiseLayer(b, S(0.045f), 0.40f, 2200f, 500f, 0.8f, 0, 0.62f, 0.003f, 0.110f, 0xC40 + variant * 7);
        AddNoiseLayer(b, 0, 0.70f, 600f, 180f, 0.8f, 1, 0.70f, 0.004f, 0.160f, 0xC60 + variant * 5);
        AddNoiseLayer(b, S(0.06f), 2.30f, 160f, 60f, 0.8f, 1, 0.60f, 0.080f, 0.850f, 0xC80 + variant * 11);
        for (int j = 0; j < 8; j++)
        {
            float at = 0.08f + (float)rng.Next() * 1.10f;
            float hz = 1500f + (float)rng.Next() * 1600f;
            float a = 0.12f + 0.12f * (float)rng.Next();
            AddNoiseLayer(b, S(at), 0.10f, hz, 600f, 1.4f, 0, a, 0.002f, 0.020f, 0xCA0 + variant * 17 + j);
        }
        AddTimber(b, 0.70f, 0.82f, 0xCD0 + variant * 11);
        AddEcho(b, S(0.19f), 0.20f, 1f);
        return FinishCue(b, 24, 1200);
    }

    // UI click: a warm wooden/brass tick (three damped modes + low thock + tiny click noise),
    // quiet enough to sit under the menu bed. Not a synthetic beep.
    static float[] SynthUiClick(int variant)
    {
        float[] b = new float[S(0.10f)];
        float tune = variant == 0 ? 1f : variant == 1 ? 0.93f : 1.09f;
        AddDecayTone(b, 0, 0.09f, 820f * tune, 760f * tune, 0.012f, 0.62f, 0.0008f, 0.016f);
        AddDecayTone(b, 0, 0.08f, 1240f * tune, 1120f * tune, 0.010f, 0.44f, 0.0008f, 0.011f);
        AddDecayTone(b, 0, 0.07f, 1810f * tune, 1600f * tune, 0.008f, 0.22f, 0.0008f, 0.008f);
        AddDecayTone(b, 0, 0.09f, 240f * tune, 205f * tune, 0.020f, 0.40f, 0.0010f, 0.020f);
        AddNoiseLayer(b, 0, 0.03f, 3800f, 2400f, 1.1f, 0, 0.28f, 0.0006f, 0.006f, 0xD20 + variant * 7);
        return FinishCue(b, 8, 120);
    }

    // Footstep (bonus cue, e.g. the hero's boots): a soft earth/stone step with a low thump and
    // short muffled noise, much quieter than a hoof. Three variants.
    static float[] SynthFootstep(int variant)
    {
        float[] b = new float[S(0.18f)];
        float tune = 0.90f + 0.08f * variant;
        AddDecayTone(b, 0, 0.15f, 105f * tune, 62f * tune, 0.030f, 0.80f, 0.002f, 0.034f);
        AddNoiseLayer(b, 0, 0.14f, 900f, 420f, 0.9f, 0, 0.50f, 0.004f, 0.032f, 0xE00 + variant * 9);
        AddNoiseLayer(b, 0, 0.08f, 2600f, 1400f, 1.1f, 0, 0.16f, 0.002f, 0.014f, 0xE20 + variant * 5);
        return FinishCue(b, 12, 160);
    }

    // Hound roar / howl: a chesty, rough glottal pulse train through two throat formants,
    // a low-passed breath body, a sub pedal and a short open-air echo. Variant 0 is the
    // short pounce growl; variant 1 is the longer rising summon / terror howl.
    static float[] SynthHoundRoar(int variant)
    {
        float dur = variant == 0 ? 1.05f : 1.35f;
        int n = S(dur);
        float[] b = new float[n];
        var rng = new Rng(0xF00 + variant * 37);
        var f1 = new Svf();
        var f2 = new Svf();
        var f3 = new Svf();
        float f0 = variant == 0 ? 86f : 74f;
        float p1 = rng.Next(), p2 = rng.Next(), p3 = rng.Next();
        for (int i = 0; i < n; i++)
        {
            float t = i / (float)SR;
            float u = t / dur;
            float env = Swell(t, dur, 0.05f, dur * 0.62f);
            float contour = variant == 0
                ? 1f - 0.24f * Smooth01(u * 1.4f)
                : 1f - 0.30f * Smooth01(u * 1.2f) + 0.26f * Mathf.Sin(Mathf.PI * Clamp01(u * 1.25f));
            float vibrato = 1f + 0.018f * Mathf.Sin(t * 36f + Mathf.Sin(t * 7f) * 1.4f);
            float f = f0 * contour * vibrato;
            float rough = 1f + 0.28f * Mathf.Sin(t * 29f) + 0.14f * Mathf.Sin(t * 47f + 1.3f);
            p1 += f / SR; if (p1 >= 1f) p1 -= 1f;
            p2 += f * 2f / SR; p2 -= Mathf.Floor(p2);
            p3 += f * 3f / SR; p3 -= Mathf.Floor(p3);
            float throat = Wave(p1) * 0.65f + Wave(p2) * 0.30f + Wave(p3) * 0.18f;
            float src = throat * rough;
            float formant = f1.Band(src, f0 * 6.2f, 1.8f) * 2.4f
                + f2.Band(src, f0 * 11f + 120f * Mathf.Sin(t * 11f), 2.2f) * 1.5f
                + f3.Low(rng.Bi() * rough, f0 * 3.2f, 0.9f) * 2.2f;
            b[i] += formant * env * 0.42f;
        }
        AddNoiseLayer(b, 0, dur, 1500f, 480f, 0.8f, 0, 0.30f, 0.06f, dur * 0.52f, 0xF20 + variant * 17);
        AddDecayTone(b, 0, 0.80f, 62f, 38f, 0.12f, 0.24f, 0.03f, 0.50f);
        AddNoiseLayer(b, S(dur * 0.56f), 0.34f, 950f, 300f, 0.9f, 1, 0.24f, 0.02f, 0.10f, 0xF30 + variant * 11);
        AddEcho(b, S(0.14f), 0.15f, 1f);
        return FinishCue(b, 48, 600);
    }

    // Hound feast: wet tearing, a low growl bed, then uneven bone crunches (short
    // thumps plus bright cracks) timed so each variant reads as chewing, not noise.
    static float[] SynthHoundFeast(int variant)
    {
        float dur = variant == 0 ? 0.82f : 0.92f;
        float[] b = new float[S(dur)];
        var rng = new Rng(0xF50 + variant * 43);
        AddNoiseLayer(b, 0, 0.34f, 1350f, 380f, 1.1f, 0, 0.55f, 0.03f, 0.16f, 0xF60 + variant * 19);
        AddNoiseLayer(b, S(0.10f), 0.24f, 720f, 180f, 0.9f, 1, 0.36f, 0.02f, 0.09f, 0xF70 + variant * 13);
        AddDecayTone(b, 0, 0.55f, 112f, 68f, 0.09f, 0.30f, 0.03f, 0.22f);
        for (int j = 0; j < 5; j++)
        {
            float at = 0.07f + j * 0.13f + (float)rng.Next() * 0.04f;
            float amp = 0.34f + 0.30f * (float)rng.Next();
            float f1 = 210f + 170f * (float)rng.Next();
            AddDecayTone(b, S(at), 0.10f, f1, 70f, 0.02f, amp, 0.001f, 0.030f);
            AddNoiseLayer(b, S(at), 0.06f, 2500f, 900f, 1.4f, 0, amp * 0.70f, 0.001f, 0.020f, 0xF80 + variant * 31 + j);
        }
        AddNoiseLayer(b, S(0.46f), 0.30f, 900f, 240f, 0.9f, 1, 0.22f, 0.02f, 0.10f, 0xF90 + variant * 17);
        return FinishCue(b, 24, 300);
    }

    // ------------------------------------------------------------------------------------
    // Music synthesis (D Aeolian: D E F G A Bb C; drone on D/A; 90 BPM; 4/4)
    // ------------------------------------------------------------------------------------

    struct Note
    {
        public readonly float Beat;
        public readonly float Beats;
        public readonly float Midi;
        public readonly float Vel;
        public readonly float Scoop;

        public Note(float beat, float beats, float midi, float vel, float scoop = 0f)
        {
            Beat = beat;
            Beats = beats;
            Midi = midi;
            Vel = vel;
            Scoop = scoop;
        }
    }

    // Menu ney melody, 8 bars. Phrase A (bars 1-4) descends to D; phrase B (bars 5-8) rises to
    // A/Bb and settles back to a long D. `Scoop` is a grace-like fall from the upper neighbour.
    static readonly Note[] MenuMelody =
    {
        new Note(0f, 1.5f, 62f, 0.90f, 1.6f), new Note(1.5f, 0.5f, 64f, 0.72f), new Note(2f, 1f, 65f, 0.92f), new Note(3f, 1f, 64f, 0.72f),
        new Note(4f, 2f, 62f, 0.88f), new Note(6f, 1f, 60f, 0.70f), new Note(7f, 1f, 62f, 0.80f),
        new Note(8f, 1f, 65f, 0.88f), new Note(9f, 1f, 67f, 0.82f), new Note(10f, 1.5f, 69f, 0.96f, 1.6f), new Note(11.5f, 0.5f, 67f, 0.72f),
        new Note(12f, 0.5f, 65f, 0.76f), new Note(12.5f, 0.5f, 64f, 0.70f), new Note(13f, 2.5f, 62f, 0.90f),
        new Note(16f, 1.5f, 69f, 0.95f, 1.6f), new Note(17.5f, 0.5f, 67f, 0.72f), new Note(18f, 1f, 65f, 0.85f), new Note(19f, 1f, 64f, 0.74f),
        new Note(20f, 0.5f, 65f, 0.76f), new Note(20.5f, 0.5f, 67f, 0.78f), new Note(21f, 1f, 69f, 0.90f), new Note(22f, 1f, 70f, 0.94f), new Note(23f, 1f, 69f, 0.84f),
        new Note(24f, 1f, 67f, 0.86f), new Note(25f, 0.5f, 65f, 0.72f), new Note(25.5f, 0.5f, 64f, 0.70f), new Note(26f, 1f, 65f, 0.82f), new Note(27f, 1f, 62f, 0.84f),
        new Note(28f, 3f, 62f, 0.92f)
    };

    // High-intensity zurna-like reed riff, 8 bars. Same mode as the rest of the score, syncopated
    // 8ths with a lift to D5 in bars 5-6.
    static readonly Note[] HighRiff =
    {
        new Note(0f, 0.5f, 69f, 1.00f), new Note(0.5f, 0.5f, 69f, 0.86f), new Note(1f, 0.5f, 70f, 0.94f), new Note(1.5f, 0.5f, 69f, 0.86f),
        new Note(2f, 0.5f, 67f, 0.94f), new Note(2.5f, 0.5f, 65f, 0.86f), new Note(3f, 0.5f, 64f, 0.90f), new Note(3.5f, 0.5f, 65f, 0.86f),
        new Note(4f, 1f, 62f, 0.96f), new Note(5f, 0.5f, 65f, 0.86f), new Note(5.5f, 0.5f, 67f, 0.90f), new Note(6f, 1f, 69f, 0.98f),
        new Note(7f, 0.5f, 67f, 0.88f), new Note(7.5f, 0.5f, 65f, 0.86f),
        new Note(8f, 0.5f, 69f, 1.00f), new Note(8.5f, 0.5f, 69f, 0.86f), new Note(9f, 0.5f, 70f, 0.94f), new Note(9.5f, 0.5f, 69f, 0.86f),
        new Note(10f, 0.5f, 67f, 0.94f), new Note(10.5f, 0.5f, 65f, 0.86f), new Note(11f, 0.5f, 62f, 0.90f), new Note(11.5f, 0.5f, 64f, 0.86f),
        new Note(12f, 1.5f, 65f, 0.98f), new Note(13.5f, 0.5f, 64f, 0.86f), new Note(14f, 2f, 62f, 0.94f),
        new Note(16f, 0.5f, 74f, 1.00f), new Note(16.5f, 0.5f, 72f, 0.88f), new Note(17f, 0.5f, 70f, 0.94f), new Note(17.5f, 0.5f, 69f, 0.88f),
        new Note(18f, 0.5f, 67f, 0.94f), new Note(18.5f, 0.5f, 65f, 0.86f), new Note(19f, 0.5f, 67f, 0.90f), new Note(19.5f, 0.5f, 69f, 0.90f),
        new Note(20f, 1f, 69f, 0.98f), new Note(21f, 0.5f, 67f, 0.86f), new Note(21.5f, 0.5f, 65f, 0.86f), new Note(22f, 0.5f, 64f, 0.90f),
        new Note(22.5f, 0.5f, 65f, 0.86f), new Note(23f, 1f, 62f, 0.94f),
        new Note(24f, 0.5f, 65f, 0.94f), new Note(24.5f, 0.5f, 67f, 0.86f), new Note(25f, 0.5f, 69f, 0.94f), new Note(25.5f, 0.5f, 70f, 0.94f),
        new Note(26f, 0.5f, 69f, 0.90f), new Note(26.5f, 0.5f, 67f, 0.86f), new Note(27f, 0.5f, 65f, 0.90f), new Note(27.5f, 0.5f, 64f, 0.86f),
        new Note(28f, 1f, 62f, 1.00f), new Note(29f, 0.5f, 64f, 0.88f), new Note(29.5f, 0.5f, 65f, 0.90f), new Note(30f, 1.5f, 62f, 0.94f)
    };

    static readonly float[] MenuPluckA = { 50f, 57f, 62f, 57f }; // D3 A3 D4 A3
    static readonly float[] MenuPluckB = { 50f, 57f, 53f, 57f }; // D3 A3 F3 A3

    // Drone stem (4 bars, loops twice per 8-bar phrase): D2/A2/D3 partials quantised to integer
    // cycles per loop so the seam is mathematically continuous, slow LFOs and a quiet air bed.
    static float[] SynthDrone()
    {
        int n = ShortLoopSamples;
        float[] b = new float[n];
        float loopSec = n / (float)SR;

        AddDronePartial(b, 73.416f, 0.52f, loopSec, 1, 0.18f, 0.13f, 0.31f);
        AddDronePartial(b, 73.416f * 1.004f, 0.30f, loopSec, 2, 0.22f, 0.57f, 0.71f);
        AddDronePartial(b, 110.00f, 0.30f, loopSec, 1, 0.15f, 0.42f, 0.11f);
        AddDronePartial(b, 146.83f, 0.22f, loopSec, 2, 0.20f, 0.78f, 0.53f);
        AddDronePartial(b, 220.00f, 0.10f, loopSec, 3, 0.25f, 0.21f, 0.87f);
        AddDronePartial(b, 293.66f, 0.055f, loopSec, 2, 0.30f, 0.66f, 0.27f);
        AddDronePartial(b, 440.00f, 0.030f, loopSec, 3, 0.35f, 0.09f, 0.61f);
        AddDronePartial(b, 146.83f, 0.15f, loopSec, 1, 0.10f, 0.33f, 0.77f);
        AddDronePartial(b, 220.25f, 0.07f, loopSec, 2, 0.12f, 0.91f, 0.19f);

        // Quiet moving air / bow hiss, folded so the loop seam stays continuous.
        var rng = new Rng(0xD20E);
        var af = new Svf();
        var af2 = new Svf();
        float[] air = new float[n + 24000];
        for (int i = 0; i < air.Length; i++)
        {
            float x = rng.Bi();
            float s = af.Band(x, 780f, 0.8f) + af2.Band(x, 2100f, 1.1f) * 0.45f;
            float u = (i % n) / (float)n;
            float env = 0.70f + 0.30f * Mathf.Sin((u * 2f + 0.2f) * 6.2831853f);
            air[i] = s * env;
        }
        for (int i = n; i < air.Length; i++) air[i - n] += air[i];
        for (int i = 0; i < n; i++) b[i] += air[i] * 0.05f;

        RemoveDc(b);
        Normalize(b, 0.98f);
        return b;
    }

    // Menu stem (8 bars): ney melody + soft plucked çifteli ostinato + gentle frame drum.
    static float[] SynthMenuStem()
    {
        int loop = LongLoopSamples;
        float[] raw = new float[loop + TailSamples];
        var rng = new Rng(0x4D454E55);

        for (int i = 0; i < MenuMelody.Length; i++)
        {
            Note nt = MenuMelody[i];
            float secs = nt.Beats * (BeatSamples / (float)SR) * 0.955f;
            AddFlute(raw, Beat(nt.Beat), secs, nt.Midi, 0.62f * nt.Vel, 0.30f, nt.Scoop, ref rng);
        }
        for (int bar = 0; bar < 8; bar++)
        {
            float[] pattern = (bar == 4 || bar == 5) ? MenuPluckB : MenuPluckA;
            for (int q = 0; q < 4; q++) AddPluck(raw, Beat(bar * 4 + q), pattern[q], 0.26f, 0.24f, 1.05f, ref rng);
        }
        for (int bar = 0; bar < 8; bar++)
        {
            AddDrum(raw, Beat(bar * 4), 84f, 0.44f, 0.24f, 0.28f, 0.18f, 600f, ref rng);
            AddDrum(raw, Beat(bar * 4 + 2), 236f, 0.24f, 0.07f, 0.18f, 0.68f, 2600f, ref rng);
            if (bar == 3 || bar == 7) AddDrum(raw, Beat(bar * 4 + 3.5f), 330f, 0.14f, 0.045f, 0.12f, 0.9f, 3400f, ref rng);
        }
        AddEcho(raw, S(0.14f), 0.13f, 1f);

        float[] b = FoldLoop(raw, loop);
        RemoveDc(b);
        Normalize(b, 0.98f);
        return b;
    }

    // Battle stem (4 bars): maqsum-family frame-drum groove (dum on 1 and 3, teks on the
    // off-8ths, ghost kas, a fill in bar 4) over a driving D2/A2 plucked bass ostinato.
    static float[] SynthBattleStem()
    {
        int loop = ShortLoopSamples;
        float[] raw = new float[loop + TailSamples];
        var rng = new Rng(0x42415454);

        for (int bar = 0; bar < 4; bar++)
        {
            bool fill = bar == 3;
            // dums
            AddDrum(raw, Step(bar, 0), 84f, 0.95f, 0.26f, 0.30f, 0.22f, 620f, ref rng);
            AddDrum(raw, Step(bar, 8), 84f, 0.84f, 0.25f, 0.30f, 0.22f, 620f, ref rng);
            if (fill) AddDrum(raw, Step(bar, 14), 84f, 0.72f, 0.24f, 0.28f, 0.22f, 620f, ref rng);
            // teks
            AddDrum(raw, Step(bar, 2), 236f, 0.60f, 0.075f, 0.18f, 0.68f, 2600f, ref rng);
            AddDrum(raw, Step(bar, 6), 236f, 0.50f, 0.075f, 0.18f, 0.68f, 2600f, ref rng);
            AddDrum(raw, Step(bar, 12), 238f, 0.66f, 0.075f, 0.18f, 0.68f, 2600f, ref rng);
            if (bar == 1 || fill) AddDrum(raw, Step(bar, 10), 240f, 0.42f, 0.07f, 0.16f, 0.70f, 2800f, ref rng);
            if (bar != 2) AddDrum(raw, Step(bar, 14), 238f, 0.40f, 0.07f, 0.18f, 0.70f, 2700f, ref rng);
            if (fill)
            {
                AddDrum(raw, Step(bar, 11), 242f, 0.36f, 0.065f, 0.16f, 0.70f, 2800f, ref rng);
                AddDrum(raw, Step(bar, 13), 246f, 0.48f, 0.065f, 0.16f, 0.72f, 2900f, ref rng);
                AddDrum(raw, Step(bar, 15), 250f, 0.52f, 0.065f, 0.16f, 0.74f, 3000f, ref rng);
            }
            // ghost kas
            AddDrum(raw, Step(bar, 4), 330f, 0.26f, 0.045f, 0.12f, 0.90f, 3400f, ref rng);
            AddDrum(raw, Step(bar, 10), 330f, 0.24f, 0.045f, 0.12f, 0.90f, 3400f, ref rng);
            if (bar == 2) AddDrum(raw, Step(bar, 13), 330f, 0.22f, 0.045f, 0.12f, 0.90f, 3400f, ref rng);
        }

        for (int bar = 0; bar < 4; bar++)
        {
            AddPluck(raw, Step(bar, 0), 38f, 0.60f, 0.16f, 0.95f, ref rng);
            AddPluck(raw, Step(bar, 4), 38f, 0.50f, 0.15f, 0.95f, ref rng);
            AddPluck(raw, Step(bar, 6), 45f, 0.48f, 0.15f, 0.95f, ref rng);
            AddPluck(raw, Step(bar, 8), 38f, 0.56f, 0.16f, 0.95f, ref rng);
            AddPluck(raw, Step(bar, 10), 38f, 0.44f, 0.14f, 0.95f, ref rng);
            if (bar == 3)
            {
                AddPluck(raw, Step(bar, 12), 48f, 0.50f, 0.15f, 0.95f, ref rng); // C3 turnaround
                AddPluck(raw, Step(bar, 14), 45f, 0.50f, 0.15f, 0.95f, ref rng);
            }
            else
            {
                AddPluck(raw, Step(bar, 12), 45f, 0.52f, 0.15f, 0.95f, ref rng);
                AddPluck(raw, Step(bar, 14), 38f, 0.46f, 0.15f, 0.95f, ref rng);
            }
        }

        float[] b = FoldLoop(raw, loop);
        RemoveDc(b);
        Normalize(b, 0.98f);
        return b;
    }

    // High-intensity stem (8 bars): 16th shaker, ghost ka clatter and extra teks, 8th-note
    // plucked ostinato, the reed riff and low D3/A3 horn stabs every other bar.
    static float[] SynthHighStem()
    {
        int loop = LongLoopSamples;
        float[] raw = new float[loop + TailSamples];
        var rng = new Rng(0x48494748);

        float[] shaker = { 0.55f, 0.26f, 0.42f, 0.27f, 0.55f, 0.26f, 0.42f, 0.27f, 0.55f, 0.26f, 0.42f, 0.27f, 0.55f, 0.26f, 0.40f, 0.33f };
        for (int bar = 0; bar < 8; bar++)
        {
            for (int st = 0; st < 16; st++) AddShaker(raw, Step(bar, st), 0.36f * shaker[st], ref rng);
        }

        float[] kaVel = { 0f, 0.30f, 0f, 0.36f, 0f, 0.28f, 0f, 0.38f, 0f, 0.30f, 0f, 0.36f, 0f, 0.28f, 0f, 0.42f };
        for (int bar = 0; bar < 8; bar++)
        {
            for (int st = 0; st < 16; st++)
            {
                if (kaVel[st] > 0f) AddDrum(raw, Step(bar, st), 338f, 0.36f * (kaVel[st] / 0.40f), 0.042f, 0.12f, 0.90f, 3500f, ref rng);
            }
            AddDrum(raw, Step(bar, 4), 240f, 0.42f, 0.068f, 0.18f, 0.72f, 2800f, ref rng);
            AddDrum(raw, Step(bar, 12), 242f, 0.44f, 0.068f, 0.18f, 0.72f, 2800f, ref rng);
        }

        float[] plA = { 50f, 57f, 62f, 57f, 50f, 57f, 53f, 57f };
        float[] plB = { 50f, 57f, 62f, 57f, 53f, 57f, 62f, 57f };
        for (int bar = 0; bar < 8; bar++)
        {
            float[] p = (bar == 3 || bar == 7) ? plB : plA;
            for (int e = 0; e < 8; e++) AddPluck(raw, Step(bar, e * 2), p[e], 0.40f, 0.085f, 1.15f, ref rng);
            if ((bar & 1) == 1) AddPluck(raw, Step(bar, 15), 57f, 0.30f, 0.07f, 1.15f, ref rng);
        }

        for (int i = 0; i < HighRiff.Length; i++)
        {
            Note nt = HighRiff[i];
            float secs = nt.Beats * (BeatSamples / (float)SR) * 0.86f;
            AddReed(raw, Beat(nt.Beat), secs, nt.Midi, 0.46f * nt.Vel, ref rng);
        }

        for (int bar = 0; bar < 8; bar += 2)
        {
            AddHornVoice(raw, Beat(bar * 4), 0.95f, 50f, 0.30f, 0.07f, 0.28f, 0.40f, ref rng);
            AddHornVoice(raw, Beat(bar * 4), 0.95f, 57f, 0.25f, 0.07f, 0.28f, 0.40f, ref rng);
        }

        AddEcho(raw, S(0.11f), 0.08f, 1f);

        float[] b = FoldLoop(raw, loop);
        RemoveDc(b);
        Normalize(b, 0.98f);
        return b;
    }

    // ------------------------------------------------------------------------------------
    // Instruments and DSP helpers
    // ------------------------------------------------------------------------------------

    // Sine wavetable: 2048 points + guard. Cheaper than Math.Sin in the tight note loops and
    // accurate enough for these bandwidths.
    const int SineSize = 2048;
    static readonly float[] SineTable = BuildSineTable();

    static float[] BuildSineTable()
    {
        float[] t = new float[SineSize + 1];
        for (int i = 0; i <= SineSize; i++) t[i] = (float)Math.Sin(2.0 * Math.PI * i / SineSize);
        return t;
    }

    // phase in cycles, expected in [0, 1).
    static float Wave(float phase)
    {
        float p = phase * SineSize;
        int i = (int)p;
        if (i < 0) i = 0;
        if (i >= SineSize) i = SineSize - 1;
        float f = p - i;
        return SineTable[i] + (SineTable[i + 1] - SineTable[i]) * f;
    }

    // xorshift32: deterministic across platforms and runs, no shared global state.
    struct Rng
    {
        uint s;

        public Rng(int seed)
        {
            uint x = (uint)seed * 747796405u + 2891336453u;
            s = x == 0u ? 0x9E3779B9u : x;
        }

        public uint NextU()
        {
            uint x = s;
            x ^= x << 13;
            x ^= x >> 17;
            x ^= x << 5;
            s = x;
            return x;
        }

        public float Next() { return (NextU() & 0xFFFFFFu) * (1f / 16777216f); }
        public float Bi() { return Next() * 2f - 1f; }
    }

    // Chamberlin state-variable filter (band / low / high). Cutoff is clamped to a stable range
    // for 24 kHz; one instance per band so the state cannot leak between layers.
    struct Svf
    {
        float low, band;

        float Step(float x, float hz, float q, out float high)
        {
            if (hz < 30f) hz = 30f; else if (hz > 5600f) hz = 5600f;
            float f = 2f * Mathf.Sin(Mathf.PI * hz / SR);
            float damp = 1f / (q < 0.5f ? 0.5f : q);
            low += f * band;
            high = x - low - damp * band;
            band += f * high;
            return low;
        }

        public float Band(float x, float hz, float q) { Step(x, hz, q, out _); return band; }
        public float Low(float x, float hz, float q) { return Step(x, hz, q, out _); }
        public float High(float x, float hz, float q) { Step(x, hz, q, out float hi); return hi; }
    }

    static int S(float seconds) { return (int)(seconds * SR); }
    static int Beat(float beat) { return (int)Mathf.Round(beat * BeatSamples); }
    static int Step(int bar, int sixteenth) { return (bar * 16 + sixteenth) * (BeatSamples / 4); }

    static float Clamp01(float x) { return x < 0f ? 0f : x > 1f ? 1f : x; }

    static float Smooth01(float x)
    {
        x = Clamp01(x);
        return x * x * (3f - 2f * x);
    }

    static float Midi(float note) { return 440f * Mathf.Pow(2f, (note - 69f) * (1f / 12f)); }

    // Envelope: smooth attack, hold, smooth release to zero at `duration`.
    static float Swell(float t, float duration, float attack, float releaseStart)
    {
        if (t <= 0f || t >= duration) return 0f;
        if (t < attack) return Smooth01(t / attack);
        if (t > releaseStart) return 1f - Smooth01((t - releaseStart) / Mathf.Max(0.001f, duration - releaseStart));
        return 1f;
    }

    static void RemoveDc(float[] b)
    {
        if (b == null || b.Length == 0) return;
        double sum = 0.0;
        for (int i = 0; i < b.Length; i++) sum += b[i];
        float mean = (float)(sum / b.Length);
        if (mean > 1e-7f || mean < -1e-7f)
        {
            for (int i = 0; i < b.Length; i++) b[i] -= mean;
        }
    }

    static void Normalize(float[] b, float targetPeak)
    {
        if (b == null || b.Length == 0) return;
        float p = 0f;
        for (int i = 0; i < b.Length; i++)
        {
            float a = b[i] < 0f ? -b[i] : b[i];
            if (a > p) p = a;
        }
        if (p < 1e-6f) return;
        float g = targetPeak / p;
        for (int i = 0; i < b.Length; i++) b[i] *= g;
    }

    // Cue finish: DC removal, peak normalise to 0.98, short click-free edges.
    static float[] FinishCue(float[] b, int fadeIn = 24, int fadeOut = 256)
    {
        if (b == null || b.Length == 0) return b;
        RemoveDc(b);
        Normalize(b, 0.98f);
        int n = b.Length;
        int fi = Mathf.Min(fadeIn, n / 4);
        int fo = Mathf.Min(fadeOut, n / 3);
        for (int i = 0; i < fi; i++) b[i] *= i / (float)fi;
        for (int i = 0; i < fo; i++) b[n - 1 - i] *= i / (float)fo;
        return b;
    }

    // Fold decay / echo tails that ran past the loop boundary back to the start. Because the
    // stems are started together with PlayScheduled and every event's tail is wrapped, the
    // loop seam is sample-continuous rather than faded.
    static float[] FoldLoop(float[] raw, int loopLen)
    {
        float[] b = new float[loopLen];
        Array.Copy(raw, b, loopLen);
        for (int i = loopLen; i < raw.Length; i++) b[i - loopLen] += raw[i];
        return b;
    }

    // Feedback echo / open-air slap. `wet` is the single-tap feedback gain; in-place, so taps
    // decay geometrically. Used on cues and on the two melodic stems only (drums stay tight).
    static void AddEcho(float[] buf, int delay, float wet, float mix)
    {
        if (buf == null || delay <= 0 || delay >= buf.Length || wet <= 0f) return;
        float g = wet * mix;
        for (int i = delay; i < buf.Length; i++) buf[i] += buf[i - delay] * g;
    }

    // Exponentially decaying sine with an exponential pitch glide:
    // f(t) = fEnd + (fStart - fEnd) * exp(-t / glide), amplitude = amp * exp(-t / decay).
    static void AddDecayTone(float[] buf, int start, float seconds, float fStart, float fEnd, float glide, float amp, float attack, float decay)
    {
        if (buf == null || amp <= 0f) return;
        int total = (int)(seconds * SR);
        if (total <= 0) return;
        float g = Mathf.Max(0.0005f, glide);
        float att = Mathf.Max(0.0002f, attack);
        float dec = Mathf.Max(0.001f, decay);
        float ph = 0f;
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float f = fEnd + (fStart - fEnd) * Mathf.Exp(-t / g);
            ph += f / SR;
            if (ph >= 1f) ph -= 1f;
            float env = (t < att ? Smooth01(t / att) : 1f) * Mathf.Exp(-t / dec);
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += Wave(ph) * amp * env;
        }
    }

    // Filtered-noise layer, peak-normalised to `amp` so layer balance is predictable. The filter
    // centre glides from hzStart to hzEnd; mode 0 = band, 1 = low-pass, 2 = high-pass.
    static void AddNoiseLayer(float[] buf, int start, float seconds, float hzStart, float hzEnd, float q, int mode, float amp, float attack, float decay, int seed)
    {
        if (buf == null || amp <= 0f) return;
        int total = (int)(seconds * SR);
        if (total <= 0) return;
        if (start >= buf.Length || start + total <= 0) return;

        float[] tmp = new float[total];
        var rng = new Rng(seed);
        var f = new Svf();
        float glide = Mathf.Max(0.008f, seconds * 0.28f);
        float att = Mathf.Max(0.0002f, attack);
        float dec = Mathf.Max(0.001f, decay);
        float peak = 0f;
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float hz = hzEnd + (hzStart - hzEnd) * Mathf.Exp(-t / glide);
            float x = rng.Bi();
            float y;
            if (mode == 0) y = f.Band(x, hz, q);
            else if (mode == 1) y = f.Low(x, hz, q);
            else y = f.High(x, hz, q);
            float env = (t < att ? Smooth01(t / att) : 1f) * Mathf.Exp(-t / dec);
            float v = y * env;
            tmp[i] = v;
            float a = v < 0f ? -v : v;
            if (a > peak) peak = a;
        }
        if (peak < 1e-7f) return;
        float gain = amp / peak;
        int from = start < 0 ? -start : 0;
        int to = start + total > buf.Length ? buf.Length - start : total;
        for (int i = from; i < to; i++) buf[start + i] += tmp[i] * gain;
    }

    static readonly float[] DrumRatio = { 1f, 1.593f, 2.136f, 2.296f, 2.653f };
    static readonly float[] DrumModeAmp = { 1f, 0.56f, 0.34f, 0.22f, 0.13f };
    static readonly float[] DrumModeDecay = { 1f, 0.55f, 0.42f, 0.36f, 0.30f };

    // Frame drum / darbuka voice: circular-membrane mode ratios with a pitch drop at the hit,
    // plus a band-passed noise slap. `f0` ~84 Hz = dum, ~238 Hz = tek, ~335 Hz = ka/ghost.
    static void AddDrum(float[] buf, int start, float f0, float amp, float decay, float bend, float noiseAmt, float bright, ref Rng rng)
    {
        if (buf == null || amp <= 0f) return;
        int modes = DrumRatio.Length;
        int total = (int)((decay * 5.2f + 0.06f) * SR);
        if (total <= 0) return;

        float[] ph = new float[modes];
        float[] env = new float[modes];
        float[] step = new float[modes];
        for (int k = 0; k < modes; k++)
        {
            ph[k] = rng.Next();
            env[k] = 1f;
            step[k] = Mathf.Exp(-1f / (decay * DrumModeDecay[k] * SR));
        }
        var nf = new Svf();
        float nEnv = 1f;
        float nStep = Mathf.Exp(-1f / (Mathf.Max(0.012f, decay * 0.20f) * SR));

        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float bendNow = 1f + bend * Mathf.Exp(-t / 0.016f);
            float s = 0f;
            for (int k = 0; k < modes; k++)
            {
                float p = ph[k] + f0 * DrumRatio[k] * bendNow / SR;
                if (p >= 1f) p -= 1f;
                ph[k] = p;
                s += Wave(p) * DrumModeAmp[k] * env[k];
                env[k] *= step[k];
            }
            float nz = nf.Band(rng.Bi(), bright, 1.15f) * 2.6f * noiseAmt * nEnv;
            nEnv *= nStep;
            float edge = i < 24 ? i / 24f : 1f;
            int rem = total - 1 - i;
            float tail = rem < 100 ? rem / 100f : 1f;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += (s * 0.55f + nz) * amp * edge * tail;
        }
    }

    // Riq / shaker: short bright band-limited noise burst with a 4 ms attack and ~20 ms decay.
    static void AddShaker(float[] buf, int start, float amp, ref Rng rng)
    {
        if (buf == null || amp <= 0f) return;
        int total = S(0.085f);
        var f = new Svf();
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float env = Smooth01(t / 0.004f) * Mathf.Exp(-t / 0.020f);
            float y = f.Band(rng.Bi(), 5300f, 1.3f) * 2.4f + rng.Bi() * 0.12f;
            float tail = (total - 1 - i) < 48 ? (total - 1 - i) / 48f : 1f;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += y * env * tail * amp;
        }
    }

    // Ney-like breathy flute: sine + 2nd/3rd harmonic, delayed vibrato, pitch scoop, breath
    // band-noise and a small attack chiff. `scoopSemis` > 0 starts sharp and falls into pitch.
    static void AddFlute(float[] buf, int start, float seconds, float midi, float amp, float breath, float scoopSemis, ref Rng rng)
    {
        if (buf == null || amp <= 0f || seconds <= 0f) return;
        float f0 = Midi(midi);
        float release = 0.13f;
        int total = S(seconds + release);
        if (total <= 0) return;
        float attack = 0.075f;
        float p1 = rng.Next(), p2 = rng.Next(), p3 = rng.Next();
        float vibP = rng.Next();
        float driftP = rng.Next();
        float scoopRatio = scoopSemis != 0f ? Mathf.Pow(2f, scoopSemis / 12f) : 1f;
        float airHz = Mathf.Min(4600f, f0 * 3.2f + 500f);
        var nf = new Svf();

        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float env;
            if (t < attack) env = Smooth01(t / attack);
            else if (t < seconds) env = 1f;
            else
            {
                float u = (t - seconds) / release;
                if (u >= 1f) break;
                env = 1f - Smooth01(u);
            }
            float vib = Smooth01((t - 0.16f) / 0.35f) * Mathf.Sin((vibP + t * 4.6f) * 6.2831853f);
            float drift = Mathf.Sin((driftP + t * 0.31f) * 6.2831853f);
            float cents = 0.0065f * vib + 0.0025f * drift;
            float scoop = (scoopRatio - 1f) * Mathf.Exp(-t / 0.055f);
            float inc = f0 * (1f + cents + scoop) / SR;
            p1 += inc; if (p1 >= 1f) p1 -= 1f;
            p2 += inc * 2f; if (p2 >= 1f) p2 -= 1f;
            p3 += inc * 3f; if (p3 >= 1f) p3 -= 1f;
            float tone = Wave(p1) * 0.72f + Wave(p2) * 0.13f + Wave(p3) * 0.055f;
            float chiff = 1f + 1.4f * Mathf.Exp(-t / 0.035f);
            float air = nf.Band(rng.Bi(), airHz, 0.9f) * 2.6f * breath * chiff;
            float s = (tone + air) * env * amp;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += s;
        }
    }

    // Plucked long-necked lute (çifteli / saz-like): five decaying harmonics with a slight
    // attack twang, a noise click and a 2 ms attack. Short decay = bass ostinato; longer decay
    // = the soft menu arpeggio.
    static void AddPluck(float[] buf, int start, float midi, float amp, float decay, float bright, ref Rng rng)
    {
        if (buf == null || amp <= 0f) return;
        float f0 = Midi(midi);
        int total = (int)(Mathf.Min(1.10f, decay * 4.6f) * SR);
        if (total <= 0) return;
        const int H = 5;
        float[] ph = new float[H];
        float[] env = new float[H];
        float[] step = new float[H];
        float[] a = new float[H];
        for (int k = 0; k < H; k++)
        {
            ph[k] = rng.Next();
            env[k] = 1f;
            float tau = decay / (1f + 0.42f * k);
            step[k] = Mathf.Exp(-1f / (tau * SR));
            a[k] = (k == 0 ? 1f : Mathf.Pow(k + 1, -bright)) * ((k & 1) == 1 ? 0.68f : 1f);
        }
        var click = new Svf();
        float clickHz = 1900f + 2600f * bright;
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float twang = 1f + 0.012f * Mathf.Exp(-t / 0.016f);
            float incBase = f0 * twang / SR;
            float s = 0f;
            for (int k = 0; k < H; k++)
            {
                float p = ph[k] + incBase * (k + 1) * (1f + 0.0004f * (k + 1) * (k + 1));
                if (p >= 1f) p -= 1f;
                ph[k] = p;
                s += Wave(p) * a[k] * env[k];
                env[k] *= step[k];
            }
            float nz = click.Band(rng.Bi(), clickHz, 1.1f) * 2.2f * Mathf.Exp(-t / 0.007f) * 0.24f;
            float edge = i < 40 ? i / 40f : 1f;
            int rem = total - 1 - i;
            float tail = rem < 120 ? rem / 120f : 1f;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += (s * 0.5f + nz) * amp * edge * tail;
        }
    }

    // Zurna-like double-reed for the high-intensity riff: formant-shaped harmonic stack (nasal
    // bump around 1.5 kHz / 2.8 kHz), scoop, vibrato and a little breath noise.
    static void AddReed(float[] buf, int start, float seconds, float midi, float amp, ref Rng rng)
    {
        if (buf == null || amp <= 0f || seconds <= 0f) return;
        float f0 = Midi(midi);
        const int H = 9;
        float[] ph = new float[H];
        float[] a = new float[H];
        for (int k = 0; k < H; k++)
        {
            ph[k] = rng.Next();
            float fk = f0 * (k + 1);
            float body = Mathf.Pow(k + 1, -0.92f);
            float d1 = (fk - 1500f) / 780f;
            float d2 = (fk - 2800f) / 900f;
            a[k] = body * (0.50f + 0.95f * Mathf.Exp(-d1 * d1) + 0.35f * Mathf.Exp(-d2 * d2));
        }
        float attack = 0.030f;
        float release = 0.070f;
        int total = S(seconds + release);
        float vp = rng.Next();
        var nf = new Svf();
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float env;
            if (t < attack) env = Smooth01(t / attack);
            else if (t < seconds) env = 1f;
            else
            {
                float u = (t - seconds) / release;
                if (u >= 1f) break;
                env = 1f - Smooth01(u);
            }
            float vib = 0.004f * Mathf.Sin((vp + t * 5.1f) * 6.2831853f);
            float scoop = -0.012f * Mathf.Exp(-t / 0.03f);
            float inc = f0 * (1f + vib + scoop) / SR;
            float s = 0f;
            for (int k = 0; k < H; k++)
            {
                float p = ph[k] + inc * (k + 1);
                if (p >= 1f) p -= 1f;
                ph[k] = p;
                s += Wave(p) * a[k];
            }
            float air = nf.Band(rng.Bi(), 2100f, 1.0f) * 2.0f * 0.16f;
            float outS = (s * 0.30f + air) * env * amp;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += outS;
        }
    }

    // Blown horn voice: 10 formant-weighted saw harmonics (body around 480 Hz, brass around
    // 1150 Hz), slow vibrato, attack scoop, breath noise and a gentle swell. Shared by the Horn
    // cue and the high-intensity horn stabs.
    static void AddHornVoice(float[] buf, int start, float seconds, float midi, float amp, float attack, float release, float breath, ref Rng rng)
    {
        if (buf == null || amp <= 0f || seconds <= 0f) return;
        float f0 = Midi(midi);
        const int H = 10;
        float[] ph = new float[H];
        float[] a = new float[H];
        for (int k = 0; k < H; k++)
        {
            ph[k] = rng.Next();
            float fk = f0 * (k + 1);
            float body = Mathf.Pow(k + 1, -1.05f);
            float d1 = (fk - 480f) / 330f;
            float d2 = (fk - 1150f) / 480f;
            a[k] = body * (0.50f + 0.90f * Mathf.Exp(-d1 * d1) + 0.55f * Mathf.Exp(-d2 * d2));
        }
        float att = Mathf.Max(0.005f, attack);
        float rel = Mathf.Max(0.01f, release);
        int total = S(seconds + rel);
        float vp = rng.Next();
        var nf = new Svf();
        for (int i = 0; i < total; i++)
        {
            float t = i / (float)SR;
            float env;
            if (t < att) env = Smooth01(t / att);
            else if (t < seconds) env = 1f;
            else
            {
                float u = (t - seconds) / rel;
                if (u >= 1f) break;
                env = 1f - Smooth01(u);
            }
            float vib = 0.004f * Mathf.Sin((vp + t * 4.3f) * 6.2831853f);
            float scoop = -0.018f * Mathf.Exp(-t / 0.055f);
            float inc = f0 * (1f + vib + scoop) / SR;
            float s = 0f;
            for (int k = 0; k < H; k++)
            {
                float p = ph[k] + inc * (k + 1);
                if (p >= 1f) p -= 1f;
                ph[k] = p;
                s += Wave(p) * a[k];
            }
            float air = nf.Band(rng.Bi(), 1250f, 1.0f) * 2.0f * breath;
            float swell = 0.88f + 0.12f * Smooth01(t / Mathf.Max(0.05f, seconds * 0.8f));
            float outS = (s * 0.32f + air) * env * swell * amp;
            int idx = start + i;
            if (idx >= 0 && idx < buf.Length) buf[idx] += outS;
        }
    }

    // Periodic drone partial: frequency is rounded to an integer number of cycles per loop, so
    // the stem loops without a crossfade or click. LFOs are also integer-cycle per loop.
    static void AddDronePartial(float[] b, float hz, float amp, float loopSec, int lfoCycles, float lfoDepth, float phase0, float lfoPhase)
    {
        int n = b.Length;
        int cycles = Mathf.Max(1, Mathf.RoundToInt(hz * loopSec));
        float inc = cycles / (float)n;
        float lfoInc = lfoCycles / (float)n;
        float ph = phase0;
        float lfo = lfoPhase;
        for (int i = 0; i < n; i++)
        {
            ph += inc;
            if (ph >= 1f) ph -= 1f;
            lfo += lfoInc;
            if (lfo >= 1f) lfo -= 1f;
            float g = 1f + lfoDepth * Mathf.Sin(lfo * 6.2831853f);
            b[i] += Wave(ph) * amp * g;
        }
    }
}
