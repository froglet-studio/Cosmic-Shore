using UnityEngine;
using System.Collections.Generic;
using System.Collections;
using System;
using CosmicShore.Utility;
using CosmicShore.Gameplay;
using CosmicShore.Soap;
using CosmicShore.Data;
using Reflex.Attributes;
using System.Linq;

namespace CosmicShore.Gameplay
{
    [Serializable]
    public class AIAbility
    {
        public ShipActionSO Ability;
        public float Duration;
        public float Cooldown;

        // The authored asset this entry started as, captured before Initialize replaces
        // Ability with a per-AI instantiated copy - the copy can never match anything the
        // vessel's own binding maps hold, and StartAIPilot needs to ask exactly that
        // question (is this ability bound to the commit control?).
        [NonSerialized] public ShipActionSO SourceAsset;
    }

    public class AIPilot : MonoBehaviour
    {
        [SerializeField]
        CellRuntimeDataSO cellData;
        
        [SerializeField] float skillLevel = 1;

        [SerializeField] float defaultThrottleHigh = .6f;
        [SerializeField] float defaultThrottleLow  = .6f;

        [SerializeField] float defaultAggressivenessHigh = .035f;
        [SerializeField] float defaultAggressivenessLow  = .035f;

        [SerializeField] float throttleIncreaseHigh = .001f;
        [SerializeField] float throttleIncreaseLow  = .001f;

        [SerializeField] float avoidanceHigh = 2.5f;
        [SerializeField] float avoidanceLow = 2.5f;

        [SerializeField] float aggressivenessIncreaseHigh = .001f;
        [SerializeField] float aggressivenessIncreaseLow  = .001f;

        float throttle;
        float aggressiveness;

        public float defaultThrottle => Mathf.Lerp(defaultThrottleLow, defaultThrottleHigh, skillLevel);
        public float defaultAggressiveness => Mathf.Lerp(defaultAggressivenessLow, defaultAggressivenessHigh, skillLevel);
        float throttleIncrease => Mathf.Lerp(throttleIncreaseLow, throttleIncreaseHigh, skillLevel);
        float avoidance => Mathf.Lerp(avoidanceLow, avoidanceHigh, skillLevel);
        float aggressivenessIncrease => Mathf.Lerp(aggressivenessIncreaseLow, aggressivenessIncreaseHigh, skillLevel);


        [SerializeField] float raycastHeight;
        [SerializeField] float raycastWidth;

        [SerializeField] bool ram;
        [SerializeField] bool drift;
        [Tooltip("Never commit a drift slower than this (u/s), and let go of a commit drift that has fallen under it. " +
                 "A hull whose drift holds its speed (the Dolphin's holdSpeedWhileDrifting) keeps the speed it drifted " +
                 "at, so a commit at the start line held 0 u/s for a whole race: the hull never moved, its aim never " +
                 "changed, and the drift was never let go (Regatta I2, 2026-10-25). Well under every hull's cruise.")]
        [SerializeField, Min(0f)] float commitMinSpeed = 20f;
        [Tooltip("On a hull whose drift keeps its speed, commit only once the speed is this share of the speed the " +
                 "throttle is taking it to: up to speed, so the drift holds a race pace rather than a launch pace. " +
                 "Also the ChargeBoost rule's peak (speed meets the falling target), so it never delays a re-drift there.")]
        [SerializeField, Range(0f, 1f)] float commitUpToSpeedShare = 0.9f;

        [Header("Targeting")]
        [Tooltip("When true, AI targets enemy players instead of crystals/items (used for Joust)")]
        [SerializeField] bool seekPlayers;
        [Inject] GameDataSO gameData;
        [Tooltip("Cadence (seconds) for re-selecting which opponent to chase while one is locked.")]
        [SerializeField] float playerSeekUpdateInterval = 0.5f;
        [Tooltip("Faster re-scan cadence (seconds) used while the AI has NO opponent locked, so it re-acquires promptly (e.g. a 1v1 opponent mid-respawn).")]
        [SerializeField] float playerReacquireInterval = 0.1f;

        [Tooltip("Seconds between refreshes of the mass cluster the AI looks at while drifting " +
                 "away from a lined-up crystal. The query is the cell's Burst density grid " +
                 "(Cell.GetExplosionTarget - the same one aggression-1 fauna hunt with), so it is " +
                 "sampled on this cadence and the cached point is flown at in between.")]
        [SerializeField, Min(0.25f)] float massClusterRetargetInterval = 1.5f;

        [Header("Combat: an attack a crystal fires")]
        [Tooltip("This hull's attack is fired BY collecting a crystal (the Dolphin's cone). In a mode whose objective is " +
                 "another pilot (ConfigureForGameMode with seek-players: Joust, Dog Fight, Broadside) such a hull keeps " +
                 "seeking crystals instead, since chasing a pilot never fires it, and aims its committed drift at the " +
                 "nearest rival in reach - the Bends pattern, carried by the hull so every combat mode gets it. A mode's " +
                 "own SetDriftLookTargetProvider still wins.")]
        [SerializeField] bool attackFiredByCrystal;
        [Tooltip("Farthest rival (u) the drift is aimed at; beyond it the drift looks at the mass cluster as usual.")]
        [SerializeField, Min(1f)] float rivalAimMaxRange = 2400f;
        [Tooltip("The attack's reach (u) and how long its front takes to get there (s): the lead inverts the cone's " +
                 "ease, reach * sin(t / duration * PI/2), as The Bends does (AOEConicExplosion).")]
        [SerializeField, Min(1f)] float rivalAimBlastReach = 2400f;
        [SerializeField, Min(0.1f)] float rivalAimBlastDuration = 2.7f;
        [Tooltip("Extra lead (s) on top of the front's travel time.")]
        [SerializeField, Min(0f)] float rivalAimLeadSeconds = 0.35f;
        [Tooltip("Seconds between choices of which rival to aim at (the aim point itself is live).")]
        [SerializeField, Min(0.25f)] float rivalAimRetargetSeconds = 1.25f;
        [Tooltip("A human rival reads as this many times closer than it is, so the AI aims at people first.")]
        [SerializeField, Min(1f)] float rivalAimHumanFocus = 3f;
        [Tooltip("Picking a crystal, count this much of the distance from the crystal to the nearest rival on top of the " +
                 "distance to the crystal: the blast goes off where the crystal is, so a crystal beside a rival is worth " +
                 "more than a nearer one in empty water. 0 = nearest crystal only.")]
        [SerializeField, Min(0f)] float rivalCrystalWeight = 1f;

        [Header("Combat: a hit that lands by ramming")]
        [Tooltip("In a mode whose objective is another pilot, fly this far (u) PAST the chased rival along the run, so a " +
                 "ram goes through them instead of braking short or orbiting, and the run is a straight line (the Rhino's " +
                 "ramp spools only on straights, and its gore needs the speed). 0 = fly at the rival itself. The Rhino's " +
                 "Bullrush hunter uses 140 (JackstrawHunter's overshoot), carried by the hull so every combat mode gets it.")]
        [SerializeField, Min(0f)] float rivalRunOvershoot;
        [Tooltip("Seconds of the rival's motion to lead the run by (with rivalRunOvershoot on).")]
        [SerializeField, Min(0f)] float rivalRunLeadSeconds = 0.2f;

        [Header("Orbit break (extend and re-attack)")]
        [Tooltip("Off returns this pilot to plain pure pursuit, which ORBITS any objective that " +
                 "sits inside its own minimum turn radius - see PursuitReachability. Only switch " +
                 "it off to isolate a problem.")]
        [SerializeField] bool breakOrbits = true;
        [Tooltip("How hard the break-off turns AWAY from the objective, on top of simply flying " +
                 "straight (0 = roll out and fly the tangent, 1 = split the difference between " +
                 "ahead and directly away).\n\nThis is a LOOK dial, not a performance one: " +
                 "measured over 400 randomized pursuits, 0 through 1.5 all reached 400/400 with " +
                 "mean times inside 0.06s of each other. It is non-zero so the manoeuvre reads as " +
                 "a deliberate break rather than as drifting past.")]
        [SerializeField, Range(0f, 1.5f)] float orbitBreakAwayBias = 0.35f;
        [Tooltip("How long a straight run at the objective the break-off is trying to buy, in " +
                 "SECONDS. The pilot keeps flying away until it has this much separation at its " +
                 "current speed, so the number is simultaneously how long it spends leaving and " +
                 "how long the run back lasts.\n\nSeconds rather than distance because the " +
                 "distance that matters scales with speed - a boosted vessel needs proportionally " +
                 "more room, and 2R/v is a constant for a given turn rate, so this dial means the " +
                 "same thing at every speed.\n\nRaise it for a vessel that needs to DO something " +
                 "on the way in: the Dolphin locks its course on the crystal and then swings its " +
                 "nose onto a rival, and that swing needs runway.")]
        [SerializeField, Min(0f)] float approachRunSeconds = 1.5f;
        [Tooltip("Shortest break-off. Without a floor, an orbit that the turning-circle test did " +
                 "not cause (the detector's job) could exit on its first frame and never actually " +
                 "break off.")]
        [SerializeField, Min(0f)] float orbitBreakMinSeconds = 0.6f;
        [Tooltip("Longest break-off, after which the pilot re-attacks regardless. A safety stop, " +
                 "not a tuning value: an AI that flies away forever is worse than one that orbits. " +
                 "Keep it comfortably above Approach Run Seconds or it truncates the run.")]
        [SerializeField, Min(0.5f)] float orbitBreakMaxSeconds = 6f;
        [Tooltip("How close this pilot has to PASS its objective to count as having arrived - a " +
                 "crystal's collect radius plus a little hull. It is not cosmetic: with 0 the " +
                 "reachability test asks whether the vessel can fly onto an infinitely small " +
                 "point, which at 20 units of range is false for any bearing error over 7 degrees, " +
                 "so the pilot peels away from an objective it was about to reach.")]
        [SerializeField, Min(0f)] float objectiveCaptureRadius = 18f;
        [Tooltip("Never abandon a committed objective for one scoring above this fraction of it. " +
                 "0.75 means a candidate has to be a quarter better to steal the approach; 1 " +
                 "disables commitment and lets any crystal event re-point a pilot that was about " +
                 "to arrive.")]
        [SerializeField, Range(0.1f, 1f)] float objectiveSwitchImprovement = 0.75f;
        [Tooltip("Pick an objective the pilot can make a RUN at - one about Approach Run Seconds " +
                 "away at its current speed - rather than the nearest one.\n\nFor a vessel that " +
                 "has to line something up on the way in: the Dolphin locks its course on a crystal " +
                 "and then swings its nose onto a rival, and a crystal 20 units away gives it a " +
                 "quarter of a second to do it. Costs nothing, because collecting is physical - the " +
                 "pilot still picks up whatever it flies through.")]
        [SerializeField] bool preferApproachRunDistance;
        [Tooltip("The predictive break-off is silenced while the objective lies within this cosine " +
                 "of the direction of travel - i.e. while the range is genuinely falling, since " +
                 "d(range)/dt is -speed*cos(theta). A pilot must never break off something it is " +
                 "closing on. 0.5 is 60 degrees; 1 disables the guarantee.")]
        [SerializeField, Range(0f, 1f)] float breakOffClosingCosine = 0.5f;
        [Tooltip("Degrees swept around the objective, with no progress made, before the empirical " +
                 "detector calls it an orbit. 360 is ONE lap - the most a pilot may circle " +
                 "something before it breaks off. A genuine approach still closes (the progress " +
                 "gate below), so it is never mistaken for one.")]
        [SerializeField, Min(180f)] float orbitSweepDegrees = 360f;
        [Tooltip("Closing to this fraction of the closest range achieved counts as real progress " +
                 "and clears the detector.")]
        [SerializeField, Range(0.1f, 0.999f)] float orbitProgressFraction = 0.9f;
        [Tooltip("A range jump beyond this multiple of the PREVIOUS FRAME's range is read as the " +
                 "objective having been REPLACED rather than as a manoeuvre, and resets the detector.")]
        [SerializeField, Min(1.05f)] float orbitTargetJumpFraction = 1.6f;
        [Tooltip("Seconds a pilot leaves a crystal alone after giving up on it: either it circled " +
                 "it for a full lap (the detector fired), or it already broke off it once and " +
                 "would have to break off it AGAIN. Re-attacking the same spot from the same side " +
                 "is what turned one orbit into four or five. Another eligible crystal is taken " +
                 "instead; if it is the only one, the pilot keeps it and just re-attacks.")]
        [SerializeField, Min(0f)] float orbitAbandonSeconds = 5f;

