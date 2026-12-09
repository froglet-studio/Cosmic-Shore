using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>A reward card's rarity (Frogma Rev 173, Docs/MENU_REDESIGN_B.md section 264.1). Explicit values: serialized.</summary>
    public enum RewardTier
    {
        Common = 0,
        Rare = 1,
        Epic = 2,
        Legendary = 3,
    }

    /// <summary>One moment of a card's reveal: where the card is, how far each face has turned, and what the light is
    /// doing. Every field is a plain number <see cref="RewardCardView"/> applies as it is.</summary>
    public struct RevealPose
    {
        /// <summary>Board units the card is raised (the board's translateY, up positive).</summary>
        public float Lift;
        /// <summary>The card's scale (1 at rest).</summary>
        public float Scale;
        /// <summary>The shake: board units across, and degrees of turn about the card's centre.</summary>
        public float ShakeX, ShakeAngle;
        /// <summary>The back's turn away, 0 (facing) to 1 (edge on); the face's turn in, 0 (edge on) to 1 (facing).</summary>
        public float BackTurn, FrontTurn;
        /// <summary>The back's edge lighting before an Epic turn, 0-1.</summary>
        public float Charge;
        /// <summary>The sheen across the face, 0-1 of its sweep; below 0 when there is none.</summary>
        public float Sheen;
        /// <summary>The two rings thrown outward, 0-1 of their growth each; below 0 when not showing.</summary>
        public float Burst1, Burst2;
        /// <summary>How much of the edge is traced in light (0-1), and that trace's opacity.</summary>
        public float Trace, TraceAlpha;
        /// <summary>The Legendary rays: opacity, turn in degrees, scale.</summary>
        public float Rays, RaysTurn, RaysScale;
        /// <summary>The crest's pips lit so far (0-4, fractional while one lights).</summary>
        public float Pips;
    }

    /// <summary>
    /// The four reveals of Frogma Rev 173 (approved by Shombith, 2026-12-08), one per rarity, as pure functions of time
    /// so the edit-mode tests hold them (<c>RewardRevealTests</c>). Every number is the board's: its keyframes, delays
    /// and cubic-bezier easings (r173_reward_cards.py).
    /// <list type="bullet">
    /// <item><b>Common, Flip</b>: the back turns away, the face turns in.</item>
    /// <item><b>Rare, Lift and sheen</b>: the card lifts, turns, and one sheen crosses the face.</item>
    /// <item><b>Epic, Charge and burst</b>: it shakes as its edge charges, turns fast, a ring bursts and the edge is
    /// traced in light.</item>
    /// <item><b>Legendary, Rise and crown</b>: the others dim (<see cref="DimOthers"/>), it rises as rays turn in, turns
    /// slowly, two rings burst and the crest lights pip by pip.</item>
    /// </list>
    /// </summary>
    public static class RewardReveal
    {
        /// <summary>The board's card: 300 wide, 420 tall at Common and 30 taller each rarity up.</summary>
        public const float CardWidth = 300f;

        public static float CardHeight(RewardTier tier) => 420f + 30f * (int)tier;

        /// <summary>How long a rarity's reveal runs, in seconds; at and past it the pose is the card at rest, face up.</summary>
        public static float Duration(RewardTier tier) => tier switch
        {
            RewardTier.Common => 0.56f,
            RewardTier.Rare => 1.75f,
            RewardTier.Epic => 3.2f,
            _ => 4.15f,
        };

        /// <summary>How long the other cards stay dimmed after a Legendary starts turning (the board's dimPulse).</summary>
        public const float DimSeconds = 3.3f;

        /// <summary>The other cards' opacity <paramref name="t"/> seconds into a Legendary's reveal (1 when it is not
        /// running).</summary>
        public static float DimOthers(float t)
        {
            if (t < 0f || t >= DimSeconds) return 1f;
            float k = t / DimSeconds;
            if (k < 0.14f) return Mathf.Lerp(1f, 0.28f, k / 0.14f);
            if (k < 0.8f) return 0.28f;
            return Mathf.Lerp(0.28f, 1f, (k - 0.8f) / 0.2f);
        }

        /// <summary>The card at rest, face up.</summary>
        public static RevealPose Rest => new()
        {
            Scale = 1f, BackTurn = 1f, FrontTurn = 1f, Sheen = -1f, Burst1 = -1f, Burst2 = -1f, Pips = 4f, RaysScale = 1f,
        };

        /// <summary>The card face down, before its reveal.</summary>
        public static RevealPose FaceDown => new()
        {
            Scale = 1f, Sheen = -1f, Burst1 = -1f, Burst2 = -1f, RaysScale = 1f,
        };

        /// <summary>The pose of a card of <paramref name="tier"/> <paramref name="t"/> seconds into its reveal.</summary>
        public static RevealPose Sample(RewardTier tier, float t)
        {
            if (t < 0f) return FaceDown;
            if (t >= Duration(tier)) return Rest;
            var p = FaceDown;
            switch (tier)
            {
                case RewardTier.Common:
                    Turn(ref p, t, 0f, 0.28f, 0.28f);
                    break;

                case RewardTier.Rare:
                    p.Lift = Lift(t / 1.1f, 26f);
                    Turn(ref p, t, 0.25f, 0.3f, 0.3f);
                    p.Sheen = Window(t, 0.95f, 0.8f);
                    break;

                case RewardTier.Epic:
                    Shake(ref p, t / 0.62f);
                    p.Charge = Mathf.Clamp01(t / 0.6f);
                    Turn(ref p, t, 0.62f, 0.2f, 0.2f);
                    p.Burst1 = Window(t, 1.0f, 1.1f);
                    TraceAt(ref p, t, 1.0f);
                    break;

                default:
                    Crown(ref p, t / 3.3f);
                    RaysIn(ref p, (t - 0.25f) / 3.1f);
                    Turn(ref p, t, 1.05f, 0.45f, 0.9f);
                    p.Burst1 = Window(t, 1.95f, 1.1f);
                    p.Burst2 = Window(t, 2.25f, 1.1f);
                    TraceAt(ref p, t, 1.95f);
                    p.Pips = 0f;
                    for (int k = 0; k < 4; k++)
                        p.Pips += Mathf.Clamp01((t - (2.05f + 0.15f * k)) / 0.35f);
                    break;
            }
            return p;
        }

        // The back turns away over `outFor` from `start` (easing in), then the face turns in over `inFor`.
        static void Turn(ref RevealPose p, float t, float start, float outFor, float inFor)
        {
            p.BackTurn = VoyageKit.Bezier(0.5f, 0f, 0.75f, 0f, Mathf.Clamp01((t - start) / outFor));
            p.FrontTurn = VoyageKit.Bezier(0.25f, 1f, 0.5f, 1f, Mathf.Clamp01((t - start - outFor) / inFor));
        }

        // Progress 0-1 through a window of `length` from `start`; -1 outside it.
        static float Window(float t, float start, float length) =>
            t < start || t > start + length ? -1f : (t - start) / length;

        // The board's lift: up to `height` by 30 %, held to 70 %, down by 100 %.
        static float Lift(float k, float height)
        {
            if (k <= 0f || k >= 1f) return 0f;
            if (k < 0.3f) return height * VoyageKit.Rise(k / 0.3f);
            if (k < 0.7f) return height;
            return height * (1f - VoyageKit.Rise((k - 0.7f) / 0.3f));
        }

        // The board's shake keyframes (12 % steps), linear between them.
        static readonly float[] ShakeXs = { 0f, -6f, 6f, -5f, 5f, -3f, 3f, -1f, 0f };
        static readonly float[] ShakeAs = { 0f, -0.8f, 0.8f, -0.6f, 0.6f, 0f, 0f, 0f, 0f };

        static void Shake(ref RevealPose p, float k)
        {
            if (k <= 0f || k >= 1f) return;
            float at = k / 0.12f;
            int i = Mathf.Min(Mathf.FloorToInt(at), ShakeXs.Length - 2);
            float f = Mathf.Clamp01(at - i);
            p.ShakeX = Mathf.Lerp(ShakeXs[i], ShakeXs[i + 1], f);
            p.ShakeAngle = Mathf.Lerp(ShakeAs[i], ShakeAs[i + 1], f);
        }

        // The board's crown: up 46 and to 1.12 by 22 %, held to 82 %, back by 100 %.
        static void Crown(ref RevealPose p, float k)
        {
            float a = k <= 0f || k >= 1f ? 0f
                : k < 0.22f ? VoyageKit.Rise(k / 0.22f)
                : k < 0.82f ? 1f
                : 1f - VoyageKit.Rise((k - 0.82f) / 0.18f);
            p.Lift = 46f * a;
            p.Scale = 1f + 0.12f * a;
        }

        // The rays turn in from -40 degrees and half size, brightest at 35 %, gone by the end.
        static void RaysIn(ref RevealPose p, float k)
        {
            if (k <= 0f || k >= 1f) return;
            float e = VoyageKit.Rise(k);
            p.RaysTurn = Mathf.Lerp(-40f, 0f, e);
            p.RaysScale = Mathf.Lerp(0.5f, 1f, e);
            p.Rays = k < 0.35f ? k / 0.35f : k < 0.7f ? Mathf.Lerp(1f, 0.8f, (k - 0.35f) / 0.35f) : Mathf.Lerp(0.8f, 0f, (k - 0.7f) / 0.3f);
        }

        // The edge traced over 1.1 s from `start`; the trace holds, then fades over the last 30 % of 2.2 s.
        static void TraceAt(ref RevealPose p, float t, float start)
        {
            if (t < start) return;
            p.Trace = VoyageKit.Bezier(0.65f, 0f, 0.35f, 1f, Mathf.Clamp01((t - start) / 1.1f));
            float k = (t - start) / 2.2f;
            p.TraceAlpha = k < 0.7f ? 1f : Mathf.Clamp01(1f - (k - 0.7f) / 0.3f);
        }
    }
}
