using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>How holes and waves are drawn (<see cref="BlackHoleConfigSO.Look"/>). Serialized: values are stable.</summary>
    public enum HoleLook
    {
        /// <summary>Cheap local meshes, no space warping (BlackHoleGlow.shader). The default.</summary>
        Mobile = 0,
        /// <summary>The Vessel Studio's full-screen lens, spaghettification and waves (BlackHoleLens.shader).</summary>
        StudioLens = 1,
        /// <summary>
        /// The studio's lens look at close to the Mobile price (BlackHoleLensLite.shader, Docs/BLACK_HOLE.md §5.5): one quad per
        /// horizon hole bending URP's half-resolution opaque copy, the view bending while the camera passes through a
        /// hole's reach. No depth texture, no prism or hull stretch. Smooth wells and waves keep the Mobile glow.
        /// </summary>
        LensLite = 2,
    }

    /// <summary>
    /// Tuning for BLACK HOLES (<c>BlackHoleRegistry</c>, <c>BlackHoleGravityField</c>,
    /// <c>BlackHoleWarp</c>, <c>PrismGravityWarp.hlsl</c>, Docs/BLACK_HOLE.md).
    ///
    /// A black hole has two numbers: its STRENGTH, which sets the gravitational parameter
    /// (<c>GM</c>, what pulls), and its SIZE, the event-horizon radius (<c>r_s</c>, what swallows
    /// and what the lens draws). A hole spawned with size 0 derives its size from its strength
    /// (<see cref="HorizonRadius(float)"/>), so a strength alone reaches the same physics
    /// as a designer's asset edit; the Stoat's dipole sets size explicitly
    /// (StoatDipoleConfig). The influence radius (how far out mass is
    /// simulated at all) follows from GM and r_s plus the acceleration floor below which a pull is
    /// not worth a body.
    ///
    /// The field moves mass (live gameplay data — the movers contract) and SPAGHETTIFICATION draws
    /// what its tides do to that mass (a §4.7 global uniform, photons only); the two halves are tuned
    /// separately below and the second never changes anything the first simulates.
    ///
    /// Place the asset at <c>Resources/BlackHoleConfig</c>. With no asset the defaults below
    /// apply, so a spawn works with nothing authored.
    /// </summary>
    [CreateAssetMenu(fileName = "BlackHoleConfig", menuName = "ScriptableObjects/Environment/Black Hole Config")]
    public class BlackHoleConfigSO : ScriptableObject
    {
        [Header("Physics (per unit of strength)")]
        [Tooltip("Gravitational parameter GM per unit of strength, in world-units^3 / s^2. A hole of " +
                 "strength S pulls with GM = S x this. At the default, strength 10 gives a circular " +
                 "orbital speed of ~45 u/s at 100 u and an escape speed of ~70 u/s there — a cruising " +
                 "Squirrel (54 u/s) is caught, a boosting Dolphin is not.")]
        [Min(0f)]
        [SerializeField] float gmPerStrength = 20000f;

        [Tooltip("Event-horizon radius per unit of strength, world units (physically r_s is linear in " +
                 "mass). Anything whose centre crosses the horizon is CAPTURED: a prism is consumed " +
                 "into the singularity, a vessel is held at the ceiling pull. The horizon is also the " +
                 "radius of the black sphere drawn at the hole.")]
        [Min(0.01f)]
        [SerializeField] float horizonPerStrength = 2f;

        [Tooltip("Minimum event-horizon radius, world units, so a feeble hole still has a visible " +
                 "sphere and a finite singularity to integrate against.")]
        [Min(0.01f)]
        [SerializeField] float minHorizonRadius = 1.5f;

        [Tooltip("Acceleration floor, u/s^2: the influence radius is where the hole's pull falls to " +
                 "this. Beyond it mass is not simulated (it would barely move and the body budget is " +
                 "better spent nearer the hole). Lower = larger reach, more bodies.")]
        [Min(0.0001f)]
        [SerializeField] float influenceAccelerationFloor = 0.6f;

        [Tooltip("Hard ceiling on the influence radius, world units, whatever the strength says. Bounds " +
                 "the spatial query and the body count for an operator who types strength 10000.")]
        [Min(1f)]
        [SerializeField] float maxInfluenceRadius = 900f;

        [Tooltip("The hole's dimensionless SPIN a* (Kerr): 0 = non-rotating (Schwarzschild), 0.998 = the " +
                 "astrophysical limit. A spinning hole drags the local inertial frame around its spin " +
                 "axis at ω = a*·c·r_s²/(2r³) (Lense-Thirring, c² = 2GM/r_s) — a 1/r³ effect, so mass " +
                 "falling from rest comes in nearly radially and winds up only within a few horizon " +
                 "radii. Lasting orbits need angular momentum the mass brings with it (a moving hole, a " +
                 "moving prism), exactly as around a real hole.")]
        [Range(0f, 0.998f)]
        [SerializeField] float spin = 0.9f;

        [Tooltip("Damping applied to a body's velocity once it is OUTSIDE every hole's influence, 1/s. " +
                 "A body a hole has flung clear decelerates at this rate and is released from the " +
                 "simulation when it is slower than Release Speed — so mass settles rather than " +
                 "coasting across the arena forever.")]
        [Min(0f)]
        [SerializeField] float releaseDamping = 1.5f;

        [Tooltip("Speed, u/s, below which a body outside every influence sphere is released back to " +
                 "static mass.")]
        [Min(0.01f)]
        [SerializeField] float releaseSpeed = 0.75f;

        [Tooltip("Substep ceiling for the integrator. A body near the horizon is stepped up to this " +
                 "many times per frame so the pseudo-Newtonian pole is integrated rather than jumped.")]
        [Range(1, 16)]
        [SerializeField] int maxSubsteps = 8;

        [Header("Budgets")]
        [Tooltip("Hard ceiling on prism bodies under gravity across every live hole, per frame. The " +
                 "nearest prisms to a hole win. This is the whole per-frame cost of the field: one " +
                 "Burst job over this many transforms, one bulk render write, one bulk index write.")]
        [Min(0)]
        [SerializeField] int maxBodies = 6000;

        [Tooltip("How many holes may be live at once, every pilot's together (a spawn past this is refused; a hole that is " +
                 "annihilating has already left the count). A Stoat's pair is two, so a 4-pilot race needs 8; 16 leaves " +
                 "room for the cell's own. At a budget of 4, two AIs holding pairs refused the player's squeeze (2026-10-12). " +
                 "At most BlackHolePhysics.NativeWells.Capacity (16). The prism tide shader draws the 4 holes nearest the " +
                 "camera; the lens the nearest 8.")]
        [Range(2, 16)]
        [SerializeField] int maxBlackHoles = 16;

        [Tooltip("Seconds between admission sweeps (the spatial query that finds new prisms inside " +
                 "an influence sphere). Bodies already admitted integrate every frame regardless.")]
        [Min(0.02f)]
        [SerializeField] float admissionInterval = 0.1f;

        [Header("Vessels")]
        [Tooltip("Master switch for pulling VESSELS. The pull goes through " +
                 "VesselTransformer.ModifyVelocity, so a vessel's own engine still works against it " +
                 "— a vessel faster than the local escape speed gets away, bent; one slower is drawn " +
                 "in. Applied only on the machine that drives the vessel (owner or non-networked).")]
        [SerializeField] bool pullVessels = true;

        [Tooltip("Scales the gravitational acceleration a vessel feels relative to a prism (1 = the " +
                 "same physics). Below 1 makes holes a hazard rather than a trap.")]
        [Min(0f)]
        [SerializeField] float vesselPullScale = 1f;

        [Tooltip("Ceiling on the accumulated gravitational velocity a vessel carries, u/s. " +
                 "VesselTransformer clamps its whole velocity-shift channel at 100 u/s anyway; this " +
                 "keeps the hole's share below that so knockbacks still register on a falling ship.")]
        [Min(0f)]
        [SerializeField] float maxVesselPullSpeed = 90f;

        [Header("Look (Docs/BLACK_HOLE.md §5.4)")]
        [Tooltip("How holes and their waves are DRAWN — physics never reads this. Mobile (the default, Yash 2026-10-29): " +
                 "no space warping at all — no screen-space lens, no prism or hull stretch, no view stretch, no " +
                 "full-screen wash, no depth texture; each hole, wave and ripple is one small forward mesh " +
                 "(BlackHoleGlow.shader, the Meerkat water tube's recipe): a dark core + thin ring for a black hole, a " +
                 "bright soft core for a white hole, faint local rings for the waves. StudioLens: the Vessel Studio's " +
                 "full-screen lens + spaghettification + waves as before (2-4 full-screen passes per frame).")]
        [SerializeField] HoleLook look = HoleLook.Mobile;

        [Tooltip("LensLite look: the near fade, in camera distance ÷ the shadow's (white core's) radius. The shadow, the " +
                 "photon ring and the white core are whole beyond y and gone inside x, so flying through a hole bends the " +
                 "view without blacking the screen out. The bend itself does not fade: it is the space-time warp.")]
        [SerializeField] Vector2 liteNearFade = new(1.2f, 3f);

        [Tooltip("LensLite look: the thin ring's glow at the shadow's edge, x the ring colour. Kept FAINT (0.2 shipped; the " +
                 "Studio lens's is 0.55): no light source is near the hole, so it is black, but with nothing behind it and " +
                 "no prism near it a hole with no ring at all cannot be found. 0 = no ring.")]
        [Range(0f, 2f)]
        [SerializeField] float liteRingGlow = 0.2f;

        [Tooltip("LensLite look: where a stretched prism thins away to nothing, in distance from the hole / the " +
                 "shadow's radius. Whole at y and beyond, gone at x and inside, so no needle sits on the shadow. Drawn " +
                 "only: the prism is still there for the field until the horizon swallows it.")]
        [SerializeField] Vector2 liteTidalFade = new(1.05f, 1.6f);

        [Header("The soliton disk (LensLite): the prisms a black hole swallows are its accretion disk")]
        [Tooltip("LensLite look: the disk's rim, in distance from the hole / the shadow's radius. A prism the hole " +
                 "swallows is drawn coming apart at the rim, its pieces winding round the hole and draining into it, so " +
                 "the swallowed prisms are the disk; with nothing swallowed there is no disk. 0 = no disk: a swallowed " +
                 "prism is drawn sucked straight in, as a creature's meal is. Drawn only: the capture, the Mass feed " +
                 "and every collision are untouched.")]
        [Range(0f, 12f)]
        [SerializeField] float liteDiskRim = 3.5f;

        [Tooltip("LensLite look: how many times a piece goes round the hole between the rim and the disk's inner edge " +
                 "(liteTidalFade.x). It turns faster the deeper it is.")]
        [Range(0.25f, 4f)]
        [SerializeField] float liteDiskTurns = 1.5f;

        [Tooltip("LensLite look: the most a piece is drawn out along its orbit (x); it thins across by the square root, " +
                 "so it keeps its volume. 1 = no spaghettification in the disk.")]
        [Range(1f, 12f)]
        [SerializeField] float liteDiskStretch = 4f;

        [Tooltip("LensLite look: how far the pieces are pressed into the disk plane (the plane across the hole's spin " +
                 "axis). 0 = a shell of pieces winding in, 1 = a flat sheet.")]
        [Range(0f, 1f)]
        [SerializeField] float liteDiskFlatten = 0.9f;

        [Tooltip("LensLite look: the disk's depth where the pieces enter, as a share of the rim: a swallowed prism " +
                 "enters between (1 - this) x the rim and the rim, so the disk is a band and not one thin ring.")]
        [Range(0f, 0.8f)]
        [SerializeField] float liteDiskBand = 0.4f;

        [Tooltip("Mobile look: a faint glow just outside a black hole's shadow, × the ring colour (0 = none).")]
        [Range(0f, 0.5f)]
        [SerializeField] float mobileHaloGlow = 0.06f;

        [Tooltip("Mobile look: how far (u) a wave's ring is drawn from where it was born before it has faded out " +
                 "completely — the waves stay LOCAL; the studio's travel to infinity is not drawn.")]
        [Range(20f, 1000f)]
        [SerializeField] float mobileWaveReach = 220f;

        [Tooltip("Mobile look: a wave crest's brightness (× gwGlow for the gravitational ripple). Keep it under the " +
                 "bloom threshold (0.2) for a clean ripple that does not bloom.")]
        [Range(0f, 1f)]
        [SerializeField] float mobileWaveGlow = 0.12f;

        [Tooltip("Mobile look: how much a gravitational ripple's troughs shade what is behind them (0 = light only).")]
        [Range(0f, 0.5f)]
        [SerializeField] float mobileWaveShade = 0.06f;

        [Header("Spaghettification (photons only — Docs/BLACK_HOLE.md §5; Studio lens look only)")]
        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Master switch for the tidal stretch. Off publishes an empty bank, which makes the " +
                 "shader's first branch return the untouched vertex.")]
        [SerializeField] bool warpEnabled = true;

        [Tooltip("How soft prisms are to tides, seconds. The stretch is the tidal tensor of general " +
                 "relativity for radial free fall, (GM/r³)·diag(2, −1, −1), acting for this long on a " +
                 "body: log-stretch ε = GM·τ²/r³ along the radial and −ε/2 across it — volume is " +
                 "conserved, the stretch is strongest at the horizon and falls as 1/r³, and a SMALLER " +
                 "hole shreds harder at its horizon than a big one (ε(r_s) ∝ 1/M², as in reality). " +
                 "0 = rigid prisms, no stretch.")]
        [Range(0f, 3f)]
        [SerializeField] float tidalResponseSeconds = 0.9f;

        [Tooltip("Ceiling on how many times longer a prism can be drawn than it is, so a prism at the " +
                 "horizon of a tiny hole is a long needle rather than a line to infinity. The stretch " +
                 "eases into it through a soft minimum — the physics to 1.5% up to half the ceiling — " +
                 "and never clips.")]
        [Range(1.5f, 30f)]
        [SerializeField] float maxTidalStretch = 12f;

        [Tooltip("How much of the prisms' tide a VESSEL's drawn hull feels (its spaghettification falling into a " +
                 "black hole and its reverse leaving a white one). Physical tides at a fixed r/r_s grow as 1/r_s², " +
                 "so a hull passing a small hole would be a needle long before it fell in; this keeps a near pass a " +
                 "hint while the horizon still reaches the full stretch. 0 = off.")]
        [Range(0f, 1f)]
        [SerializeField] float vesselTideScale = 0.08f;

        [Tooltip("How far beyond the horizon the stretch is computed, as a multiple of the horizon " +
                 "radius. The tide is drawn exactly across the inner half of that shell and faded " +
                 "smoothly to zero across the outer half, where the 1/r³ tide is already ≤ 1/43 of the " +
                 "horizon's (at 6) — so no prism beyond pays for it and none pops at the edge.")]
        [Min(1.01f)]
        [SerializeField] float warpReachMultiplier = 6f;

        [Tooltip("Seconds the stretch takes to reach full strength after a spawn, and to let go after a " +
                 "despawn. A bare on/off would snap every prism in the shell on one frame.")]
        [Min(0f)]
        [SerializeField] float warpEaseSeconds = 0.5f;

        [Header("Lens (photons only — what the player sees of the hole, Docs/BLACK_HOLE.md §5.1)")]
        [Tooltip("Master switch for the hole's drawn look (either Look). Off draws a plain black / white sphere instead. " +
                 "In the Studio lens look, while a hole is live every game camera's depth texture is switched on, so a " +
                 "vessel in front of the hole is not bent; the Mobile look needs no depth texture.")]
        [SerializeField] bool lensEnabled = true;

        [Tooltip("The black hole's shadow radius, in horizons (the studio's bhShadow). 2.6 is the physical value: light " +
                 "passing closer than b_c = 2.598 r_s falls in.")]
        [Range(1f, 4f)]
        [SerializeField] float shadowSize = 2.6f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] How strongly a black hole bends what is behind it, × the physical Einstein bending (the studio's " +
                 "bhLensStrength). A point straight behind the hole becomes a ring of radius θ_E = √(2 r_s / D).")]
        [Range(0f, 4f)]
        [SerializeField] float lensStrength = 1f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] How far around the hole the bending is drawn, in horizon radii (the studio's bhLensReach). Light " +
                 "passing at b is really bent by ~2/b at any distance, so the bend is faded out over the outer part " +
                 "of this reach (Lens Fade Start) and never ends at an edge.")]
        [Range(5f, 120f)]
        [SerializeField] float lensRadiusMultiplier = 30f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Where the bend starts fading out, as a fraction of the reach (the studio's bhLensFade).")]
        [Range(0.1f, 0.95f)]
        [SerializeField] float lensFadeStart = 0.55f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] A WHITE hole's lens: how strongly it bends what is behind it, × the physical Einstein bending (the " +
                 "studio's whLensStrength). It bends the same way a black hole does — outside its horizon its " +
                 "spacetime is a black hole's.")]
        [Range(0f, 4f)]
        [SerializeField] float whiteLensStrength = 1f;

        [Tooltip("A WHITE hole's glowing core radius, in horizons (the studio's whCoreSize; 2.6 matches the black " +
                 "hole's shadow).")]
        [Range(1f, 4f)]
        [SerializeField] float whiteCoreSize = 2.6f;

        [Tooltip("A WHITE hole's core (Docs/BLACK_HOLE.md §11): how bright the white at its centre is, in HDR " +
                 "units (the project has no tonemapper, so anything above 1 clips to pure white). The glow " +
                 "falls off toward the core's rim — the photon-capture radius, ~2.6 r_s — where the emitted " +
                 "light shows through.")]
        [Range(0f, 16f)]
        [SerializeField] float whiteCoreBrightness = 4f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] How much of the scene shows through a white hole's core under its glow (the studio's whCoreSkyMix): " +
                 "the bent scene × this, plus the white-hot glow. 0 = a pure white core, 1 = the scene at full " +
                 "strength under the glow.")]
        [Range(0f, 2f)]
        [SerializeField] float whiteCoreSkyMix = 0.8f;

        [Tooltip("A BLACK hole's photon ring: a thin warm glow (1, 0.8, 0.55) hugging the shadow's edge, where light " +
                 "skims the photon sphere. The Vessel Studio's look (bhRingGlow 0.55); 0 = no ring.")]
        [Range(0f, 2f)]
        [SerializeField] float photonRingGlow = 0.55f;

        [Tooltip("The photon ring's width as a share of the shadow's radius (the studio's bhRingWidth 0.06).")]
        [Range(0.005f, 0.5f)]
        [SerializeField] float photonRingWidth = 0.06f;

        [Header("Waves in space-time — the Vessel Studio's 'life' rows (Docs/BLACK_HOLE.md §5.2)")]
        [Tooltip("Its light shell starts this far out (u)")]
        [Range(100f, 3000f)]
        [SerializeField] float whInFrom = 700f;

        [Tooltip("White hole's light leaves at (u/s)")]
        [Range(50f, 2000f)]
        [SerializeField] float whOutSpeed = 450f;

        [Tooltip("That light fades over (s)")]
        [Range(0.1f, 6f)]
        [SerializeField] float whOutFade = 1.6f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Light shells bend the sky by (u)")]
        [Range(0f, 30f)]
        [SerializeField] float shellBend = 6f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Gravity wave strength (u)")]
        [Range(0f, 40f)]
        [SerializeField] float gwAmp = 12f;

        [Tooltip("Gravity wave speed (u/s)")]
        [Range(50f, 2000f)]
        [SerializeField] float gwSpeed = 120f;

        [Tooltip("Ripple period (s)")]
        [Range(0.05f, 1.5f)]
        [SerializeField] float gwPeriod = 0.35f;

        [Tooltip("Ringdown fades over (s)")]
        [Range(0.05f, 3f)]
        [SerializeField] float gwRingdown = 1f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Prisms stretch & squeeze in it")]
        [Range(0f, 2f)]
        [SerializeField] float gwPrism = 0.6f;

        [Tooltip("[Studio lens only — unused by the Mobile look, which never bends or stretches anything] Space stretches as it passes you")]
        [Range(0f, 4f)]
        [SerializeField] float gwShake = 1f;

        [Tooltip("Show the wave's crests (visual aid)")]
        [Range(0f, 3f)]
        [SerializeField] float gwGlow = 1f;

        [Header("Pair (a black hole and a white hole born together — Docs/BLACK_HOLE.md §11)")]
        [Tooltip("Each hole's distance from the pair's midpoint at birth, in horizon radii — the black hole " +
                 "to one side, the white hole to the other, on the camera's (the vessel's) own horizontal. " +
                 "Nearer than ~3 the vessel between them sits inside both shadows.")]
        [Range(1.5f, 30f)]
        [SerializeField] float pairHalfGapHorizons = 4f;

        [Tooltip("How fast the two holes CLOSE on each other once let go, u/s (the Stoat's " +
                 "when its trigger is released). They fall together, accelerating to this over " +
                 "pairCloseRampSeconds, and annihilate where their horizons touch.")]
        [Range(0f, 200f)]
        [SerializeField] float pairDriftSpeed = 20f;

        [Tooltip("Fallback seconds after which a let-go pair with nothing closing it (speed 0) annihilates anyway.")]
        [Range(0.5f, 30f)]
        [SerializeField] float pairLifetime = 5f;

        [Tooltip("Seconds a let-go pair takes to reach its closing speed — the two start from rest and fall " +
                 "together, as two attracting masses would.")]
        [Range(0f, 5f)]
        [SerializeField] float pairCloseRampSeconds = 0.6f;

        [Header("Pair style (Docs/BLACK_HOLE.md §13)")]
        [Tooltip("Which wormhole pair every pair spawn lays — the Stoat's sling. " +
                 "OFF: the DRIFT pair (this branch, §11): a black attractor with a shadow and a " +
                 "white-hot repulsor, the physical pull, drifting apart and annihilating over pairLifetime (the " +
                 "Stoat's own sling life on StoatSlingConfig). ON: the CRYSTAL wormhole (charming-cerf, §12): two " +
                 "smooth wells with the graded lens and the felt pull, seamless mouths that carry the pilot through, " +
                 "formed and annihilated along CrystalWormhole.Curve with the Crystal Pair numbers below.")]
        [SerializeField] bool crystalPairs = false;

        [Header("Crystal pair (crystalPairs on — Docs/CRYSTAL_WORMHOLE.md)")]
        [Tooltip("Seconds a crystal pair takes to FORM out of nothing at its midpoint, spiralling apart. The " +
                 "crystal cell ships 6 s; a sling has to be live almost at once.")]
        [Range(0.05f, 10f)]
        [SerializeField] float crystalFormSeconds = 0.6f;

        [Tooltip("Seconds it STANDS at full strength between forming and annihilating.")]
        [Range(0.01f, 30f)]
        [SerializeField] float crystalStandSeconds = 0.05f;

        [Tooltip("Seconds it takes to ANNIHILATE: the poles spiral together, beat against each other and cancel. " +
                 "The crystal cell ships 9 s. Form + stand + annihilate = 4 s matches the drift pair's sling life.")]
        [Range(0.1f, 15f)]
        [SerializeField] float crystalAnnihilateSeconds = 3.35f;

        [Tooltip("Seconds a vessel's standing crystal pair takes to annihilate when its next sling replaces it — " +
                 "short, so a chained sling is not waiting on the last one's spiral.")]
        [Range(0.05f, 5f)]
        [SerializeField] float crystalReplaceSeconds = 0.4f;

        [Tooltip("Graded lens strength A (< 1, so the image never folds): the attractor magnifies what is behind " +
                 "it by up to 1/(1−A), the repulsor shrinks it by 1/(1+A). The lens is one throat wide.")]
        [Range(0f, 0.9f)]
        [SerializeField] float crystalLensStrength = 0.6f;

        [Tooltip("Felt pull on vessels, k: Sign · k · cruise² · R_throat · r / (r² + R_throat²)^1.5, in the hull's " +
                 "own cruise speed (Docs/CRYSTAL_WORMHOLE.md §3). The throat is the size dial a drift pair's horizon " +
                 "is (horizonPerStrength × strength).")]
        [Min(0f)]
        [SerializeField] float crystalFeltStrength = 4f;

        [Tooltip("The felt pull's ceiling, × the hull's cruise speed.")]
        [Min(0f)]
        [SerializeField] float crystalFeltCap = 1.3f;

        [Tooltip("How far the felt pull reaches, in throat radii.")]
        [Min(1f)]
        [SerializeField] float crystalFeltReach = 12f;

        [Tooltip("Turns the poles spiral through on the way in (CrystalWormhole.Curve).")]
        [Range(0f, 10f)]
        [SerializeField] float crystalSpiralTurns = 2.5f;

        [Tooltip("Amplitude beats on the way in, quickening.")]
        [Range(0f, 20f)]
        [SerializeField] float crystalBeatCycles = 7f;

        [Tooltip("How deep each beat swings the poles' amplitudes against each other (anti-phase).")]
        [Range(0f, 1f)]
        [SerializeField] float crystalBeatDepth = 0.5f;

        [Tooltip("The seamless mouth's material (WormholeSeamless.mat). Without it the pair warps space but " +
                 "carries no one.")]
        [SerializeField] Material crystalMouthMaterial;

        [Tooltip("Within this distance a mouth renders its exact view (else a panorama), world units.")]
        [Min(0f)]
        [SerializeField] float crystalMouthExactRange = 2500f;

        [Tooltip("The band over which the exact view fades to the panorama, world units.")]
        [Min(1f)]
        [SerializeField] float crystalMouthExactFadeBand = 600f;

        [Tooltip("Render scale of a mouth's exact view.")]
        [Range(0.1f, 1f)]
        [SerializeField] float crystalMouthExactRenderScale = 0.75f;

        [Tooltip("Face size of a mouth's panorama, pixels.")]
        [Range(32, 1024)]
        [SerializeField] int crystalMouthPanoramaFaceSize = 256;


        public bool LensEnabled => lensEnabled;
        public float ShadowSize => Mathf.Clamp(shadowSize, 1f, 4f);
        public float LensStrength => Mathf.Clamp(lensStrength, 0f, 4f);
        public float LensRadiusMultiplier => Mathf.Clamp(lensRadiusMultiplier, 5f, 120f);
        public float LensFadeStart => Mathf.Clamp(lensFadeStart, 0.1f, 0.95f);
        public float WhiteLensStrength => Mathf.Clamp(whiteLensStrength, 0f, 4f);
        public float WhiteCoreSize => Mathf.Clamp(whiteCoreSize, 1f, 4f);
        public float WhiteCoreBrightness => Mathf.Clamp(whiteCoreBrightness, 0f, 16f);
        public float WhiteCoreSkyMix => Mathf.Clamp(whiteCoreSkyMix, 0f, 2f);
        public float PhotonRingGlow => Mathf.Clamp(photonRingGlow, 0f, 2f);
        public float PhotonRingWidth => Mathf.Clamp(photonRingWidth, 0.005f, 0.5f);
        public float WhInFrom => Mathf.Max(0f, whInFrom);
        public float WhOutSpeed => Mathf.Max(0f, whOutSpeed);
        public float WhOutFade => Mathf.Max(0.05f, whOutFade);
        public float ShellBend => Mathf.Max(0f, shellBend);
        public float GwAmp => Mathf.Max(0f, gwAmp);
        public float GwSpeed => Mathf.Max(1f, gwSpeed);
        public float GwPeriod => Mathf.Max(0.02f, gwPeriod);
        public float GwRingdown => Mathf.Max(0.01f, gwRingdown);
        public float GwPrism => Mathf.Max(0f, gwPrism);
        public float GwShake => Mathf.Max(0f, gwShake);
        public float GwGlow => Mathf.Max(0f, gwGlow);
        public float PairHalfGapHorizons => Mathf.Clamp(pairHalfGapHorizons, 1.5f, 30f);
        public float PairDriftSpeed => Mathf.Clamp(pairDriftSpeed, 0f, 200f);
        public float PairLifetime => Mathf.Clamp(pairLifetime, 0.5f, 30f);
        public float PairCloseRampSeconds => Mathf.Clamp(pairCloseRampSeconds, 0f, 5f);

        /// <summary>The pair style (§13): false = the drift pair, true = the crystal wormhole. Settable, so a
        /// test can flip it.</summary>
        public bool CrystalPairs { get => crystalPairs; set => crystalPairs = value; }
        public float CrystalFormSeconds => Mathf.Clamp(crystalFormSeconds, 0.05f, 10f);
        public float CrystalStandSeconds => Mathf.Clamp(crystalStandSeconds, 0.01f, 30f);
        public float CrystalAnnihilateSeconds => Mathf.Clamp(crystalAnnihilateSeconds, 0.1f, 15f);
        public float CrystalReplaceSeconds => Mathf.Clamp(crystalReplaceSeconds, 0.05f, 5f);
        public float CrystalLensStrength => Mathf.Clamp(crystalLensStrength, 0f, 0.9f);
        public float CrystalFeltStrength => Mathf.Max(0f, crystalFeltStrength);
        public float CrystalFeltCap => Mathf.Max(0f, crystalFeltCap);
        public float CrystalFeltReach => Mathf.Max(1f, crystalFeltReach);
        public float CrystalSpiralTurns => Mathf.Clamp(crystalSpiralTurns, 0f, 10f);
        public float CrystalBeatCycles => Mathf.Clamp(crystalBeatCycles, 0f, 20f);
        public float CrystalBeatDepth => Mathf.Clamp01(crystalBeatDepth);
        public Material CrystalMouthMaterial => crystalMouthMaterial;
        public float CrystalMouthExactRange => Mathf.Max(0f, crystalMouthExactRange);
        public float CrystalMouthExactFadeBand => Mathf.Max(1f, crystalMouthExactFadeBand);
        public float CrystalMouthExactRenderScale => Mathf.Clamp(crystalMouthExactRenderScale, 0.1f, 1f);
        public int CrystalMouthPanoramaFaceSize => Mathf.Clamp(crystalMouthPanoramaFaceSize, 32, 1024);

        public float GmPerStrength => Mathf.Max(0f, gmPerStrength);
        public float HorizonPerStrength => Mathf.Max(0.01f, horizonPerStrength);
        public float MinHorizonRadius => Mathf.Max(0.01f, minHorizonRadius);
        public float InfluenceAccelerationFloor => Mathf.Max(0.0001f, influenceAccelerationFloor);
        public float MaxInfluenceRadius => Mathf.Max(1f, maxInfluenceRadius);
        public float Spin => Mathf.Clamp(spin, 0f, 0.998f);
        public float ReleaseDamping => Mathf.Max(0f, releaseDamping);
        public float ReleaseSpeed => Mathf.Max(0.01f, releaseSpeed);
        public int MaxSubsteps => Mathf.Clamp(maxSubsteps, 1, 16);
        public int MaxBodies => Mathf.Max(0, maxBodies);
        /// <summary>The budget's ceiling: <c>BlackHolePhysics.NativeWells.Capacity</c> (BlackHoleTests holds them equal).</summary>
        public const int HoleBudgetCeiling = 16;
        public int MaxBlackHoles => Mathf.Clamp(maxBlackHoles, 2, HoleBudgetCeiling);
        public float AdmissionInterval => Mathf.Max(0.02f, admissionInterval);
        public bool PullVessels => pullVessels;
        public float VesselPullScale => Mathf.Max(0f, vesselPullScale);
        public float MaxVesselPullSpeed => Mathf.Max(0f, maxVesselPullSpeed);
        public bool WarpEnabled => warpEnabled;
        public HoleLook Look => look;
        /// <summary>True only in the Studio lens look: the full-screen lens, the prism / hull stretch, the view stretch and the wash.</summary>
        public bool SpaceWarp => look == HoleLook.StudioLens;
        /// <summary>True when prisms are drawn stretched by a hole's tide: the Studio lens and the LensLite look. The hull
        /// stretch, the view stretch and the waves stay with <see cref="SpaceWarp"/>.</summary>
        public bool PrismTides => look != HoleLook.Mobile;
        /// <summary>The LensLite ring's glow: faint, so a hole in empty space can be found (0 = none).</summary>
        public float LiteRingGlow => Mathf.Clamp(liteRingGlow, 0f, 2f);
        /// <summary>Where a stretched prism thins away, in horizons: x gone, y whole (y always above x). Zero outside the
        /// LensLite look: nothing thins.</summary>
        public Vector2 TidalFadeHorizons
        {
            get
            {
                if (look != HoleLook.LensLite) return Vector2.zero;
                float gone = Mathf.Clamp(liteTidalFade.x, 0f, 20f) * ShadowSize;
                if (gone <= 0f) return Vector2.zero;
                return new Vector2(gone, Mathf.Max(gone * 1.02f, liteTidalFade.y * ShadowSize));
            }
        }
        /// <summary>The soliton disk's inner edge in horizons: where a stretched prism is gone
        /// (<see cref="TidalFadeHorizons"/>.x), or just outside the shadow when nothing thins.</summary>
        public float DiskInnerHorizons => Mathf.Max(TidalFadeHorizons.x, 1.05f * ShadowSize);
        /// <summary>The soliton disk's rim in horizons, always outside its inner edge; 0 = no disk. LensLite only.</summary>
        public float DiskRimHorizons
        {
            get
            {
                if (look != HoleLook.LensLite || liteDiskRim <= 0f) return 0f;
                float rim = Mathf.Clamp(liteDiskRim, 0f, 12f) * ShadowSize;
                return rim > DiskInnerHorizons * 1.1f ? rim : 0f;
            }
        }
        /// <summary>The soliton disk's shader row (<c>_PrismAccretionShape</c>): x turns, y the most a piece is drawn
        /// out, z the flatten, w the band.</summary>
        public Vector4 DiskShape => new(
            Mathf.Clamp(liteDiskTurns, 0.25f, 4f), Mathf.Clamp(liteDiskStretch, 1f, 12f),
            Mathf.Clamp01(liteDiskFlatten), Mathf.Clamp(liteDiskBand, 0f, 0.8f));
        /// <summary>The LensLite near fade (camera distance ÷ shadow radius): x gone, y whole; y always above x.</summary>
        public Vector2 LiteNearFade => new(Mathf.Clamp(liteNearFade.x, 0f, 20f), Mathf.Max(Mathf.Clamp(liteNearFade.x, 0f, 20f) + 0.05f, liteNearFade.y));
        public float MobileHaloGlow => Mathf.Clamp(mobileHaloGlow, 0f, 0.5f);
        public float MobileWaveReach => Mathf.Max(20f, mobileWaveReach);
        public float MobileWaveGlow => Mathf.Clamp01(mobileWaveGlow);
        public float MobileWaveShade => Mathf.Clamp(mobileWaveShade, 0f, 0.5f);
        public float TidalResponseSeconds => Mathf.Clamp(tidalResponseSeconds, 0f, 3f);
        public float MaxTidalStretch => Mathf.Clamp(maxTidalStretch, 1.5f, 30f);
        public float VesselTideScale => Mathf.Clamp01(vesselTideScale);
        public float WarpReachMultiplier => Mathf.Max(1.01f, warpReachMultiplier);
        public float WarpEaseSeconds => Mathf.Max(0f, warpEaseSeconds);

        /// <summary>Gravitational parameter of a hole of the given strength.</summary>
        public float GM(float strength) => Mathf.Max(0f, strength) * GmPerStrength;

        /// <summary>Event-horizon radius of a hole of the given strength (its size derived from it).</summary>
        public float HorizonRadius(float strength) =>
            Mathf.Max(MinHorizonRadius, Mathf.Max(0f, strength) * HorizonPerStrength);

        /// <summary>
        /// Event-horizon radius of a hole with an explicit <paramref name="size"/> (world units);
        /// a size of 0 or less means "derived from strength".
        /// </summary>
        public float HorizonRadius(float strength, float size) =>
            size > 0f ? Mathf.Max(MinHorizonRadius, size) : HorizonRadius(strength);

        /// <summary>
        /// Radius at which the pull falls to <see cref="InfluenceAccelerationFloor"/>, capped at
        /// <see cref="MaxInfluenceRadius"/> and never inside the horizon.
        /// </summary>
        public float InfluenceRadius(float strength) => InfluenceRadius(strength, HorizonRadius(strength));

        /// <summary>
        /// <see cref="InfluenceRadius(float)"/> for a hole whose horizon is
        /// <paramref name="horizonRadius"/> (its size may not be the one its strength implies).
        /// Never inside 1.5 horizons, even when that exceeds the cap — a hole always pulls the shell
        /// around its own horizon.
        /// </summary>
        public float InfluenceRadius(float strength, float horizonRadius)
        {
            float rs = Mathf.Max(MinHorizonRadius, horizonRadius);
            float gm = GM(strength);
            // Paczynski-Wiita: a = GM / (d - rs)^2  =>  d = rs + sqrt(GM / a_floor).
            float d = rs + Mathf.Sqrt(gm / InfluenceAccelerationFloor);
            return Mathf.Max(rs * 1.5f, Mathf.Min(d, MaxInfluenceRadius));
        }

        /// <summary>World units the warp reaches beyond a hole's horizon.</summary>
        public float WarpReach(float strength) => WarpReachForHorizon(HorizonRadius(strength));

        /// <summary>World units the warp reaches beyond a horizon of <paramref name="horizonRadius"/>.</summary>
        public float WarpReachForHorizon(float horizonRadius) =>
            Mathf.Max(MinHorizonRadius, horizonRadius) * (WarpReachMultiplier - 1f);

        /// <summary>
        /// The tidal log-stretch ε at distance <paramref name="d"/> from a hole of gravitational
        /// parameter <paramref name="gm"/>: <c>GM·τ²/d³</c> (radial ×e^ε, transverse ×e^(−ε/2)), before
        /// the shader's fade and ceiling — what the warp publishes as <c>GM·τ²</c> per hole.
        /// </summary>
        public float TidalLogStretch(float gm, float d) =>
            Mathf.Max(0f, gm) * TidalResponseSeconds * TidalResponseSeconds / Mathf.Max(d * d * d, 1e-6f);

        /// <summary>
        /// The shape the shader and the integrator can actually run: a positive horizon, a reach
        /// beyond it, a stretch ceiling above 1. An insane asset degrades to "off" rather than to
        /// a divide by zero.
        /// </summary>
        public bool IsSane =>
            HorizonPerStrength > 0f && MinHorizonRadius > 0f &&
            WarpReachMultiplier > 1f && MaxTidalStretch > 1f && TidalResponseSeconds >= 0f &&
            InfluenceAccelerationFloor > 0f;
    }
}