        [Header("Spin escape (a tight circle far from the objective)")]
        [Tooltip("Seconds of flight each spin check looks back over. A spin is the hull turning a full circle in place, far " +
                 "from what it chases: the bearing to the objective barely turns, so the orbit detector never sees it. The " +
                 "nose lead caused the one measured (2026-11-17 race judge: Spearline's Swordfish circled 11 u wide, 630 u " +
                 "from its ring, for up to 185 s).")]
        [SerializeField, Min(0.5f)] float spinWindowSeconds = 3f;
        [Tooltip("Degrees the heading must turn inside one window to count as a spin. 360 is a full circle.")]
        [SerializeField, Min(180f)] float spinSweepDegrees = 360f;
        [Tooltip("The most the hull may have got anywhere in that window, as a share of the distance its speed flew: a " +
                 "turn that goes somewhere (a ring's U-turn, a weave) is never a spin.")]
        [SerializeField, Range(0.05f, 0.9f)] float spinMaxProgressFraction = 0.35f;
        [Tooltip("A spin counts only while the objective is at least this many of the hull's minimum turn radii away, so " +
                 "the turning-circle break-off keeps everything near the objective.")]
        [SerializeField, Min(1f)] float spinFarTurnRadii = 4f;
        [Tooltip("Seconds the nose lead is let go after a spin: the pilot judges from the nose and flies out of the circle.")]
        [SerializeField, Min(0.5f)] float spinLeadOffSeconds = 3f;

        /// <summary>The mode this pilot races in, once its game data is known (a hull's drive reads its mode's tuning).</summary>
        public bool TryGetGameMode(out GameModes mode)
        {
            mode = gameData != null ? gameData.GameMode : default;
            return gameData != null;
        }

        /// <summary>
        /// Configure AI behavior at runtime (called after spawning for solo-play AI opponents).
        /// </summary>
        public void ConfigureForGameMode(GameDataSO gameDataRef, bool shouldSeekPlayers, float skill)
        {
            gameData = gameDataRef;
            // A hull whose attack a crystal fires keeps seeking crystals and aims its drift at rivals instead.
            _aimDriftAtRivals = shouldSeekPlayers && attackFiredByCrystal;
            seekPlayers = shouldSeekPlayers && !attackFiredByCrystal;
            _rival = null;
            skillLevel = Mathf.Clamp01(skill);
        }

        [SerializeField] List<AIAbility> abilities;

        /// <summary>
        /// This pilot's ability by the name the match replay recorded it under
        /// (<see cref="R_VesselActionHandler.ReplayActionName"/>), so a replay can re-run it on this vessel.
        /// </summary>
        public bool TryFindAbility(string actionName, out ShipActionSO action)
        {
            action = null;
            if (abilities == null) return false;
            foreach (var a in abilities)
            {
                if (a?.Ability && R_VesselActionHandler.ReplayActionName(a.Ability) == actionName) { action = a.Ability; return true; }
                if (a?.SourceAsset && R_VesselActionHandler.ReplayActionName(a.SourceAsset) == actionName) { action = a.Ability ? a.Ability : a.SourceAsset; return true; }
            }
            return false;
        }

        /// <summary>This pilot's instance of the cycled ability of type <typeparamref name="T"/> (the prefab's
        /// <c>abilities</c> list), for a mode that presses it itself - see <see cref="SetAbilityCycleSuppressed"/>.</summary>
        public bool TryFindAbility<T>(out T ability) where T : ShipActionSO
        {
            ability = null;
            if (abilities == null) return false;
            foreach (var a in abilities)
            {
                if (a?.Ability is T inst) { ability = inst; return true; }
                if (a?.SourceAsset is T && a.Ability is T inst2) { ability = inst2; return true; }
            }
            return false;
        }

        // Abilities a mode has taken off the blind cycler (StartAIPilot skips them): the mode owns their timing.
        readonly HashSet<ShipActionSO> _suppressedAbilities = new();

        /// <summary>
        /// Take a cycled ability off the blind timer (or put it back): a mode that knows WHEN a weapon should go off
        /// (the Ark escort's roles: a rocket at a creature on the nose with the Ark out of the lane) presses it itself
        /// with <see cref="PressAbility"/>. Takes the instance <see cref="TryFindAbility{T}"/> returns or the source
        /// asset. The running cycle restarts so the change takes effect now.
        /// </summary>
        public void SetAbilityCycleSuppressed(ShipActionSO ability, bool suppressed)
        {
            if (!ability) return;
            bool changed = suppressed ? _suppressedAbilities.Add(ability) : _suppressedAbilities.Remove(ability);
            if (changed && AutoPilotEnabled) StartAIPilot();
        }

        bool IsCycleSuppressed(AIAbility ability) =>
            _suppressedAbilities.Count > 0
            && ((ability.Ability && _suppressedAbilities.Contains(ability.Ability))
                || (ability.SourceAsset && _suppressedAbilities.Contains(ability.SourceAsset)));

        /// <summary>Start (<paramref name="down"/>) or stop one of this pilot's abilities on its vessel, the way the
        /// cycler does - for a mode that owns the ability's timing.</summary>
        public void PressAbility(ShipActionSO ability, bool down)
        {
            if (!ability || VesselStatus == null) return;
            if (down) VesselActionTape.Start(ability, actionExecutorRegistry, VesselStatus);
            else VesselActionTape.Stop(ability, actionExecutorRegistry, VesselStatus);
        }

        [SerializeField]
        ScriptableEventNoParam OnCellItemsUpdated;

        [SerializeField] private ActionExecutorRegistry actionExecutorRegistry;

        [Header("Boost")]
        [Tooltip("When this hull's autopilot spends its speed resource - on straights toward the " +
                 "objective, conserving it before turns. One asset per boost MECHANIC (hold, pellet, " +
                 "drift-charge, skim ring, throttle dash); see AI/AI_BOOST.md. Empty = the hull flies " +
                 "exactly as before (the Manta and Rhino boost through their own executors instead).")]
        [SerializeField] AIBoostPolicySO boostPolicy;

        enum Corner 
        {
            TopRight = 0,
            BottomRight = 1,
            BottomLeft = 2,
            TopLeft = 3,
        };

        IVessel vessel;
        IVesselStatus VesselStatus => vessel.VesselStatus;
        IInputStatus _inputStatus => VesselStatus.InputStatus;

        float _lastPitchTarget;
        float _lastYawTarget;
        float _lastRollTarget;

        float _maxDistance = 50f;
        float _maxDistanceSquared;

        Vector3 _targetPosition;

        /// <summary>Where the pilot WANTS to be this frame (the objective, the mode's external
        /// target, a chased vessel) — read-only, for an ability that must aim the way the AI is
        /// going (the Stoat's autopilot sling). Steering may differ (the drift look target).</summary>
        public Vector3 TargetPosition => _targetPosition;
        /// <summary>True in a mode whose objective is another pilot (ConfigureForGameMode with seek-players: Joust, Dog
        /// Fight, Broadside) - read-only, for a hull's own combat hook (<see cref="AnglerHuntAutopilot"/>).</summary>
        public bool SeeksPlayers => seekPlayers;
        /// <summary>The match this pilot was configured for (ConfigureForGameMode); null before.</summary>
        public GameDataSO GameData => gameData;
        // Live opponent the AI is chasing in player-seek (Joust) mode. Chosen by the
        // UpdatePlayerTarget coroutine; Update() reads its current position every frame.
        Transform _targetVesselTransform;
        Vector3 _distance;
        bool LookingAtCrystal;

        // Cached mass-cluster goal for the drift look-direction (see ResolveDriftLookDirection),
        // refreshed on massClusterRetargetInterval so the Burst grid query is never per-frame.
        Vector3 _massClusterPosition;
        float _nextMassClusterSample;

        // ---- The aim telegraph (see EngageAimTelegraph) ----
        // Which control this vessel puts its IAimTelegraphAction on, resolved once at Initialize
        // from the vessel's own bindings. _hasAimTelegraph is false for most of the fleet, which is
        // the normal case and must stay silent.
        InputEvents _aimTelegraphInput;
        bool _hasAimTelegraph;
        bool _aimTelegraphHeld;

        // ---- Orbit break (see UpdateOrbitBreak) ----
        bool _extending;
        float _extendElapsed;
        OrbitDetector _orbitDetector;

        // The objective this pilot last broke off from, so a SECOND break-off from the same one
        // gives it up instead of re-attacking into the same orbit (see UpdateOrbitBreak), and the
        // one it gave up and until when (honoured by UpdateCellContent).
        CellItem _brokeOffObjective;
        Vector3 _brokeOffPosition;
        CellItem _abandonedObjective;
        float _abandonedUntil;

        /// <summary>True while this pilot is flying a break-off instead of chasing its objective.</summary>
        public bool IsBreakingOrbit => _extending;

        // The objective this pilot is committed to, so a re-seek can tell "still the best" from
        // "something else edged ahead" - see AIObjectiveScoring.Select.
        CellItem _objectiveItem;

        // Scratch for the selection, reused so a per-crystal-event re-seek allocates nothing.
        readonly List<CellItem> _eligibleObjectives = new();
        readonly List<float> _eligibleDistances = new();

        // Latches the re-seek to the END of a commit, so the loop closes exactly once per cycle.
        // IsDrifting does not fall on the frame the AI releases the control (DriftActionSO reads it
        // back off VesselTransformer.IsDriftActive, and this vessel's ability coroutine runs a drift
        // of its own on a 2s/2s timer), so the "course left the objective" branch can hold for
        // several frames - without this it would re-pick a target every one of them.
        bool _reseekArmed;

        // Optional external steering hook. When set, the provider is sampled every
        // frame and overrides crystal/player seeking entirely. Used by game modes
        // that need bespoke AI objectives (e.g. Astro League ball striking).
        Func<Vector3> _externalTargetProvider;

        /// <summary>
        /// Routes all steering toward positions supplied by <paramref name="provider"/>.
        /// Pass the freshest position each call - it is sampled once per frame.
        /// </summary>
        public void SetExternalTargetProvider(Func<Vector3> provider) => _externalTargetProvider = provider;

        /// <summary>The steering hook set now (a mode's or a crew's), or null: a crew that set one reads this to take back only
        /// its own and never clears a mode's (HoneyguideCrew.Hunt.cs).</summary>
        public Func<Vector3> ExternalTargetProvider => _externalTargetProvider;

        /// <summary>
        /// The last-ditch avoidance hook: asked every frame with the hull's position, its real velocity (course x speed)
        /// and its nose. True (with a point to steer at) means impact is imminent: the steering flies that point instead
        /// of the objective (and the orbit break), a drift is let go (a drift locks the course, so no steering could
        /// change where the hull is going), and the boost driver's line-hold and rotation limit stand down for the frame.
        /// </summary>
        public delegate bool EmergencySteer(Vector3 position, Vector3 velocity, Vector3 forward, out Vector3 steerTo);
        EmergencySteer _emergencySteer;
        public void SetEmergencySteerProvider(EmergencySteer provider) => _emergencySteer = provider;
        /// <summary>The emergency hook overrode this frame's steering.</summary>
        public bool EmergencyActive { get; private set; }

        // Set by the external target provider, for the frame it is sampled in: see MarkAimAsPathLead.
        bool _aimIsPathLead;

        /// <summary>
        /// Called from inside the external target provider: the position it is returning this frame is a LEAD POINT on a
        /// path (a look-ahead along a race line), not an objective to reach. Such a point stays a look-ahead in front, so
        /// its range never falls and a lap of turning reads as an orbit; and on a corner it sits off the nose inside the
        /// turning circle. The orbit break-off is therefore skipped for it, as it already is for a rail
        /// (<see cref="UpdateOrbitBreak"/>). Regatta's race line, 2026-10-25: people's editor races showed every styled
        /// AI hull breaking off its own line and swinging 500-1500 u wide (Tools/Build/regatta_rival_report.py), and the
        /// offline model of the line (regatta_line_sim.py) broke off 3-22 times a race on every hull and course.
        /// Cleared before every sample, so a provider that does not call it keeps the break-off.
        /// </summary>
        public void MarkAimAsPathLead() => _aimIsPathLead = true;

        /// <summary>
        /// The NOSE LEAD, off (0) unless a mode sets it per hull (Regatta: <c>RaceLineStyleSO.NoseLeadGain</c>). An AI
        /// hull's nose follows the rotation its stick COMMANDS through a lag (<c>VesselTransformer.NoseFollowRate</c>, the
        /// fleet's 1.5/s: 0.67 s). The steering below judges its error from the nose, so through that lag it keeps winding
        /// the command on while the nose is still catching up: the command overshoots, then the nose does. At the
        /// Scarab's Time-10 324 u/s that is 60-100 u off its Regatta line and 6-20 missed mouths a race (Regatta Hull
        /// Benchmark, 2026-11-03). With a gain g above 0 the pilot instead places the command where the lagging nose must
        /// be PULLED from - the nose turned toward the aim by g times its error, past the aim when g is over 1 (at most
        /// <see cref="NoseLeadMaxExtraDegrees"/> past it, <see cref="NoseLeadDirection"/>) - and steers the command onto
        /// that, judged from the command. Under a first-order follow the nose then closes its error g times faster
        /// instead of overshooting. The gain is stated at the fleet lag and scaled to this hull's own rate
        /// (<see cref="EffectiveNoseLeadGain"/>). Off while drifting (the nose is free of the course then) and on a nose
        /// with no lag. Input only: the vessel's own flight is untouched. Offline: <c>Tools/Build/scarab_nose_lead_sim.py</c>.
        /// Server-side state, like <c>VesselTransformer.AINoseFollowPerSecond</c>.
        /// </summary>
        public float NoseLeadGain { get; set; }

