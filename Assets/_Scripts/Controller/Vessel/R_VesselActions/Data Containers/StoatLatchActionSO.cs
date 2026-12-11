using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Stoat's neck latch on its button (LT, <c>InputEvents.LeftStickAction</c>; <c>R_VesselActions/STOAT_LATCH.md</c>).
    /// A PRESS-and-forget ability: the press lunges, the lunge runs on its own clock, and the release means nothing
    /// (vessel rule 37: a release that cancelled would zero every autopilot latch, whose press and release land together).
    /// The asset is shared and stateless; the lunge lives on <see cref="StoatLatchExecutor"/>.
    /// </summary>
    [CreateAssetMenu(fileName = "StoatLatchAction", menuName = "ScriptableObjects/Vessel Actions/Stoat Latch")]
    public sealed class StoatLatchActionSO : ShipActionSO
    {
        // Implicit-bool, never ?. - a destroyed executor is a Unity null that ?. would call into.
        public override void StartAction(ActionExecutorRegistry executors, IVesselStatus status)
        {
            var exec = executors ? executors.Get<StoatLatchExecutor>() : null;
            if (exec) exec.Press();
        }

        public override void StopAction(ActionExecutorRegistry executors, IVesselStatus status) { }
    }
}
