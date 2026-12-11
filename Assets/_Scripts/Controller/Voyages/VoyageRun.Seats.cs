using System;
using CosmicShore.Core;
using CosmicShore.Data;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Seat swaps mid-voyage (<see cref="VoyageSeatSwaps"/>; Shombith, 2026-12-03): the hull a person takes stops being a
    /// wingmate, the hull they leave becomes one for its own seat, and the person's seat (their formation slot, where a
    /// stray recall sets them down) is the seat of the hull they fly.
    /// </summary>
    public sealed partial class VoyageRun
    {
        readonly VoyageSeatSwaps _seatSwaps = new();
        Action<IVesselStatus> _standDownSeat;
        Action<IVessel, int> _escortSeat;

        /// <summary>The seat the pilot flies now: the squad's pick until a seat swap moves them.</summary>
        int LocalSeat => _seatSwaps.LocalSeat(_squad != null ? Mathf.Clamp(_squad.MySeat, 0, SavedSquad.SlotCount - 1) : 0);

        void TickSeatSwaps()
        {
            if (!_active || _squad == null) return;
            _standDownSeat ??= StandDownSeat;
            _escortSeat ??= Escort;
            var nm = NetworkManager.Singleton;
            _seatSwaps.Tick(LocalVessel(), Mathf.Clamp(_squad.MySeat, 0, SavedSquad.SlotCount - 1), _wingmates,
                adoptAI: nm != null && nm.IsServer, _standDownSeat, _escortSeat);
        }

        /// <summary>A person flies this hull now: its escort role lets go of it (no presses, no steering hook, no leash).</summary>
        void StandDownSeat(IVesselStatus status)
        {
            if (status is not Component c || !c || !c.TryGetComponent(out ArkEscortPilot pilot)) return;
            pilot.Errand = null;
            pilot.GoalOf = null;
            pilot.DutyOf = null;
            pilot.Disarm();
            _pilots.Remove(pilot);
            if (pilot == _introPilot) _introPilot = null;
            Destroy(pilot);
        }
    }
}
