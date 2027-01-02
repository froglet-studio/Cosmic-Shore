using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// "Look behind me." HELD, not toggled: the gameplay camera is on the rear vantage for
    /// exactly as long as <b>C</b> (keyboard) or <b>D-pad down</b> (pad) is held.
    ///
    /// <para>One predicate, in one place, for the same reason <see cref="OverviewGesture"/> is:
    /// the view a pilot gets is a property of the PLATFORM, not of a vessel or a mode, so the
    /// gesture has to mean the same thing everywhere and there must be exactly one thing to
    /// read when asking what it is bound to. It is polled by <c>InputController</c>, which is
    /// already local-pilot gated and pause gated — a remote replica, an AI hull and a paused
    /// game cannot fire it.</para>
    ///
    /// <para><b>It reads the live button and carries no state.</b> A remembered flag could survive
    /// a scene load, a device swap or an editor play-mode exit and disagree with what the player
    /// is holding. Letting go is <c>VesselRearView.Hold</c>'s job: it lapses on any frame nobody
    /// renews it, so a pause mid-hold cannot leave the camera facing backwards.</para>
    ///
    /// <para><b>Why D-pad down</b> (Garrett, 2026-10-27). It was LB + RB together until the
    /// shoulders were given to the pilot: LB opens the pilot's vision and RB grabs the payload
    /// (<c>Docs/Pilots/CALLSIGNS.md</c>), so a shoulder chord would fire all three at once. D-pad
    /// down is free in flight: left and right are <see cref="PilotSwapGesture"/>'s, and the
    /// theater's D-pad transport (<c>TheaterGesture</c>) is only read while the local pilot's
    /// input is paused, which is exactly when this gesture is not polled.</para>
    ///
    /// <para>Read here rather than routed through <c>InputEvents</c> on purpose: this is a camera
    /// gesture, not a vessel ability, and putting it in the ability map would make it something
    /// a hull could fail to author.</para>
    /// </summary>
    public static class RearViewGesture
    {
        public static bool Held()
        {
            var keyboard = Keyboard.current;
            if (keyboard != null && keyboard.cKey.isPressed) return true;

            var pad = Gamepad.current;
            return pad != null && pad.dpad.down.isPressed;
        }
    }
}
