using UnityEngine;

// The short tunes that say who has come and what a gift was worth. Each has an instrument and a rhythm of
// its own, so that it is known with closed eyes: horns for Skënderbeu, the çifteli for Isa Boletini, slow
// drums and low brass for Adem Jashari, a howl for the hound, hooves and a bright trumpet for the riders,
// a snare for the UÇK. The twelve shows of the gifts have twelve more. All stay in D, like the music under them.
public sealed partial class AudioLayer
{
    // ---- Instruments ------------------------------------------------------------------------------------
    // Three players of one brass instrument. The louder they blow, the more of the upper tones is heard.
    static void AddBrass(float[] b, float at, float seconds, float midi, float amp, float bite, int seed)
    {
        var rng = new Rng(seed);
        int start = S(at), total = S(seconds + 0.16f);
        const int most = 16;
        for (int player = 0; player < 3; player++)
        {
            float f0 = Midi(midi) * (1f + (player - 1) * 0.0032f), turn = rng.Next(), late = 0.012f * rng.Next(), vib = rng.Next();
            var air = new Svf();
            for (int i = 0; i < total; i++)
            {
                int at_ = start + i;
                if (at_ >= b.Length) break;
                float t = i / (float)SR - late;
                if (t <= 0f) continue;
                float loud = Smooth01(t / 0.045f) * (0.80f + 0.20f * Mathf.Exp(-t / 0.10f));
                if (t > seconds) loud *= 1f - Smooth01((t - seconds) / 0.14f);
                if (loud <= 0f) break;
                float f = f0 * (1f - 0.030f * Mathf.Exp(-t / 0.022f) + 0.0045f * Smooth01((t - 0.18f) / 0.25f) * Mathf.Sin(6.2831853f * (5.3f * t + vib)));
                turn += f / SR; turn -= (int)turn;
                float s = 0f, open = loud * bite, weight = 1f;
                for (int k = 1; k <= most && f * k < 9000f; k++)
                {
                    float p = turn * k; p -= (int)p;
                    s += Wave(p) * weight / (1f + 0.10f * k);
                    weight *= 0.55f + 0.38f * open;
                }
                b[at_] += (s * 0.30f + air.Band(rng.Bi(), 1700f, 0.8f) * 0.05f) * loud * amp;
            }
        }
    }

    // A plucked pair of steel strings, as on the çifteli: a delay line that loses its treble as it rings.
    static void AddPluck(float[] b, float at, float midi, float amp, float ring, int seed)
    {
        var rng = new Rng(seed);
        for (int pair = 0; pair < 2; pair++)
        {
            float period = SR / (Midi(midi) * (pair == 0 ? 1f : 1.0028f)) - 0.5f;
            int n = (int)period;
            float part = period - n;
            var line = new float[n + 2];
            // The plectrum strikes near the bridge: short and bright.
            float last = 0f;
            for (int i = 0; i <= n; i++) { float x = rng.Bi(); line[i] = x - 0.35f * last - (i >= n / 7 ? 0.55f * line[i - n / 7] : 0f); last = x; }
            float keep = Mathf.Pow(0.001f, period / (SR * ring)), low = 0f;
            int start = S(at + pair * 0.004f), total = S(ring), w = 0, size = n + 1;
            for (int i = 0; i < total && start + i < b.Length; i++)
            {
                int r = w + 1 >= size ? 0 : w + 1;
                float y = line[w] * part + line[r] * (1f - part);
                low = 0.62f * y + 0.38f * low;
                b[start + i] += y * amp * 0.62f;
                line[w] = low * keep;
                w = r;
            }
        }
    }

