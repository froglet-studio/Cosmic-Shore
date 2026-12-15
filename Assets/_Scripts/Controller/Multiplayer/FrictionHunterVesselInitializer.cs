using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Friction's hunter roster is a fixed, intensity-scaled adversary count (2/3/4/5
    /// Rhino hunters per the design doc) rather than the usual team-balancing AI
    /// backfill (which fills out human player counts). Hunters always join
    /// <see cref="Domains.Blue"/> — the "no specific team" sentinel — so they never
    /// count as an ally of any human domain, and AIPilot's same-domain skip in
    /// UpdatePlayerTarget naturally keeps them from targeting each other while still
    /// targeting every human player.
    ///
    /// Hunters are also placed away from the humans: the scene's four player spawn
    /// points sit on top of each other, so drawing hunter poses from that shared pool
    /// (as <see cref="GameDataSO.AddPlayer"/> does) parked the whole pack directly
    /// behind the player at the countdown. <see cref="OnAIPlayerInitialized"/> re-poses
    /// each hunter onto its own slot around the arena instead.
    ///
    /// <para>Beside the pack, every AI seat the launch panel holds is a Squirrel RACER on a real domain, dealt
    /// before the hunters. The base's <c>ConfigureAIPilot</c> hands each racer the Skim Race pilot
    /// (<see cref="SkimRaceAIDeployment"/> claims Friction's Squirrels), so the racers skim the ring for their
    /// domain's crystals exactly as Skim Race's AI do; the Rhinos keep the autopilot and the hunter pilot.</para>
    /// </summary>
    public class FrictionHunterVesselInitializer : ServerPlayerVesselInitializerWithAI
    {
        [Header("Friction Hunter Scaling")]
        [Tooltip("The hull every hunter spawns in. Deliberately exempt from the card's Vessels " +
                 "list — that list is the human's skim hull (Squirrel), and the hunters are the " +
                 "mode's adversary, not its roster.")]
        [SerializeField]
        VesselClassType hunterVesselClass = VesselClassType.Rhino;

        [SerializeField]
        int[] hunterCountByIntensity = { 2, 3, 4, 5 };

        [SerializeField]
        float[] hunterSkillByIntensity = { 0f, 0.34f, 0.67f, 1f };

        [Tooltip("CHARGE each hunter is seeded with, per intensity (0-10). This is what makes a catch " +
                 "COST anything: the Rhino's gore (RhinoGoreSpeed) needs a ram of 150 u/s at Charge 0 " +
                 "falling to 50 u/s at Charge 10, and below it the contact is neither scored nor robbed. " +
                 "A hunter never collects a crystal, so left at 0 it would sit at the 150 u/s bar — three " +
                 "times a Rhino's 50 u/s cruise — and run a Squirrel down for free, forever. Note the " +
                 "Rhino's own Charge-5 'Gore Steal' upgrade crosses over inside this curve: at 5 and " +
                 "above a catch TAKES the petals instead of spilling them as free crystals, so the low " +
                 "rungs sit under 5 deliberately. The CEILING on these numbers is the hunter's own top " +
                 "speed: its ramp fuel starts empty, so it tops out at the fumes ramp (125 u/s) until it " +
                 "ploughs some, and a rung asking for more than that can never be caught at all.")]
        [SerializeField]
        int[] hunterChargeByIntensity = { 3, 4, 7, 10 };

        [Header("Friction Hunter Placement")]
        [Tooltip("Optional scene-placed hunter spawn transforms. When set, hunters are " +
                 "assigned these in order and every field below is ignored. Leave empty " +
                 "to place hunters procedurally on a ring around the arena.")]
        [SerializeField]
        Transform[] hunterSpawnPoints;

        [Tooltip("Center the procedural hunter ring is built around. Leave empty to use " +
                 "the world origin, which is where the Friction crystal ring is centered.")]
        [SerializeField]
        Transform arenaCenter;

        [Tooltip("Radius of the procedural hunter ring, measured from the arena center.")]
        [SerializeField]
        float hunterRingRadius = 700f;

        [Tooltip("Hunters are fanned across this vertical band so they don't all sit in " +
                 "the same plane. Hunter 0 spawns at -spread, the last at +spread.")]
        [SerializeField]
        float hunterRingHeightSpread = 200f;

        [Tooltip("No hunter spawns closer to the human spawn cluster than this. The ring " +
                 "arc that would violate it is excluded before hunters are distributed, " +
                 "so raising this pushes the whole pack further around the arena.")]
        [SerializeField]
        float minDistanceFromPlayerSpawn = 900f;

        /// <summary>How many hunters this intensity fields. The pack, never the whole AI roster.</summary>
        int HunterCount
        {
            get
            {
                if (hunterCountByIntensity is not { Length: > 0 }) return 0;
                int intensity = Mathf.Clamp(gameData.SelectedIntensity.Value, 1, hunterCountByIntensity.Length);
                return Mathf.Max(0, hunterCountByIntensity[intensity - 1]);
            }
        }

        /// <summary>
        /// THE ROSTER IS THE RACERS PLUS THE PACK, and the racers used to be dropped on the floor.
        ///
        /// <para>This override returned the hunter count alone, so <c>RequestedAIBackfillCount</c> — every AI
        /// opponent the launch panel was asked for — was discarded at every intensity. The card authors
        /// MaxPlayers 4 and the panel offers both a player count and an AI difficulty
        /// (<c>AIDifficultyRules.IsOfferedFor</c> excludes only <c>Random</c>), so a host could add three AI,
        /// launch, and race alone: reported as "the AI opponents didn't load into the match on any Intensity".
        /// A control that silently does nothing is the defect here, not the count.</para>
        ///
        /// <para>Racers are dealt FIRST so the roster is [racers..., hunters...]: racer j is the base's seat j,
        /// which is the launch panel's AI seat j, so every per-seat list the base reads by seat index (the
        /// placement, the hull pick, the seat's own difficulty, which the Skim Race pilot's handicap is read from)
        /// lands on the racer it was picked for. Dealt the other way round, a racer read the list at
        /// <c>HunterCount + j</c> — past its end, so the match's default — and a hunter took the racer's pick.
        /// Every per-seat override below keys off this ordering, and this is the one place it is established.</para>
        /// </summary>
        protected override int ResolveAICount()
        {
            _seatsDealt = 0;
            _seatIsHunter = false;
            _racerCount = Mathf.Max(0, gameData.RequestedAIBackfillCount);

            // The three per-intensity curves are int[]/float[] authored in the SCENE, and a curve that arrives
            // EMPTY degrades to something that reads exactly like a bug already fixed twice here: no hunters at
            // all, or hunters whose gore can never reach its ram-speed gate. Unity writes an int[] as a packed
            // hex blob and a float[] as a YAML sequence, so a hand-authored curve in the wrong form deserializes
            // to nothing — silently. Say so once, naming the field, rather than quietly fielding a broken pack.
            if (!_curvesReported)
            {
                _curvesReported = true;   // once per scene load: this is an authoring fault, not a per-match one
                ReportEmptyCurve(hunterCountByIntensity is not { Length: > 0 }, nameof(hunterCountByIntensity),
                                 "no hunters will spawn at any intensity");
                ReportEmptyCurve(hunterChargeByIntensity is not { Length: > 0 }, nameof(hunterChargeByIntensity),
                                 "hunters stay at Charge 0, where the gore needs a 150 u/s ram and a catch costs nothing");
                ReportEmptyCurve(hunterSkillByIntensity is not { Length: > 0 }, nameof(hunterSkillByIntensity),
                                 "hunters fall back to the match's AI difficulty instead of the pack curve");
            }

            return _racerCount + HunterCount;
        }

        /// <summary>How many of this match's AI seats are Squirrel racers: the launch panel's AI seats, all of
        /// them. Fixed by <see cref="ResolveAICount"/> for the whole deal, since the seat kind is read from it.</summary>
        int _racerCount;

        /// <summary>Whether base seat <paramref name="seat"/> is a hunter: racers take seats 0..racerCount-1.</summary>
        public static bool IsHunterSeat(int seat, int racerCount) => seat >= Mathf.Max(0, racerCount);

        /// <summary>The stalking-ring slot of the hunter in base seat <paramref name="seat"/> (0..HunterCount-1).</summary>
        public static int HunterRingSlot(int seat, int racerCount) => Mathf.Max(0, seat - Mathf.Max(0, racerCount));

        bool _curvesReported;

        static void ReportEmptyCurve(bool empty, string field, string consequence)
        {
            if (!empty) return;
            CSDebug.LogError($"[FrictionHunterVesselInitializer] {field} is EMPTY on this scene's initializer, so " +
                             $"{consequence}. Re-author it in the Inspector: an int[] hand-written as a YAML " +
                             "sequence does not deserialize (Unity packs int arrays as a hex blob).");
        }

        /// <summary>
        /// Blue for a hunter seat (the "no team" sentinel, which is what keeps AIPilot's same-domain skip from
        /// making hunters ignore each other's prey); for a racer, the domain the host PLACED it on, else a
        /// balanced playable one — so a racer is a rival that actually scores against the humans through
        /// <c>FrictionScoringRuleSO</c>'s domain sums, and is prey the pack will chase like any other non-hunter.
        ///
        /// <para>The placement lookup is here rather than in the base because
        /// <see cref="HonorsPlacedAIDomains"/> is off for this mode — it has to be, or a placement lands on a
        /// HUNTER and the autopilot's same-domain skip leaves the pack never chasing anyone. But off in the base
        /// means off for the racers too, and a racer the host put on Ruby would silently get a balanced pick:
        /// the same dead-control defect as the dropped count above, one layer down. So hunters ignore placements
        /// and racers honour them, which is what the host asked for in both cases. A placed domain is returned
        /// AS GIVEN, never re-balanced — the base's own note on this is that quietly moving a seat off Gold in a
        /// two-domain lobby is the "cannot add to gold" playtest defect.</para>
        /// </summary>
        protected override Domains ResolveAIDomain(Dictionary<Domains, int> totalCounts, Dictionary<Domains, int> humanCounts)
        {
            // The seat index the base does not pass, and THE SEAT'S KIND recorded for the two overrides below.
            // The base asks the DOMAIN first and the hull second — by its own design ("which kind of seat this
            // is is a question about the domain") — and reads the skill inside the same seat's ConfigureAIPilot,
            // so this is one field handed along one iteration, never across seats. It exists only because those
            // two virtuals take no seat index; if the base ever passes one, read it there and delete this.
            int seat = _seatsDealt++;
            _seatIsHunter = IsHunterSeat(seat, _racerCount);
            if (_seatIsHunter) return Domains.Blue;

            // Racers are dealt first, so racer j IS seat j and reads placement j. Through the base's own pure helper,
            // so the bounds and the Blue-means-unset rule are not restated here.
            var placed = PlacedAIDomain(honorsPlacements: true, gameData.RequestedAIDomains, seat);
            return placed != Domains.Blue ? placed : GetBalancedDomain(totalCounts, humanCounts);
        }

        int _seatsDealt;

        /// <summary>
        /// Is the seat the base is mid-way through dealing a hunter? Set by <see cref="ResolveAIDomain"/>, read by
        /// the hull and skill overrides the base asks later in the SAME iteration.
        ///
        /// <para>ONE PATH BYPASSES IT: the base's Maelstrom seat replay takes a recorded name and domain and never
        /// asks <see cref="ResolveAIDomain"/>, so this would hold the previous seat's answer. Unreachable today —
        /// Friction is not in the Maelstrom pool — but adding it there needs the seat index threaded through those
        /// two virtuals first, not this flag trusted.</para>
        /// </summary>
        bool _seatIsHunter;

        // Every hunter is Blue, whatever the launch panel placed: a placement put the first hunters on the human's own
        // domain, where the autopilot's same-domain skip left them never chasing anyone, at every intensity.
        protected override bool HonorsPlacedAIDomains => false;

        /// <summary>
        /// The hunter curve for a hunter, and NULL for a racer — null meaning "no override", so a racer flies at
        /// the difficulty the launch panel picked for its seat like an AI opponent in any other mode. Forcing the
        /// pack's curve onto a racer would make the host's difficulty choice do nothing.
        /// </summary>
        protected override float? ResolveAISkillOverride()
        {
            if (!_seatIsHunter) return null;
            if (hunterSkillByIntensity is not { Length: > 0 }) return null;
            int intensity = Mathf.Clamp(gameData.SelectedIntensity.Value, 1, hunterSkillByIntensity.Length);
            return Mathf.Clamp01(hunterSkillByIntensity[intensity - 1]);
        }

        /// <summary>
        /// Hunters bypass the game-vessel clamp. ArcadeGameFriction.asset authors Squirrel alone
        /// (the skim hull the human flies), and the base's default folds any AI class into that
        /// list — which turned the authored Rhino templates into a pack of Squirrels the moment
        /// the clamp landed. The hunter hull is a property of the MODE, so it is stated here once
        /// rather than trusted to the scene's per-slot templates (which the base would also
        /// fall back to a captain roll for, past the authored count).
        /// </summary>
        protected override VesselClassType ResolveAIVesselType(VesselClassType resolved) =>
            _seatIsHunter ? hunterVesselClass : resolved;

        /// <summary>
        /// Tag HUNTERS only, and the spawned instance only — the shared Rhino vessel prefab asset stays
        /// untouched, so human Rhino players in every other mode are unaffected. The tag is what
        /// <see cref="FrictionController"/> reads to tell a hunter's scored gore from any other contact, and
        /// what the pack reads to skip its own: tagging a RACER would make it invisible to the hunters and
        /// exempt from the catch penalty, i.e. a free win. Read off the replicated domain rather than the
        /// seat flag because the base sets <c>NetDomain</c> before this hook, so it needs no handed state.
        /// </summary>
        protected override void OnAIVesselSpawned(NetworkObject aiVesselNO, Player aiPlayer)
        {
            if (aiPlayer.NetDomain.Value != Domains.Blue) return;

            if (!aiVesselNO.gameObject.TryGetComponent<FrictionHunterTag>(out _))
                aiVesselNO.gameObject.AddComponent<FrictionHunterTag>();
        }

        /// <summary>
        /// Overwrites the pose <see cref="GameDataSO.AddPlayer"/> just drew from the
        /// human spawn pool. Runs on the server only (the whole AI spawn path is
        /// server-side); <see cref="IVessel.SetPose"/> replicates the result to every
        /// client via VesselController.SetPose_ClientRpc.
        ///
        /// <para>HUNTERS ONLY. A racer KEEPS the pose it drew, because it starts the race with the party it is
        /// racing — scattering it onto the hunters' stalking ring would put a rival a thousand units from the
        /// first crystal. The ring is indexed by HUNTER, not by seat: racers are dealt first
        /// (<see cref="ResolveAICount"/>), so a hunter's ring slot is its seat minus the racer count, and the slot
        /// COUNT must be the pack's size and not the whole roster's or the pack spreads around an arc sized for
        /// the racers too.</para>
        /// </summary>
        protected override void OnAIPlayerInitialized(Player aiPlayer, int aiIndex, int aiCount)
        {
            if (aiPlayer.Vessel == null)
            {
                CSDebug.LogWarning($"[FrictionHunterVesselInitializer] AI seat {aiIndex} has no vessel to place.");
                return;
            }

            if (aiPlayer.NetDomain.Value != Domains.Blue) return;

            aiPlayer.Vessel.SetPose(ResolveHunterPose(HunterRingSlot(aiIndex, _racerCount), HunterCount));
            SeedHunterCharge(aiPlayer);
        }

        /// <summary>
        /// Gives the hunter the Charge its gore is priced in. This is the hunter PILOT's loadout, not a
        /// change to the Rhino's kit: the gore's threshold is the hull's own authored Charge curve, and
        /// every pilot carries element levels — Friction's humans raise theirs by collecting crystals,
        /// and a hunter, which collects nothing, would otherwise fly the whole run at Charge 0. Seeding
        /// it is the same category of decision as the hunter count and skill, so the "a game mode never
        /// changes the vessel" rule holds: nothing here touches what the gore DOES.
        /// </summary>
        void SeedHunterCharge(Player aiPlayer)
        {
            if (hunterChargeByIntensity is not { Length: > 0 }) return;

            var resources = aiPlayer.Vessel?.VesselStatus?.ResourceSystem;
            if (resources == null)
            {
                CSDebug.LogWarning($"[FrictionHunterVesselInitializer] Hunter '{aiPlayer.Name}' has no " +
                                   "ResourceSystem — its gore will stay at the Charge-0 ram speed.");
                return;
            }

            int intensity = Mathf.Clamp(gameData.SelectedIntensity.Value, 1, hunterChargeByIntensity.Length);
            int charge = Mathf.Clamp(hunterChargeByIntensity[intensity - 1], 0, 10);

            // SetElementLevel takes the NORMALIZED level, where 1 is level 10 (ResourceSystem.ToLevel
            // is floor(normalized * 10)).
            resources.SetElementLevel(Element.Charge, charge / 10f);
        }

        Pose ResolveHunterPose(int hunterIndex, int hunterCount)
        {
            if (hunterSpawnPoints is { Length: > 0 })
            {
                var point = hunterSpawnPoints[hunterIndex % hunterSpawnPoints.Length];
                return new Pose(point.position, point.rotation);
            }

            Vector3 center = arenaCenter ? arenaCenter.position : Vector3.zero;
            Vector3 position = ResolveRingPosition(center, hunterIndex, hunterCount);

            // Face the arena center so hunters converge on the play space once they wake,
            // rather than starting nose-out and having to turn around.
            Vector3 inward = center - position;
            Quaternion rotation = inward.sqrMagnitude > float.Epsilon
                ? Quaternion.LookRotation(inward.normalized, Vector3.up)
                : Quaternion.identity;

            return new Pose(position, rotation);
        }

        /// <summary>
        /// Spreads hunters evenly around the ring, but only across the arc that clears
        /// <see cref="minDistanceFromPlayerSpawn"/> from the human spawn cluster. The
        /// excluded wedge is derived from the chord length, so the guarantee holds for
        /// any radius / hunter count combination rather than depending on hand-tuned
        /// angles. Distribution is deterministic — same inputs, same layout on every
        /// machine, no shared RNG seed needed.
        /// </summary>
        Vector3 ResolveRingPosition(Vector3 center, int hunterIndex, int hunterCount)
        {
            float radius = Mathf.Max(1f, hunterRingRadius);
            Vector3 playerAnchor = ResolvePlayerSpawnAnchor(center);

            Vector3 anchorOffset = playerAnchor - center;
            Vector2 anchorFlat = new(anchorOffset.x, anchorOffset.z);
            float anchorAngle = anchorFlat.sqrMagnitude > float.Epsilon
                ? Mathf.Atan2(anchorFlat.y, anchorFlat.x)
                : 0f;

            // Half-angle of the wedge whose chord equals the requested clearance.
            // Clamped so an unreachable clearance degrades to "put them opposite the
            // players" instead of collapsing the usable arc to nothing.
            float halfWedge = 2f * Mathf.Asin(Mathf.Clamp(minDistanceFromPlayerSpawn / (2f * radius), 0f, 0.95f));
            float usableArc = 2f * Mathf.PI - 2f * halfWedge;

            int count = Mathf.Max(1, hunterCount);
            float angle = anchorAngle + halfWedge + (hunterIndex + 0.5f) * (usableArc / count);

            float height = count == 1
                ? 0f
                : Mathf.Lerp(-hunterRingHeightSpread, hunterRingHeightSpread, hunterIndex / (float)(count - 1));

            return center
                   + new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * radius
                   + Vector3.up * height;
        }

        /// <summary>
        /// The point hunters keep their distance from: the centroid of the scene's
        /// player spawn poses. Read from <see cref="GameDataSO.SpawnPoses"/> rather than
        /// live human vessels because hunters spawn before the base class processes any
        /// human player, so no human vessel exists yet.
        /// </summary>
        Vector3 ResolvePlayerSpawnAnchor(Vector3 fallbackCenter)
        {
            var poses = gameData.SpawnPoses;
            if (poses == null || poses.Length == 0)
                return fallbackCenter + Vector3.forward;

            Vector3 sum = Vector3.zero;
            foreach (var pose in poses)
                sum += pose.position;

            return sum / poses.Length;
        }
    }
}
