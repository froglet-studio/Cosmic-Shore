using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's SWING RETICLE (Yash, 2026-12-03: "show the player in the least minimal way possible the trajectory of his
    /// path ... a very faded wireframe space-time curvature reticle"; design E, "Fan in the lattice", picked on the design page
    /// https://claude.ai/artifact/RBRCSirr2rnhdoNHWTibLe). While a swing hole is up and the hull is near it:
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
            public StoatSlingMath.SwingPull Pull;
        }

        /// <summary>The hull and the two triggers this frame.</summary>
        public struct Pilot
        {
            public bool Show;
            public Vector3 Position, Forward, Up;
            public float Speed;
            /// <summary>LT's and RT's squeeze now, 0..1 (the live sample, not the hold's peak).</summary>
            public float SqueezeA, SqueezeB;
            public Color Colour;
        }

        const int MaxVertices = 60000;
        const int MaxTriangles = MaxVertices / 2;
        static readonly int GlowId = Shader.PropertyToID("_Glow");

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
        StoatSlingMath.SwingForecast _forecast;
        int _vc, _tc;
        float _alpha;
        float _fadeFrom;
        float _fadeAt = float.NegativeInfinity;
        float _lastSqueezeMove = float.NegativeInfinity;
        float _lastSqueezeA, _lastSqueezeB;
        int _fanSide;
        Color _colour = Color.white;
        bool _hasForecast;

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

            if (a.Up || b.Up)
            {
                _holes[0] = a;
                _holes[1] = b;
                _colour = pilot.Colour;
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, a.Position, a.Pull, b.Position, b.Pull,
                    pilot.SqueezeA, pilot.SqueezeB, pilot.Speed, rules, _look.ForecastStep, _look.ForecastSeconds, _look.TailSeconds,
                    _path, out _forecast);
                _hasForecast = true;
                _alpha = Visibility(pilot.Position, now);
                _fadeFrom = _alpha;
                _fadeAt = now;
            }
            else
            {
                // The swing let go or the holes collapsed: the last picture fades out where it was.
                _holes[0].Up = _holes[1].Up = false;
                float fade = _look.FadeOutSeconds > 0f ? 1f - (now - _fadeAt) / _look.FadeOutSeconds : 0f;
                _alpha = _fadeFrom * Mathf.Clamp01(fade);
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
                if (!h.Up) continue;
                float near;
                if (h.Pull.Pulling) near = 1f;
                else
                {
                    float edge = _look.ShowWithinReach * Mathf.Max(1f, h.Pull.Reach), band = 0.5f * _look.FadeBand;
                    near = Smooth01(edge * (1f + band), edge * (1f - band), Vector3.Distance(hull, h.Position));
                }
                float born = _look.FadeInSeconds > 0f ? Mathf.Clamp01((now - _upSince[i]) / _look.FadeInSeconds) : 1f;
                best = Mathf.Max(best, near * born);
            }
            return best;
        }

        // ------------------------------------------------------------------ the mesh

        void Build(in Pilot pilot, in StoatSlingMath.SwingRules rules, float now, bool live)
        {
            _vc = _tc = 0;
            for (int i = 0; i < 2; i++)
                if (_holes[i].Up) Lattice(_holes[i], i == 0 ? _forecast.ClosestA : _forecast.ClosestB);
            Path();
            if (live) Fan(pilot, rules, now);
            _mesh.Clear(false);
            if (_vc == 0) return;
            _mesh.SetVertices(_v, 0, _vc);
            _mesh.SetNormals(_n, 0, _vc);
            _mesh.SetColors(_c, 0, _vc);
            _mesh.SetTriangles(_t, 0, _tc, 0, false);
        }

        void Lattice(in Hole hole, Vector3 closest)
        {
            float reach = Mathf.Max(1f, hole.Pull.Reach), ext = _look.LatticeExtent * reach;
            float pinch = _look.LatticePinch, pinchReach = _look.LatticePinchReach * reach;
            int lines = _look.LatticeLines, samples = _look.LatticeSamples;
            var glow = _look.LatticeGlow;
            var frame = Matrix4x4.TRS(hole.Position, hole.Laid, Vector3.one);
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
                        float u = -ext + 2f * ext * line / (lines - 1), w = -ext + 2f * ext * s / samples;
                        float x = way == 0 ? u : w, y = way == 0 ? w : u;
                        var local = disc == 0 ? new Vector3(x, 0f, y) : new Vector3(x, y, 0f);
                        float r = local.magnitude, edge = Mathf.Max(0f, 1f - (r / ext) * (r / ext));
                        var world = frame.MultiplyPoint3x4(local * (1f - pinch * Mathf.Exp(-r / pinchReach)));
                        float near = glow.x + glow.y * Mathf.Exp(-Vector3.Distance(world, closest) / Mathf.Max(1f, glow.z));
                        float alpha = discAlpha * edge * Mathf.Sqrt(edge) * near;
                        if (s > 0) Tube(prev, world, prevAlpha, alpha, _look.LatticeRadius);
                        prev = world;
                        prevAlpha = alpha;
                    }
                }
            }
        }

        void Path()
        {
            var f = _forecast;
            if (f.Count < 2) return;
            float top = _alpha * _look.PathAlpha;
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
            if (f.ReleaseIndex < 0) return;
            var dir = f.ReleaseForward;
            var tip = f.ReleasePosition + dir * _look.ExitLength;
            Tube(f.ReleasePosition, tip, _alpha * _look.ExitAlpha.x, _alpha * _look.ExitAlpha.y, _look.PathRadius);
            Arrow(tip, dir, _look.ArrowSize.x, _look.ArrowSize.y, _alpha * Mathf.Max(_look.ExitAlpha.x, _look.ExitAlpha.y));
        }

        // The exits the trigger that moved last offers, the other trigger held where it is.
        void Fan(in Pilot pilot, in StoatSlingMath.SwingRules rules, float now)
        {
            var hold = _look.FanHoldSeconds;
            float shown = _alpha * (1f - Smooth01(hold.x, Mathf.Max(hold.x + 1e-3f, hold.y), now - _lastSqueezeMove));
            var shares = _look.FanSqueeze;
            if (shown <= 0.004f || shares == null || !_holes[_fanSide].Up) return;
            for (int k = 0; k < shares.Length; k++)
            {
                float share = Mathf.Clamp01(shares[k]);
                float squeezeA = _fanSide == 0 ? share : pilot.SqueezeA, squeezeB = _fanSide == 1 ? share : pilot.SqueezeB;
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, _holes[0].Position, _holes[0].Pull,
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
                float q0 = k * (2f * Mathf.PI / 3f), q1 = (k + 1) * (2f * Mathf.PI / 3f), mid = 0.5f * (q0 + q1);
                var o0 = (side * Mathf.Cos(q0) + other * Mathf.Sin(q0)) * radius;
                var o1 = (side * Mathf.Cos(q1) + other * Mathf.Sin(q1)) * radius;
                var outward = side * Mathf.Cos(mid) + other * Mathf.Sin(mid);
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
