#if UNITY_EDITOR || DEVELOPMENT_BUILD
using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// The DiagnosticsHUD <c>spindlelod near | on</c> console command: hold every spindle limb on its
    /// near braid, or hand them back to the LOD (<see cref="SpindleLodSystem.BenchAllNear"/>).
    ///
    /// Why it exists: the spindle LOD's frame-time win was never measured (Docs/SPINDLE_LOD.md §4),
    /// and the profile's <c>lodEnabled</c> kill switch retires the system for the session, so it
    /// cannot be alternated with the LOD in one grown world. This switch can, so the on-device A/B is
    /// <c>freeze on</c> then <c>ab "spindlelod near" "spindlelod on" 20 6</c> on the reference phone
    /// (Docs/perf/PHONE_BENCH.md).
    ///
    /// Released on any active-scene change (loudly), like <see cref="EcologyFreezeSwitch"/>, so a
    /// held LOD never carries into the next scene.
    /// </summary>
    public static class SpindleLodBenchSwitch
    {
        public const string CommandName = "spindlelod";

        public static string Handle(string[] args)
        {
            string verb = args is { Length: > 0 } ? args[0].ToLowerInvariant() : "";
            switch (verb)
            {
                case "near": return Hold();
                case "on":   return Release();
                case "":     return SpindleLodSystem.Describe() + " | usage: spindlelod near | on";
                default:     return "usage: spindlelod near | on";
            }
        }

        static string Hold()
        {
            SceneManager.activeSceneChanged -= OnActiveSceneChanged;
            SceneManager.activeSceneChanged += OnActiveSceneChanged;
            return SpindleLodSystem.SetBenchAllNear(true);
        }

        static string Release()
        {
            SceneManager.activeSceneChanged -= OnActiveSceneChanged;
            return SpindleLodSystem.SetBenchAllNear(false);
        }

        /// <summary>Hand the limbs back, if held - a held LOD must never outlive the HUD that held it.</summary>
        public static void ReleaseIfHeld() { if (SpindleLodSystem.BenchAllNear) Release(); }

        static void OnActiveSceneChanged(Scene from, Scene to)
        {
            if (!SpindleLodSystem.BenchAllNear) return;
            Release();
            Debug.LogWarning($"[DiagnosticsHUD] Scene changed to '{to.name}' - spindle LOD hold RELEASED. " +
                             "Type 'spindlelod near' again if you want one.");
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => SceneManager.activeSceneChanged -= OnActiveSceneChanged;
    }
}
#endif