        /// <summary>How far past the aim the nose lead may place the command, degrees (<see cref="NoseLeadGain"/>).</summary>
        public float NoseLeadMaxExtraDegrees { get; set; } = DefaultNoseLeadMaxExtraDegrees;

        public const float DefaultNoseLeadMaxExtraDegrees = 40f;

        /// <summary>The nose lead never turns the command further than this from the nose, degrees.</summary>
        public const float NoseLeadMaxTurnDegrees = NoseLeadSteering.MaxTurnDegrees;

        /// <summary>
        /// Where the nose lead puts the command: <paramref name="nose"/> turned toward <paramref name="desired"/> by
        /// <paramref name="gain"/> times the angle between them along the same great circle (past
        /// <paramref name="desired"/> when the gain is over 1), but never more than <paramref name="maxExtraDegrees"/> past
        /// it nor <see cref="NoseLeadMaxTurnDegrees"/> from the nose. <paramref name="desired"/> itself when the two are
        /// (anti)parallel or the gain is 0. Pure, for the tests and the offline model (<c>slerp_beyond</c>).
        /// </summary>
        public static Vector3 NoseLeadDirection(Vector3 nose, Vector3 desired, float gain, float maxExtraDegrees) =>
            NoseLeadSteering.Direction(nose, desired, gain, maxExtraDegrees);

        /// <summary>
        /// The gain the nose lead flies with on a nose that follows at <paramref name="noseFollowRate"/> per second:
        /// <paramref name="gain"/> is stated at the fleet lag (<c>VesselTransformer.RotationFollowRate</c>, 1.5/s), and what
        /// it buys is the nose closing at <c>gain x 1.5</c> per second, so a faster nose needs proportionally less lead
        /// and never less than 1 (judging from the command). 0 when the lead is off or the nose has no lag.
        /// </summary>
        public static float EffectiveNoseLeadGain(float gain, float noseFollowRate)
        {
            if (gain <= 0f || noseFollowRate <= 0f || float.IsInfinity(noseFollowRate) || float.IsNaN(noseFollowRate))
                return 0f;
            return Mathf.Max(1f, gain * VesselTransformer.RotationFollowRate / noseFollowRate);
        }

        /// <summary>This frame's nose-lead gain and the commanded forward, or false (judge from the nose, as before).</summary>
        bool TryNoseLead(out float gain, out Vector3 commandedForward)
        {
            gain = 0f;
            commandedForward = default;
            if (NoseLeadGain <= 0f || VesselStatus.IsDrifting || Time.time < _spinLeadOffUntil) return false;
            var transformer = VesselStatus.VesselTransformer;
            if (!transformer) return false;
            gain = EffectiveNoseLeadGain(NoseLeadGain, transformer.NoseFollowRate);
            if (gain <= 0f) return false;
            commandedForward = transformer.CommandedRotation * Vector3.forward;
            return true;
        }

        /// <summary>This pilot's stick (<see cref="NoseLeadSteering.ErrorStick"/>) for the error from
        /// <paramref name="judgedForward"/> to <paramref name="steerDirection"/>, the cross product turned into the nose's
        /// frame.</summary>
        Vector2 StickFor(Vector3 judgedForward, Vector3 steerDirection, float sqrDistance)
        {
            // Vector3.zero + : the sum the stick was always computed from (it turns a -0 axis into +0), so the lead-off
            // stick stays bit for bit what it was before this helper.
            Vector3 localCross = Vector3.zero + transform.InverseTransformDirection(Vector3.Cross(judgedForward, steerDirection));
            return NoseLeadSteering.ErrorStick(localCross, Vector3.Dot(judgedForward, steerDirection), sqrDistance,
                                               _maxDistance, aggressiveness);
        }

        // Set by the external target provider, for the frame it is sampled in: see MarkBellyTarget.
        bool _hasBellyTarget;
        Vector3 _bellyTarget;

        /// <summary>
        /// Called from inside the external target provider: this frame, ROLL so the hull's belly comes onto
        /// <paramref name="worldDirection"/>, instead of the bank the stick couples to the yaw. The aim point still sets
        /// pitch and yaw; only the roll axis (<c>YDiff</c>) is replaced, so a hull can hold a heading and turn its belly
        /// onto something abeam of it - which the yaw-coupled bank cannot do. The Tiger Moth drops along its belly
        /// (Waystation's exit rings face square to the next cluster, WAYSTATION.md). Cleared before every sample, so a
        /// provider that does not call it keeps the coupled bank. Dual-stick only.
        /// </summary>
        public void MarkBellyTarget(Vector3 worldDirection)
        {
            _hasBellyTarget = worldDirection.sqrMagnitude > 1e-6f;
            _bellyTarget = worldDirection;
        }

        /// <summary>Degrees of belly error that ask for full roll stick; less asks proportionally less, so the roll
        /// settles on the target rather than overshooting it.</summary>
        const float BellyRollFullStickDegrees = 30f;

        /// <summary>Restores default crystal/player target seeking.</summary>
        public void ClearExternalTargetProvider()
        {
            _externalTargetProvider = null;
            _nextLegProvider = null;
            _objective = default;
            _throttleFloor = 0f;
            _throttleProvider = null;
        }

        // Where the mode sends the pilot AFTER its current steering target, or null when it does not know.
        Func<Vector3?> _nextLegProvider;

        /// <summary>
        /// Where the pilot flies AFTER the point <see cref="SetExternalTargetProvider"/> gives (the gate races: the
        /// mouth after the approach point, the next ring after the mouth), or null when the mode does not know. Read only
        /// by the boost driver, as <see cref="AIBoostContext.CornerDegrees"/>: how sharp the coming corner is, so a ramp
        /// brakes as much as that corner needs (REGATTA_AI_ROADMAP.md: the one fact a Rhino lacked). Cleared with
        /// <see cref="ClearExternalTargetProvider"/> and carried by <see cref="TakeModeHooksFrom"/>.
        /// </summary>
        public void SetNextLegProvider(Func<Vector3?> provider) => _nextLegProvider = provider;

        // The least throttle a mode asks for (a race: full). The skill throttle still applies above it.
        float _throttleFloor;

        /// <summary>
        /// The least throttle this pilot flies while the mode's hooks are installed, 0..1 (0 = none, the skill
        /// throttle alone). A race asks for full: an AI holding 0.6 throttle in a race is slow by construction
        /// (2026-10-14 Regatta audit: the Rhino cruised at about 19 u/s, the Dolphin at 54 against a human's 68).
        /// Cleared with <see cref="ClearExternalTargetProvider"/> and carried by <see cref="TakeModeHooksFrom"/>.
        /// </summary>
        public void SetThrottleFloor(float floor) => _throttleFloor = Mathf.Clamp01(floor);

        Func<float> _throttleProvider;
        float _modeThrottle = -1f;

        /// <summary>The throttle the mode asks for this frame, or -1 when it leaves it to the pilot.</summary>
        public float ModeThrottle => AutoPilotEnabled ? _modeThrottle : -1f;

        /// <summary>
        /// The mode's own throttle, 0..1, asked every frame and written last, over the skill's and the boost driver's (a
        /// mode whose objective is to STAY somewhere: Hotseat's moving nucleus). Under 1 it also keeps the boost driver from
        /// spending. An answer under 0 leaves the pilot's own throttle. Cleared with the target provider.
        /// </summary>
        public void SetThrottleProvider(Func<float> provider) => _throttleProvider = provider;

        Func<ShipActionSO, bool> _cycledAbilityFilter;

        /// <summary>
        /// Which of the vessel's timed abilities (<c>abilities</c>, pressed on their own clock) may still fire on that
        /// clock: false for an authored asset keeps the cycler off it. For a mode whose AI presses that ability itself
        /// at a moment that matters (Serpent Time cloaks just past a ring a rival still needs, not every 4 s). Null lets
        /// all of them cycle, the default; the mode that sets it clears it.
        /// </summary>
        public void SetCycledAbilityFilter(Func<ShipActionSO, bool> allow) => _cycledAbilityFilter = allow;

        float SteeringThrottle => Mathf.Clamp(Mathf.Max(throttle, _throttleFloor), 0f, 1f);

        /// <summary>What a mode's steering hook is doing for a pilot (<see cref="ObjectiveReport"/>).</summary>
        public enum ObjectivePhase
        {
            None = 0,
            Approach = 1,        // flying at the approach point before a ring
            Through = 2,         // committed: flying through the ring's mouth
            CrystalDetour = 3,   // a crystal on the way to the ring
            NotNoticed = 4,      // difficulty: the ring is not noticed yet
            Misjudged = 5,       // difficulty: the ring's mouth is misjudged
            Override = 6,        // the mode's own aim (Regatta: an Urchin riding its rail)
            Finished = 7,        // past the last ring
        }

        /// <summary>
        /// What a mode's steering hook is doing for this pilot this frame, for a viewer (the Third Eye) - never read
        /// by the pilot itself. The mode's provider fills it as it decides (<see cref="ReportObjective"/>). Value data
        /// only, so reporting every frame allocates nothing; the viewer turns it into words.
        /// </summary>
        public struct ObjectiveReport
        {
            /// <summary>False until a mode reports.</summary>
            public bool Has;
            public ObjectivePhase Phase;
            /// <summary>The thing the mode is after (a ring's centre, a crystal) - not the steering point.</summary>
            public Vector3 Objective;
            /// <summary>Ring on the course (0-based) and lap (1-based), or -1 when the mode has neither.</summary>
            public int Ring, Lap;
            /// <summary>True when the phase is a difficulty mistake (GateRaceHandicap): drawn in a warning colour.</summary>
            public bool Mistake;
        }

        ObjectiveReport _objective;

        /// <summary>The mode's last report for this pilot (see <see cref="ObjectiveReport"/>).</summary>
        public ObjectiveReport Objective => _objective;

        /// <summary>
        /// Where the thing this pilot is AFTER is (a Regatta ring), else the point it steers for. A hull autopilot gauges
        /// RANGE with this and bearing with <see cref="TargetPosition"/>: when a mode steers along a race line the
        /// steering point always sits one look-ahead away, so a "how close is my target" question asked of it never comes
        /// true (the Stoat's field autopilot never laid a pair; the Rhino and Dolphin drives never fired, 2026-10-17). A
        /// difficulty mistake keeps the believed point: a pilot that has not noticed or has misjudged its ring must not
        /// judge the true one. The one pilot-side read of the mode's report.
        /// </summary>
        public Vector3 ObjectivePosition => _objective.Has && !_objective.Mistake ? _objective.Objective : _targetPosition;

        /// <summary>A mode's steering hook says what it is doing (presentation only, no allocation).</summary>
        public void ReportObjective(ObjectivePhase phase, Vector3 objective, int ring = -1, int lap = -1) =>
            _objective = new ObjectiveReport
            {
                Has = true, Phase = phase, Objective = objective, Ring = ring, Lap = lap,
                Mistake = phase == ObjectivePhase.NotNoticed || phase == ObjectivePhase.Misjudged,
            };

        /// <summary>The boost policy's name and what its driver is doing, or null when this hull has no live policy.</summary>
        public string BoostStatus => _boostActive && boostPolicy
            ? $"{boostPolicy.name}: {_boostDriver.Status ?? "idle"}"
            : null;

        /// <summary>
        /// Optional override for the DRIFT LOOK-DIRECTION only - where the AI points its nose
        /// while its course stays locked on the objective. Deliberately a SEPARATE hook from
        /// <see cref="SetExternalTargetProvider"/>, because they answer different questions: the
        /// steering hook decides where the AI GOES (and overrides crystal seeking entirely, which
        /// is fatal in any mode whose objective is a crystal), while this one only decides what it
        /// AIMS AT once it is already going somewhere.
        ///
        /// The Bends is the case that needed it: the Dolphin's blast is fired BY collecting a
        /// crystal, so the AI must keep seeking crystals exactly as the platform already makes it -
        /// but the thing worth pointing the cone at there is an opposing PILOT, not the densest
        /// cluster of hostile mass that <see cref="ResolveDriftLookDirection"/> finds by default.
        ///
        /// Returns a world POSITION. It is sampled on the drift path only, so a null or
        /// unresolvable provider costs nothing and simply falls back to the mass cluster and then
        /// to the legacy flip - the same graceful chain the default already runs.
        /// </summary>
        public void SetDriftLookTargetProvider(Func<Vector3?> provider) => _driftLookTargetProvider = provider;

