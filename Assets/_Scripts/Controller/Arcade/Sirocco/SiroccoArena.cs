using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Sirocco's own piece of arena, the FLUES (SIROCCO.md "The flues"): a stack of dust tubes in the clearing at the
    /// middle of Rampage's forest. Down a flue's bore the wall is under the Scale Dust whichever way the hull is
    /// rolled, so a run is in the dust for its whole length, and the shells behind the first are Space made visible:
    /// the dust reaches one shell at rest, two from Space 3 and three from Space 6. The forest round them is
    /// Rampage's, untouched.
    ///
    /// <para>The ladder, one added demand a rung. The clearing (the cell's nucleus) shrinks with the rung, 490 / 392 /
    /// 294 / 196 u, so the flues do too: I1 four long single-shell flues; I2 three two-shell flues (every hull starts
    /// at Space 5 and reaches both), every fourth ring shielded; I3 two three-shell flues, the third shell out of
    /// reach until Space 6, danger rings at the mouths; I4 one flue for everybody, every second ring shielded. Pure
    /// numbers: the layout is <see cref="DustTubes"/>.</para>
    /// </summary>
    public static class SiroccoArena
    {
        /// <summary>The radius of the forest's clearing on each rung (Rampage Cell Config 1-4: the nucleus the
        /// planting band is clamped outside). A rung's flues stand inside it.</summary>
        public static readonly float[] ClearingRadius = { 490f, 392f, 294f, 196f };

        static readonly DustTubeSpec[] ByRung =
        {
            Flue(tubes: 4, length: 420f, ringSpacing: 12f, shells: 1, shieldEvery: 0, dangerMouths: false, stackGap: 150f, twist: 60f),
            Flue(tubes: 3, length: 320f, ringSpacing: 16f, shells: 2, shieldEvery: 4, dangerMouths: false, stackGap: 180f, twist: 60f),
            Flue(tubes: 2, length: 260f, ringSpacing: 14f, shells: 3, shieldEvery: 3, dangerMouths: true, stackGap: 240f, twist: 90f),
            Flue(tubes: 1, length: 260f, ringSpacing: 12f, shells: 3, shieldEvery: 2, dangerMouths: true, stackGap: 0f, twist: 0f),
        };

        public static DustTubeSpec ForIntensity(int intensity) => ByRung[Mathf.Clamp(intensity, 1, 4) - 1];

        static DustTubeSpec Flue(int tubes, float length, float ringSpacing, int shells, int shieldEvery,
            bool dangerMouths, float stackGap, float twist) => new()
        {
            Tubes = tubes,
            Length = length,
            RingSpacing = ringSpacing,
            Shells = shells,
            InnerRadius = 36f,   // the resting dust (60 u) reaches the first shell with 24 u to spare
            ShellStep = 36f,     // shell two at 72 u (Space 3), shell three at 108 u (Space 6)
            Columns = 5,
            SlabRadial = 8f,
            SlabAxial = 8f,
            ShieldEvery = shieldEvery,
            DangerMouths = dangerMouths,
            StackGap = stackGap,
            TwistDegrees = twist,
        };

        /// <summary>
        /// The prism target for a match: <paramref name="baseTarget"/> is what ONE pilot's team needs, and each
        /// further pilot on the largest team adds <paramref name="extraPilotShare"/> of it, so a 1v1 and a 3v3 last
        /// about as long. Never under the base.
        /// </summary>
        public static int TargetFor(int baseTarget, int largestTeam, float extraPilotShare)
        {
            int extra = Mathf.Max(0, largestTeam - 1);
            return Mathf.Max(baseTarget, Mathf.RoundToInt(baseTarget * (1f + Mathf.Max(0f, extraPilotShare) * extra)));
        }
    }
}
