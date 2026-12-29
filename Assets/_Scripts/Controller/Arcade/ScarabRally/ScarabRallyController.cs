using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Scarab Rally - the Scarab-only ring race, and the Scarab's TIME card. No ball: an open chain
    /// of switch rings is walked through the cell (Switchback's course), every pilot flies it in
    /// ORDER, and the first domain whose lead runner threads the last ring wins (golf: finish time).
    ///
    /// <para><b>The race is the Scarab's own handling.</b> The throttle is an integrator (hold RT and
    /// you keep gaining speed up to 216 u/s; let go and you shed 120 u/s every second), the drift
    /// decouples the nose from the course and keeps 100% of the speed, and the juke is a ~40 u
    /// sideways hop on the right stick. So a hairpin is a choice - lift and lose the speed, or drift it
    /// and keep it - and a mouth that sits off your line is a juke, not a correction. See
    /// <see cref="ScarabRallyCourse"/> for the ladder and SCARABRALLY.md for the numbers.</para>
    ///
    /// <para><b>What the mode does NOT add:</b> no ability, no cell, no metric, no course generator.
    /// The walk, the I4 block field and the Regatta steering for the AI are <see cref="SwitchbackController"/>'s, with
    /// <see cref="ScarabRallyCourse"/> supplying the Scarab's cut and <see cref="ScarabRallyObstacles"/> the I1-I3
    /// obstacles.</para>
    /// </summary>
    public class ScarabRallyController : SwitchbackController
    {
        protected override string ModeName => "Scarab Rally";

        /// <summary>The I4 gauntlet is built for the Dolphin's key blast (sealed eyes, plugged tunnels): Scarab Rally keeps
        /// I4 as it was before it (SWITCHBACK.md "The I4 gauntlet").</summary>
        protected override bool BlastRunGauntlet => false;

        protected override RaceCourseSource CreateCourseSource() => new ScarabRallyCourseSource();

        /// <summary>Switchback became Blast Run two days after this race was cut (2026-10-29), and this class inherited it:
        /// block fields across every blocked leg, doors of danger rakes and Dolphin key crystals (which a Scarab's skimmer
        /// forges into a ball sitting on the line). Those ask for the Dolphin's blast and punish the Scarab's own verbs, a
        /// drift's wide line and a held throttle. So I1-I3 lay none of it
        /// (<see cref="ScarabRallyCourse.LaysBlastRun"/>) and carry the Scarab's own obstacles instead
        /// (<see cref="ScarabRallyObstacles"/>); I4 keeps the field it had (the elemental loop's ladder step).</summary>
        protected override bool LaysBlastRun(int intensity) => ScarabRallyCourse.LaysBlastRun(intensity);

        /// <summary>A racing AI flies the rings and nothing else (Yash, 2026-10-26). Switchback's AI detours for Blast Run's
        /// keys; a Scarab has no key blast, and a crystal it touches becomes a ball in its own path.</summary>
        protected override bool AIDetoursForCrystals => false;

        [Header("AI nose")]
        [Tooltip("The Scarab AI's nose follow rate per second, one row per intensity (I1..I4), by difficulty: Scarab Rally's own " +
                 "table, read instead of Switchback's (which is tuned for the Dolphin). 1.5 = the fleet lag, higher = faster. " +
                 "Legendary trained in the Scarab's own race (time_ai_search.py, Scarab run3, 2026-11-17): 15/s at I1-I2 and " +
                 "18/s at I3-I4; on 32 fresh flights I4 went 164 to 120 s and I1 from Time 10 103 to 87 s, no DNF. Easy 3.5, " +
                 "Medium 5 and Hard 8 (2026-11-17, real game, alone, 3 courses a rung): at the old 1.8-3.5/s Medium took 4x " +
                 "Legendary's time and Easy never finished I4; now Easy 85/102/108/189 s, Medium 74/73/72/161, Hard " +
                 "66/64/64/144 against Legendary's 63/57/57/121 at I1-I4, every race finished.")]
        [SerializeField] SwitchbackNoseFollow[] aiScarabNoseFollowByIntensity =
        {
            new(3.5f, 5f, 8f, 15f),      // I1
            new(3.5f, 5f, 8f, 15f),      // I2
            new(3.5f, 5f, 8f, 18f),      // I3
            new(3.5f, 5f, 8f, 18f),      // I4 (no gauntlet in Scarab Rally)
        };
        [Tooltip("u from the ring inside which the Scarab AI stops dodging (Switchback's aiNoDodgeNearRing, Scarab Rally's own " +
                 "value). Trained with the nose table above: 224.")]
        [SerializeField, Min(0f)] float aiScarabNoDodgeNearRing = 224f;

        protected override SwitchbackNoseFollow[] AINoseFollowTable => aiScarabNoseFollowByIntensity;
        protected override float AINoDodgeNearRing => aiScarabNoDodgeNearRing;

        [Header("AI juke")]
        [Tooltip("The AI jukes when, flying on as it is, it would cross the next mouth's plane outside the mouth by no " +
                 "more than one juke (~40 u), and that crossing is at least this many seconds away (the dash takes 0.5 s).")]
        [SerializeField, Min(0f)] float aiJukeMinSeconds = 0.6f;
        [Tooltip("...and at most this many seconds away: further off, the steering still has time to fix the line.")]
        [SerializeField, Min(0f)] float aiJukeMaxSeconds = 1.4f;
        [Tooltip("How far inside the rim (u) the AI wants to cross: a line that grazes the rim counts as a miss.")]
        [SerializeField, Min(0f)] float aiJukeMargin = 6f;

        // ── The obstacles (SCARABRALLY.md "The obstacles") ─────────────────────

        [Header("Obstacles (I1-I3)")]
        [Tooltip("Lay the I1-I3 obstacles (ScarabRallyObstacles): arches, fans and posts round the open line from ring to " +
                 "ring, on the side a wide corner swings out to. Off = the bare ring course.")]
        [SerializeField] bool layObstacles = true;

        const string ObstacleOwnerId = "ScarabRallyObstacles";

        readonly List<ScarabRallyObstacle> _obstacles = new();
        readonly List<Prism> _obstaclePrisms = new();
        Transform _obstacleRoot;

        // ── The garden ruins (SCARABRALLY.md "The ruins") ──────────────────────

        [Header("Garden ruins (I4) and obstacles (I1-I3)")]
        [Tooltip("The prism the I4 ruins and the I1-I3 obstacles are laid in (SpawnablePrism). The ruins are decoration " +
                 "(Yash, 2026-11-24): Spearline's ruins round this course's rings, cut clear of the block fields. Empty = " +
                 "neither is laid.")]
        [SerializeField] Prism scarabRuinPrismPrefab;
        [Tooltip("The domain colours the ruins and the obstacles are laid in, one ruin (or one leg's obstacles) after " +
                 "another along the course, so they read apart from the block fields (Blue) and the lime ring. Empty = " +
                 "Blue, as the fields.")]
        [SerializeField] Domains[] scarabRuinDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };

        const string ScarabRuinOwnerId = "ScarabRallyRuins";

        readonly List<SpearlineRuinPart> _scarabRuinParts = new();
        readonly List<SpearlineRuinWheel> _scarabRuinWheels = new();
        readonly List<bool> _scarabRuinLaid = new();
        readonly List<Prism> _scarabRuinPrisms = new();
        Transform _scarabRuinRoot;

        /// <summary>Every peer, after Switchback's own course furniture: the I1-I3 obstacles and the I4 ruins, from the
        /// same rings.</summary>
        protected override void OnCourseRaised()
        {
            base.OnCourseRaised();
            LayObstacles();
            LayScarabRuins();
        }

        /// <summary>The nucleus ball the course's furniture stays out of, as Switchback clears it for its own field.</summary>
        float NucleusClearRadius()
        {
            ResolveShell(out float inner, out _);
            return inner / innerRadiusNucleusFactor + ScarabRallyRuins.FieldNucleusMargin;
        }

        /// <summary>I1-I3's obstacles, with the game's own prism rules: a hull breaks one and nothing grows back. Nothing
        /// here reads or writes a vessel, and nothing moves.</summary>
        void LayObstacles()
        {
            ClearLaid(_obstaclePrisms, ObstacleOwnerId, ref _obstacleRoot);
            _obstacles.Clear();
            if (!layObstacles) return;
            int intensity = Intensity;
            ScarabRallyObstacles.Lay(_course, intensity, ResolveCellCentre(), NucleusClearRadius(), _obstacles);
            if (_obstacles.Count == 0) return;
            if (!scarabRuinPrismPrefab)
            {
                CSDebug.LogWarning("[Scarab Rally] no prism prefab on the controller - the I1-I3 obstacles are not laid.");
                return;
            }
            var trail = new Trail();
            for (int i = 0; i < _obstacles.Count; i++)
            {
                var prism = _obstacles[i].Prism;
                LayPrism(new PrismLay(new SpawnPoint(prism.Position, prism.Rotation, prism.Scale),
                                      ScarabRuinDomain(_obstacles[i].Leg), prism.Kind),
                         ObstacleOwnerId, trail, _obstaclePrisms, ref _obstacleRoot);
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Scarab Rally] obstacles at intensity {intensity}: {_obstaclePrisms.Count} prisms.");
        }

        /// <summary>One prism of the ruins or the obstacles, under that set's own root in this scene.</summary>
        void LayPrism(in PrismLay lay, string ownerId, Trail trail, List<Prism> laid, ref Transform root)
        {
            if (!root)
            {
                root = new GameObject(ownerId).transform;
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(root.gameObject, gameObject.scene);
            }
            laid.Add(PrismTrailBuilder.LayOne(scarabRuinPrismPrefab, lay, root, trail, ownerId, admitAuthoredScale: true));
        }

        static void ClearLaid(List<Prism> laid, string ownerId, ref Transform root)
        {
            for (int i = 0; i < laid.Count; i++)
            {
                var prism = laid[i];
                if (prism && prism.ownerID == ownerId && !EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
            }
            laid.Clear();
            if (root) Destroy(root.gameObject);
            root = null;
        }

        /// <summary>Scenery with the game's own prism rules: a hull breaks a ruin prism and nothing grows back. Nothing
        /// here reads or writes a vessel, and nothing turns (ScarabRallyRuins lays no wheel), so there is no tick.</summary>
        void LayScarabRuins()
        {
            ClearScarabRuins();
            int intensity = Intensity;
            if (SpearlineRuins.ForIntensity(intensity).PerLap <= 0) return;
            if (!scarabRuinPrismPrefab)
            {
                CSDebug.LogWarning("[Scarab Rally] no ruin prism prefab on the controller - the I4 ruins are not laid.");
                return;
            }
            // The field Switchback just laid, computed again from the same inputs (its layout is private to it).
            var field = LaysBlastRun(intensity)
                ? SwitchbackBlastRun.Layout(_course, intensity, ResolveCellCentre(), NucleusClearRadius(), BlastRunGauntlet).Prisms
                : null;
            ScarabRallyRuins.Lay(_course, intensity, field, _scarabRuinParts, _scarabRuinWheels, _scarabRuinLaid);

            // The ordinal of each ruin along the chain picks its colour, so neighbours differ whichever legs stand.
            var trail = new Trail();
            int ruin = -1, lastLeg = -1;
            for (int i = 0; i < _scarabRuinParts.Count; i++)
            {
                if (!_scarabRuinLaid[i]) continue;
                var part = _scarabRuinParts[i];
                if (part.Leg != lastLeg) { lastLeg = part.Leg; ruin++; }
                LayPrism(new PrismLay(new SpawnPoint(part.Position, Quaternion.LookRotation(part.Forward, part.Up), part.Scale),
                                      ScarabRuinDomain(ruin), PrismKind.Plain),
                         ScarabRuinOwnerId, trail, _scarabRuinPrisms, ref _scarabRuinRoot);
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Scarab Rally] ruins at intensity {intensity}: {_scarabRuinPrisms.Count} prisms in {ruin + 1} ruins.");
        }

        Domains ScarabRuinDomain(int ruin) =>
            scarabRuinDomains is { Length: > 0 } ? scarabRuinDomains[ruin % scarabRuinDomains.Length] : Domains.Blue;

        void ClearScarabRuins()
        {
            ClearLaid(_scarabRuinPrisms, ScarabRuinOwnerId, ref _scarabRuinRoot);
            _scarabRuinParts.Clear();
            _scarabRuinWheels.Clear();
            _scarabRuinLaid.Clear();
        }

        public override void OnNetworkDespawn()
        {
            ClearLaid(_obstaclePrisms, ObstacleOwnerId, ref _obstacleRoot);
            ClearScarabRuins();
            base.OnNetworkDespawn();
        }

        /// <summary>The Scarab AI holds full throttle and steers, so a mouth twisted off its line at I3 was a lift or a
        /// miss (TIME_GAME_FUN_SCORES.md round 3). The juke is the Scarab's own fix for that, and the autopilot can press
        /// it (<see cref="ScarabJukeController.TryAutopilotDash"/>, the same committed dash a person's stick fires), so
        /// the race tells its AI when. Server only, AI hulls only.</summary>
        protected override void OnServerTick()
        {
            base.OnServerTick();
            if (gameData == null || !gameData.IsTurnRunning || _course.Count == 0) return;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                var vessel = p?.Vessel;
                var status = vessel?.VesselStatus;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a person's hull.
                if (status is not Component c || !c || !c.TryGetComponent(out AIPilot autopilot) || !autopilot.AutoPilotEnabled)
                    continue;
                if (!vessel.Transform.TryGetComponent(out ScarabJukeController juke) || !juke.IsJukeArmed) continue;
                int index = p.RoundStats?.SwitchesThreaded ?? 0;
                if (index < 0 || index >= RaceLength) continue;
                var gate = _course[RingIndexFor(index)];
                if (ScarabRallyCourse.JukeShove(vessel.Transform.position, status.Course * status.Speed, gate,
                        aiJukeMinSeconds, aiJukeMaxSeconds, aiJukeMargin, out var shove))
                    juke.TryAutopilotDash(shove);
            }
        }
    }
}