        /// <summary>Restores the default (mass-cluster) drift look-direction.</summary>
        public void ClearDriftLookTargetProvider() => _driftLookTargetProvider = null;

        Func<Vector3?> _driftLookTargetProvider;

        AIPilotBelief _belief;

        /// <summary>
        /// The lobby AI difficulty's mistakes on this pilot (<see cref="AIPilotBelief"/>): late notice
        /// and a misjudged target, applied to whatever point this pilot wants to reach. Null on Legendary
        /// and on every mode that does not offer the difficulty - the pilot then flies exactly as shipped.
        /// </summary>
        public void SetTargetBelief(AIPilotBelief belief) => _belief = belief;

        /// <summary>The belief this pilot flies on, or null (diagnostics; the Third Eye reads it).</summary>
        public AIPilotBelief Belief => _belief;

        /// <summary>
        /// Move the MODE's steering hooks (<see cref="SetExternalTargetProvider"/> and
        /// <see cref="SetDriftLookTargetProvider"/>) off <paramref name="source"/> and onto this
        /// pilot, leaving <paramref name="source"/> with none.
        ///
        /// <para>A mode installs its hooks on the AUTOPILOT OF THE HULL each bot spawned in, and
        /// each hook reads its bot's live <c>Player.Vessel</c>. The arena pilot swap
        /// (<c>PilotSwap</c>) hands a bot a DIFFERENT hull mid-match, so without this the bot's
        /// objective stayed on the hull a human had just taken - inert there, since that
        /// autopilot is off - and the bot flew its new hull on the platform default with no idea
        /// what the mode wanted (a racing bot seeking crystals instead of rings, a striker that
        /// never struck). The hooks follow the BOT, which is what they were always about.</para>
        /// </summary>
        public void TakeModeHooksFrom(AIPilot source)
        {
            if (!source || source == this) return;
            _externalTargetProvider = source._externalTargetProvider;
            _emergencySteer = source._emergencySteer;
            _driftLookTargetProvider = source._driftLookTargetProvider;
            _belief = source._belief;
            _throttleFloor = source._throttleFloor;
            _throttleProvider = source._throttleProvider;
            _nextLegProvider = source._nextLegProvider;
            source._nextLegProvider = null;
            source._externalTargetProvider = null;
            source._driftLookTargetProvider = null;
            source._belief = null;
            source._throttleFloor = 0f;
            source._throttleProvider = null;
        }

        /// <summary>
        /// The control the COMMIT loop drives - the input the commit branch presses to lock the
        /// course and free the nose (on the Dolphin: the drift + charge boost + drift trail trio).
        /// One name for it so the commit branches and the ability-cycler exclusion below can never
        /// drift apart about which control they are talking about.
        /// </summary>
        const InputEvents CommitControl = InputEvents.LeftStickAction;

        // Scratch for the commit-control binding lookup in StartAIPilot.
        readonly List<ShipActionSO> _commitBoundActions = new();

        Dictionary<Corner, AvoidanceBehavior> CornerBehaviors;

        #region Avoidance Stuff
        const float Clockwise = -1;
        const float CounterClockwise = 1;
        struct AvoidanceBehavior
        {
            public float width;
            public float height;
            public float spin;
            public Vector3 direction;

            public AvoidanceBehavior(float width, float height, float spin, Vector3 direction)
            {
                this.width = width;
                this.height = height;
                this.spin = spin;
                this.direction = direction;
            }
        }
        #endregion

        public bool AutoPilotEnabled { get; private set; }

        private void OnEnable()
        {
            OnCellItemsUpdated.OnRaised += UpdateCellContent;
        }

        private void OnDisable()
        {
            OnCellItemsUpdated.OnRaised -= UpdateCellContent;

            // Covers the paths StopAIPilot does not: a vessel despawned or swapped mid-drift, and
            // the scene unloading under a live match.
            ReleaseAimTelegraph();
            EndOrbitBreak();
            _boostDriver?.Release();
        }


        /// <summary>
        /// The cell runtime this pilot hunts in. Serialized per prefab (the scene's shared
        /// asset), retargetable at runtime for the one case where a vessel flies in a cell
        /// that is NOT the scene's own: the mode preview's satellite arena. Left pointing at
        /// the menu asset, a relocated vessel's autopilot keeps chasing the MENU cell's
        /// crystals 120k units away and flies straight back out of the arena.
        /// </summary>
        public CellRuntimeDataSO CellData => cellData;

        /// <summary>
        /// Point this pilot at a different cell's runtime data and re-seek immediately.
        /// Callers restore the previous value (read <see cref="CellData"/> first) when the
        /// excursion ends.
        /// </summary>
        public void RetargetCell(CellRuntimeDataSO data)
        {
            cellData = data;
            // Drop the held objective outright: commitment hysteresis would otherwise keep the
            // pilot on an item from the PREVIOUS cell, which is exactly the flight this exists
            // to prevent.
            _objectiveItem = null;
            UpdateCellContent();
        }

        void UpdateCellContent()
        {
            // When seeking players (Joust mode), ignore cell item updates
            if (seekPlayers) return;

            // Guard against early calls before vessel is assigned
            if (vessel == null || VesselStatus == null) return;

            // cellData is unset on a vessel spawned outside a cell (tool scenes). It used to be
            // safe to dereference blind because this only ran from Initialize and from a cell's own
            // SOAP raise - neither of which happens without a cell. The drift loop now re-seeks from
            // Update(), so a null here would be an exception EVERY FRAME rather than never.
            if (cellData == null) return;

            var cellItems = cellData.CellItems;
            _eligibleObjectives.Clear();
            _eligibleDistances.Clear();

            var myDomain = VesselStatus.Domain;
            // An attack a crystal fires: a crystal near a rival is the one worth taking (rivalCrystalWeight).
            var rivalTf = _aimDriftAtRivals && rivalCrystalWeight > 0f ? NearestRival(transform.position)?.Vessel?.Transform : null;

            foreach (var item in cellItems)
            {
                // A destroyed item (a heart collected and pooled, a retired corridor cell's crystal) can still be
                // in a runtime list this pilot reads while another list raises OnCellItemsUpdated - and this
                // handler runs INSIDE that Raise, so a throw here aborted the caller: CellConveyor.SpawnCoreCrystal
                // -> StandCell lost its world and the escort skipped it (The Boneyard at d1, The Maw at d6).
                if (!item) continue;
                // Debuffs are disguised as desireable to the other team
                // So, if it's good, or if it's bad but made by another team, go for it
                if (item.ItemType != ItemType.Buff &&
                    (item.ItemType != ItemType.Debuff || item.ownDomain == myDomain)) continue;

                // Skip buff items that belong to another player's domain.
                // Only target items with no domain (Blue sentinel) or matching our own domain.
                // When our domain is Blue (e.g. Menu_Main autopilot before pick),
                // skip this check so the vessel still chases crystals freely.
                if (item.ItemType == ItemType.Buff
                    && myDomain != Domains.Blue
                    && item.ownDomain != Domains.Blue
                    && item.ownDomain != myDomain)
                    continue;

                _eligibleObjectives.Add(item);
                float cost = Vector3.Distance(item.transform.position, transform.position);
                if (rivalTf != null) cost += rivalCrystalWeight * Vector3.Distance(item.transform.position, rivalTf.position);
                _eligibleDistances.Add(cost);
            }

            // A crystal this pilot just gave up on (it circled it, or would have broken off it a
            // second time) sits out for orbitAbandonSeconds - unless it is the only one there is,
            // in which case a fresh attack on it beats loitering at the cell centre.
            if (_abandonedObjective != null && Time.time < _abandonedUntil && _eligibleObjectives.Count > 1)
            {
                int abandoned = _eligibleObjectives.IndexOf(_abandonedObjective);
                if (abandoned >= 0)
                {
                    _eligibleObjectives.RemoveAt(abandoned);
                    _eligibleDistances.RemoveAt(abandoned);
                }
            }

            var previousObjective = _objectiveItem;

            // The selection - which objective, and whether to abandon the one already committed to
            // - lives in AIObjectiveScoring so the shipped path is the one the tests cover. It is
            // not a formality: the original inline version compared a squared distance against a
            // SQUARED threshold variable, making the bound d^4, so every candidate after the first
            // passed and the pilot took the LAST eligible item rather than the nearest. Since the
            // list re-orders as crystals are collected and respawned - and every respawn re-runs
            // this - its objective jumped to an arbitrary crystal mid-approach, which reads on
            // screen as an AI swerving away from a crystal it was about to collect.
            int held = _objectiveItem != null ? _eligibleObjectives.IndexOf(_objectiveItem) : -1;
            int pick = AIObjectiveScoring.Select(
                _eligibleDistances, held, preferApproachRunDistance,
                Mathf.Abs(VesselStatus.Speed) * approachRunSeconds, objectiveSwitchImprovement);

            _objectiveItem = pick >= 0 ? _eligibleObjectives[pick] : null;

            // A new objective is a new pursuit: sweep accumulated around the old one says nothing
            // about it. The detector also notices the range jump itself, but not when the new
            // crystal happens to sit at a similar range - say so explicitly.
            if (_objectiveItem != previousObjective && !_extending)
                _orbitDetector.Reset();

            if (_objectiveItem != null)
                _targetPosition = _objectiveItem.transform.position;
            else if (cellData.Cell != null)
                _targetPosition = cellData.Cell.transform.position;
        }

        /// <summary>
        /// Where the AI POINTS while it drifts away from a crystal it has already lined up.
        ///
        /// <para>The drift is the interesting half of AI flight: <c>VesselStatus.Course</c> stays
        /// locked on the crystal (so the vessel keeps travelling toward it) while the nose swings
        /// somewhere else, which is how a drifting vessel lays trail, skims, and fires along an
        /// axis that is not its heading. What it points AT is therefore a real decision, and it
        /// used to be <c>-desiredDirection</c> — a flat 180° flip away from the objective, which
        /// aims at nothing in particular and reads as the AI spinning on the spot.</para>
        ///
        /// <para>It now aims at a CLUSTER OF MASS, resolved through the cell's Burst density grid
        /// (<see cref="Cell.GetExplosionTarget"/>) — the exact query aggression-1 fauna use to hunt
        /// prey, so "go where the mass is" is one system on this platform rather than a per-mode
        /// re-derivation. The grid is keyed so <c>GetExplosionTarget(myDomain)</c> returns the
        /// densest region of mass HOSTILE to this pilot, and it already excludes nucleus-interior
        /// and shielded mass — i.e. it can only ever point at mass the AI is allowed to attack.</para>
        ///
        /// <para>Falls back to the legacy flip when there is no cell, no mass to find, or the
        /// cluster happens to lie in the same direction as the crystal (in which case the drift
        /// would not turn the vessel at all).</para>
        /// </summary>
        Vector3 ResolveDriftLookDirection(Vector3 towardTarget)
        {
            // A mode may name what this pilot should point at (The Bends: an opposing pilot).
            // It wins outright - see TryGetProvidedLookDirection for why it does NOT inherit the
            // mass cluster's would-this-turn-the-vessel test.
            if (TryGetProvidedLookDirection(out var towardProvided))
                return towardProvided;

            return TryGetMassClusterDirection(towardTarget, out var towardMass)
                ? towardMass
                : -towardTarget;
        }

        /// <summary>
        /// Note what is NOT here: the "would this drift actually turn the vessel?" test that
        /// <see cref="TryGetMassClusterDirection"/> applies. That rule belongs to the FALLBACK,
        /// whose whole job is to find somewhere interesting to point; an aim point lying along the
        /// objective makes it pointless, so it defers.
        ///
        /// A provider names the thing the mode wants pointed at. "It is already roughly ahead" is
        /// the BEST case, not a failure — and rejecting it there did real damage: The Bends'
        /// provider hands back the nearest rival, so any time that rival was within 26° of the
        /// crystal the AI was flying at, this fell through to the mass cluster and turned the nose
        /// AWAY from the pilot it was supposed to be lining up on.
        /// </summary>
        bool TryGetProvidedLookDirection(out Vector3 direction)
        {
            direction = default;
            Vector3? provided;
            if (_driftLookTargetProvider != null) provided = _driftLookTargetProvider();
            else if (_aimDriftAtRivals) provided = RivalAimPoint();
            else return false;

            if (!provided.HasValue) return false;

            var offset = provided.Value - transform.position;
            if (offset.sqrMagnitude < 1f) return false;

            direction = offset.normalized;
            return true;
        }

