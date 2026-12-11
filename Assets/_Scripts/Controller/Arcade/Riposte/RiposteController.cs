using System.Collections.Generic;
using System.Text;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Riposte - the Swordfish's CHARGE game (RIPOSTE.md): a sword duel in Jackstraw's 0G heap of pick-up sticks (the
    /// same four cells, <see cref="SpawnableJackstraw"/>). A STRIKE - the Swordfish's sword reaching a rival hull - is one
    /// point, and the first DOMAIN to the target wins (golf-timed).
    ///
    /// <para><b>Why the heap, for this hull.</b> A sword hit lands only while the Swordfish is FASTER than its victim
    /// (<c>VesselCombatHitBySword</c>, BROADSIDE.md section 3), the Swordfish's speed is its ramp, which winds up only on
    /// a straight line, and the ramp runs on what the bill slices. The sticks are the fuel and they break straight
    /// lines. The blade cuts a plain stick and the hull rams one for free, so a pilot cuts a lane to wind up in; the
    /// shielded knots take two strokes, the red tips debuff a hull that rams them, and the I4 ironwood binds a blade
    /// that is not energized (Shield Breaker, Space 5, pops it). Charge is the Swordfish's PvP card: x1 -> x2.5 petals
    /// a hit, and at Charge 5 Sword Steal pockets them.</para>
    ///
    /// <para><b>Reused from Jackstraw:</b> the crystals in the clearings (a silenced pilot refuels there), the server
    /// winner, the snapshot and the replay. <b>Riposte's own:</b> its AI pilots (<see cref="RiposteDuelist"/>: cut for
    /// fuel, charge through a rival, run out, turn back in), its settings asset, rule words, target and hint.
    /// SWORDFISH-ONLY is enforced by the card's Vessels list.</para>
    ///
    /// <para><b>What a strike does, and how the game says it (2026-12-01).</b> A scored sword hit SILENCES its victim
    /// (<see cref="VesselSilence"/>, the fleet rule: 3.2 s a Strike, 8 s at most): their own sword lands on nobody and
    /// cuts only their own team's prisms until it runs out, and they still fly and collect. That is Garrett's Charge lesson ("the vessel
    /// loses its charge and space abilities momentarily"), so the first time the local pilot is struck the mode tells
    /// them (<see cref="GameToastSituation.RiposteStruck"/>, authored). From I3 the team's Charge crystals float in
    /// the refuel clearings, lane mouths first (<see cref="CollectLadderCrystalPoints"/>), where a struck pilot runs to. One record line a
    /// match goes to the ArcadeMatch log channel (<see cref="LogMatchRecord"/>).</para>
    /// </summary>
    public class RiposteController : JackstrawController, IAIPilotArming
    {
        readonly RiposteDuelist _duelist = new();
        readonly List<RiposteLanes.Line> _lanes = new(), _rails = new();

        readonly List<SpawnableJackstraw.Clearing> _ladderClearings = new();
        readonly Dictionary<string, VesselSilence.Tally> _tallyAtStart = new();
        bool _struckPosted, _recordLogged;

        protected override GameToastSituation HintSituation => GameToastSituation.RiposteHint;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            _struckPosted = false;
            _recordLogged = false;
            VesselSilence.VesselSilenced += OnVesselSilenced;
            gameData.OnMiniGameEnd.OnRaised += LogMatchRecord;
        }

        public override void OnNetworkDespawn()
        {
            VesselSilence.VesselSilenced -= OnVesselSilenced;
            gameData.OnMiniGameEnd.OnRaised -= LogMatchRecord;
            base.OnNetworkDespawn();
        }

        protected override void OnCountdownTimerEnded()
        {
            // Every peer: what the silence tallies read as this match starts, so the record line counts this match only.
            _tallyAtStart.Clear();
            foreach (var pair in VesselSilence.Tallies) _tallyAtStart[pair.Key] = pair.Value;
            _struckPosted = false;
            _recordLogged = false;
            base.OnCountdownTimerEnded();
        }

        // ── The strike, told to the pilot it lands on ──

        /// <summary>Once a match, the first time the LOCAL human pilot is silenced by a strike: say what it took and
        /// where to go. {0} = the seconds of silence left, rounded up. Local only, nothing replicated.</summary>
        void OnVesselSilenced(IVesselStatus status)
        {
            if (_struckPosted || status == null || gameData == null || !gameData.IsTurnRunning) return;
            if (!status.IsLocalUser || status.AutoPilotEnabled) return;
            _struckPosted = true;
            int seconds = Mathf.CeilToInt(VesselSilence.RemainingSeconds(status.PlayerName));
            var local = gameData.LocalPlayer;
            GameToastAPI.Post(GameToastSituation.RiposteStruck, local != null ? local.Domain : Domains.Blue,
                              seconds.ToString());
        }

        // ── The I3 team crystals: at the lane mouths, not through the whole cell ──

        /// <summary>
        /// The standard ladder's I3 rung gives every team its own Charge crystals (<see cref="ElementLadderCrystals"/>).
        /// The platform default scatters them between the nucleus and 0.8 of the membrane; this cell has no nucleus and
        /// a 1,200 u membrane round a 600-700 u heap, so by volume 76% (I3) and 61% (I4) of them landed in the empty
        /// water outside the heap (RIPOSTE.md section 4a). Here each one floats in a refuel clearing, lane mouths first
        /// (<see cref="RiposteYard.TeamCrystalClearing"/>, <see cref="RiposteYard.TeamCrystalPoint"/>): the place a
        /// struck pilot already runs to. In an arena that is not the Lists the default stands.
        /// </summary>
        public override void CollectLadderCrystalPoints(Domains team, int count, System.Random rng, List<Vector3> into)
        {
            var yard = Heap() as SpawnableRiposteYard;
            _ladderClearings.Clear();
            if (yard) yard.CollectClearings(_ladderClearings);
            // The centre clearing is listed first when the arena has one (SpawnableJackstraw.CollectClearings).
            int first = _ladderClearings.Count > 0 && _ladderClearings[0].Centre == Vector3.zero ? 1 : 0;
            int ring = _ladderClearings.Count - first;
            if (!yard || ring <= 0)
            {
                base.CollectLadderCrystalPoints(team, count, rng, into);
                return;
            }

            float scale = yard.transform.lossyScale.x;
            for (int i = 0; i < count; i++)
            {
                var clearing = _ladderClearings[first + RiposteYard.TeamCrystalClearing(i, ring)];
                float u = (float)rng.NextDouble(), v = (float)rng.NextDouble(), w = (float)rng.NextDouble();
                into.Add(RiposteYard.TeamCrystalPoint(yard.transform.TransformPoint(clearing.Centre),
                                                      clearing.Radius * scale, u, v, w));
            }
        }

        // ── One record line a match (the ArcadeMatch log channel, off by default) ──

        /// <summary>
        /// What this machine saw of the match, one line: per pilot the strikes landed and the score, the scored hits
        /// taken and the silences that began (<see cref="VesselSilence.Tallies"/>, this match only), the petals those
        /// hits took, crystals collected, and the Charge and Space levels held at the end. Raised on every peer when
        /// the match ends. The tallies are per machine: the server's line is the whole match, a client's holds only
        /// the hits it decided or was told of.
        /// </summary>
        void LogMatchRecord()
        {
            if (_recordLogged || !CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;
            _recordLogged = true;

            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 0;
            var line = new StringBuilder(256);
            line.Append("[Riposte] record I").Append(intensity)
                .Append(" seconds=").Append((Time.time - gameData.TurnStartTime).ToString("0.0"))
                .Append(" winner=").Append(gameData.WinnerDomain);

            var stats = gameData.RoundStatsList;
            var players = gameData.Players;
            for (int i = 0; stats != null && i < stats.Count; i++)
            {
                var s = stats[i];
                if (s == null) continue;
                VesselSilence.Tallies.TryGetValue(s.Name, out var now);
                _tallyAtStart.TryGetValue(s.Name, out var then);

                int charge = -1, space = -1;
                for (int p = 0; players != null && p < players.Count; p++)
                {
                    var pl = players[p];
                    if (pl == null || pl.Name != s.Name || pl.Vessel == null) continue;
                    var resources = pl.Vessel.VesselStatus?.ResourceSystem;
                    if (!resources) continue;
                    charge = resources.GetLevel(Element.Charge);
                    space = resources.GetLevel(Element.Space);
                }

                line.Append(" | ").Append(s.Name).Append(' ').Append(s.Domain)
                    .Append(" strikes=").Append(s.StrikeHitsLanded)
                    .Append(" points=").Append(s.CombatPoints)
                    .Append(" hitsTaken=").Append(now.Hits - then.Hits)
                    .Append(" silences=").Append(now.Silences - then.Silences)
                    .Append(" petalsLost=").Append(now.Petals - then.Petals)
                    .Append(" crystals=").Append(s.ElementalCrystalsCollected)
                    .Append(" omni=").Append(s.OmniCrystalsCollected)
                    .Append(" charge=").Append(charge)
                    .Append(" space=").Append(space);
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, line.ToString());
        }

        protected override void ArmAI()
        {
            if (Settings is not RiposteSettingsSO duel)
            {
                CSDebug.LogWarning("[RiposteController] the settings asset is not a RiposteSettingsSO; the AI seats " +
                                   "fly Jackstraw's hunters. Re-run Tools/Build/author_riposte_assets.py.");
                base.ArmAI();
                return;
            }
            var heap = Heap();
            float radius = heap ? heap.HeapRadius * heap.transform.lossyScale.x : 0f;
            _lanes.Clear();
            _rails.Clear();
            float centreClearing = 0f;
            if (heap is SpawnableRiposteYard yard)
            {
                // The arena answers in its own space: hand the pilots world lines.
                yard.CollectLines(_lanes, _rails);
                ToWorld(_lanes, yard.transform);
                ToWorld(_rails, yard.transform);
                if (_lanes.Count > 0) centreClearing = (_lanes[0].A - ArenaCentre).magnitude;
            }
            _duelist.Arm(gameData, duel, ArenaCentre, radius, NearestLiveCrystal, _lanes, _rails, centreClearing);
        }

        static void ToWorld(List<RiposteLanes.Line> lines, Transform arena)
        {
            for (int i = 0; i < lines.Count; i++)
                lines[i] = new RiposteLanes.Line(arena.TransformPoint(lines[i].A), arena.TransformPoint(lines[i].B));
        }

        /// <summary>A human's hull handed to the AI mid-match (PilotControl's AI-flies toggle, an idle guest the server
        /// adopted) duels as a seat does (<see cref="RiposteDuelist.ArmOne"/>). Server only; false before the countdown
        /// has armed the duelists.</summary>
        public bool ArmAIPilot(IPlayer player) => IsServer && _duelist.ArmOne(player);

        protected override void DisarmAI()
        {
            _duelist.Disarm();
            base.DisarmAI();
        }

        protected override bool AIArmed => _duelist.IsArmed || base.AIArmed;

        protected override void TickAI()
        {
            if (_duelist.IsArmed) _duelist.Tick();
            else base.TickAI();
        }
    }
}
