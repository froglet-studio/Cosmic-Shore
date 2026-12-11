using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>How a <see cref="FacetedWake"/>'s radius runs from its head (age 0) to its tail (age = its seconds).</summary>
    public enum FacetedWakeProfile
    {
        /// <summary>A motor's plume: nothing at the nozzle, widest at half its life, nothing at its end (the Orca missile).</summary>
        Plume = 0,
        /// <summary>A comet: full at the head, tapering to nothing at the tail (the Grizzly bomb).</summary>
        Comet = 1,
    }

    /// <summary>
    /// A wake drawn as a VOLUME, never a ribbon (LOOK_LANGUAGE rule 1; Garrett confirmed the TrailRenderer ribbons are owed
    /// a redraw, 2026-12-09): one or more faceted tubes through the path a thing flew, each span's faces with their own
    /// vertices so the facing two-tone shades every facet (the prism-cut read). The ring frame is carried along the path
    /// (parallel transport) so the facets do not twist. With several strands the tubes are BRAIDED round the path, their
    /// phase fixed to the distance flown (a rope laid behind, not one spinning with the thing), unravelling down the wake.
    ///
    /// The Orca's flown missile drew its plume this way first (round 8, <c>OrcaMissileVisual</c>); world-look round R3
    /// (2026-12-09) lifted the tube out so the Grizzly bomb's comet is the same volume, three strands instead of one.
    /// No allocation per frame: the ring buffer and the vertex lists are sized once. The caller owns the mesh and its
    /// renderer; <see cref="Build"/> writes the mesh in the space <c>worldToLocal</c> names (identity for a world-space
    /// renderer, the renderer's <c>worldToLocalMatrix</c> for one that rides the thing).
    /// </summary>
    public sealed class FacetedWake
    {
        readonly int _maxRings, _sides, _strands;
        readonly Mesh _mesh;
        readonly Vector3[] _ringPos;
        readonly float[] _ringTime, _ringDist;
        readonly List<Vector3> _verts;
        readonly List<int> _tris;
        readonly Vector3[] _ringA, _ringB;
        readonly Vector3[] _framePos, _frameUp, _frameSide;
        readonly float[] _frameAge, _frameDist;
        int _start, _count;

        [Tooltip("Seconds a ring lives: the wake's length in time.")]
        public float Seconds = 1f;
        [Tooltip("The tube's radius where the profile is widest (u). With several strands, the radius of the braid's envelope.")]
        public float Radius = 0.5f;
        [Tooltip("Distance between rings (u): smaller is smoother and costs more vertices.")]
        public float Spacing = 1f;
        public FacetedWakeProfile Profile = FacetedWakeProfile.Plume;
        [Tooltip("Braided strands only: each strand's radius as a share of Radius.")]
        public float StrandShare = 0.4f;
        [Tooltip("Braided strands only: how far the strands unravel from the path at the tail, as a share of Radius (0 a tight rope).")]
        public float BraidSpread = 0.7f;
        [Tooltip("Braided strands only: distance flown per full turn of the braid (u).")]
        public float BraidPitch = 12f;

        public int RingCount => _count;

        public FacetedWake(Mesh mesh, int maxRings, int sides, int strands = 1)
        {
            _mesh = mesh;
            _maxRings = Mathf.Max(2, maxRings);
            _sides = Mathf.Max(3, sides);
            _strands = Mathf.Max(1, strands);
            _ringPos = new Vector3[_maxRings];
            _ringTime = new float[_maxRings];
            _ringDist = new float[_maxRings];
            int frames = _maxRings + 1;
            _framePos = new Vector3[frames];
            _frameUp = new Vector3[frames];
            _frameSide = new Vector3[frames];
            _frameAge = new float[frames];
            _frameDist = new float[frames];
            _verts = new List<Vector3>(frames * _sides * 4 * _strands);
            _tris = new List<int>(frames * _sides * 6 * _strands);
            _ringA = new Vector3[_sides];
            _ringB = new Vector3[_sides];
        }

        public void Clear()
        {
            _start = _count = 0;
            _mesh.Clear();
        }

        /// <summary>Adds a ring at <paramref name="p"/> if it is at least <see cref="Spacing"/> from the newest one.</summary>
        public void Extend(Vector3 p, float now)
        {
            if (_count > 0 && (p - Ring(_count - 1)).sqrMagnitude < Spacing * Spacing) return;
            float dist = _count > 0 ? _ringDist[Index(_count - 1)] + Vector3.Distance(p, Ring(_count - 1)) : 0f;
            if (_count == _maxRings) { _start = (_start + 1) % _maxRings; _count--; }
            int k = Index(_count);
            _ringPos[k] = p;
            _ringTime[k] = now;
            _ringDist[k] = dist;
            _count++;
        }

        /// <summary>Drops the rings older than <see cref="Seconds"/> and rebuilds the mesh through the rest and, while the
        /// thing still flies, its live <paramref name="head"/> (age 0).</summary>
        public void Build(Vector3? head, float now, Matrix4x4 worldToLocal)
        {
            while (_count > 0 && now - _ringTime[Index(0)] >= Seconds) { _start = (_start + 1) % _maxRings; _count--; }
            _verts.Clear();
            _tris.Clear();
            int n = _count + (head.HasValue ? 1 : 0);
            if (n >= 2)
            {
                Frames(head, now, n);
                for (int s = 0; s < _strands; s++) Strand(s, n, worldToLocal);
            }
            _mesh.Clear();
            _mesh.SetVertices(_verts);
            _mesh.SetTriangles(_tris, 0);
            _mesh.RecalculateNormals();
            _mesh.RecalculateBounds();
        }

        /// <summary>The radius profile at age share <paramref name="x"/> in [0, 1].</summary>
        public static float ProfileAt(FacetedWakeProfile profile, float x)
        {
            x = Mathf.Clamp01(x);
            return profile == FacetedWakeProfile.Plume ? 4f * x * (1f - x) : 1f - x;
        }

        int Index(int i) => (_start + i) % _maxRings;
        Vector3 Ring(int i) => _ringPos[Index(i)];

        // The path's frames, oldest first, the up vector carried along the path so the facets do not twist.
        void Frames(Vector3? head, float now, int n)
        {
            for (int i = 0; i < n; i++)
            {
                bool live = head.HasValue && i == n - 1;
                _framePos[i] = live ? head.Value : Ring(i);
                _frameAge[i] = live ? 0f : now - _ringTime[Index(i)];
                _frameDist[i] = live ? _ringDist[Index(_count - 1)] + Vector3.Distance(head.Value, Ring(_count - 1)) : _ringDist[Index(i)];
            }
            var up = Vector3.up;
            for (int i = 0; i < n; i++)
            {
                var d = (_framePos[Mathf.Min(i + 1, n - 1)] - _framePos[Mathf.Max(i - 1, 0)]).normalized;
                if (d.sqrMagnitude < 1e-6f) d = Vector3.forward;
                up -= d * Vector3.Dot(up, d);
                if (up.sqrMagnitude < 1e-6f) up = Vector3.Cross(d, Mathf.Abs(d.y) < 0.9f ? Vector3.up : Vector3.right);
                up.Normalize();
                _frameUp[i] = up;
                _frameSide[i] = Vector3.Cross(d, up);
            }
        }

        // One tube: six (or _sides) flat faces per span, wound outward.
        void Strand(int s, int n, Matrix4x4 worldToLocal)
        {
            bool braided = _strands > 1;
            float seconds = Mathf.Max(1e-4f, Seconds);
            for (int i = 0; i < n; i++)
            {
                float x = Mathf.Clamp01(_frameAge[i] / seconds);
                float r = Radius * ProfileAt(Profile, x) * (braided ? StrandShare : 1f);
                var centre = _framePos[i];
                if (braided)
                {
                    float phase = 2f * Mathf.PI * (s / (float)_strands + _frameDist[i] / Mathf.Max(0.01f, BraidPitch));
                    centre += (_frameUp[i] * Mathf.Cos(phase) + _frameSide[i] * Mathf.Sin(phase)) * (Radius * BraidSpread * x);
                }
                var ring = (i & 1) == 0 ? _ringA : _ringB;
                for (int k = 0; k < _sides; k++)
                {
                    float a = k * Mathf.PI * 2f / _sides;
                    ring[k] = worldToLocal.MultiplyPoint3x4(centre + (_frameUp[i] * Mathf.Cos(a) + _frameSide[i] * Mathf.Sin(a)) * r);
                }
                if (i == 0) continue;
                var prev = (i & 1) == 0 ? _ringB : _ringA;
                for (int k = 0; k < _sides; k++)
                {
                    int k1 = (k + 1) % _sides, v = _verts.Count;
                    _verts.Add(prev[k]); _verts.Add(prev[k1]); _verts.Add(ring[k1]); _verts.Add(ring[k]);
                    _tris.Add(v); _tris.Add(v + 1); _tris.Add(v + 2);   // outward: Cross(b - a, c - a) faces away from the path
                    _tris.Add(v); _tris.Add(v + 2); _tris.Add(v + 3);
                }
            }
        }
    }
}
