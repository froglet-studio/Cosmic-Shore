using CosmicShore.ScriptableObjects;
using Unity.Profiling;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's SWING RETICLE (Yash, 2026-12-03: "show the player in the least minimal way possible the trajectory of his
    /// path ... a very faded wireframe space-time curvature reticle"; design E, "Fan in the lattice", picked on the design page
    /// https://claude.ai/artifact/RBRCSirr2rnhdoNHWTibLe). Since 2026-12-09 it is also the AIM (Yash: "a NEW wireframe
    /// black-hole reticle ... the bent space-time and an arrow along the curved path"): before a hole is placed, the same
    /// picture is drawn fainter at the point the right stick aims (a <see cref="Hole.Ghost"/>), with a wireframe horizon,
    /// and the path shows the swing a press would give; a hole that would not catch shows a dim path with no arrow.
    /// While a swing hole is up and the hull is near it:
    /// <list type="bullet">
    /// <item>a faded space-time LATTICE round each hole, two grid discs (the hull's plane at the press and the upright one
    /// across it) pinched toward the hole, brightest where the path passes nearest;</item>
    /// <item>the PATH the swing will throw you on, flown forward every frame by <see cref="StoatSlingMath.PredictSwing"/> from
    /// the executor's own state with both triggers where they are (each trigger's squeeze is its hole's turn, Yash 2026-12-03),
    /// and an EXIT ray with an arrowhead where it lets you go;</item>
    /// <item>while a trigger moves, a FAN of the other exits that trigger offers (a touch ... all the way in), fading once it is
    /// still.</item>
    /// </list>
    /// <para><b>Only the pilot flying the hull sees it</b> (Yash, 2026-12-03: "this reticle will be visible only to the
    /// controlling player, not to others"): <see cref="StoatSlingExecutor"/> ticks it with <c>show</c> = its local human pilot,
    /// so an AI seat, a remote peer or a spectator builds nothing, and nothing of it is replicated.</para>
    /// <para>Built on the CPU into ONE world-space mesh (reused buffers, no allocation per frame) as lit three-sided tubes and
    /// arrowheads, in the pilot's domain signal colour, and drawn by <see cref="StoatSwingReticlePass"/> after the black-hole
    /// lens. Every look number is <see cref="StoatSwingReticleConfigSO"/>'s.</para>
    /// </summary>
    public sealed class StoatSwingReticle : System.IDisposable
    {
        /// <summary>One trigger's hole as the executor holds it this frame.</summary>
        public struct Hole
        {
            public bool Up;
            public Vector3 Position;
            /// <summary>The hull's rotation when the hole was laid: the lattice's frame.</summary>
            public Quaternion Laid;
            /// <summary>One of the pair (two holes on opposite sides of the nose): the two share one lattice.</summary>
            public bool Pair;
            /// <summary>Not placed yet: the wireframe of the hole a press would place now, at the aim. Drawn fainter, with a
            /// wireframe horizon of <see cref="Horizon"/>; it is in the forecast only while no placed hole is up.</summary>
            public bool Ghost;
            /// <summary>The hole's horizon, world units (a ghost's wireframe sphere, × the look's AimHorizonScale).</summary>
            public float Horizon;
            public StoatSlingMath.SwingPull Pull;
        }

        /// <summary>The hull and the two triggers this frame.</summary>
        public struct Pilot
        {
            public bool Show;
            public Vector3 Position, Forward, Up;
            /// <summary>The hull's eased turn rate now, axis × degrees a second (the forecast eases on from it).</summary>
            public Vector3 TurnRate;
            /// <summary>The stick's own turn now in the hull's frame, degrees a second (x pitch, y yaw, z roll): the forecast
            /// flies the sticks as they are held, so the exit arrow follows them (Yash, 2026-12-05).</summary>
            public Vector3 SteerRate;
            public float Speed;
            /// <summary>Hole A's and hole B's squeeze now, 0..1 (the live sample, not the hold's peak).</summary>
            public float SqueezeA, SqueezeB;
            /// <summary>One trigger sets both squeezes (the Stoat since 2026-12-09): the fan of exits moves both together.</summary>
            public bool OneTrigger;
            public Color Colour;
        }

        const int MaxVertices = 60000;
        const int MaxTriangles = MaxVertices / 2;
        static readonly int GlowId = Shader.PropertyToID("_Glow");
        static readonly ProfilerMarker s_tick = new("StoatSwingReticle.Tick");
        static readonly ProfilerMarker s_upload = new("StoatSwingReticle.Upload");

        // A tube's three sides sit at fixed angles round its axis: their cosines and sines, worked out once by the same
        // expressions Tube used to evaluate per side per tube (so every vertex is the same float it was).
        static readonly float[] s_cos0 = new float[3], s_sin0 = new float[3], s_cos1 = new float[3], s_sin1 = new float[3],
            s_cosMid = new float[3], s_sinMid = new float[3];

        static StoatSwingReticle()
        {
            for (int k = 0; k < 3; k++)
            {
                float q0 = k * (2f * Mathf.PI / 3f), q1 = (k + 1) * (2f * Mathf.PI / 3f), mid = 0.5f * (q0 + q1);
                s_cos0[k] = Mathf.Cos(q0);
                s_sin0[k] = Mathf.Sin(q0);
                s_cos1[k] = Mathf.Cos(q1);
                s_sin1[k] = Mathf.Sin(q1);
                s_cosMid[k] = Mathf.Cos(mid);
                s_sinMid[k] = Mathf.Sin(mid);
            }
        }

        readonly StoatSwingReticleConfigSO _look;
        readonly Mesh _mesh;
        readonly MaterialPropertyBlock _block = new();
        readonly Vector3[] _v = new Vector3[MaxVertices];
        readonly Vector3[] _n = new Vector3[MaxVertices];
        readonly Color32[] _c = new Color32[MaxVertices];
        readonly int[] _t = new int[MaxTriangles * 3];
        readonly Vector3[] _path;
        readonly Vector3[] _fanPath;
        readonly Hole[] _holes = new Hole[2];
        readonly float[] _upSince = new float[2];
        readonly LatticeCache[] _lattice = { new(), new() };
        StoatSlingMath.SwingForecast _forecast;
        int _vc, _tc;
        float _alpha;
        // Each hole's own share of the picture (its distance fade; a ghost's AimAlpha), and the path's.
        readonly float[] _holeAlpha = new float[2];
        float _pathAlpha;
        bool _pathExits = true;
        float _fadeFrom;
        float _fadeAt = float.NegativeInfinity;
        float _lastSqueezeMove = float.NegativeInfinity;
        float _lastSqueezeA, _lastSqueezeB;
        int _fanSide;
        Color _colour = Color.white;
        bool _hasForecast;
        // The pair's one lattice (Yash, 2026-12-05): the first hole's lattice as it was, easing into one pinched by both.
        bool _merging;
        int _mergeFirst;
        float _mergeAt;
        Vector3 _mergeFromPos;
        Quaternion _mergeFromRot = Quaternion.identity;

        public StoatSwingReticle(StoatSwingReticleConfigSO look)
        {
            _look = look;
            _mesh = new Mesh { name = "StoatSwingReticle (runtime)" };
            _mesh.MarkDynamic();
            int points = Mathf.CeilToInt((look.ForecastSeconds + look.TailSeconds) / look.ForecastStep) + 4;
            _path = new Vector3[points];
            _fanPath = new Vector3[points];
        }

        public Mesh Mesh => _mesh;
        public Material Material => _look ? _look.Material : null;
        public MaterialPropertyBlock Block => _block;

        /// <summary>One frame: forecast, build, show (or fade, or hide). <paramref name="a"/> / <paramref name="b"/> are LT's and
        /// RT's holes.</summary>
        public void Tick(in Pilot pilot, in Hole a, in Hole b, in StoatSlingMath.SwingRules rules, float now, float dt)
        {
            using var _ = s_tick.Auto();
            if (!pilot.Show || !_look || !_look.Material)
            {
                Hide();
                return;
            }
            float movedA = Mathf.Abs(pilot.SqueezeA - _lastSqueezeA), movedB = Mathf.Abs(pilot.SqueezeB - _lastSqueezeB);
            if (Mathf.Max(movedA, movedB) > _look.SqueezeMoveThreshold)
            {
                _lastSqueezeMove = now;
                _fanSide = movedA >= movedB ? 0 : 1;
            }
            _lastSqueezeA = pilot.SqueezeA;
            _lastSqueezeB = pilot.SqueezeB;
            for (int i = 0; i < 2; i++)
            {
                var hole = i == 0 ? a : b;
                if (hole.Up && !_holes[i].Up) _upSince[i] = now;
            }
            StartMerge(a, b, now);

            if (a.Up || b.Up)
            {
                _holes[0] = a;
                _holes[1] = b;
                // A ghost (the aim) is flown through only while no placed hole is up: with one up, the path is that hole's.
                bool placed = (a.Up && !a.Ghost) || (b.Up && !b.Ghost);
                if (placed)
                {
                    if (a.Ghost) _holes[0].Pull.Up = false;
                    if (b.Ghost) _holes[1].Pull.Up = false;
                }
                if (pilot.OneTrigger) _fanSide = _holes[0].Up && _holes[0].Pull.Up ? 0 : 1;
                _colour = pilot.Colour;
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, pilot.TurnRate, pilot.SteerRate, a.Position,
                    _holes[0].Pull, b.Position, _holes[1].Pull,
                    pilot.SqueezeA, pilot.SqueezeB, pilot.Speed, rules, _look.ForecastStep, _look.ForecastSeconds, _look.TailSeconds,
                    _path, out _forecast);
                _hasForecast = true;
                _alpha = Visibility(pilot.Position, now);
                // The path: a placed hole's at its own visibility; the aim's fainter, and dim with no arrow when the hole
                // would not catch.
                float placedAlpha = Mathf.Max(a.Up && !a.Ghost ? _holeAlpha[0] : 0f, b.Up && !b.Ghost ? _holeAlpha[1] : 0f);
                _pathExits = placed || _forecast.CatchIndex >= 0;
                _pathAlpha = placed ? placedAlpha : _pathExits ? _look.AimAlpha : _look.AimFailAlpha;
                _fadeFrom = _alpha;
                _fadeAt = now;
            }
            else
            {
                // The swing let go or the holes collapsed: the last picture fades out where it was.
                _holes[0].Up = _holes[1].Up = false;
                float fade = _look.FadeOutSeconds > 0f ? 1f - (now - _fadeAt) / _look.FadeOutSeconds : 0f;
                _alpha = _fadeFrom * Mathf.Clamp01(fade);
                _pathAlpha = _alpha;
                _pathExits = true;
            }

            if (!_hasForecast || _alpha <= 0.004f)
            {
                Hide();
                return;
            }
            Build(pilot, rules, now, a.Up || b.Up);
            if (_vc == 0)
            {
                Hide();
                return;
            }
            _block.SetFloat(GlowId, _look.Glow);
            StoatSwingReticlePass.Show(this);
        }

        /// <summary>Nothing drawn this frame.</summary>
        public void Hide() => StoatSwingReticlePass.Hide(this);

        public void Dispose()
        {
            Hide();
            if (!_mesh) return;
            if (Application.isPlaying) Object.Destroy(_mesh);
            else Object.DestroyImmediate(_mesh);
        }

        // How much of the reticle shows: near an up hole (within ShowWithinReach × its reach, faded over FadeBand), always while a
        // hole swings you, faded in over FadeInSeconds from the press.
        float Visibility(Vector3 hull, float now)
        {
            float best = 0f;
            for (int i = 0; i < 2; i++)
            {
                var h = _holes[i];
                _holeAlpha[i] = 0f;
                if (!h.Up) continue;
                if (h.Ghost)
                {
                    // The aim is always shown, fainter than a placed hole.
                    _holeAlpha[i] = _look.AimAlpha;
                    best = Mathf.Max(best, _holeAlpha[i]);
                    continue;
                }
                float near;
                if (h.Pull.Pulling) near = 1f;
                else
                {
                    float edge = _look.ShowWithinReach * Mathf.Max(1f, h.Pull.Reach), band = 0.5f * _look.FadeBand;
                    near = Smooth01(edge * (1f + band), edge * (1f - band), Vector3.Distance(hull, h.Position));
                }
                float born = _look.FadeInSeconds > 0f ? Mathf.Clamp01((now - _upSince[i]) / _look.FadeInSeconds) : 1f;
                _holeAlpha[i] = near * born;
                best = Mathf.Max(best, near * born);
            }
            return best;
        }

        // ------------------------------------------------------------------ the mesh

        void Build(in Pilot pilot, in StoatSlingMath.SwingRules rules, float now, bool live)
        {
            _vc = _tc = 0;
            if (_merging) MergedLattice(now);
            else
                for (int i = 0; i < 2; i++)
                {
                    if (!_holes[i].Up) continue;
                    // The fade-out (nothing live) draws no lattice; live, each hole at its own share.
                    Lattice(_lattice[i], _holes[i], i == 0 ? _forecast.ClosestA : _forecast.ClosestB, _holeAlpha[i]);
                    if (_holes[i].Ghost) Horizon(_holes[i], _holeAlpha[i]);
                }
            Path();
            if (live) Fan(pilot, rules, now);
            using var _ = s_upload.Auto();
            _mesh.Clear(false);
            if (_vc == 0) return;
            _mesh.SetVertices(_v, 0, _vc);
            _mesh.SetNormals(_n, 0, _vc);
            _mesh.SetColors(_c, 0, _vc);
            _mesh.SetTriangles(_t, 0, _tc, 0, false);
        }

        // The lattice round one hole. Its shape (every sample's place, its edge fade and every tube's vertices) depends only on
        // the hole (where it stands, the hull's rotation when it was laid, its reach) and the look, none of which move while
        // the hole is up, so it is worked out once per hole (LatticeCache.Fit) and each frame only the colours (the glow
        // toward the path's nearest point and the fades) are new. The same tubes in the same order as building it afresh.
        void Lattice(LatticeCache cache, in Hole hole, Vector3 closest, float shown)
        {
            cache.Fit(_look, hole);
            int lines = cache.Lines, samples = cache.Samples;
            var glow = _look.LatticeGlow;
            var world = cache.World;
            var edges = cache.Edge;
            var roots = cache.SqrtEdge;
            int sample = 0, segment = 0;
            for (int disc = 0; disc < 2; disc++)
            {
                float discAlpha = shown * (disc == 0 ? _look.LatticeAlpha.x : _look.LatticeAlpha.y);
                if (discAlpha <= 0.004f)
                {
                    sample += lines * 2 * (samples + 1);
                    segment += lines * 2 * samples;
                    continue;
                }
                for (int line = 0; line < lines; line++)
                for (int way = 0; way < 2; way++)
                {
                    float prevAlpha = 0f;
                    for (int s = 0; s <= samples; s++, sample++)
                    {
                        float edge = edges[sample];
                        float near = glow.x + glow.y * Mathf.Exp(-Vector3.Distance(world[sample], closest) / Mathf.Max(1f, glow.z));
                        float alpha = discAlpha * edge * roots[sample] * near;
                        if (s > 0) CachedTube(cache, segment++, prevAlpha, alpha);
                        prevAlpha = alpha;
                    }
                }
            }
        }

        // The aim's wireframe horizon: three rings round the point a press would place the hole, so the hole itself reads
        // at range before it exists.
        void Horizon(in Hole hole, float shown)
        {
            float radius = Mathf.Max(0.1f, hole.Horizon) * _look.AimHorizonScale;
            float alpha = shown * _look.PathAlpha;
            const int Segments = 16;
            for (int ring = 0; ring < 3; ring++)
            {
                Vector3 u = hole.Laid * (ring == 0 ? Vector3.right : ring == 1 ? Vector3.up : Vector3.forward);
                Vector3 v = hole.Laid * (ring == 0 ? Vector3.up : ring == 1 ? Vector3.forward : Vector3.right);
                var prev = hole.Position + u * radius;
                for (int s = 1; s <= Segments; s++)
                {
                    float q = s * (2f * Mathf.PI / Segments);
                    var next = hole.Position + (u * Mathf.Cos(q) + v * Mathf.Sin(q)) * radius;
                    Tube(prev, next, alpha, alpha, _look.LatticeRadius);
                    prev = next;
                }
            }
        }

        // The pair starts (both holes up, both of the pair): remember the first hole's lattice as it was LAST frame (the press
        // that made the pair also moved that hole), so the one lattice eases out of exactly what the pilot saw.
        void StartMerge(in Hole a, in Hole b, float now)
        {
            bool pair = a.Up && b.Up && a.Pair && b.Pair;
            if (!pair)
            {
                _merging = false;
                return;
            }
            if (_merging) return;
            _merging = true;
            _mergeAt = now;
            _mergeFirst = _holes[0].Up || !_holes[1].Up ? 0 : 1;
            if (_holes[0].Up && _holes[1].Up) _mergeFirst = _upSince[0] <= _upSince[1] ? 0 : 1;
            var was = _holes[_mergeFirst];
            var first = _mergeFirst == 0 ? a : b;
            _mergeFromPos = was.Up ? was.Position : first.Position;
            _mergeFromRot = was.Up ? was.Laid : first.Laid;
        }

        // ONE lattice for the pair. At the start it is the first hole's lattice exactly as it was; over PairMergeSeconds its
        // centre slides to between the two holes, its frame turns to the second's, it widens by half their gap, the first
        // hole's pinch follows that hole to where it is now and the second hole's pinch grows in. Built afresh each frame
        // (the cache is for a still hole): the same samples, tubes and colours as Lattice.
        void MergedLattice(float now)
        {
            var A = _holes[_mergeFirst];
            var B = _holes[1 - _mergeFirst];
            float span = Mathf.Max(1e-3f, _look.PairMergeSeconds);
            float w = _look.PairMergeSeconds <= 0f ? 1f : Smooth01(0f, span, now - _mergeAt);
            float reach = Mathf.Max(1f, Mathf.Max(A.Pull.Reach, B.Pull.Reach));
            var centre = Vector3.Lerp(_mergeFromPos, 0.5f * (A.Position + B.Position), w);
            var rotation = Quaternion.Slerp(_mergeFromRot, B.Laid, w);
            var pinchA = Vector3.Lerp(_mergeFromPos, A.Position, w);
            var pinchB = B.Position;
            float ext = _look.LatticeExtent * reach + w * 0.5f * Vector3.Distance(A.Position, B.Position);
            float pinch = _look.LatticePinch, pinchReach = _look.LatticePinchReach * reach;
            int lines = _look.LatticeLines, samples = _look.LatticeSamples;
            var glow = _look.LatticeGlow;
            Vector3 closestA = _mergeFirst == 0 ? _forecast.ClosestA : _forecast.ClosestB;
            Vector3 closestB = _mergeFirst == 0 ? _forecast.ClosestB : _forecast.ClosestA;
            for (int disc = 0; disc < 2; disc++)
            {
                float discAlpha = _alpha * (disc == 0 ? _look.LatticeAlpha.x : _look.LatticeAlpha.y);
                if (discAlpha <= 0.004f) continue;
                for (int line = 0; line < lines; line++)
                for (int way = 0; way < 2; way++)
                {
                    Vector3 prev = default;
                    float prevAlpha = 0f;
                    for (int s = 0; s <= samples; s++)
                    {
                        float u = -ext + 2f * ext * line / (lines - 1), v = -ext + 2f * ext * s / samples;
                        float x = way == 0 ? u : v, y = way == 0 ? v : u;
                        var local = disc == 0 ? new Vector3(x, 0f, y) : new Vector3(x, y, 0f);
                        float r = local.magnitude, edge = Mathf.Max(0f, 1f - (r / ext) * (r / ext));
                        var flat = centre + rotation * local;
                        var toA = flat - pinchA;
                        var toB = flat - pinchB;
                        var world = flat - toA * (pinch * Mathf.Exp(-toA.magnitude / pinchReach))
                                         - toB * (w * pinch * Mathf.Exp(-toB.magnitude / pinchReach));
                        float nearest = Mathf.Min(Vector3.Distance(world, closestA), Vector3.Distance(world, closestB));
                        float near = glow.x + glow.y * Mathf.Exp(-nearest / Mathf.Max(1f, glow.z));
                        float alpha = discAlpha * edge * Mathf.Sqrt(edge) * near;
                        if (s > 0) Tube(prev, world, prevAlpha, alpha, _look.LatticeRadius);
                        prev = world;
                        prevAlpha = alpha;
                    }
                }
            }
        }

        // Tube's output for a lattice segment whose vertices LatticeCache.Fit already built.
        void CachedTube(LatticeCache cache, int segment, float a0, float a1)
        {
            if (a0 <= 0.004f && a1 <= 0.004f) return;
            if (_vc + 12 > MaxVertices || _tc + 18 > _t.Length) return;
            if (!cache.TubeOk[segment]) return;
            Color32 c0 = Tint(a0), c1 = Tint(a1);
            int from = segment * 12;
            for (int k = 0; k < 3; k++, from += 4)
            {
                int v = _vc;
                System.Array.Copy(cache.TubeV, from, _v, v, 4);
                _c[v] = c0; _c[v + 1] = c0; _c[v + 2] = c1; _c[v + 3] = c1;
                var outward = cache.TubeN[segment * 3 + k];
                _n[v] = _n[v + 1] = _n[v + 2] = _n[v + 3] = outward;
                bool flip = cache.TubeFlip[segment * 3 + k];
                AddTri(v, flip ? v + 2 : v + 1, flip ? v + 1 : v + 2);
                AddTri(v, flip ? v + 3 : v + 2, flip ? v + 2 : v + 3);
                _vc += 4;
            }
        }

        /// <summary>One hole's lattice shape, kept while the hole and the look it was built from stay the same.</summary>
        sealed class LatticeCache
        {
            public int Lines, Samples;
            public Vector3[] World = System.Array.Empty<Vector3>();
            public float[] Edge = System.Array.Empty<float>(), SqrtEdge = System.Array.Empty<float>();
            /// <summary>Per segment: its tube's twelve vertices (three sides of four), three side normals, three windings, and
            /// whether it has a tube at all (a zero-length segment has none).</summary>
            public Vector3[] TubeV = System.Array.Empty<Vector3>(), TubeN = System.Array.Empty<Vector3>();
            public bool[] TubeFlip = System.Array.Empty<bool>(), TubeOk = System.Array.Empty<bool>();

            bool _valid;
            Vector3 _position;
            Quaternion _laid;
            float _reach, _extent, _pinch, _pinchReach, _radius;

            public void Fit(StoatSwingReticleConfigSO look, in Hole hole)
            {
                float reach = Mathf.Max(1f, hole.Pull.Reach);
                int lines = look.LatticeLines, samples = look.LatticeSamples;
                // Exact comparisons: Vector3 / Quaternion == are approximate, so the key is read component by component.
                if (_valid && Same(hole.Position, _position) && Same(hole.Laid, _laid) && reach == _reach && lines == Lines &&
                    samples == Samples && look.LatticeExtent == _extent && look.LatticePinch == _pinch &&
                    look.LatticePinchReach == _pinchReach && look.LatticeRadius == _radius)
                    return;
                Build(look, hole, reach, lines, samples);
            }

            void Build(StoatSwingReticleConfigSO look, in Hole hole, float reach, int lines, int samples)
            {
                _valid = true;
                _position = hole.Position;
                _laid = hole.Laid;
                _reach = reach;
                _extent = look.LatticeExtent;
                _pinch = look.LatticePinch;
                _pinchReach = look.LatticePinchReach;
                _radius = look.LatticeRadius;
                Lines = lines;
                Samples = samples;
                int sampleCount = Mathf.Max(0, 2 * lines * 2 * (samples + 1)), segmentCount = Mathf.Max(0, 2 * lines * 2 * samples);
                if (World.Length != sampleCount)
                {
                    World = new Vector3[sampleCount];
                    Edge = new float[sampleCount];
                    SqrtEdge = new float[sampleCount];
                }
                if (TubeOk.Length != segmentCount)
                {
                    TubeV = new Vector3[segmentCount * 12];
                    TubeN = new Vector3[segmentCount * 3];
                    TubeFlip = new bool[segmentCount * 3];
                    TubeOk = new bool[segmentCount];
                }
                // The original per-frame loop, its colour terms left out.
                float ext = look.LatticeExtent * reach;
                float pinch = look.LatticePinch, pinchReach = look.LatticePinchReach * reach;
                var frame = Matrix4x4.TRS(hole.Position, hole.Laid, Vector3.one);
                int sample = 0, segment = 0;
                for (int disc = 0; disc < 2; disc++)
                for (int line = 0; line < lines; line++)
                for (int way = 0; way < 2; way++)
                {
                    Vector3 prev = default;
                    for (int s = 0; s <= samples; s++, sample++)
                    {
                        float u = -ext + 2f * ext * line / (lines - 1), w = -ext + 2f * ext * s / samples;
                        float x = way == 0 ? u : w, y = way == 0 ? w : u;
                        var local = disc == 0 ? new Vector3(x, 0f, y) : new Vector3(x, y, 0f);
                        float r = local.magnitude, edge = Mathf.Max(0f, 1f - (r / ext) * (r / ext));
                        var world = frame.MultiplyPoint3x4(local * (1f - pinch * Mathf.Exp(-r / pinchReach)));
                        World[sample] = world;
                        Edge[sample] = edge;
                        SqrtEdge[sample] = Mathf.Sqrt(edge);
                        if (s > 0) BuildTube(segment++, prev, world, look.LatticeRadius);
                        prev = world;
                    }
                }
            }

            // Tube's geometry (see StoatSwingReticle.Tube), kept for the colours to be added each frame.
            void BuildTube(int segment, Vector3 p0, Vector3 p1, float radius)
            {
                var axis = p1 - p0;
                TubeOk[segment] = axis.sqrMagnitude >= 1e-8f;
                if (!TubeOk[segment]) return;
                axis.Normalize();
                var side = Vector3.Cross(axis, Mathf.Abs(axis.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
                var other = Vector3.Cross(axis, side);
                int v = segment * 12;
                for (int k = 0; k < 3; k++, v += 4)
                {
                    var o0 = (side * s_cos0[k] + other * s_sin0[k]) * radius;
                    var o1 = (side * s_cos1[k] + other * s_sin1[k]) * radius;
                    var outward = side * s_cosMid[k] + other * s_sinMid[k];
                    Vector3 a = p0 + o0, b = p0 + o1, c = p1 + o1, d = p1 + o0;
                    TubeV[v] = a; TubeV[v + 1] = b; TubeV[v + 2] = c; TubeV[v + 3] = d;
                    TubeN[segment * 3 + k] = outward;
                    TubeFlip[segment * 3 + k] = Vector3.Dot(Vector3.Cross(b - a, c - a), outward) < 0f;
                }
            }

            static bool Same(Vector3 a, Vector3 b) => a.x == b.x && a.y == b.y && a.z == b.z;
            static bool Same(Quaternion a, Quaternion b) => a.x == b.x && a.y == b.y && a.z == b.z && a.w == b.w;
        }

        void Path()
        {
            var f = _forecast;
            if (f.Count < 2) return;
            float top = _pathAlpha * _look.PathAlpha;
            int end = f.ReleaseIndex >= 0 ? Mathf.Min(f.Count - 1, f.ReleaseIndex + 1) : f.Count - 1;
            float gap = _look.NoseGap, flown = 0f;
            int drawn = 0;
            float prevAlpha = 0f;
            for (int i = 1; i <= end; i++)
            {
                flown += Vector3.Distance(_path[i - 1], _path[i]);
                if (flown < gap) continue;
                float alpha = top * Mathf.Clamp01(drawn / 5f);
                if (f.CatchIndex < 0 || i < f.CatchIndex) alpha *= _look.ApproachShare;
                // A pass that misses every hole fades out along its length: there is no exit to show.
                if (f.CatchIndex < 0) alpha *= 1f - (float)i / end;
                if (drawn > 0) Tube(_path[i - 1], _path[i], prevAlpha, alpha, _look.PathRadius);
                prevAlpha = alpha;
                drawn++;
            }
            if (f.ReleaseIndex < 0 || !_pathExits) return;
            var dir = f.ReleaseForward;
            var tip = f.ReleasePosition + dir * _look.ExitLength;
            Tube(f.ReleasePosition, tip, _pathAlpha * _look.ExitAlpha.x, _pathAlpha * _look.ExitAlpha.y, _look.PathRadius);
            Arrow(tip, dir, _look.ArrowSize.x, _look.ArrowSize.y, _pathAlpha * Mathf.Max(_look.ExitAlpha.x, _look.ExitAlpha.y));
        }

        // The exits the trigger that moved last offers, the other trigger held where it is.
        void Fan(in Pilot pilot, in StoatSlingMath.SwingRules rules, float now)
        {
            var hold = _look.FanHoldSeconds;
            float shown = _pathAlpha * (1f - Smooth01(hold.x, Mathf.Max(hold.x + 1e-3f, hold.y), now - _lastSqueezeMove));
            var shares = _look.FanSqueeze;
            if (shown <= 0.004f || shares == null || !_holes[_fanSide].Up) return;
            for (int k = 0; k < shares.Length; k++)
            {
                float share = Mathf.Clamp01(shares[k]);
                float squeezeA = pilot.OneTrigger || _fanSide == 0 ? share : pilot.SqueezeA;
                float squeezeB = pilot.OneTrigger || _fanSide == 1 ? share : pilot.SqueezeB;
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, pilot.TurnRate, pilot.SteerRate, _holes[0].Position,
                    _holes[0].Pull,
                    _holes[1].Position, _holes[1].Pull, squeezeA, squeezeB, pilot.Speed, rules, _look.ForecastStep,
                    _look.ForecastSeconds, 0f, _fanPath, out var ray);
                if (ray.ReleaseIndex < 0) continue;
                Tube(ray.ReleasePosition, ray.ReleasePosition + ray.ReleaseForward * _look.FanRay.x,
                    shown * _look.FanAlpha.x, shown * _look.FanAlpha.y, _look.FanRay.y);
            }
        }

        // ------------------------------------------------------------------ the pieces

        // A three-sided tube from p0 to p1: each side a flat-shaded quad (its own four vertices and face normal), so the scene's
        // light picks out the facets.
        void Tube(Vector3 p0, Vector3 p1, float a0, float a1, float radius)
        {
            if (a0 <= 0.004f && a1 <= 0.004f) return;
            if (_vc + 12 > MaxVertices || _tc + 18 > _t.Length) return;
            var axis = p1 - p0;
            if (axis.sqrMagnitude < 1e-8f) return;
            axis.Normalize();
            var side = Vector3.Cross(axis, Mathf.Abs(axis.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
            var other = Vector3.Cross(axis, side);
            Color32 c0 = Tint(a0), c1 = Tint(a1);
            for (int k = 0; k < 3; k++)
            {
                var o0 = (side * s_cos0[k] + other * s_sin0[k]) * radius;
                var o1 = (side * s_cos1[k] + other * s_sin1[k]) * radius;
                var outward = side * s_cosMid[k] + other * s_sinMid[k];
                Quad(p0 + o0, p0 + o1, p1 + o1, p1 + o0, outward, c0, c0, c1, c1);
            }
        }

        // A three-sided arrowhead (a pyramid) with its tip at `tip`, pointing along `dir`.
        void Arrow(Vector3 tip, Vector3 dir, float radius, float length, float alpha)
        {
            if (alpha <= 0.004f || _vc + 12 > MaxVertices || _tc + 12 > _t.Length) return;
            var axis = dir.sqrMagnitude > 1e-8f ? dir.normalized : Vector3.forward;
            var side = Vector3.Cross(axis, Mathf.Abs(axis.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
            var other = Vector3.Cross(axis, side);
            var back = tip - axis * length;
            var c = Tint(alpha);
            for (int k = 0; k < 3; k++)
            {
                float q0 = k * (2f * Mathf.PI / 3f), q1 = (k + 1) * (2f * Mathf.PI / 3f), mid = 0.5f * (q0 + q1);
                var b0 = back + (side * Mathf.Cos(q0) + other * Mathf.Sin(q0)) * radius;
                var b1 = back + (side * Mathf.Cos(q1) + other * Mathf.Sin(q1)) * radius;
                var outward = (side * Mathf.Cos(mid) + other * Mathf.Sin(mid)) * length + axis * radius;
                Triangle(b0, b1, tip, outward.normalized, c);
            }
            Triangle(back + side * radius, back + (side * Mathf.Cos(2.0944f) + other * Mathf.Sin(2.0944f)) * radius,
                back + (side * Mathf.Cos(4.1888f) + other * Mathf.Sin(4.1888f)) * radius, -axis, c);
        }

        void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 outward, Color32 ca, Color32 cb, Color32 cc, Color32 cd)
        {
            int v = _vc;
            _v[v] = a; _v[v + 1] = b; _v[v + 2] = c; _v[v + 3] = d;
            _c[v] = ca; _c[v + 1] = cb; _c[v + 2] = cc; _c[v + 3] = cd;
            _n[v] = _n[v + 1] = _n[v + 2] = _n[v + 3] = outward;
            // Unity's front face: Cross(b - a, c - a) toward the viewer. Wind it to face outward.
            bool flip = Vector3.Dot(Vector3.Cross(b - a, c - a), outward) < 0f;
            AddTri(v, flip ? v + 2 : v + 1, flip ? v + 1 : v + 2);
            AddTri(v, flip ? v + 3 : v + 2, flip ? v + 2 : v + 3);
            _vc += 4;
        }

        void Triangle(Vector3 a, Vector3 b, Vector3 c, Vector3 outward, Color32 colour)
        {
            int v = _vc;
            _v[v] = a; _v[v + 1] = b; _v[v + 2] = c;
            _c[v] = _c[v + 1] = _c[v + 2] = colour;
            _n[v] = _n[v + 1] = _n[v + 2] = outward;
            bool flip = Vector3.Dot(Vector3.Cross(b - a, c - a), outward) < 0f;
            AddTri(v, flip ? v + 2 : v + 1, flip ? v + 1 : v + 2);
            _vc += 3;
        }

        void AddTri(int a, int b, int c)
        {
            _t[_tc++] = a;
            _t[_tc++] = b;
            _t[_tc++] = c;
        }

        Color32 Tint(float alpha) => new Color(_colour.r, _colour.g, _colour.b, Mathf.Clamp01(alpha));

        /// <summary>0 at <paramref name="from"/>, 1 at <paramref name="to"/>, smooth between (either way round).</summary>
        static float Smooth01(float from, float to, float x)
        {
            float t = Mathf.Clamp01((x - from) / (to - from));
            return t * t * (3f - 2f * t);
        }
    }
}