        /// <summary>A ram hull's run (<see cref="rivalRunOvershoot"/>): through the chased rival's led position and on past
        /// it along the run - JackstrawHunter.RunPoint, carried by the hull.</summary>
        Vector3 RivalRunPoint()
        {
            Vector3 aim = _targetVesselTransform.position;
            var status = _targetVesselStatus;
            if (status != null) aim += status.Course * (status.Speed * rivalRunLeadSeconds);
            Vector3 run = aim - transform.position;
            return run.sqrMagnitude > 1e-4f ? aim + run.normalized * rivalRunOvershoot : aim;
        }

        IVesselStatus _targetVesselStatus;

        // The hull's own rival aim (attackFiredByCrystal in a seek-players mode).
        bool _aimDriftAtRivals;
        IPlayer _rival;
        float _nextRivalSample;

        /// <summary>
        /// Where to point an <see cref="attackFiredByCrystal"/> hull's drift: the nearest live rival in reach (humans
        /// first), led by the time the attack's front takes to arrive. Null = no rival in reach (the mass cluster).
        /// The Bends' aim hook, carried by the hull (BendsController.ArmAimHooks).
        /// </summary>
        Vector3? RivalAimPoint()
        {
            if (gameData == null || VesselStatus == null) return null;
            Vector3 selfPos = transform.position;
            if (Time.time >= _nextRivalSample || !IsLiveRival(_rival))
            {
                _nextRivalSample = Time.time + rivalAimRetargetSeconds;
                _rival = NearestRival(selfPos);
            }

            var rivalTf = _rival?.Vessel?.Transform;
            if (rivalTf == null) return null;
            Vector3 rivalPos = rivalTf.position;
            if ((rivalPos - selfPos).sqrMagnitude > rivalAimMaxRange * rivalAimMaxRange) return null;

            var status = _rival.Vessel.VesselStatus;
            Vector3 velocity = status != null ? status.Course * status.Speed : Vector3.zero;
            // Two passes: where the rival will be when the front arrives, then the arrival time at that point.
            float lead = RivalAimLeadTime(Vector3.Distance(rivalPos, selfPos));
            lead = RivalAimLeadTime(Vector3.Distance(rivalPos + velocity * lead, selfPos));
            return rivalPos + velocity * lead;
        }

        float RivalAimLeadTime(float distance) =>
            (2f * rivalAimBlastDuration / Mathf.PI) * Mathf.Asin(Mathf.Clamp01(distance / rivalAimBlastReach)) + rivalAimLeadSeconds;

        bool IsLiveRival(IPlayer candidate) =>
            candidate != null && candidate.Domain != VesselStatus.Domain && candidate.Vessel?.Transform != null &&
            !ReferenceEquals(candidate.Vessel, vessel);

        IPlayer NearestRival(Vector3 from)
        {
            IPlayer best = null;
            float bestScore = float.MaxValue;
            float humanFocusSqr = rivalAimHumanFocus * rivalAimHumanFocus;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var candidate = players[i];
                if (!IsLiveRival(candidate)) continue;
                float score = (candidate.Vessel.Transform.position - from).sqrMagnitude;
                if (!candidate.IsInitializedAsAI) score /= humanFocusSqr;
                if (score >= bestScore) continue;
                bestScore = score;
                best = candidate;
            }
            return best;
        }

        bool TryGetMassClusterDirection(Vector3 towardTarget, out Vector3 direction)
        {
            direction = default;

            var cell = cellData != null ? cellData.Cell : null;
            if (cell == null) return false;

            // Burst density query on a cadence; the cached point is flown at in between.
            if (Time.time >= _nextMassClusterSample)
            {
                _nextMassClusterSample = Time.time + massClusterRetargetInterval;
                _massClusterPosition = cell.GetExplosionTarget(VesselStatus.Domain);
            }

            var offset = _massClusterPosition - transform.position;
            if (offset.sqrMagnitude < 1f) return false;

            direction = offset.normalized;

            // Same bearing as the objective ⇒ the drift would be a no-op; take the flip instead.
            return Vector3.Dot(direction, towardTarget) < 0.9f;
        }

        // Joust targeting. The coroutine only RE-SELECTS which opponent to chase; Update()
        // reads that opponent's LIVE position every frame (via _targetVesselTransform), so the
        // AI never chases a stale 0.5s-old point. While locked on, it re-selects on the slower
        // playerSeekUpdateInterval; with NO opponent it re-scans on the faster
        // playerReacquireInterval and SelectClosestOpponent falls back to the cell centre,
        // instead of holding a stale/zero target and flying off along the forward axis.
        IEnumerator UpdatePlayerTarget()
        {
            while (AutoPilotEnabled)
            {
                SelectClosestOpponent();
                yield return CosmicShore.Utility.WaitCache.Seconds(
                    _targetVesselTransform != null ? playerSeekUpdateInterval : playerReacquireInterval);
            }
        }

        void SelectClosestOpponent()
        {
            if (gameData == null || vessel == null) return;

            var myDomain = VesselStatus.Domain;
            float closestSqDist = Mathf.Infinity;
            Transform best = null;
            IVesselStatus bestStatus = null;

            foreach (var player in gameData.Players)
            {
                // Skip self and teammates (same-domain), and any player without a live vessel.
                if (player.Domain == myDomain) continue;
                if (player.Vessel == null) continue;

                var candidate = player.Vessel.Transform;
                if (candidate == null) continue; // destroyed vessel transform (Unity null)

                var sqDist = Vector3.SqrMagnitude(candidate.position - transform.position);
                if (sqDist < closestSqDist)
                {
                    closestSqDist = sqDist;
                    best = candidate;
                    bestStatus = player.Vessel.VesselStatus;
                }
            }

            _targetVesselTransform = best;
            _targetVesselStatus = bestStatus;

            if (best != null)
                _targetPosition = best.position;
            else if (cellData != null && cellData.Cell != null)
                // No opponent found - loiter toward the cell centre rather than holding a
                // stale/zero target. Mirrors the crystal-seek fallback in UpdateCellContent().
                _targetPosition = cellData.Cell.transform.position;
        }

        // The prefab's own ability list and steering, captured the first time a Mass-Space plan row replaces them,
        // so a later Initialize in any other mode flies the authored AI again.
        List<AIAbility> _authoredAbilities;
        Vector4 _authoredSteer;

        /// <summary>
        /// In a Mass-Space mode, fly this hull's learned Mass-Space AI (<see cref="AIMassSpacePlanSO"/>): its ability
        /// cycle replaces the prefab's list, its scales apply to both ends of the aggressiveness and throttle lerps.
        /// Any other mode (or no row) restores the authored values.
        /// </summary>
        void ApplyMassSpacePlan()
        {
            AIMassSpacePlanSO.Row row = null;
            bool hasRow = gameData != null && vessel?.VesselStatus != null
                          && AIMassSpacePlanSO.TryGetRow(vessel.VesselStatus.VesselType, gameData.GameMode, out row);
            if (!hasRow && _authoredAbilities == null) return;
            if (_authoredAbilities == null)
            {
                _authoredAbilities = new List<AIAbility>();
                foreach (var a in abilities ?? new List<AIAbility>())
                    if (a != null)
                        _authoredAbilities.Add(new AIAbility { Ability = a.SourceAsset ? a.SourceAsset : a.Ability, Duration = a.Duration, Cooldown = a.Cooldown });
                _authoredSteer = new Vector4(defaultThrottleHigh, defaultThrottleLow, defaultAggressivenessHigh, defaultAggressivenessLow);
            }
            var source = hasRow ? row.Abilities : _authoredAbilities;
            abilities = new List<AIAbility>();
            foreach (var a in source)
                if (a?.Ability)
                    abilities.Add(new AIAbility { Ability = a.Ability, Duration = a.Duration, Cooldown = a.Cooldown });
            float t = hasRow ? row.ThrottleScale : 1f, k = hasRow ? row.AggressivenessScale : 1f;
            defaultThrottleHigh = Mathf.Min(1f, _authoredSteer.x * t);
            defaultThrottleLow = Mathf.Min(1f, _authoredSteer.y * t);
            defaultAggressivenessHigh = _authoredSteer.z * k;
            defaultAggressivenessLow = _authoredSteer.w * k;
        }

        public void Initialize(IVessel v)
        {
            vessel = v;
            ApplyMassSpacePlan();

            foreach (var ability in abilities)
            {
                var asset = ability.Ability;
                if (asset == null) continue;

                ability.SourceAsset = asset;
                var inst = Instantiate(asset);
                inst.name = $"{asset.name} [AI:{vessel.VesselStatus.PlayerName}]";
                inst.Initialize(VesselStatus);
                ability.Ability = inst;
            }

            _maxDistanceSquared = _maxDistance * _maxDistance;
            aggressiveness = defaultAggressiveness;
            throttle = defaultThrottle;

            CornerBehaviors = new Dictionary<Corner, AvoidanceBehavior>() {
                { Corner.TopRight, new AvoidanceBehavior (raycastWidth, raycastHeight, Clockwise, Vector3.zero ) },
                { Corner.BottomRight, new AvoidanceBehavior (raycastWidth, -raycastHeight, CounterClockwise, Vector3.zero ) },
                { Corner.BottomLeft, new AvoidanceBehavior (-raycastWidth, -raycastHeight, Clockwise, Vector3.zero ) },
                { Corner.TopLeft, new AvoidanceBehavior (-raycastWidth, raycastHeight, CounterClockwise, Vector3.zero ) }
            };

            // Pick up any crystals that were spawned before this AI was initialized
            UpdateCellContent();

            // Which control does this hull put its aim telegraph on? Asked ONCE, of the vessel's own
            // bindings, so the AI never names a vessel or a trigger - see IAimTelegraphAction. Most
            // of the fleet has none and this is simply false forever after.
            var handler = VesselStatus?.ActionHandler;
            _hasAimTelegraph = handler != null &&
                               handler.TryGetInputForAction<IAimTelegraphAction>(out _aimTelegraphInput);

            // The boost driver, built against THIS vessel's bindings (null when it binds none of
            // the ability the policy drives). A re-Initialize lets go of the previous one first.
            _boostDriver?.Release();
            // A mode's own tuning when it has one (AIBoostPolicySO.ForMode: e.g. RhinoAIBoostPolicy_Regatta, learned from
            // editor flights), at this intensity when that has its own (DolphinAIBoostPolicy_Switchback_I4); the hull's
            // policy otherwise.
            var policy = gameData != null
                ? AIBoostPolicySO.ForMode(boostPolicy, gameData.GameMode,
                    gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 0)
                : boostPolicy;
            _boostDriver = policy ? policy.CreateDriver(VesselStatus, actionExecutorRegistry) : null;
            _boostActive = false;
        }

        public void StartAIPilot()
        {
            // Idempotent, by clearing rather than by refusing. StartCoroutine below is per-call
            // and StopAIPilot's StopCoroutine is a no-op (it is handed a FRESH iterator, which
            // matches nothing), so a second start used to duplicate every ability coroutine
            // permanently - two overlapping drift cycles on a hull whose AI ability is a drift,
            // and no way back. Several callers can legitimately both fire (Player.StartPlayer's
            // AI branch and any explicit ToggleAIPilot), so this belongs here, not in each.
            //
            // NOT an `if (AutoPilotEnabled) return` guard: OnDisable leaves AutoPilotEnabled TRUE
            // while Unity kills every coroutine on the component, so an early-out would refuse to
            // restart them on the next enable and silently leave the pilot steering with no
            // abilities. Clearing first is correct in both cases. Every coroutine this component
            // runs is started below and restarted below, so the sweep is exactly this method's own.
            StopAllCoroutines();
            foreach (var ability in _activeAbilities)
                VesselActionTape.Stop(ability.Ability, actionExecutorRegistry, VesselStatus);
            _activeAbilities.Clear();
            _boostDriver?.Release();

            AutoPilotEnabled = true;
            _boostActive = ResolveBoostActive();

            // A pilot that manages its own drift (the commit loop: line up a crystal, lock the
            // course, swing the nose onto the aim) must not ALSO blind-cycle the abilities bound
            // to that control. The cycler's StopAction lands on the SHARED per-vessel executor,
            // so on its own 2s/2s clock it was ending the very drift the commit branch was
            // holding: the course lock broke mid-approach (snapping the course onto the nose -
            // i.e. toward whatever the AI was aiming at), the commit unwound, and the blast, when
            // it eventually fired, went out along a nose that was back to steering at the
            // crystal. Worse, the cycler's own random 2s drifts LOCKED the course while active,
            // so the AI could not steer at all for half of every cycle. Both read on screen as
            // "the AI roams around its target, tries to aim, and never hits" - the shipped state
            // of The Bends until 2026-08-22. The commit loop starts and stops these abilities
            // itself; everything not bound to the commit control still cycles as before.
            _commitBoundActions.Clear();
            if (drift)
                VesselStatus?.ActionHandler?.CollectBoundActions(CommitControl, _commitBoundActions);

            foreach (var ability in abilities)
            {
                if (ability.SourceAsset != null && _commitBoundActions.Contains(ability.SourceAsset))
                    continue;
                // A mode that presses this one itself (SetAbilityCycleSuppressed).
                if (IsCycleSuppressed(ability))
                    continue;
                // Same reason, other owner: the boost driver presses this one itself.
                if (_boostActive && _boostDriver.Drives(ability.SourceAsset))
                    continue;
                StartCoroutine(UseAbilityCoroutine(ability));
            }

            if (seekPlayers)
            {
                StartCoroutine(UpdatePlayerTarget());
            }
        }

