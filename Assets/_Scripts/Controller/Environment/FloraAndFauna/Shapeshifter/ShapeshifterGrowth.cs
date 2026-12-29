using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The arithmetic of a merged colony growing into its size by eating (ShapeshifterColony.Growth.cs), pure C# with no
    /// Unity types so Tools/Build/shapeshifter_harness can hold it (bar B26). A body's volume goes as its size cubed, so
    /// the size its mass pays for is the cube root of the share it has paid; the size it shows eases there.
    /// </summary>
    public static class ShapeshifterGrowth
    {
        /// <summary>The smallest size a growing colony shows.</summary>
        public const float MinSize = 0.05f;

        /// <summary>The share of its own size its mass has paid for: 1 once it has (brought &lt; 0) or before it is weighed.</summary>
        public static float PaidShare(float brought, float eaten, float full) =>
            brought < 0f || full <= 0f ? 1f : Clamp01((brought + eaten) / full);

        /// <summary>The size a paid share buys: the cube root of it, never below <see cref="MinSize"/>.</summary>
        public static float SizeFor(float paid) => Math.Max(MinSize, (float)Math.Pow(paid, 1.0 / 3.0));

        /// <summary>How far the shown size may move a second: the whole grow distance over growSeconds (at least 0.02 of it).</summary>
        public static float Rate(float growFrom, float growSeconds) => Math.Max(0.02f, Math.Abs(1f - growFrom)) / growSeconds;

        /// <summary>One frame of easing the shown size towards its target (Mathf.MoveTowards, line for line).</summary>
        public static float Step(float shown, float to, float growFrom, float growSeconds, float dt)
        {
            float maxDelta = Rate(growFrom, growSeconds) * dt;
            float d = to - shown;
            return Math.Abs(d) <= maxDelta ? to : shown + Math.Sign(d) * maxDelta;
        }

        static float Clamp01(float v) => v < 0f ? 0f : v > 1f ? 1f : v;
    }
}