    // The tupan: a big drum struck with a wooden mallet. The knock is what a phone can play of it.
    static void AddTupan(float[] b, float at, float amp, int seed)
    {
        int s = S(at);
        AddDecayTone(b, s, 0.55f, 128f, 62f, 0.040f, 0.80f * amp, 0.0015f, 0.150f);
        AddDecayTone(b, s, 0.30f, 236f, 196f, 0.030f, 0.42f * amp, 0.0010f, 0.070f);
        AddDecayTone(b, s, 0.16f, 520f, 455f, 0.020f, 0.34f * amp, 0.0008f, 0.034f);
        AddNoiseLayer(b, s, 0.10f, 2300f, 900f, 0.8f, 0, 0.55f * amp, 0.0008f, 0.018f, seed);
    }
    static void AddSnare(float[] b, float at, float amp, int seed)
    {
        int s = S(at);
        AddDecayTone(b, s, 0.10f, 270f, 205f, 0.012f, 0.42f * amp, 0.0008f, 0.030f);
        AddNoiseLayer(b, s, 0.20f, 3600f, 2700f, 0.6f, 0, 0.62f * amp, 0.0008f, 0.042f, seed);
        AddNoiseLayer(b, s, 0.05f, 1300f, 900f, 1.0f, 0, 0.34f * amp, 0.0005f, 0.010f, seed + 1);
    }
    static void AddRoll(float[] b, float from, float to, float amp, int seed)
    {
        int k = 0;
        for (float t = from; t < to; t += 0.058f, k++)
        {
            float u = (t - from) / (to - from);
            AddSnare(b, t, amp * (0.22f + 0.78f * u * u) * (k % 2 == 0 ? 1f : 0.82f), seed + 3 * k);
        }
    }
    static void AddCymbal(float[] b, float at, float amp, int seed)
    {
        AddNoiseLayer(b, S(at), 1.40f, 5000f, 4500f, 1.2f, 0, 0.60f * amp, 0.0020f, 0.360f, seed);
        AddNoiseLayer(b, S(at), 0.50f, 2900f, 2300f, 0.7f, 0, 0.32f * amp, 0.0010f, 0.090f, seed + 1);
    }
    static void AddChime(float[] b, float at, float midi, float amp, float ring)
    {
        float f = Midi(midi);
        AddDecayTone(b, S(at), ring * 3f, f, f, 0.05f, 0.50f * amp, 0.0010f, ring);
        AddDecayTone(b, S(at), ring * 2f, f * 2.004f, f * 2.004f, 0.05f, 0.24f * amp, 0.0008f, ring * 0.6f);
        AddDecayTone(b, S(at), ring * 2f, f * 2.76f, f * 2.76f, 0.05f, 0.14f * amp, 0.0006f, ring * 0.35f);
    }

    // Many men shout "Hej!" together: a puff of air, an open e, and the j that closes it.
    static void AddHej(float[] b, float at, float amp, int men, int seed)
    {
        var rng = new Rng(seed);
        for (int m = 0; m < men; m++)
        {
            float start = at + 0.05f * rng.Next(), seconds = 0.30f + 0.12f * rng.Next(), f0 = 118f + 110f * rng.Next(), size = 0.94f + 0.16f * rng.Next();
            float turn = rng.Next(), rough = 0.5f + rng.Next(), own = amp * (0.55f + 0.45f * rng.Next()) / Mathf.Sqrt(men);
            int s0 = S(start), total = S(seconds + 0.10f);
            var a1 = new Svf(); var a2 = new Svf(); var a3 = new Svf(); var h = new Svf();
            for (int i = 0; i < total && s0 + i < b.Length; i++)
            {
                float t = i / (float)SR, u = Clamp01((t - 0.05f) / seconds), close = Smooth01((u - 0.52f) / 0.40f);
                float loud = Smooth01((t - 0.035f) / 0.035f) * (1f - Smooth01((u - 0.55f) / 0.45f));
                float f = f0 * (1.18f + 0.22f * Mathf.Sin(3.1416f * Clamp01(u * 1.3f)) - 0.34f * u) * (1f + 0.012f * rough * Mathf.Sin(t * 190f));
                turn += f / SR; turn -= (int)turn;
                // A strained voice: a narrow pulse, with breath in it.
                float open = turn < 0.36f ? Mathf.Sin(turn * 8.7266f) : 0f;
                float x = (open * open - 0.18f + rng.Bi() * 0.07f) * loud;
                float voice = a1.Band(x, (610f - 270f * close) * size, 5f) + 0.80f * a2.Band(x, (1780f + 380f * close) * size, 8f) + 0.42f * a3.Band(x, 2650f * size, 8f);
                float puff = h.Band(rng.Bi(), 1500f, 0.8f) * 0.22f * Mathf.Exp(-Mathf.Abs(t - 0.03f) / 0.022f);
                b[s0 + i] += (voice * 0.9f + puff) * own;
            }
        }
    }

