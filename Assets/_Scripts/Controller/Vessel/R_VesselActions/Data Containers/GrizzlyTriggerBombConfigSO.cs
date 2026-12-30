using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using FMODUnity;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Tuning for the Grizzly's TRIGGER BOMBS - LT and RT each own one bomb. See
    /// GRIZZLY_TRIGGER_BOMBS.md.
    ///
    /// Per trigger there are two gestures (plant and pop, Yash, 2026-12-30; Docs/Studios/GRIZZLY_BOMB_LAB.md):
    ///   TAP (a pull let go inside <c>plantTapSeconds</c>) -> PLANT: the bomb appears already frozen, just ahead of
    ///        the muzzle; the trigger's next PULL pops it - and a Grizzly inside its own blast is LAUNCHED AWAY FROM IT
    ///   HOLD, then release -> THROW, the gesture before 2026-12-30, the charged cannon's (GRIZZLY_CHARGED_CANNON.md)
    ///        with PRESSURE in place of hold time:
    ///   pull    -> arm (the peak analog pressure of this pull is the bomb's size)
    ///   release -> fire: spend ammo for that size, launch a visible bomb
    ///   pull    -> freeze the bomb where it is
    ///   release -> detonate it
    /// A pop that throws the pilot forward with the bomb close behind is a CLEAN POP and gives powder back; a blast
    /// taken while RUSHING throws along the nose instead of away from the bomb (the design owner's ask, 2026-11-25).
    ///
    /// <b>Only the trigger detonates a bomb.</b> It never goes off on a clock or on contact. It
    /// CRUISES - constant velocity, no drag, no range limit (<see cref="Projectile.Cruises"/>) -
    /// THROUGH prisms (lighting them as it passes - LIT, Docs/LIT.md) until the trigger freezes it
    /// or it touches another vessel, which freezes it too; the next release blows it (design
    /// asks, 2026-10-08).
    ///
    /// <b>Pressure is the commitment.</b> One number - the peak pressure - sets the ammo spent,
    /// the bomb's visible size and the blast's size together, so a feather tap is a cheap pop
    /// and a full squeeze is an expensive launch. A pull the ammo pool cannot pay for in full
    /// fires the biggest bomb it CAN pay for; a pool below the smallest bomb fizzles.
    ///
    /// Wired directly on <see cref="GrizzlyTriggerBombExecutor"/> (shared by both trigger
    /// actions) so a missing wire shows in the inspector.
    /// </summary>
    [CreateAssetMenu(fileName = "GrizzlyTriggerBombConfig", menuName = "ScriptableObjects/Vessel Actions/Grizzly Trigger Bomb Config")]
    public class GrizzlyTriggerBombConfigSO : ScriptableObject
    {
        [Header("Pressure -> size")]
        [SerializeField, Tooltip("Trigger pressure (0-1) that yields the SMALLEST bomb. Anything at or below it is a minimum bomb.")]
        [Range(0f, 1f)] float pressureForMinBomb = 0.1f;
        [SerializeField, Tooltip("Trigger pressure (0-1) that yields the BIGGEST bomb. Set under 1 because many triggers never report a full 1.0.")]
        [Range(0f, 1f)] float pressureForMaxBomb = 0.95f;
        [SerializeField, Tooltip("Shape of the pressure -> size curve. 1 = linear, >1 makes the top of the pull matter more.")]
        [Range(0.25f, 4f)] float pressureExponent = 1f;

        [Header("Ammo")]
        [SerializeField, Tooltip("Index of the Ammo resource in the Grizzly's ResourceSystem (Energy is 0 and belongs to the charged cannon).")]
        int ammoIndex = 1;
        [SerializeField, Tooltip("Ammo a minimum bomb costs (fraction of a full pool).")]
        float minAmmoCost = 0.08f;
        [SerializeField, Tooltip("Ammo a maximum bomb costs (fraction of a full pool).")]
        float maxAmmoCost = 0.35f;

        [Header("Projectile")]
        [SerializeField, Tooltip("Muzzle speed ADDED to the hull's own velocity, u/s. The bomb then CRUISES at that velocity - no drag, no range limit - until the trigger or another vessel freezes it, so it always leaves faster than the Grizzly that fired it.")]
        float projectileSpeed = 180f;
        [SerializeField, Tooltip("Visible bomb scale of a minimum bomb. Small on purpose: a bomb is a little hot thing that becomes a huge blast (design ask, 2026-10-08).")]
        float minProjectileScale = 2f;
        [SerializeField, Tooltip("Visible bomb scale of a maximum bomb - still small; the glow halo (GrizzlyBombVisual) carries the read.")]
        float maxProjectileScale = 4f;
        [SerializeField, Tooltip("Degrees each trigger's bomb is yawed off the muzzle (LT left, RT right) so the two bombs read as two.")]
        float sideYawDegrees = 3f;

        [Header("Plant and pop (a tap plants the bomb at your nose)")]
        [SerializeField, Tooltip("A pull let go inside this many seconds is a TAP: it PLANTS the bomb, already frozen, just ahead of the muzzle, and the trigger's next PULL pops it. A longer pull throws the bomb down range (pull again to freeze it, let go to blow it). 0 = no planting: every pull throws, the gesture before 2026-12-30.")]
        float plantTapSeconds = 0.2f;
        [SerializeField, Tooltip("How far ahead of the muzzle a planted bomb sits, world units. Close, so at cruise the hull is over it and past it in a moment.")]
        float plantAheadDistance = 6f;
        [SerializeField, Tooltip("A planted bomb is at least this size (0-1) whatever pressure the tap reached: a quick tap on an analog trigger rarely reads a full squeeze. 1 = every planted bomb is a full bomb; 0 = the tap's peak pressure sizes it, as it sizes a thrown bomb.")]
        [Range(0f, 1f)] float plantSizeFloor = 1f;

        [Header("Clean pop (powder back for a well-timed pop)")]
        [SerializeField, Tooltip("A pilot's own blast that throws them FORWARD with the bomb within this many world units is a CLEAN POP: it gives powder back. 0 = no clean pops.")]
        float cleanPopRadius = 15f;
        [SerializeField, Tooltip("Ammo a clean pop of a FULL bomb gives back (fraction of a full pool). A smaller bomb gives back the same share of what it cost, so a pop always costs something. 0 = no clean pops.")]
        float cleanPopRefund = 0.2f;
        [SerializeField, Tooltip("How squarely forward a clean pop's throw must point: the least dot product of the throw's direction and the nose. 0.5 = within 60 degrees of the nose.")]
        [Range(-1f, 1f)] float cleanPopMinForward = 0.5f;
        [SerializeField, Min(0f), Tooltip("SPACE level 5, Wide Pop: the clean pop's radius while the pilot's Space upgrade is live (world units). It never narrows the clean pop, and a pop still has to be inside the blast.")]
        float widePopRadius = 25f;

        [Header("Rush launch (B: along the nose through the blast)")]
        [SerializeField, Tooltip("While a Grizzly Rush burst (B) is live, a blast that catches the pilot throws them ALONG THE NOSE instead of away from the bomb, whatever side the bomb is on (the design owner's ask, 2026-11-25; first built on the branch grizzly-v4). Same strength and falloff as the away launch. Off = Rush changes nothing.")]
        bool rushLaunchesForward = true;
        [SerializeField, Tooltip("Seconds after a Rush burst ends that still count as rushing, so a blast that lands a frame late still throws along the nose.")]
        float rushLaunchGraceSeconds = 0.15f;

        [Header("Elements")]
        [SerializeField, Tooltip("SPACE (the Trigger Bombs card): the throw's reach. Multiplies the muzzle speed, so a bomb gets " +
                                 "further out in the same pull-release-pull: x1 at rest (180 u/s) to x1.35 at Space 10 (243 u/s, " +
                                 "still under the 250 u/s the design owner called too fast on 2026-10-16). Moved here from the " +
                                 "retired charged cannon (2026-12-11, canon finding empty-scalings).")]
        ElementalFloat throwReach = ElementalFloat.Multiplier(1f, 1.35f, Element.Space, 1f);
        [SerializeField, Tooltip("CHARGE (the Dig In card): a bomb fired while DUG IN blasts wider - blast scale, and with it the " +
                                 "rival harm, the prisms caught and the self-launch, x1 at rest to x1.5 at Charge 10. Read at the " +
                                 "fire, off the replicated stance (IsTranslationRestricted), so every peer sizes the same blast. " +
                                 "Dig in and bombard (2026-12-11, canon finding tempo-leaks).")]
        ElementalFloat dugInBlast = ElementalFloat.Multiplier(1f, 1.5f, Element.Charge, 1f);

        [Header("Blast")]
        [SerializeField, Tooltip("Explosion prefab(s) spawned at detonation. Spawned with AffectSelfOverride OFF: the pilot's own domain is spared (own trail shields, teammates untouched); enemy mass and pilots are hit and knocked back. The pilot's own launch is applied by the executor (Self Launch below).")]
        AOEExplosion[] aoePrefabs;
        [SerializeField, Tooltip("Blast scale of a minimum bomb. Reach is half the scale.")]
        float minBlastScale = 20f;
        [SerializeField, Tooltip("Blast scale of a maximum bomb. Reach is half the scale: 40 u. One radius for the self-launch, rival harm and prisms (Garrett, 2026-11-20: smaller radius, launch kept).")]
        float maxBlastScale = 80f;

        [Header("Self launch (away from the bomb)")]
        [SerializeField, Tooltip("A Grizzly inside its own blast is thrown AWAY FROM THE BOMB at blast scale / ExplosionDuration x this, capped by Self Launch Ceiling. 11.25 keeps the launch of the 50-200 blast at x4.5 now the blast is 20-80 (Garrett, 2026-11-20).")]
        float selfLaunchMultiplier = 11.25f;
        [SerializeField, Tooltip("The velocity ceiling a bomb launch may reach, u/s. Every other shove a vessel takes shares VesselTransformer's 100 u/s cap; a live bomb launch raises it to this for its own lifetime only (ShipVelocityModifier.ceiling). 300 = three times the shared cap, which a full squeeze used to sit on.")]
        float selfLaunchCeiling = 300f;
        [SerializeField, Tooltip("Seconds the launch lasts (cosine ease-out, VesselTransformer.ModifyVelocity).")]
        float selfLaunchSeconds = 1f;
        [SerializeField, Tooltip("Launch strength at the blast's EDGE as a fraction of the strength at the bomb. 1 = flat; lower rewards blowing it close.")]
        [Range(0f, 1f)] float selfLaunchEdgeStrength = 0.5f;

        [Header("Colour")]
        [SerializeField, Tooltip("Fallback DANGER colour, used only when the theme palette authors none (SO_ColorSet.GetDangerSignalColor answers alpha 0). The shipped palette's danger rim wins.")]
        Color fallbackDangerColor = new(1f, 0.072f, 0.105f, 1f);
        [SerializeField, Tooltip("How far each trigger's bomb is rotated off the danger hue, in HSV hue (0-1). LT turns one way (toward crimson-magenta), RT the other (toward red-orange), so the two bombs are both DANGER and still told apart.")]
        [Range(0f, 0.2f)] float sideHueShift = 0.045f;

        [Header("Autopilot")]
        [SerializeField, Tooltip("An AUTOPILOT presses no triggers (AIPilot writes stick and throttle only), so without this an AI Grizzly never bombs. While AIPilot.AutoPilotEnabled the executor taps a trigger while the stick is inside this band - PLANTING a full bomb at its nose - flies over it and pops it behind: a launch. (With planting off, Plant Tap Seconds 0, it fires the bomb, freezes it Ai Freeze Distance ahead and detonates it behind.) 0 disables the drive.")]
        [Range(0f, 1f)] float aiFireStickBand = 0.35f;
        [SerializeField, Tooltip("With planting off only: how far ahead of the hull an autopilot freezes a THROWN bomb, world units. Must sit well inside the blast radius (maxBlastScale / 2) or the launch misses the hull.")]
        float aiFreezeDistance = 4.6f;
        [FormerlySerializedAs("aiDetonateDistance")]
        [SerializeField, Tooltip("An autopilot flies PAST its frozen bomb and detonates it once it is this far behind the hull, world units - the launch is away from the bomb, so behind you is forward.")]
        float aiDetonateBehindDistance = 14f;
        [SerializeField, Tooltip("Seconds between autopilot bombs, so the two triggers alternate rather than fire together.")]
        float aiFireIntervalSeconds = 0.6f;
        [SerializeField, Tooltip("An autopilot AIMS its launch: it detonates a frozen bomb once the line from the bomb through the hull points within this many degrees of what it is after (AIPilot.ObjectivePosition, the next ring in a race) - the launch is a straight throw away from the bomb that the hull cannot steer, so an unaimed one throws it off line. If the hull is about to leave the blast first, it detonates anyway. 180 = the old drive (fly Ai Detonate Behind Distance past the bomb, then blow it).")]
        [Range(0f, 180f)] float aiLaunchAimDegrees = 25f;
        [SerializeField, Tooltip("An aimed launch waits until the hull is at least this far from its bomb, world units, so 'away from the bomb' is a real direction.")]
        float aiLaunchMinSeparation = 6f;
        [SerializeField, Tooltip("An autopilot fires a bomb only while what it is after (AIPilot.ObjectivePosition) is at least this far away, world units, so a throw that cannot be steered does not carry it far past a near ring. 0 = no limit.")]
        float aiLaunchMinRange = 100f;

        [Header("Audio")]
        [SerializeField, Tooltip("FMOD event played when a bomb is fired. Leave empty for silence.")]
        EventReference fireEvent;
        [FormerlySerializedAs("bombEvent")]
        [SerializeField, Tooltip("FMOD event played when a bomb detonates. Leave empty for silence.")]
        EventReference detonateEvent;

        public float PressureForMinBomb => pressureForMinBomb;
        public float PressureForMaxBomb => pressureForMaxBomb;
        public float PressureExponent => pressureExponent;
        public int AmmoIndex => ammoIndex;
        public float MinAmmoCost => minAmmoCost;
        public float MaxAmmoCost => maxAmmoCost;
        public float ProjectileSpeed => projectileSpeed;
        public ElementalFloat ThrowReach => throwReach;
        public ElementalFloat DugInBlast => dugInBlast;

        /// <summary>Space: the muzzle speed for <paramref name="status"/>'s pilot (the owner's level on every peer).</summary>
        public float ProjectileSpeedFor(IVesselStatus status) =>
            projectileSpeed * Mathf.Max(1f, throwReach.EvaluateAsOwner(status));

        /// <summary>Charge: the blast multiplier for a bomb fired by <paramref name="status"/> - the dial while dug in, else 1.</summary>
        public float DugInBlastFor(IVesselStatus status) =>
            status != null && status.IsTranslationRestricted ? Mathf.Max(1f, dugInBlast.EvaluateAsOwner(status)) : 1f;
        public float SideYawDegrees => sideYawDegrees;
        public float PlantTapSeconds => plantTapSeconds;
        public float PlantAheadDistance => plantAheadDistance;
        public float PlantSizeFloor => plantSizeFloor;
        public float CleanPopRadius => cleanPopRadius;
        public float CleanPopRefund => cleanPopRefund;
        public float WidePopRadius => widePopRadius;

        /// <summary>How far behind the hull a bomb may be for its pop to be clean: <see cref="CleanPopRadius"/>, or the
        /// wider <see cref="WidePopRadius"/> while the pilot's Space level-5 upgrade (Wide Pop) is live.</summary>
        public float CleanPopRadiusFor(bool widePop) =>
            widePop && cleanPopRadius > 0f ? Mathf.Max(cleanPopRadius, widePopRadius) : cleanPopRadius;
        public bool RushLaunchesForward => rushLaunchesForward;
        public float RushLaunchGraceSeconds => rushLaunchGraceSeconds;
        public AOEExplosion[] AoePrefabs => aoePrefabs;
        public float MinBlastScale => minBlastScale;
        public float MaxBlastScale => maxBlastScale;
        public float AiFireStickBand => aiFireStickBand;
        public float AiFreezeDistance => aiFreezeDistance;
        public float AiDetonateBehindDistance => aiDetonateBehindDistance;
        public float SelfLaunchMultiplier => selfLaunchMultiplier;
        public float SelfLaunchSeconds => selfLaunchSeconds;
        public float SelfLaunchEdgeStrength => selfLaunchEdgeStrength;
        public float SelfLaunchCeiling => selfLaunchCeiling;
        public Color FallbackDangerColor => ColorTrace.Retrace(ColorTrace.World, fallbackDangerColor);
        public float SideHueShift => sideHueShift;
        public float AiFireIntervalSeconds => aiFireIntervalSeconds;
        public float AiLaunchAimDegrees => aiLaunchAimDegrees;
        public float AiLaunchMinSeparation => aiLaunchMinSeparation;
        public float AiLaunchMinRange => aiLaunchMinRange;
        public EventReference FireEvent => fireEvent;
        public EventReference DetonateEvent => detonateEvent;

        /// <summary>
        /// Is a pull held for <paramref name="heldSeconds"/> a TAP, which plants the bomb, and not a hold, which
        /// throws it? Never while planting is off (<see cref="PlantTapSeconds"/> 0). Pure; edit-mode tested.
        /// </summary>
        public bool IsPlantTap(float heldSeconds) => plantTapSeconds > 0f && heldSeconds <= plantTapSeconds;

        /// <summary>The size of a PLANTED bomb whose tap read <paramref name="pressureSize01"/>: never under
        /// <see cref="PlantSizeFloor"/>, because a quick tap rarely reads a full squeeze. Pure; edit-mode tested.</summary>
        public float PlantedSize(float pressureSize01) => Mathf.Max(Mathf.Clamp01(pressureSize01), plantSizeFloor);

        /// <summary>
        /// Which way a pilot's own blast throws them: away from the bomb (<paramref name="bombToHull"/>; sitting on
        /// it, the nose stands in) - unless <paramref name="rushing"/> and <see cref="RushLaunchesForward"/>: then
        /// along the nose, whatever side the bomb is on. Unit length. Pure; edit-mode tested.
        /// </summary>
        public Vector3 LaunchDirection(Vector3 bombToHull, Vector3 hullForward, bool rushing)
        {
            if (rushing && rushLaunchesForward) return hullForward.normalized;
            float d = bombToHull.magnitude;
            return d > 0.01f ? bombToHull / d : hullForward.normalized;
        }

        /// <summary>
        /// Is this a CLEAN POP: the hull inside the blast (<paramref name="blastRadius"/>), the bomb within
        /// <see cref="CleanPopRadius"/> of it, and the throw (<see cref="LaunchDirection"/>) pointing forward by at
        /// least <c>cleanPopMinForward</c>? A bomb still ahead of the nose throws the pilot back, so it is never
        /// clean; neither is one popped from the blast's far edge. <paramref name="widePop"/> is the pilot's Space
        /// level-5 upgrade: the same rule from further away (<see cref="CleanPopRadiusFor"/>). Pure; edit-mode tested.
        /// </summary>
        public bool IsCleanPop(Vector3 bombToHull, Vector3 hullForward, bool rushing, float blastRadius, bool widePop = false)
        {
            if (cleanPopRadius <= 0f || cleanPopRefund <= 0f) return false;
            float d = bombToHull.magnitude;
            if (d > blastRadius || d > CleanPopRadiusFor(widePop)) return false;
            return Vector3.Dot(LaunchDirection(bombToHull, hullForward, rushing), hullForward.normalized) > cleanPopMinForward;
        }

        /// <summary>The ammo a clean pop of a bomb of <paramref name="size01"/> gives back: <see cref="CleanPopRefund"/>
        /// for a full bomb, the same share of its cost for a smaller one. Pure; edit-mode tested.</summary>
        public float CleanPopRefundForSize(float size01) =>
            maxAmmoCost > 1e-5f ? Mathf.Max(0f, cleanPopRefund) * AmmoCostForSize(size01) / maxAmmoCost : 0f;

        /// <summary>Peak trigger pressure (0-1) -> bomb size (0-1). Pure; edit-mode tested.</summary>
        public float SizeForPressure(float pressure)
        {
            float lo = Mathf.Min(pressureForMinBomb, pressureForMaxBomb);
            float hi = Mathf.Max(pressureForMinBomb, pressureForMaxBomb);
            float t = hi - lo <= 1e-5f ? (pressure >= hi ? 1f : 0f) : Mathf.Clamp01((pressure - lo) / (hi - lo));
            return Mathf.Pow(t, pressureExponent);
        }

        /// <summary>
        /// One trigger's bomb colour: <paramref name="danger"/> (alpha 0 = no palette colour, use
        /// <see cref="FallbackDangerColor"/>) rotated <see cref="SideHueShift"/> one way for LT and
        /// the other for RT, saturation and brightness kept. Pure but for the fallback, which is the worn colour
        /// set's; edit-mode tested.
        /// </summary>
        public Color BombColor(bool leftTrigger, Color danger)
        {
            var c = danger.a > 0f ? danger : FallbackDangerColor;
            Color.RGBToHSV(c, out float h, out float sat, out float v);
            h = Mathf.Repeat(h + (leftTrigger ? -sideHueShift : sideHueShift), 1f);
            var shifted = Color.HSVToRGB(h, sat, v);
            shifted.a = 1f;
            return shifted;
        }

        public float AmmoCostForSize(float size01) => Mathf.Lerp(minAmmoCost, maxAmmoCost, Mathf.Clamp01(size01));
        public float ProjectileScaleForSize(float size01) => Mathf.Lerp(minProjectileScale, maxProjectileScale, Mathf.Clamp01(size01));
        public float BlastScaleForSize(float size01) => Mathf.Lerp(minBlastScale, maxBlastScale, Mathf.Clamp01(size01));

        /// <summary>
        /// The size actually fired for a pull that asked for <paramref name="requestedSize01"/>
        /// with <paramref name="ammo"/> in the pool: the request when the pool can pay for it,
        /// else the biggest bomb the pool CAN pay for, else -1 (fizzle - the pool cannot buy
        /// even a minimum bomb). Pure; edit-mode tested.
        /// </summary>
        public float AffordableSize(float requestedSize01, float ammo)
        {
            float size = Mathf.Clamp01(requestedSize01);
            if (ammo + 1e-5f >= AmmoCostForSize(size)) return size;
            if (ammo + 1e-5f < minAmmoCost) return -1f;
            float span = maxAmmoCost - minAmmoCost;
            return span <= 1e-5f ? 0f : Mathf.Clamp01((ammo - minAmmoCost) / span);
        }
    }
}
