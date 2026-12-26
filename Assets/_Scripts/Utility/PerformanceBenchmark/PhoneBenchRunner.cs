#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// The unattended phone bench (Docs/perf/PHONE_BENCH.md): runs ONE step of a job file with nobody at the phone,
    /// writes what it measured, and quits. <c>Tools/Perf/phone_bench.py</c> on the PC pushes the job, launches the app
    /// once per step, waits for the step's result and pulls it, so a crash or a hang costs one step, not the run.
    ///
    /// <para>A step is the menu world (S2) or one arcade mode launched through the real launch pipeline with the AI on
    /// every seat (the per-mode smoke's path, <c>ModeSmokeDriver</c>), then a <c>capture</c>, then any number of
    /// paired A/Bs (<c>ab</c>) - one per fix in the batch, each switched by a console command (<see cref="BenchFlags"/>,
    /// <c>spindlelod</c>).</para>
    ///
    /// <para>Where the job comes from: on a phone, <c>phone_bench_job.json</c> in <c>Application.persistentDataPath</c>
    /// (adb push), deleted once read so a later ordinary launch never benches; in the editor (the simulation pass on
    /// the PC), the launch argument <c>-phoneBenchJob &lt;path&gt;</c>. Without one of them this does nothing.</para>
    /// </summary>
    public sealed class PhoneBenchRunner : MonoBehaviour
    {
        public const string JobFileName = "phone_bench_job.json";
        const string JobArg = "-phoneBenchJob";
        const string MenuScene = "Menu_Main";

        [Serializable] public sealed class ABSpec { public string a, b; public int seconds = 20, rounds = 6; }

        [Serializable]
        public sealed class Step
        {
            public string kind = "menu";        // "menu" or "mode"
            public string label = "S2";         // the capture's label
            public string mode;                 // GameModes name, for kind "mode"
            public int intensity = 2, players = 3;
            public float settleSeconds = 60f;   // after the scene (menu) or the first turn (mode) starts
            public int captureSeconds = 15;
            public bool freeze = true;          // hold ecology production through the A/Bs
            public List<ABSpec> ab = new();
        }

        [Serializable]
        public sealed class Job
        {
            public string name;
            public int step;                    // which step this launch runs
            public float timeScale = 1f;
            public float timeoutSeconds = 1500f;
            public List<Step> steps = new();
        }

        [Serializable]
        public sealed class StepResult
        {
            public string job, label, kind, mode, scene, device, gpu, graphicsApi, build;
            public int step, screenW, screenH;
            public bool ok;
            public string fault;
            public string capture;
            public List<string> ab = new();
            public List<string> notes = new();
            public float wallSeconds;
        }

        /// <summary>True while a bench step runs (the play-test auto-capture stands aside).</summary>
        public static bool Active { get; private set; }

        Job _job;
        string _jobPath;
        StepResult _result;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Spawn()
        {
            Active = false;
            string path = FindJob();
            if (path == null) return;
            Job job;
            try { job = JsonUtility.FromJson<Job>(File.ReadAllText(path)); }
            catch (Exception e) { Debug.LogWarning($"[PhoneBench] job {path} unreadable: {e.Message}"); return; }
            if (job?.steps == null || job.step < 0 || job.step >= job.steps.Count)
            {
                Debug.LogWarning($"[PhoneBench] job {path} has no step {job?.step}");
                return;
            }
            // A phone's job is spent once read: an ordinary launch afterwards must be an ordinary launch.
            if (!Application.isEditor) File.Delete(path);
            Active = true;
            var go = new GameObject("[PhoneBenchRunner]");
            DontDestroyOnLoad(go);
            var runner = go.AddComponent<PhoneBenchRunner>();
            runner._job = job;
            runner._jobPath = path;
        }

        static string FindJob()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, JobArg);
            if (i >= 0 && i + 1 < args.Length && File.Exists(args[i + 1])) return args[i + 1];
            if (Application.isEditor) return null;
            string phone = Path.Combine(Application.persistentDataPath, JobFileName);
            return File.Exists(phone) ? phone : null;
        }

        static string ResultPath(int step) => Path.Combine(DiagnosticsHUD.OutputDirectory, $"phone_bench_step{step}.json");

        IEnumerator Start()
        {
            var step = _job.steps[_job.step];
            float started = Time.realtimeSinceStartup;
            _result = new StepResult
            {
                job = _job.name, step = _job.step, label = step.label, kind = step.kind, mode = step.mode,
                device = SystemInfo.deviceModel, gpu = SystemInfo.graphicsDeviceName,
                graphicsApi = SystemInfo.graphicsDeviceType.ToString(), build = Application.version,
                screenW = Screen.width, screenH = Screen.height,
            };
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            var run = StartCoroutine(Run(step));
            while (_result.fault == null && !_result.ok)
            {
                if (Time.realtimeSinceStartup - started > _job.timeoutSeconds) { _result.fault = $"step timed out after {_job.timeoutSeconds:0} s"; break; }
                yield return null;
            }
            if (run != null) StopCoroutine(run);
            _result.wallSeconds = Time.realtimeSinceStartup - started;
            Finish();
        }

        const string MatchLeftFault = "the match left its scene before the capture";

        IEnumerator Run(Step step)
        {
            float settle = step.settleSeconds;
            for (int attempt = 1; ; attempt++)
            {
                yield return WaitForMenu();
                if (_result.fault != null) yield break;
                if (step.kind == "mode")
                {
                    yield return LaunchMode(step);
                    if (_result.fault != null) yield break;
                }
                _result.scene = SceneManager.GetActiveScene().name;
                float matchStart = Time.realtimeSinceStartup;
                yield return WaitSeconds(settle, step.kind == "mode");
                // A short match (an AI-flown race can finish inside the settle) ends before the capture: launch it
                // again with a third of the settle, once, and record how long the match lasted.
                if (_result.fault == MatchLeftFault && attempt < 2)
                {
                    _result.notes.Add($"attempt {attempt}: the match ended {Time.realtimeSinceStartup - matchStart:0} s after it started; relaunching with settle {settle / 3f:0} s");
                    _result.fault = null;
                    settle /= 3f;
                    continue;
                }
                break;
            }
            if (_result.fault != null) yield break;

            string before = DiagnosticsHUD.LastCapturePath;
            yield return WhenIdle();
            yield return Console($"{DiagnosticsHUD.CaptureCommand} {step.label}-bench {step.captureSeconds}", () => DiagnosticsHUD.CaptureRunning);
            if (DiagnosticsHUD.LastCapturePath == before) { _result.fault = "the capture did not run (refused by the HUD; see notes)"; yield break; }
            _result.capture = DiagnosticsHUD.LastCapturePath;

            if (step.ab is { Count: > 0 })
            {
                if (step.freeze) DiagnosticsHUD.RunConsole("freeze on");
                foreach (var ab in step.ab)
                {
                    yield return WhenIdle();
                    string lastAB = DiagnosticsHUD.LastABPath;
                    string said = DiagnosticsHUD.RunConsole($"ab \"{ab.a}\" \"{ab.b}\" {ab.seconds} {ab.rounds}");
                    _result.notes.Add($"ab {ab.a} | {ab.b}: {said}");
                    yield return null;
                    while (DiagnosticsHUD.ABRunning) yield return null;
                    if (DiagnosticsHUD.LastABPath == lastAB) { _result.fault = $"the A/B '{ab.a}' / '{ab.b}' did not run (see notes)"; yield break; }
                    _result.ab.Add(DiagnosticsHUD.LastABPath);
                    if (SceneManager.GetActiveScene().name != _result.scene) { _result.notes.Add("scene changed during the A/Bs"); break; }
                }
            }
            _result.ok = true;
        }

        IEnumerator WaitForMenu()
        {
            float t0 = Time.realtimeSinceStartup;
            while (SceneManager.GetActiveScene().name != MenuScene || !DiagnosticsHUD.Present || !LocalPilotReady())
            {
                PokeBootGates();
                if (Time.realtimeSinceStartup - t0 > 240f) { _result.fault = "the menu never loaded within 240 s"; yield break; }
                yield return new WaitForSecondsRealtime(0.25f);
            }
            yield return new WaitForSecondsRealtime(3f);
        }

        static bool LocalPilotReady()
        {
            var gameData = Resources.FindObjectsOfTypeAll<GameDataSO>().FirstOrDefault();
            return gameData != null && gameData.LocalPlayer?.Vessel != null;
        }

        /// <summary>Nobody is at the phone: close the first-run privacy overlay unanswered (nothing is recorded,
        /// collection stays off) and take the username step's own route to the menu without claiming a name - the
        /// per-mode smoke's answer, unchanged.</summary>
        void PokeBootGates()
        {
            var privacy = PrivacyConsentOverlay.Current;
            if (privacy)
            {
                Note("closed the unanswered privacy overlay");
                Destroy(privacy.gameObject);
            }
            var auth = FindAnyObjectByType<AuthenticationSceneController>();
            if (auth && auth.SkipUsernameForUnattendedRun()) Note("skipped the username step");
        }

        IEnumerator LaunchMode(Step step)
        {
            var gameData = Resources.FindObjectsOfTypeAll<GameDataSO>().FirstOrDefault();
            if (gameData == null) { _result.fault = "GameDataSO not found"; yield break; }
            var card = Resources.FindObjectsOfTypeAll<SO_ArcadeGame>()
                .FirstOrDefault(c => c && string.Equals(c.Mode.ToString(), step.mode, StringComparison.OrdinalIgnoreCase));
            if (card == null) { _result.fault = $"no arcade card for mode '{step.mode}' is loaded"; yield break; }

            gameData.SyncFromArcadeGame(card);
            gameData.IsTraining = false;
            gameData.IsWeeklyChallenge = false;
            if (gameData.selectedVesselClass != null && card.Vessels is { Count: > 0 } && card.Vessels[0] != null)
                gameData.selectedVesselClass.Value = card.Vessels[0].Class;
            int intensity = Mathf.Clamp(step.intensity, Mathf.Max(1, card.MinIntensity), Mathf.Max(card.MinIntensity, card.MaxIntensity));
            if (gameData.SelectedIntensity != null) gameData.SelectedIntensity.Value = intensity;
            int max = Mathf.Max(1, card.MaxSeats);
            int players = Mathf.Clamp(step.players, Mathf.Clamp(card.MinPlayersAllowed, 1, max), max);
            gameData.ConfigurePlayerCounts(players, 1);
            gameData.SetRequestedAIDomains(null);
            gameData.SetRequestedAIVessels(null);
            gameData.RequestedDomainCount = Mathf.Clamp(Mathf.Min(players, 3), Mathf.Max(1, card.MinDomainsAllowed), Mathf.Max(card.MinDomainsAllowed, card.MaxDomainsAllowed));
            gameData.RequestedAIDifficulty = AIDifficultyRules.Resolve(AIDifficulty.Legendary);
            gameData.SetRequestedAIDifficulties(null);
            gameData.InvokeGameLaunch();

            float t0 = Time.realtimeSinceStartup;
            while (SceneManager.GetActiveScene().name != gameData.SceneName || FindAnyObjectByType<MiniGameControllerBase>() == null)
            {
                if (Time.realtimeSinceStartup - t0 > 120f) { _result.fault = $"scene '{gameData.SceneName}' not ready within 120 s"; yield break; }
                yield return new WaitForSecondsRealtime(0.5f);
            }
            float lastReady = -999f;
            while (!gameData.IsTurnRunning)
            {
                if (Time.realtimeSinceStartup - lastReady > 15f)
                {
                    lastReady = Time.realtimeSinceStartup;
                    var controller = FindAnyObjectByType<MiniGameControllerBase>();
                    if (controller != null) controller.OnReadyClicked();
                }
                if (Time.realtimeSinceStartup - t0 > 180f) { _result.fault = "no turn started within 180 s"; yield break; }
                yield return new WaitForSecondsRealtime(0.5f);
            }
            foreach (var p in gameData.Players)
            {
                if (p is not Player human || !human || p.IsInitializedAsAI) continue;
                if (!PilotControl.TrySetAIFlies(human, true, gameData, out string refusal)) Note($"host seat not handed to the AI: {refusal}");
            }
            Time.timeScale = _job.timeScale;
        }

        IEnumerator WaitSeconds(float seconds, bool inMatch)
        {
            float t0 = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - t0 < seconds)
            {
                if (inMatch && SceneManager.GetActiveScene().name != _result.scene) { _result.fault = MatchLeftFault; yield break; }
                yield return new WaitForSecondsRealtime(0.5f);
            }
        }

        /// <summary>Waits out any recording already under way (the editor's own scheduled S2 capture, a play-test
        /// capture), which would make the HUD refuse the bench's command.</summary>
        static IEnumerator WhenIdle()
        {
            float t0 = Time.realtimeSinceStartup;
            while ((DiagnosticsHUD.CaptureRunning || DiagnosticsHUD.DiagRunning || DiagnosticsHUD.ABRunning)
                   && Time.realtimeSinceStartup - t0 < 120f)
                yield return new WaitForSecondsRealtime(0.5f);
            yield return new WaitForSecondsRealtime(1f);
        }

        IEnumerator Console(string line, Func<bool> running)
        {
            _result.notes.Add($"{line}: {DiagnosticsHUD.RunConsole(line)}");
            yield return null;
            while (running()) yield return null;
        }

        void Note(string line)
        {
            if (!_result.notes.Contains(line)) _result.notes.Add(line);
        }

        void Finish()
        {
            Time.timeScale = 1f;
            BenchFlags.RestoreAll();
            GraphicsBenchSwitch.Restore();
            if (EcologyFreezeSwitch.IsFrozen) EcologyFreezeSwitch.Release();
            try
            {
                Directory.CreateDirectory(DiagnosticsHUD.OutputDirectory);
                File.WriteAllText(ResultPath(_job.step), JsonUtility.ToJson(_result, true));
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[PhoneBench] could not write the step result: {e.Message}");
            }
            Debug.Log($"[PhoneBench] step {_job.step} {(_result.ok ? "done" : "FAILED: " + _result.fault)} ({_jobPath})");
            Active = false;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
#endif
