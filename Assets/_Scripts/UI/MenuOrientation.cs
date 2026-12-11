using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// Lets a phone turn upright in the menus and only there (Docs/MENU_REDESIGN_B.md section 138; Shombith, 2026-11-06:
    /// "we do need support for potrait mode unlocked", menus only). While Menu_Main is <see cref="MainMenuState.Ready"/>
    /// the screen auto-rotates between landscape and portrait, and the canvas lays itself out upright
    /// (<see cref="AdaptiveCanvasScaler"/>, <see cref="PortraitRect"/>). While the menu is still loading (None,
    /// Initializing) the boot's allowance stands, so a phone held upright through the splash stays upright
    /// (<see cref="EndsBoot"/>). Freestyle, a game launch and leaving the scene take both allowances away, and the screen locks landscape-left again unless the person flies a
    /// crew seat played upright (<see cref="ScreenOrientationPolicy"/>, the Goby's Pistol).
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI/Menu Orientation")]
    public class MenuOrientation : MonoBehaviour
    {
        [Tooltip("The menu's state machine: portrait is allowed only while it is Ready.")]
        [SerializeField] private MainMenuController menu;

        /// <summary>Whether a menu state lets the phone turn upright.</summary>
        public static bool AllowsPortrait(MainMenuState state) => state == MainMenuState.Ready;

        /// <summary>Whether the menu is past its own loading, so the boot's allowance (the splash and the sign-in scene
        /// follow how the phone is held) ends. Until then an upright boot stays upright while the menu loads under the
        /// cover, instead of being turned sideways for the load and back up once the menu is Ready.</summary>
        public static bool EndsBoot(MainMenuState state) => state is not (MainMenuState.None or MainMenuState.Initializing);

        private void OnEnable()
        {
            if (!menu) return;
            menu.OnStateChanged += OnState;
            OnState(menu.CurrentState);
        }

        private void OnDisable()
        {
            if (menu) menu.OnStateChanged -= OnState;
            ScreenOrientationPolicy.MenuSays(false, bootOver: true);
        }

        // One policy decides (ScreenOrientationPolicy): a crew seat played upright (the Goby's Pistol in the Toybox) may
        // still allow portrait while the menu does not.
        private static void OnState(MainMenuState state) =>
            ScreenOrientationPolicy.MenuSays(AllowsPortrait(state), EndsBoot(state));
    }
}
