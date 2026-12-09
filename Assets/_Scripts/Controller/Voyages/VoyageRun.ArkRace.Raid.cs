using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's raid war (Shombith's pick, 2026-12-07, plan page "What makes the race fun?": "Let's do raid war").
    /// The lanes run close (<see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceLaneSpread"/>), hull is speed
    /// (<see cref="VoyageArkRacePlan.PaceAtOutLine"/>), and every plate a hit breaks stays broken (<see cref="ArkStrikes"/>)
    /// until the Ark's squad banks crystals, which grow plates back
    /// (<see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceRepairPerCrystal"/>). Each rival crew splits: raiders go for
    /// your pilots and your Ark (<see cref="CrewHunting"/>, <see cref="CrewRaidingArk"/>), guards fly at your pilots who
    /// come near their own Ark (<see cref="CrewGuarding"/>).
    /// </summary>
    public sealed partial class VoyageRun
    {
        readonly int[] _raceRepairsGiven = new int[ArkRaceRoutes.Arks];

        /// <summary>Every crystal an Ark's squad has banked past those already paid for grows her broken plates back.</summary>
        void TickRaceRepairs()
        {
            int per = _def.RaceRepairPerCrystal;
            if (per <= 0) return;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var ark = _raceArks[i];
                var e = _arkRace.Arks[i];
                if (!ark || e.Out) continue;
                if (e.Hold <= _raceRepairsGiven[i]) continue;
                // One crystal's repairs a frame, so a big bank regrows over a few frames instead of in one.
                _raceRepairsGiven[i]++;
                for (int k = 0; k < per; k++)
                    if (!ark.RepairOne()) break;
            }
        }

        /// <summary>
        /// Is rival crew vessel <paramref name="pilot"/> one of its crew's guards (a seat past its raiders) with one of the
        /// squad's pilots within <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrewGuardRange"/> of its own Ark's
        /// hull, out of the stops? <paramref name="prey"/> is the nearest such pilot to that Ark.
        /// </summary>
        bool CrewGuarding(int i, ArkEscortPilot pilot, out IVesselStatus prey)
        {
            prey = null;
            if (!pilot || !_def || _arkRace == null || !ArkRaceOn || _arkRace.State != VoyageArkRace.Phase.Racing) return false;
            if (_def.RaceCrewGuardRange <= 0f || pilot.Seat < _def.RaceCrewHunters || _arkRace.Safe(i)) return false;
            var ark = _raceArks[i];
            if (!ark) return false;
            float reach = _def.RaceCrewGuardRange + Mathf.Max(30f, HullHalfLength);
            float best = reach * reach;
            Nearer(LocalVessel(), ark.Position, ref best, ref prey);
            foreach (var (status, _) in OtherHumans()) Nearer(status, ark.Position, ref best, ref prey);
            return prey != null;
        }

        void ClearRaceRaid() => System.Array.Clear(_raceRepairsGiven, 0, _raceRepairsGiven.Length);
    }
}
