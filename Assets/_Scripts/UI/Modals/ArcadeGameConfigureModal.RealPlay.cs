using System;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: what the real-play fidelity run reads (Docs/LAUNCH/SMOKE_TEST.md, "The
    // fidelity run"). Read-only: the run presses the panel's own buttons and compares what the panel showed with what
    // the match seated; nothing here changes a launch.
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>The launch panel drawing the open card, or null.</summary>
        public ArcadeLaunchPanel ActiveLaunchPanel => _activePanel;

        /// <summary>The card this modal has open, or null.</summary>
        public SO_ArcadeGame OpenCard => _selectedGame;

        /// <summary>The game data this modal launches through.</summary>
        public CosmicShore.Utility.GameDataSO LaunchGameData => gameData;

        /// <summary>Whether the local pilot's Start has latched (a refused Start leaves it false).</summary>
        public bool LocalPilotReady => _localPlayerReady;

        /// <summary>Whether this card asks the pilot to confirm a hull before Start (an arena card), and whether they have.</summary>
        public bool NeedsVesselConfirmation => RequiresVesselConfirmation && !_vesselConfirmed;

        /// <summary>
        /// Raised on the launch authority right after <c>SyncAllGameDataForLaunch</c> wrote the launch into GameDataSO,
        /// before the launch event: the one moment the launch data is exactly what the panel handed over.
        /// </summary>
        public static event Action<ArcadeGameConfigureModal> LaunchDataSynced;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetLaunchDataSynced() => LaunchDataSynced = null;

        void RaiseLaunchDataSynced() => LaunchDataSynced?.Invoke(this);
    }
}
