using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The reworked Urchin's SPACE ability, Snipe (rework rw-urchin-1xe8jv, <c>URCHIN_REWORK.md</c> 4).
    /// Only while riding a trail: the scope comes out as the hull latches and lights the prism the
    /// shot would hit. TAP for one long-range spike; HOLD and RELEASE to charge it, so it sprays a
    /// chain of spikes where it lands (the count from CHARGE, as Burst's chain). SPACE is how far
    /// every spike flies (the spike asset's reach curve, shared so Burst and Snipe can never
    /// disagree about what a Space level buys).
    /// </summary>
    [CreateAssetMenu(fileName = "UrchinSnipeAction",
        menuName = "ScriptableObjects/Vessel Actions/Urchin Snipe")]
    public class UrchinSnipeActionSO : ShipActionSO
    {
        [Header("Shared curves")]
        [Tooltip("The Urchin's spike ability: its Space reach curve, Charge depth curve and chain " +
                 "volley count are the ones Snipe uses, so the two weapons scale as one.")]
        [SerializeField] UrchinSpikeActionSO spikeCurves;

        [Header("The long spike")]
        [Tooltip("Muzzle speed before the Space reach multiplier. Twice a Burst spike's 60 so it " +
                 "reads as a shot, not a net.")]
        [SerializeField, Min(1f)] float projectileSpeed = 120f;

        [Tooltip("Seconds the spike flies: 120 u/s x 3 s = 360 u at Space 0.")]
        [SerializeField, Min(0.1f)] float projectileTime = 3f;

        [SerializeField, Min(0.1f)] float projectileScale = 1f;

        [Tooltip("Seconds between shots, tap or charged.")]
        [SerializeField, Min(0f)] float cooldownSeconds = 0.5f;

        [Header("Charge (hold, release)")]
        [Tooltip("A hold shorter than this is a tap: one spike, no chain.")]
        [SerializeField, Range(0.05f, 2f)] float minChargeSeconds = 0.35f;

        [Tooltip("Hold this long for a full charge (Burst's window).")]
        [SerializeField, Range(0.2f, 10f)] float maxChargeSeconds = 2.5f;

        [Header("Scope")]
        [Tooltip("Seconds between scope probes. Never per-frame: a probe is one segment query.")]
        [SerializeField, Range(0.02f, 1f)] float scopeProbeSeconds = 0.1f;

        [Tooltip("Radius of the probe segment, world units: about a spike's width.")]
        [SerializeField, Min(0.1f)] float scopeProbeRadius = 2f;

        [Tooltip("How lit the targeted prism is drawn (Prism.SetColorLift, the per-prism selected look).")]
        [SerializeField, Range(0f, 1f)] float scopeLift = 0.6f;

        [Tooltip("Seconds the lit look fades in and out, so the mark never pops.")]
        [SerializeField, Min(0f)] float scopeFadeSeconds = 0.12f;

        public UrchinSpikeActionSO SpikeCurves => spikeCurves;
        public float ProjectileSpeed => projectileSpeed;
        public float ProjectileTime => projectileTime;
        public float ProjectileScale => projectileScale;
        public float CooldownSeconds => cooldownSeconds;
        public float MinChargeSeconds => Mathf.Max(0f, minChargeSeconds);
        public float MaxChargeSeconds => Mathf.Max(MinChargeSeconds + 0.01f, maxChargeSeconds);
        public float ScopeProbeSeconds => scopeProbeSeconds;
        public float ScopeProbeRadius => scopeProbeRadius;
        public float ScopeLift => scopeLift;
        public float ScopeFadeSeconds => scopeFadeSeconds;

        /// <summary>0 at the minimum hold, 1 at a full charge.</summary>
        public float Charge01(float heldSeconds)
            => Mathf.Clamp01((heldSeconds - MinChargeSeconds) / (MaxChargeSeconds - MinChargeSeconds));

        /// <summary>SPACE -> reach, from the spike asset's curve (x1 at rest, x2.5 at Space 10).</summary>
        public float ResolveRangeScale(IVesselStatus status)
            => spikeCurves ? spikeCurves.ResolveRangeScale(status) : 1f;

        /// <summary>How far the long spike flies at this vessel's Space level.</summary>
        public float ResolveRange(IVesselStatus status)
            => projectileSpeed * ResolveRangeScale(status) * projectileTime;

        /// <summary>
        /// Spikes a charged shot sprays where it lands: from 2 at the minimum hold to the CHARGE
        /// level's first chain volley (Burst's) at a full one. Pure in its inputs.
        /// </summary>
        public static int ChargedChainVolley(float charge01, int fullVolley)
            => fullVolley < 2 ? 0 : Mathf.Clamp(Mathf.RoundToInt(Mathf.Lerp(2, fullVolley, Mathf.Clamp01(charge01))), 2, 16);

        public override void StartAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
            => execs?.Get<UrchinSnipeActionExecutor>()?.Begin(this);

        public override void StopAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
            => execs?.Get<UrchinSnipeActionExecutor>()?.End(this);
    }
}
