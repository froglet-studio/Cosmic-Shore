using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Flies the seat of a Maelstrom pilot the host started without (atlas hole round.party 1; the hub's
    /// "Start without them", <see cref="MaelstromLobby.StartWithoutThem"/>). On the pilot's OWN machine, while a
    /// round's turn runs and their <see cref="Player.IsMaelstromStandIn"/> flag is up, their hull is handed to its
    /// AI pilot and their input is paused, for that game only.
    ///
    /// <para><b>On the owner's machine, because a hull is flown where it is owned.</b> The host's AIPilot steering
    /// its copy of a guest's hull is overwritten by the guest's machine (PilotControl records the two-player
    /// Switchback test, 2026-11-15), so the host only DECIDES (a replicated, server-written flag) and each machine
    /// acts on its own pilot. The hand-over is the game's own: the menu freestyle hand-back's input pause plus
    /// <see cref="IVessel.ToggleAIPilot"/>, configured for the mode the way a backfill bot is
    /// (<see cref="ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode"/>, and the Skim Race pilot in Skim Race
    /// and Regatta). Nothing new flies the hull; score follows the pilot, so their team keeps a full seat.</para>
    ///
    /// <para><b>Re-asserted, not one-shot.</b> The round's start unpauses the local human's input AFTER the turn starts
    /// (<c>MultiplayerMiniGameControllerBase.EnsureLocalHumanCanMove</c>), and a mode with several turns re-starts its
    /// players, so this checks each frame of a running turn and puts back whatever was undone. It costs one flag read
    /// a frame outside a stand-in round. The next scene load clears the flag (<see cref="Player.PrepareForNewScene"/>)
    /// and spawns a fresh hull, so the pilot is back in their own seat for the next game.</para>
    /// </summary>
    public sealed class MaelstromStandInPilot : MonoBehaviour
    {
        IVessel _handedHull;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            var go = new GameObject(nameof(MaelstromStandInPilot));
            DontDestroyOnLoad(go);
            go.AddComponent<MaelstromStandInPilot>();
        }

        void Update()
        {
            var tc = MaelstromController.Instance;
            if (tc == null || !tc.IsActive || tc.Phase != MaelstromPhase.InGame) { _handedHull = null; return; }

            var gameData = tc.GameData;
            if (gameData == null || !gameData.IsTurnRunning) return;
            if (gameData.LocalPlayer is not Player you || !you || you.IsInitializedAsAI || !you.IsMaelstromStandIn) return;
            if (you.Vessel is not Component hullObject || !hullObject) return;

            var hull = you.Vessel;
            var pilot = hull.VesselStatus.AIPilot;
            if (!pilot) return;

            bool flown = pilot.AutoPilotEnabled ||
                         (hullObject.TryGetComponent(out SkimRacePilot skim) && skim.FlyingForHuman);
            if (!flown) HandToAI(you, hull, hullObject.gameObject, pilot, gameData);

            // The round's start (and a mode's next turn) gives the pilot their sticks back; the AI keeps the seat.
            if (you.InputStatus != null && !you.InputStatus.Paused) you.InputController.SetPause(true);
        }

        void HandToAI(Player you, IVessel hull, GameObject hullObject, AIPilot pilot, GameDataSO gameData)
        {
            // A hull the Skim Race pilot flew before was left with its AIPilot disabled; its steering runs in Update.
            pilot.enabled = true;
            ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode(pilot, gameData);
            you.InputController.SetPause(true);
            hull.ToggleAIPilot(true);
            var skim = SkimRaceAIDeployment.TryInstall(hullObject, hull, gameData);
            if (skim) skim.FlyingForHuman = true;

            if (ReferenceEquals(hull, _handedHull)) return;
            _handedHull = hull;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[MaelstromStandInPilot] The host started without {you.Name}: the AI flies their " +
                $"{hull.VesselStatus.VesselType} this round.");
        }
    }
}
