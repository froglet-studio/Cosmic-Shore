#if UNITY_EDITOR || DEVELOPMENT_BUILD
// Editor and development builds only: this is a test harness (it hands the pilot's hull to the AI through
// PilotControl, which is compiled out of release builds for fair play). Docs/CONDITIONAL_COMPILATION.md Pattern 2.
using System.Collections.Generic;
using System.IO;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.RealPlay
{
    /// <summary>
    /// Ticks one <see cref="RealPlayRun"/> inside a running game and writes its result as JSON. It is how the
    /// real-play fidelity run plays outside the Unity editor (a development build, or Amoebius through its control
    /// port: <c>console fidelity ...</c>); in the editor the mode smoke test ticks the run itself. Made by
    /// <see cref="RealPlayConsoleCommand"/>, never authored into a scene, and it survives the scene loads of a launch.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class RealPlayHost : MonoBehaviour
    {
        const int MaxKeptErrors = 8;

        static RealPlayHost s_current;

        RealPlayRun _run;
        string _outPath;
        int _errors, _exceptions;
        readonly List<string> _firstErrors = new();

        /// <summary>One line on the run in progress, or on the last one ("idle" before any).</summary>
        public static string Status { get; private set; } = "idle";

        public static bool IsRunning => s_current && s_current._run != null;

        /// <summary>Starts a run. False (with the reason) while one is in progress.</summary>
        public static bool Begin(GameModes mode, RealPlayOptions options, string outPath, out string refusal)
        {
            refusal = null;
            if (IsRunning) { refusal = "a fidelity run is already in progress: " + Status; return false; }
            if (!s_current)
            {
                var go = new GameObject(nameof(RealPlayHost));
                DontDestroyOnLoad(go);
                s_current = go.AddComponent<RealPlayHost>();
            }
            s_current._run = new RealPlayRun(mode, options, Time.realtimeSinceStartup);
            s_current._outPath = outPath;
            s_current._errors = s_current._exceptions = 0;
            s_current._firstErrors.Clear();
            Status = $"running {mode} {options.setup} seed {options.seed}";
            return true;
        }

        /// <summary>Ends the run in progress where it is; what it read so far is written as usual. False when idle.</summary>
        public static bool Stop(string why)
        {
            if (!IsRunning) return false;
            s_current._run.Abort(Time.realtimeSinceStartup, why);
            return true;
        }

        void OnEnable() => Application.logMessageReceived += OnLog;
        void OnDisable() => Application.logMessageReceived -= OnLog;

        void OnLog(string condition, string stackTrace, LogType type)
        {
            if (_run == null) return;
            if (type == LogType.Exception) _exceptions++;
            else if (type is LogType.Error or LogType.Assert) _errors++;
            else return;
            string line = string.IsNullOrEmpty(condition) ? "" : condition.Split('\n')[0];
            if (line.Length > 300) line = line.Substring(0, 300) + "...";
            line = $"[{_run.Current}] {line}";
            if (_firstErrors.Count < MaxKeptErrors && !_firstErrors.Contains(line)) _firstErrors.Add(line);
        }

        void Update()
        {
            if (_run == null) return;
            double now = Time.realtimeSinceStartup;
            bool done;
            try { done = _run.Tick(now); }
            catch (System.Exception e)
            {
                _run.Abort(now, $"{e.GetType().Name}: {e.Message}");
                done = true;
            }
            Status = $"running {_run.Result.card} {_run.Result.setup} seed {_run.Result.seed}: {_run.Current}";
            if (!done) return;

            var result = _run.Result;
            _run = null;
            var file = new RealPlayFile { result = result, errors = _errors, exceptions = _exceptions, firstErrors = _firstErrors };
            Status = $"done {result.card} {result.setup} seed {result.seed}: " +
                     (string.IsNullOrEmpty(result.fault) ? $"{result.mismatches.Count} mismatch(es)" : "stopped - " + result.fault);
            if (string.IsNullOrEmpty(_outPath)) return;
            string dir = Path.GetDirectoryName(_outPath);
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
            File.WriteAllText(_outPath, JsonUtility.ToJson(file, true));
        }
    }

    /// <summary>What <see cref="RealPlayHost"/> writes: the run, and the errors the log received while it played.</summary>
    [System.Serializable]
    public class RealPlayFile
    {
        public RealPlayResult result = new();
        public int errors;
        public int exceptions;
        public List<string> firstErrors = new();
    }
}
#endif
