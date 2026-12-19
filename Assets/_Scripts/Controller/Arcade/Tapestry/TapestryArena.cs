using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Tapestry's arena, the Loom (TAPESTRY.md "The Loom"): a stack of SPOOLS, tubes of neutral cloth standing in the
    /// bare cell. A Tiger Moth that flies a spool's bore in Dust mode has its wall under the dust whichever way the
    /// hull is rolled, and the dust steals one slab in three it touches: stolen volume is score. So Dust mode has two
    /// uses, claiming cloth and raiding a rival, and the spools are where the two teams meet.
    ///
    /// <para>The ladder is CONTEST, one step a rung: fewer spools, each slab worth more, and more of it costs
    /// something. I1 four spools of plain cloth; I2 four spools of slabs about 2.4 times the size, every fifth ring
    /// shielded (the dust sheds a shield on one run and takes the slab on the next); I3 three spools, bigger again,
    /// every fourth ring shielded, danger rings at the mouths; I4 two spools of the biggest slabs, every third ring
    /// shielded. A run is sized against painting: about 1.6 times a painter's volume a second at I1 and 1.1 to 1.3
    /// times at I2 to I4 (the model in TAPESTRY.md). Pure numbers: the layout is <see cref="DustTubes"/>.</para>
    /// </summary>
    public static class TapestryArena
    {
        /// <summary>Everything stands inside this radius: the crystal scatter's shell (TapestrySettings
        /// <c>crystalScatterRadius</c>), which is inside the Barren membrane.</summary>
        public const float FieldRadius = 900f;

        static readonly DustTubeSpec[] ByRung =
        {
            Spool(tubes: 4, ringSpacing: 28f, slabRadial: 10f, slabAxial: 18f, shieldEvery: 0, dangerMouths: false),
            Spool(tubes: 4, ringSpacing: 40f, slabRadial: 14f, slabAxial: 30f, shieldEvery: 5, dangerMouths: false),
            Spool(tubes: 3, ringSpacing: 46f, slabRadial: 16f, slabAxial: 36f, shieldEvery: 4, dangerMouths: true),
            Spool(tubes: 2, ringSpacing: 52f, slabRadial: 18f, slabAxial: 42f, shieldEvery: 3, dangerMouths: true),
        };

        public static DustTubeSpec ForIntensity(int intensity) => ByRung[Mathf.Clamp(intensity, 1, 4) - 1];

        static DustTubeSpec Spool(int tubes, float ringSpacing, float slabRadial, float slabAxial, int shieldEvery,
            bool dangerMouths) => new()
        {
            Tubes = tubes,
            Length = 560f,
            RingSpacing = ringSpacing,
            Shells = 1,              // cloth is one layer: Space is not this game's element
            InnerRadius = 36f,       // the resting dust (60 u) reaches the wall with 24 u to spare
            ShellStep = 36f,
            Columns = 6,             // a slab is about 40 u wide, wider than the dust (24 u): one slab a ring a run
            SlabRadial = slabRadial,
            SlabAxial = slabAxial,
            ShieldEvery = shieldEvery,
            DangerMouths = dangerMouths,
            StackGap = 380f,
            TwistDegrees = 45f,
        };

        /// <summary>One slab's volume on a rung: what a steal adds to the thief's standing volume.</summary>
        public static float SlabVolume(in DustTubeSpec s)
        {
            float mid = s.InnerRadius + s.SlabRadial * 0.5f;
            float width = 2f * Mathf.PI * mid / DustTubes.SlabsInRing(s, 0) * DustTubes.ArcFill;
            return width * s.SlabRadial * s.SlabAxial;
        }
    }
}
