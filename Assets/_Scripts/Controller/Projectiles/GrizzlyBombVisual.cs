using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The look of a Grizzly TRIGGER BOMB in flight (GRIZZLY_TRIGGER_BOMBS.md) - on the root of
    /// GrizzlyBomb.prefab, driven by <see cref="GrizzlyTriggerBombExecutor"/> (and the Orca's bomb seat).
    ///
    /// <para><b>A bomb reads as a bomb by its SILHOUETTE and its PULSE.</b> The body is a sea
    /// mine: a small dark sphere with a hot fresnel rim, ringed by twelve spikes (a generated
    /// mesh on the <see cref="spikes"/> child) that tumble as it flies. Its casing PINGS outward
    /// like a sonar return - twenty prism-cut plates on the icosahedron's faces, between the
    /// spikes, racing out and shrinking away - and it drags a BRAIDED comet behind it: three
    /// faceted strands wound round its path, unravelling down the wake. It cruises at constant
    /// speed with no fuse - only the trigger detonates it - so every beat is steady for as long
    /// as it flies.</para>
    ///
    /// <para><b>World-look round R3 (2026-12-09).</b> The ping was an additive ring QUAD and the
    /// breath an additive halo QUAD, both turned to the camera, and the comet a TrailRenderer
    /// ribbon on the Astro League ball's shader: the audit's third-worst flat offender (8 signals;
    /// Garrett: "nothing in the environment should ever look flat", LOCKED). Every beat is kept -
    /// the ping, the collapse, the arming flash, the braid - and each is now a lit, faceted volume
    /// in the fleet's facing two-tone (a dark body edge-on, the bomb's colour square-on). The
    /// shell is <c>Tools/Build/look_kit/specs/grizzly_bomb_shell.json</c> (gated by
    /// <c>verify.py</c>; its plate is <see cref="shellPlate"/>), written onto this prefab by
    /// <c>wire_orca_grizzly.py</c>; the comet is <see cref="FacetedWake"/>, the Orca missile's
    /// plume tube braided.</para>
    ///
    /// <para><b>Freezing it ARMS it</b> (the trigger's second pull, or the bomb touching another
    /// vessel): the comet stops, the spikes SNAP out to full length with an overshoot, the casing
    /// flashes and its next beats reverse - the shell COLLAPSES onto the bomb instead of pinging
    /// away from it, faster: "this one is about to go". A ping already out finishes first, so
    /// nothing pops. Every bomb is DANGER-coloured, LT's and RT's turned a little apart on the
    /// hue wheel so the two read as two (<see cref="GrizzlyTriggerBombConfigSO.BombColor"/>).</para>
    ///
    /// <para><b>It lights what it passes through.</b> A bomb flies THROUGH prisms rather than
    /// stopping on them, and a hot body sliding through solid mass with no reaction reads as a
    /// clipping bug. So the bomb publishes a LIT volume (Docs/LIT.md) - a cylinder over the
    /// stretch it covered in the last <see cref="litWakeSeconds"/>, a sphere once it is at rest -
    /// and every prism inside is drawn lit in the firing pilot's DOMAIN colour (LIT rule 3: a
    /// light says WHOSE force is in that mass). Visual only; nothing reads it to decide an
    /// outcome.</para>
    ///
    /// <para><b>Small before, big after</b> is the design owner's ask: the bomb itself is a few
    /// units across (its scale is set per shot by the executor from the squeeze) and the blast
    /// it becomes is tens of times that. Every size here is in BOMB RADII (the root's scale is
    /// the bomb's diameter, so a local unit is two radii), so a small and a big bomb look alike.</para>
    ///
    /// <para><b>The spikes share the core's shader and its vertex push.</b> The core's
    /// <c>Custom/SpreadFresnelShader</c> pushes every vertex one WORLD unit along its normal
    /// (<c>_Spread</c>'s shader default), so the spike mesh carries RADIAL normals (the sphere's
    /// own at each vertex) rather than cone normals: the whole spike then rides the same push the
    /// sphere does and stays seated on it. The shell and the comet draw the same material with
    /// the push set to zero and the colour pair turned round (the fresnel shader's centre slot is
    /// the bright face), so their facets shade the fleet's way.</para>
    ///
    /// <para>All colour rides a <see cref="MaterialPropertyBlock"/> on the one shared material,
    /// never <c>renderer.material</c>. Pooled: <see cref="Arm"/> resets every field, and the
    /// visual goes idle on disable.</para>
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class GrizzlyBombVisual : MonoBehaviour
    {
        [Header("Parts")]
        [SerializeField, Tooltip("The bomb's hot core - the root sphere.")]
        Renderer core;
        [SerializeField, Tooltip("The spike crown's transform. Tumbles in flight; its uniform scale retracts and deploys the spikes (their bases sit inside the core).")]
        Transform spikes;
        [SerializeField, Tooltip("The spike crown's MeshFilter. Its mesh is generated once and shared by every bomb (twelve cones on the icosahedron's axes).")]
        MeshFilter spikesFilter;
        [SerializeField, Tooltip("The spike crown's renderer - the core's fresnel material, tinted with the core's property block.")]
        Renderer spikesRenderer;
        [SerializeField, Tooltip("The casing shell's MeshFilter: twenty plates rebuilt each frame from Shell Plate (one mesh per bomb, no allocation per frame).")]
        MeshFilter shellFilter;
        [SerializeField, Tooltip("The casing shell's renderer - the core's material, push off, colour pair turned round.")]
        Renderer shellRenderer;
        [SerializeField, Tooltip("One casing plate in bomb radii, facing +Z (written by the look kit: Assets/_Models/LookKit/GrizzlyBombShellTriangle.asset).")]
        Mesh shellPlate;
        [SerializeField, Tooltip("The comet's MeshFilter: three braided faceted strands, rebuilt each frame in the bomb's own space.")]
        MeshFilter wakeFilter;
        [SerializeField, Tooltip("The comet's renderer - the core's material, push off, colour pair turned round.")]
        Renderer wakeRenderer;

        [Header("Comet (a braided faceted wake)")]
        [FormerlySerializedAs("trailWidthFactor")]
        [SerializeField, Tooltip("Comet width as a fraction of the bomb's diameter, at the head.")]
        float wakeWidthFactor = 1.4f;
        [FormerlySerializedAs("trailBraidSpread")]
        [SerializeField, Tooltip("How far the comet's three strands unravel from the path at its tail, as a share of its half width: 0 a tight rope.")]
        [Range(0f, 1f)] float wakeBraidSpread = 0.7f;
        [SerializeField, Tooltip("Seconds of path the comet keeps (the ribbon it replaced kept 0.4).")]
        float wakeSeconds = 0.4f;
        [SerializeField, Tooltip("Each strand's radius as a share of the comet's half width.")]
        [Range(0.1f, 1f)] float wakeStrandShare = 0.3f;
        [SerializeField, Tooltip("Distance flown per full turn of the braid, in bomb diameters.")]
        float wakeBraidPitch = 6f;
        [SerializeField, Tooltip("Distance between the comet's rings, in bomb diameters: smaller is smoother and costs more vertices.")]
        float wakeSpacing = 0.5f;

        [Header("Pulse")]
        [FormerlySerializedAs("pulseHzAtLaunch")]
        [SerializeField, Tooltip("Rim breaths per second while the bomb flies.")]
        float pulseHz = 4f;

        [Header("Spikes")]
        [SerializeField, Tooltip("Spike crown scale while flying - the spikes are half-retracted, short horns.")]
        float spikesFlightScale = 0.8f;
        [SerializeField, Tooltip("Spike crown scale once armed - the spikes stand out full length.")]
        float spikesArmedScale = 1.05f;
        [SerializeField, Tooltip("Seconds the spikes take to snap out when the bomb is armed (with an elastic overshoot).")]
        float spikesDeploySeconds = 0.22f;
        [SerializeField, Tooltip("Tumble rate of the spike crown while flying, degrees per second.")]
        float spinDegreesPerSecond = 240f;
        [SerializeField, Tooltip("Tumble rate once armed, degrees per second - it slows to a menacing turn.")]
        float armedSpinDegreesPerSecond = 45f;

        [Header("Casing shell (specs/grizzly_bomb_shell.json; bomb radii)")]
        [FormerlySerializedAs("ringPingHz")]
        [SerializeField, Tooltip("Pings per second while the bomb flies.")]
        float shellPingHz = 1.6f;
        [SerializeField, Tooltip("Shell radius where a ping is born, in bomb radii (just outside the flying spikes' tips).")]
        float shellBornRadius = 1.8f;
        [SerializeField, Tooltip("Shell radius where a ping has shrunk away, in bomb radii.")]
        float shellPingRadius = 5.5f;
        [SerializeField, Tooltip("Share of a ping over which its plates grow in from nothing.")]
        [Range(0.01f, 0.5f)] float shellInShare = 0.15f;
        [FormerlySerializedAs("armedRingHz")]
        [SerializeField, Tooltip("Collapses per second once armed.")]
        float armedShellHz = 3.5f;
        [SerializeField, Tooltip("Shell radius where an armed collapse begins, in bomb radii.")]
        float armedShellFromRadius = 4.5f;
        [SerializeField, Tooltip("Shell radius where an armed collapse closes, in bomb radii (just outside the armed spikes' tips).")]
        float armedShellToRadius = 2.3f;
        [SerializeField, Tooltip("Share of a collapse over which its plates grow in.")]
        [Range(0.01f, 0.5f)] float armedInShare = 0.2f;
        [SerializeField, Tooltip("Share of a collapse after which its plates shrink away (so a closing collapse never pops).")]
        [Range(0.5f, 0.99f)] float armedOutFrom = 0.85f;
        [SerializeField, Tooltip("The plates' square-on face: the bomb colour at full value times this. Moderate on purpose: brightness flattens, contrast reads (LESSONS 9).")]
        float shellFaceIntensity = 1.5f;

        [Header("Armed (frozen)")]
        [SerializeField, Tooltip("Strobe rate of a frozen bomb's rim, breaths per second.")]
        float armedPulseHz = 14f;
        [SerializeField, Tooltip("The flash at the instant of arming: the shell's face brightens by this share and settles over Spikes Deploy Seconds (at most 1: past 2x a face washes the cut out).")]
        [Range(0f, 1f)] float armFlash = 0.8f;

        [Header("Colour")]
        [SerializeField, Tooltip("HDR multiplier on the bomb colour at the peak of a breath - the rim glow.")]
        float rimIntensityPeak = 6f;
        [SerializeField, Tooltip("HDR multiplier on the bomb colour at the trough of a breath.")]
        float rimIntensityTrough = 1.5f;
        [SerializeField, Tooltip("Colour the rim flashes toward at the peak of a breath - the spark.")]
        Color sparkColor = new(1f, 0.92f, 0.7f, 1f);
        [SerializeField, Tooltip("How far each peak leans from the bomb colour toward the spark colour.")]
        [Range(0f, 1f)] float sparkMix = 0.45f;
        [SerializeField, Tooltip("Core darkness: the bomb colour scaled by this. Low keeps the bomb a dark body with a bright rim; also the shell's and comet's edge-on body.")]
        [Range(0f, 1f)] float coreDarkness = 0.12f;

        [Header("Lit prisms (LIT, Docs/LIT.md)")]
        [SerializeField, Tooltip("Radius of the lit volume as a multiple of the bomb's diameter. A prism is lit when its ORIGIN is inside, so this must reach past the bomb's own skin or a bomb grazing a long prism lights nothing.")]
        float litRadiusFactor = 1.5f;
        [SerializeField, Tooltip("Seconds of the bomb's own path kept lit behind it, so a prism it just passed through stays lit a beat instead of blinking off as the bomb leaves it.")]
        float litWakeSeconds = 0.3f;

        static readonly int BrightColorId = Shader.PropertyToID("_BrightColor");
        static readonly int DarkColorId = Shader.PropertyToID("_DarkColor");
        static readonly int SpreadId = Shader.PropertyToID("_Spread");

        /// <summary>The spikes tumble about this (local) axis - off every symmetry axis of the
        /// crown, so the turn never looks like a wheel.</summary>
        static readonly Vector3 SpinAxis = new Vector3(0.35f, 1f, 0.2f).normalized;

        MaterialPropertyBlock _coreProps;
        MaterialPropertyBlock _faceProps;
        Color _bombColor = Color.white;
        Domains _domain = Domains.Blue;
        float _frozenAt;
        float _phase;
        float _shellPhase;
        bool _collapsing;
        bool _frozen;
        bool _live;

        // The lit wake: a short ring buffer of where the bomb has been.
        const int WakeSamples = 16;
        readonly Vector3[] _wakePos = new Vector3[WakeSamples];
        readonly float[] _wakeTime = new float[WakeSamples];
        int _wakeHead;
        int _wakeCount;

        // The shell: the plate's vertices turned onto each of the twenty axes once, composed each frame.
        Mesh _shellMesh;
        Vector3[] _shellAxis;      // per vertex: its plate's axis
        Vector3[] _shellLocal;     // per vertex: its offset from the plate's centre, in bomb radii
        Vector3[] _shellVerts;

        // The comet.
        Mesh _wakeMesh;
        FacetedWake _comet;

        void Awake()
        {
            if (spikesFilter) spikesFilter.sharedMesh = SpikeMesh;
            BuildShell();
            if (wakeFilter)
            {
                _wakeMesh = new Mesh { name = "GrizzlyBombComet", hideFlags = HideFlags.DontSave };
                _wakeMesh.MarkDynamic();
                wakeFilter.sharedMesh = _wakeMesh;
                _comet = new FacetedWake(_wakeMesh, 64, 4, 3) { Profile = FacetedWakeProfile.Comet };
            }
        }

        void OnDestroy()
        {
            if (_shellMesh) Destroy(_shellMesh);
            if (_wakeMesh) Destroy(_wakeMesh);
        }

        /// <summary>
        /// Called right after the bomb leaves the muzzle: tint it with its trigger's danger shade,
        /// remember whose it is (the LIT tint), retract the spikes, clear the comet a pooled shell
        /// carried from its last flight.
        /// </summary>
        public void Arm(Color bombColor, Domains domain)
        {
            _bombColor = bombColor;
            _domain = domain;
            _phase = 0f;
            _shellPhase = 0f;
            _collapsing = false;
            _frozen = false;
            _live = true;
            _wakeHead = 0;
            _wakeCount = 0;

            if (spikes)
            {
                spikes.localScale = Vector3.one * spikesFlightScale;
                spikes.localRotation = Quaternion.identity;
            }

            if (_comet != null)
            {
                float diameter = Mathf.Max(0.05f, transform.lossyScale.x);
                _comet.Seconds = Mathf.Max(0.05f, wakeSeconds);
                _comet.Radius = diameter * wakeWidthFactor * 0.5f;
                _comet.Spacing = Mathf.Max(0.05f, diameter * wakeSpacing);
                _comet.BraidPitch = Mathf.Max(0.1f, diameter * wakeBraidPitch);
                _comet.BraidSpread = wakeBraidSpread;
                _comet.StrandShare = wakeStrandShare;
                _comet.Clear();
            }
            if (wakeRenderer) wakeRenderer.enabled = true;
            if (shellRenderer) shellRenderer.enabled = true;
            Apply(1f, 1f);
            PoseShell(0f, false);
        }

        /// <summary>The bomb stopped - the trigger's second pull, or another vessel's hull - and
        /// ARMS: the comet ends, the spikes snap out, the casing flashes, the shell turns inward
        /// once the ping already out has finished.</summary>
        public void Freeze()
        {
            if (_frozen) return;
            _frozen = true;
            _frozenAt = Time.time;
        }

        void OnDisable()
        {
            // Starts the light's fade (LIT rule 4); the bank collects it on its own regardless.
            if (_live) PrismLit.ClearLight(GetInstanceID());
            _live = false;
            _frozen = false;
            _comet?.Clear();
        }

        void Update()
        {
            if (!_live) return;
            float dt = Time.deltaTime;

            // The arming beat: spikes snap out with an overshoot, the casing flashes and settles.
            float deploy01 = _frozen ? Mathf.Clamp01((Time.time - _frozenAt) / Mathf.Max(0.01f, spikesDeploySeconds)) : 0f;
            float flash = _frozen ? 1f + armFlash * (1f - deploy01) * (1f - deploy01) : 1f;

            if (spikes)
            {
                float spikeScale = _frozen
                    ? Mathf.LerpUnclamped(spikesFlightScale, spikesArmedScale, EaseOutBack(deploy01))
                    : spikesFlightScale;
                spikes.localScale = Vector3.one * spikeScale;
                spikes.Rotate(SpinAxis, (_frozen ? armedSpinDegreesPerSecond : spinDegreesPerSecond) * dt, Space.Self);
            }

            _phase += (_frozen ? armedPulseHz : pulseHz) * dt * 2f * Mathf.PI;
            float breath = 0.5f + 0.5f * Mathf.Sin(_phase);   // 0 trough .. 1 peak
            Apply(breath, flash);

            // A ping already out runs to its end (its plates shrink away) before the collapses start: nothing pops.
            float next = _shellPhase + (_collapsing ? armedShellHz : shellPingHz) * dt;
            if (next >= 1f && _frozen && !_collapsing) { _collapsing = true; next = 0f; }
            _shellPhase = Mathf.Repeat(next, 1f);
            PoseShell(_shellPhase, _collapsing);

            if (_comet != null && wakeFilter)
            {
                var pos = transform.position;
                if (!_frozen) _comet.Extend(pos, Time.time);
                _comet.Build(_frozen ? null : pos, Time.time, wakeFilter.transform.worldToLocalMatrix);
            }

            PublishLit();
        }

        /// <summary>
        /// The shell at beat share <paramref name="u"/>: its radius and its plates' size, both in
        /// bomb radii. The same curves as <c>effect.py shell_state</c>, line for line, so the sheet,
        /// the gate and the game read one beat.
        /// </summary>
        internal void ShellState(float u, bool collapsing, out float radius, out float size)
        {
            u = Mathf.Clamp01(u);
            if (collapsing)
            {
                radius = Mathf.Lerp(armedShellFromRadius, armedShellToRadius, u * u);
                size = SmoothStep(0f, armedInShare, u) * (1f - SmoothStep(armedOutFrom, 1f, u)) * (0.5f + 0.5f * u);
            }
            else
            {
                radius = Mathf.Lerp(shellBornRadius, shellPingRadius, 1f - (1f - u) * (1f - u));
                size = SmoothStep(0f, shellInShare, u) * (1f - u) * (1f - u);
            }
        }

        void PoseShell(float u, bool collapsing)
        {
            if (!_shellMesh) return;
            ShellState(u, collapsing, out float radius, out float size);
            // a local unit is two bomb radii (the root's scale is the diameter)
            float r = radius * 0.5f, k = size * 0.5f;
            for (int i = 0; i < _shellVerts.Length; i++) _shellVerts[i] = _shellAxis[i] * r + _shellLocal[i] * k;
            _shellMesh.vertices = _shellVerts;
        }

        void BuildShell()
        {
            if (!shellFilter || !shellPlate) return;
            var plateVerts = shellPlate.vertices;
            var plateNormals = shellPlate.normals;
            var plateTris = shellPlate.triangles;
            var axes = ShellAxes();
            int nv = plateVerts.Length;
            _shellAxis = new Vector3[axes.Length * nv];
            _shellLocal = new Vector3[axes.Length * nv];
            _shellVerts = new Vector3[axes.Length * nv];
            var normals = new Vector3[axes.Length * nv];
            var tris = new int[axes.Length * plateTris.Length];
            for (int p = 0; p < axes.Length; p++)
            {
                // the plate faces +Z; turn it onto its axis, with a twist that seats a triangle's corners between the spikes
                var turn = Quaternion.LookRotation(axes[p], Mathf.Abs(axes[p].y) < 0.95f ? Vector3.up : Vector3.right);
                for (int v = 0; v < nv; v++)
                {
                    _shellAxis[p * nv + v] = axes[p];
                    _shellLocal[p * nv + v] = turn * plateVerts[v];
                    normals[p * nv + v] = turn * plateNormals[v];
                }
                for (int t = 0; t < plateTris.Length; t++) tris[p * plateTris.Length + t] = plateTris[t] + p * nv;
            }
            _shellMesh = new Mesh { name = "GrizzlyBombShell", hideFlags = HideFlags.DontSave };
            _shellMesh.MarkDynamic();
            _shellMesh.vertices = _shellAxis;
            _shellMesh.normals = normals;
            _shellMesh.triangles = tris;
            // the shell never leaves this sphere (local units): bounds once, not per frame
            float reach = 0.5f * (Mathf.Max(shellPingRadius, armedShellFromRadius) + 1f);
            _shellMesh.bounds = new Bounds(Vector3.zero, Vector3.one * (2f * reach));
            shellFilter.sharedMesh = _shellMesh;
        }

        /// <summary>The icosahedron's twenty face directions (the dodecahedron's vertices): the
        /// casing plates sit there, between the twelve spikes on the vertex axes.</summary>
        internal static Vector3[] ShellAxes()
        {
            const float phi = 1.618034f, inv = 1f / phi;
            var axes = new Vector3[20];
            int i = 0;
            foreach (float x in new[] { -1f, 1f })
            foreach (float y in new[] { -1f, 1f })
            foreach (float z in new[] { -1f, 1f })
                axes[i++] = new Vector3(x, y, z).normalized;
            foreach (float a in new[] { -inv, inv })
            foreach (float b in new[] { -phi, phi })
            {
                axes[i++] = new Vector3(0f, a, b).normalized;
                axes[i++] = new Vector3(a, b, 0f).normalized;
                axes[i++] = new Vector3(b, 0f, a).normalized;
            }
            return axes;
        }

        /// <summary>
        /// Light the prisms the bomb is passing through (Docs/LIT.md). Published from Update
        /// because <c>PrismLit.Flush</c> packs the bank in LateUpdate. The volume is a cylinder
        /// from just ahead of the bomb back over the path it covered in the last
        /// <see cref="litWakeSeconds"/>, and a sphere once that path is shorter than the bomb's
        /// own reach (at rest, or frozen).
        /// </summary>
        void PublishLit()
        {
            var pos = transform.position;
            float now = Time.time;
            _wakePos[_wakeHead] = pos;
            _wakeTime[_wakeHead] = now;
            _wakeHead = (_wakeHead + 1) % WakeSamples;
            if (_wakeCount < WakeSamples) _wakeCount++;

            // The oldest sample still inside the wake window.
            var tail = pos;
            for (int k = 1; k <= _wakeCount; k++)
            {
                int i = (_wakeHead - k + WakeSamples) % WakeSamples;
                if (now - _wakeTime[i] > litWakeSeconds) break;
                tail = _wakePos[i];
            }

            float radius = transform.lossyScale.x * litRadiusFactor;
            if (radius <= 0f) return;

            var back = tail - pos;
            float wake = back.magnitude;
            LitVolume volume;
            if (wake <= radius * 0.25f)
                volume = LitVolume.Sphere(pos, radius);
            else
            {
                var axis = back / wake;
                // Origin one radius AHEAD of the bomb, so the flat cap does not cut the prism the
                // bomb is entering in half; reach covers that radius, the wake and a radius past it.
                volume = LitVolume.Cylinder(pos - axis * radius, axis, wake + 2f * radius, radius, false);
            }
            PrismLit.PublishLight(GetInstanceID(), volume, 1f, _domain);
        }

        static float SmoothStep(float a, float b, float x)
        {
            float t = b > a ? Mathf.Clamp01((x - a) / (b - a)) : (x >= b ? 1f : 0f);
            return t * t * (3f - 2f * t);
        }

        /// <summary>The colour at full HSV value - brightness belongs to the white-hot parts,
        /// never the hue (Docs/PALETTE.md §4.3).</summary>
        static Color FullValue(Color c)
        {
            Color.RGBToHSV(c, out float h, out float sat, out _);
            var full = Color.HSVToRGB(h, sat, 1f);
            full.a = 1f;
            return full;
        }

        static float EaseOutBack(float t)
        {
            const float c1 = 1.70158f, c3 = c1 + 1f;
            float u = t - 1f;
            return 1f + c3 * u * u * u + c1 * u * u;
        }

        // ── The spike crown mesh ─────────────────────────────────────────────

        static Mesh s_spikeMesh;

        /// <summary>Twelve cones on the icosahedron's vertex axes, built once and shared by
        /// every bomb. Object space matches Unity's sphere (radius 0.5): each cone's base ring
        /// sits at <see cref="SpikeBaseRadius"/>, inside the sphere, and its tip at
        /// <see cref="SpikeTipRadius"/>. Normals are RADIAL - see the class doc.</summary>
        internal static Mesh SpikeMesh => s_spikeMesh ? s_spikeMesh : (s_spikeMesh = BuildSpikeMesh());

        internal const float SpikeBaseRadius = 0.42f;
        internal const float SpikeTipRadius = 1f;
        internal const float SpikeBaseHalfWidth = 0.13f;
        internal const int SpikeSides = 6;

        /// <summary>The icosahedron's twelve vertex directions - evenly spread, so the crown has
        /// no seam and no favoured side.</summary>
        internal static Vector3[] SpikeAxes()
        {
            const float phi = 1.618034f;
            var axes = new Vector3[12];
            int i = 0;
            foreach (float a in new[] { -1f, 1f })
            foreach (float b in new[] { -phi, phi })
            {
                axes[i++] = new Vector3(0f, a, b).normalized;
                axes[i++] = new Vector3(a, b, 0f).normalized;
                axes[i++] = new Vector3(b, 0f, a).normalized;
            }
            return axes;
        }

        static Mesh BuildSpikeMesh()
        {
            var axes = SpikeAxes();
            int perSpike = SpikeSides + 1;
            var vertices = new Vector3[axes.Length * perSpike];
            var normals = new Vector3[vertices.Length];
            var triangles = new int[axes.Length * SpikeSides * 3];
            int v = 0, t = 0;
            foreach (var axis in axes)
            {
                var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                var w = Vector3.Cross(axis, u);
                int tip = v;
                vertices[v] = axis * SpikeTipRadius;
                normals[v++] = axis;
                for (int k = 0; k < SpikeSides; k++)
                {
                    float a = k * (2f * Mathf.PI / SpikeSides);
                    var p = axis * SpikeBaseRadius + (u * Mathf.Cos(a) + w * Mathf.Sin(a)) * SpikeBaseHalfWidth;
                    vertices[v] = p;
                    normals[v++] = p.normalized;
                }
                for (int k = 0; k < SpikeSides; k++)
                {
                    triangles[t++] = tip;
                    triangles[t++] = tip + 1 + (k + 1) % SpikeSides;
                    triangles[t++] = tip + 1 + k;
                }
            }
            var mesh = new Mesh { name = "GrizzlyBombSpikes", hideFlags = HideFlags.DontSave };
            mesh.vertices = vertices;
            mesh.normals = normals;
            mesh.triangles = triangles;
            mesh.RecalculateBounds();
            return mesh;
        }

        void Apply(float breath, float flash)
        {
            // the spark as the worn colour set paints it (ColorTrace)
            var rim = Color.Lerp(_bombColor, ColorTrace.Retrace(ColorTrace.World, sparkColor), sparkMix * breath)
                      * Mathf.Lerp(rimIntensityTrough, rimIntensityPeak, breath);
            var dark = _bombColor * coreDarkness;
            rim.a = 1f;
            dark.a = 1f;

            _coreProps ??= new MaterialPropertyBlock();
            if (core)
            {
                core.GetPropertyBlock(_coreProps);
                _coreProps.SetColor(BrightColorId, rim);
                _coreProps.SetColor(DarkColorId, dark);
                core.SetPropertyBlock(_coreProps);
            }
            if (spikesRenderer)
            {
                spikesRenderer.GetPropertyBlock(_coreProps);
                _coreProps.SetColor(BrightColorId, rim);
                _coreProps.SetColor(DarkColorId, dark);
                spikesRenderer.SetPropertyBlock(_coreProps);
            }

            // The shell and the comet: the fleet's facing two-tone through the same fresnel material. Its centre slot
            // (_DarkColor) is what faces the camera, so the bright face goes there; the edge slot is set so an edge-on
            // facet (fresnel 0.5, the shader's widest visible angle) lands exactly on the dark body. That edge value is
            // below zero, so both are written as LINEAR vectors (SetColor would gamma-convert a negative channel).
            var face = (FullValue(_bombColor) * (shellFaceIntensity * flash)).linear;
            var body = dark.linear;
            var faceV = new Vector4(face.r, face.g, face.b, 1f);
            var edgeV = new Vector4(2f * body.r - face.r, 2f * body.g - face.g, 2f * body.b - face.b, 1f);
            _faceProps ??= new MaterialPropertyBlock();
            SetFace(shellRenderer, faceV, edgeV);
            SetFace(wakeRenderer, faceV, edgeV);
        }

        void SetFace(Renderer r, Vector4 face, Vector4 edge)
        {
            if (!r) return;
            r.GetPropertyBlock(_faceProps);
            _faceProps.SetVector(DarkColorId, face);
            _faceProps.SetVector(BrightColorId, edge);
            _faceProps.SetVector(SpreadId, Vector4.zero);
            r.SetPropertyBlock(_faceProps);
        }
    }
}
