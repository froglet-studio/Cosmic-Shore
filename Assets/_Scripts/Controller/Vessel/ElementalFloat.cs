using CosmicShore.Data;
using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE element scaling channel: one authored parameter that interpolates on one element's
    /// live level between its value AT REST (<see cref="Min"/>) and its value at integer level 10
    /// (<see cref="Max"/>), extrapolated across the element system's full [-5, 15] band and
    /// optionally floored.
    ///
    /// <para><b>It is PARAMETER-addressed, and that is the whole point.</b> An ElementalFloat is
    /// serialized on the asset or component that owns the number it scales, so it can only ever
    /// reach that number. The retired alternative — <c>ElementalAbilityMapSO</c>'s
    /// <c>MultiplierAtFullLevel</c>, read through a generic <c>handler.Multiplier(element)</c> —
    /// addressed only an ELEMENT, so it had no way to name which parameter it scaled and every
    /// reader of that element got it. Measured before removal: of eight vessels, two used the
    /// fleet-wide boost-speed read legitimately, FOUR pinned their map entry to 1.0 purely to
    /// defend against it, and TWO (Rhino ramp ceiling, Serpent boost speed) were silently
    /// double-applying one element to one ability. See ELEMENT_SCALING_UNIFICATION.md.</para>
    ///
    /// <para><b>A multiplier is just an ElementalFloat whose Min is 1.</b> There is deliberately no
    /// Absolute/Multiplier mode: the arithmetic is identical and whether the result is a value or a
    /// factor is the consumer's business, not the data's. <see cref="Multiplier"/> is a factory for
    /// readability, not a second code path.</para>
    ///
    /// <para><b>The FLOOR is load-bearing, not defensive polish.</b> In the deficit band
    /// (<c>t &lt; 0</c>) an unfloored multiplier with a large <see cref="Max"/> goes negative — a
    /// debuffed Sparrow's gun-range factor reaches <c>1 + (9-1)(-0.5) = -3</c> — which inverts the
    /// parameter instead of weakening it. Every migrated multiplier authors one.</para>
    ///
    /// <para><b>The fleet floor rule (2026-11-16): a rising parameter's Floor is half its Min.</b> At the deficit
    /// band's bottom (level -5) an ability keeps at least half of what it does at rest, never less and never
    /// nothing, and every rising parameter on every hull feels the deficit the same way. A FALLING parameter
    /// (a cooldown, an interval, a minimum speed: Max &lt; Min) keeps its Floor as the guard on its level-15 end;
    /// its deficit side is already bounded by the band. <c>Tools/Build/elemental_floor_rule.py --check</c> holds it
    /// on every authored instance. ELEMENT_SCALING_UNIFICATION.md, "The fleet floor rule".</para>
    /// </summary>
    [Serializable]
    public class ElementalFloat
    {
        [Tooltip("Off = this parameter does not scale with any element; Value is used verbatim.")]
        [SerializeField] public bool Enabled;

        [Tooltip("The authored base. Returned verbatim when disabled or off-vessel. The legacy " +
                 "bound path keeps it in step with the live level, but ONLY on a MonoBehaviour " +
                 "host — on a ScriptableObject this is always exactly what was authored.")]
        [SerializeField] public float Value;

        [Tooltip("Value at the RESTING element level (normalized 0). For a multiplier this is " +
                 "almost always 1 — an element that only ever adds to the vessel's baseline.")]
        [SerializeField] float Min;

        [Tooltip("Value at integer element level 10 (normalized 1). Extrapolated, not clamped, " +
                 "across the deficit and overcharge bands.")]
        [SerializeField] float Max;

        [SerializeField] Element element;

        [Tooltip("Clamp the result from below. Required on any multiplier whose Max is far from " +
                 "1: the deficit band extrapolates below Min and can cross zero, which inverts " +
                 "the parameter rather than weakening it.")]
        [SerializeField] bool UseFloor;

        [Tooltip("The lower clamp applied when UseFloor is set. Fleet rule: half of Min on a rising parameter " +
                 "(Max > Min), so an ability keeps at least half its resting strength at level -5.")]
        [SerializeField] float Floor;

        IVessel vessel;
        string name;

        public ElementalFloat(float value)
        {
            Value = value;
        }

        /// <summary>
        /// A floored multiplier around an element's level: <paramref name="atRest"/> at the
        /// resting level, <paramref name="atFull"/> at integer level 10.
        ///
        /// <para>Used as a FIELD INITIALIZER at every migrated call site, and that is deliberate
        /// rather than belt-and-braces: Unity applies only the keys an asset's YAML actually
        /// carries, so a field added to the C# after an asset was last written is absent from that
        /// asset and <b>the initializer is the shipped value</b> (the vessel contract's rule 4-i).
        /// The asset YAML is authored to match, so the number is visible in the inspector and
        /// becomes authoritative the moment anyone re-saves.</para>
        /// </summary>
        public static ElementalFloat Multiplier(float atRest, float atFull, Element element,
            float floor) => new ElementalFloat(atRest)
            {
                Enabled = true,
                Min = atRest,
                Max = atFull,
                element = element,
                UseFloor = true,
                Floor = floor,
            };

        /// <summary>
        /// Live evaluation against the vessel's CURRENT element level. Returns the authored
        /// <see cref="Value"/> when disabled or when there is no ResourceSystem to read, so an
        /// off-vessel or pre-initialization call falls back to the authored base rather than to 0.
        /// </summary>
        public float EvaluateLive(IVesselStatus status)
        {
            if (!Enabled) return Value;
            var resources = status?.ResourceSystem;
            if (!resources) return Value;
            return Evaluate(resources);
        }

        /// <summary>
        /// The ONE formula. Both read paths route through it so they cannot disagree — they did
        /// before this existed, and only outside exact tenths, which is the hardest kind of
        /// disagreement to notice.
        ///
        /// <para><b>t is the CONTINUOUS normalized level</b>
        /// (<see cref="ResourceSystem.GetNormalizedLevel"/>), matching
        /// <see cref="ElementalScaling"/>. Both read paths previously used
        /// <c>GetLevel(element) / 10f</c>, which is <c>FloorToInt(normalized * 10) / 10</c> and so
        /// quantized to tenths. Crystal progression moves the level in exact tenths
        /// (<c>AdjustLevel(±0.1)</c>) and the two agree there; they diverge only while a temporary
        /// effect or comeback bonus is decaying — both continuous — where the quantized
        /// form steps and this one glides. No authored endpoint changes: both forms return
        /// <see cref="Min"/> at rest and <see cref="Max"/> at level 10.</para>
        ///
        /// <para>LerpUnclamped so the deficit (−5) and overcharge (+15) bands extrapolate beyond
        /// the authored endpoints instead of flattening against them.</para>
        /// </summary>
        float Evaluate(ResourceSystem resources)
            => EvaluateAtNormalizedLevel(resources.GetNormalizedLevel(element));

        /// <summary>
        /// The formula itself, against a normalized level supplied by the caller: 0 at rest, 1 at
        /// integer level 10, and the [-0.5, 1.5] band at the extremes.
        ///
        /// <para>Public and pure so the migrated multipliers can be asserted in edit mode without
        /// standing up a vessel, a ResourceSystem and a GameObject —
        /// <c>ElementalScalingUnificationTests</c> locks each one's rest / full / floored-deficit
        /// values, which is exactly what an asset edit could silently move.</para>
        ///
        /// <para>A DISABLED ElementalFloat returns its authored <see cref="Value"/> at every level,
        /// the same answer <see cref="EvaluateLive"/> and <see cref="EvaluateReplicated"/> give.
        /// Without that its zeroed Min/Max lerp to 0, so a caller asking "what is this at rest"
        /// (the Stoat's <c>BoostRatio</c> denominator, <c>Skimmer.ElementalScale01</c>) would
        /// divide by nothing the moment someone untoggled Enabled.</para>
        /// </summary>
        public float EvaluateAtNormalizedLevel(float normalizedLevel)
        {
            if (!Enabled) return Value;
            float value = Mathf.LerpUnclamped(Min, Max, normalizedLevel);
            return UseFloor ? Mathf.Max(Floor, value) : value;
        }

        public string Name
        {
            set { name = value; }
        }

        /// <summary>The element this value scales with (<see cref="Element.None"/> when unset).</summary>
        public Element ScaledElement => element;

        /// <summary>
        /// Evaluate at the vessel's REPLICATED integer level
        /// (<c>R_VesselElementalAbilityHandler.ReplicatedLevel</c>) rather than its local one, so
        /// every peer computes the SAME number. Use it wherever the value decides an outcome other
        /// machines also simulate — conserved mass laid on every peer, a drain applied on the
        /// victim's machine. <see cref="EvaluateLive"/> reads each machine's own copy of the level,
        /// and element levels never replicate.
        ///
        /// <para>Two costs, both stated: integer resolution (the HUD flowers' resolution), and the
        /// deficit band reads as level 0, since the replicated level is clamped to 0..15. Falls
        /// back to <see cref="EvaluateLive"/> off-vessel, where there is nothing to agree with.</para>
        /// </summary>
        public float EvaluateReplicated(IVesselStatus status)
        {
            if (!Enabled) return Value;
            var abilities = status?.ElementalAbilityHandler;
            if (abilities == null) return EvaluateLive(status);
            float value = EvaluateAtNormalizedLevel(abilities.ReplicatedLevel(element) / 10f);
            return value;
        }

        /// <summary>
        /// What the OWNER of this vessel gets from <see cref="EvaluateLive"/>, as closely as this machine can know:
        /// the live value on the owner and offline (unchanged, continuous), the owner's published level on a
        /// remote copy. Use it where the pilot's own continuous tuning must stay as it is and the other machines
        /// must follow it (the Swordfish's blade length and swing recovery).
        ///
        /// <para>It differs from <see cref="EvaluateReplicated"/>, which puts every machine, the owner included,
        /// on whole petals and reads a deficit as level 0. A remote copy here is still on whole petals above
        /// zero, and follows the owner's base level below it.</para>
        /// </summary>
        public float EvaluateAsOwner(IVesselStatus status)
        {
            if (!Enabled) return Value;
            var abilities = status?.ElementalAbilityHandler;
            return abilities && abilities.IsRemoteCopy
                ? EvaluateAtNormalizedLevel(abilities.RemoteOwnerLevel(element))
                : EvaluateLive(status);
        }

        public IVessel Vessel
        {
            set
            {
                vessel = value;

                if (Enabled)
                {
                    vessel.BindElementalFloat(name, element);
                    vessel.VesselStatus.ResourceSystem.OnElementLevelChange += ScaleValueWithLevel;
                }
            }
        }

        /// <summary>
        /// The legacy BOUND path: keeps <see cref="Value"/> in step so a consumer that reads the
        /// field directly sees the scaled number without asking.
        ///
        /// <para>The event's <c>level</c> argument is deliberately unused — it is the quantized
        /// integer, and this path reads the continuous level through <see cref="Evaluate"/> so the
        /// bound and live paths return the same number for the same state.</para>
        ///
        /// <para>It mutates a serialized field, which sounds like the vessel contract's rule 1
        /// ("never bind state to an SO asset") and is NOT: the only caller of the
        /// <see cref="Vessel"/> setter is <c>ElementalShipComponent.BindElementalFloats</c>,
        /// which reflects over <b>MonoBehaviour</b> fields only. So no ScriptableObject-hosted
        /// ElementalFloat is ever bound, and none can be dirtied by this. Measured 2026-09-18.</para>
        ///
        /// <para>The real hazard is the MIRROR of that: an ElementalFloat on a ScriptableObject
        /// read as <c>.Value</c> can never scale at all, whatever its asset authors. Three
        /// shipped that way and had never run once (Rhino trail ceiling, Rhino skimmer shrink,
        /// Sparrow muzzle speed). <c>Tools/Build/check_elemental_floats.py</c> is the gate.</para>
        ///
        /// <para>Nothing LIVE rides this path any more. Measured 2026-09-20: of the six
        /// ElementalFloat fields on the pre-<c>R_</c> <c>VesselActions/</c> generation, four sit
        /// on components no prefab, scene or asset references, and the two that ship (the
        /// Falcon/Shrike full-auto muzzle speed and the Urchin's gun lifetime) now read
        /// <see cref="EvaluateLive"/>. The four dead ones still read <c>.Value</c> and are
        /// proposed for deletion in Docs/ElementalAbilitySystem/BACKLOG.md 5.4c; until that lands,
        /// this method is what would keep them correct if anything ever carried one again.</para>
        /// </summary>
        void ScaleValueWithLevel(Element changed, int level)
        {
            if (changed != element) return;

            var resources = vessel?.VesselStatus?.ResourceSystem;
            // Unreachable: this handler is subscribed to that very ResourceSystem's event.
            if (!resources) return;

            Value = Evaluate(resources);
        }
    }
}
