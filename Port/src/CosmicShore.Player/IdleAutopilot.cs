using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using CosmicShore.Engine;

namespace CosmicShore.Player
{
    /// <summary>
    /// Hands the pilot's own vessel to the game's AI pilot after a few seconds with no input, and gives it back on
    /// the first input (a key, a mouse button or move, a pad button, stick or trigger). For watching the AI fly your
    /// vessel in a test without a key for it: let go, watch, touch the controls to take over.
    /// <para>It uses the game's own <c>VesselController.ToggleAIPilot</c>, only on a vessel that is flying (not
    /// stationary before the go, not paused), and only takes back the vessels it handed over itself, so the menu's
    /// own autopilot and a crew station's are never touched.</para>
    /// <para>On in a normal windowed run (5 s). Off in a scripted run (<c>--frames</c>), and off with a control port
    /// unless <c>AMOEBIUS_IDLE_AUTOPILOT</c> gives the seconds, so tools and replays fly what they are told. Off on phones.
    /// <c>AMOEBIUS_IDLE_AUTOPILOT=0</c> switches it off everywhere.</para>
    /// </summary>
    internal static class IdleAutopilot
    {
        const float DefaultSeconds = 5f;

        static readonly List<CosmicShore.Gameplay.VesselController> s_taken = new();
        static long _lastInput = Stopwatch.GetTimestamp();
        static float _seconds = -1f;   // -1 = not resolved yet, 0 = off
        static int _nextScan;

        /// <summary>Seconds of no input before the AI takes over; 0 when this run does not use it.</summary>
        static float Resolve(bool scripted, bool controlPort)
        {
            string env = Environment.GetEnvironmentVariable("AMOEBIUS_IDLE_AUTOPILOT");
            if (float.TryParse(env, NumberStyles.Float, CultureInfo.InvariantCulture, out float s)) return Math.Max(0f, s);
            // A phone is flown by touch, which this input check does not see: never take a phone pilot's vessel.
            if (OperatingSystem.IsAndroid() || OperatingSystem.IsIOS()) return 0f;
            return scripted || controlPort ? 0f : DefaultSeconds;
        }

        public static void Tick(int frame, bool inputActive, bool scripted, bool controlPort)
        {
            if (_seconds < 0f)
            {
                _seconds = Resolve(scripted, controlPort);
                if (_seconds > 0f) Console.WriteLine($"[idle-autopilot] the AI flies your vessel after {_seconds:0.#} s with no input; any input takes it back");
            }
            if (_seconds <= 0f) return;

            long now = Stopwatch.GetTimestamp();
            if (inputActive)
            {
                _lastInput = now;
                if (s_taken.Count > 0) GiveBack();
                return;
            }
            if ((now - _lastInput) / (double)Stopwatch.Frequency < _seconds) return;
            if (frame < _nextScan) return;
            _nextScan = frame + 15;   // looking for the vessel is a scene search: a few times a second is plenty
            if (CosmicShore.Core.PauseSystem.Paused) return;

            foreach (var v in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.VesselController>(FindObjectsSortMode.None))
            {
                var status = v.VesselStatus;
                var player = status?.Player;
                if (player == null || !player.IsLocalPilot || status.AIPilot == null) continue;
                if (status.AutoPilotEnabled || status.IsStationary) continue;
                v.ToggleAIPilot(true);
                if (!s_taken.Contains(v)) s_taken.Add(v);
                Console.WriteLine($"[idle-autopilot] the AI flies {v.name}");
            }
        }

        static void GiveBack()
        {
            foreach (var v in s_taken)
            {
                if (v == null || v.VesselStatus == null || !v.VesselStatus.AutoPilotEnabled) continue;
                v.ToggleAIPilot(false);
                Console.WriteLine($"[idle-autopilot] {v.name} is yours again");
            }
            s_taken.Clear();
        }
    }
}
