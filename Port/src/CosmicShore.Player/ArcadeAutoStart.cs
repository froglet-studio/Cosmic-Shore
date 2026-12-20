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

        /// <summary>True when this run was asked to start an arcade card (<c>--arcade MODE</c>).</summary>
        public static bool Wanted => !string.IsNullOrWhiteSpace(Mode);

        const string MenuScene = "Menu_Main";
        const int SettleFrames = 90, StartAfter = 45;   // let the menu finish building; let the card's modal open
        static int _menuSince = -1, _cardAt = -1;
        static bool _done, _configured;

        /// <summary>True once the main menu has been up: the boot (sign-in, first-run prompts) is behind this run.</summary>
        public static bool MenuSeen { get; private set; }

        /// <summary>idle (nothing asked, or the last card was started), menu (waiting for the menu), card (its modal is open), started.</summary>
        public static string Phase => !Wanted ? "idle" : _done ? "started" : _cardAt < 0 ? "menu" : "card";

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
        public static void Begin(string mode, int intensity, int players)
        {
            Mode = mode; Intensity = intensity; Players = players; Guest = false;
            _cardAt = -1; _done = false; _configured = false;
            Console.WriteLine($"[arcade] play {mode}{(intensity > 0 ? " I" + intensity : "")}{(players > 0 ? $", {players} seats" : "")}");
            // A game is on: leave it first. A player still booting reaches the menu by itself, and the card opens then.
            if (MenuSeen && (SceneManager.GetActiveScene()?.name ?? "") != MenuScene) ReturnToMenu();
        }

        /// <summary>
        /// The control port's <c>join MODE</c>: this player is a guest in a party (the Froglet Hub's Play together). The
        /// party's host opens the MODE card, which opens here too; once it is up this player presses its Start, as a
        /// guest does. Nothing is opened from here, and the host's intensity and seats stand.
        /// </summary>
        public static void Follow(string mode)
        {
            Mode = mode; Intensity = 0; Players = 0; Guest = true;
            _cardAt = -1; _done = false; _configured = true;
            Console.WriteLine($"[arcade] join {mode}: waiting for the host's card");
        }

        /// <summary>Forget the card that was asked for (the control port's <c>menu</c>).</summary>
        public static void Cancel() { Mode = null; Guest = false; _cardAt = -1; _done = false; _configured = false; }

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
                if (_cardAt < 0) { if (HostCardOpen()) { Console.WriteLine($"[arcade] {Mode}: the host's card is open"); _cardAt = frame; } return; }
                if (frame - _cardAt < StartAfter) return;
                if (!HostCardOpen()) { _cardAt = -1; return; }
                Inspector.Arcade("start");
                _done = true;
                return;
            }
            if (_cardAt < 0)
            {
                if (_menuSince < 0 || frame - _menuSince < SettleFrames) return;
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
            Inspector.Arcade("start");
            _done = true;
        }

        static bool HostCardOpen()
        {
            foreach (var m in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.UI.ArcadeGameConfigureModal>(CosmicShore.Engine.FindObjectsSortMode.None))
                if (m.isActiveAndEnabled && m.OpenCard != null && string.Equals(m.OpenCard.Mode.ToString(), Mode, StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }
    }
}
