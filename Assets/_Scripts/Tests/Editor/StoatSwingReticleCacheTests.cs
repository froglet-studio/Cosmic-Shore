using System.Collections.Generic;
using System.Diagnostics;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The swing reticle's per-hole lattice cache (2026-12-04, Slingshot performance): the reticle built with the cache must
    /// be the SAME mesh, vertex for vertex, as the one built afresh every frame (<see cref="LegacySwingReticle"/>, the
    /// 2026-12-03 class kept verbatim but for its draw calls), over seeded swings with holes laid, moved and dropped, both
    /// triggers moving (the fan) and still, and the faded tail. A bench case logs the cost of one Tick both ways.
    /// </summary>
    [TestFixture]
    public class StoatSwingReticleCacheTests
    {
        const string LookPath = "Assets/_SO_Assets/VesselActions/Stoat/StoatSwingReticleConfig.asset";
        const string SlingPath = "Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset";

        StoatSwingReticleConfigSO _look;
        StoatSlingMath.SwingRules _rules;
        float _reach;

        [SetUp]
        public void SetUp()
        {
            _look = AssetDatabase.LoadAssetAtPath<StoatSwingReticleConfigSO>(LookPath);
            var sling = AssetDatabase.LoadAssetAtPath<StoatSlingConfigSO>(SlingPath);
            Assert.IsNotNull(_look, LookPath);
            Assert.IsNotNull(sling, SlingPath);
            Assert.IsNotNull(_look.Material, "the reticle builds nothing without its material");
            _rules = sling.SwingRules;
            _reach = sling.SwingReach;
        }

        [TestCase(1)]
        [TestCase(7)]
        [TestCase(23)]
        [TestCase(91)]
        public void CachedLattice_BuildsTheSameMeshAsBuildingItAfresh(int seed)
        {
            var fresh = new LegacySwingReticle(_look);
            var cached = new StoatSwingReticle(_look);
            try
            {
                var rng = new System.Random(seed);
                var flight = new Flight(rng, _reach);
                int compared = 0, nonEmpty = 0;
                for (int frame = 0; frame < 900; frame++)
                {
                    flight.Step(rng, frame);
                    fresh.Tick(flight.Pilot, flight.A, flight.B, _rules, flight.Now, Flight.Dt);
                    cached.Tick(flight.Pilot, flight.A, flight.B, _rules, flight.Now, Flight.Dt);
                    if (AssertSameMesh(fresh.Mesh, cached.Mesh, $"seed {seed} frame {frame}")) nonEmpty++;
                    compared++;
                }
                Assert.Greater(nonEmpty, compared / 4, "the scenario must draw the reticle on many frames");
            }
            finally
            {
                fresh.Dispose();
                cached.Dispose();
            }
        }

        [Test]
        public void Bench_OneTick_FreshVersusCached()
        {
            var fresh = new LegacySwingReticle(_look);
            var cached = new StoatSwingReticle(_look);
            try
            {
                double freshMs = Time(fresh.Tick), cachedMs = Time(cached.Tick);
                UnityEngine.Debug.Log($"[StoatSwingReticleBench] one Tick, two holes up, fan showing: fresh {freshMs:0.000} ms, " +
                                      $"cached {cachedMs:0.000} ms ({freshMs / System.Math.Max(1e-6, cachedMs):0.0}x), " +
                                      $"{cached.Mesh.vertexCount} vertices");
                Assert.Greater(cached.Mesh.vertexCount, 0, "the bench must draw the reticle, or it times nothing");
                Assert.AreEqual(fresh.Mesh.vertexCount, cached.Mesh.vertexCount, "the same mesh");
                Assert.Less(cachedMs, freshMs, "the cache must not cost more than building afresh");
            }
            finally
            {
                fresh.Dispose();
                cached.Dispose();
            }
        }

        delegate void TickFn(in StoatSwingReticle.Pilot pilot, in StoatSwingReticle.Hole a, in StoatSwingReticle.Hole b,
            in StoatSlingMath.SwingRules rules, float now, float dt);

        // Two holes up beside the hull, a trigger moving every frame (so the fan is drawn), timed over 300 frames after 30 warm-up.
        double Time(TickFn tick)
        {
            var rng = new System.Random(5);
            var flight = new Flight(rng, _reach);
            flight.ForceBothUp();
            for (int f = 0; f < 30; f++) { flight.Wiggle(f); tick(flight.Pilot, flight.A, flight.B, _rules, flight.Now, Flight.Dt); }
            var sw = Stopwatch.StartNew();
            const int Frames = 300;
            for (int f = 0; f < Frames; f++) { flight.Wiggle(f); tick(flight.Pilot, flight.A, flight.B, _rules, flight.Now, Flight.Dt); }
            sw.Stop();
            return sw.Elapsed.TotalMilliseconds / Frames;
        }

        static bool AssertSameMesh(Mesh expected, Mesh actual, string where)
        {
            Assert.AreEqual(expected.vertexCount, actual.vertexCount, where + ": vertex count");
            if (expected.vertexCount == 0) return false;
            var ev = new List<Vector3>(); var av = new List<Vector3>();
            expected.GetVertices(ev); actual.GetVertices(av);
            for (int i = 0; i < ev.Count; i++)
                if (ev[i].x != av[i].x || ev[i].y != av[i].y || ev[i].z != av[i].z)
                    Assert.Fail($"{where}: vertex {i} {ev[i]:R} vs {av[i]:R}");
            expected.GetNormals(ev); actual.GetNormals(av);
            for (int i = 0; i < ev.Count; i++)
                if (ev[i].x != av[i].x || ev[i].y != av[i].y || ev[i].z != av[i].z)
                    Assert.Fail($"{where}: normal {i} {ev[i]:R} vs {av[i]:R}");
            var ec = new List<Color32>(); var ac = new List<Color32>();
            expected.GetColors(ec); actual.GetColors(ac);
            CollectionAssert.AreEqual(ec, ac, where + ": colours");
            CollectionAssert.AreEqual(expected.GetTriangles(0), actual.GetTriangles(0), where + ": triangles");
            return true;
        }

        /// <summary>A seeded flight past two swing holes: laid ahead to the side, held, moved, dropped; triggers squeezed and
        /// eased; the hull turning.</summary>
        sealed class Flight
        {
            public const float Dt = 1f / 75f;
            public StoatSwingReticle.Pilot Pilot;
            public StoatSwingReticle.Hole A, B;
            public float Now;
            readonly float _reach;
            Quaternion _rotation;

            public Flight(System.Random rng, float reach)
            {
                _reach = reach;
                _rotation = Quaternion.Euler(R(rng, -30f, 30f), R(rng, 0f, 360f), R(rng, -20f, 20f));
                Pilot = new StoatSwingReticle.Pilot
                {
                    Show = true,
                    Position = new Vector3(R(rng, -500f, 500f), R(rng, -200f, 200f), R(rng, -500f, 500f)),
                    Speed = R(rng, 60f, 140f),
                    Colour = new Color(R(rng, 0f, 1f), R(rng, 0f, 1f), R(rng, 0f, 1f), 1f),
                };
                Orient();
                Now = 10f;
            }

            // Both inside the distance the reticle shows at (ShowWithinReach x reach), so the whole lattice is drawn.
            public void ForceBothUp()
            {
                A = Lay(-1f, 0.3f * _reach, 0.15f * _reach);
                B = Lay(1f, 0.3f * _reach, 0.15f * _reach);
            }

            public void Wiggle(int frame)
            {
                Now += Dt;
                Pilot.SqueezeA = 0.5f + 0.4f * Mathf.Sin(frame * 0.21f);
                Pilot.SqueezeB = 0.5f + 0.4f * Mathf.Cos(frame * 0.17f);
            }

            public void Step(System.Random rng, int frame)
            {
                Now += Dt;
                // Fly on, turning a little.
                _rotation = Quaternion.AngleAxis(R(rng, -1.5f, 1.5f), _rotation * Vector3.up) * _rotation;
                Orient();
                Pilot.Position += Pilot.Forward * (Pilot.Speed * Dt);
                // Triggers: still for stretches, then moving (the fan shows, then fades).
                if (frame % 60 < 25)
                {
                    Pilot.SqueezeA = Mathf.Clamp01(Pilot.SqueezeA + R(rng, -0.08f, 0.08f));
                    Pilot.SqueezeB = Mathf.Clamp01(Pilot.SqueezeB + R(rng, -0.08f, 0.08f));
                }
                // Holes: laid, held a while, dropped (the reticle fades), laid again elsewhere.
                int phase = frame % 150;
                if (phase == 0) { A = Lay(-1f, R(rng, 60f, 200f), R(rng, 10f, 60f)); B.Up = rng.NextDouble() < 0.6; if (B.Up) B = Lay(1f, R(rng, 60f, 200f), R(rng, 10f, 60f)); }
                if (phase == 70) { A.Pull.Pulling = true; A.Pull.Turned = 10f; A.Pull.Want = 90f; A.Pull.Axis = Pilot.Up; }
                if (phase == 100) { A.Up = false; }
                if (phase == 115) { B.Up = false; }
                A.Pull.Distance = Vector3.Distance(Pilot.Position, A.Position);
                B.Pull.Distance = Vector3.Distance(Pilot.Position, B.Position);
            }

            StoatSwingReticle.Hole Lay(float side, float ahead, float off) => new()
            {
                Up = true,
                Position = Pilot.Position + Pilot.Forward * ahead + (_rotation * Vector3.right) * (side * off),
                Laid = _rotation,
                Pull = new StoatSlingMath.SwingPull { Up = true, Reach = _reach, AloneDegrees = 90f },
            };

            void Orient()
            {
                Pilot.Forward = _rotation * Vector3.forward;
                Pilot.Up = _rotation * Vector3.up;
            }

            static float R(System.Random rng, float a, float b) => a + (float)rng.NextDouble() * (b - a);
        }
    }

    // ---------------------------------------------------------------- the 2026-12-03 reticle, verbatim but for its draw calls

    /// <summary>The swing reticle as it was before the lattice cache (StoatSwingReticle at d4042aa6a0), kept for
    /// <see cref="StoatSwingReticleCacheTests"/> to hold the cached one to. It never draws.</summary>
    internal sealed class LegacySwingReticle : System.IDisposable
    {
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
        readonly StoatSwingReticle.Hole[] _holes = new StoatSwingReticle.Hole[2];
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

        public LegacySwingReticle(StoatSwingReticleConfigSO look)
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
        public void Tick(in StoatSwingReticle.Pilot pilot, in StoatSwingReticle.Hole a, in StoatSwingReticle.Hole b, in StoatSlingMath.SwingRules rules, float now, float dt)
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
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, pilot.TurnRate, a.Position, a.Pull, b.Position, b.Pull,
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
            
        }

        /// <summary>Nothing drawn this frame.</summary>
        public void Hide() { }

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

        void Build(in StoatSwingReticle.Pilot pilot, in StoatSlingMath.SwingRules rules, float now, bool live)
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

        void Lattice(in StoatSwingReticle.Hole hole, Vector3 closest)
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
        void Fan(in StoatSwingReticle.Pilot pilot, in StoatSlingMath.SwingRules rules, float now)
        {
            var hold = _look.FanHoldSeconds;
            float shown = _alpha * (1f - Smooth01(hold.x, Mathf.Max(hold.x + 1e-3f, hold.y), now - _lastSqueezeMove));
            var shares = _look.FanSqueeze;
            if (shown <= 0.004f || shares == null || !_holes[_fanSide].Up) return;
            for (int k = 0; k < shares.Length; k++)
            {
                float share = Mathf.Clamp01(shares[k]);
                float squeezeA = _fanSide == 0 ? share : pilot.SqueezeA, squeezeB = _fanSide == 1 ? share : pilot.SqueezeB;
                StoatSlingMath.PredictSwing(pilot.Position, pilot.Forward, pilot.Up, pilot.TurnRate, _holes[0].Position, _holes[0].Pull,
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
