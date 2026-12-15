using System;

namespace CosmicShore.Data
{
    public interface IRoundStats
    {
        //──────────────────────────────────────────
        // EVENTS
        //──────────────────────────────────────────

        event Action<IRoundStats> OnAnyStatChanged;
        event Action OnScoreChanged;

        // Prism count events
        event Action<IRoundStats> OnBlocksCreatedChanged;
        event Action<IRoundStats> OnBlocksDestroyedChanged;
        event Action<IRoundStats> OnBlocksRestoredChanged;
        event Action<IRoundStats> OnPrismsStolenChanged;
        event Action<IRoundStats> OnPrismsRemainingChanged;
        event Action<IRoundStats> OnFriendlyPrismsDestroyedChanged;
        event Action<IRoundStats> OnHostilePrismsDestroyedChanged;

        // Volume events
        event Action<IRoundStats> OnVolumeCreatedChanged;
        event Action<IRoundStats> OnTotalVolumeDestroyedChanged;
        event Action<IRoundStats> OnFriendlyVolumeDestroyedChanged;
        event Action<IRoundStats> OnHostileVolumeDestroyedChanged;
        event Action<IRoundStats> OnVolumeRestoredChanged;
        event Action<IRoundStats> OnVolumeStolenChanged;
        event Action<IRoundStats> OnVolumeRemainingChanged;

        // Crystal events
        event Action<IRoundStats> OnCrystalsCollectedChanged;
        event Action<IRoundStats> OnOmniCrystalsCollectedChanged;
        event Action<IRoundStats> OnElementalCrystalsCollectedChanged;

        event Action<IRoundStats> OnChargeCrystalValueChanged;
        event Action<IRoundStats> OnMassCrystalValueChanged;
        event Action<IRoundStats> OnSpaceCrystalValueChanged;
        event Action<IRoundStats> OnTimeCrystalValueChanged;

        // Misc events
        event Action<IRoundStats> OnSkimmerShipCollisionsChanged;
        event Action<IRoundStats> OnJoustCollisionChanged;
        event Action<IRoundStats> OnGoalsScoredChanged;
        event Action<IRoundStats> OnLifeformsKilledChanged;
        event Action<IRoundStats> OnBulletHitsLandedChanged;
        event Action<IRoundStats> OnMissileHitsLandedChanged;
        event Action<IRoundStats> OnDebuffHitsLandedChanged;
        event Action<IRoundStats> OnStrikeHitsLandedChanged;
        event Action<IRoundStats> OnCombatPointsChanged;
        event Action<IRoundStats> OnPetalsTakenChanged;
        event Action<IRoundStats> OnSwitchesThreadedChanged;
        event Action<IRoundStats> OnFusesBeatenChanged;
        event Action<IRoundStats> OnLivesChanged;
        event Action<IRoundStats> OnEliminatedChanged;

        // Ability time events
        event Action<IRoundStats> OnFullSpeedStraightAbilityActiveTimeChanged;
        event Action<IRoundStats> OnRightStickAbilityActiveTimeChanged;
        event Action<IRoundStats> OnLeftStickAbilityActiveTimeChanged;
        event Action<IRoundStats> OnFlipAbilityActiveTimeChanged;
        event Action<IRoundStats> OnButton1AbilityActiveTimeChanged;
        event Action<IRoundStats> OnButton2AbilityActiveTimeChanged;
        event Action<IRoundStats> OnButton3AbilityActiveTimeChanged;

        //──────────────────────────────────────────
        // PROPERTIES
        //──────────────────────────────────────────

        string Name { get; set; }
        Domains Domain { get; set; }

        float Score { get; set; }

        // Prism counts
        int BlocksCreated { get; set; }
        int BlocksDestroyed { get; set; }
        int BlocksRestored { get; set; }
        int PrismStolen { get; set; }
        int PrismsRemaining { get; set; }
        int FriendlyPrismsDestroyed { get; set; }
        int HostilePrismsDestroyed { get; set; }

        // Volumes
        float VolumeCreated { get; set; }
        float TotalVolumeDestroyed { get; set; }
        float VolumeRestored { get; set; }
        float VolumeStolen { get; set; }
        float VolumeRemaining { get; set; }
        float FriendlyVolumeDestroyed { get; set; }
        float HostileVolumeDestroyed { get; set; }

