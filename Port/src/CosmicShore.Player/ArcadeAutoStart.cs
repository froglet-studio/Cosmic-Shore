using System;
using CosmicShore.Engine.SceneManagement;

namespace CosmicShore.Player
{
    /// <summary>
    /// <c>--arcade MODE</c>: once the game reaches the main menu, open that arcade card and press its Start,
    /// the way a player does (the card's own modal, through <see cref="Inspector.Arcade"/>). Amoebius's STUDIOS
    /// page uses it for PLAY IN ENGINE: the game's own vessel in its own mode, one click from the studio.
    /// It never skips the menu or the first-run prompts (a new profile still answers them), and the pilot
    /// presses Ready in the race as usual.
    /// <para><c>--arcade-intensity N</c> and <c>--arcade-players N</c> set the card's modal as its own intensity and seat
    /// steppers do before Start is pressed: an Amoebius test scene opened from a link (the launcher's
    /// <c>TestSceneLink</c>, the Froglet Atlas's Tests view) is a mode at one intensity and seat count.</para>
    /// </summary>
    internal static class ArcadeAutoStart
    {
        public static string Mode;
        public static int Intensity, Players;   // 0 = leave the card's own default
        /// <summary>A party guest's start (<see cref="Follow"/>): the host opens the card, this player only presses Start.</summary>
        public static bool Guest;
        /// <summary>
        /// A game together that starts only when everyone is ready (Shombith, 2026-12-21: "unless both are ready the
        /// match cannot be started"): the card is opened (host) or waited for (guest) and left open, Start is NOT
        /// pressed, and the person's own Ready (<see cref="ReadyNow"/>, the control port's <c>party ready</c>, or the
        /// card's own Start button) is what confirms them. The game's lobby gate (ArcadeConfigSyncManager) launches
        /// once every human in the party has confirmed.
        /// </summary>
        public static bool Hold;

        /// <summary>True when this run was asked to start an arcade card (<c>--arcade MODE</c>).</summary>
        public static bool Wanted => !string.IsNullOrWhiteSpace(Mode);

        internal const string MenuScene = "Menu_Main";
        const int SettleFrames = 90, StartAfter = 45;   // let the menu finish building; let the card's modal open
        static int _menuSince = -1, _cardAt = -1;
        static bool _done, _configured, _held;
        // A held guest takes only a card the host opened AFTER it was told to wait: the lobby object and its open
        // count as they were then. A card left open from before (the host's last game) is not this game's.
        static CosmicShore.Gameplay.ArcadeConfigSyncManager _waitLobby;
        static int _waitGeneration;

        /// <summary>True once the main menu has been up: the boot (sign-in, first-run prompts) is behind this run.</summary>
        public static bool MenuSeen { get; private set; }

        /// <summary>idle (nothing asked, or the last card was started), menu (waiting for the menu), card (its modal is open),
        /// lobby (a held card is open and waits for this person's Ready), started.</summary>
        public static string Phase => !Wanted ? "idle" : _done ? "started" : _held ? "lobby" : _cardAt < 0 ? "menu" : "card";

        /// <summary>True while a card is on its way to being started: a hidden warm player must not idle then.</summary>
        public static bool Busy => Wanted && !_done;

        /// <summary>A mode name as a link or a control command may give it: letters and digits only.</summary>
        public static bool ModeOk(string mode)
        {
            if (string.IsNullOrEmpty(mode) || mode.Length > 41 || !char.IsAsciiLetter(mode[0])) return false;
            foreach (char c in mode) if (!char.IsAsciiLetterOrDigit(c)) return false;
            return true;
        }

