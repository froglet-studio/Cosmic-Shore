using System;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Per-biome up/down thresholds that drive <see cref="Cell"/>'s phase transitions.
    ///
    /// VOLUME IS THE SPINE (locked invariant - CLAUDE.md ▸ Ecosystem Design Principles):
    /// the phase ladder climbs on the cell's live per-domain prism VOLUME
    /// (<c>Cell.LiveVolume</c> - every prism contributes: trail, flora, fauna bodies).
    /// With the 3-phase ladder (Calm → Restless → Frenzy) there are two boundaries to
    /// author: where fauna start hunting (Restless) and the frenzy ceiling (Frenzy).
    /// Each has an UpEnter (climb threshold) and a DownExit (fall threshold); the gap
    /// is the hysteresis band - values in the band leave the phase unchanged.
    ///
    /// The legacy COUNT fields remain as the rare perf BACKSTOP the invariant allows:
    /// a runaway prism COUNT (many tiny prisms - colliders/instances, not mass) forces
    /// Frenzy so growth freezes, even while volume is below the volume ladder.
    ///
    /// Authoring: biomes whose volume fields are zero (every pre-volume asset) derive
    /// them from the count fields × <see cref="NominalPrismVolume"/>, keeping each
    /// biome proportional until it is retuned in-editor.
    /// </summary>
    [Serializable]
    public struct CellPhaseThresholds
    {
        /// <summary>
        /// Volume of one nominal prism (the 4×4×1 flora leaf - lossyScale product).
        /// The single conversion anchor for deriving volume-scale values from legacy
        /// count-scale ones (phase thresholds, FaunaFoodFloor). Retune per-biome in
        /// the editor rather than changing this constant.
        /// </summary>
        public const float NominalPrismVolume = 16f;

        [Tooltip("Count BACKSTOP ladder (perf): a runaway prism COUNT forces Frenzy regardless of volume. " +
                 "Also the derivation source (×16) for biomes whose volume fields below are still zero.")]
        [Min(0)] public int RestlessEnter;
        [Min(0)] public int RestlessExit;
        [Min(0)] public int FrenzyEnter;
        [Min(0)] public int FrenzyExit;

        [Tooltip("VOLUME ladder (the spine). Zero = derive from the count fields × NominalPrismVolume (16).")]
        [Min(0)] public float RestlessEnterVolume;
        [Min(0)] public float RestlessExitVolume;
        [Min(0)] public float FrenzyEnterVolume;
        [Min(0)] public float FrenzyExitVolume;

        public static CellPhaseThresholds Default => new CellPhaseThresholds
        {
            RestlessEnter = 8000, RestlessExit = 7500,
            FrenzyEnter = 15000, FrenzyExit = 14000,
        }.WithDerivedVolumeScale();

        public float GetEnterVolume(CellPhase phase) => phase switch
        {
            CellPhase.Calm => 0f,
            CellPhase.Restless => RestlessEnterVolume,
            CellPhase.Frenzy => FrenzyEnterVolume,
            _ => float.MaxValue,
        };

        public float GetExitVolume(CellPhase phase) => phase switch
        {
            CellPhase.Calm => 0f,
            CellPhase.Restless => RestlessExitVolume,
            CellPhase.Frenzy => FrenzyExitVolume,
            _ => 0f,
        };

        /// <summary>
        /// True when every threshold is zero - the deserialized state of a CellConfig
        /// asset that existed before <c>PhaseThresholds</c> was added (or one whose
        /// legacy 5-phase fields were dropped by the 3-phase migration). Lets callers
        /// substitute <see cref="Default"/> instead of letting every cell collapse
        /// straight to Frenzy because the measure >= 0 satisfies every UpEnter.
        /// </summary>
        public bool IsAllZero =>
            RestlessEnter == 0 && RestlessExit == 0 &&
            FrenzyEnter == 0 && FrenzyExit == 0 &&
            RestlessEnterVolume == 0f && RestlessExitVolume == 0f &&
            FrenzyEnterVolume == 0f && FrenzyExitVolume == 0f;

        /// <summary>
        /// Returns this table with any zeroed volume field derived from its count
        /// counterpart × <see cref="NominalPrismVolume"/> - the migration path for
        /// every CellConfig authored before volume became the spine. A biome with
        /// explicit volume values is returned untouched.
        /// </summary>
        public CellPhaseThresholds WithDerivedVolumeScale()
        {
            var t = this;
            if (t.RestlessEnterVolume <= 0f) t.RestlessEnterVolume = t.RestlessEnter * NominalPrismVolume;
            if (t.RestlessExitVolume <= 0f) t.RestlessExitVolume = t.RestlessExit * NominalPrismVolume;
            if (t.FrenzyEnterVolume <= 0f) t.FrenzyEnterVolume = t.FrenzyEnter * NominalPrismVolume;
            if (t.FrenzyExitVolume <= 0f) t.FrenzyExitVolume = t.FrenzyExit * NominalPrismVolume;
            return t;
        }

        /// <summary>
        /// Every cell leaves Frenzy at this share of the volume that put it there: one exit buffer for every world, so
        /// a Frenzy ends the same way wherever it happens (Garrett, 2026-12-17: "the cell should have consistent rules
        /// and expectations around entering and exiting frenzy"). The authored FrenzyExitVolume is no longer read.
        /// </summary>
        public const float FrenzyExitShare = 0.85f;

        /// <summary>
        /// The prism-count backstop sits this many times above the count the Frenzy volume line implies at
        /// <see cref="NominalPrismVolume"/>: a ceiling for a runaway of tiny prisms, never the thing that decides an
        /// ordinary Frenzy. Before 2026-12-18 an escort world's count line sat far below its volume line, so trail and
        /// hull counts alone held worlds in Frenzy for minutes.
        /// </summary>
        public const float CountCeilingFactor = 2f;

        /// <summary>
        /// The one Frenzy rule every cell plays by, applied after any baseline raise: volume decides, the exit sits at
        /// <see cref="FrenzyExitShare"/> of the entry, and the count backstop is lifted to at least
        /// <see cref="CountCeilingFactor"/> times the count the volume line implies (it is never lowered), with the
        /// same exit share. Only the volume lines differ between worlds: that is each world's ecology.
        /// </summary>
        public CellPhaseThresholds WithUniformFrenzyRules()
        {
            var t = WithDerivedVolumeScale();
            t.FrenzyExitVolume = t.FrenzyEnterVolume * FrenzyExitShare;
            if (t.FrenzyEnter > 0)
            {
                int ceiling = Mathf.CeilToInt(CountCeilingFactor * t.FrenzyEnterVolume / NominalPrismVolume);
                t.FrenzyEnter = Mathf.Max(t.FrenzyEnter, ceiling);
                t.FrenzyExit = Mathf.FloorToInt(t.FrenzyEnter * FrenzyExitShare);
            }
            return t;
        }

        /// <summary>
        /// Returns this table with every boundary raised by <paramref name="volume"/> (the volume fields) and
        /// <paramref name="prisms"/> (the count backstop): the ladder of a cell whose environment laid that much more
        /// than its config was measured on (<c>ICellPhaseBaseline</c>). Volume fields are derived first, so a legacy
        /// count-only table is raised on its derived scale.
        /// </summary>
        public CellPhaseThresholds Raised(float volume, int prisms)
        {
            var t = WithDerivedVolumeScale();
            volume = Mathf.Max(0f, volume);
            prisms = Mathf.Max(0, prisms);
            t.RestlessEnterVolume += volume;
            t.RestlessExitVolume += volume;
            t.FrenzyEnterVolume += volume;
            t.FrenzyExitVolume += volume;
            t.RestlessEnter += prisms;
            t.RestlessExit += prisms;
            t.FrenzyEnter += prisms;
            t.FrenzyExit += prisms;
            return t;
        }
    }

    public static class CellPhaseRules
    {
        // Ordered ascending so an int index walks Calm → Frenzy.
        static readonly CellPhase[] Order =
        {
            CellPhase.Calm,
            CellPhase.Restless,
            CellPhase.Frenzy,
        };

        /// <summary>
        /// Resolves a new phase from the cell's live VOLUME (the spine), its live
        /// prism COUNT (the perf backstop), the current phase, and a per-biome
        /// threshold table (volume fields already derived - see
        /// <see cref="CellPhaseThresholds.WithDerivedVolumeScale"/>). The volume
        /// ladder climbs while volume meets the next phase's enter threshold and
        /// descends below the current phase's exit threshold (asymmetric thresholds
        /// produce hysteresis; multi-step transitions resolve in one call). The count
        /// backstop then forces Frenzy - with its own hysteresis on the count exit -
        /// when sheer prism count is a perf hazard even at low volume.
        /// </summary>
        public static CellPhase Compute(float volume, int count, CellPhase current, in CellPhaseThresholds thresholds) =>
            Compute(volume, volume, count, current, in thresholds);

        /// <summary>
        /// The same ladder with a separate measure for the Frenzy rung: <paramref name="volume"/> (the whole cell)
        /// decides Restless, <paramref name="frenzyVolume"/> decides Frenzy - entering at FrenzyEnterVolume and leaving
        /// below FrenzyExitVolume, so the buffer is the same one. A mode under <c>CellFrenzyMeasure.LargestDomain</c>
        /// passes its largest single domain's volume (<c>Cell.LargestDomainVolume</c>); passing the whole cell's
        /// volume twice is the platform rule exactly.
        /// </summary>
        public static CellPhase Compute(float volume, float frenzyVolume, int count, CellPhase current,
            in CellPhaseThresholds thresholds)
        {
            int idx = IndexOf(current);
            if (idx < 0) idx = 0;

            while (idx + 1 < Order.Length &&
                   MeasureFor(Order[idx + 1], volume, frenzyVolume) >= thresholds.GetEnterVolume(Order[idx + 1]))
                idx++;

            while (idx > 0 &&
                   MeasureFor(Order[idx], volume, frenzyVolume) < thresholds.GetExitVolume(Order[idx]))
                idx--;

            var phase = Order[idx];

            // Count backstop: many tiny prisms are a collider/instance load problem
            // even when their summed volume is small. FrenzyEnter/FrenzyExit (counts)
            // force and hold Frenzy until the count falls back through the band.
            if (thresholds.FrenzyEnter > 0 &&
                (count >= thresholds.FrenzyEnter ||
                 (current == CellPhase.Frenzy && count >= thresholds.FrenzyExit)))
                return CellPhase.Frenzy;

            return phase;
        }

        static float MeasureFor(CellPhase rung, float volume, float frenzyVolume) =>
            rung == CellPhase.Frenzy ? frenzyVolume : volume;

        static int IndexOf(CellPhase phase)
        {
            for (int i = 0; i < Order.Length; i++)
                if (Order[i] == phase) return i;
            return -1;
        }
    }
}
