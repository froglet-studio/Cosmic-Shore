using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The rules a running mode lays over every cell (<see cref="CellRuleSetSO"/>): the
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
            if (!ShowsControl && (!ModeRules || !ModeRules.ShowControlAndFrenzy)) return;
            _nucleusControlTint = NucleusControlTint.For(this);
        }

        /// <summary>
        /// A mode that runs without a rule set can still ask this ONE cell's nucleus to wear its holder's colour (the Ark
        /// escort's worlds, so a hostile world reads as the enemy's and the turn to the squad shows on screen). Seconds is
        /// the ease between colours. Pass false to hand the nucleus back to its authored colours.
        /// </summary>
        public void ShowControl(bool show, float easeSeconds = 1.5f, Domains highlight = Domains.Blue, float highlightGain = 1f)
        {
            ShowsControl = show;
            ShowControlEaseSeconds = Mathf.Max(0.01f, easeSeconds);
            ControlHighlightDomain = highlight;
            ControlHighlightGain = Mathf.Max(0f, highlightGain);
            if (show) EnsureNucleusControlTint();
        }

        Vector3? _movedNucleusCentre;
        Renderer _movedNucleusLook;
        MaterialPropertyBlock _nucleusBlock;

        /// <summary>The nucleus's world centre: the cell's own, unless a mode moved it (<see cref="MoveNucleus"/>).</summary>
        public Vector3 NucleusCentre => _movedNucleusCentre ?? transform.position;

        /// <summary>
        /// Carry the nucleus, its look and its control zone, to <paramref name="worldCentre"/>. For a mode whose nucleus
        /// travels (Hotseat); call it on every peer. The cell, its membrane and its mass stay where they are.
        /// </summary>
        public void MoveNucleus(Vector3 worldCentre)
        {
            _movedNucleusCentre = worldCentre;
            if (!nucleus) return;
            nucleus.transform.position = worldCentre;
            _nucleusBlock ??= new MaterialPropertyBlock();
            if (!_movedNucleusLook) _movedNucleusLook = nucleus.GetComponentInChildren<Renderer>();
            if (_movedNucleusLook) NucleusControlTint.TellCentre(_movedNucleusLook, _nucleusBlock, worldCentre);
        }

        /// <summary>
        /// For a mode whose nucleus is the goal itself (Hotseat), beside <see cref="ShowControl"/>: while nobody holds it, it
        /// glows white at <paramref name="freeGlow"/> times the cage's brightness, and its
        /// holder's colour at <paramref name="heldGlow"/> times. 0 and 1 are the plain cage.
        /// </summary>
        public void ShowControlAsGoal(float freeGlow, float heldGlow)
        {
            ControlFreeGlow = Mathf.Max(0f, freeGlow);
            ControlHeldGlow = Mathf.Max(0f, heldGlow);
        }

        /// <summary>The glow of an unheld nucleus, in white (0: it keeps its authored colours).</summary>
        public float ControlFreeGlow { get; private set; }

        /// <summary>The glow of a nucleus anybody holds (1: as authored).</summary>
        public float ControlHeldGlow { get; private set; } = 1f;

        /// <summary>The domain whose hold glows brighter while <see cref="ShowsControl"/> (the escort's squad; Blue: none).</summary>
        public Domains ControlHighlightDomain { get; private set; } = Domains.Blue;

        /// <summary>How much brighter a nucleus held by <see cref="ControlHighlightDomain"/> glows (1: as authored).</summary>
        public float ControlHighlightGain { get; private set; } = 1f;

        /// <summary>True while a mode asked this cell's nucleus to show who holds it (<see cref="ShowControl"/>).</summary>
        public bool ShowsControl { get; private set; }

        /// <summary>The ease between holder colours while <see cref="ShowsControl"/> (a rule set's own ease wins).</summary>
        public float ShowControlEaseSeconds { get; private set; } = 1.5f;

        /// <summary>Flare the nucleus (a claim won): it snaps to <paramref name="holder"/>'s colour, glows
        /// <paramref name="gain"/> times brighter and settles over <paramref name="seconds"/>. Nothing when the nucleus does
        /// not show its holder.</summary>
        public void FlareNucleus(float seconds, float gain, Domains holder)
        {
            EnsureNucleusControlTint();
            if (_nucleusControlTint) _nucleusControlTint.Flare(seconds, gain, holder);
        }

        /// <summary>The worn colour set (the theme's), or null in a tooling scene with no theme.</summary>
        internal SO_ColorSet WornColorSet => gameData && gameData.ThemeManagerData ? gameData.ThemeManagerData.ColorSet : null;
    }
}
