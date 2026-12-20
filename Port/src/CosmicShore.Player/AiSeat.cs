using System;
using System.Collections.Generic;
using CosmicShore.Engine;

namespace CosmicShore.Player
{
    /// <summary>
    /// <c>--ai-pilot</c>: this player is an AI seat in a party match, a second player the Froglet Hub starts beside a
    /// person's own engine (Shombith, 2026-12-20: "a way we design that we can start another AI instance of gameplay and
    /// maybe a way claude learns to play the game in that multiplayer session with us"). It is a real network client
    /// with its own profile (its own UGS player), not an AI seat inside the host's game, so it tests the match the way a
    /// friend would, and Claude can watch the match from its seat through the control port.
    /// <para>What it does by itself: nobody answers its first-run prompts (UnattendedBoot closes them unanswered,
    /// nothing granted), it never idles while hidden in a level, it presses the HUD's GO once the match shows it, and
    /// from the go its vessel is flown by the game's own AI pilot (<see cref="IdleAutopilot.HandOver"/>, as the
    /// control port's <c>do autopilot on</c>). The host invites it and it joins as any guest does (<c>party accept ID</c>,
    /// <c>join MODE</c>; <see cref="HubParty"/>).</para>
    /// </summary>
    internal static class AiSeat
    {
        public static bool On;

        /// <summary>Frames between a match showing GO and this seat pressing it, so a person beside it sees the GO.</summary>
        const int ReadyAfter = 90;

        static readonly HashSet<CosmicShore.Engine.Soap.ScriptableEventBool> s_heard = new();
        static CosmicShore.Gameplay.MiniGameControllerBase s_controller;
        static int _readyAt = -1, _nextScan;
        static string _scene = "";

        public static void Tick(int frame)
        {
            if (!On) return;
            Frame = frame;
            string scene = CosmicShore.Engine.SceneManagement.SceneManager.GetActiveScene().name;
            if (scene != _scene) { _scene = scene; s_controller = null; _readyAt = -1; }
            if (scene.Contains("Menu", StringComparison.OrdinalIgnoreCase)) return;
            if (!scene.Contains("Minigame", StringComparison.OrdinalIgnoreCase)) { UnattendedBoot.Tick(); return; }

            if (_readyAt >= 0 && frame >= _readyAt && s_controller)
            {
                _readyAt = -1;
                Console.WriteLine($"[ai-seat] GO ({s_controller.GetType().Name})");
                s_controller.OnReadyClicked();
            }
            if (frame < _nextScan) return;
            _nextScan = frame + 30;
            if (!s_controller) Listen(frame);
            Fly();
        }

        /// <summary>Hears the match's "show the Ready button" event (MiniGameControllerBase._onToggleReadyButton).</summary>
        static void Listen(int frame)
        {
            var field = typeof(CosmicShore.Gameplay.MiniGameControllerBase).GetField("_onToggleReadyButton",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            foreach (var c in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.MiniGameControllerBase>(FindObjectsSortMode.None))
            {
                if (!c.isActiveAndEnabled) continue;
                s_controller = c;
                if (field?.GetValue(c) is CosmicShore.Engine.Soap.ScriptableEventBool ev && s_heard.Add(ev))
                    ev.OnRaised += show => { if (show && On) _readyAt = Frame + ReadyAfter; };
                return;
            }
        }

        /// <summary>The frame the loop is on, for the event handler.</summary>
        public static int Frame;

        /// <summary>From the go, the game's AI flies this seat's own vessel (once per vessel: a respawn gets it again).</summary>
        static void Fly()
        {
            foreach (var v in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.VesselController>(FindObjectsSortMode.None))
            {
                var status = v.VesselStatus;
                var player = status?.Player;
                if (player == null || !player.IsLocalPilot || status.AIPilot == null) continue;
                if (status.AutoPilotEnabled || status.IsStationary) continue;
                IdleAutopilot.HandOver(v);
                Console.WriteLine($"[ai-seat] the AI flies {v.name}");
            }
        }
    }
}
