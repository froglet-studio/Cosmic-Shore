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

        /// <summary>True when this run was asked to start an arcade card (<c>--arcade MODE</c>).</summary>
        public static bool Wanted => !string.IsNullOrWhiteSpace(Mode);

        const string MenuScene = "Menu_Main";
        const int SettleFrames = 90, StartAfter = 45;   // let the menu finish building; let the card's modal open
        static int _menuSince = -1, _cardAt = -1;
        static bool _done, _configured;

        public static void Tick(int frame)
        {
            if (string.IsNullOrWhiteSpace(Mode) || _done) return;
            string scene = SceneManager.GetActiveScene()?.name ?? "";
            if (_cardAt < 0)
            {
                if (scene != MenuScene) { _menuSince = -1; return; }
                if (_menuSince < 0) _menuSince = frame;
                if (frame - _menuSince < SettleFrames) return;
                Console.WriteLine($"[arcade] --arcade {Mode}: opening the card");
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
    }
}