        public void StopAIPilot()
        {
            AutoPilotEnabled = false;

            // Before the coroutines, because Update() stops running the moment AutoPilotEnabled is
            // false and this is the last chance to put the telegraph down.
            ReleaseAimTelegraph();
            EndOrbitBreak();
            _boostDriver?.Release();
            _boostActive = false;

            // A STOPPED pilot must leave its hull holding NOTHING. That used to be harmless to get
            // wrong, because the only stop was the menu's freestyle toggle, where the same player
            // picks the controls straight back up. The arena pilot swap (PilotSwap) hands the hull
            // to a DIFFERENT pilot mid-flight, and it inherited whatever the autopilot was in the
            // middle of: a commit drift (course locked on a crystal, nose free - held until the
            // AI's own steering released it, which never runs again) and a cycled ability still
            // inside its Duration. Played as "the D-pad sent me into a spin I couldn't get out of".
            //
            // The cycled abilities: the old per-ability StopCoroutine was handed a FRESH iterator
            // and matched nothing (StartAIPilot's comment already says so), so the loops ran on to
            // the end of whatever Duration they were in. Kill them outright, and stop by hand the
            // ones that had started - StopAllCoroutines alone would strand those ON.
            StopAllCoroutines();
            foreach (var ability in _activeAbilities)
                VesselActionTape.Stop(ability.Ability, actionExecutorRegistry, VesselStatus);
            _activeAbilities.Clear();

            if (_commitDriftHeld)
            {
                SetCommitDriftHeld(false);
                vessel?.StopShipControllerActions(CommitControl);
            }
        }

        // The cycled abilities currently between their StartAction and StopAction, and whether
        // this pilot is holding the commit drift - the two things StopAIPilot has to give back.
        readonly HashSet<AIAbility> _activeAbilities = new();
        bool _commitDriftHeld;

        /// <summary>
        /// The commit drift is held or let go. While held the pilot also holds the left trigger fully down: on a
        /// GAMEPAD device the drift's depth IS the trigger (VesselTransformer.GetTriggerSum), and an AI's device is the
        /// host's, so with a pad plugged in an untriggered commit drifted at depth 0 - the course never locked, the
        /// Dolphin weaved and never charged (2026-10-14 Regatta audit; the unmerged 0f4ef8c0c's holdDriftTrigger, for
        /// the Dolphin too). Only the commit loop writes it, and only the Dolphin flies the commit loop (drift: 1).
        /// </summary>
        void SetCommitDriftHeld(bool held)
        {
            if (_commitDriftHeld == held) return;
            _commitDriftHeld = held;
            var status = vessel != null ? vessel.VesselStatus : null;
            var input = status != null ? status.InputStatus : null;
            if (input != null) input.LeftTriggerAnalog = held ? 1f : 0f;
        }

        static readonly Unity.Profiling.ProfilerMarker s_pmUpdate = new("AI.Pilot.Update");
        void Update()
        {
            using var __pm = s_pmUpdate.Auto();
            if (!AutoPilotEnabled)
                return;

            if (VesselStatus.IsStationary)
            {
                // A stopped vessel is not committed to anything, and the telegraph is the one AI
                // input that would otherwise stay lit through the pause. The break-off goes with
                // it: a vessel that is not moving has no turning circle to be trapped by, and the
                // sweep accumulated before it stopped describes a pursuit that is no longer running.
                ReleaseAimTelegraph();
                EndOrbitBreak();
                _boostDriver?.Release();
                return;
            }

            // Player-seek (Joust): track the chosen opponent's LIVE position every frame so the
            // AI steers at where the target IS, not where it was at the last coroutine tick. When
            // _targetVesselTransform is null (no opponent / destroyed) we keep the fallback target
            // the coroutine set (cell centre).
            if (seekPlayers && _targetVesselTransform != null)
                _targetPosition = rivalRunOvershoot > 0f ? RivalRunPoint() : _targetVesselTransform.position;

            // External steering hook (e.g. Astro League ball striking) overrides all other
            // targeting when set - checked last so it always wins.
            _aimIsPathLead = false;
            _hasBellyTarget = false;
            if (_externalTargetProvider != null)
                _targetPosition = _externalTargetProvider();

            // The lobby difficulty edits what the pilot BELIEVES about that target - never how it
            // flies to it. Null on Legendary, so Legendary is the shipped pilot.
            if (_belief != null)
                _targetPosition = _belief.Believe(_targetPosition, transform.position, HeadingDirection(), Time.time);

            // Where the pilot WANTS to be is _targetPosition; where it steers may differ, because a
            // pursuer with a bounded turn radius cannot fly straight at an objective sitting inside
            // its own turning circle - it orbits instead. UpdateOrbitBreak decides, and while it
            // says to break off the steering below flies an escape point rather than the objective.
            Vector3 toObjective = _targetPosition - transform.position;
            UpdateOrbitBreak(toObjective);
            UpdateSpinEscape(toObjective);

            Vector3 steerTarget = _extending
                ? transform.position + PursuitReachability.EscapeDirection(
                      toObjective, HeadingDirection(), orbitBreakAwayBias) * EscapeLegLength()
                : _targetPosition;

            // Imminent impact beats everything above, including a committed drift (whose locked course would carry the
            // hull straight on into the obstacle whatever the nose did) - Switchback 2026-10-29, "dolphins eat prisms".
            Vector3 dodge = default;
            EmergencyActive = _emergencySteer != null &&
                              _emergencySteer(transform.position, HeadingDirection() * VesselStatus.Speed, transform.forward,
                                              out dodge);
            if (EmergencyActive)
            {
                steerTarget = dodge;
                if (VesselStatus.IsDrifting || _commitDriftHeld)
                {
                    vessel.StopShipControllerActions(CommitControl);
                    SetCommitDriftHeld(false);
                }
                ReleaseAimTelegraph();
            }

            _distance = steerTarget - transform.position;
            Vector3 desiredDirection = _distance.normalized;

            // Boost policy (AI_BOOST.md). Ticked BEFORE the commit branches: the drift-charge
            // driver may release the commit drift here and then hold the next one off.
            _modeThrottle = _throttleProvider?.Invoke() ?? -1f;
            TickBoostPolicy(toObjective);
            bool commitHeldOff = _boostActive && _boostDriver.HoldsOffCommit;

            // A break-off is not a commitment, so it must not drift and must not light the aim
            // telegraph: the vessel is repositioning, and announcing an aim at the escape point
            // would be announcing an aim at nothing. The branches below read this, and the
            // drift-ended branch is what releases a telegraph already lit.
            LookingAtCrystal = !_extending && !EmergencyActive &&
                               Vector3.Dot(desiredDirection, VesselStatus.Course) >= .9f;
            if (commitHeldOff)
            {
                // Spending the charge a commit would cancel: no commit, no telegraph, and nothing
                // to unwind (the release already happened in TickBoostPolicy).
                ReleaseAimTelegraph();
            }
            else if (LookingAtCrystal && drift && !VesselStatus.IsDrifting && CommitSpeedOk())
            {
                // COMMIT. The course locks onto the objective and the nose is freed to swing
                // elsewhere; from here the vessel is travelling at the crystal no matter where it
                // points, which is exactly the window in which announcing the aim is honest.
                VesselStatus.Course = desiredDirection;
                vessel.PerformShipControllerActions(CommitControl);
                SetCommitDriftHeld(true);
                EngageAimTelegraph();
                desiredDirection = ResolveDriftLookDirection(desiredDirection);
            }
            else if (_commitDriftHeld && VesselStatus.IsDrifting && !CanCommitAt(VesselStatus.Speed, commitMinSpeed))
            {
                // Our commit drift is holding the hull (nearly) still: a drift that keeps its speed keeps 0, and
                // with no motion the aim never swings off course to end it. Let go; the throttle takes over.
                vessel.StopShipControllerActions(CommitControl);
                SetCommitDriftHeld(false);
                ReleaseAimTelegraph();
            }
            else if (LookingAtCrystal && VesselStatus.IsDrifting)
            {
                // Drifting AND on course for the objective - the same committed state as the branch
                // above, reached the other way. It matters that this engages too: this vessel's AI
                // ability coroutine runs its own drift on a 2s/2s timer, so roughly half the time
                // the AI lines up a crystal the drift is ALREADY on and the commit branch never
                // fires. The rule is the state, not the transition: while the course is locked on
                // the objective and the vessel is drifting, the aim is announced.
                EngageAimTelegraph();
                desiredDirection = ResolveDriftLookDirection(desiredDirection);
            }
            else if (VesselStatus.IsDrifting)
            {
                // The course has swung off the objective - the AI overshot it, someone else took
                // it, or it moved. Straighten up, stop announcing, and go find another one. That
                // last step is what CLOSES the loop: without it the AI keeps the target it can no
                // longer reach until the cell happens to raise OnCellItemsUpdated, which is a
                // crystal event and not a "this pilot needs a new goal" event.
                vessel.StopShipControllerActions(CommitControl);
                SetCommitDriftHeld(false);
                ReleaseAimTelegraph();

                if (_reseekArmed)
                {
                    _reseekArmed = false;
                    UpdateCellContent();
                }
            }
            else
            {
                // Neither committed nor unwinding a commit. Nothing above can hold the telegraph in
                // this state, but the drift flag is written from three places (this loop, the drift
                // action, and the transformer's ease-out) and only one of them is here - so the
                // invariant is enforced rather than assumed: the telegraph is lit if and only if the
                // course is locked on the objective and the vessel is drifting along it.
                ReleaseAimTelegraph();
            }


            if (_distance.sqrMagnitude < float.Epsilon) // On top of the target - avoid div-by-zero (guards the sqrMagnitude divisor below)
            {
                // Don't latch the previous frame's turn input (which would keep the vessel
                // veering with nothing to steer toward). Fly a clean straight pass-through.
                if (VesselStatus.IsSingleStickControls)
                {
                    _inputStatus.EasedLeftJoystickPosition = Vector2.zero;
                    WriteTriggerThrottle(SteeringThrottle);
                }
                else
                {
                    _inputStatus.XSum = 0;
                    _inputStatus.YSum = 0;
                    _inputStatus.YDiff = 0;
                    _inputStatus.XDiff = SteeringThrottle;
                }
                return;
            }

            float sqrMagnitude = _distance.sqrMagnitude;
            // The error is judged from the nose, or with the nose lead (NoseLeadGain) from the COMMAND toward where the
            // lagging nose must be pulled from. The stick turns the command about the nose's own axes either way.
            Vector3 judgedForward = transform.forward;
            Vector3 steerDirection = desiredDirection;
            bool leading = TryNoseLead(out float leadGain, out Vector3 commandedForward);
            if (leading)
            {
                steerDirection = NoseLeadDirection(transform.forward, desiredDirection, leadGain, NoseLeadMaxExtraDegrees);
                judgedForward = commandedForward;
            }
            aggressiveness = 100f;  // Multiplier to mitigate vanishing cross products that cause aimless drift
            Vector2 stick = StickFor(judgedForward, steerDirection, sqrMagnitude);

            if (VesselStatus.IsSingleStickControls)
            {
                // A single stick's roll is its x (SingleStickVesselTransformer): no roll the pilot could decouple.
                _inputStatus.EasedLeftJoystickPosition = new Vector2(stick.x, -stick.y);
                WriteTriggerThrottle((LookingAtCrystal && ram) ? 1 : SteeringThrottle);
            }
            else
            {
                _inputStatus.XSum = stick.x;
                _inputStatus.YSum = stick.y;
                // The roll stick is the yaw stick, and none while the nose lead steers (NoseLeadSteering.RollStick:
                // a roll about the nose's forward swings the command the lead holds off the nose into a corkscrew).
                _inputStatus.YDiff = _hasBellyTarget ? BellyRoll() : NoseLeadSteering.RollStick(leading, stick.x);
                _inputStatus.XDiff = (LookingAtCrystal && ram) ? 1 : SteeringThrottle;
            }

            if (_boostActive && _boostDriver.HoldsLine && !EmergencyActive)
                CentreStick();
            if (_boostActive && !EmergencyActive && VesselStatus.IsSingleStickControls)
            {
                // The trigger-throttle hull takes the boost driver's throttle on RT/LT.
                if (_boostDriver.HoldsFullThrottle) WriteTriggerThrottle(1f);
                float driverThrottle = _boostDriver.Throttle;
                if (driverThrottle >= 0f) WriteTriggerThrottle(Mathf.Clamp01(driverThrottle));
            }
            if (_boostActive && !EmergencyActive && !VesselStatus.IsSingleStickControls)
            {
                if (_boostDriver.HoldsFullThrottle) _inputStatus.XDiff = 1f;
                float driverThrottle = _boostDriver.Throttle;
                if (driverThrottle >= 0f) _inputStatus.XDiff = Mathf.Clamp01(driverThrottle);
                float rotationLimit = _boostDriver.RotationLimit;
                if (rotationLimit >= 0f) LimitRotation(rotationLimit);
            }

            if (_modeThrottle >= 0f)
            {
                if (VesselStatus.IsSingleStickControls) WriteTriggerThrottle(Mathf.Clamp01(_modeThrottle));
                else _inputStatus.XDiff = Mathf.Clamp01(_modeThrottle);
            }

            //aggressiveness += aggressivenessIncrease * Time.deltaTime;
            throttle += throttleIncrease * Time.deltaTime;
        }
        
