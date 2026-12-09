using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The rules a running mode lays over every cell (<see cref="CellRuleSetSO"/>): which volume trips a Frenzy, the
    /// fauna cadence and wave size, and the nucleus and timer-ring read of control and Frenzy. Null (every mode but the
    /// voyages today) keeps the platform rules exactly.
    /// </summary>
    public partial class Cell
    {
        /// <summary>The rule set every cell follows now, or null for the platform rules. Set by the mode that owns the
        /// scene (the voyage harbour) and cleared when it ends.</summary>
        public static CellRuleSetSO ModeRules { get; private set; }

        /// <summary>Lay <paramref name="rules"/> over every cell (null: back to the platform rules).</summary>
        public static void SetModeRules(CellRuleSetSO rules)
        {
            ModeRules = rules;
            for (int i = 0; i < ActiveCells.Count; i++)
                if (ActiveCells[i]) ActiveCells[i].EnsureNucleusControlTint();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetModeRules() => ModeRules = null;

        /// <summary>True while this cell is in <see cref="CellPhase.Frenzy"/>.</summary>
        public bool IsInFrenzy => phase == CellPhase.Frenzy;

        /// <summary>True when the Frenzy rung reads each domain's own volume (<see cref="CellFrenzyMeasure.LargestDomain"/>).</summary>
        public static bool FrenzyIsPerDomain => ModeRules && ModeRules.FrenzyMeasure == CellFrenzyMeasure.LargestDomain;

        /// <summary>
        /// The largest live volume any one playable domain (Jade, Ruby, Gold) holds in this cell - every source counts:
        /// trail, flora, fauna bodies. It is the measure that trips a per-domain Frenzy and what the volume indicator's
        /// wedges draw against the Frenzy threshold, so a wedge at the centre IS the trigger.
        /// </summary>
        public float LargestDomainVolume
        {
            get
            {
                EnsureVolumeFresh();
                return Mathf.Max(liveVolumeByDomain.GetValueOrDefault(Domains.Jade, 0f),
                    Mathf.Max(liveVolumeByDomain.GetValueOrDefault(Domains.Ruby, 0f),
                        liveVolumeByDomain.GetValueOrDefault(Domains.Gold, 0f)));
            }
        }

        /// <summary>The volume the Frenzy rung reads: the largest domain's under a per-domain rule, else the cell's.</summary>
        float FrenzyMeasureVolume(float wholeCellVolume) => FrenzyIsPerDomain ? LargestDomainVolume : wholeCellVolume;

        /// <summary>
        /// Seconds between this cell's fauna spawn ticks for <paramref name="profile"/>: the mode's interval when its rule
        /// set authors one, else the profile's <see cref="SpawnProfileSO.BaseFaunaSpawnTime"/>. Every spawner and the
        /// timer ring read it, so the ring and the spawns keep one clock.
        /// </summary>
        public float ResolveFaunaSpawnPeriod(SpawnProfileSO profile)
        {
            float authored = profile ? profile.BaseFaunaSpawnTime : 0f;
            float period = ModeRules ? ModeRules.ResolveSpawnPeriod(authored) : authored;
            return Mathf.Max(0.05f, period);
        }

        /// <summary>
        /// <paramref name="amount"/> (one tick's wave, or the seed floor a seeder tops up to) under the mode's rule set:
        /// scaled so the spawn rate holds across its interval (<see cref="CellRuleSetSO.ResolveAmountScale"/>). The
        /// species' cap is applied after, by the caller, and is never raised here.
        /// </summary>
        public int ResolveFaunaWaveAmount(SpawnProfileSO profile, int amount)
        {
            if (!ModeRules || !profile) return amount;
            return CellRuleSetSO.ScaleAmount(amount, ModeRules.ResolveAmountScale(profile.BaseFaunaSpawnTime));
        }

        /// <summary>Seconds one spawn wave is released over (0: the spawner's own per-frame batches only).</summary>
        public float FaunaWaveReleaseSeconds => ModeRules ? ModeRules.WaveReleaseSeconds : 0f;

        NucleusControlTint _nucleusControlTint;

        /// <summary>Adds the nucleus's control/Frenzy tint once a rule set asks for it and the nucleus exists. The tint
        /// itself stands down (restoring the authored colours) when the rule set is cleared.</summary>
        void EnsureNucleusControlTint()
        {
            if (_nucleusControlTint || !nucleus) return;
            if (!ModeRules || !ModeRules.ShowControlAndFrenzy) return;
            _nucleusControlTint = NucleusControlTint.For(this);
        }

        /// <summary>The worn colour set (the theme's), or null in a tooling scene with no theme.</summary>
        internal SO_ColorSet WornColorSet => gameData && gameData.ThemeManagerData ? gameData.ThemeManagerData.ColorSet : null;
    }
}
