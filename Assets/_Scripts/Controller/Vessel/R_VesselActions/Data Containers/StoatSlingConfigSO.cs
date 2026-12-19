using CosmicShore.Data;
using CosmicShore.Gameplay;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Stoat's SLINGSHOT, the SWING (<c>R_VesselActions/STOAT.md</c>, <c>STOAT_DIPOLE.md</c> §1b): every number behind a
    /// right trigger that places a small black hole where the right stick's reticle is (Yash, 2026-12-09), which swings
    /// the hull round it by the angle the trigger asks and lets it go on that heading; with two up on opposite sides, a pass
    /// between them is thrown straight on, faster. The hole itself is the black hole's (<c>Docs/BLACK_HOLE.md</c>); this file
    /// only decides where, how big, how long and how it turns you.
    ///
    /// <para><b>Retired 2026-11-21</b> (Yash): the catch orbit and its aimed exit, the skim sling, the trampoline and the
    /// crystal style, and every row they read. The swing is the only Time-mode slingshot, for every pilot. The drawn reach
    /// ring and exit line, and their rows, went on 2026-11-22. ONE cue came back on purpose on 2026-12-03 (Yash): the swing
    /// reticle (<see cref="reticle"/>, <c>StoatSwingReticle</c>), drawn for the pilot flying this hull and nobody else.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "StoatSlingConfig", menuName = "ScriptableObjects/Vessel Actions/Stoat Sling Config")]
    public sealed class StoatSlingConfigSO : ScriptableObject
    {
        [Header("Squeeze")]
        [Tooltip("Keyboard / mouse / touch have no analog trigger: seconds of hold that count as a full squeeze.")]
        [SerializeField, Range(0.1f, 5f)] float holdRampSeconds = 3f;

        [Tooltip("The autopilot writes no trigger; its every swing is this fraction of a full squeeze.")]
        [SerializeField, Range(0f, 1f)] float autopilotHold01 = 0.5f;

        [Header("The SWING (Yash, 2026-11-11: a lone black hole, the angle from the stick)")]
        [Tooltip("The black hole's horizon, world units: its size on screen.")]
        [SerializeField, Range(0.2f, 10f)] float swingHorizon = 0.8f;

        [Tooltip("The swing starts once you are this close to the hole, world units (× Space's reach)...")]
        [SerializeField, Range(10f, 300f)] float swingReach = 70f;

        [Tooltip("...and the hole is at least this far off your nose, degrees (you are passing beside it, not flying into it). " +
                 "90 (Yash, 2026-12-03: \"the black hole need to be the epicenter\"): the turn starts when the hole is level with " +
                 "you, so the swing circles the hole at your closest distance.")]
        [SerializeField, Range(0f, 90f)] float swingCatchDegrees = 90f;

        [Tooltip("The least a swing turns you, degrees: its trigger only just pressed (Yash, 2026-12-03: the trigger's squeeze " +
                 "picks the turn, StoatSlingMath.SwingTriggerDegrees).")]
        [SerializeField, Range(0f, 180f)] float swingMinDegrees = 15f;

        [Tooltip("The most a swing turns you, degrees: its trigger all the way in. 180 = a full turn back the way you came.")]
        [SerializeField, Range(0f, 180f)] float swingMaxDegrees = 180f;

        [Tooltip("The fastest a swing turns you, degrees a second (it turns at your speed over your distance from the hole, up " +
                 "to this). Below speed / distance the cap widens the circle past the hole. 180 (Yash, 2026-12-04: \"I don't " +
                 "want super fast movement\"): a hole 75 u aside turns a swing's ~188 u/s at ~145 deg/s, under the cap, so the " +
                 "hole stays the centre and swingHoldGain has room to pull a drifting hull back.")]
        [SerializeField, Range(30f, 720f)] float swingDegreesPerSecond = 360f;

        [Tooltip("How long a placed black hole lives, seconds, whether or not the trigger is held (Yash, 2026-12-10: so a tap " +
                 "places a hole that still swings you). One that is swinging you stays until it lets you go.")]
        [SerializeField, Range(0.5f, 15f)] float swingSeconds = 4f;

        [Tooltip("The share of a second push paid when a swing lets you go (the hold's squeeze × Mass, under the caps). 0 " +
                 "(Yash, 2026-11-19: \"I want only one slingshot, the first one\"): the swing's own speed-up is the one slingshot, " +
                 "kept as momentum, and you leave on the dotted line's heading with no second push to overshoot your target.")]
        [SerializeField, Range(0f, 1f)] float swingKickShare = 0f;

        [Tooltip("The autopilot lets a swing throw it once it faces its target within this many degrees (after swingMinDegrees), " +
                 "or at swingMaxDegrees.")]
        [SerializeField, Range(1f, 45f)] float aiSwingFaceDegrees = 8f;

        [Tooltip("Space is reach: a multiplier on swingReach - more Space, the swing starts from further out.")]
        [SerializeField] ElementalFloat orbitReach = ElementalFloat.Multiplier(1f, 1.4f, Element.Space, 0.5f);

        [Tooltip("The hole's gravitational parameter at rest (what prisms feel). Mass scales it (holePull).")]
        [SerializeField, Min(0f)] float poleGM = 20000f;

        [Tooltip("MASS on the Stoat, the heavier hole (Yash, 2026-12-04): a multiplier on poleGM, so more Mass pulls more prisms " +
                 "from further out and swallows more of them (more for Space-5 Accretion). x1 at rest -> x3 at level 10. Read at " +
                 "the press from the REPLICATED level, so every peer lays the same hole. It moves no vessel: a hole you own pulls " +
                 "no vessel, and the swing's turn (omega = v / d) has no GM in it.")]
        [SerializeField] ElementalFloat holePull = ElementalFloat.Multiplier(1f, 3f, Element.Mass, 0.5f);

        [Tooltip("The Charge ripple a collapsing hole throws reads this separation, world units (StoatRippleConfig's reach).")]
        [SerializeField, Min(0f)] float rippleSeparation = 90f;

        [Tooltip("Played when a swing starts. Empty = silent.")]
        [SerializeField] EventReference swingStartEvent;

        [Tooltip("Played when a swing lets you go. Empty = silent.")]
        [SerializeField] EventReference swingFlingEvent;

        [Header("Swimming strokes and the smooth feel (Yash, 2026-12-04)")]
        [Tooltip("What a STROKE does: a hole laid while the other trigger's hole is near you is laid as its mirror and catches " +
                 "you. HandOver: the old hole lets go then and the swing goes on round the new one. BothPull: the two pull " +
                 "together under the pair's rules; letting go of one trigger collapses only its hole. Only a stroke hole does " +
                 "this: two holes laid ahead before either catches still make the pair pass.")]
        [SerializeField] StoatSlingMath.SwimRule swimRule = StoatSlingMath.SwimRule.HandOver;

        [Tooltip("A stroke's hole is the other hole mirrored across your up-forward plane, then turned this many degrees toward " +
                 "where you face now, at the same distance (\"a little bit forward\"). More lean, the stroke is laid further " +
                 "ahead and catches you later.")]
        [SerializeField, Range(0f, 60f)] float swimLeanDegrees = 20f;

        [Tooltip("A stroke's hole is never laid further than this share of its reach (the swing drifts out a little each turn): " +
                 "inside its reach it always catches.")]
        [SerializeField, Range(0.3f, 1f)] float swimMirrorReachShare = 0.9f;

        [Tooltip("SMOOTH (\"gradual slurping ... buttery\"): the hull's turn rate eases toward what the holes ask over this " +
                 "many seconds - into a swing, from hole to hole on a stroke, and back to straight after the throw. 0 = the turn " +
                 "starts and stops in one frame (before 2026-12-04). Longer is softer but lets the hull drift off the circle.")]
        [SerializeField, Range(0f, 1f)] float swingEaseSeconds = 0.2f;

        [Tooltip("How hard a hull the ease has let drift outside the circle is pulled back onto it (StoatSlingMath.HoldCircle): " +
                 "1 + this x the drift / 90 deg. 0 = not at all.")]
        [SerializeField, Range(0f, 6f)] float swingHoldGain = 3f;

        [Header("Aim (Yash, 2026-12-09: the right stick moves the reticle, the right trigger places the hole there)")]
        [Tooltip("The aim plane's depth along the nose, world units: how far ahead a hole is placed (was loneAhead).")]
        [SerializeField, Range(0f, 300f)] float aimAhead = 100f;

        [Tooltip("The reticle at the edge of its range is this far from the nose line, world units: a wide, gentle swing.")]
        [SerializeField, Range(5f, 200f)] float aimSideMax = 60f;

        [Tooltip("The closest to the nose line an AUTOPILOT places a hole, world units (was loneSide): its tightest turn. " +
                 "A person's reticle rests ON the nose line since 2026-12-10 (see aimBendFullTilt).")]
        [SerializeField, Range(5f, 150f)] float aimMinSide = 20f;

        [Tooltip("Space's reach (orbitReach) also scales the three distances above: more Space, the reticle ranges further.")]
        [SerializeField] bool aimScalesWithReach = true;

        [Tooltip("POSITION (Yash, 2026-12-10): the right stick's position is the reticle's place. Seconds the reticle takes " +
                 "to follow the stick while it is pushed, so a twitch does not throw it. 0 = at once.")]
        [SerializeField, Range(0f, 0.5f)] float aimEaseSeconds = 0.08f;

        [Tooltip("Seconds the reticle takes to go back to rest once the right stick is let go.")]
        [SerializeField, Range(0f, 1f)] float aimReturnSeconds = 0.15f;

        [Tooltip("Below this the right stick is at rest: the reticle goes back to its rest place.")]
        [SerializeField, Range(0f, 0.6f)] float aimDeadZone = 0.15f;

        [Tooltip("The right stick's response curve (Yash, 2026-12-10: \"all the time its getting over aimed\"): the tilt " +
                 "past the dead zone is raised to this power, so a small tilt moves the reticle (and bends the path) less " +
                 "and full tilt still reaches aimSideMax. 1 = in proportion; 1.5 = half tilt is 35% of the way out; 2 = 25%.")]
        [SerializeField, Range(1f, 3f)] float aimCurve = 1f;

        [Tooltip("The bend follows the tilt (Yash, 2026-12-10: \"only bend path when the thumbstick is tilted\"). With the " +
                 "right stick at rest the hole is on the nose line and turns you 0 degrees: you fly through it and are thrown " +
                 "straight on. The turn grows in proportion to the tilt and reaches the trigger's whole turn at this share of " +
                 "the stick's range (0.5 = half tilt, 30 u off the nose). 1 = the whole turn only at full tilt.")]
        [SerializeField, Range(0.05f, 1f)] float aimBendFullTilt = 0.5f;

        [Tooltip("The stick alone turns you (Yash, 2026-12-10: \"we should be able to turn 180 degree just by using right " +
                 "thumbstick pushed to extreme left / right\"). The turn reads the trigger's squeeze or this × the tilt, " +
                 "whichever is more, so 1 = full tilt turns swingMaxDegrees (180) on a tap, and a held trigger still asks more " +
                 "at part tilt. 0 = the trigger alone sets the turn (a tap at full tilt turns placedSqueeze, 64.5 degrees). " +
                 "A person's holes only: an autopilot's keep their trained turn.")]
        [SerializeField, Range(0f, 1f)] float tiltTurnShare = 1f;

        [Tooltip("Hull: stick up is the hull's up and stick right its right, around the nose, at any heading. " +
                 "Camera: the camera's right and up, which mirror whenever the camera is not behind the hull.")]
        [SerializeField] StoatSlingMath.AimFrame aimFrame = StoatSlingMath.AimFrame.Hull;

        [Tooltip("The squeeze a hole turns you by once the trigger is let go before it catches (a TAP places it): 0.5 = half " +
                 "way between swingMinDegrees and swingMaxDegrees, or the tilt's own share (tiltTurnShare) if that is more. " +
                 "While the trigger is held the live squeeze sets the turn. " +
                 "The reticle's forecast assumes this too until the trigger is touched.")]
        [SerializeField, Range(0f, 1f)] float placedSqueeze = 0.5f;

        [Tooltip("Touch: the hole is placed when the aim thumb LIFTS (drag to aim, let go to place); how long it was held " +
                 "ramps the squeeze (holdRampSeconds), never under placedSqueeze. Off = placed as the thumb lands.")]
        [SerializeField] bool touchPlacesOnLift = true;

        [Tooltip("SPAWN RATE: the least time between two holes, seconds. CHARGE shortens it (a faster spawn rate): this at rest, " +
                 "Max at Charge level 10. A press inside it lays nothing.")]
        [SerializeField] ElementalFloat swingLayCooldown = ElementalFloat.Multiplier(0.3f, 0.1f, Element.Charge, 0.05f);

        [Header("The PAIR (two holes up on opposite sides of the nose; fly between them for a forward slingshot)")]
        [Tooltip("While two holes pull against each other the hull flies this much faster than the swing's warp, on top of " +
                 "orbitSpeedBonus, × the share of their pull that cancels (0.25 = 25% more through the exact middle).")]
        [SerializeField, Range(0f, 1f)] float pairSpeedBonus = 0.25f;

        [Tooltip("A pass between two holes throws you at the swing's flight clock raised by this share × the pull that " +
                 "cancelled (0.3 = 30% faster than a single swing through the exact middle), never past speedCapShare × it.")]
        [SerializeField, Range(0f, 1f)] float pairFlingShare = 0.3f;

        [Tooltip("STRAIGHTEN (Yash, 2026-12-03: \"passing through them from an approximate middle position should always slingshot " +
                 "straight\"). With both holes up and near, the share of the turn taken away when they pull evenly: 0 = the raw sum " +
                 "of the two pulls, 1 = dead straight. One hole alone always bends in full.")]
        [SerializeField, Range(0f, 1f)] float pairStraighten = 0.9f;

        [Tooltip("How evenly the two holes must pull (the weaker over the stronger) for the full straightening; less fades it " +
                 "smoothly. 0.5 = within about a sixth of the gap either side of the middle.")]
        [SerializeField, Range(0.05f, 1f)] float pairFullBalance = 0.5f;

        [Tooltip("A hole counts toward straightening once the hull is within this × its reach, pulling or not yet: so a hole " +
                 "laid a moment after the other still straightens the approach.")]
        [SerializeField, Range(1f, 4f)] float pairPresenceReach = 2f;

        [Header("The (optional) second push - swingKickShare 0 ships; Mass is its power too")]
        [Tooltip("MASS's second dial on the Stoat (the first is holePull): how hard a fling's second push kicks. ×1 at rest → ×2.5 at level 10, read live on " +
                 "the simulating machine.")]
        [SerializeField] ElementalFloat launchPower = ElementalFloat.Multiplier(1f, 2.5f, Element.Mass, 0.5f);

        [Tooltip("The push at the lightest squeeze, as a fraction of the engine's speed.")]
        [SerializeField, Range(0f, 3f)] float slingBoostMin = 0.25f;

        [Tooltip("The push at the deepest squeeze of the hold, as a fraction of the engine's speed.")]
        [SerializeField, Range(0f, 3f)] float slingBoostMax = 0.9f;

        [Tooltip("Seconds the push takes to fade.")]
        [SerializeField, Range(0.1f, 5f)] float slingBoostSeconds = 1.5f;

        [Tooltip("The hard cap: a push never takes the hull past this × its speed at the fling.")]
        [SerializeField, Range(1f, 3f)] float speedCapShare = 1.6f;

        [Tooltip("The push runs on the warped flight clock: warp × push is never past this × cruise (the engine's speed).")]
        [SerializeField, Range(1f, 6f)] float warpKickCapCruise = 3f;

        [Header("Space 5 - Accretion on the swing")]
        [Tooltip("Each prism the hole steals adds this share to the reach of the ripple it throws.")]
        [SerializeField, Range(0f, 0.2f)] float accretionPerPrism = 0.04f;
        [Tooltip("Accretion's ceiling on the ripple's reach bonus (0.4 = +40%).")]
        [SerializeField, Range(0f, 1f)] float accretionMax = 0.4f;

        [Header("Mass - the hole eats, the stone stays (Yash, 2026-12-10; Docs/Stoat/MASS_PLAN.md)")]
        [Tooltip("Every this many prisms the placed holes swallow, the Stoat gains one whole petal of feedElement, straight " +
                 "into its flower - no crystal. The count carries from hole to hole. 0 = off, and 0 SHIPS (Yash and Caleb, " +
                 "2026-12-19: a hole dropped in a dense patch levelled Mass up for free; Mass comes from Mass crystals, as on " +
                 "every other hull). Granted only on the machine that simulates the hull; levels travel to the other peers " +
                 "from there.")]
        [SerializeField, Range(0, 100)] int prismsPerFeedLevel;
        [Tooltip("The element the feed pays. Mass: a fed hole makes the next hole heavier (holePull).")]
        [SerializeField] Element feedElement = Element.Mass;
        [Tooltip("Off (Yash, 2026-12-10): only rival and neutral prisms feed; a hole in your own trail pays nothing. " +
                 "On: every prism a hole swallows counts.")]
        [SerializeField] bool feedOwnDomain;
        [Tooltip("A placed hole that fed leaves ONE shielded prism of your domain where it was, when its fade ends.")]
        [SerializeField] bool stoneEnabled = true;
        [Tooltip("A hole that fed on fewer prisms than this leaves nothing, so empty swings leave no litter.")]
        [SerializeField, Range(0, 50)] int stoneMinSwallowed = 3;
        [Tooltip("The stone's base size, before the Mass rule below multiplies it. 20 x 0.75 x 5.5 is the Stoat's old " +
                 "two-rail trail slab, which the stone was sized from until the Stoat laid one trail (Caleb, 2026-12-14); " +
                 "kept so the stones did not change size with the trail.")]
        [SerializeField] Vector3 stoneBaseScale = new(20f, 0.75f, 5.5f);
        [Tooltip("The stone's size at Mass 0, x the stone's base size. The scale is uniform on all three axes, so the " +
                 "stone's VOLUME (what the volume books score) goes with its cube: x2 here is x8 the mass.")]
        [SerializeField, Range(0.1f, 10f)] float stoneScaleAtZero = 1f;
        [Tooltip("Added to the stone's size for each Mass petal the Stoat has when the hole dies (linear).")]
        [SerializeField, Range(0f, 2f)] float stoneScalePerPetal = 0.1f;
        [Tooltip("The smallest stone, x the trail prism.")]
        [SerializeField, Range(0.1f, 10f)] float stoneScaleMin = 0.5f;
        [Tooltip("The largest stone, x the stone's base size. 2.5 (Yash, 2026-12-19, after the Brood Rush judge: 1.2, 1/102 of " +
                 "the volume, left the Stoat the weakest builder; 2.5 is 1/11 of the volume the 5.6 before it gave and " +
                 "puts a Mass 10 Stoat near the field's level).")]
        [SerializeField, Range(1f, 20f)] float stoneScaleMax = 2.5f;
        [Tooltip("A SUPER-shielded stone's size, x the size the rule above gives (Yash, 2026-12-12: \"those super shielded " +
                 "prisms are so big, they need to be reduced by 60%\"). The Mass 5 Neutron Star's stone and the omni crystal's " +
                 "super prism; a plain shielded stone is not scaled. Applied after the clamp, so it may go under stoneScaleMin. 1 = the same size.")]
        [SerializeField, Range(0.1f, 2f)] float superStoneScale = 0.45f;
        [Tooltip("Seconds a stone lives. 0 (Yash, 2026-12-10): it lives as a trail prism does.")]
        [SerializeField, Min(0f)] float stoneLifetime;
        [Tooltip("MASS level 5, Neutron Star (Yash, 2026-12-10; Docs/Stoat/MASS_L5_PLAN.md): the stone is laid SUPER-shielded " +
                 "instead of shielded - nothing shoots it down, no hole moves it, no one steals it. Gated on the replicated " +
                 "unlock bit, so every peer lays the same tier. A stone keeps the tier it was laid with.")]
        [SerializeField] bool massUpgradeSuperStone = true;

        [Header("Time 5 - Chain (Yash, 2026-12-04)")]
        [Tooltip("TIME level 5, Chain: a swing that starts while the last throw's speed is still fading (momentumSeconds) gets " +
                 "that speed back, and throws at the larger of its own throw and the kept one - never more than one swing gives. " +
                 "Gated on the replicated unlock bit; the swing and its clock run on the simulating machine.")]
        [SerializeField] bool timeUpgradeChains = true;

        [Header("Pace (the flight clock's warp while the hole is up; StoatPathfinderExecutor writes it)")]
        [Tooltip("While the hole is up the hull's flight clock warps toward this share of StoatDipoleConfig's boost: 1 = the same " +
                 "warp, 0 = none.")]
        [SerializeField, Range(0f, 1.5f)] float catchWarpShare = 1.15f;

        [Tooltip("The warp starts as soon as the hole is laid (at pressWarpShare of it). Off = only once it swings you.")]
        [SerializeField] bool catchWarpFromPress = true;

        [Tooltip("Before the swing starts, a laid hole warps the flight to only this share of the swing's warp.")]
        [SerializeField, Range(0f, 1f)] float pressWarpShare = 0.5f;

        [Tooltip("The STRAIGHT slingshot (Yash, 2026-12-10: \"very slow, no acceleration at all, we need to increase speed " +
                 "by 30 percent\"): flying at a hole placed with the right stick at rest, the hull speeds up to this much more " +
                 "than a laid hole's warp by the time it reaches the hole (0.3 = 30% more), and keeps that as it is thrown " +
                 "straight on, fading over momentumSeconds. Scaled by how straight the hole was aimed, so a hole at full " +
                 "tilt gets none and the bent swings fly as before. 0 = off. 0.72 since 2026-12-12 (Yash: 10% faster again than " +
                 "0.56), about 116 u/s at the hole: faster than a turning swing.")]
        [SerializeField, Range(0f, 1f)] float straightPassBonus = 0f;

        [Tooltip("While the swing turns the hull, it flies this much faster than the swing's warp alone (0.15 = 15% more).")]
        [SerializeField, Range(0f, 1f)] float orbitSpeedBonus = 0.15f;

        [Tooltip("A swing keeps its warp as MOMENTUM, fading to nothing over this many seconds. It never stacks with a held " +
                 "hole's warp: the flight runs at the larger of the two.")]
        [SerializeField, Range(0f, 10f)] float momentumSeconds = 6f;

        [Tooltip("Steering at speed (Yash, 2026-12-03: \"the faster the vessels move, the more controlled its orientation should " +
                 "be\"). The warp runs the stick's turn faster too; the stick keeps clock^-this of its rate. 0 = the warp speeds the " +
                 "turn up as before; 1 = the stick turns you as many degrees a second at any warp as at cruise; above 1, slower still. " +
                 "A person's thumb only: an AI pilot keeps the warped turn.")]
        [SerializeField, Range(0f, 2f)] float steerSteadiness = 1f;

        [Tooltip("The least share of the stick's turn rate steerSteadiness can leave, however fast you fly.")]
        [SerializeField, Range(0.1f, 1f)] float steerFloor = 0.3f;

        [Header("Aim help (Yash, 2026-12-05) - a person's thumb only")]
        [Tooltip("Flick turn: a fast thumb turns up to this many times the stick's plain rate (\"swifting my thumbstick ... " +
                 "should rotate more\"); a slow, steady thumb turns at the plain rate, so a small correction stays small. 1 = off.")]
        [SerializeField, Range(1f, 4f)] float flickTurnMax = 2f;

        [Tooltip("The thumb speed, in stick travel a second (both sticks, full side to centre is 1), that earns all of " +
                 "flickTurnMax. Smoothstep below it.")]
        [SerializeField, Range(0.5f, 20f)] float flickTravelRate = 5f;

        [Tooltip("Seconds the thumb's speed is eased over, so one jittery frame is not a flick.")]
        [SerializeField, Range(0.02f, 1f)] float flickEaseSeconds = 0.15f;

        [Tooltip("While a hole swings you the sticks turn this many times as fast (\"harder to aim ... pitch up and pitch " +
                 "down\"): lift the swing above or below its plane and aim the exit arrow. The trigger still sets how far the hole " +
                 "turns you, up to 180 degrees. 1 = off.")]
        [SerializeField, Range(1f, 4f)] float swingSteerGain = 2f;

        [Header("The left stick corrects a swing (Yash, 2026-12-12)")]
        [Tooltip("A full push of the left stick AGAINST the swing's turn takes this share of the hole's turn away: the hole lets " +
                 "go that much sooner (\"if we are rotating leftwards using a blackhole, and we feel we will rotate too much, we " +
                 "can push our left-thumbstick towards right side\"). The stick's own turn (swingSteerGain) is on top. 0 = off.")]
        [SerializeField, Range(0f, 1f)] float swingCorrectCut = 0f;
        [Tooltip("After the hole lets go the turn dies away over swingEaseSeconds; a full push against it takes this share of " +
                 "that time away, so the hull stops turning sooner (Yash, 2026-12-12: \"I can't stop earlier\"). 0 = off.")]
        [SerializeField, Range(0f, 0.9f)] float swingCorrectTailCut = 0f;
        [Tooltip("The correction's times (swingCorrectEaseSeconds, the cut tail) are for a swing turning at this many degrees a " +
                 "second; a faster swing gets them shorter and a slower one longer, so a counter-push stops the hull within the " +
                 "same ANGLE at any turn speed (Yash, 2026-12-12: \"we need to be able to redirect correctly during any turn " +
                 "speeds\"). Lower = every swing stops in fewer degrees. 0 = off: the times as written.")]
        [SerializeField, Range(0f, 360f)] float swingCorrectReferenceRate = 0f;
        [Tooltip("A full push against the turn also takes this share of the swing's own turn rate away at once, so the stick's " +
                 "pull on the heading grows with the swing's speed. 0 = off.")]
        [SerializeField, Range(0f, 0.9f)] float swingCorrectRateCut = 0f;
        [Tooltip("A full push WITH the swing's turn adds this share to the hole's turn.")]
        [SerializeField, Range(0f, 0.5f)] float swingCorrectAdd = 0f;
        [Tooltip("The correction follows the stick over this many seconds, so a jab of the thumb never ends a swing in one " +
                 "frame. Longer is softer and slower to answer.")]
        [SerializeField, Range(0f, 1f)] float swingCorrectEaseSeconds = 0.18f;
        [Tooltip("The stick's push along the swing's turn under this does not correct it.")]
        [SerializeField, Range(0f, 0.9f)] float swingCorrectDeadZone = 0.1f;
        [Tooltip("The shape of the correction past the dead zone. The stick it reads is already eased (a half push reads 0.29), " +
                 "so under 1 gives a half push a fair share; 1 = as the stick reads; over 1 = only a hard push corrects.")]
        [SerializeField, Range(0.3f, 3f)] float swingCorrectCurve = 1f;

        [Header("Autopilot swing")]
        [Tooltip("An autopilot presses when its target is at least this many degrees off the nose, to the side it wants to " +
                 "turn. 0 disables the AI swing.")]
        [SerializeField, Range(0f, 180f)] float aiSlingMinTurnDegrees = 30f;

        [Tooltip("Seconds between an autopilot's presses — one hole at a time.")]
        [SerializeField, Range(0.5f, 20f)] float aiSlingIntervalSeconds = 3f;

        [Tooltip("An autopilot does not press for a turn at a target closer than this (world units) — a turn that short is the stick's.")]
        [SerializeField, Min(0f)] float aiSlingMinDistance = 120f;

        [Tooltip("An autopilot also presses for the WARP alone, its target at any bearing, while it is at least this far away " +
                 "(0 = it presses only to turn).")]
        [SerializeField, Min(0f)] float aiWarpMinDistance = 0f;

        [Tooltip("Where an autopilot aims: aimMinSide from the nose line for a turn of this many degrees or more, widening to " +
                 "aimSideMax for no turn. 0 = always aimMinSide, the place the trained rows flew.")]
        [SerializeField, Range(0f, 180f)] float aiAimSharpDegrees = 0f;

        [Header("The swing reticle (Yash, 2026-12-03) - drawn for the pilot flying this hull only")]
        [Tooltip("The look of the swing reticle: the faded space-time lattice round each hole, the forecast path, the exit ray " +
                 "and the fan of exits while the stick moves. Empty = no reticle.")]
        [SerializeField] StoatSwingReticleConfigSO reticle;

        [Header("Audio (FMOD) — slots shipped EMPTY, wire in the inspector")]
        [Tooltip("Played once when a squeeze begins (the wind-up). Empty = silent.")]
        [SerializeField] EventReference holdStartEvent;

        public float HoldRampSeconds => Mathf.Clamp(holdRampSeconds, 0.1f, 5f);
        public float AutopilotHold01 => Mathf.Clamp01(autopilotHold01);
        public float AimAhead => Mathf.Clamp(aimAhead, 0f, 300f);
        public float AimSideMax => Mathf.Clamp(Mathf.Max(aimSideMax, aimMinSide), 5f, 200f);
        public float AimMinSide => Mathf.Clamp(aimMinSide, 5f, 150f);
        public float AimEaseSeconds => Mathf.Max(0f, aimEaseSeconds);
        public float AimReturnSeconds => Mathf.Max(0f, aimReturnSeconds);
        public float AimDeadZone => Mathf.Clamp(aimDeadZone, 0f, 0.6f);
        public float AimCurve => Mathf.Clamp(aimCurve, 1f, 3f);
        public float AimBendFullTilt => Mathf.Clamp(aimBendFullTilt, 0.05f, 1f);
        public float TiltTurnShare => Mathf.Clamp01(tiltTurnShare);
        public StoatSlingMath.AimFrame AimFrame => aimFrame;
        public float PlacedSqueeze => Mathf.Clamp01(placedSqueeze);
        public bool TouchPlacesOnLift => touchPlacesOnLift;
        public float AiAimSharpDegrees => Mathf.Clamp(aiAimSharpDegrees, 0f, 180f);
        /// <summary>What the aim's distances are scaled by now: Space's reach (the replicated level, so every peer agrees),
        /// or 1 with <c>aimScalesWithReach</c> off.</summary>
        public float AimReach(IVesselStatus status) => aimScalesWithReach ? Mathf.Max(1f, orbitReach.EvaluateReplicated(status)) : 1f;
        public ElementalFloat SwingLayCooldown => swingLayCooldown;
        /// <summary>The least time between two holes now (Charge's replicated level, so every peer agrees), seconds.</summary>
        public float LayCooldownSeconds(IVesselStatus status) => Mathf.Max(0f, swingLayCooldown.EvaluateReplicated(status));
        public float SwingHorizon => Mathf.Clamp(swingHorizon, 0.2f, 10f);
        public float SwingReach => Mathf.Clamp(swingReach, 10f, 300f);
        public float SwingCatchDegrees => Mathf.Clamp(swingCatchDegrees, 0f, 90f);
        public float SwingMinDegrees => Mathf.Clamp(Mathf.Min(swingMinDegrees, swingMaxDegrees), 0f, 180f);
        public float SwingMaxDegrees => Mathf.Clamp(Mathf.Max(swingMinDegrees, swingMaxDegrees), 0f, 180f);
        public float SwingDegreesPerSecond => Mathf.Clamp(swingDegreesPerSecond, 30f, 720f);
        public float SwingSeconds => Mathf.Clamp(swingSeconds, 0.5f, 15f);
        public float PairSpeedBonus => Mathf.Clamp01(pairSpeedBonus);
        public float PairFlingShare => Mathf.Clamp01(pairFlingShare);
        public float PairStraighten => Mathf.Clamp01(pairStraighten);
        public float PairFullBalance => Mathf.Clamp(pairFullBalance, 0.05f, 1f);
        public float PairPresenceReach => Mathf.Clamp(pairPresenceReach, 1f, 4f);
        public StoatSlingMath.SwimRule SwimRule => swimRule;
        public float SwimLeanDegrees => Mathf.Clamp(swimLeanDegrees, 0f, 60f);
        public float SwimMirrorReachShare => Mathf.Clamp(swimMirrorReachShare, 0.3f, 1f);
        public float SwingEaseSeconds => Mathf.Clamp(swingEaseSeconds, 0f, 1f);
        public float SwingHoldGain => Mathf.Clamp(swingHoldGain, 0f, 6f);
        public float SwingKickShare => Mathf.Clamp01(swingKickShare);
        public float AiSwingFaceDegrees => Mathf.Clamp(aiSwingFaceDegrees, 1f, 45f);
        public ElementalFloat OrbitReach => orbitReach;
        public float PoleGM => Mathf.Max(0f, poleGM);
        public ElementalFloat HolePull => holePull;
        public float RippleSeparation => Mathf.Max(0f, rippleSeparation);
        public EventReference SwingStartEvent => swingStartEvent;
        public EventReference SwingFlingEvent => swingFlingEvent;
        public ElementalFloat LaunchPower => launchPower;
        public float SlingBoostMin => Mathf.Clamp(slingBoostMin, 0f, 3f);
        public float SlingBoostMax => Mathf.Clamp(slingBoostMax, 0f, 3f);
        public float SlingBoostSeconds => Mathf.Clamp(slingBoostSeconds, 0.1f, 5f);
        public float SpeedCapShare => Mathf.Clamp(speedCapShare, 1f, 3f);
        public float WarpKickCapCruise => Mathf.Clamp(warpKickCapCruise, 1f, 6f);
        public float AccretionPerPrism => Mathf.Clamp(accretionPerPrism, 0f, 0.2f);
        public float AccretionMax => Mathf.Clamp01(accretionMax);
        public int PrismsPerFeedLevel => Mathf.Max(0, prismsPerFeedLevel);
        public Element FeedElement => feedElement;
        public bool FeedOwnDomain => feedOwnDomain;
        public bool StoneEnabled => stoneEnabled;
        public int StoneMinSwallowed => Mathf.Max(0, stoneMinSwallowed);
        public float StoneScaleAtZero => stoneScaleAtZero;
        public float StoneScalePerPetal => stoneScalePerPetal;
        public float StoneScaleMin => stoneScaleMin;
        public float StoneScaleMax => stoneScaleMax;
        public Vector3 StoneBaseScale => stoneBaseScale;
        public float SuperStoneScale => Mathf.Clamp(superStoneScale, 0.1f, 2f);
        public float StoneLifetime => Mathf.Max(0f, stoneLifetime);

        /// <summary>The Stoat's Mass petals now, as every peer reads them (the replicated count): the stone's size.</summary>
        public int MassPetals(IVesselStatus status)
        {
            var abilities = status?.ElementalAbilityHandler;
            if (abilities != null) return abilities.ReplicatedLevel(Element.Mass);
            var resources = status?.ResourceSystem;
            return resources ? resources.GetLevel(Element.Mass) : 0;
        }

        /// <summary>The stone's shield, the one place the tier is chosen: shielded, or SUPER-shielded at Mass 5 (Neutron
        /// Star, the replicated unlock bit).</summary>
        public SeedWallActionSO.ShieldMode StoneShield(IVesselStatus status)
        {
            var abilities = status?.ElementalAbilityHandler;
            return StoneShield(massUpgradeSuperStone, abilities && abilities.IsUpgradeActive(Element.Mass));
        }

        /// <summary>The tier rule alone: super only with the switch on AND the Mass upgrade active.</summary>
        public static SeedWallActionSO.ShieldMode StoneShield(bool superStoneOn, bool massUpgradeActive) =>
            superStoneOn && massUpgradeActive ? SeedWallActionSO.ShieldMode.SuperShield : SeedWallActionSO.ShieldMode.Shield;
        public float CatchWarpShare => Mathf.Clamp(catchWarpShare, 0f, 1.5f);
        public bool CatchWarpFromPress => catchWarpFromPress;
        public float PressWarpShare => Mathf.Clamp01(pressWarpShare);
        public float OrbitSpeedBonus => Mathf.Clamp01(orbitSpeedBonus);
        public float StraightPassBonus => Mathf.Clamp01(straightPassBonus);
        public float MomentumSeconds => Mathf.Clamp(momentumSeconds, 0f, 10f);
        public float SteerSteadiness => Mathf.Clamp(steerSteadiness, 0f, 2f);
        public float SteerFloor => Mathf.Clamp(steerFloor, 0.1f, 1f);
        public float FlickTurnMax => Mathf.Clamp(flickTurnMax, 1f, 4f);
        public float FlickTravelRate => Mathf.Clamp(flickTravelRate, 0.5f, 20f);
        public float FlickEaseSeconds => Mathf.Clamp(flickEaseSeconds, 0.02f, 1f);
        public float SwingSteerGain => Mathf.Clamp(swingSteerGain, 1f, 4f);
        public float SwingCorrectCut => Mathf.Clamp01(swingCorrectCut);
        public float SwingCorrectTailCut => Mathf.Clamp(swingCorrectTailCut, 0f, 0.9f);
        public float SwingCorrectReferenceRate => Mathf.Clamp(swingCorrectReferenceRate, 0f, 360f);
        public float SwingCorrectRateCut => Mathf.Clamp(swingCorrectRateCut, 0f, 0.9f);
        public float SwingCorrectAdd => Mathf.Clamp(swingCorrectAdd, 0f, 0.5f);
        public float SwingCorrectEaseSeconds => Mathf.Clamp01(swingCorrectEaseSeconds);
        public float SwingCorrectDeadZone => Mathf.Clamp(swingCorrectDeadZone, 0f, 0.9f);
        public float SwingCorrectCurve => Mathf.Clamp(swingCorrectCurve, 0.3f, 3f);
        public float AiSlingMinTurnDegrees => Mathf.Clamp(aiSlingMinTurnDegrees, 0f, 180f);
        public float AiSlingIntervalSeconds => Mathf.Clamp(aiSlingIntervalSeconds, 0.5f, 20f);
        public float AiSlingMinDistance => Mathf.Max(0f, aiSlingMinDistance);
        public float AiWarpMinDistance => Mathf.Max(0f, aiWarpMinDistance);
        public EventReference HoldStartEvent => holdStartEvent;
        public StoatSwingReticleConfigSO Reticle => reticle;

        /// <summary>The swing's numbers as one value, for <see cref="StoatSlingMath.PredictSwing"/>.</summary>
        public StoatSlingMath.SwingRules SwingRules => new()
        {
            CatchDegrees = SwingCatchDegrees,
            MinDegrees = SwingMinDegrees,
            MaxDegrees = SwingMaxDegrees,
            DegreesPerSecond = SwingDegreesPerSecond,
            Straighten = PairStraighten,
            FullBalance = PairFullBalance,
            PresenceReach = PairPresenceReach,
            EaseSeconds = SwingEaseSeconds,
            HoldGain = SwingHoldGain,
            Rule = SwimRule,
        };

        /// <summary>Whether a swing chains right now (Time 5, the replicated unlock bit).</summary>
        public bool ChainsSwings(IVesselStatus status)
        {
            if (!timeUpgradeChains) return false;
            var abilities = status?.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(Element.Time);
        }

        /// <summary>The swing's warp target for the field's <paramref name="fieldBoost"/>: 1 + (boost − 1) × the share.</summary>
        public float CatchWarpTarget(float fieldBoost) => 1f + (Mathf.Max(1f, fieldBoost) - 1f) * CatchWarpShare;
    }
}
