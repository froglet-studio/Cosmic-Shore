using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Scarab Rally - the Scarab-only ring race, and the Scarab's TIME card. No ball: a closed circuit of switch rings
    /// stands in the cell, every pilot flies it in ORDER for the rung's laps, and the first domain whose lead runner
    /// threads the last ring wins (golf: finish time).
    ///
    /// <para><b>The race is the Scarab's own handling.</b> The throttle is an integrator (hold RT and you keep gaining
    /// speed up to 216 u/s; let go and you shed 120 u/s every second), the drift decouples the nose from the course and
    /// keeps 100% of the speed, and the juke is a ~40 u sideways hop on the right stick. So a corner is a choice - lift
    /// and lose the speed, or drift it and keep it - and a wall across half the road is a juke, not a correction.</para>
    ///
    /// <para><b>What the mode lays</b> (every peer, from the rung and the shell alone, SCARABRALLY.md): the circuit's
    /// rings (<see cref="ScarabRallyCircuit"/>), the road they stand on (<see cref="ScarabRallyRoad"/>: kerb studs,
    /// chevrons, berms and juke walls), Skim Race's scenery round it (<see cref="ScarabRallyScenery"/>) and, at I4,
    /// Spearline's garden ruins (<see cref="ScarabRallyRuins"/>). The race itself is <see cref="SwitchbackController"/>'s
    /// (rings, laps, the Regatta steering for the AI), with no Blast Run. Nothing here reads or writes a vessel.</para>
    /// </summary>
    public class ScarabRallyController : SwitchbackController
    {
        protected override string ModeName => "Scarab Rally";

        /// <summary>The I4 gauntlet is built for the Dolphin's key blast (sealed eyes, plugged tunnels): Scarab Rally keeps
        /// I4 as it was before it (SWITCHBACK.md "The I4 gauntlet").</summary>
        protected override bool BlastRunGauntlet => false;

        [Header("Track Forge laps")]
        [Tooltip("On: the race is flown on the laps authored in Track Forge (Docs/Studios/TRACK_FORGE.md): three-dimensional, " +
                 "never symmetric, one recipe for I1 to I4, written into ScarabRallyTrackForgeData by " +
                 "Tools/Build/author_scarab_rally_track_forge_assets.py. Off: the four circuits of 2026-12-29 " +
                 "(ScarabRallyCircuit). Rings a lap, laps, mouths and the road's width are the same either way. A lap whose " +
                 "road does not fit this cell's shell falls back to its circuit, with a warning. The default is whether the " +
                 "recipe was confirmed in the tool; the arcade card's preview follows that default, not this scene's value.")]
        [SerializeField] bool raceTrackForgeLaps = ScarabRallyCourseSource.DefaultTrackForgeLaps;

        protected override RaceCourseSource CreateCourseSource() =>
            new ScarabRallyCourseSource { TrackForgeLaps = raceTrackForgeLaps };

        /// <summary>Switchback became Blast Run two days after this race was cut (2026-10-29), and this class inherited it:
        /// block fields across every blocked leg, doors of danger rakes and Dolphin key crystals (which a Scarab's skimmer
        /// forges into a ball sitting on the line). Those ask for the Dolphin's blast and punish the Scarab's own verbs, a
        /// drift's wide line and a held throttle. No rung lays it (<see cref="ScarabRallyCourse.LaysBlastRun"/>): the
        /// race has a road and juke walls of its own.</summary>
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
        [Tooltip("The AI jukes across the road when, flying on as it is, it would meet a juke wall at least this many " +
                 "seconds from now (the dash takes 0.5 s; under this it is too late to clear the slab)...")]
        [SerializeField, Min(0f)] float aiWallJukeMinSeconds = 0.3f;
        [Tooltip("...and at most this many seconds from now: further off, the steering may still take it clear.")]
        [SerializeField, Min(0f)] float aiWallJukeMaxSeconds = 0.9f;
        [Tooltip("How far clear of a juke wall's edge (u) the AI wants its hull: a line that grazes the slab counts as a hit.")]
        [SerializeField, Min(0f)] float aiWallJukeMargin = 8f;

        // ── The road and the scenery (SCARABRALLY.md "The road", "The scenery") ──

        [Header("Road and scenery")]
        [Tooltip("Lay the road (kerb studs, chevrons, berms, juke walls) the rings stand on. Off = bare rings, as before " +
                 "2026-12-29.")]
        [SerializeField] bool laysRoad = true;
        [Tooltip("Lay Skim Race's sculptures and landmarks round the road, Blue with a Jade, Ruby or Gold accent. Off = none.")]
        [SerializeField] bool laysScenery = true;

        const string ScarabRoadOwnerId = "ScarabRallyRoad";
        const string ScarabSceneryOwnerId = "ScarabRallyScenery";

        readonly List<ScarabRallyRoadPart> _roadParts = new();
        readonly List<ScarabRallyWall> _roadWalls = new();     // world space, for the AI's juke
        readonly List<SkimRaceSetPiecePart> _sceneryParts = new();
        readonly List<Prism> _roadPrisms = new();
        readonly List<Prism> _sceneryPrisms = new();
        Transform _scarabRoadRoot;

        // ── The obstacles (SCARABRALLY.md "The obstacles") ─────────────────────

        [Header("Open-course obstacles (I1-I3)")]
        [Tooltip("Lay the open course's obstacles (ScarabRallyObstacles): arches, fans and posts beside the line from ring " +
                 "to ring. Off since 2026-12-30: they were made for the open walk, and on the circuits they would stand on " +
                 "the road, whose berms and juke walls are the obstacles now.")]
        [SerializeField] bool layObstacles;

        const string ObstacleOwnerId = "ScarabRallyObstacles";

        readonly List<ScarabRallyObstacle> _obstacles = new();
        readonly List<Prism> _obstaclePrisms = new();
        Transform _obstacleRoot;

        // ── The garden ruins (SCARABRALLY.md "The ruins") ──────────────────────

        [Header("Garden ruins (I4)")]
        [Tooltip("The prism the road, the scenery and the I4 ruins are laid in (SpawnablePrism). Empty = none of them.")]
        [SerializeField] Prism scarabRuinPrismPrefab;
        [Tooltip("The paint the scenery and the ruins wear (SceneryLookSO, the Skim Race scenery paint: Blue with a slight " +
                 "tint of each prism's own colour, Yash 2026-12-29). The road, the walls and the rings keep their domain " +
                 "colours. Empty = the scenery is recoloured by domain instead (main colour Blue, accent kept).")]
        [SerializeField] SceneryLookSO scarabSceneryLook;
        [Tooltip("The domain colours the ruins are laid in, one ruin after another along the course. Scenery is Blue with " +
                 "a tint (Yash, 2026-12-29), so most ruins are Blue and every third takes Jade, Ruby or Gold. Empty = Blue.")]
        [SerializeField] Domains[] scarabRuinDomains =
        {
            Domains.Blue, Domains.Blue, Domains.Jade, Domains.Blue, Domains.Blue, Domains.Ruby, Domains.Blue, Domains.Blue,
            Domains.Gold,
        };

        const string ScarabRuinOwnerId = "ScarabRallyRuins";

        readonly List<SpearlineRuinPart> _scarabRuinParts = new();
        readonly List<SpearlineRuinWheel> _scarabRuinWheels = new();
        readonly List<bool> _scarabRuinLaid = new();
        readonly List<Prism> _scarabRuinPrisms = new();
        Transform _scarabRuinRoot;

        /// <summary>Every peer, after the rings stand: the road, the I4 ruins and the scenery, from the rung and the
        /// shell. Neither the circuit nor the Track Forge lap has a seed, so each peer builds the same lap the server's
        /// rings came from.</summary>
        protected override void OnCourseRaised()
        {
            base.OnCourseRaised();
            ClearScarabRoad();
            var lap = ResolveLap(out Vector3 centre);
            if (lap != null && laysRoad) LayScarabRoad(lap, centre);
            LayObstacles();
            LayScarabRuins(lap, centre);
            if (lap != null && laysScenery) LayScarabScenery(lap, centre);
        }

        /// <summary>This peer's copy of the lap the broadcast rings stand on, or null (with an error) when the rings are
        /// not that lap's: the road is then not laid, because a road beside the rings is worse than none.</summary>
        ScarabRallyLap ResolveLap(out Vector3 centre)
        {
            centre = ResolveCellCentre();
            ResolveShell(out float inner, out float outer);
            var lap = ScarabRallyTrackForge.LapFor(Intensity, inner, outer, raceTrackForgeLaps);
            if (raceTrackForgeLaps && !lap.TrackForge)
                CSDebug.LogWarning($"[Scarab Rally] the Track Forge lap of intensity {Intensity} does not fit this cell's " +
                                   $"shell ({inner:F0}-{outer:F0} u) or is not authored - the circuit is raced instead.");
            bool matches = lap.RingSamples.Length == _course.Count;
            for (int r = 0; matches && r < _course.Count; r++)
                matches = (lap.Points[lap.RingSamples[r]] + centre - _course[r].Position).sqrMagnitude < 4f;
            if (matches) return lap;
            CSDebug.LogError($"[Scarab Rally] the rings raised are not the intensity {Intensity} lap's on this peer " +
                             "(a different shell?) - the road and the scenery are not laid.");
            return null;
        }

        /// <summary>The paint for scenery: the authored look, worn by the theme, or the domains' own when none is set
        /// (what <c>Cell.ResolveSceneryLook</c> does for a cell config; this scene's cell config is shared with other races).</summary>
        PrismLook ResolveSceneryLook()
        {
            if (!scarabSceneryLook) return PrismLook.Domain;
            var theme = ThemeManager.Data;
            if (theme) theme.WearSceneryLook(scarabSceneryLook);
            return PrismLook.Scenery;
        }

        Prism LayScarabPrism(Vector3 position, Vector3 forward, Vector3 up, Vector3 scale, Domains domain, PrismKind kind,
                             Trail trail, string owner, PrismLook look = PrismLook.Domain)
        {
            if (!_scarabRoadRoot)
            {
                _scarabRoadRoot = new GameObject(ScarabRoadOwnerId).transform;
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(_scarabRoadRoot.gameObject, gameObject.scene);
            }
            return PrismTrailBuilder.LayOne(scarabRuinPrismPrefab,
                new PrismLay(new SpawnPoint(position, Quaternion.LookRotation(forward, up), scale), domain, kind, look),
                _scarabRoadRoot, trail, owner, admitAuthoredScale: true);
        }

        void LayScarabRoad(ScarabRallyLap lap, Vector3 centre)
        {
            if (!scarabRuinPrismPrefab)
            {
                CSDebug.LogWarning("[Scarab Rally] no prism prefab on the controller - the road is not laid.");
                return;
            }
            ScarabRallyRoad.Lay(lap, _roadParts, _roadWalls);
            for (int i = 0; i < _roadWalls.Count; i++)
            {
                var w = _roadWalls[i];
                _roadWalls[i] = new ScarabRallyWall(w.Centre + centre, w.Axis, w.Up, w.Side, w.Overlap, w.Outer, w.HalfHeight, w.Sample);
            }
            var trail = new Trail();
            foreach (var part in _roadParts)
                _roadPrisms.Add(LayScarabPrism(part.Position + centre, part.Forward, part.Up, part.Scale, part.Domain,
                                               part.Kind, trail, ScarabRoadOwnerId));
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Scarab Rally] road at intensity {Intensity}: {_roadPrisms.Count} prisms, {_roadWalls.Count} juke walls, " +
                $"lap {lap.Length:F0} u ({(lap.TrackForge ? "Track Forge" : "circuit")}).");
        }

        void LayScarabScenery(ScarabRallyLap lap, Vector3 centre)
        {
            if (!scarabRuinPrismPrefab) return;
            // The ruins stand in world space; the scenery is laid out in the cell's.
            var ruins = new List<SpearlineRuinPart>(_scarabRuinParts.Count);
            foreach (var r in _scarabRuinParts)
                ruins.Add(new SpearlineRuinPart(r.Position - centre, r.Forward, r.Up, r.Scale, r.Leg));
            // With the look, the pieces keep Skim Race's colours and the paint tints them; without, they are recoloured.
            var look = ResolveSceneryLook();
            int pieces = ScarabRallyScenery.Lay(lap, ruins, _scarabRuinLaid, _sceneryParts, recolour: look == PrismLook.Domain);
            var trail = new Trail();
            foreach (var part in _sceneryParts)
                _sceneryPrisms.Add(LayScarabPrism(part.Position + centre, part.Forward, part.Up, part.Scale, part.Domain,
                                                  part.Kind, trail, ScarabSceneryOwnerId, look));
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Scarab Rally] scenery at intensity {Intensity}: {_sceneryPrisms.Count} prisms in {pieces} pieces.");
        }

        void ClearScarabRoad()
        {
            ReleaseScarabPrisms(_roadPrisms, ScarabRoadOwnerId);
            ReleaseScarabPrisms(_sceneryPrisms, ScarabSceneryOwnerId);
            _roadParts.Clear();
            _roadWalls.Clear();
            _sceneryParts.Clear();
            if (_scarabRoadRoot) Destroy(_scarabRoadRoot.gameObject);
            _scarabRoadRoot = null;
        }

        /// <summary>Only prisms that are still this owner's: a broken one went back to the pool and may be anyone's now.</summary>
        static void ReleaseScarabPrisms(List<Prism> prisms, string owner)
        {
            for (int i = 0; i < prisms.Count; i++)
            {
                var prism = prisms[i];
                if (prism && prism.ownerID == owner && !EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
            }
            prisms.Clear();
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
        void LayScarabRuins(ScarabRallyLap lap, Vector3 centre)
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
            // Spearline keeps its own guess of the flown line clear; the road is where this race is flown.
            if (lap != null) ScarabRallyScenery.KeepRuinsOffTheRoad(lap, centre, _scarabRuinParts, _scarabRuinLaid);

            // The ordinal of each ruin along the chain picks its colour, so neighbours differ whichever legs stand.
            var trail = new Trail();
            var ruinLook = ResolveSceneryLook();
            int ruin = -1, lastLeg = -1;
            for (int i = 0; i < _scarabRuinParts.Count; i++)
            {
                if (!_scarabRuinLaid[i]) continue;
                var part = _scarabRuinParts[i];
                if (part.Leg != lastLeg) { lastLeg = part.Leg; ruin++; }
                LayPrism(new PrismLay(new SpawnPoint(part.Position, Quaternion.LookRotation(part.Forward, part.Up), part.Scale),
                                      ScarabRuinDomain(ruin), PrismKind.Plain, ruinLook),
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
            ClearScarabRoad();
            ClearScarabRuins();
            base.OnNetworkDespawn();
        }

        /// <summary>The Scarab AI holds full throttle and steers. A juke wall across its line is a juke across the road
        /// (<see cref="ScarabRallyRoad.DodgeShove"/>), and a mouth off its line at I3 was a lift or a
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
                Vector3 at = vessel.Transform.position, velocity = status.Course * status.Speed;
                // A wall first: it is nearer than the ring, and a hull that meets a live slab loses its petals.
                if (ScarabRallyRoad.DodgeShove(at, velocity, _roadWalls, aiWallJukeMinSeconds, aiWallJukeMaxSeconds,
                        aiWallJukeMargin, out var clear))
                    juke.TryAutopilotDash(clear);
                else if (ScarabRallyCourse.JukeShove(at, velocity, gate, aiJukeMinSeconds, aiJukeMaxSeconds, aiJukeMargin,
                             out var shove))
                    juke.TryAutopilotDash(shove);
            }
        }
    }
}
