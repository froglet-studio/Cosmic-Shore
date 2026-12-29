using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's TIME ability since the 2026-12-14 rework (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c> section
    /// 3): <b>Rush</b>, "shoot forward in a quick burst with a medium short cooldown. This will destroy supershielded prisms."
    /// A tap (pad A, Space, left mouse on the one-mouse scheme, the one big button on a phone) adds a burst of
    /// <c>max(floor, share x speed)</c> on top of the throttle target, eased out over <see cref="RushSeconds"/>. While the
    /// burst lasts (plus <see cref="RushGraceSeconds"/>) the horn and the cone destroy super-shielded prisms
    /// (<see cref="RhinoPloughPrismEffectSO"/>). Time shortens the cooldown.
    ///
    /// <para>Level 5, <b>Invulnerable</b> (Time): the Rhino cannot lose petals or take any debuff, from any source, for the
    /// rush plus <see cref="InvulnerableTailSeconds"/> (Garrett 2026-12-14: the rush window, not always on). It is the
    /// Stampede's ward (<see cref="VesselTimedElementalWard"/>, warding everything).</para>
    ///
    /// <para>Stateless: the cooldown lives on <see cref="RhinoRushExecutor"/> (vessel skill rule 1). This asset kept the
    /// old plough-steer action's guid (the LT / RT steer retired with the rework: the triggers are the throttle now).</para>
    /// </summary>
    [CreateAssetMenu(fileName = "RhinoRushAction",
        menuName = "ScriptableObjects/Vessel Actions/RhinoRushActionSO")]
    public sealed class RhinoRushActionSO : ShipActionSO
    {
        [Header("Burst")]
        [Tooltip("The least a Rush adds, u/s: three cruises from a standstill, a real jolt at low throttle.")]
        [SerializeField, Min(0f)] float kickFloor = 150f;

        [Tooltip("A Rush adds this share of the hull's speed when that is more than the floor: 0.35 at top speed (1400) " +
                 "is about 490 u/s, enough to read as a lunge.")]
        [SerializeField, Range(0f, 2f)] float kickShare = 0.35f;

        [Tooltip("Seconds the burst lasts, eased out (a half cosine), like the Grizzly's rush.")]
        [SerializeField, Range(0.05f, 2f)] float rushSeconds = 0.4f;

        [Tooltip("Seconds after the burst that the horn still breaks super-shielded mass (the trailing contact).")]
        [SerializeField, Range(0f, 1f)] float rushGraceSeconds = 0.1f;

        [Header("Device")]
        [Tooltip("ON for the copy bound to the trigger-side input (RightStickAction: the left mouse button on the one-mouse " +
                 "scheme). A pad's RT raises that same input but is the throttle there, so a press made on a pad is ignored.")]
        [SerializeField] bool ignoreOnGamepad;

        [Header("Cooldown (Time)")]
        [Tooltip("TIME: seconds between rushes. 4 at rest, 1.5 at Time 10 (\"medium short\"), never under 1.")]
        [SerializeField] ElementalFloat cooldownSeconds = ElementalFloat.Multiplier(4f, 1.5f, Element.Time, 1f);

        [Header("Invulnerable (Time level 5)")]
        [Tooltip("The level-5 that makes a rush invulnerable. None = never.")]
        [SerializeField] Element invulnerableUpgradeElement = Element.Time;

        [Tooltip("Seconds the ward outlasts the burst.")]
        [SerializeField, Range(0f, 5f)] float invulnerableTailSeconds = 1f;

        public float KickFloor => kickFloor;
        public float KickShare => kickShare;
        public float RushSeconds => rushSeconds;
        public float RushGraceSeconds => rushGraceSeconds;
        public float InvulnerableTailSeconds => invulnerableTailSeconds;
        public float Cooldown(IVesselStatus status) => Mathf.Max(1f, cooldownSeconds.EvaluateReplicated(status));

        /// <summary>The Time level-5 bit, spelled out so the element table attributes the gate.</summary>
        public bool InvulnerableUnlocked(IVesselStatus status)
        {
            var abilities = status?.ElementalAbilityHandler;
            if (!abilities || invulnerableUpgradeElement == Element.None) return false;
            return invulnerableUpgradeElement == Element.Time
                ? abilities.IsUpgradeActive(Element.Time)
                : abilities.IsUpgradeActive(invulnerableUpgradeElement);
        }

        public override void StartAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
        {
            if (ignoreOnGamepad && vesselStatus?.InputStatus is { ActiveInputDevice: InputDeviceType.Gamepad }) return;
            var rush = execs ? execs.Get<RhinoRushExecutor>() : null;
            if (rush) rush.TryRush(this, vesselStatus);
        }

        public override void StopAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus) { }
    }
}