        /// <summary>
        /// Fast enough to commit a drift: at least <paramref name="minSpeed"/>, and on a hull whose drift
        /// <paramref name="holdsSpeed"/> also <paramref name="upToSpeedShare"/> of <paramref name="throttleTarget"/>
        /// (the speed the throttle is taking it to), since that drift keeps the speed it begins at. Keeping a held
        /// commit drift asks only the first part (<c>holdsSpeed: false</c>): a drift at speed is never let go for
        /// the throttle target rising under it.
        /// </summary>
        public static bool CanCommitAt(float speed, float minSpeed, bool holdsSpeed = false, float throttleTarget = 0f,
                                       float upToSpeedShare = 0f) =>
            speed >= minSpeed && (!holdsSpeed || speed >= upToSpeedShare * throttleTarget);

        bool CommitSpeedOk()
        {
            var transformer = VesselStatus.VesselTransformer;
            bool holds = transformer && transformer.HoldsSpeedWhileDrifting;
            return CanCommitAt(VesselStatus.Speed, commitMinSpeed, holds,
                               holds ? transformer.CurrentThrottleTarget : 0f, commitUpToSpeedShare);
        }

        /// <summary>
        /// A target BEHIND the nose is turned toward at full stick. The steering above scales with the cross product,
        /// whose length is sin(error): it shrinks to nothing as the target goes dead astern, so a pilot whose target sat
        /// 180 deg behind it wrote no turn at all and flew away from it in a straight line. Nothing else caught it: the
        /// orbit detector sees a steady bearing and the turning-circle test only fires near the target. Measured in
        /// Yash's Switchback race of 2026-10-26 (I4): an AI Dolphin missed gate 0's mouth, broke off, came out of the
        /// break-off with its approach point 179-180 deg behind it, and flew 14,600 u away from the course for the
        /// remaining 230 s. With <paramref name="forwardDot"/> under 0 (more than 90 deg off the nose) the turn axis is
        /// the cross product's direction, or the hull's own up (a yaw) when the target is exactly astern, at full
        /// deflection. Elsewhere nothing changes; past ~120 deg the old stick was already full. Pure, for the tests.
        /// </summary>
        public static void TurnHardIfBehind(float forwardDot, ref Vector3 localCross, ref float angleDegrees) =>
            NoseLeadSteering.TurnHardIfBehind(forwardDot, ref localCross, ref angleDegrees);

        /// <summary>
        /// The direction this vessel is actually TRAVELLING — the quantity a turn radius applies
        /// to. Outside a drift it is the nose; inside one the course is locked and the nose swings
        /// free, which is why the nose is the wrong vector to reason about reachability with.
        /// </summary>
        Vector3 HeadingDirection()
        {
            var course = VesselStatus.Course;
            return course.sqrMagnitude > 1e-6f ? course : transform.forward;
        }

        /// <summary>
        /// Separation the break-off flies out to before turning back — the runway the return leg
        /// gets. Two floors, and the larger wins:
        ///
        /// <list type="bullet">
        /// <item><b>The geometric one</b>, <c>2R − c</c>: below it the objective can still be
        /// inside the turning circle, so exiting there can leave the pilot trapped exactly as it
        /// was. This is the guarantee and it is not optional.</item>
        /// <item><b>The tactical one</b>, <c>speed × approachRunSeconds</c>: how much STRAIGHT RUN
        /// the pilot wants at its objective once it turns back. Purely geometric break-offs turn
        /// around the instant they are allowed to, which is correct for arriving and useless for a
        /// vessel that has to line something up on the way in.</item>
        /// </list>
        ///
        /// Expressing the second as a TIME is what makes it portable: the separation that matters
        /// scales with speed, and <c>2R/v = 2/ω</c> is a constant for a given turn rate, so a run
        /// measured in seconds means the same thing on a drifting Dolphin at 357 u/s as on a
        /// Squirrel at cruise.
        /// </summary>
        float RequiredApproachRun(float minTurnRadius)
        {
            float geometric = PursuitReachability.GuaranteedReachableSeparation(
                minTurnRadius, objectiveCaptureRadius);
            if (float.IsInfinity(geometric)) geometric = _maxDistance;

            float tactical = Mathf.Abs(VesselStatus.Speed) * approachRunSeconds;
            return Mathf.Max(geometric, tactical);
        }

        /// <summary>How far ahead to place the escape point. Beyond the runway, so the steering
        /// treats it as a bearing to hold rather than a waypoint to arrive at.</summary>
        float EscapeLegLength()
        {
            float run = RequiredApproachRun(
                VesselStatus.VesselTransformer != null ? VesselStatus.VesselTransformer.MinTurnRadius : 0f);
            return run > 1f ? run * 2f : _maxDistance;
        }

        /// <summary>
        /// Break a pursuit orbit by <b>extending and re-attacking</b> — fly out, come around, come
        /// back in on an arc the vessel can actually fly.
        ///
        /// <para><b>Why an AI orbits at all, and why tuning never fixed it.</b> A vessel flying at
        /// speed <c>v</c> with a maximum turn rate <c>ω</c> cannot turn tighter than
        /// <c>R = v / ω</c>. Pure pursuit — steer at the objective, as hard as possible — therefore
        /// CANNOT reach anything inside one of the two circles of radius <c>R</c> tangent to its own
        /// velocity: every frame it turns as hard as it can, every frame the objective stays inside,
        /// and the result is a stable orbit. Raising aggressiveness is exactly the wrong response,
        /// which is why the failure survives every tuning pass. It is the classic Dubins-vehicle
        /// reachability condition, and the remedy is the one pilots use: you have to leave first.</para>
        ///
        /// <para><b>Two triggers, because there are two kinds of orbit.</b> The turning-circle test
        /// is exact and PREDICTIVE — it fires before a single lap is flown — but it only describes
        /// the orbit that bounded turn rate causes.
        /// <see cref="OrbitDetector"/> is the empirical backstop for every other cause (a target
        /// that keeps moving, an impulse fighting the pursuit), measuring the symptom: angle swept
        /// around the objective with no progress made.</para>
        ///
        /// <para><b>The exit is a guarantee, not a guess.</b> The reachability test is
        /// <c>|d| &lt; 2R·sin θ</c> and <c>sin θ ≤ 1</c>, so <c>2R</c> of separation makes the
        /// objective reachable from ANY heading. The break-off also ends early once the objective
        /// is clear of a deliberately SMALLER circle — a Schmitt-trigger dead band, without which
        /// the pilot would exit on the frame the test cleared and re-enter on the next — but never
        /// before <see cref="orbitBreakMinSeconds"/>, because a detector-triggered break-off has no
        /// turning-circle condition to clear and would otherwise end on its first frame.</para>
        ///
        /// <para><b>Not while drifting.</b> A drift locks <c>Course</c> and deliberately stops the
        /// vessel from turning at all, so the model does not describe it — every drift would read as
        /// an unbreakable orbit. A drift is a committed manoeuvre with its own exit; when it ends
        /// badly the pilot re-seeks, and the break-off is available again the moment it does.</para>
        ///
        /// <para>Measured over 400 randomized pursuits against the shipped vessel model: pure
        /// pursuit reached 326/400 objectives, this reaches 400/400, for +0.36 s of mean time and
        /// no change in the worst case.</para>
        /// </summary>
        void UpdateOrbitBreak(Vector3 toObjective)
        {
            // Riding a rail is not an orbit: the rail's aim point is always a lead ahead, so the range never falls and
            // a lap of turning would trip the detector (2026-10-14 Regatta audit: an AI Urchin rode at 0.6 throttle).
            // Nor is following a path's lead point (MarkAimAsPathLead): the same lead-ahead aim as a rail.
            if (!breakOrbits || VesselStatus.IsDrifting || VesselStatus.IsAttached || _aimIsPathLead)
            {
                EndOrbitBreak();
                return;
            }

            float radius = VesselStatus.VesselTransformer != null
                ? VesselStatus.VesselTransformer.MinTurnRadius
                : 0f;

            if (_extending)
            {
                _extendElapsed += Time.deltaTime;

                bool hasRunway = toObjective.magnitude >= RequiredApproachRun(radius);
                if ((hasRunway && _extendElapsed >= orbitBreakMinSeconds) ||
                    _extendElapsed >= orbitBreakMaxSeconds)
                    EndOrbitBreak();
                return;
            }

            // A pilot must never break off something it is CLOSING ON. d(range)/dt is
            // -speed*cos(theta), so "the objective is inside this cosine of the direction of
            // travel" IS "the range is falling", in one dot product and no state. Measured cost:
            // none - across 400 randomized pursuits the break-off count and timings are identical
            // with the gate at 60 degrees and with it off, because the predictive test only ever
            // fires once the pilot is already flying tangentially. It ships anyway, because that
            // makes "no last-second swerve" a property of the code rather than an observation
            // about one sample.
            bool closing = Vector3.Dot(toObjective.normalized, HeadingDirection().normalized)
                           > breakOffClosingCosine;

            bool unreachable = !closing && PursuitReachability.IsInsideTurningCircle(
                toObjective, HeadingDirection(), radius, objectiveCaptureRadius);
            bool orbiting = _orbitDetector.Tick(toObjective, orbitSweepDegrees,
                                                orbitProgressFraction, orbitTargetJumpFraction);

            if (!unreachable && !orbiting) return;

            _extending = true;
            _extendElapsed = 0f;

            // Never a second lap on the same crystal. A full lap already flown (the detector) or a
            // second break-off from the same objective means re-attacking it from here is how one
            // orbit becomes five: the pilot comes back on the same arc and is trapped the same way.
            // Give it up for a while and take another; the break-off itself still runs, because it
            // is what gets the pilot out of the circle it is in.
            if (_objectiveItem != null && !seekPlayers && _externalTargetProvider == null)
            {
                // Same instance AND same place: a pooled crystal respawned elsewhere is a new
                // objective as far as reachability is concerned.
                bool brokeOffHereBefore = _objectiveItem == _brokeOffObjective &&
                    (_objectiveItem.transform.position - _brokeOffPosition).sqrMagnitude <
                    objectiveCaptureRadius * objectiveCaptureRadius;

                if (orbiting || brokeOffHereBefore)
                    AbandonObjective();
                else
                {
                    _brokeOffObjective = _objectiveItem;
                    _brokeOffPosition = _objectiveItem.transform.position;
                }
            }

            // The sweep accumulated on the way IN says nothing about the pursuit that follows the
            // break-off, and leaving it would re-fire the detector immediately on re-attack.
            _orbitDetector.Reset();
        }

        void AbandonObjective()
        {
            _abandonedObjective = _objectiveItem;
            _abandonedUntil = Time.time + orbitAbandonSeconds;
            _brokeOffObjective = null;
            // Drop the commitment first, or AIObjectiveScoring's hysteresis would hand the same
            // crystal straight back.
            _objectiveItem = null;
            UpdateCellContent();
        }

        float _spinSweep, _spinElapsed, _spinPath, _spinLeadOffUntil = -1f;
        Vector3 _spinStart, _spinLastHeading, _spinLastPos;
        bool _spinArmed;

        /// <summary>True while the nose lead is let go after a spin (<see cref="UpdateSpinEscape"/>).</summary>
        public bool IsEscapingSpin => Time.time < _spinLeadOffUntil;