    // The walls of the castle answer. Four combs and two all-pass filters, as in the first hall machines.
    static readonly int[] CombDelay = { 713, 863, 977, 1091 }, PassDelay = { 241, 83 };
    static void AddCourt(float[] b, float wet, float seconds)
    {
        var sum = new float[b.Length];
        foreach (int d in CombDelay)
        {
            var line = new float[d];
            float back = Mathf.Pow(0.001f, d / (seconds * SR)), low = 0f;
            for (int i = 0, w = 0; i < b.Length; i++)
            {
                float y = line[w];
                low = 0.68f * y + 0.32f * low;
                line[w] = b[i] + low * back;
                sum[i] += y * 0.25f;
                if (++w == d) w = 0;
            }
        }
        foreach (int d in PassDelay)
        {
            var line = new float[d];
            for (int i = 0, w = 0; i < sum.Length; i++)
            {
                float y = line[w], x = sum[i] + 0.6f * y;
                line[w] = x; sum[i] = y - 0.6f * x;
                if (++w == d) w = 0;
            }
        }
        for (int i = 0; i < b.Length; i++) b[i] += sum[i] * wet;
    }
    static float[] Tune(float seconds) { return new float[S(seconds)]; }
    static float[] Finished(float[] b, float wet = 0.34f, float room = 1.0f)
    {
        AddCourt(b, wet, room);
        return FinishCue(b, 24, 4800);
    }

