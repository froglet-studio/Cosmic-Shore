using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// <b>A seat change mid-voyage moves the voyage's books with it</b> (Shombith, 2026-12-03: "When I switch my seats in
    /// the game and lets say go from squirrel to sparrow then a lot of bugs happen the teleporting stuff happens and it is
    /// kinda weird all the AIs they keep flying weird still").
    ///
    /// <para>The voyage scene is freestyle to <see cref="CrewStations"/> (its spawner raises <c>MenuLive</c>), so the
    /// D-pad / two-finger swap exchanges hulls with an AI wingmate (<see cref="PilotSwap.ApplyLocal"/>). A run kept its
    /// wingmates as the hulls it SPAWNED, so after a swap:</para>
    /// <list type="bullet">
    /// <item>the hull the person took was still a wingmate: its escort role kept pressing that hull's abilities under the
    /// person's thumbs, and the leash check set it back down beside the Ark whenever the person flew past the leash
    /// (the teleport);</item>
    /// <item>the hull the person left had no seat at all: no escort role, no errand, no formation slot, no leash; it flew
    /// the freestyle companion AI and steered by the hook it took from the other hull (<see cref="AIPilot.TakeModeHooksFrom"/>);</item>
    /// <item>the person's seat stayed the first one, so a stray recall put them in the old hull's slot.</item>
    /// </list>
    ///
    /// <para><b>The rule: the seat belongs to the hull, the AI follows whoever leaves.</b> Every squad hull this machine
    /// knows keeps the seat it sailed in (<see cref="Note"/>). Each frame <see cref="Tick"/> reads who flies each one:
    /// a wingmate a person now flies stands down (its escort pilot is removed, it leaves the wingmate list), and a squad
    /// hull an AI now flies is a wingmate again, armed for its own seat. The person's seat becomes the seat of the hull
    /// they fly (<see cref="SquadDeployment.MoveMe"/>). Nothing is set down, so no hull moves at the swap.</para>
    /// </summary>
    public sealed class VoyageSeatSwaps
    {
        readonly Dictionary<IVesselStatus, int> _hullSeat = new();
        readonly List<IVesselStatus> _dead = new();
        IVesselStatus _lastLocal;
        int _localSeat = -1;

        /// <summary>The seat the local person flies now: the seat of the hull they are in, else <paramref name="fallback"/>
        /// (the squad's own pick, before anything moved).</summary>
        public int LocalSeat(int fallback) => _localSeat >= 0 ? _localSeat : fallback;

        public void Clear()
        {
            _hullSeat.Clear();
            _lastLocal = null;
            _localSeat = -1;
        }

        /// <summary>Record that <paramref name="hull"/> sails in <paramref name="seat"/> (a wingmate as it is released).</summary>
        public void Note(IVesselStatus hull, int seat)
        {
            if (hull != null && seat >= 0) _hullSeat[hull] = seat;
        }

        /// <summary>
        /// Who flies which squad hull, read once a frame.
        /// <paramref name="local"/> is the hull the local person flies; <paramref name="mySeat"/> the seat they sailed in.
        /// <paramref name="adoptAI"/> is true only on the machine that flies the AI (the server): a hull a person left is
        /// armed there. <paramref name="standDown"/> takes the escort off a hull a person now flies;
        /// <paramref name="escort"/> arms one an AI now flies, for its seat.
        /// </summary>
        public void Tick(IVesselStatus local, int mySeat, List<IVessel> wingmates, bool adoptAI,
                         Action<IVesselStatus> standDown, Action<IVessel, int> escort)
        {
            // The person's own seat follows the hull under them.
            if (local != null && local != _lastLocal)
            {
                if (_lastLocal == null)
                {
                    if (!_hullSeat.ContainsKey(local)) _hullSeat[local] = mySeat;
                    _localSeat = _hullSeat[local];
                }
                else if (_hullSeat.TryGetValue(local, out int seat))
                {
                    _localSeat = seat;
                    SquadDeployment.MoveMe(seat);
                    CSDebug.LogVerbose(CSLogChannel.ToyBox,
                        $"[VoyageSeats] The pilot took seat {seat + 1} ({local.VesselType}).");
                }
                _lastLocal = local;
            }

            // A wingmate a person now flies is no longer a wingmate: no role pressing their abilities, no leash.
            for (int i = wingmates.Count - 1; i >= 0; i--)
            {
                var status = Alive(wingmates[i]);
                if (status == null || AiFlies(status) != false) continue;
                wingmates.RemoveAt(i);
                standDown?.Invoke(status);
                CSDebug.LogVerbose(CSLogChannel.ToyBox,
                    $"[VoyageSeats] {status.VesselType} is flown by a person now - it stands down as a wingmate.");
            }

            if (!adoptAI || escort == null) return;

            // A squad hull an AI now flies (the one a person left) is a wingmate for its own seat.
            _dead.Clear();
            foreach (var kv in _hullSeat)
            {
                var status = kv.Key;
                if (status is UnityEngine.Object o && !o) { _dead.Add(status); continue; }
                if (status?.Vessel == null || AiFlies(status) != true || Holds(wingmates, status)) continue;
                wingmates.Add(status.Vessel);
                SquadDeployment.Seat(status, kv.Value);
                escort(status.Vessel, kv.Value);
                CSDebug.LogVerbose(CSLogChannel.ToyBox,
                    $"[VoyageSeats] {status.VesselType} was left to the AI - it flies seat {kv.Value + 1} as a wingmate.");
            }
            for (int i = 0; i < _dead.Count; i++) _hullSeat.Remove(_dead[i]);
        }

        /// <summary>True when an AI flies the hull, false when a person does, null while it has no pilot yet (a hull just
        /// released, before its Player is bound): an unknown pilot is never a reason to move a hull between the lists.</summary>
        public static bool? AiFlies(IVesselStatus status)
        {
            var player = status?.Player;
            if (player is Player p)
            {
                if (!p) return null;
                return p.IsSpawned ? p.NetIsAI.Value : p.IsInitializedAsAI;
            }
            return player == null ? null : player.IsInitializedAsAI;
        }

        static bool Holds(List<IVessel> wingmates, IVesselStatus status)
        {
            for (int i = 0; i < wingmates.Count; i++)
                if (Alive(wingmates[i]) == status) return true;
            return false;
        }

        static IVesselStatus Alive(IVessel vessel)
        {
            if (vessel == null) return null;
            if (vessel is UnityEngine.Object uo && !uo) return null;
            return vessel.VesselStatus;
        }
    }
}