        /// <summary>
        /// The SPIN escape: the hull has turned a full circle in place, far from its objective. The orbit detector cannot
        /// see this (the bearing to an objective hundreds of units off barely turns) and the turning-circle test does not
        /// apply (the objective is nowhere near the circle). Measured cause: the nose lead (<see cref="NoseLeadGain"/>),
        /// whose command, up to <see cref="NoseLeadMaxExtraDegrees"/> past the aim, kept the nose turning (2026-11-17,
        /// Spearline). The pilot lets the lead go for <see cref="spinLeadOffSeconds"/> and judges from the nose, which
        /// flies it out; nothing else changes, so a pilot that never spins flies exactly as before.
        /// </summary>
        void UpdateSpinEscape(Vector3 toObjective)
        {
            Vector3 heading = HeadingDirection();
            Vector3 pos = transform.position;
            if (!_spinArmed || VesselStatus.IsDrifting || VesselStatus.IsAttached || _aimIsPathLead || NoseLeadGain <= 0f ||
                heading.sqrMagnitude < 1e-6f)
            {
                _spinArmed = heading.sqrMagnitude >= 1e-6f;
                _spinSweep = _spinElapsed = _spinPath = 0f;
                _spinStart = _spinLastPos = pos;
                _spinLastHeading = heading;
                return;
            }

            _spinSweep += Vector3.Angle(_spinLastHeading, heading);
            _spinPath += Vector3.Distance(_spinLastPos, pos);
            _spinElapsed += Time.deltaTime;
            _spinLastHeading = heading;
            _spinLastPos = pos;
            if (_spinElapsed < spinWindowSeconds) return;

            float radius = VesselStatus.VesselTransformer != null ? VesselStatus.VesselTransformer.MinTurnRadius : 0f;
            bool far = toObjective.magnitude > Mathf.Max(radius * spinFarTurnRadii, objectiveCaptureRadius);
            bool inPlace = _spinPath > 1f && Vector3.Distance(_spinStart, pos) < _spinPath * spinMaxProgressFraction;
            if (far && inPlace && _spinSweep >= spinSweepDegrees)
                _spinLeadOffUntil = Time.time + spinLeadOffSeconds;

            _spinSweep = _spinElapsed = _spinPath = 0f;
            _spinStart = pos;
        }

        /// <summary>The roll stick that turns the belly onto <see cref="_bellyTarget"/> about the nose: the signed angle,
        /// about forward, from the hull's down to the target's part square to the nose (VesselTransformer.Roll turns by
        /// <c>YDiff</c> about forward, the same sense as <c>Vector3.SignedAngle</c>). Zero when the target is on the nose
        /// line, where no roll helps.</summary>
        float BellyRoll()
        {
            Vector3 forward = transform.forward;
            Vector3 square = Vector3.ProjectOnPlane(_bellyTarget, forward);
            if (square.sqrMagnitude < 1e-6f) return 0f;
            float degrees = Vector3.SignedAngle(-transform.up, square, forward);
            return Mathf.Clamp(degrees / BellyRollFullStickDegrees, -1f, 1f);
        }

        /// <summary>
        /// Extend and re-attack NOW, without waiting for the turning-circle test or the orbit detector:
        /// for a caller that already knows the pursuit failed. A gate race calls it when its pilot crosses
        /// the ring's plane outside the mouth (<see cref="GateRaceController"/>), because by then the far-side
        /// point is behind it and close, which the detector only notices after a lap of circling it
        /// (2026-10-15 Regatta AI studio: 17/32 Hard races finished without this, 30/32 with it).
        /// The break-off then ends by <see cref="UpdateOrbitBreak"/>'s own rules. No-op where a break-off
        /// could not run (breaking off, drifting or attached).
        /// </summary>
        public void BreakOffNow()
        {
            if (!breakOrbits || vessel == null) return;
            var status = VesselStatus;
            if (status == null || status.IsDrifting || status.IsAttached) return;
            _extending = true;
            _extendElapsed = 0f;
            _orbitDetector.Reset();
        }

        void EndOrbitBreak()
        {
            if (!_extending) return;
            _extending = false;
            _extendElapsed = 0f;
            _orbitDetector.Reset();
        }

        /// <summary>
        /// Hold this vessel's <see cref="IAimTelegraphAction"/> — the Dolphin's Echo Sight today —
        /// for as long as the AI is committed to a drift onto its objective.
        ///
        /// <para><b>Why the AI holds it at all.</b> A telegraph does nothing for the pilot pressing
        /// it; it exists so everyone ELSE can read the aim. A human Dolphin holds it to see its own
        /// cone, and the side effect is that rivals learn what it is about to take. An AI has no
        /// use for the first half and every reason to pay the second: without this an AI's blast
        /// arrives with no warning while a human's is always announced, which is the wrong
        /// asymmetry — the harder opponent should be the more readable one.</para>
        ///
        /// <para><b>Held for exactly the drift.</b> The drift IS the commitment: the course is
        /// locked on the crystal, so the cone that eventually comes out is already decided in
        /// direction. Announcing before the commit would be a lie (the AI is still choosing) and
        /// announcing after it would be pointless (the blast has happened). The Dolphin's whole
        /// weapon is "bank energy, drift onto a crystal, release a cone" and this lights up for the
        /// middle beat of it.</para>
        ///
        /// <para><b>Replicated on purpose.</b> An AI pilot runs on the server only, and a telegraph
        /// nobody else sees is not a telegraph — see
        /// <see cref="R_VesselActionHandler.PerformShipControllerActionsReplicated"/> for why this
        /// is the one class of AI input that has to travel while the drift itself does not.</para>
        ///
        /// Idempotent: the latch means an <see cref="Update"/> that re-enters the commit branch
        /// (a drift that has not registered yet) cannot stack presses.
        /// </summary>
        void EngageAimTelegraph()
        {
            if (!_hasAimTelegraph || _aimTelegraphHeld) return;

            var handler = VesselStatus?.ActionHandler;
            if (handler == null) return;

            handler.PerformShipControllerActionsReplicated(_aimTelegraphInput);
            _aimTelegraphHeld = true;
            _reseekArmed = true;
        }

        /// <summary>
        /// Stop announcing. Called when the drift ends, and again from
        /// <see cref="StopAIPilot"/> and <see cref="OnDisable"/> — a telegraph is the one AI input
        /// that leaves something on screen, so every path out of autopilot has to put it down or
        /// the mark outlives the behaviour that raised it.
        /// </summary>
        void ReleaseAimTelegraph()
        {
            if (!_aimTelegraphHeld) return;
            _aimTelegraphHeld = false;

            var handler = VesselStatus?.ActionHandler;
            if (handler == null) return;

            handler.StopShipControllerActionsReplicated(_aimTelegraphInput);
        }

        #region Boost policy (AI_BOOST.md)

        // Built at Initialize from boostPolicy against this vessel's bindings; null when the hull
        // has no policy or binds none of its ability. _boostActive is the per-start verdict
        // (mode gate, AI-player gate) and is what every hook below reads.
        AIBoostDriver _boostDriver;
        bool _boostActive;

        bool ResolveBoostActive()
        {
            if (_boostDriver == null || boostPolicy == null) return false;
            if (gameData != null && !boostPolicy.AllowsMode(gameData.GameMode)) return false;
            if (boostPolicy.RequireAIPlayer && (VesselStatus?.Player == null || !VesselStatus.IsInitializedAsAI))
                return false;
            return true;
        }

        void TickBoostPolicy(Vector3 toObjective)
        {
            if (!_boostActive) return;

            // The drivers judge the thing the pilot is AFTER (the mode's objective, a ring): its bearing, its range (the
            // runway) and the turn there. On a race line the steering point sits one look-ahead (0.35-0.8 s) ahead, so
            // judged by it no straight is ever long enough: the Rhino needs 1.5 s to ramp, the Dolphin 2.5 s to spend, and
            // neither would ever have fired on the line (2026-10-17). A difficulty mistake keeps the believed point: a
            // pilot that has not noticed or has misjudged its ring must not spend against the true one.
            Vector3 judged = ObjectivePosition;
            Vector3 toJudged = _objective.Has && !_objective.Mistake ? judged - transform.position : toObjective;
            // The leg after the objective, from the objective (zero when the mode does not say, or while breaking off).
            Vector3 nextLeg = !_extending && _nextLegProvider?.Invoke() is Vector3 after ? after - judged : default;
            // On a path (a race line's lead point, MarkAimAsPathLead) "is this straight" is asked of where the pilot is
            // going, not of the ring round the bend (AIBoostContext.PathDirection); the runway and corner stay the ring's.
            Vector3 toPath = _aimIsPathLead && !_extending ? toObjective : default;
            _boostDriver.Tick(new AIBoostContext(
                toJudged, HeadingDirection(), transform.forward, VesselStatus.Speed, LastStickDeflection(),
                _extending, _commitDriftHeld,
                VesselStatus.IsTranslationRestricted || _modeThrottle is >= 0f and < 1f, nextLeg, toPath));

            // The drift-charge driver spends the bank by ending the commit drift on a straight -
            // the same release the off-course branch performs, just earlier.
            if (_boostDriver.TakeCommitReleaseRequest() && _commitDriftHeld)
            {
                vessel.StopShipControllerActions(CommitControl);
                SetCommitDriftHeld(false);
                ReleaseAimTelegraph();
            }
        }

        /// <summary>The stick this pilot last wrote (a frame stale at most - the same read the
        /// Manta's drive makes), as the larger axis deflection.</summary>
        float LastStickDeflection()
        {
            if (VesselStatus.IsSingleStickControls)
            {
                var stick = _inputStatus.EasedLeftJoystickPosition;
                return Mathf.Max(Mathf.Abs(stick.x), Mathf.Abs(stick.y));
            }
            return Mathf.Max(Mathf.Abs(_inputStatus.XSum), Mathf.Abs(_inputStatus.YSum));
        }

        /// <summary>Scale the three steering axes down together so their sum stays at or under
        /// <paramref name="limit"/>: the same direction of turn, gentler.</summary>
        void LimitRotation(float limit)
        {
            float sum = Mathf.Abs(_inputStatus.XSum) + Mathf.Abs(_inputStatus.YSum) + Mathf.Abs(_inputStatus.YDiff);
            if (sum <= limit || sum <= 1e-6f) return;
            float k = limit / sum;
            _inputStatus.XSum *= k;
            _inputStatus.YSum *= k;
            _inputStatus.YDiff *= k;
        }

        /// <summary>
        /// A one-thumb hull whose throttle is its triggers (the reworked Urchin,
        /// <see cref="GunVesselTransformer.FliesOnTriggers"/>) gets the throttle on RT/LT, the only
        /// throttle it has. <paramref name="throttle01"/> is the XDiff the pilot would have written,
        /// rest 0.5 = stop, so 1 is full RT, 0 full LT, and every AI tuning keeps its meaning. Any
        /// other single-stick hull has an implicit full throttle and is left alone.
        /// </summary>
        void WriteTriggerThrottle(float throttle01)
        {
            if (VesselStatus.VesselTransformer is not GunVesselTransformer { FliesOnTriggers: true }) return;
            float signed = Mathf.Clamp((throttle01 - 0.5f) / 0.5f, -1f, 1f);
            _inputStatus.RightTriggerAnalog = Mathf.Max(0f, signed);
            _inputStatus.LeftTriggerAnalog = Mathf.Max(0f, -signed);
        }

        /// <summary>Hold the line: no turn input this frame, throttle untouched.</summary>
        void CentreStick()
        {
            if (VesselStatus.IsSingleStickControls)
            {
                _inputStatus.EasedLeftJoystickPosition = Vector2.zero;
                return;
            }
            _inputStatus.XSum = 0;
            _inputStatus.YSum = 0;
            _inputStatus.YDiff = 0;
        }

        #endregion

        IEnumerator UseAbilityCoroutine(AIAbility action)
        {
            yield return new WaitForSeconds(3);
            while (AutoPilotEnabled)
            {
                // A mode that presses this ability itself, at moments it chooses, keeps the cycler off it.
                if (_cycledAbilityFilter != null && !_cycledAbilityFilter(action.SourceAsset ? action.SourceAsset : action.Ability))
                {
                    yield return CosmicShore.Utility.WaitCache.Seconds(Mathf.Max(0.5f, action.Duration + action.Cooldown));
                    continue;
                }
                VesselActionTape.Start(action.Ability, actionExecutorRegistry, VesselStatus);
                _activeAbilities.Add(action);
                yield return CosmicShore.Utility.WaitCache.Seconds(action.Duration);
                _activeAbilities.Remove(action);
                VesselActionTape.Stop(action.Ability, actionExecutorRegistry, VesselStatus);
                yield return CosmicShore.Utility.WaitCache.Seconds(action.Cooldown);
            }
        }
    }
}