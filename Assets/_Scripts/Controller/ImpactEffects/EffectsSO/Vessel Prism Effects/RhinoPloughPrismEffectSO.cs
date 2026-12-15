using Unity.Mathematics;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.ECS;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's <b>Plow</b> (Space since the 2026-12-14 rework rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c>
    /// section 6): a cone with its tip on the horn tip (<see cref="RhinoPloughCone"/>). A prism the cone catches is thrown
    /// clear of the whole cone, straight out from the cone's axis on the side it already sat
    /// (<see cref="RhinoConeGeometry.RadialOut"/>: a prism above the nose goes up), far enough to clear the hull, and lands
    /// <b>energized</b>: when its slide ends it bursts (<see cref="RhinoEnergizeExecutor"/>, Charge). The <b>horn tip</b>
    /// destroys what it touches instead. Super-shielded mass is ploughed, never broken, except while the Rhino is
    /// <b>rushing</b> (<see cref="RhinoRushExecutor.BreaksSuperShielded"/>, Time): then the tip and the cone break it.
    /// Avalanche (Space level 5, the shove's chain reaction) gates here. Retired 2026-12-14: the trigger steer, Carry
    /// (Charge), Heft (Mass scaled the furrow; it is a fixed 20 u now) and Berm on the furrow (Berm now shields the trail
    /// laid while slowing, <see cref="VesselPrismController"/>).
    /// Replaces <see cref="VesselDamagePrismEffectSO"/> in the Rhino's vessel container only. Older design:
    /// <c>R_VesselActions/RHINO_PLOUGH.md</c>.
    ///
    /// <para>The move follows the platform's live-prism mover contract (the same one
    /// <c>ThreatGrove.PoseAndFly</c> and <c>BuilderPrismWorld.Settle</c> use): the transform —
    /// and with it the collider, spatial index and shell — is FINAL this frame, and the visual
    /// slides out from where it was on the prism clock's flight stamp
    /// (Docs/PRISM_ANIMATION.md §5 C5). So the hull leaves contact on the very next physics step
    /// and nothing per-frame runs on the CPU while the prism slides.</para>
    ///
    /// <para><b>A shoved prism is a MOVING prism</b> (<see cref="PrismMotion"/>, Docs/PRISM_MOTION.md): if its
    /// path out of the furrow runs into another prism, it stops there and both are destroyed, scored to the
    /// Rhino's pilot, and its energy bursts there. Only a clear path completes the shove.</para>
    ///
    /// <para>Runs on every peer, like the damage it replaces (prism contact is simulated per peer);
    /// the direction is read off the peer's own hull pose, so it agrees everywhere except for a prism
    /// struck dead on the axis.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "RhinoPloughPrismEffect",
        menuName = "ScriptableObjects/Impact Effects/Vessel - Prism/RhinoPloughPrismEffectSO")]
    public sealed class RhinoPloughPrismEffectSO : VesselPrismEffectSO
    {
        [Header("Clearance")]
        [Tooltip("Air left between the cone's surface and the shoved prism's near face, in world units. " +
                 "The clearance itself is measured from the hull colliders and the prism's own size, " +
                 "so this is only the gap on top of just-touching.")]
        [SerializeField, Min(0f)] float clearanceMargin = 1f;

        [Header("Throw")]
        [Tooltip("Extra distance per unit of ram speed, in seconds (distance = speed x this). " +
                 "A faster Rhino throws the furrow wider. 0 = every prism lands just clear of the hull.")]
        [SerializeField, Min(0f)] float throwSecondsOfSpeed = 0.12f;   // tripled 2026-11-09 (Garrett)

        [Tooltip("Ceiling on the speed-driven extra throw, in world units, so a rushing Rhino " +
                 "does not fling mass across the arena.")]
        [SerializeField, Min(0f)] float maxThrowDistance = 90f;   // tripled 2026-11-09 (Garrett)

        [Tooltip("World units added to every throw, at any speed, on top of the speed-driven throw. Fixed since the " +
                 "2026-12-14 rework (Heft, Mass, scaled it 20 to 60 until then).")]
        [SerializeField, Min(0f)] float furrowDistance = 20f;

        [Tooltip("'Unstoppable', base since 2026-11-19: the plough moves SUPER-shielded mass too. Off = super-shielded " +
                 "prisms are the immovable tier and only jiggle.")]
        [SerializeField] bool ploughSuperShielded = true;

        [Header("Horn tip")]
        [Tooltip("ON: a prism the horn tip touches is destroyed instead of ploughed (super-shielded ones only while rushing).")]
        [SerializeField] bool hornTipDestroys = true;

        [Tooltip("Speed of the impact the horn hands a prism it destroys, world units per second (throws the debris on).")]
        [SerializeField, Min(0f)] float hornImpactSpeed = 80f;

        [Header("Avalanche (Space level 5)")]
        [Tooltip("SPACE level-5 'Avalanche' (the shove's chain reaction): with this element's upgrade active a strike " +
                 "carries on - the next prism down the line within the chain reach is thrown on too, and its own strike can " +
                 "throw the next. None = never.")]
        [SerializeField] Element avalancheUpgradeElement = Element.Space;

        [Tooltip("How many further prisms one Avalanche can throw on, after the first strike.")]
        [SerializeField, Min(0)] int avalancheLinks = 5;

        [Tooltip("Avalanche: how far down the line a strike looks for the next prism, and how far it throws it, in world units.")]
        [SerializeField, Min(0f)] float avalancheReach = 30f;

        [Header("Slide")]
        [Tooltip("Seconds the prism's VISUAL takes to slide from where it was to where it now rests. " +
                 "Animation only: its collider is already at rest on the frame of the ram. An energized prism bursts " +
                 "when the slide ends.")]
        [SerializeField, Min(0.01f)] float slideSeconds = 0.25f;

        [Header("Attach")]
        [Tooltip("ON (default): a vessel RIDING a trail does not also plough it - riding and ramming " +
                 "are the same contact. Same guard as VesselDamagePrismEffectSO.")]
        [SerializeField] bool skipWhileAttached = true;

        public override void Execute(VesselImpactor impactor, PrismImpactor prismImpactee)
        {
            var status = impactor.Vessel.VesselStatus;
            if (skipWhileAttached && status.IsAttached) return;

            var prism = prismImpactee.Prism;
            if (!prism || prism.destroyed) return;

            var execs = status.ActionHandler ? status.ActionHandler.Executors : null;
            var rush = execs ? execs.Get<RhinoRushExecutor>() : null;
            var energize = execs ? execs.Get<RhinoEnergizeExecutor>() : null;
            bool rushing = rush && rush.BreaksSuperShielded;
            bool super = prism.prismProperties is { IsSuperShielded: true };

            var hull = status.ShipTransform;
            Vector3 forward = hull.forward;
            Vector3 right = hull.right;
            Vector3 prismPos = prism.transform.position;
            var cone = ConeOf(impactor.HullColliders);
            Vector3 tip = cone ? cone.TipWorld : hull.position;
            Vector3 impact = forward * Mathf.Max(hornImpactSpeed, status.Speed);

            // While rushing the horn and the cone break the wall itself (Time): the sanctioned break sequence.
            if (super && rushing)
            {
                RhinoStampede.CountPlough(status);
                prism.DeactivateShields();
                prism.Damage(impact, status.Domain, status.PlayerName, devastate: true);
                return;
            }

            // The horn tip destroys what it touches; super-shielded mass (outside a rush) is ploughed instead.
            if (hornTipDestroys && cone && !super &&
                RhinoConeGeometry.TouchesTip(tip, cone.TipRadius, prismPos, RhinoPlough.PrismHalfExtentAlong(prism, forward)))
            {
                RhinoStampede.CountPlough(status);
                prism.Damage(impact, status.Domain, status.PlayerName, devastate: true);
                return;
            }

            // Super-shielded mass is the immovable tier unless the plough is Unstoppable (base since 2026-11-19).
            if (!ploughSuperShielded && prism.AbsorbSuperShieldHit(status.Speed)) return;

            // Out from the cone's axis (through the horn tip along the hull's forward) on the side the prism sat.
            Vector3 dir = RhinoConeGeometry.RadialOut(prismPos - tip, forward, right);
            Vector3 origin = hull.position;
            float lateral = Vector3.Dot(prismPos - origin, dir);
            float hullReach = RhinoPlough.HullReach(impactor.HullColliders, origin, dir, 1f);
            float prismHalf = RhinoPlough.PrismHalfExtentAlong(prism, dir);
            float clearance = hullReach + prismHalf + clearanceMargin;
            float throwDistance = RhinoPlough.ThrowDistance(status.Speed, throwSecondsOfSpeed, maxThrowDistance, furrowDistance);

            // Idempotent by construction: a prism already clear of the hull is not shoved again,
            // so the second trigger callback of a multi-collider hull (or the shell tier and the
            // box tier both reporting one ram) is a no-op rather than a double throw.
            float shove = RhinoPlough.ShoveToward(lateral, 1f, clearance, throwDistance);
            if (shove == 0f) return;

            // Every prism thrown buys stampede time for the next omni crystal (RhinoStampedeByCrystalEffectSO).
            RhinoStampede.CountPlough(status);

            var abilities = status.ElementalAbilityHandler;
            var throwSettings = new ThrowSettings
            {
                LinksLeft = AvalancheActive(abilities) ? avalancheLinks : 0,
                ChainReach = avalancheReach,
                Unstoppable = ploughSuperShielded,
                Energize = energize,
            };
            Vector3 land = prismPos + dir * shove;
            Throw(prism, prismPos, land, throwSettings, status);
        }

        /// <summary>The cone among the hull's colliders (it is one of them), or null on a hull without one.</summary>
        static RhinoPloughCone ConeOf(Collider[] hull)
        {
            if (hull == null) return null;
            for (int i = 0; i < hull.Length; i++)
                if (hull[i] && hull[i].TryGetComponent(out RhinoPloughCone cone)) return cone;
            return null;
        }

        // Avalanche's gate: the Space level-5 bit, spelled out so the element table attributes it (any other authored
        // element still works through the general branch).
        bool AvalancheActive(R_VesselElementalAbilityHandler abilities)
        {
            if (avalancheUpgradeElement == Element.None || !abilities) return false;
            return avalancheUpgradeElement == Element.Space
                ? abilities.IsUpgradeActive(Element.Space)
                : abilities.IsUpgradeActive(avalancheUpgradeElement);
        }

        struct ThrowSettings
        {
            public float ChainReach;
            public int LinksLeft;
            public bool Unstoppable;
            public RhinoEnergizeExecutor Energize;
        }

        /// <summary>
        /// Moves <paramref name="prism"/> from <paramref name="from"/> toward <paramref name="land"/>. A prism in the way is
        /// struck - a shielded pair bounces, anything else breaks both, the energy bursts there (and, with Avalanche, the
        /// next prism down the line is thrown on). A clear path lands it at <paramref name="land"/>, energized.
        /// </summary>
        void Throw(Prism prism, Vector3 from, Vector3 land, ThrowSettings settings, IVesselStatus status)
        {
            Vector3 step = land - from;
            Vector3 dir = step.sqrMagnitude > 1e-8f ? step.normalized : Vector3.zero;
            if (PrismMotion.TrySweep(prism, from, land, out var struck, out var contact))
            {
                if (PrismMotion.Bounces(prism, struck))
                {
                    Rebound(prism, from, land, struck, contact, settings, status);
                    return;
                }

                // Avalanche: find the next prism down the line BEFORE this pair breaks (the probe sweeps the
                // struck prism's own box on along the throw).
                Prism next = null;
                float chain = settings.ChainReach;
                if (settings.LinksLeft > 0 && chain > 0f && dir != Vector3.zero)
                {
                    Vector3 sp = struck.transform.position;
                    if (PrismMotion.TrySweep(struck, sp, sp + dir * chain, out var n, out _) &&
                        n && n != prism && !n.destroyed)
                        next = n;
                }

                // Prism motion's collision rule: it stops where it met the other prism, and both go.
                Place(prism, contact);
                PrismMotion.Annihilate(prism, struck, (land - from) / slideSeconds, status.Domain, status.PlayerName,
                    PrismMotion.SingleMoverLevel());
                if (settings.Energize) settings.Energize.BurstAt(contact);

                if (next && !next.destroyed &&
                    (settings.Unstoppable || next.prismProperties is not { IsSuperShielded: true }))
                {
                    var chained = settings;
                    chained.LinksLeft--;
                    Vector3 np = next.transform.position;
                    Throw(next, np, np + dir * chain, chained, status);
                }
                return;
            }

            Land(prism, from, land, settings);
        }

        /// <summary>
        /// A shielded collision bounces (<see cref="PrismMotion.Bounces(Prism, Prism)"/>): the thrown prism meets the other
        /// at <paramref name="contact"/> and the rest of the throw rebounds off it (<see cref="PrismBounce.Rebound"/>), and
        /// neither is destroyed. A second prism in the way of the rebound stops it there, bouncing again, or both go if
        /// neither of that pair is shielded.
        /// </summary>
        void Rebound(Prism prism, Vector3 from, Vector3 end, Prism struck, Vector3 contact, ThrowSettings settings,
            IVesselStatus status)
        {
            Vector3 step = end - from;
            float t = step.sqrMagnitude > 1e-8f ? Vector3.Dot(contact - from, step) / step.sqrMagnitude : 1f;
            Vector3 normal = PrismBounce.Normal(contact, struck.transform.position, step);
            Vector3 rebound = PrismBounce.Rebound(contact, step, t, normal, PrismMotion.BounceRestitution);
            if (PrismMotion.TrySweep(prism, contact, rebound, out var second, out var secondContact))
            {
                if (!PrismMotion.Bounces(prism, second))
                {
                    Place(prism, secondContact);
                    PrismMotion.Annihilate(prism, second, (rebound - contact) / slideSeconds, status.Domain, status.PlayerName,
                        PrismMotion.SingleMoverLevel());
                    if (settings.Energize) settings.Energize.BurstAt(secondContact);
                    return;
                }
                rebound = secondContact;
            }
            Land(prism, from, rebound, settings);
        }

        void Land(Prism prism, Vector3 from, Vector3 at, ThrowSettings settings)
        {
            Slide(prism, from, at, slideSeconds);
            // Energized (Charge): it bursts when the slide ends.
            if (settings.Energize && !prism.destroyed) settings.Energize.Energize(prism, at, slideSeconds);
        }

        static void Place(Prism prism, Vector3 at)
        {
            prism.transform.position = at;
            if (prism.prismProperties != null) prism.prismProperties.position = at;
            prism.NotifyPositionChanged();
        }

        static void Slide(Prism prism, Vector3 start, Vector3 end, float seconds)
        {
            // prismProperties.position is kept in step the way FullAutoBlockShoot's mover keeps it -
            // nothing reads it today, but a cached position that lies is the next reader's bug.
            Place(prism, end);

            Vector3 flight = end - start;
            if (flight.sqrMagnitude < 1e-4f) return;
            // StampFlight's full vector is v * 2T / pi, so v = flight * pi / (2T).
            Vector3 v = flight * (Mathf.PI / (2f * seconds));
            var fv = new float3(v.x, v.y, v.z);
            Vector3 local;
            if (!PrismRenderService.StampFlight(in prism.RenderHandle, PrismClock.Now, seconds, fv))
            {
                // No Entities Graphics on this device (Docs/PRISM_ANIMATION.md §4.11): the same stamp and
                // envelope on the MeshRenderer, which clears itself at arrival. False everywhere else.
                if (!PrismMeshRendererStamps.StampFlight(prism.StampRenderer, PrismClock.Now, seconds, in fv))
                    return;
                local = prism.transform.InverseTransformPoint(start);
                PrismMeshRendererStamps.ResetBounds(prism.StampRenderer);
                PrismMeshRendererStamps.EncapsulateBoundsPoint(prism.StampRenderer,
                    new float3(local.x, local.y, local.z), 1f);
                return;
            }
            // The render bounds sit on the new anchor; cover the start too, or the sliding visual
            // frustum-culls against its resting box (BuilderPrismWorld.Settle does the same).
            local = prism.transform.InverseTransformPoint(start);
            PrismRenderService.EncapsulateBoundsPoint(in prism.RenderHandle,
                new float3(local.x, local.y, local.z), 1f);
        }
    }

    /// <summary>
    /// The plough's geometry, kept pure so it is testable without a scene
    /// (<c>RhinoPloughTests</c>). Every distance is measured along ONE axis: the direction the prism
    /// is thrown (the hull's right in the tests; out from the cone's axis in play).
    /// </summary>
    public static class RhinoPlough
    {
        /// <summary>+1 for a prism right of the centreline, -1 left. Dead centre goes right — an
        /// arbitrary but fixed tie-break, so the result never depends on float noise sign.</summary>
        public static float SideOf(float lateral) => lateral >= 0f ? 1f : -1f;

        /// <summary>
        /// The signed distance to move a prism along the hull's right axis. A prism whose centre
        /// already sits at least <paramref name="clearance"/> off the centreline is not moved (0);
        /// otherwise it lands at <c>clearance + throwDistance</c> on its own side.
        /// </summary>
        public static float LateralShove(float lateral, float clearance, float throwDistance)
            => ShoveToward(lateral, SideOf(lateral), clearance, throwDistance);

        /// <summary>
        /// The signed distance to move a prism along the hull's right axis so it lands on <paramref name="side"/>.
        /// A prism already at least <paramref name="clearance"/> out on that side is not moved (0); otherwise it lands
        /// at <c>clearance + throwDistance</c> on that side - across the centreline when the plough is steered away
        /// from the side it sat on.
        /// </summary>
        public static float ShoveToward(float lateral, float side, float clearance, float throwDistance)
        {
            float s = side >= 0f ? 1f : -1f;
            if (lateral * s >= clearance) return 0f;
            return s * (clearance + Mathf.Max(0f, throwDistance)) - lateral;
        }

        /// <summary>
        /// How far past the clearance a prism is thrown: the speed-driven throw (capped) plus the Space furrow, which
        /// does not depend on speed.
        /// </summary>
        public static float ThrowDistance(float speed, float throwSecondsOfSpeed, float maxThrowDistance, float furrow)
            => Mathf.Min(maxThrowDistance, Mathf.Abs(speed) * Mathf.Max(0f, throwSecondsOfSpeed)) + Mathf.Max(0f, furrow);

        /// <summary>Half-width of an oriented box along <paramref name="axis"/>: the support
        /// distance of the box from its centre in that direction.</summary>
        public static float BoxHalfExtentAlong(Vector3 axis, Vector3 boxRight, Vector3 boxUp,
                                               Vector3 boxForward, Vector3 halfSize)
            => Mathf.Abs(Vector3.Dot(axis, boxRight)) * halfSize.x
             + Mathf.Abs(Vector3.Dot(axis, boxUp)) * halfSize.y
             + Mathf.Abs(Vector3.Dot(axis, boxForward)) * halfSize.z;

        /// <summary>Half-width of an octahedron (vertices on its local axes at
        /// <paramref name="halfSize"/>) along <paramref name="axis"/> — a SHIELDED prism's shell
        /// once <paramref name="halfSize"/> is scaled by the shell's circumscribing scale.</summary>
        public static float OctahedronHalfExtentAlong(Vector3 axis, Vector3 right, Vector3 up,
                                                      Vector3 forward, Vector3 halfSize)
            => Mathf.Max(Mathf.Abs(Vector3.Dot(axis, right)) * halfSize.x,
               Mathf.Max(Mathf.Abs(Vector3.Dot(axis, up)) * halfSize.y,
                         Mathf.Abs(Vector3.Dot(axis, forward)) * halfSize.z));

        /// <summary>How far the hull reaches from <paramref name="origin"/> along
        /// <c>side * axis</c>: the furthest support point over every hull collider.</summary>
        public static float HullReach(Collider[] hull, Vector3 origin, Vector3 axis, float side)
        {
            Vector3 dir = axis * side;
            float reach = 0f;
            if (hull == null) return reach;
            foreach (var c in hull)
            {
                if (!c || !c.enabled) continue;
                Vector3 centre;
                float half;
                if (c is BoxCollider box)
                {
                    var t = box.transform;
                    centre = t.TransformPoint(box.center);
                    half = BoxHalfExtentAlong(dir, t.right, t.up, t.forward,
                        Vector3.Scale(box.size, Abs(t.lossyScale)) * 0.5f);
                }
                else
                {
                    // Anything else: its world AABB - conservative, so the prism lands a little wide.
                    var b = c.bounds;
                    centre = b.center;
                    half = Mathf.Abs(dir.x) * b.extents.x + Mathf.Abs(dir.y) * b.extents.y
                         + Mathf.Abs(dir.z) * b.extents.z;
                }
                reach = Mathf.Max(reach, Vector3.Dot(centre - origin, dir) + half);
            }
            return reach;
        }

        /// <summary>The prism's half-width along <paramref name="axis"/> — its box, or its
        /// octahedral shell when shielded (the shell is what the hull actually touches).</summary>
        public static float PrismHalfExtentAlong(Prism prism, Vector3 axis)
        {
            var t = prism.transform;
            Vector3 half = Abs(t.lossyScale) * 0.5f;
            if (prism.TryGetComponent(out BoxCollider box))
                half = Vector3.Scale(box.size, Abs(t.lossyScale)) * 0.5f;
            return prism.prismProperties is { IsShielded: true }
                ? OctahedronHalfExtentAlong(axis, t.right, t.up, t.forward,
                    half * OctahedronMeshGenerator.CIRCUMSCRIBING_SCALE)
                : BoxHalfExtentAlong(axis, t.right, t.up, t.forward, half);
        }

        static Vector3 Abs(Vector3 v) => new(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));
    }
}
