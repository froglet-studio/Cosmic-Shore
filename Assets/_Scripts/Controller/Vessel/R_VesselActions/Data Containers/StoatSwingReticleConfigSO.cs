using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The look of the Stoat's SWING RETICLE (Yash, 2026-12-03, design E "Fan in the lattice" of the design round,
    /// https://claude.ai/artifact/RBRCSirr2rnhdoNHWTibLe): a faded space-time lattice round each black hole, pinched toward
    /// it; the path the swing will throw you on (<c>StoatSlingMath.PredictSwing</c>) with an exit ray and an arrowhead; and a
    /// fan of the other exits on offer that fades in while you move a trigger (its squeeze is its hole's turn). Drawn for the pilot flying the hull only
    /// (<c>StoatSwingReticle</c>), as lit, faceted tubes (the LOCKED "nothing in the world looks flat" rule), in the pilot's
    /// domain signal colour from the worn colour set. Every number here is look, none is gameplay.
    /// </summary>
    [CreateAssetMenu(fileName = "StoatSwingReticleConfig", menuName = "ScriptableObjects/Vessel Actions/Stoat Swing Reticle Config")]
    public sealed class StoatSwingReticleConfigSO : ScriptableObject
    {
        [Header("Drawing")]
        [Tooltip("The material the reticle is drawn with (StoatSwingReticle.shader: vertex colour and alpha, lit, faceted). " +
                 "Empty = no reticle.")]
        [SerializeField] Material material;

        [Tooltip("How much of the colour glows on its own, 0..1, on top of the scene's light on the facets.")]
        [SerializeField, Range(0f, 1f)] float glow = 0.5f;

        [Header("When it shows")]
        [Tooltip("The reticle shows once the hull is within this × a hole's reach (the pair's presence distance), fading in " +
                 "over fadeBand of it, and stays while a hole swings you.")]
        [SerializeField, Range(1f, 4f)] float showWithinReach = 2f;

        [Tooltip("The fade band at the edge of showWithinReach, as a share of it (0.3 = from 1.15× to 0.85×).")]
        [SerializeField, Range(0.05f, 1f)] float fadeBand = 0.3f;

        [Tooltip("Seconds a new hole's reticle takes to fade in.")]
        [SerializeField, Range(0f, 2f)] float fadeInSeconds = 0.2f;

        [Tooltip("Seconds the reticle takes to fade out once the swing lets you go or the hole collapses.")]
        [SerializeField, Range(0f, 2f)] float fadeOutSeconds = 0.35f;

        [Header("The forecast")]
        [Tooltip("The forecast's step, seconds: one point of the path each step.")]
        [SerializeField, Range(0.005f, 0.1f)] float forecastStep = 1f / 40f;

        [Tooltip("The longest forecast, seconds of flight.")]
        [SerializeField, Range(0.5f, 8f)] float forecastSeconds = 3.5f;

        [Tooltip("Seconds of straight flight drawn after the swing lets you go (the exit ray is drawn on top of it).")]
        [SerializeField, Range(0f, 3f)] float tailSeconds = 0.25f;

        [Header("The path")]
        [Tooltip("The path's tube radius, world units.")]
        [SerializeField, Range(0.05f, 3f)] float pathRadius = 0.34f;

        [Tooltip("The path's opacity at its brightest (the swing itself; the approach is drawn at approachShare of it).")]
        [SerializeField, Range(0f, 1f)] float pathAlpha = 0.7f;

        [Tooltip("The approach (before the swing starts) is drawn at this share of pathAlpha.")]
        [SerializeField, Range(0f, 1f)] float approachShare = 0.55f;

        [Tooltip("World units in front of the nose where the path starts, so it never runs through the hull.")]
        [SerializeField, Range(0f, 30f)] float noseGap = 6f;

        [Tooltip("The exit ray's length, world units: where the swing throws you, from where it lets go.")]
        [SerializeField, Range(5f, 200f)] float exitLength = 42f;

        [Tooltip("The exit ray's opacity at its start and at its tip.")]
        [SerializeField] Vector2 exitAlpha = new(0.8f, 0.55f);

        [Tooltip("The arrowhead at the exit ray's tip: radius and length, world units.")]
        [SerializeField] Vector2 arrowSize = new(1.5f, 4.6f);

        [Header("The fan of exits (while a trigger moves)")]
        [Tooltip("The squeezes of the trigger you moved that the fan's rays are forecast for (0 = a touch, 1 = all the way in), " +
                 "the other trigger held where it is.")]
        [SerializeField] float[] fanSqueeze = { 0f, 0.25f, 0.5f, 0.75f, 1f };

        [Tooltip("A fan ray's length, world units, and its tube radius.")]
        [SerializeField] Vector2 fanRay = new(46f, 0.24f);

        [Tooltip("A fan ray's opacity at its start and at its tip.")]
        [SerializeField] Vector2 fanAlpha = new(0.5f, 0.08f);

        [Tooltip("The fan is fully up while a trigger moved within the first number of seconds, and gone by the second.")]
        [SerializeField] Vector2 fanHoldSeconds = new(0.5f, 1.1f);

        [Tooltip("A trigger counts as moving when its squeeze changes by more than this in a frame.")]
        [SerializeField, Range(0.001f, 0.2f)] float squeezeMoveThreshold = 0.01f;

        [Header("The space-time lattice round each hole")]
        [Tooltip("Grid lines each way, in each of the two discs (the hull's plane at the press, and the upright one across it).")]
        [SerializeField, Range(3, 15)] int latticeLines = 7;

        [Tooltip("Points along each grid line.")]
        [SerializeField, Range(4, 48)] int latticeSamples = 20;

        [Tooltip("The lattice's half-width, × the hole's reach; the disc fades to nothing at its edge.")]
        [SerializeField, Range(0.5f, 4f)] float latticeExtent = 1.6f;

        [Tooltip("How hard space is pinched toward the hole at its centre, 0..1 (0 = a flat grid).")]
        [SerializeField, Range(0f, 0.9f)] float latticePinch = 0.38f;

        [Tooltip("How far the pinch reaches, × the hole's reach.")]
        [SerializeField, Range(0.1f, 2f)] float latticePinchReach = 0.55f;

        [Tooltip("The lattice's tube radius, world units.")]
        [SerializeField, Range(0.05f, 2f)] float latticeRadius = 0.2f;

        [Tooltip("Opacity of the disc in the hull's plane, and of the upright disc (faded: design E is B's lattice at about 60%).")]
        [SerializeField] Vector2 latticeAlpha = new(0.2f, 0.085f);

        [Tooltip("The grid glows where your path passes nearest the hole: 1st = the share far from it, 2nd = the extra at it, " +
                 "3rd = how far the glow reaches, world units.")]
        [SerializeField] Vector3 latticeGlow = new(0.6f, 1.4f, 30f);

        [Tooltip("THE PAIR'S ONE LATTICE (Yash, 2026-12-05): when both triggers make the pair, the first hole's lattice is not " +
                 "joined by a second one; it eases over this many seconds into ONE lattice pinched by both holes, centred " +
                 "between them. 0 = at once.")]
        [SerializeField, Range(0f, 2f)] float pairMergeSeconds = 0.4f;

        [Header("The aim (Yash, 2026-12-09): the wireframe hole before it is placed")]
        [Tooltip("The unplaced wireframe (the aim's lattice, horizon and path) is drawn at this share of a placed hole's.")]
        [SerializeField, Range(0.05f, 1f)] float aimAlpha = 0.55f;

        [Tooltip("The aim's path when the hole would NOT catch you (out of reach, or behind): this dim, with no exit arrow.")]
        [SerializeField, Range(0f, 1f)] float aimFailAlpha = 0.25f;

        [Tooltip("The aim's wireframe horizon is the hole's horizon times this, so it reads at range.")]
        [SerializeField, Range(1f, 12f)] float aimHorizonScale = 3f;

        public float AimAlpha => Mathf.Clamp(aimAlpha, 0.05f, 1f);
        public float AimFailAlpha => Mathf.Clamp01(aimFailAlpha);
        public float AimHorizonScale => Mathf.Clamp(aimHorizonScale, 1f, 12f);
        public Material Material => material;
        public float Glow => Mathf.Clamp01(glow);
        public float ShowWithinReach => Mathf.Clamp(showWithinReach, 1f, 4f);
        public float FadeBand => Mathf.Clamp(fadeBand, 0.05f, 1f);
        public float FadeInSeconds => Mathf.Max(0f, fadeInSeconds);
        public float FadeOutSeconds => Mathf.Max(0f, fadeOutSeconds);
        public float ForecastStep => Mathf.Clamp(forecastStep, 0.005f, 0.1f);
        public float ForecastSeconds => Mathf.Clamp(forecastSeconds, 0.5f, 8f);
        public float TailSeconds => Mathf.Max(0f, tailSeconds);
        public float PathRadius => Mathf.Max(0.01f, pathRadius);
        public float PathAlpha => Mathf.Clamp01(pathAlpha);
        public float ApproachShare => Mathf.Clamp01(approachShare);
        public float NoseGap => Mathf.Max(0f, noseGap);
        public float ExitLength => Mathf.Max(0f, exitLength);
        public Vector2 ExitAlpha => exitAlpha;
        public Vector2 ArrowSize => arrowSize;
        public float[] FanSqueeze => fanSqueeze;
        public Vector2 FanRay => fanRay;
        public Vector2 FanAlpha => fanAlpha;
        public Vector2 FanHoldSeconds => fanHoldSeconds;
        public float SqueezeMoveThreshold => Mathf.Max(0f, squeezeMoveThreshold);
        public int LatticeLines => Mathf.Clamp(latticeLines, 3, 15);
        public int LatticeSamples => Mathf.Clamp(latticeSamples, 4, 48);
        public float LatticeExtent => Mathf.Clamp(latticeExtent, 0.5f, 4f);
        public float LatticePinch => Mathf.Clamp(latticePinch, 0f, 0.9f);
        public float LatticePinchReach => Mathf.Clamp(latticePinchReach, 0.1f, 2f);
        public float LatticeRadius => Mathf.Max(0.01f, latticeRadius);
        public Vector2 LatticeAlpha => latticeAlpha;
        public Vector3 LatticeGlow => latticeGlow;
        public float PairMergeSeconds => Mathf.Clamp(pairMergeSeconds, 0f, 2f);
    }
}
