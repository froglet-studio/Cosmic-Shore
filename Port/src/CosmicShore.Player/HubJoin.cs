using System;
using CosmicShore.Engine.SceneManagement;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using Cysharp.Threading.Tasks;

namespace CosmicShore.Player
{
    /// <summary>
    /// <c>--join SESSION</c> (an <c>amoebius://join/SESSION</c> link, the launcher's <c>TestSceneLink</c>) and the control
    /// port's <c>joinparty SESSION [watch]</c>: join a teammate's party from outside the game. Once the main menu is up and
    /// the game sees, in its own online list, the pilot whose party session that is, this presses the game's own
    /// Join on that pilot (<c>PartyInviteController.JoinPartyAsync</c>, the online row's button), or its Spectate
    /// when <c>--join-watch</c> was given or that pilot is in a match (a running match takes no new pilot).
    /// <para>It adds no way into a party. The session id only picks a row the game already shows; the game's own
    /// checks decide (still online, a seat free, the same protocol, not hosting others), and a refusal shows the
    /// game's own toast. A game started offline cannot join, and says so.</para>
    /// </summary>
    internal static class HubJoin
    {
        const string MenuScene = "Menu_Main";
        const int FindHostMs = 90_000, LandMs = 60_000, SettleMs = 2_000;

        public static string Session;
        public static bool Watch;

        static string _phase = "";
        static long _since = -1, _pressedAt = -1, _returnedAt = -1;
        static int _press;        // which press an in-flight join belongs to: a later `join` must not hear an earlier one's end
        static string _error;
        static bool _pressed, _done, _watching;

        /// <summary>True when this run was asked to join a party (<c>--join SESSION</c>).</summary>
        public static bool Wanted => !string.IsNullOrEmpty(Session);

        /// <summary>True until the join has landed or failed: a hidden warm player must not idle then.</summary>
        public static bool Busy => Wanted && !_done;

        /// <summary>"" (nothing asked), "waiting: ...", "joining", "watching", "joined", or "failed: why".</summary>
        public static string Phase => _phase;

        /// <summary>A party session id as a link or a control command may give it (the launcher's <c>TestSceneLink.SessionOk</c>).</summary>
        public static bool SessionOk(string session)
        {
            if (string.IsNullOrEmpty(session) || session.Length < 8 || session.Length > 64 || !char.IsAsciiLetterOrDigit(session[0])) return false;
            foreach (char c in session) if (!char.IsAsciiLetterOrDigit(c) && c != '_' && c != '-') return false;
            return true;
        }

        /// <summary>The control port's <c>joinparty SESSION [watch]</c>: join now, from a player that is already running.</summary>
        public static void Begin(string session, bool watch)
        {
            Session = session; Watch = watch;
            _since = _pressedAt = _returnedAt = -1; _pressed = _done = _watching = false; _error = null; _press++;
            if (HubPresence.NetOff) { Finish("failed: this game is offline (START ONLINE joins a party)"); return; }
            Set("waiting: the menu");
            // A game is on: leave it first, as `play` does.
            if (ArcadeAutoStart.MenuSeen && (SceneManager.GetActiveScene()?.name ?? "") != MenuScene) ArcadeAutoStart.ReturnToMenu();
        }

        public static void Tick()
        {
            if (!Wanted || _done) return;
            long now = Environment.TickCount64;
            var hcs = HostConnectionService.Instance;
            if (_pressed)
            {
                // The game's join runs on its own; what landed is read from the party it holds.
                if (hcs && hcs.PartySession?.Id == Session && hcs.StateMachine.Turns.CanBeginJoin) Finish(_watching ? "watching" : "joined");
                // The game's join has returned without the party: it refused up front (party full, hosting others,
                // a busy party layer) or the join bounced. Said at once, not after the long wait.
                else if (_returnedAt >= 0 && now - _returnedAt > SettleMs)
                    Finish("failed: the game refused or the join did not hold" + (_error != null ? " (" + _error + ")" : " (its own message says why)"));
                else if (now - _pressedAt > LandMs) Finish("failed: the game did not join (its own message says why)");
                return;
            }
            if (HubPresence.NetOff) { Finish("failed: this game is offline (START ONLINE joins a party)"); return; }
            if (!ArcadeAutoStart.MenuSeen || (SceneManager.GetActiveScene()?.name ?? "") != MenuScene) { Set("waiting: the menu"); return; }
            if (_since < 0) _since = now;
            var buttons = PartyInviteController.Instance;
            if (!hcs || !buttons) { Wait("waiting: the party service", now); return; }
            if (hcs.IsOfflineSession) { Finish("failed: this game is offline (START ONLINE joins a party)"); return; }
            if (hcs.PartySession?.Id == Session) { Finish("joined"); return; }
            var data = hcs.ConnectionData;
            PartyPlayerData row = default; bool found = false;
            if (data && data.OnlinePlayers)
                foreach (var p in data.OnlinePlayers)
                    if (p.PartySessionId == Session && p.PlayerId != data.LocalPlayerId) { row = p; found = true; break; }
            if (!found) { Wait("waiting: the host in the online list", now); return; }
            if (!hcs.StateMachine.Turns.CanBeginJoin) { Wait("waiting: this game's own party", now); return; }

            _watching = Watch || row.IsInMatch;
            _pressed = true; _pressedAt = now;
            Set(_watching ? "watching: connecting" : "joining");
            Console.WriteLine($"[hub-join] {(_watching ? "spectate" : "join")} pressed on {row.DisplayName}");
            Press(_watching ? buttons.SpectateAsync(row) : buttons.JoinPartyAsync(row), ++_press).Forget();
        }

        /// <summary>Waits for the game's own join to return, so a refusal is known when it happens.</summary>
        static async UniTaskVoid Press(UniTask join, int press)
        {
            string error = null;
            try { await join; }
            catch (Exception e) { error = e.Message; }   // the game has logged and toasted it; the phase says it too
            if (press != _press) return;
            _error = error;
            _returnedAt = Environment.TickCount64;
        }

        static void Wait(string phase, long now)
        {
            if (now - _since > FindHostMs) Finish("failed: " + phase["waiting: ".Length..] + " never came (is the host playing online, on this build?)");
            else Set(phase);
        }

        static void Finish(string phase) { _done = true; Set(phase); }

        static void Set(string phase)
        {
            if (_phase == phase) return;
            _phase = phase;
            Console.WriteLine("[hub-join] " + phase);
        }
    }
}