        /// <summary>
        /// The control port's <c>play MODE [I] [P]</c>: start this card now, in a player that is already running (the
        /// Froglet Hub's warm engine plays one level after another without a restart). From a game it goes back to
        /// the menu first, the way the pause menu does.
        /// </summary>
        public static void Begin(string mode, int intensity, int players, bool hold = false)
        {
            ToyBoxRun.Leave();
            Mode = mode; Intensity = intensity; Players = players; Guest = false; Hold = hold;
            _cardAt = -1; _done = false; _configured = false; _held = false;
            Console.WriteLine($"[arcade] {(hold ? "lobby" : "play")} {mode}{(intensity > 0 ? " I" + intensity : "")}{(players > 0 ? $", {players} seats" : "")}");
            // A game is on: leave it first. A player still booting reaches the menu by itself, and the card opens then.
            if (MenuSeen && (SceneManager.GetActiveScene()?.name ?? "") != MenuScene) ReturnToMenu();
        }

        /// <summary>
        /// The control port's <c>join MODE</c>: this player is a guest in a party (the Froglet Hub's Play together). The
        /// party's host opens the MODE card, which opens here too; once it is up this player presses its Start, as a
        /// guest does. Nothing is opened from here, and the host's intensity and seats stand.
        /// </summary>
        public static void Follow(string mode, bool hold = false)
        {
            ToyBoxRun.Leave();
            Mode = mode; Intensity = 0; Players = 0; Guest = true; Hold = hold;
            _cardAt = -1; _done = false; _configured = true; _held = false; _shutSince = -1;
            _waitLobby = CosmicShore.Gameplay.ArcadeConfigSyncManager.Instance;
            _waitGeneration = _waitLobby ? _waitLobby.CurrentLobby.Generation : 0;
            Console.WriteLine($"[arcade] join {mode}: waiting for the host's card{(hold ? " (Ready is the person's)" : "")}");
        }

        /// <summary>The card a held start (<see cref="Hold"/>) left open is up and set: Ready can be pressed now.</summary>
        public static bool CardReady => Wanted && Hold && !_done && _held && CardOpen();

        /// <summary>
        /// The person's Ready on a held start: presses the open card's Start, which is the game's own ready-up
        /// (ArcadeGameConfigureModal.OnStartGameClicked: ConfirmLocalPlayerReady). False when no card is open yet.
        /// </summary>
        public static bool ReadyNow()
        {
            if (!Wanted || _done) { Console.WriteLine("[arcade] ready: no card is waiting"); return false; }
            if (!CardReady) { Console.WriteLine("[arcade] ready: the card is not open yet"); return false; }
            Console.WriteLine($"[arcade] {Mode}: ready");
            Inspector.Arcade("start");
            _done = true;
            return true;
        }

        /// <summary>Forget the card that was asked for (the control port's <c>menu</c>).</summary>
        public static void Cancel() { Mode = null; Guest = false; Hold = false; _cardAt = -1; _done = false; _configured = false; _held = false; }

        /// <summary>Back to the main menu through the game's own SceneLoader, as the pause menu's Main Menu button goes.</summary>
        public static bool ReturnToMenu()
        {
            if ((SceneManager.GetActiveScene()?.name ?? "") == MenuScene) { Console.WriteLine("[arcade] already on the menu"); return true; }
            if (!MenuSeen) { Console.WriteLine("[arcade] still booting: the menu comes by itself"); return true; }
            var loader = CosmicShore.Engine.Object.FindAnyObjectByType<CosmicShore.Core.SceneLoader>();
            if (!loader) { Console.WriteLine("[arcade] no SceneLoader yet: the game has not finished booting"); return false; }
            Console.WriteLine("[arcade] back to the menu");
            loader.ReturnToMainMenu();
            return true;
        }

        public static void Tick(int frame)
        {
            // How long the menu has been up is kept whether or not a card is wanted, so a `play` sent to a player
            // that has sat on its menu starts at once instead of waiting the settle time again.
            string scene = SceneManager.GetActiveScene()?.name ?? "";
            if (scene != MenuScene) _menuSince = -1;
            else if (_menuSince < 0) { _menuSince = frame; MenuSeen = true; }
            if (string.IsNullOrWhiteSpace(Mode) || _done) return;
            if (Guest)
            {
                // the host's card, open here: wait a moment for it to finish building, then Start
                if (_cardAt < 0)
                {
                    if (CardOpen()) { Console.WriteLine($"[arcade] {Mode}: the host's card is open"); _cardAt = frame; _shutSince = -1; }
                    else if (Hold) Reopen();
                    return;
                }
                if (frame - _cardAt < StartAfter) return;
                if (!CardOpen()) { _cardAt = -1; _held = false; return; }
                if (Hold) { _held = true; return; }   // the person presses Ready (ReadyNow)
                Inspector.Arcade("start");
                _done = true;
                return;
            }
            if (_cardAt < 0)
            {
                if (_menuSince < 0 || frame - _menuSince < SettleFrames || ToyBoxRun.Leaving) return;
                Console.WriteLine($"[arcade] {Mode}: opening the card");
                Inspector.Arcade(Mode);
                _cardAt = frame;
                return;
            }
            if (frame - _cardAt < StartAfter) return;
            if (!_configured)
            {
                _configured = true;
                if (Intensity > 0) Inspector.Arcade($"intensity {Intensity}");
                if (Players > 0) Inspector.Arcade($"players {Players}");
                if (Intensity > 0 || Players > 0) { _cardAt = frame; return; }   // let the modal redraw before Start
            }
            if (Hold) { _held = true; return; }   // the person presses Ready (ReadyNow)
            Inspector.Arcade("start");
            _done = true;
        }

        static bool CardOpen()
        {
            if (Guest && Hold && !HostLobbyOpen()) return false;
            foreach (var m in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.UI.ArcadeGameConfigureModal>(CosmicShore.Engine.FindObjectsSortMode.None))
                if (m.isActiveAndEnabled && (!Hold || m.IsOpen) && m.OpenCard != null && string.Equals(m.OpenCard.Mode.ToString(), Mode, StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }

        /// <summary>The host's MODE card is open in the party, opened after this guest was told to wait.</summary>
        static bool HostLobbyOpen()
        {
            var lobby = CosmicShore.Gameplay.ArcadeConfigSyncManager.Instance;
            if (!lobby || !lobby.CurrentLobby.IsOpen) return false;
            if (lobby == _waitLobby && lobby.CurrentLobby.Generation == _waitGeneration) return false;   // from before
            return string.Equals(((CosmicShore.Data.GameModes)lobby.CurrentLobby.GameMode).ToString(), Mode, StringComparison.OrdinalIgnoreCase);
        }

        // A held guest the host's card did not reach: since when (wall time; a slow machine runs few frames).
        static double _shutSince = -1;
        static readonly System.Reflection.FieldInfo Applied = typeof(CosmicShore.UI.ArcadeGameConfigureModal)
            .GetField("_appliedLobbyGeneration", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);

        /// <summary>
        /// The host's card is open in the party but not on this guest's screen. Seen 2026-12-21 (two engines, the guest
        /// joining while its menu was still loading): the open landed, the menu's first screen then closed every modal,
        /// and the game's own catch-up (ArcadeGameConfigureModal.ReconcileClientLobby) counts that card as one the
        /// guest closed themselves, so it never comes back. This guest asked for that card (the Hub's Join), so after
        /// three seconds it is marked as never drawn, and the game's catch-up opens it within a second.
        /// </summary>
        static void Reopen()
        {
            if (!HostLobbyOpen()) { _shutSince = -1; return; }
            double now = Environment.TickCount64 / 1000.0;
            if (_shutSince < 0) { _shutSince = now; return; }
            if (now - _shutSince < 3) return;
            _shutSince = now;
            foreach (var m in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.UI.ArcadeGameConfigureModal>(CosmicShore.Engine.FindObjectsSortMode.None))
            {
                if (!m.isActiveAndEnabled || m.IsOpen || Applied == null || Applied.GetValue(m) is not int g || g == 0) continue;
                Console.WriteLine($"[arcade] {Mode}: the host's card did not open here (lobby {g} marked drawn): opening it again");
                Applied.SetValue(m, 0);
            }
        }
    }
}
