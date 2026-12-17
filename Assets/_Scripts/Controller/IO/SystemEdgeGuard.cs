using UnityEngine;
using UnityEngine.InputSystem.LowLevel;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Keeps the phone's own exit gestures out of flight. The game runs full screen with the system
    /// bars hidden (Android's sticky immersive mode), so the first swipe down from the top edge, or
    /// up from the bottom edge, only brings the bars back for a moment - and Android still hands
    /// that same finger to the game. Flight read it as a thumb, the vessel lurched, and a player
    /// trying to leave fought the game for the gesture.
    ///
    /// <para>Two rules, both decided per touch and both stateless apart from the focus time:</para>
    /// <list type="bullet">
    /// <item>A touch that STARTS in the top or bottom edge band (<see cref="TouchControlProfileLibrarySO.SystemEdgeMillimetres"/>
    /// on the glass) belongs to the system and never flies.</item>
    /// <item>While the app does not have focus (the notification shade or the recent-apps view is
    /// over it) no touch flies, and a touch that began before focus came back stays out for its
    /// whole life, so the finger that closed the shade does not land as a thumb.</item>
    /// </list>
    /// Phones only: a desktop or Editor touch screen has no system edge gestures.
    /// </summary>
    public static class SystemEdgeGuard
    {
        const float MillimetresPerInch = 25.4f;
        const float FallbackDpi = 160f; // Android's baseline density, for a device that reports 0

        static double s_focusRegainedAt;
        static bool s_hadFocus = true;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_focusRegainedAt = 0d;
            s_hadFocus = true;
        }

        /// <summary>True on a phone or tablet player, the only place system edge gestures exist.</summary>
        public static bool Active => Application.isMobilePlatform && !Application.isEditor;

        /// <summary>
        /// Called once per frame by the touch strategy before it reads touches. Returns false while
        /// the app has no focus: no touch may fly then.
        /// </summary>
        public static bool BeginFrame()
        {
            if (!Active) return true;

            bool focused = Application.isFocused;
            if (focused && !s_hadFocus) s_focusRegainedAt = InputState.currentTime;
            s_hadFocus = focused;
            return focused;
        }

        /// <summary>
        /// True when a touch that started at <paramref name="startScreenPosition"/> at
        /// <paramref name="startTime"/> belongs to the system, not to flight.
        /// </summary>
        public static bool Owns(Vector2 startScreenPosition, double startTime)
        {
            if (!Active) return false;
            return startTime < s_focusRegainedAt || InSystemEdge(startScreenPosition);
        }

        /// <summary>
        /// True when a press at <paramref name="screenPoint"/> is in the system edge band, or the app has
        /// no focus. For a pointer handler (an ability card) that has no touch start time.
        /// </summary>
        public static bool OwnsPress(Vector2 screenPoint) =>
            Active && (!Application.isFocused || InSystemEdge(screenPoint));

        static bool InSystemEdge(Vector2 screenPoint)
        {
            var library = TouchControlProfileLibrarySO.Instance;
            float mm = library ? library.SystemEdgeMillimetres : TouchControlProfileLibrarySO.DefaultSystemEdgeMillimetres;
            return InEdgeBand(screenPoint.y, Screen.height, BandPixels(mm, Screen.dpi));
        }

        /// <summary>The edge band's height in pixels for <paramref name="millimetres"/> at <paramref name="dpi"/>.</summary>
        public static float BandPixels(float millimetres, float dpi) =>
            Mathf.Max(0f, millimetres) * (dpi > 0f ? dpi : FallbackDpi) / MillimetresPerInch;

        /// <summary>True when screen row <paramref name="y"/> is within <paramref name="band"/> of the top or bottom edge.</summary>
        public static bool InEdgeBand(float y, float screenHeight, float band) =>
            band > 0f && (y < band || y > screenHeight - band);
    }
}
