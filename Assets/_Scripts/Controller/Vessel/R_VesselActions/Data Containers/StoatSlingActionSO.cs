using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The trigger of the Stoat's slingshot (<c>R_VesselActions/STOAT.md</c>), bound to
    /// <c>InputEvents.RightStickAction</c> (RT) since 2026-12-09: the press places a black hole where
    /// the right stick's reticle is, the release lets a swing go. Both edges carry meaning, so this
    /// is a real SO with a body, the <c>GibbonArmActionSO</c> shape. The asset is SHARED and
    /// STATELESS; every per-vessel number lives on <see cref="StoatSlingExecutor"/>. The left
    /// trigger is the neck latch's, so the left asset is bound to nothing on the prefab.
    /// </summary>
    [CreateAssetMenu(fileName = "StoatSlingAction", menuName = "ScriptableObjects/Vessel Actions/Stoat Sling")]
    public sealed class StoatSlingActionSO : ShipActionSO
    {
        [Tooltip("The trigger this asset was authored for. The reticle picks the hole's side now; the autopilot presses the Right one.")]
        [SerializeField] StoatSlingExecutor.Side side = StoatSlingExecutor.Side.Left;

        public StoatSlingExecutor.Side Side => side;

        // Implicit-bool, never ?. — a destroyed executor is a Unity null that ?. would call into.
        public override void StartAction(ActionExecutorRegistry executors, IVesselStatus status)
        {
            var exec = executors ? executors.Get<StoatSlingExecutor>() : null;
            if (exec) exec.BeginHold();
        }

        public override void StopAction(ActionExecutorRegistry executors, IVesselStatus status)
        {
            var exec = executors ? executors.Get<StoatSlingExecutor>() : null;
            if (exec) exec.Release();
        }
    }
}