        /// <summary>
        /// This pilot's line on the Mass-Space volume books (<c>GameDataSO.VolumeLedger</c>): VC + VD, the volume they
        /// added to their own domain plus the volume they took from the others (Garrett, 2026-11-18). The books live on
        /// the server; this is their replicated copy, written by <c>StatsManager</c> whenever a pilot's line moves, so
        /// every peer's HUD and results read the same number (<see cref="ScoringMetric.VolumeBooks"/>). A stand-in that
        /// keeps no books reads 0.
        /// </summary>
        float BooksTotal { get => 0f; set { } }

        // Crystals
        int CrystalsCollected { get; set; }
        int OmniCrystalsCollected { get; set; }
        int ElementalCrystalsCollected { get; set; }

        float ChargeCrystalValue { get; set; }
        float MassCrystalValue { get; set; }
        float SpaceCrystalValue { get; set; }
        float TimeCrystalValue { get; set; }

        // Other stats
        int SkimmerShipCollisions { get; set; }
        int JoustCollisions { get; set; }
        int GoalsScored { get; set; }

        /// <summary>
        /// Fauna this player has KILLED - an attributed creature death (body prisms shot out,
        /// or a crystal joust), never a starvation or predation death. The scoring metric of
        /// Wildlife Liberation; fed by CellRuntimeDataSO.OnFaunaKilled -> StatsManager.
        /// </summary>
        int LifeformsKilled { get; set; }

        /// <summary>
        /// Direct projectile hits this player has LANDED on an opposing vessel - the bullet
        /// half of vessel-vs-vessel gunnery. Counted once per contact by
        /// <c>VesselCombatHitByProjectileEffectSO</c>, arbitrated by <c>StatsManager</c>.
        /// A raw count, deliberately unweighted: what a hit is WORTH is a mode's business
        /// (see <see cref="CombatPoints"/>), so this stays comparable across modes.
        /// </summary>
        int BulletHitsLanded { get; set; }

        /// <summary>
        /// Missile hits this player has LANDED on an opposing vessel - a direct strike OR
        /// being caught in the blast, counted ONCE per missile per victim (a skyburst
        /// detonates on a direct hit, so both would otherwise fire for one rocket).
        /// </summary>
        int MissileHitsLanded { get; set; }

        /// <summary>
        /// Area DEBUFFS this player has LANDED on an opposing pilot - today the Dolphin's crystal
        /// blast catching someone in its cone and stripping their element levels. Counted once per
        /// blast per victim through the same <c>VesselCombatHitLatch</c> window the other two
        /// classes use, so a cone that grows through a pilot over several frames is one bend.
        /// A raw count like its siblings: The Bends is the only mode that pays for it.
        /// </summary>
        int DebuffHitsLanded { get; set; }

        /// <summary>
        /// CONTACT strikes this player has LANDED on an opposing pilot - the Rhino's energised
        /// sword sweeping a hull, the Squirrel's skimmer overtaking one. The fourth raw count,
        /// and the one that exists because a brawl the whole fleet can enter has to be able to
        /// say what a bladed hull actually did: before it, <c>CombatHitScoring.Credit</c>'s
        /// else-arm tallied every non-missile, non-debuff hit as a BULLET, so a Rhino with no
        /// gun would have reported bullets on the scoreboard breakdown.
        /// A raw count like its siblings: Broadside is the only mode that pays for it.
        /// </summary>
        int StrikeHitsLanded { get; set; }

        /// <summary>
        /// Weighted combat score - the sum of what this mode paid for each landed hit
        /// (<c>ScoringRuleSO.PointsForCombatHit</c>). Accumulated server-side at the moment of
        /// the hit rather than derived, so it is a monotonic cumulative int like every other
        /// race metric and needs no weighting table at read time. Zero in every mode whose
        /// rule pays nothing for combat, which is all of them except Dog Fight.
        /// </summary>
        int CombatPoints { get; set; }

        /// <summary>
        /// Petals OPPOSING pilots lost because of this pilot: what this pilot stripped, what it stole,
        /// and what danger prisms it laid burned off opponents. The balancing plan's score
        /// (<c>Docs/ElementalAbilitySystem/SILENCE.md</c> §6), one point per petal. Fed by the
        /// per-attacker petal ledger (<c>PetalLedger</c>, credited in <c>ElementalTransfer</c>) through
        /// <c>StatsManager</c> on the server. Unlike <see cref="CombatPoints"/> it counts only what
        /// was really taken: a hit on a pilot with nothing to lose, or one a ward held, scores 0.
        /// </summary>
        int PetalsTaken { get; set; }