    // ---- Who has come -----------------------------------------------------------------------------------
    // Three horns, slow and proud: the call of a prince. The men answer.
    static float[] SynthSkenderbeu()
    {
        var b = Tune(3.6f);
        AddTupan(b, 0f, 0.9f, 0x1101); AddTupan(b, 0.90f, 1f, 0x1102); AddTupan(b, 1.78f, 0.9f, 0x1103);
        void Three(float at, float len, float low, float mid, float top)
        {
            AddBrass(b, at, len, low, 0.62f, 0.62f, 0x1110 + (int)(at * 100)); AddBrass(b, at, len, mid, 0.52f, 0.68f, 0x1120 + (int)(at * 100));
            AddBrass(b, at, len, top, 0.62f, 0.78f, 0x1130 + (int)(at * 100));
        }
        Three(0f, 0.34f, 50f, 57f, 62f); Three(0.45f, 0.16f, 50f, 57f, 62f); Three(0.67f, 0.16f, 50f, 60f, 64f);
        Three(0.90f, 0.72f, 53f, 60f, 69f); Three(1.78f, 1.05f, 50f, 62f, 74f);
        AddCymbal(b, 1.78f, 0.30f, 0x1140);
        AddHej(b, 2.32f, 1.5f, 14, 0x1150);
        return Finished(b);
    }
    // Two strings, quick and sly, over an open D; then both hammers.
    static float[] SynthIsa()
    {
        var b = Tune(2.6f);
        float[] tune = { 74, 75, 78, 79, 78, 75, 74, 78, 81, 79, 78, 75, 74 };
        const float beat = 0.112f;
        for (int i = 0; i < tune.Length; i++)
        {
            float at = i * beat + (i % 2) * 0.010f;
            AddPluck(b, at, tune[i], i % 4 == 0 ? 0.85f : 0.62f, i == tune.Length - 1 ? 1.1f : 0.42f, 0x1200 + i);
            if (i % 2 == 0) AddPluck(b, at, 62f, 0.42f, 0.5f, 0x1220 + i);
            if (i % 4 == 0) AddTupan(b, at, 0.20f, 0x1240 + i);
        }
        for (int i = 0; i < 2; i++)
        {
            float at = 1.56f + 0.17f * i;
            AddNoiseLayer(b, S(at), 0.04f, 4600f, 3400f, 1.4f, 0, 0.30f, 0.0004f, 0.006f, 0x1260 + i);
            AddDecayTone(b, S(at), 0.09f, 2350f, 2280f, 0.02f, 0.16f, 0.0004f, 0.014f);
            AddNoiseLayer(b, S(at + 0.055f), 0.05f, 3300f, 2100f, 1.2f, 0, 0.36f, 0.0004f, 0.008f, 0x1270 + i);
            AddDecayTone(b, S(at + 0.055f), 0.10f, 1430f, 1390f, 0.02f, 0.20f, 0.0004f, 0.018f);
        }
        return Finished(b, 0.22f, 0.7f);
    }
    // Slow heavy drums and low brass, a roll that grows, and the men shout twice.
    static float[] SynthAdem()
    {
        var b = Tune(3.9f);
        for (int i = 0; i < 4; i++) AddTupan(b, i * 0.5f, i % 2 == 0 ? 1.1f : 0.8f, 0x1300 + i);
        foreach (float low in new[] { 38f, 45f, 50f }) { AddBrass(b, 0f, 0.86f, low, 0.62f, 0.86f, 0x1310 + (int)low); AddBrass(b, 1.0f, 0.78f, low + 1f, 0.62f, 0.90f, 0x1330 + (int)low); }
        AddRoll(b, 1.15f, 2.0f, 0.62f, 0x1350);
        foreach (float low in new[] { 38f, 50f, 57f, 62f }) AddBrass(b, 2.02f, 1.15f, low, 0.60f, 0.92f, 0x1370 + (int)low);
        AddTupan(b, 2.02f, 1.3f, 0x1390); AddCymbal(b, 2.02f, 0.34f, 0x1391);
        AddHej(b, 2.10f, 1.6f, 16, 0x1392); AddTupan(b, 2.62f, 1f, 0x1393); AddHej(b, 2.64f, 1.7f, 16, 0x1394);
        return Finished(b);
    }
    // The hound of the Sharr mountains, far-reaching: up, long, and down again, and another one behind it.
    static float[] SynthHowl()
    {
        var b = Tune(3.3f);
        void One(float at, float len, float hz, float amp, int seed)
        {
            var rng = new Rng(seed); var throat = new Svf(); var nose = new Svf();
            float turn = 0f; int s0 = S(at), total = S(len);
            for (int i = 0; i < total && s0 + i < b.Length; i++)
            {
                float t = i / (float)SR, u = t / len;
                float f = hz * (0.52f + 0.48f * Smooth01(u / 0.20f) - 0.30f * Smooth01((u - 0.70f) / 0.30f)) * (1f + 0.010f * Mathf.Sin(t * 33f) * Smooth01((u - 0.25f) / 0.3f));
                turn += f / SR; turn -= (int)turn;
                float loud = Smooth01(u / 0.10f) * (1f - Smooth01((u - 0.62f) / 0.38f)), s = 0f, weight = 1f;
                for (int k = 1; k <= 6; k++) { float p = turn * k; p -= (int)p; s += Wave(p) * weight; weight *= 0.40f + 0.18f * loud; }
                s += rng.Bi() * 0.10f;
                b[s0 + i] += (s * 0.45f + throat.Band(s, 760f, 2.2f) * 0.55f + nose.Band(s, 1500f, 3f) * 0.30f) * loud * amp;
            }
        }
        AddNoiseLayer(b, 0, 0.28f, 700f, 360f, 0.9f, 0, 0.35f, 0.03f, 0.08f, 0x1401);
        One(0.04f, 2.05f, 560f, 0.72f, 0x1402); One(0.85f, 1.75f, 470f, 0.30f, 0x1403);
        return Finished(b, 0.60f, 1.7f);
    }
    // Hooves come nearer, and a trumpet over them.
    static float[] SynthRide()
    {
        var b = Tune(2.9f);
        for (int beat = 0; beat < 7; beat++)
            for (int foot = 0; foot < 3; foot++)
            {
                float at = beat * 0.33f + foot * 0.088f, near = 0.35f + 0.65f * beat / 6f;
                AddDecayTone(b, S(at), 0.09f, 330f, 215f, 0.014f, 0.60f * near, 0.0010f, 0.024f);
                AddDecayTone(b, S(at), 0.05f, 830f, 690f, 0.010f, 0.34f * near, 0.0006f, 0.012f);
                AddNoiseLayer(b, S(at), 0.07f, 1900f, 900f, 0.9f, 0, 0.44f * near, 0.0010f, 0.016f, 0x1500 + beat * 3 + foot);
            }
        float[] note = { 69, 74, 78, 74, 78, 81 }, when = { 0.10f, 0.30f, 0.50f, 0.82f, 1.00f, 1.20f }, len = { 0.13f, 0.13f, 0.26f, 0.12f, 0.12f, 0.95f };
        for (int i = 0; i < note.Length; i++) AddBrass(b, when[i], len[i], note[i], 0.95f, 0.70f, 0x1540 + i);
        return Finished(b, 0.28f, 0.8f);
    }
    // A short, dry call on the snare, and one stroke together.
    static float[] SynthSquad()
    {
        var b = Tune(1.9f);
        float[] when = { 0f, 0.13f, 0.195f, 0.26f, 0.39f, 0.52f, 0.585f, 0.65f, 0.78f };
        for (int i = 0; i < when.Length; i++) AddSnare(b, when[i], i % 4 == 0 ? 1f : 0.62f, 0x1600 + 3 * i);
        AddSnare(b, 0.98f, 1.2f, 0x1640); AddTupan(b, 0.98f, 1.0f, 0x1641);
        AddBrass(b, 0.98f, 0.42f, 50f, 0.60f, 0.92f, 0x1642); AddBrass(b, 0.98f, 0.42f, 57f, 0.60f, 0.92f, 0x1643); AddBrass(b, 0.98f, 0.42f, 62f, 0.60f, 0.92f, 0x1644);
        return Finished(b, 0.20f, 0.6f);
    }

