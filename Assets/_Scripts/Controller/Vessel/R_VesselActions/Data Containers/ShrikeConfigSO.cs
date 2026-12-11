using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Every number the Shrike's executor reads (design: <c>R_VesselActions/SHRIKE.md</c>; the source is the Shrike
    /// Studio, <c>Docs/Studios/VesselStudio/shrike.html</c>, whose SHIPPED keys are these field names verbatim and whose
    /// slider labels are these tooltips). One asset, wired directly on the executor, never written at runtime.
    ///
    /// <para><b>The modes and their elements</b> (Garrett, 2026-10-15: the right trigger does the MODE's action, LT
    /// zooms). The element dials are the Notion "Class - Shrike" document's. Since 2026-12-11 (canon finding
    /// <c>finding:shrike-crossed</c>) each ability sits under the mark of the element that scales it, so the HUD's card
    /// names the button that grows (the lance was under Space and the array under Charge, each scaled by the other's):
    /// <list type="bullet">
    /// <item><b>Charge mode (X) — Void Lance</b>: <see cref="LanceRadius"/> scales with CHARGE ("wider radius on void
    /// lance": a wider blast is strike); the Charge upgrade, Void Pierce, lets it break super-shielded mass.</item>
    /// <item><b>Space mode (Y) — Targeting Array</b> (paint; the flora's missiles fly): <see cref="LockCone"/> scales
    /// with SPACE ("larger lock-on radius": reach); the Space upgrade is Salvo.</item>
    /// <item><b>Time mode (B) — Void Sling</b>: <see cref="SlingCooldown"/> scales with TIME.</item>
    /// <item><b>Mass — detach and leave a nest</b>: <see cref="NestBlocks"/> and <see cref="TrailWavelength"/> scale
    /// with MASS.</item>
    /// </list></para>
    ///
    /// <para><b>PvP is petals only (LOCKED, 2026-10-10).</b> The document's lance and missiles slow, steer and switch
    /// off the trail of the vessels they hit; none of that may touch another pilot's vessel. A rival hull hit is one
    /// scored combat hit that moves petals (<see cref="CombatHitDrain"/>).</para>
    /// </summary>
    [CreateAssetMenu(fileName = "ShrikeConfig", menuName = "ScriptableObjects/Vessel Actions/Shrike Config")]
    public sealed class ShrikeConfigSO : ScriptableObject
    {
        // ------------------------------------------------------------------ docking
        [Header("Docking (Vessel Config > Flight)")]
        [Tooltip("Hull contact: the radius at which a touch docks it (\"The Shrike will dock to any block it runs into\").")]
        [SerializeField, Min(0.5f)] float hullRadius = 3f;
        [Tooltip("Dock bonus: cooldowns tick this much faster while docked.")]
        [SerializeField, Min(1f)] float dockBonus = 1.6f;
        [Tooltip("Dock bonus, shielded: the faster rate docked in a nest or on super-shielded mass.")]
        [SerializeField, Min(1f)] float dockBonusShielded = 2.5f;
        [Tooltip("Game only: how far past the hull radius the contact query reaches for a block's centre (it must cover the largest block's half size).")]
        [SerializeField, Min(1f)] float dockQueryReach = 12f;
        [Tooltip("Game only (the page's own constant): seconds after an undock or a sling's start before a touch can dock again.")]
        [SerializeField, Min(0f)] float dockGraceSeconds = 0.5f;
        [Tooltip("Game only (the page's own constant): the push off a surface on undocking, u/s, decaying at 2/s.")]
        [SerializeField, Min(0f)] float undockPush = 8f;
        [Tooltip("Game only (the page's own constant): your own trail younger than this never docks you.")]
        [SerializeField, Min(0f)] float ownTrailGraceSeconds = 1f;

        // ------------------------------------------------------------------ lance
        [Header("Modes and zoom (X Space, RB Charge, B Time; LT zoom: the Serpent's eyepiece, its window the mode's petal)")]
        [Tooltip("Game only: the eyepiece's field of view with the zoom trigger barely pressed, degrees (the Serpent's 60).")]
        [SerializeField, Range(10f, 90f)] float unscopedFieldOfView = 60f;
        [Tooltip("Game only: the eyepiece's field of view with the zoom trigger fully pressed, degrees (the Serpent's 22).")]
        [SerializeField, Range(2f, 60f)] float zoomFieldOfView = 22f;
        [Tooltip("Game only: how fast the zoom chases the trigger's depth, per second (the Serpent's 12).")]
        [SerializeField, Min(0.1f)] float zoomResponse = 12f;
        [Tooltip("Game only: trigger depth below which the scope stays at its widest (the Serpent's 0.08).")]
        [SerializeField, Range(0f, 0.5f)] float zoomDeadzone = 0.08f;
        [Tooltip("Game only: docked, the chase camera eases back to this multiple of its authored distance (\"the " +
                 "camera can go to 5x its normal distance when docked\").")]
        [SerializeField, Min(1f)] float dockedCameraPullBack = 5f;
        [Tooltip("Game only: how fast the camera eases to and from the docked distance, 1/s.")]
        [SerializeField, Min(0.1f)] float cameraEaseRate = 4f;

        [Header("Void Lance (Charge mode, X; RT held)")]
        [Tooltip("Lance range, u.")]
        [SerializeField, Min(10f)] float lanceRange = 2400f;
        [Tooltip("Lance cooldown, s.")]
        [SerializeField, Min(0.05f)] float lanceCooldown = 1.2f;
        [Tooltip("CHARGE (the lance's own mark): lance radius, u (lanceRadiusAt0 1.5 -> lanceRadiusAt10 5: \"wider radius on void lance\").")]
        [SerializeField] ElementalFloat lanceRadius = ElementalFloat.Multiplier(1.5f, 5f, Element.Charge, 0.75f);
        [Tooltip("Game only: the debris speed of a block the lance breaks, u/s.")]
        [SerializeField, Min(0f)] float lanceDebrisSpeed = 60f;
        [Tooltip("Game only: how long the beam is drawn, s (0 draws nothing).")]
        [SerializeField, Min(0f)] float lanceBeamSeconds = 0.3f;

        // ------------------------------------------------------------------ sling
        [Header("Void Sling (Time mode, B; RT)")]
        [Tooltip("Sling range, u: how far the tether reaches.")]
        [SerializeField, Min(10f)] float slingRange = 1600f;
        [Tooltip("Tether speed, u/s.")]
        [SerializeField, Min(10f)] float tetherSpeed = 2400f;
        [Tooltip("Sling seconds: the fixed time the boost takes to reach the anchor.")]
        [SerializeField, Min(0.05f)] float slingSeconds = 1f;
        [Tooltip("TIME: sling cooldown, s (\"shorter cooldown on void sling\"). ShrikeConfig.asset authors 4.4 at Time 0 -> 4.1 " +
                 "at Time 10 (the record the ability map quotes); this default is the 2026-11-19 Regatta knee's 4.75 -> 3.75, " +
                 "which put the Shrike inside 1.10x at both starts; the page's 6 -> 2.5 before that.")]
        [SerializeField] ElementalFloat slingCooldown = ElementalFloat.Multiplier(4.75f, 3.75f, Element.Time, 1f);
        [Tooltip("Game only (the page's own constant): how fast the nose turns onto the sling's line, 1/s.")]
        [SerializeField, Min(0.1f)] float slingTurnRate = 6f;

        // ------------------------------------------------------------------ array
        [Header("Targeting Array (Space mode, Y; RT held): vessels, then fauna, then flora, then mass")]
        [Tooltip("Lock range, u.")]
        [SerializeField, Min(10f)] float lockRange = 1500f;
        [Tooltip("SPACE (the array's own mark): lock-on cone, degrees off the nose (lockConeAt0 5 -> lockConeAt10 14: \"larger lock-on radius for targeting array\").")]
        [SerializeField] ElementalFloat lockCone = ElementalFloat.Multiplier(5f, 14f, Element.Space, 2.5f);
        [Tooltip("Missile speed, u/s.")]
        [SerializeField, Min(1f)] float missileSpeed = 220f;
        [Tooltip("Missile turn, degrees per second.")]
        [SerializeField, Min(0f)] float missileTurn = 140f;
        [Tooltip("Missile blast radius, u (\"destroying blocks in a medium radius\").")]
        [SerializeField, Min(0.5f)] float missileBlast = 18f;
        [Tooltip("Missile every, s: one flora's time between missiles while the target is painted.")]
        [SerializeField, Min(0.05f)] float missileEvery = 0.8f;
        [Tooltip("Missile life, s: a missile that hits nothing blows when it runs out.")]
        [SerializeField, Min(0.5f)] float missileLife = 8f;
        [Tooltip("Game only (the page's own constant): an enemy lock holds to this multiple of the cone.")]
        [SerializeField, Min(1f)] float lockKeepScale = 1.6f;
        [Tooltip("Game only (the page's own constant): the radius round the painted block whose blocks' centre is the mass lock, u.")]
        [SerializeField, Min(1f)] float massLockRadius = 35f;

        // ------------------------------------------------------------------ nest
        [Header("Nest (A, docked: detach and leave one behind) - MASS")]
        [Tooltip("MASS: nest blocks (nestBlocksAt0 12 -> nestBlocksAt10 32: \"more blocks in the nest\"), rounded half up.")]
        [SerializeField] ElementalFloat nestBlocks = ElementalFloat.Multiplier(12f, 32f, Element.Mass, 6f);
        [Tooltip("Game only: each nest block's side, u (the page's 4.5). The nest's radius grows until no two blocks touch.")]
        [SerializeField, Min(0.5f)] float nestBlockSize = 4.5f;
        [Tooltip("Game only: extra room between nest blocks past touching (1 = their bounding spheres just meet).")]
        [SerializeField, Range(1f, 2f)] float nestClearance = 1.1f;
        [Tooltip("Game only: the shell's super-shielded plates are this thick, u; each side is as wide as the plates go "
                 + "without touching (at least nestBlockSize), lying flat on the cup, so the shell guards every side but the nose's way out with a fraction of a cube's mass "
                 + "(Garrett, 2026-11-19: \"protected from most sides by a polyhedron of supershielded prisms\").")]
        [SerializeField, Min(0.2f)] float nestShellThickness = 0.7f;
        [Tooltip("Game only: rings of shielded twigs woven inside the shell, behind the hull (0 = none).")]
        [SerializeField, Range(0, 6)] int nestHoops = 3;
        [Tooltip("Game only: each twig's width, u.")]
        [SerializeField, Min(0.2f)] float nestTwigWidth = 1f;
        [Tooltip("Game only: the twig length a ring aims for, u (a ring takes as many twigs as fit, at least five).")]
        [SerializeField, Min(0.5f)] float nestTwigLength = 4f;
        [Tooltip("Game only: each twig tilts this far off its ring, alternately up and down, degrees (the weave).")]
        [SerializeField, Range(0f, 45f)] float nestTwigTilt = 15f;
        [Tooltip("Game only: soft pads of plain prisms lining the back of the cup, just outside the hull (0 = none).")]
        [SerializeField, Range(0, 24)] int nestLining = 7;
        [Tooltip("Game only: each lining pad's side, u.")]
        [SerializeField, Min(0.2f)] float nestLiningSize = 1.2f;
        [Tooltip("Nest cooldown, s.")]
        [SerializeField, Min(0f)] float nestCooldown = 8f;
        [Tooltip("Game only: the missiles a left-behind nest's flora carries (\"leave behind a nest with only one missile\").")]
        [SerializeField, Min(0)] int detachNestMissiles = 1;
        [Tooltip("Game only: seconds the nest just left behind cannot catch the hull flying out of it.")]
        [SerializeField, Min(0f)] float leaveNestSeconds = 2f;
        [Tooltip("Max nests: a new one past this retires the oldest.")]
        [SerializeField, Min(1)] int maxNests = 3;

        [Header("Level-5 upgrades (the vessel pass, Garrett, 2026-11-13)")]
        [Tooltip("SPACE level-5 'Salvo' (the Targeting Array's mark; it was Charge's until 2026-12-11): every nest flora launches salvoLaunchScale times as often while you paint. None = never.")]
        [SerializeField] Element salvoUpgradeElement = Element.Space;
        [Tooltip("Salvo: missileEvery is divided by this.")]
        [SerializeField, Min(1f)] float salvoLaunchScale = 2f;
        [Tooltip("MASS level-5 'Armed Nests': a left-behind nest's flora carries armedNestMissiles instead of detachNestMissiles. None = never.")]
        [SerializeField] Element armedNestsUpgradeElement = Element.Mass;
        [Tooltip("Armed Nests: the missiles a left-behind nest's flora carries.")]
        [SerializeField, Min(0)] int armedNestMissiles = 2;
        [Tooltip("TIME level-5 'Whipcrack': the Void Sling reaches its anchor in whipcrackSeconds instead of slingSeconds. None = never.")]
        [SerializeField] Element whipcrackUpgradeElement = Element.Time;
        [Tooltip("Whipcrack: seconds the sling takes to reach its anchor.")]
        [SerializeField, Min(0.05f)] float whipcrackSeconds = 0.6f;

        [Header("Nest flora (a collected crystal, or a left-behind nest's crown) grows the missiles")]
        [Tooltip("Turret regen, s: the time one flora takes to grow a missile (twice as fast while docked in its nest).")]
        [SerializeField, Min(0.1f)] float turretRegen = 6f;
        [Tooltip("Game only: missiles one flora holds when fully grown.")]
        [SerializeField, Range(1, 8)] int floraMissileMax = 4;
        [Tooltip("Game only: flora alive at once; a new one past this withers the oldest.")]
        [SerializeField, Range(1, 32)] int maxFlora = 8;
        [Tooltip("Game only: a missile's length, u, on the flora and in flight (\"large missiles\").")]
        [SerializeField, Min(0.5f)] float missileLength = 4f;
        [Tooltip("Game only: the missile's trail, seconds long and u wide at the missile.")]
        [SerializeField, Min(0f)] float missileTrailSeconds = 0.9f;
        [SerializeField, Min(0f)] float missileTrailWidth = 1.8f;

        // ------------------------------------------------------------------ trail
        [Header("Trail - MASS")]
        [Tooltip("MASS: trail wavelength, u (trailWaveAt0 8 -> trailWaveAt10 4: \"shorter trail wavelength\"). The spawner's authored wavelength is the At0 value.")]
        [SerializeField] ElementalFloat trailWavelength = ElementalFloat.Multiplier(8f, 4f, Element.Mass, 2f);
        [Tooltip("Trail thin: block width cruising, u (\"thin long blocks\").")]
        [SerializeField, Min(0.05f)] float trailThin = 0.6f;
        [Tooltip("Trail thick: block width while slinging, u (\"that get thicker while boosting with the void sling\").")]
        [SerializeField, Min(0.05f)] float trailThick = 2.6f;
        [Tooltip("Trail length: each block's length, u.")]
        [SerializeField, Min(0.1f)] float trailLength = 7f;
        [Tooltip("Game only: most sling blocks laid in one frame; excess owed distance is DROPPED so a hitch never dumps a burst.")]
        [SerializeField, Range(1, 16)] int slingMaxBlocksPerFrame = 6;

        // ------------------------------------------------------------------ scoring
        [Header("Scoring (PvP is petals only)")]
        [SerializeField] CombatHitClass lanceHitClass = CombatHitClass.Bullet;
        [SerializeField] CombatHitClass missileHitClass = CombatHitClass.MissileBlast;
        [Tooltip("At most one scored hit per victim per this many seconds (the page's HIT_WINDOW).")]
        [SerializeField, Min(0f)] float hitCooldown = 0.05f;
        [SerializeField] ScriptableEventCombatHitStats onCombatHitLanded;

        // ------------------------------------------------------------------ AI
        [Header("Autopilot (input-only)")]
        [Tooltip("Rival blocks on the lance's line that make the AI hold the trigger.")]
        [SerializeField, Min(1)] int aiLanceMinTargets = 2;
        [Tooltip("Seconds the AI stays docked before it presses Mass to detach (and leave a nest), at least: it also waits for the sling to reload, which is faster docked.")]
        [SerializeField, Min(0f)] float aiDockSeconds = 3f;
        [Tooltip("The AI slings when its target is at least this far, u, and inside aiSlingDegrees of the nose.")]
        [SerializeField, Min(0f)] float aiSlingMinDistance = 300f;
        [SerializeField, Range(1f, 90f)] float aiSlingDegrees = 20f;

        // ------------------------------------------------------------------ audio (exposed, shipped EMPTY)
        [Header("Audio (FMOD) - every slot ships empty")]
        [SerializeField] EventReference modeEvent;
        [SerializeField] EventReference lanceEvent;
        [SerializeField] EventReference tetherEvent;
        [SerializeField] EventReference slingEvent;
        [SerializeField] EventReference dockEvent;
        [SerializeField] EventReference undockEvent;
        [SerializeField] EventReference nestEvent;
        [SerializeField] EventReference lockEvent;
        [SerializeField] EventReference missileLaunchEvent;
        [SerializeField] EventReference missileBlastEvent;
        [SerializeField] EventReference crystalEvent;

        public float UnscopedFieldOfView => unscopedFieldOfView;
        public float ZoomFieldOfView => zoomFieldOfView;
        public float ZoomResponse => zoomResponse;
        public float ZoomDeadzone => zoomDeadzone;
        public float DockedCameraPullBack => dockedCameraPullBack;
        public float CameraEaseRate => cameraEaseRate;
        public float HullRadius => hullRadius;
        public float DockBonus => dockBonus;
        public float DockBonusShielded => dockBonusShielded;
        public float DockQueryReach => dockQueryReach;
        public float DockGraceSeconds => dockGraceSeconds;
        public float UndockPush => undockPush;
        public float OwnTrailGraceSeconds => ownTrailGraceSeconds;
        public float LanceRange => lanceRange;
        public float LanceCooldown => lanceCooldown;
        public ElementalFloat LanceRadius => lanceRadius;
        public float LanceDebrisSpeed => lanceDebrisSpeed;
        public float LanceBeamSeconds => lanceBeamSeconds;
        public float SlingRange => slingRange;
        public float TetherSpeed => tetherSpeed;
        public float SlingSeconds => slingSeconds;
        public ElementalFloat SlingCooldown => slingCooldown;
        public float SlingTurnRate => slingTurnRate;
        public float LockRange => lockRange;
        public ElementalFloat LockCone => lockCone;
        public float MissileSpeed => missileSpeed;
        public float MissileTurn => missileTurn;
        public float MissileBlast => missileBlast;
        public float MissileEvery => missileEvery;
        public float MissileLife => missileLife;
        public float LockKeepScale => lockKeepScale;
        public float MassLockRadius => massLockRadius;
        public ElementalFloat NestBlocks => nestBlocks;
        public float NestBlockSize => nestBlockSize;
        public float NestClearance => nestClearance;
        public float NestShellThickness => nestShellThickness;
        public int NestHoops => nestHoops;
        public float NestTwigWidth => nestTwigWidth;
        public float NestTwigLength => nestTwigLength;
        public float NestTwigTilt => nestTwigTilt;
        public int NestLining => nestLining;
        public float NestLiningSize => nestLiningSize;
        public float NestCooldown => nestCooldown;
        public int DetachNestMissiles => detachNestMissiles;
        public float LeaveNestSeconds => leaveNestSeconds;
        public int MaxNests => maxNests;
        public float SalvoLaunchScale => salvoLaunchScale;
        public int ArmedNestMissiles => armedNestMissiles;
        public float WhipcrackSeconds => whipcrackSeconds;

        /// <summary>Seconds between one flora's launches for <paramref name="status"/>: shorter under Salvo.</summary>
        public float MissileEveryFor(IVesselStatus status) => missileEvery / (SalvoActive(status) ? salvoLaunchScale : 1f);
        /// <summary>Missiles a left-behind nest's flora carries for <paramref name="status"/>: more under Armed Nests.</summary>
        public int NestMissilesFor(IVesselStatus status) => ArmedNestsActive(status) ? armedNestMissiles : detachNestMissiles;
        /// <summary>Seconds the sling takes to its anchor for <paramref name="status"/>: shorter under Whipcrack.</summary>
        public float SlingSecondsFor(IVesselStatus status) => WhipcrackActive(status) ? whipcrackSeconds : slingSeconds;

        /// <summary>Space 5 'Salvo' (the Targeting Array's mark).</summary>
        public bool SalvoActive(IVesselStatus status)
        {
            if (salvoUpgradeElement == Element.None || status == null) return false;
            var abilities = status.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(salvoUpgradeElement);
        }

        /// <summary>Mass 5 'Armed Nests'.</summary>
        public bool ArmedNestsActive(IVesselStatus status)
        {
            if (armedNestsUpgradeElement == Element.None || status == null) return false;
            var abilities = status.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(armedNestsUpgradeElement);
        }

        /// <summary>Time 5 'Whipcrack'.</summary>
        public bool WhipcrackActive(IVesselStatus status)
        {
            if (whipcrackUpgradeElement == Element.None || status == null) return false;
            var abilities = status.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(whipcrackUpgradeElement);
        }
        public float TurretRegen => turretRegen;
        public int FloraMissileMax => floraMissileMax;
        public int MaxFlora => maxFlora;
        public float MissileLength => missileLength;
        public float MissileTrailSeconds => missileTrailSeconds;
        public float MissileTrailWidth => missileTrailWidth;
        public ElementalFloat TrailWavelength => trailWavelength;
        public float TrailThin => trailThin;
        public float TrailThick => trailThick;
        public float TrailLength => trailLength;
        public int SlingMaxBlocksPerFrame => slingMaxBlocksPerFrame;
        public CombatHitClass LanceHitClass => lanceHitClass;
        public CombatHitClass MissileHitClass => missileHitClass;
        public float HitCooldown => hitCooldown;
        public ScriptableEventCombatHitStats OnCombatHitLanded => onCombatHitLanded;
        public int AiLanceMinTargets => aiLanceMinTargets;
        public float AiDockSeconds => aiDockSeconds;
        public float AiSlingMinDistance => aiSlingMinDistance;
        public float AiSlingDegrees => aiSlingDegrees;
        public EventReference ModeEvent => modeEvent;
        public EventReference LanceEvent => lanceEvent;
        public EventReference TetherEvent => tetherEvent;
        public EventReference SlingEvent => slingEvent;
        public EventReference DockEvent => dockEvent;
        public EventReference UndockEvent => undockEvent;
        public EventReference NestEvent => nestEvent;
        public EventReference LockEvent => lockEvent;
        public EventReference MissileLaunchEvent => missileLaunchEvent;
        public EventReference MissileBlastEvent => missileBlastEvent;
        public EventReference CrystalEvent => crystalEvent;
    }
}
