using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The arithmetic of a creature's MOTION, shared by every driver that moves a body and by the lab that draws it
    /// (<c>Tools/Build/fauna_kit/motion/gait.py</c> is this file line for line; <c>motion/golden.json</c> holds both to
    /// the same numbers). Pure, static and allocation-free: nothing here touches a transform.
    ///
    /// <para>Garrett, 2026-12-13: "all the fauna need some serious animation work aiming for fluid motions, variance in
    /// their behaviors, performant optimization". The rules this file serves (<c>.claude/skills/fauna-motion</c>):</para>
    /// <list type="bullet">
    /// <item><b>The stroke drives the body.</b> A creature that swims by strokes surges on the power stroke and coasts
    /// on the recovery, from the same clock and phase the shader draws the stroke with (<see cref="StrokeThrust"/>),
    /// and its speed over a whole stroke is its own speed: the ecology's numbers are unchanged.</item>
    /// <item><b>Nothing snaps.</b> A beat that changes keeps its phase (<see cref="Retime"/>); every level eases on a
    /// spring (<see cref="Spring"/>).</item>
    /// <item><b>Nothing loops visibly.</b> Layers of a motion run at golden-ratio frequencies
    /// (<see cref="Hierarchical"/>), so their sum never repeats.</item>
    /// <item><b>An action reads in three beats:</b> a wind-up against it, the strike past its mark, and a recoil that
    /// settles (<see cref="AttackReach"/>); a surge tucks in fast and lets go slow (<see cref="BoostTuck"/>).</item>
    /// </list>
    /// </summary>
    public static class FaunaGait
    {
        public const float TwoPi = Mathf.PI * 2f;

        /// <summary>The golden ratio: the step between the frequencies of a hierarchy's layers.</summary>
        public const float Phi = 1.6180340f;

        // ── the stroke ───────────────────────────────────────────────────

        /// <summary>
        /// The speed multiplier at stroke phase <paramref name="phase"/> (radians) for a swimmer whose power stroke peaks
        /// at <paramref name="thrustPhase"/>: <paramref name="glide"/> through the recovery, rising on the power stroke as
        /// max(0, cos(phase - thrustPhase))^<paramref name="sharpness"/>, scaled so the mean over one stroke is exactly 1.
        /// <paramref name="sharpness"/> is a whole number from 1 to 4 (a jet: 2; a hard snap: 4).
        /// </summary>
        public static float StrokeThrust(float phase, float thrustPhase, float glide, int sharpness)
        {
            glide = Mathf.Clamp01(glide);
            float c = Mathf.Cos(phase - thrustPhase);
            if (c <= 0f) return glide;
            float g = c;
            int p = Mathf.Clamp(sharpness, 1, 4);
            for (int i = 1; i < p; i++) g *= c;
            return glide + (1f - glide) * g / LobeMean(p);
        }

        /// <summary>The mean of max(0, cos x)^p over a whole cycle, for p = 1..4.</summary>
        public static float LobeMean(int p)
        {
            switch (Mathf.Clamp(p, 1, 4))
            {
                case 1: return 1f / Mathf.PI;              // 0.31831
                case 2: return 0.25f;
                case 3: return 2f / (3f * Mathf.PI);       // 0.21221
                default: return 3f / 16f;                  // 0.1875
            }
        }

        /// <summary>
        /// The phase at which a radial stroke closes fastest, for a body whose mean radial reach rides
        /// <paramref name="sinPart"/> sin(t) + <paramref name="cosPart"/> cos(t): the power stroke of a jet or an
        /// umbrella. Its rate of change A cos t - B sin t is most negative at t = pi - atan2(B, A).
        /// </summary>
        public static float ClosingPhase(float sinPart, float cosPart) =>
            Mathf.Repeat(Mathf.PI - Mathf.Atan2(cosPart, sinPart), TwoPi);

        // ── the beat ─────────────────────────────────────────────────────

        /// <summary>
        /// The phase offset that keeps a wave continuous when its rate changes. A wave drawn as
        /// clock * rate + offset jumps if the rate changes alone; changing it at <paramref name="clock"/> from
        /// <paramref name="oldRate"/> to <paramref name="newRate"/> with this offset leaves the wave where it was.
        /// Returned in [0, 2 pi).
        /// </summary>
        public static float Retime(float clock, float oldRate, float newRate, float offset) =>
            Mathf.Repeat(offset + clock * (oldRate - newRate), TwoPi);

        /// <summary>An angle wrapped to (-pi, pi].</summary>
        public static float Wrap(float radians)
        {
            float r = Mathf.Repeat(radians + Mathf.PI, TwoPi) - Mathf.PI;
            return r <= -Mathf.PI ? r + TwoPi : r;
        }

        /// <summary>
        /// A sum of <paramref name="levels"/> sines at golden-ratio frequencies (1, phi, phi^2, ...), each layer
        /// <paramref name="falloff"/> as strong as the one before, at phases set by <paramref name="seed"/>; normalised so
        /// its peak can never pass 1. The big slow motion carries the small quick ones, and the sum never repeats.
        /// </summary>
        public static float Hierarchical(float t, int levels, float falloff, float seed)
        {
            float sum = 0f, norm = 0f, f = 1f, a = 1f;
            for (int k = 0; k < levels; k++)
            {
                sum += a * Mathf.Sin(t * f + seed * (k + 1) * 2.3999632f);   // the golden angle spreads the phases
                norm += a;
                f *= Phi;
                a *= falloff;
            }
            return norm > 0f ? sum / norm : 0f;
        }

        // ── easing ───────────────────────────────────────────────────────

        /// <summary>
        /// One step of a damped spring toward <paramref name="target"/>: <paramref name="hz"/> its natural frequency,
        /// <paramref name="damping"/> 1 for no overshoot and below 1 to swing past once and settle. Stable for any frame
        /// length (sub-stepped at 1/60 s).
        /// </summary>
        public static void Spring(ref float x, ref float v, float target, float hz, float damping, float dt)
        {
            float w = Mathf.Max(0.01f, hz) * TwoPi;
            while (dt > 0f)
            {
                float h = Mathf.Min(dt, 1f / 60f);
                v += (w * w * (target - x) - 2f * damping * w * v) * h;
                x += v * h;
                dt -= h;
            }
        }

        /// <summary>A share eased toward <paramref name="target"/> at <paramref name="rate"/> per second, frame-rate free.</summary>
        public static float Ease(float x, float target, float rate, float dt) =>
            Mathf.Lerp(x, target, 1f - Mathf.Exp(-Mathf.Max(0f, rate) * dt));

        // ── one creature's own numbers ───────────────────────────────────

        /// <summary>A number in [0, 1) that is always the same for one <paramref name="seed"/> and <paramref name="n"/>
        /// (a 32-bit integer hash: no allocation, the same on every peer and in the lab).</summary>
        public static float Hash01(uint seed, uint n)
        {
            uint h = seed * 0x9E3779B1u ^ (n + 0x7F4A7C15u) * 0x85EBCA77u;
            h ^= h >> 15;
            h *= 0x2C1B3C6Du;
            h ^= h >> 12;
            h *= 0x297A2D39u;
            h ^= h >> 15;
            return (h & 0x00FFFFFFu) / 16777216f;
        }

        /// <summary>A number in [<paramref name="min"/>, <paramref name="max"/>) for one seed and draw.</summary>
        public static float HashRange(uint seed, uint n, float min, float max) => min + (max - min) * Hash01(seed, n);

        // ── the attack and the surge ─────────────────────────────────────

        /// <summary>The share of an attack spent winding up against it.</summary>
        public const float WindUpShare = 0.15f;

        /// <summary>
        /// How far an attack reaches at share <paramref name="t"/> of it: a wind-up back to -<paramref name="windUp"/>
        /// by <see cref="WindUpShare"/>, the strike out to 1 at <paramref name="strikeAt"/> (fast, ease-in), then a recoil
        /// that swings past rest by <paramref name="overshoot"/> and settles to exactly 0 at t = 1.
        /// </summary>
        public static float AttackReach(float t, float strikeAt, float windUp, float overshoot)
        {
            t = Mathf.Clamp01(t);
            float wind = Mathf.Min(WindUpShare, strikeAt * 0.6f);
            if (t < wind)
                return -windUp * Mathf.SmoothStep(0f, 1f, t / wind);
            if (t < strikeAt)
            {
                // the strike accelerates into its mark (ease-in): it lands at full speed
                float s = (t - wind) / (strikeAt - wind);
                return Mathf.Lerp(-windUp, 1f, s * s);
            }
            // the recoil: a damped cosine from 1 that swings past rest once and dies away to exactly 0 at t = 1. Its
            // swing past rest is scaled so its deepest point is -overshoot.
            float r = (t - strikeAt) / (1f - strikeAt);
            float tail = Mathf.Cos(r * Mathf.PI * 1.5f) * (1f - r) * (1f - r);
            return tail >= 0f ? tail : tail * (overshoot / RecoilDepth);
        }

        /// <summary>The deepest point of the unscaled recoil, cos(1.5 pi r)(1 - r)^2 at r = 0.514.</summary>
        const float RecoilDepth = 0.1776634f;

        /// <summary>
        /// How tucked a surge is (0..1) <paramref name="elapsed"/> seconds into one that lasts <paramref name="seconds"/>:
        /// in over <paramref name="tuckIn"/> seconds (a fast smoothstep), held, and let go over the last
        /// <paramref name="release"/> seconds (slow). 0 outside the surge.
        /// </summary>
        public static float BoostTuck(float elapsed, float seconds, float tuckIn, float release)
        {
            if (elapsed <= 0f || elapsed >= seconds) return 0f;
            float inShare = tuckIn > 0f ? Mathf.Clamp01(elapsed / tuckIn) : 1f;
            float outShare = release > 0f ? Mathf.Clamp01((seconds - elapsed) / release) : 1f;
            return Mathf.SmoothStep(0f, 1f, Mathf.Min(inShare, outShare));
        }
    }
}
