using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's held THROTTLE button (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c> section 2): while held it
    /// moves the set throttle <see cref="direction"/> at the throttle's own rate
    /// (<see cref="RhinoVesselTransformer.HoldThrottle"/>). Bound to the Mass card's input (LeftStickAction), so lowering the
    /// throttle, which is what grows the trail (Braker Maker), is the Mass card's press: the right mouse button or Left
    /// Shift on the one-mouse scheme, the Mass card on a phone. A pad's LT raises the same input but reads its analog
    /// travel in the transformer, so a press made on a pad is ignored here (<see cref="ignoreOnGamepad"/>).
    /// </summary>
    [CreateAssetMenu(fileName = "RhinoThrottleDownAction",
        menuName = "ScriptableObjects/Vessel Actions/RhinoThrottleActionSO")]
    public sealed class RhinoThrottleActionSO : ShipActionSO
    {
        [Tooltip("-1 lowers the throttle while held, +1 raises it.")]
        [SerializeField, Range(-1, 1)] int direction = -1;

        [Tooltip("ON: a press made on a pad does nothing (the pad's triggers move the throttle by their analog travel).")]
        [SerializeField] bool ignoreOnGamepad = true;

        public int Direction => direction;

        public override void StartAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
        {
            if (ignoreOnGamepad && vesselStatus?.InputStatus is { ActiveInputDevice: InputDeviceType.Gamepad }) return;
            if (vesselStatus?.VesselTransformer is RhinoVesselTransformer rhino) rhino.HoldThrottle(direction);
        }

        public override void StopAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
        {
            if (vesselStatus?.VesselTransformer is RhinoVesselTransformer rhino) rhino.HoldThrottle(0);
        }
    }
}