        /// <summary>
        /// Gates of the Switchback course this pilot has THREADED, in order. It is
        /// simultaneously the progress COUNT and the INDEX of the gate they must thread next,
        /// which is what lets one replicated int carry a whole race: the owner's machine reports
        /// the index it just crossed, and the server credits it only when that index equals the
        /// value it already holds - so a pilot can neither skip a gate nor be paid twice for one.
        ///
        /// Zero in every other mode. Monotonic and cumulative like every race metric, but folded
        /// per domain by the BEST pilot rather than the sum (GateRaceScoringRuleSO.DomainValue),
        /// because every pilot flies the SAME course.
        /// </summary>
        int SwitchesThreaded { get; set; }
        /// <summary>
        /// Manta bombs this player detonated WITH A CRYSTAL before their fuses ran out —
        /// "fuses beaten", Bloomrush's tiebreaker. Timed-out bombs never count: the whole
        /// stat exists to reward reaching a crystal in time. Credited on the planter's
        /// simulation machine (bombs are local objects) through
        /// <c>StatsManager.FusesBeaten</c> / <c>Player.ReportFusesBeaten_ServerRpc</c>.
        /// </summary>
        int FusesBeaten { get; set; }

        /// <summary>
        /// Lives remaining before elimination - Friction's hunter-pressure mechanic. Set to the
        /// mode's starting-lives count at run start (FrictionController) and decremented by
        /// VesselLifeLossByHunterSkimmerEffectSO on each hunter hit. Zero in every other mode.
        /// </summary>
        int Lives { get; set; }

        /// <summary>
        /// True once Lives has reached 0 - the player is out for the rest of the run. Read by
        /// AllHumansEliminatedTurnMonitor to end a Friction turn early when every human player
        /// is eliminated. False in every other mode.
        /// </summary>
        bool IsEliminated { get; set; }

        // Ability active times
        float FullSpeedStraightAbilityActiveTime { get; set; }
        float RightStickAbilityActiveTime { get; set; }
        float LeftStickAbilityActiveTime { get; set; }
        float FlipAbilityActiveTime { get; set; }
        float Button1AbilityActiveTime { get; set; }
        float Button2AbilityActiveTime { get; set; }
        float Button3AbilityActiveTime { get; set; }

        //──────────────────────────────────────────
        // RESET
        //──────────────────────────────────────────

        public void Cleanup()
        {
            Score = 0f;

            BlocksCreated = 0;
            BlocksDestroyed = 0;
            BlocksRestored = 0;
            PrismStolen = 0;
            PrismsRemaining = 0;
            FriendlyPrismsDestroyed = 0;
            HostilePrismsDestroyed = 0;

            VolumeCreated = 0f;
            TotalVolumeDestroyed = 0f;
            VolumeRestored = 0f;
            VolumeStolen = 0f;
            VolumeRemaining = 0f;
            FriendlyVolumeDestroyed = 0f;
            HostileVolumeDestroyed = 0f;
            BooksTotal = 0f;

            CrystalsCollected = 0;
            OmniCrystalsCollected = 0;
            ElementalCrystalsCollected = 0;

            ChargeCrystalValue = 0f;
            MassCrystalValue = 0f;
            SpaceCrystalValue = 0f;
            TimeCrystalValue = 0f;

            SkimmerShipCollisions = 0;
            JoustCollisions = 0;
            GoalsScored = 0;
            LifeformsKilled = 0;
            BulletHitsLanded = 0;
            MissileHitsLanded = 0;
            DebuffHitsLanded = 0;
            StrikeHitsLanded = 0;
            CombatPoints = 0;
            PetalsTaken = 0;
            SwitchesThreaded = 0;
            FusesBeaten = 0;
            Lives = 0;
            IsEliminated = false;

            FullSpeedStraightAbilityActiveTime = 0f;
            RightStickAbilityActiveTime = 0f;
            LeftStickAbilityActiveTime = 0f;
            FlipAbilityActiveTime = 0f;
            Button1AbilityActiveTime = 0f;
            Button2AbilityActiveTime = 0f;
            Button3AbilityActiveTime = 0f;
        }
    }

    public struct DomainStats
    {
        public Domains Domain;
        public float Score;
    }
}
