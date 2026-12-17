using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The one place that decides whether a phone may turn upright (Shombith, 2026-11-08: the portrait plan). Three things
    /// can allow it:
    /// <list type="bullet">
    /// <item><b>The boot</b>: the splash and the sign-in scene, from launch until the menu takes over
    /// (Shombith, 2026-12-01: the intro scenes follow how the phone is held). <c>MenuOrientation</c> ends it.</item>
    /// <item><b>The menu</b> (<c>MenuOrientation</c>): the app shell while Menu_Main is Ready.</item>
    /// <item><b>A seat</b> (<see cref="CrewOrientation"/>): the local person flies a crew whose seat plays held upright
    /// (<see cref="IUprightSeat"/>; the Goby and Pistol: upright is the Pistol's view), in a game or in the Toybox.</item>
    /// </list>
    /// With none, the screen is landscape, as the flight cameras and touch controls are built for: every other vessel
    /// turns nothing. A new scene clears the seat's allowance (a crew that went away with its scene leaves no
    /// allowance behind); the menu re-states its own when it wakes.
    ///
    /// <para><b>The loading hold</b> (<see cref="HoldForLoading"/>): while the loading cover is up
    /// (<c>SceneTransitionManager</c>), the screen keeps the orientation it has and does not follow the phone. A turn
    /// rebuilds the surface, every canvas and every screen-sized render target, and in the middle of a scene load that
    /// froze the phone; held, the turn waits and happens once, when the cover lifts. The one turn a hold still makes is
    /// the one a landscape-only scene needs before it loads (an upright menu launching a game).</para>
    ///
    /// <para>The Wrasse's seat still turns the screen itself (<c>SeatOrientation.Portrait</c>, a fixed orientation, not
    /// auto-rotation); this policy only writes when an allowance changes, so it never fights that.</para>
    /// </summary>
    public static class ScreenOrientationPolicy
    {
        public enum Source
        {
            Menu = 0,
            Seat = 1,
        }

        static bool _menu, _seat, _boot, _held;

        /// <summary>Whether anything allows the phone to turn upright now.</summary>
        public static bool PortraitAllowed => _menu || _seat || _boot;

        /// <summary>Whether the boot (the splash and the sign-in scene) still allows the phone to turn upright.</summary>
        public static bool BootAllowsPortrait => _boot;

        /// <summary>Whether the loading hold keeps the screen where it is.</summary>
        public static bool Held => _held;

        /// <summary>Allow or stop portrait for <paramref name="source"/>. The screen is written when the answer changes,
        /// and on every menu call (a menu state change re-states the lock, as <c>MenuOrientation</c> always did).</summary>
        public static void Allow(Source source, bool allow)
        {
            bool before = PortraitAllowed;
            if (source == Source.Menu) _menu = allow; else _seat = allow;
            if (source == Source.Menu || PortraitAllowed != before) Apply();
        }

        /// <summary>The menu's word: its own allowance and, once it is past its own loading, that the boot is over. One
        /// write, so a menu that takes over from an upright boot never turns the screen twice.</summary>
        public static void MenuSays(bool allowPortrait, bool bootOver)
        {
            if (bootOver) _boot = false;
            Allow(Source.Menu, allowPortrait);
        }

        /// <summary>Keep the screen where it is (<paramref name="hold"/>) while something heavy loads, or let it follow the
        /// phone again. Called by the loading cover when it comes up and when it has fully lifted.</summary>
        public static void HoldForLoading(bool hold)
        {
            if (_held == hold) return;
            _held = hold;
            Apply();
        }

        /// <summary>Put the allowance back on the screen after something else wrote it.</summary>
        public static void Reassert()
        {
            if (PortraitAllowed) Apply();
        }

        /// <summary>
        /// A pilot's input started (<see cref="DeviceOrientationHandler"/>). With nothing allowing portrait and no hold,
        /// the screen is fixed landscape-left, as flight has always been (no turning between the two landscapes under a
        /// tilting thumb). Otherwise the policy stands: an upright menu, boot or seat is not turned sideways and back,
        /// which was two turns in one frame every time a menu vessel spawned.
        /// </summary>
        public static void PilotInputStarted()
        {
            if (PortraitAllowed || _held)
            {
                Apply();
                return;
            }
            Screen.autorotateToPortrait = false;
            Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = false;
            Screen.autorotateToLandscapeRight = false;
            if (Screen.orientation != ScreenOrientation.LandscapeLeft) Screen.orientation = ScreenOrientation.LandscapeLeft;
        }

        /// <summary>The orientation the screen shows: <paramref name="reported"/> when it names one, else read from the
        /// screen's shape (a screen left on auto-rotation can report that instead of where it is).</summary>
        public static ScreenOrientation Showing(ScreenOrientation reported, int width, int height) => reported switch
        {
            ScreenOrientation.Portrait or ScreenOrientation.PortraitUpsideDown
                or ScreenOrientation.LandscapeLeft or ScreenOrientation.LandscapeRight => reported,
            _ => height > width ? ScreenOrientation.Portrait : ScreenOrientation.LandscapeLeft,
        };

        /// <summary>Where a held screen stays: where it is, except that an upright screen with nothing allowing upright
        /// turns to landscape-left (the one turn a load still makes: into a landscape-only scene).</summary>
        public static ScreenOrientation HeldOrientation(ScreenOrientation showing, bool portraitAllowed) =>
            !portraitAllowed && showing is ScreenOrientation.Portrait or ScreenOrientation.PortraitUpsideDown
                ? ScreenOrientation.LandscapeLeft
                : showing;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _menu = _seat = _held = false;
            _boot = true;
            SceneManager.activeSceneChanged -= OnSceneChanged;
            SceneManager.activeSceneChanged += OnSceneChanged;
        }

        // Before the first scene: the boot allows upright, so a phone launched upright starts upright and the splash lays
        // itself out for it (AdaptiveCanvasScaler). The project's own setting already auto-rotates; this states it.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ApplyAtLaunch() => Apply();

        static void OnSceneChanged(Scene from, Scene to)
        {
            if (_seat) Allow(Source.Seat, false);
        }

        static void Apply()
        {
            if (_held) Hold();
            else if (PortraitAllowed) AllowPortrait();
            else LockLandscape();
        }

        static void Hold()
        {
            var want = HeldOrientation(Showing(Screen.orientation, Screen.width, Screen.height), PortraitAllowed);
            Screen.autorotateToPortrait = false;
            Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = false;
            Screen.autorotateToLandscapeRight = false;
            if (Screen.orientation != want) Screen.orientation = want;
        }

        static void AllowPortrait()
        {
            Screen.autorotateToPortrait = true;
            Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = true;
            Screen.autorotateToLandscapeRight = true;
            if (Screen.orientation != ScreenOrientation.AutoRotation) Screen.orientation = ScreenOrientation.AutoRotation;
        }

        static void LockLandscape()
        {
            Screen.autorotateToPortrait = false;
            Screen.autorotateToPortraitUpsideDown = false;
            if (Screen.orientation != ScreenOrientation.LandscapeLeft && Screen.orientation != ScreenOrientation.LandscapeRight)
                Screen.orientation = ScreenOrientation.LandscapeLeft;
        }
    }
}
