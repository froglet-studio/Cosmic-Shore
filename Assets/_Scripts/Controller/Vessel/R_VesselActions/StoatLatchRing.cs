using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The neck latch's LOCK RING (<c>R_VesselActions/STOAT_LATCH.md</c> §3): one faceted tube ring in the world round the
    /// prey LT would jump to, for the pilot flying this Stoat on this machine only. A world fact shown in the world, in 3D
    /// (LOCKED): a tube the scene's light facets, never a flat line. Solid when LT will jump, dashed while the latch cools.
    /// Its colour is handed in from the worn colour set (the vertex colour); this file names no colour.
    ///
    /// <para>One hidden GameObject with a unit-radius mesh, posed and scaled each frame; the mesh is rebuilt only when the
    /// dashes, the tube or the colour change.</para>
    /// </summary>
    public sealed class StoatLatchRing
    {
        const int Segments = 48, Sides = 4;

        readonly GameObject _go;
        readonly MeshRenderer _renderer;
        readonly Mesh _mesh;
        readonly List<Vector3> _v = new(), _n = new();
        readonly List<Color32> _c = new();
        readonly List<int> _t = new();
        bool _built, _dashed;
        int _dashes;
        float _tube, _spin;
        Color32 _colour;

        public StoatLatchRing(Material material)
        {
            _mesh = new Mesh { name = "StoatLatchRing (runtime)" };
            _go = new GameObject("StoatLatchRing") { hideFlags = HideFlags.HideAndDontSave };
            _go.AddComponent<MeshFilter>().sharedMesh = _mesh;
            _renderer = _go.AddComponent<MeshRenderer>();
            _renderer.sharedMaterial = material;
            _renderer.shadowCastingMode = ShadowCastingMode.Off;
            _renderer.receiveShadows = false;
            _go.SetActive(false);
        }

        public bool Shown => _go && _go.activeSelf;

        /// <summary>Show the ring at <paramref name="at"/>, facing along <paramref name="viewForward"/>.</summary>
        public void Show(Vector3 at, Vector3 viewForward, Vector3 viewUp, float radius, float tube, Color colour, bool dashed,
                         int dashes, float spinDegreesPerSecond, float dt)
        {
            if (!_go) return;
            Color32 c = colour;
            if (!_built || dashed != _dashed || dashes != _dashes || !Mathf.Approximately(tube, _tube) ||
                c.r != _colour.r || c.g != _colour.g || c.b != _colour.b || c.a != _colour.a)
            {
                _built = true;
                _dashed = dashed;
                _dashes = dashes;
                _tube = tube;
                _colour = c;
                Build(Segments, Sides, tube, dashed ? dashes : 0, _v, _n, _t);
                _c.Clear();
                for (int i = 0; i < _v.Count; i++) _c.Add(c);
                _mesh.Clear();
                _mesh.SetVertices(_v);
                _mesh.SetNormals(_n);
                _mesh.SetColors(_c);
                _mesh.SetTriangles(_t, 0);
            }
            _spin = Mathf.Repeat(_spin + spinDegreesPerSecond * dt, 360f);
            var face = viewForward.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(viewForward, viewUp) : Quaternion.identity;
            _go.transform.SetPositionAndRotation(at, face * Quaternion.AngleAxis(_spin, Vector3.forward));
            _go.transform.localScale = Vector3.one * Mathf.Max(0.01f, radius);
            if (!_go.activeSelf) _go.SetActive(true);
        }

        public void Hide()
        {
            if (_go && _go.activeSelf) _go.SetActive(false);
        }

        public void Dispose()
        {
            if (_go) { if (Application.isPlaying) Object.Destroy(_go); else Object.DestroyImmediate(_go); }
            if (_mesh) { if (Application.isPlaying) Object.Destroy(_mesh); else Object.DestroyImmediate(_mesh); }
        }

        /// <summary>
        /// A unit-radius tube ring in the XY plane (its axis +z): <paramref name="segments"/> round the ring,
        /// <paramref name="sides"/> round the tube, the tube's radius <paramref name="tube"/>. Flat-shaded (each face its
        /// own vertices and one normal), wound to face outward. With <paramref name="dashes"/> above 0 the ring is that
        /// many dashes, each followed by a gap of the same length. Pure: lists in, lists out.
        /// </summary>
        public static void Build(int segments, int sides, float tube, int dashes, List<Vector3> v, List<Vector3> n, List<int> t)
        {
            v.Clear();
            n.Clear();
            t.Clear();
            segments = Mathf.Max(3, segments);
            sides = Mathf.Max(3, sides);
            for (int s = 0; s < segments; s++)
            {
                if (dashes > 0 && (s * 2 * dashes / segments) % 2 == 1) continue;
                float a0 = s * 2f * Mathf.PI / segments, a1 = (s + 1) * 2f * Mathf.PI / segments;
                for (int k = 0; k < sides; k++)
                {
                    float b0 = k * 2f * Mathf.PI / sides, b1 = (k + 1) * 2f * Mathf.PI / sides;
                    Vector3 p00 = Point(a0, b0, tube), p01 = Point(a0, b1, tube), p10 = Point(a1, b0, tube), p11 = Point(a1, b1, tube);
                    Vector3 mid = (p00 + p01 + p10 + p11) * 0.25f;
                    float am = 0.5f * (a0 + a1);
                    Vector3 normal = (mid - new Vector3(Mathf.Cos(am), Mathf.Sin(am), 0f)).normalized;
                    int i = v.Count;
                    v.Add(p00); v.Add(p10); v.Add(p11); v.Add(p01);
                    for (int q = 0; q < 4; q++) n.Add(normal);
                    if (Vector3.Dot(Vector3.Cross(p10 - p00, p11 - p00), normal) >= 0f)
                    {
                        t.Add(i); t.Add(i + 1); t.Add(i + 2); t.Add(i); t.Add(i + 2); t.Add(i + 3);
                    }
                    else
                    {
                        t.Add(i); t.Add(i + 2); t.Add(i + 1); t.Add(i); t.Add(i + 3); t.Add(i + 2);
                    }
                }
            }
        }

        static Vector3 Point(float ring, float around, float tube)
        {
            float r = 1f + tube * Mathf.Cos(around);
            return new Vector3(r * Mathf.Cos(ring), r * Mathf.Sin(ring), tube * Mathf.Sin(around));
        }
    }
}
