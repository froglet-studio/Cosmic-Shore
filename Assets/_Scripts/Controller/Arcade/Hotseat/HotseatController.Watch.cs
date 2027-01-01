using CosmicShore.Core;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// TEMPORARY, editor and development builds only (Meshak2002, 2027-01-01): watch a match of AIs. With
    /// <c>HotseatSettings.watchAI</c> on, the AI flies your ship too from the first second, and the left and right arrows
    /// move the camera from one ship to the next.
    /// </summary>
    public partial class HotseatController
    {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        IPlayer _watched;

        void StartWatching()
        {
            if (!settings.watchAI || gameData.LocalPlayer is not Player you) return;
            if (!PilotControl.TrySetAIFlies(you, true, gameData, out string refusal))
            {
                CSDebug.LogWarning($"[Hotseat] Watch AI: {refusal}");
                return;
            }
            _watched = you;
        }

        void LateUpdate()
        {
            var keys = Keyboard.current;
            if (_watched == null || keys == null) return;
            if (keys.rightArrowKey.wasPressedThisFrame) WatchNext(1);
            else if (keys.leftArrowKey.wasPressedThisFrame) WatchNext(-1);
        }

        void WatchNext(int step)
        {
            var players = gameData.Players;
            int count = players.Count, at = Mathf.Max(0, players.IndexOf(_watched));
            for (int i = 1; i <= count; i++)
            {
                var next = players[((at + step * i) % count + count) % count];
                if (next?.Vessel?.Transform) { Watch(next); return; }
            }
        }

        // The spectator's own hand-over of the gameplay camera (SpectatorController.ApplyCameraMode).
        void Watch(IPlayer player)
        {
            _watched = player;
            var status = player.Vessel.VesselStatus;
            var rig = CameraManager.Instance;
            if (!rig) return;
            if (status.VesselCameraCustomizer) status.VesselCameraCustomizer.Adopt(player.Vessel);
            rig.SetupGamePlayCameras(status.CameraFollowTarget ? status.CameraFollowTarget : player.Vessel.Transform);
            rig.SnapPlayerCameraToTarget();
            PrismOcclusionCorridor.SetTarget(player.Vessel.Transform);
            VesselVisionShading.SetLocalVessel(player.Vessel.Transform);
        }

        void OnGUI()
        {
            if (_watched?.Vessel?.Transform == null) return;
            var hull = _watched.Vessel;
            string where = arenaCell.IsInsideNucleus(hull.Transform.position) ? "inside the nucleus"
                : $"{Vector3.Distance(hull.Transform.position, arenaCell.NucleusCentre):F0} from the nucleus";
            GUI.Box(new Rect(Screen.width * 0.5f - 230f, Screen.height - 70f, 460f, 50f),
                $"Watching {_watched.Name} ({hull.VesselStatus.VesselType}), speed {hull.VesselStatus.Speed:F0}, {where}\n" +
                "Left / right arrow: next ship");
        }
#else
        void StartWatching() { }
#endif
    }
}
