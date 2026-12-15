using CosmicShore.Data;
using CosmicShore.Utility;
using Reflex.Injectors;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Scarab's SHOVE (design: R_VesselActions/SCARAB.md §3.4; the class keeps its old
    /// "cavitation" name, a vestige of the mantis kit it came from, because modes and tools address
    /// it by type) — the punch that rides the dash. Fires along the JUKE direction whenever the pilot dashes and the
    /// blast is off cooldown: it shreds prisms, kills fauna (a creature dies when its body prisms
    /// are destroyed — platform-wide since Wildlife Liberation, so this needs no fauna-specific
    /// code), debuffs opposing pilots caught in it through the explosion's vessel-effect container,
    /// and launches an Astro League ball it reaches.
    ///
    /// A SWEPT PLATE, not a sphere. The blast is a circular disc whose face normal is the dash
    /// direction — so it lies flat ACROSS the vessel's course — starting centred on the hull and
    /// sweeping along its own normal (<see cref="AOECylindricalExplosion"/>). Everything it claims
    /// is thrown the way the plate travelled rather than away from a point, which is what makes it
    /// read as a slap that carries mass down-range instead of a bomb that blooms.
    ///
    /// ITS SIZE IS THE HULL'S SIZE, MEASURED, NOT AUTHORED. The plate's radius is
    /// <see cref="radiusPerVesselRadius"/> × the vessel's own collider radius and its length a
    /// further multiple of that radius (<c>AOECylindricalExplosion.lengthPerRadius</c>), read live off
    /// <see cref="VesselImpactor.HullColliders"/> at fire time. So the punch is stated as a
    /// RELATIONSHIP to the ship rather than as a second number beside it: reshape the Scarab's hull
    /// collider and the blast follows, with nothing left behind to drift.
    ///
    /// THE DASH IS FREE; ONLY THE BLAST IS PACED. <see cref="ScarabJukeController"/> has no
    /// cooldown of its own, so a pilot can juke as often as they like — this component simply
    /// declines to fire while it is recharging. That split is deliberate: dodging is mobility and
    /// should never be rationed, while the destructive punch is a resource.
    ///
    /// TIME sets how often the shove fires, CHARGE how wide it hits (canon finding:tempo-leaks, Garrett's overnight
    /// build 2026-12-11). The wait is <see cref="cooldownSeconds"/> times <see cref="cooldownScale"/>: 4.25 s at rest down
    /// to 2.125 s at Time 10 as shipped on Scarab.prefab. A faster recharge is a rate, Time's verb, so the same numbers
    /// that Charge carried from 2026-11-11 (Garrett: "scarab charge parameter can switch to the cooldown on its shove
    /// plate") now read the pilot's Time level. Charge keeps a STRIKE reading on the same plate: <see cref="plateRadiusScale"/>
    /// widens the punch x1 at rest to x1.5 at Charge 10 (the plate's length follows its radius on the blast prefab, so a
    /// charged shove claims a bigger slab of the sea). Both are read at the pilot's REPLICATED level when the plate fires,
    /// so every machine that runs the dash agrees. From 2026-10-29 to 2026-11-10 Charge scaled the shove's petal bite
    /// instead (x1 -> x2.5), a dial in whole petals and too coarse to tune; the bite stays the flat price. The retired
    /// Charge-5 "Cavitation Shear" (shielded prisms destroyed outright) stays retired.
    ///
    /// CHARGE 5 — "BACKDRAFT": THE PLATE CLAIMS ITS OWN MIRROR IMAGE (SCARAB.md §3.9). At rest the
    /// shove only PUSHES: the volume runs from the hull forward. At Charge 5 it is reflected
    /// through the start plane — the plane through the hull whose normal is the dash — so it reaches as far
    /// BEHIND the pilot as in front, doubling what one punch claims. The velocity is untouched and
    /// uniform across the whole doubled field, which is the entire point: the back half does not
    /// throw mass backwards, it drags mass FORWARD through the ship. Mass behind a Scarab is no
    /// longer safe from its own punch, and a ball behind one can be brought to the front of the
    /// fight. The blast sets the mirror on each instance before it is initialized
    /// (<c>AOECylindricalExplosion.SetMirrorAboutStartPlane</c>), and no input modifies it, so the punch is ONE shape whichever way the pilot is holding their
    /// hands. (A held-button modifier over it was built twice and cut both times; SCARAB.md §3.8.)
    ///
    /// TWO EARLIER SHAPES ARE RETIRED HERE, and both were the held drift reaching for the punch.
    /// It once SHEATHED (a juke under a full hold fired no plate at all), which the analog juke
    /// already does better — a small deflection is a nudge and never fires the plate. It then
    /// INVERTED (the plate spawned at the far end of the cylinder and swept back to the hull),
    /// which worked and read well and was still the wrong lever: a pilot cannot hold a steering
    /// control at its limit for free, so the modifier fought the drift for the same thumb. The
    /// mirror gets the same reach behind the pilot without ever pointing the punch the other way,
    /// and it costs no input at all. A PARTIAL juke still fires nothing: the punch belongs to the
    /// committed dash.
    /// </summary>
    [RequireComponent(typeof(ScarabJukeController))]
    public class ScarabCavitationBlast : MonoBehaviour
    {
        [Header("Blast")]
        [Tooltip("The swept-plate AOE prefab to fire (AOECylindricalExplosion). Its own authored " +
                 "ExplosionImpactor settings decide what it destroys; its container decides what " +
                 "it does to a vessel it engulfs.")]
        [SerializeField] AOEExplosion blastPrefab;

        [Tooltip("The plate's radius as a multiple of the VESSEL COLLIDER's radius. Shipped at " +
                 "10, so the punch is ten times as wide as the ship that threw it - a broad wall " +
                 "of destruction sweeping off the hull, not a jab. The plate's LENGTH is a " +
                 "multiple of THAT radius, authored on the blast prefab (1.2).")]
        [SerializeField, Min(0.1f)] float radiusPerVesselRadius = 10f;

        [Tooltip("Fallback VESSEL radius in world units, used only if the hull collider cannot " +
                 "be measured. Matches the shipped Scarab hull, a single 4.5-unit sphere.")]
        [SerializeField, Min(0.1f)] float fallbackVesselRadius = 4.5f;

        [Tooltip("CHARGE -> the shove's strike: the plate's radius (and so its length) is radiusPerVesselRadius x the hull " +
                 "radius x this, by the pilot's replicated Charge. x1 at rest, x1.5 at Charge 10; the floor keeps a " +
                 "drained Scarab's punch from shrinking below half its resting width.")]
        [SerializeField] ElementalFloat plateRadiusScale = ElementalFloat.Multiplier(1f, 1.5f, Element.Charge, 0.5f);

        [Header("Cooldown (TIME)")]
        [Tooltip("Seconds between blasts at the RESTING Time level. Time scales it (cooldownScale).")]
        [SerializeField, Min(0f)] float cooldownSeconds = 2.5f;

        [Tooltip("TIME → the shove's pace: how many times cooldownSeconds the plate waits, by the pilot's replicated " +
                 "Time. x1 at rest, x0.5 at Time 10 (4.25 s → 2.125 s as shipped), extrapolated through the deficit and " +
                 "overcharge bands; the floor keeps an overcharged Scarab from firing every frame.")]
        [SerializeField] ElementalFloat cooldownScale = ElementalFloat.Multiplier(1f, 0.5f, Element.Time, 0.25f);

        IVesselStatus _status;
        ScarabJukeController _juke;
        VesselImpactor _vesselImpactor;
        float _lastFireTime = float.NegativeInfinity;
        float _cooldownAtFire;   // the wait the last blast started, snapshotted when it fired (per use)
        bool _wasReady = true;
        bool _warnedUnmeasurableHull;

        /// <summary>True while the blast is ready — the HUD's Shove (Charge-row) card readout.</summary>
        public bool IsBlastReady => Time.time - _lastFireTime >= _cooldownAtFire;

        /// <summary>
        /// Raised on every ready↔recharging edge, carrying the cooldown length that edge was
        /// measured against so a HUD can drive a radial sweep with no polling of its own. Fired
        /// IMMEDIATELY on use (not on the next frame's poll) so the readout is zero-latency.
        /// </summary>
        public event System.Action<bool, float> OnBlastReadyChanged;

        void Awake()
        {
            _status = GetComponent<VesselStatus>();
            _juke = GetComponent<ScarabJukeController>();
            _vesselImpactor = GetComponent<VesselImpactor>();
        }

        void OnEnable()
        {
            if (_juke != null) _juke.OnJukeFired += HandleJukeFired;
        }

        void OnDisable()
        {
            if (_juke != null) _juke.OnJukeFired -= HandleJukeFired;
        }

        // One bool compare per frame. The recharge edge has no other trigger to hang off — the
        // fire edge is raised inline below — and a scheduler entry for a sub-second readout would
        // cost more than it saves.
        void Update()
        {
            bool ready = IsBlastReady;
            if (ready == _wasReady) return;
            _wasReady = ready;
            OnBlastReadyChanged?.Invoke(ready, _cooldownAtFire);
        }

        /// <summary>The wait between blasts: the resting cooldown times TIME's scale at the pilot's replicated level.
        /// Snapshotted when a blast fires (<see cref="_cooldownAtFire"/>), so a Time change mid-recharge moves the
        /// NEXT wait, never the running one, and the HUD's sweep and the readiness always agree.</summary>
        float CurrentCooldown() => cooldownSeconds * Mathf.Max(0f, cooldownScale.EvaluateReplicated(_status));

        /// <summary>The same wait at a normalized Time level (0 at rest, 1 at Time 10, -0.5 to 1.5 at the band's
        /// ends): the pure form, for tests and the numbers the docs quote.</summary>
        public float CooldownSecondsAtLevel(float timeLevel01) =>
            cooldownSeconds * Mathf.Max(0f, cooldownScale.EvaluateAtNormalizedLevel(timeLevel01));

        /// <summary>CHARGE's widening of the plate at a normalized Charge level (1 at rest, 1.5 at Charge 10): the pure
        /// form of the multiplier <see cref="HandleJukeFired"/> applies to the measured radius.</summary>
        public float PlateRadiusScaleAtLevel(float chargeLevel01) =>
            Mathf.Max(0f, plateRadiusScale.EvaluateAtNormalizedLevel(chargeLevel01));

        /// <summary>
        /// CHARGE 5, "Backdraft": the plate also claims its mirror image behind the hull, so the
        /// shove pushes AND pulls. Pure so a test can pin it: the upgrade is the only input.
        /// </summary>
        public static bool PlateMirrors(bool chargeUpgradeActive) => chargeUpgradeActive;

        /// <summary>
        /// The vessel's own collider radius in WORLD units, measured off
        /// <see cref="VesselImpactor.HullColliders"/> — the hull set the shell tier already probes
        /// with, which excludes the skimmer (it owns its own Rigidbody) and so cannot mistake the
        /// skim sphere for the ship. The Scarab authors a single sphere; the box/capsule branches
        /// exist so this survives a vessel that has not been converted, and every branch returns a
        /// CIRCUMSCRIBING radius so the blast can only ever be sized generously, never clipped.
        /// Measured per fire rather than cached: a vessel can be rescaled at runtime, and this runs
        /// at most a few times a second.
        /// </summary>
        float ResolveVesselColliderRadius()
        {
            float best = MeasureHullRadius(_vesselImpactor);
            if (best > 0f) return best;

            if (!_warnedUnmeasurableHull)
            {
                _warnedUnmeasurableHull = true;
                CSDebug.LogError(
                    $"[ScarabCavitation] Could not measure a hull collider on {name} - the blast " +
                    $"is falling back to a fixed {fallbackVesselRadius} vessel radius. The hull " +
                    "collider is the blast's only size input; check the prefab.");
            }
            return fallbackVesselRadius;
        }

        /// <summary>The vessel's circumscribing hull-collider radius in world units, or 0 when
        /// nothing measurable is wired. Split out of <see cref="ResolveVesselColliderRadius"/> so
        /// the MEASUREMENT and the fallback-plus-warning are separable; deliberately private —
        /// it was briefly public for the retired grapple and nothing outside this class needs
        /// it.</summary>
        static float MeasureHullRadius(VesselImpactor impactor)
        {
            var colliders = impactor != null ? impactor.HullColliders : null;
            float best = 0f;

            if (colliders != null)
            {
                for (int i = 0; i < colliders.Length; i++)
                {
                    var col = colliders[i];
                    if (col == null) continue;

                    Vector3 lossy = col.transform.lossyScale;
                    float maxAxis = Mathf.Max(Mathf.Abs(lossy.x),
                                    Mathf.Max(Mathf.Abs(lossy.y), Mathf.Abs(lossy.z)));

                    switch (col)
                    {
                        // Unity scales a sphere collider by the LARGEST axis - measure it the same way.
                        case SphereCollider sphere:
                            best = Mathf.Max(best, sphere.radius * maxAxis);
                            break;
                        // Half-diagonal: the smallest sphere that contains the box.
                        case BoxCollider box:
                            best = Mathf.Max(best, Vector3.Scale(box.size * 0.5f, lossy).magnitude);
                            break;
                        // Half-height already includes the caps, so it circumscribes the capsule.
                        case CapsuleCollider capsule:
                            best = Mathf.Max(best,
                                Mathf.Max(capsule.radius, capsule.height * 0.5f) * maxAxis);
                            break;
                        default:
                            best = Mathf.Max(best, col.bounds.extents.magnitude);
                            break;
                    }
                }
            }

            return best;
        }

        void HandleJukeFired(Vector3 direction)
        {
            if (_status == null || blastPrefab == null) return;
            if (!IsBlastReady) return;                       // the DASH already happened — only the punch waits
            if (direction.sqrMagnitude < 1e-4f) return;

            // The fine-control gate, declining WITHOUT spending the cooldown: a nudge is not a
            // punch. It is the ONLY gate: the drift no longer says anything about the plate at
            // all, because the analog juke already gives a pilot a way to trim their line beside a
            // ball without hitting it, and one job needs one mechanism.
            if (_juke != null && !_juke.LastJukeCommitted)
            {
                if (CSDebug.IsVerbose(CSLogChannel.ScarabDash))
                    CSDebug.LogVerbose(CSLogChannel.ScarabDash,
                        $"[ScarabCavitation] Held back: partial juke " +
                        $"(strength {_juke.LastJukeStrength01:F2}).");
                return;
            }

            _cooldownAtFire = CurrentCooldown();
            _lastFireTime = Time.time;
            _wasReady = false;
            OnBlastReadyChanged?.Invoke(false, _cooldownAtFire);

            var ship = _status.ShipTransform ? _status.ShipTransform : transform;
            Vector3 dir = direction.normalized;

            // The plate STARTS CENTRED ON THE VESSEL and sweeps forward from there, so there is no
            // forward offset to author: the punch leaves the hull rather than appearing ahead of it.
            Vector3 at = ship.position;

            // THE UP-HINT MUST NOT BE PARALLEL TO THE DASH. A straight up/down juke produces a
            // shove of exactly ship.up (the keyboard's right stick is DIGITAL, so it hands over
            // exactly (0,1), and ProjectOnPlane leaves it untouched while flying straight), and
            // LookRotation(up, up) cannot resolve a basis — it returns identity. That was harmless
            // while the blast was a SPHERE, which is what it was when this line was written; the
            // plate reads its sweep axis straight off this rotation (`_axis = transform.forward`),
            // so a degenerate one silently aims the whole punch along world +Z while the player
            // watches their ship dash upward. The existing `sqrMagnitude < 1e-8` guard cannot catch
            // it either: identity yields a perfectly unit forward. The plate is rotationally
            // symmetric about its axis, so the hint carries no meaning here beyond being usable —
            // unlike the cone's gape axis, which IS gameplay.
            Vector3 upHint = Mathf.Abs(Vector3.Dot(dir, ship.up)) > 0.999f ? ship.forward : ship.up;
            var rotation = Quaternion.LookRotation(dir, upHint);

            // CHARGE widens the punch (strike), read at the replicated level like the cooldown.
            float radius = ResolveVesselColliderRadius() * radiusPerVesselRadius
                           * Mathf.Max(0f, plateRadiusScale.EvaluateReplicated(_status));

            // Charge 5 (Backdraft) decides the mirror, per fire; the reach is the prefab's.
            bool backdraft = PlateMirrors(_status.ElementalAbilityHandler != null
                                          && _status.ElementalAbilityHandler.IsUpgradeActive(Element.Charge));
            var cylinder = blastPrefab as AOECylindricalExplosion;
            float plateLength = cylinder ? radius * cylinder.LengthPerRadius : 0f;

            if (CSDebug.IsVerbose(CSLogChannel.ScarabDash))
                CSDebug.LogVerbose(CSLogChannel.ScarabDash,
                    $"[ScarabCavitation] Plate fired radius {radius:F1}, reach {plateLength:F1}" +
                    $"{(backdraft ? " (Backdraft: mirrored, same reach behind)" : "")}.");

            var blast = Instantiate(blastPrefab, at, rotation);
            if (blast is AOECylindricalExplosion plate) plate.SetMirrorAboutStartPlane(backdraft);

            // INJECT BEFORE Initialize, or the blast has no turn-end kill switch. AOEExplosion's
            // gameData is [Inject], and it is the ONLY thing that wires OnMiniGameTurnEnd ->
            // CancelExplosion and OnResetForReplay -> PerformResetCleanup. Nothing in
            // Controller/Environment or a bare Instantiate injects, so this blast was the one AOE
            // in the game that kept sweeping and destroying mass after a turn ended and survived a
            // replay reset — silently, because the null-guard that swallows it is written exactly
            // as a good null-guard is (CLAUDE.md's anti-pattern on relying on [Inject] at a
            // non-injecting spawn site). The vessel's own impactor carries the container, so there
            // is one to hand over; ExplosionHelper does the same thing off impactor.DIContainer.
            // Ordering matters, and BOTH halves are needed: Awake+OnEnable already ran inside
            // Instantiate with a null gameData, so injecting here only makes the retry POSSIBLE —
            // AOECylindricalExplosion.Initialize is what actually calls SubscribeToGameEvents.
            var container = _vesselImpactor != null ? _vesselImpactor.DIContainer : null;
            if (container != null)
                GameObjectInjector.InjectRecursive(blast.gameObject, container);

            blast.Initialize(new AOEExplosion.InitializeStruct
            {
                OwnDomain = _status.Domain,
                Vessel = _status.Vessel,
                // MaxScale is the plate's DIAMETER, matching the rest of the AOE family. Its LENGTH
                // is derived on the blast (lengthPerRadius = 2), so the shape rule lives in one place.
                MaxScale = radius * 2f,
                SpawnPosition = at,
                SpawnRotation = rotation,
                // Domain-tinted like every other blast in the fleet. Without it the explosion
                // renders with whatever the prefab shipped and reads as nobody's.
                OverrideMaterial = _status.AOEExplosionMaterial,
                // A shielded prism sheds its shield rather than breaking: pinned here, not left to
                // the prefab, now that no upgrade turns it on (Cavitation Shear is retired).
                DevastatingOverride = false
            });

            // INITIALIZE ONLY ARMS IT. `Initialize` sets the blast up and deliberately leaves it
            // at zero extent with its renderer OFF; `Detonate` is what starts ExplodeAsync. Missing
            // this call is why the blast never worked — every dash spawned a correctly-configured
            // explosion that then sat inert and invisible forever (and leaked a GameObject with
            // it). Every other AOE call site in the codebase pairs the two.
            blast.Detonate();

            if (CSDebug.IsVerbose(CSLogChannel.ScarabDash))
                CSDebug.LogVerbose(CSLogChannel.ScarabDash,
                    $"[ScarabCavitation] Plate r={radius:F1} along {dir} " +
                    $"(cooldown {_cooldownAtFire:F2}s).");
        }
    }
}
