using System;
using System.Diagnostics;
using System.IO;
using System.Text.Json;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// How far a warm start with no window has come, for the host app that shows it (Shombith, 2026-12-22: "We should
    /// have a progress bar showing how the engine is updating"). The host names a file in <see cref="Variable"/>; it
    /// always holds one whole JSON object: <c>{"stage":"Compiling the engine and the game","progress":0.62}</c>, 0 to 1
    /// over the whole job (tools, the branch, the audio library, the build) and never going back.
    /// </summary>
    public sealed class WarmProgress
    {
        /// <summary>The variable a host app puts the file's path in.</summary>
        public const string Variable = "AMOEBIUS_PROGRESS_FILE";

        static readonly TimeSpan Pace = TimeSpan.FromMilliseconds(200);

        readonly string _file;
        readonly object _gate = new();
        readonly Stopwatch _since = new();
        float _from, _to = 1f, _at;
        string _stage = "";

        public WarmProgress(string file) => _file = file;

        public static WarmProgress? FromEnvironment() =>
            Environment.GetEnvironmentVariable(Variable) is { Length: > 0 } file ? new WarmProgress(file) : null;

        /// <summary>The steps that follow fill this part of the whole.</summary>
        public void Part(float from, float to)
        {
            lock (_gate) { _from = from; _to = to; _at = Math.Max(_at, from); }
        }

        /// <summary><paramref name="within"/>: how far this part is, 0 to 1; negative when that is not known.</summary>
        public void Say(string stage, float within)
        {
            lock (_gate)
            {
                if (within >= 0) _at = Math.Max(_at, _from + (_to - _from) * Math.Min(within, 1f));
                if (stage == _stage && _since.IsRunning && _since.Elapsed < Pace) return;
                _stage = stage;
                _since.Restart();
                try
                {
                    // whole or not at all: the host reads it at any moment
                    var next = _file + ".next";
                    File.WriteAllText(next, JsonSerializer.Serialize(new { stage, progress = Math.Round(_at, 3) }));
                    File.Move(next, _file, overwrite: true);
                }
                catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { } // read at that moment: the next step says it again
            }
        }
    }
}
