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
    /// <para>It hands over as the game does (<see cref="HandOver"/>), only on a vessel that is flying (not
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
            HoldPauses();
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
                HandOver(v);
                if (!s_taken.Contains(v)) s_taken.Add(v);
                Console.WriteLine($"[idle-autopilot] the AI flies {v.name}");
            }
        }

        static CosmicShore.Utility.GameDataSO s_gameData;
        static readonly HashSet<CosmicShore.Gameplay.VesselController> s_paused = new();

        static CosmicShore.Utility.GameDataSO GameData()
        {
            if (s_gameData) return s_gameData;
            var found = Resources.FindObjectsOfTypeAll<CosmicShore.Utility.GameDataSO>();
            return s_gameData = found.Length > 0 ? found[0] : null;
        }

        /// <summary>
        /// The AI flies this hull the way the game hands one over (PilotControl.TrySetAIFlies, which only a
        /// development build compiles): the pilot is set up for the mode, the mode arms its own steering (a ring
        /// race gives the pilot its course; without it the hull circles one ring), then the autopilot starts, and a
        /// Squirrel in a rail race gets its racing pilot.
        /// </summary>
        public static void HandOver(CosmicShore.Gameplay.VesselController v)
        {
            var player = v.VesselStatus?.Player;
            var gameData = GameData();
            if (v.TryGetComponent(out CosmicShore.Gameplay.AIPilot pilot))
            {
                pilot.enabled = true;
                if (gameData != null) CosmicShore.Gameplay.ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode(pilot, gameData);
            }
            if (player != null)
                foreach (var controller in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.MiniGameControllerBase>(FindObjectsSortMode.None))
                    if (controller is CosmicShore.Gameplay.IAIPilotArming arming && arming.ArmAIPilot(player))
                    {
                        Console.WriteLine($"[autopilot] {controller.GetType().Name} gave {v.name} its course");
                        break;
                    }
            // The pilot's own (resting) sticks must not be read against the AI's, as PilotControl pauses them.
            if (player is CosmicShore.Gameplay.Player human && human.InputController != null)
            {
                human.InputController.SetPause(true);
                s_paused.Add(v);
            }
            v.ToggleAIPilot(true);
            if (gameData != null)
            {
                var skim = CosmicShore.Gameplay.SkimRaceAIDeployment.TryInstall(v.gameObject, v, gameData);
                if (skim) skim.FlyingForHuman = true;
            }
        }

        /// <summary>
        /// Keeps the pilot's input paused for as long as the AI flies a hull handed over here. A hand-over before the
        /// go (`do arcade autopilot` right after Ready, a hull still stationary through the countdown) is undone by
        /// the game itself: Player.StartPlayer unpauses a human's input at the go. The input strategy (the pad's when
        /// one is connected, else the keyboard's) then rewrote the resting sticks and triggers every frame before the
        /// hull read them, and an Urchin, whose throttle is RT - LT and parks at rest, sat at its spawn all match.
        /// Runs before the game's frame, so the strategy never gets a frame of its own in between.
        /// </summary>
        static void HoldPauses()
        {
            if (s_paused.Count == 0) return;
            s_paused.RemoveWhere(v => v == null || v.VesselStatus == null);
            foreach (var v in s_paused)
                if (v.VesselStatus.AutoPilotEnabled &&
                    v.VesselStatus.Player is CosmicShore.Gameplay.Player human && human.InputController != null &&
                    human.InputStatus != null && !human.InputStatus.Paused)
                    human.InputController.SetPause(true);
        }

        /// <summary>The hull goes back to its pilot, holding nothing the AI was holding.</summary>
        public static void TakeBack(CosmicShore.Gameplay.VesselController v)
        {
            if (v.TryGetComponent(out CosmicShore.Gameplay.SkimRacePilot skim)) skim.FlyingForHuman = false;
            v.ToggleAIPilot(false);
            v.VesselStatus?.ActionHandler?.ReleaseHeldInputs();
            if (s_paused.Remove(v) && v.VesselStatus?.Player is CosmicShore.Gameplay.Player human && human.InputController != null)
                human.InputController.SetPause(false);
        }

        static void GiveBack()
        {
            foreach (var v in s_taken)
            {
                if (v == null || v.VesselStatus == null || !v.VesselStatus.AutoPilotEnabled) continue;
                TakeBack(v);
                Console.WriteLine($"[idle-autopilot] {v.name} is yours again");
            }
            s_taken.Clear();
        }
    }
}
