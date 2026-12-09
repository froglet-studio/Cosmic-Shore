using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Lookout's RETICLE (<c>Docs/Stoat/OMNI_HUNT_PLAN.md</c> §6): one faceted tube ring in the world on the ray the
    /// pilot aims along, facing the camera, for the pilot flying this Stoat on this machine only. The ring DRAINS as the
    /// view's seconds run out: it is drawn as an arc of the time left, so the clock is read off the reticle and no HUD
    /// number is needed. A world fact shown in the world, in 3D (LOCKED). The mesh is the neck latch's ring
    /// (<see cref="StoatLatchRing.Build"/>) with its last segments left out; its colour is handed in from the worn colour
    /// set and this file names none.
    /// </summary>
    public sealed class StoatOmniHuntReticle
    {
        public const int Segments = 48;
        const int Sides = 4;
        const int IndicesPerSegment = Sides * 6;

        readonly GameObject _go;
        readonly Mesh _mesh;
        readonly List<Vector3> _v = new(), _n = new();
        readonly List<Color32> _c = new();
        readonly List<int> _t = new(), _shownTriangles = new();
        bool _built;
        float _tube;
        int _shown = -1;
        Color32 _colour;

        public StoatOmniHuntReticle(Material material)
        {
            _mesh = new Mesh { name = "StoatOmniHuntReticle (runtime)" };
            _go = new GameObject("StoatOmniHuntReticle") { hideFlags = HideFlags.HideAndDontSave };
            _go.AddComponent<MeshFilter>().sharedMesh = _mesh;
            var renderer = _go.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            _go.SetActive(false);
        }

        /// <summary>Show the reticle at <paramref name="at"/>, facing along <paramref name="viewForward"/>, with
        /// <paramref name="left01"/> of its ring drawn (the time left).</summary>
        public void Show(Vector3 at, Vector3 viewForward, Vector3 viewUp, float radius, float tube, Color colour, float left01)
        {
            if (!_go) return;
            Color32 c = colour;
            bool rebuild = !_built || !Mathf.Approximately(tube, _tube) ||
                           c.r != _colour.r || c.g != _colour.g || c.b != _colour.b || c.a != _colour.a;
            if (rebuild)
            {
                _built = true;
                _tube = tube;
                _colour = c;
                _shown = -1;
                StoatLatchRing.Build(Segments, Sides, tube, 0, _v, _n, _t);
                _c.Clear();
                for (int i = 0; i < _v.Count; i++) _c.Add(c);
                _mesh.Clear();
                _mesh.SetVertices(_v);
                _mesh.SetNormals(_n);
                _mesh.SetColors(_c);
            }
            int shown = StoatOmniHuntMath.ArcSegments(left01, Segments);
            if (shown != _shown)
            {
                _shown = shown;
                _shownTriangles.Clear();
                int count = Mathf.Min(_t.Count, shown * IndicesPerSegment);
                for (int i = 0; i < count; i++) _shownTriangles.Add(_t[i]);
                _mesh.SetTriangles(_shownTriangles, 0);
            }
            // The arc starts at the top of the ring and drains round it: the build's first segment is on +x.
            var face = viewForward.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(viewForward, viewUp) : Quaternion.identity;
            _go.transform.SetPositionAndRotation(at, face * Quaternion.AngleAxis(90f, Vector3.forward));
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
    }
}