    // ---- The shows of the gifts, see GiftShow.cs -------------------------------------------------------------
    // Petals: two strings and a small bell.
    static float[] SynthGiftPetals(int variant)
    {
        var b = Tune(0.95f);
        AddPluck(b, 0f, variant == 0 ? 74f : 78f, 0.7f, 0.6f, 0x1700 + variant); AddPluck(b, 0.085f, 81f, 0.8f, 0.8f, 0x1710 + variant);
        AddChime(b, 0.085f, 93f, 0.34f, 0.14f);
        return Finished(b, 0.18f, 0.6f);
    }
    // Stars: four steps up, glass over the strings.
    static float[] SynthGiftStars(int variant)
    {
        var b = Tune(1.7f);
        float[] up = variant == 0 ? new[] { 74f, 78f, 81f, 86f } : new[] { 74f, 79f, 83f, 86f };
        for (int i = 0; i < 4; i++) { AddPluck(b, i * 0.095f, up[i], 0.75f, i == 3 ? 1.1f : 0.5f, 0x1720 + 5 * variant + i); AddChime(b, i * 0.095f, up[i] + 12f, 0.42f, i == 3 ? 0.36f : 0.12f); }
        AddTupan(b, 0.285f, 0.22f, 0x1738 + variant);
        return Finished(b, 0.24f, 0.8f);
    }
    // A run up, a chord of all the horns, and the whole wall shouts.
    static float[] SynthGiftGold()
    {
        var b = Tune(3.1f);
        float[] up = { 62, 66, 69, 74, 78, 81, 86 };
        for (int i = 0; i < up.Length; i++) { AddPluck(b, i * 0.070f, up[i], 0.62f, 0.5f, 0x1750 + i); AddChime(b, i * 0.070f, up[i] + 12f, 0.34f, 0.12f); }
        AddRoll(b, 0f, 0.48f, 0.42f, 0x1760);
        foreach (float n in new[] { 50f, 57f, 62f, 66f, 69f, 74f }) AddBrass(b, 0.52f, 1.20f, n, 0.42f, 0.78f, 0x1780 + (int)n);
        AddTupan(b, 0.52f, 1.1f, 0x17A0); AddCymbal(b, 0.52f, 0.36f, 0x17A1); AddChime(b, 0.52f, 98f, 0.5f, 0.6f);
        AddHej(b, 0.74f, 1.5f, 18, 0x17A2);
        return Finished(b);
    }
    // Bells: the towers answer each other, high and low.
    static float[] SynthGiftBells()
    {
        var b = Tune(2.6f);
        float[] note = { 74f, 69f, 78f, 74f };
        for (int i = 0; i < 4; i++)
        {
            float at = 0.52f * i;
            AddChime(b, at, note[i], 0.95f, 0.42f); AddChime(b, at, note[i] - 12f, 0.55f, 0.55f);
            AddNoiseLayer(b, S(at), 0.05f, 3800f, 2400f, 1.2f, 0, 0.30f, 0.0005f, 0.010f, 0x1900 + i);
        }
        return Finished(b, 0.42f, 1.3f);
    }
    // Drums: the big tupan and its thin stick, nothing else. The beats are drumBeats in GiftShow.cs.
    static float[] SynthGiftDrums()
    {
        var b = Tune(2.2f);
        float[] big = { 0f, 0.42f, 0.63f, 0.84f, 1.26f, 1.68f }, stick = { 0.21f, 0.315f, 0.525f, 1.05f, 1.155f, 1.47f, 1.575f };
        for (int i = 0; i < big.Length; i++) AddTupan(b, big[i], i == 5 ? 1.3f : i % 2 == 0 ? 1.0f : 0.8f, 0x1920 + i);
        for (int i = 0; i < stick.Length; i++) AddNoiseLayer(b, S(stick[i]), 0.05f, 3100f, 2300f, 1.6f, 0, 0.42f, 0.0005f, 0.012f, 0x1930 + i);
        AddHej(b, 1.70f, 0.9f, 10, 0x1940);
        return Finished(b, 0.22f, 0.7f);
    }
    // Hearts: a shepherd's flute, soft, over two low strings.
    static float[] SynthGiftHearts()
    {
        var b = Tune(2.5f);
        var rng = new Rng(0x1950);
        float[] note = { 81f, 78f, 79f, 74f }, when = { 0f, 0.34f, 0.62f, 0.92f }, len = { 0.32f, 0.26f, 0.28f, 0.95f };
        for (int i = 0; i < 4; i++) AddFlute(b, S(when[i]), len[i], note[i], 0.80f, 0.16f, i == 0 ? 1.2f : 0.4f, ref rng);
        AddPluck(b, 0f, 62f, 0.34f, 1.0f, 0x1951); AddPluck(b, 0.92f, 57f, 0.34f, 1.2f, 0x1952);
        return Finished(b, 0.40f, 1.3f);
    }
    // Fires: six times the breath of a flame, each higher than the last, over a horn that swells.
    static float[] SynthGiftFires()
    {
        var b = Tune(3.0f);
        for (int i = 0; i < 6; i++)
        {
            float at = 0.32f * i;
            AddNoiseLayer(b, S(at), 0.60f, 520f + 170f * i, 1500f + 260f * i, 0.8f, 0, 0.62f, 0.060f, 0.150f, 0x1960 + i);
            for (int k = 0; k < 5; k++) AddNoiseLayer(b, S(at + 0.10f + 0.07f * k), 0.03f, 3300f, 2500f, 2.0f, 0, 0.22f, 0.0004f, 0.005f, 0x1970 + 7 * i + k);
        }
        AddBrass(b, 0.10f, 1.20f, 50f, 0.40f, 0.50f, 0x19A0); AddBrass(b, 0.75f, 0.90f, 57f, 0.40f, 0.60f, 0x19A1);
        foreach (float n in new[] { 50f, 62f, 65f }) AddBrass(b, 1.60f, 0.95f, n, 0.46f, 0.78f, 0x19B0 + (int)n);
        AddTupan(b, 1.60f, 0.9f, 0x19C0);
        return Finished(b, 0.30f, 1.0f);
    }
    // The dance: seven eighths, short, short and long, as in the vallja; the men shout on the last.
    static float[] SynthGiftDance()
    {
        var b = Tune(3.5f);
        const float e = 0.125f;
        float[][] bar = { new[] { 74f, 78f, 79f, 78f, 81f, 79f, 78f }, new[] { 79f, 78f, 75f, 78f, 75f, 74f, 72f }, new[] { 74f, 78f, 79f, 81f, 84f, 82f, 81f } };
        for (int k = 0; k < 3; k++)
            for (int i = 0; i < 7; i++)
            {
                float at = (k * 7 + i) * e; bool strong = i == 0 || i == 2 || i == 4;
                AddPluck(b, at, bar[k][i], strong ? 0.85f : 0.60f, 0.34f, 0x1A00 + 7 * k + i);
                if (strong) { AddPluck(b, at, 62f, 0.40f, 0.4f, 0x1A20 + 7 * k + i); AddTupan(b, at, i == 4 ? 0.55f : 0.38f, 0x1A40 + 7 * k + i); }
                else AddNoiseLayer(b, S(at), 0.04f, 5200f, 4300f, 1.4f, 0, 0.20f, 0.0005f, 0.012f, 0x1A60 + 7 * k + i);
            }
        AddPluck(b, 21 * e, 74f, 0.9f, 0.9f, 0x1A80); AddTupan(b, 21 * e, 0.8f, 0x1A81); AddHej(b, 21 * e, 1.3f, 14, 0x1A82);
        return Finished(b, 0.22f, 0.7f);
    }
    // Four cannon from four towers; the hills answer. The shots are shotAt in GiftShow.cs.
    static float[] SynthGiftCannon()
    {
        var b = Tune(3.6f);
        float[] when = { 0.30f, 0.95f, 1.60f, 2.05f };
        AddRoll(b, 0f, 0.28f, 0.30f, 0x1B00);
        for (int i = 0; i < 4; i++)
        {
            int s = S(when[i]);
            AddDecayTone(b, s, 0.90f, 170f - 9f * i, 52f, 0.060f, 0.95f, 0.0012f, 0.240f);
            AddDecayTone(b, s, 0.30f, 480f, 210f, 0.030f, 0.50f, 0.0008f, 0.060f);
            AddNoiseLayer(b, s, 0.70f, 2400f, 420f, 0.6f, 0, 1.0f, 0.0008f, 0.095f, 0x1B20 + i);
            AddNoiseLayer(b, S(when[i] + 0.36f), 0.80f, 700f, 380f, 0.7f, 0, 0.22f, 0.050f, 0.220f, 0x1B30 + i);
        }
        return Finished(b, 0.34f, 1.5f);
    }
    // Fireworks: whistles go up, burst and crackle, and the trumpets call under them.
    static float[] SynthGiftRockets()
    {
        var b = Tune(4.4f);
        for (int k = 0; k < 5; k++)
        {
            float at = 0.05f + 0.40f * k + (k > 2 ? 0.4f : 0f), low = 900f + 130f * (k * 2 % 5);
            float turn = 0f; int s0 = S(at), n = S(0.72f);
            for (int i = 0; i < n && s0 + i < b.Length; i++)
            {
                float u = i / (float)n; turn += (low + 1500f * u * u + 28f * Mathf.Sin(u * 95f)) / SR; turn -= (int)turn;
                b[s0 + i] += Wave(turn) * 0.20f * Smooth01(u / 0.1f) * (1f - Smooth01((u - 0.85f) / 0.15f));
            }
            float bang = at + 0.75f;
            AddDecayTone(b, S(bang), 0.40f, 300f, 120f, 0.030f, 0.55f, 0.0010f, 0.080f);
            AddNoiseLayer(b, S(bang), 0.35f, 2100f, 700f, 0.6f, 0, 0.62f, 0.0008f, 0.055f, 0x1C00 + k);
            for (int j = 0; j < 12; j++) AddNoiseLayer(b, S(bang + 0.12f + 0.055f * j + 0.02f * (j * 7 % 3)), 0.02f, 5600f, 4300f, 2.0f, 0, 0.26f * (1f - j / 14f), 0.0003f, 0.004f, 0x1C20 + 13 * k + j);
        }
        float[] note = { 74f, 74f, 78f, 81f }, when = { 0.80f, 1.10f, 1.25f, 1.60f }, len = { 0.20f, 0.10f, 0.26f, 1.10f };
        for (int i = 0; i < 4; i++) { AddBrass(b, when[i], len[i], note[i], 0.50f, 0.80f, 0x1CA0 + i); AddBrass(b, when[i], len[i], note[i] - 12f, 0.40f, 0.70f, 0x1CB0 + i); }
        return Finished(b, 0.30f, 1.1f);
    }
    // The eagle: its cry twice from high up, then a wide, slow chord as the wings open.
    static float[] SynthGiftEagle()
    {
        var b = Tune(4.3f);
        void Cry(float at, float len, float amp, int seed)
        {
            var rng = new Rng(seed); var throat = new Svf(); float turn = 0f; int s0 = S(at), n = S(len);
            for (int i = 0; i < n && s0 + i < b.Length; i++)
            {
                float u = i / (float)n, t = i / (float)SR;
                float f = 1500f + 1250f * Smooth01(u / 0.12f) - 950f * Smooth01((u - 0.15f) / 0.85f) + 45f * Mathf.Sin(t * 190f);
                turn += f / SR; turn -= (int)turn; float two = turn * 2f; two -= (int)two;
                float loud = Smooth01(u / 0.06f) * (1f - Smooth01((u - 0.45f) / 0.55f));
                b[s0 + i] += (Wave(turn) * 0.62f + Wave(two) * 0.24f + throat.Band(rng.Bi(), f, 3f) * 0.42f) * loud * amp;
            }
        }
        Cry(0f, 0.75f, 0.70f, 0x1D00); Cry(0.55f, 0.95f, 0.85f, 0x1D01);
        for (int i = 0; i < 4; i++) AddNoiseLayer(b, S(0.9f + 0.62f * i), 0.45f, 420f, 780f, 0.7f, 0, 0.40f, 0.110f, 0.120f, 0x1D10 + i); // the beat of the wings
        AddTupan(b, 1.10f, 1.1f, 0x1D20);
        foreach (float n in new[] { 38f, 50f, 57f, 62f }) AddBrass(b, 1.10f, 1.05f, n, 0.48f, 0.66f, 0x1D30 + (int)n);
        foreach (float n in new[] { 46f, 58f, 65f, 70f }) AddBrass(b, 2.20f, 0.55f, n, 0.46f, 0.74f, 0x1D80 + (int)n);
        foreach (float n in new[] { 38f, 50f, 62f, 69f, 74f }) AddBrass(b, 2.80f, 1.10f, n, 0.46f, 0.84f, 0x1DD0 + (int)n);
        AddTupan(b, 2.20f, 0.8f, 0x1E30); AddTupan(b, 2.80f, 1.2f, 0x1E31); AddCymbal(b, 2.80f, 0.30f, 0x1E32);
        return Finished(b, 0.40f, 1.4f);
    }
    // The storm: wind, five strokes of thunder with a crack before each, and deep brass that climbs by half steps.
    static float[] SynthGiftStorm()
    {
        var b = Tune(4.6f);
        AddNoiseLayer(b, 0, 4.2f, 480f, 900f, 1.6f, 0, 0.20f, 0.60f, 2.4f, 0x1F00);
        for (int k = 0; k < 5; k++)
        {
            float at = 0.45f + 0.72f * k, amp = k == 4 ? 1.15f : 0.85f;
            for (int j = 0; j < 4; j++) AddNoiseLayer(b, S(at + 0.016f * j), 0.09f, 3700f - 500f * j, 2100f, 0.8f, 0, 0.62f * amp, 0.0004f, 0.014f, 0x1F10 + 5 * k + j);
            AddDecayTone(b, S(at + 0.05f), 0.8f, 130f, 48f, 0.10f, 0.70f * amp, 0.004f, 0.260f);
            for (int j = 0; j < 4; j++) AddNoiseLayer(b, S(at + 0.09f + 0.11f * j), 0.40f, 620f - 90f * j, 300f, 0.7f, 0, 0.44f * amp / (1 + 0.5f * j), 0.018f, 0.120f, 0x1F40 + 5 * k + j);
            foreach (float n in new[] { 38f, 50f, 57f }) AddBrass(b, at, k == 4 ? 0.95f : 0.46f, n + (k < 4 ? k : 0), 0.30f, 0.86f, 0x1F80 + 60 * k + (int)n);
        }
        return Finished(b, 0.36f, 1.5f);
    }
    // The best defender of the match: a roll, three chords that climb, bells on the last.
    static float[] SynthCrown()
    {
        var b = Tune(4.6f);
        AddRoll(b, 0f, 0.80f, 0.55f, 0x1800);
        float[][] chord = { new[] { 46f, 58f, 62f, 65f, 70f }, new[] { 48f, 60f, 64f, 67f, 72f }, new[] { 50f, 57f, 62f, 66f, 69f, 74f } };
        float[] when = { 0.84f, 1.36f, 1.88f }, len = { 0.44f, 0.44f, 1.70f };
        for (int c = 0; c < 3; c++)
        {
            foreach (float n in chord[c]) AddBrass(b, when[c], len[c], n, 0.44f, 0.74f, 0x1820 + 40 * c + (int)n);
            AddTupan(b, when[c], c == 2 ? 1.2f : 0.8f, 0x18C0 + c);
        }
        AddCymbal(b, 1.88f, 0.36f, 0x18D0);
        float[] bell = { 86, 90, 93, 98 };
        for (int i = 0; i < bell.Length; i++) AddChime(b, 1.98f + 0.13f * i, bell[i], 0.5f, 0.55f);
        AddHej(b, 2.30f, 1.3f, 18, 0x18E0);
        return Finished(b, 0.40f, 1.2f);
    }

    // ---- What a phone can play of the heavy blows -----------------------------------------------------------
    // A phone speaker has nothing below about 400 Hz, and a gate hit was all below. The knock of the wood,
    // the iron on it and the splinters are above.
    static void AddTimber(float[] b, float amp, float tune, int seed)
    {
        float[] hz = { 418f, 634f, 905f, 1290f, 1840f }, part = { 0.80f, 0.62f, 0.44f, 0.27f, 0.16f }, ring = { 0.075f, 0.058f, 0.040f, 0.026f, 0.016f };
        for (int k = 0; k < hz.Length; k++) AddDecayTone(b, 0, ring[k] * 6f, hz[k] * tune * 1.06f, hz[k] * tune, 0.010f, part[k] * amp, 0.0007f, ring[k]);
        AddNoiseLayer(b, 0, 0.12f, 2600f, 1100f, 0.7f, 0, 0.95f * amp, 0.0007f, 0.020f, seed);
        var rng = new Rng(seed + 1);
        for (int j = 0; j < 5; j++) AddNoiseLayer(b, S(0.045f + 0.20f * rng.Next()), 0.05f, 1500f + 1900f * rng.Next(), 1200f, 1.8f, 0, (0.16f + 0.16f * rng.Next()) * amp, 0.0006f, 0.009f, seed + 2 + j);
    }
}
