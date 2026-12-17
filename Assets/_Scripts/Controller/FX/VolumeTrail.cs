using UnityEngine;
using UnityEngine.Rendering;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A streak drawn as a VOLUME: the job a <see cref="TrailRenderer"/> does (record where an emitter
    /// has been for <c>time</c> seconds and draw it, tapering), but drawn as a closed, prism-cut lozenge
    /// in the fleet's facing two-tone instead of a camera-facing ribbon. The first trail of the look
    /// rounds (world-look R2, the Swordfish's blade tracers; <c>Docs/Shaders/WORLD_LOOK_SKILL_PLAN.md</c>
    /// section 8) and the template for the other ribbons (the Manta, Sparrow and Thresher trails, the
    /// sniper beam). The geometry is <see cref="VolumeTrailGeometry"/>; the material is
    /// <c>CosmicShore/VolumeTrail</c>.
    ///
    /// <para><b>Its shape is authored here</b> (time, head width, depth, taper curve, sample spacing),
    /// in world units, exactly as a TrailRenderer's is; whoever drives it places the emitter, sets the
    /// width axis and tints it through <see cref="SetPropertyBlock"/>, never <c>renderer.material</c>.</para>
    ///
    /// <para><b>It tapers out, it never fades.</b> The tail always ends at width zero (a point is
    /// interpolated exactly where the oldest sample ages out), so the volume stays opaque, writes depth
    /// like every prism, and nothing pops (LOOK_LANGUAGE rule 13).</para>
    ///
    /// <para><b>Cost.</b> One mesh, rebuilt in place each frame from preallocated buffers (no per-frame
    /// allocation), one draw through <see cref="Graphics.RenderMesh"/>, at most
    /// <c>(maxSamples + 1) x 8</c> triangles. Nothing is drawn while the emitter is still.</para>
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class VolumeTrail : MonoBehaviour
    {
        [Header("Shape (authored here; nothing in code writes these)")]
        [Tooltip("Seconds a point of the streak lives, as TrailRenderer.time.")]
        [SerializeField, Min(0.01f)] float time = 0.15f;

        [Tooltip("World units across the lozenge's long diagonal at the head (along the width axis).")]
        [SerializeField, Min(0f)] float headWidth = 1.2f;

        [Tooltip("The lozenge's short diagonal as a share of its long one: its depth. 1 (the default) is a square " +
                 "section turned 45 degrees, whose facets meet at right angles and read best in the two-tone; under " +
                 "0.3 it reads as a ribbon (look_kit/verify.py).")]
        [SerializeField, Range(0.1f, 1f)] float depthRatio = 1f;

        [Tooltip("Width over the streak's life, head (0) to tail (1), multiplied by Head Width. End it at 0: " +
                 "the tail tapers out rather than popping.")]
        [SerializeField] AnimationCurve widthCurve = AnimationCurve.Linear(0f, 1f, 1f, 0f);

        [Tooltip("World units the emitter moves before a new point is laid, as TrailRenderer.minVertexDistance.")]
        [SerializeField, Min(0.01f)] float minVertexDistance = 0.5f;

        [Tooltip("Points kept at most (the head and the tapered tail come on top). A swing past this sheds " +
                 "its oldest points early.")]
        [SerializeField, Range(4, 64)] int maxSamples = 24;

        [Header("Look")]
        [Tooltip("A CosmicShore/VolumeTrail material, shared. Tint it per renderer through SetPropertyBlock.")]
        [SerializeField] Material material;

        [Tooltip("Lay new points. Off lets the streak that was laid age out.")]
        [SerializeField] bool emitting = true;

        Vector3[] _samplePos;
        Vector3[] _sampleAxis;
        float[] _sampleBirth;
        int _sampleCount;
        bool _hasDropped;
        Vector3 _droppedPos;
        Vector3 _droppedAxis;
        float _droppedBirth;

        Vector3[] _points;
        Vector3[] _axes;
        float[] _widths;
        Vector3[] _vertices;
        Vector3[] _normals;
        int[] _indices;
        Mesh _mesh;
        MaterialPropertyBlock _props;
        float _headWidthFactor = float.NaN;

        /// <summary>The world direction the lozenge's long diagonal lies along; defaults to the emitter's up.</summary>
        public Vector3 WidthAxis { get; set; }

        /// <summary>Lay new points (as TrailRenderer.emitting).</summary>
        public bool Emitting { get => emitting; set => emitting = value; }

        /// <summary>World units across the head: Head Width times the taper curve at the head.</summary>
        public float HeadWidth
        {
            get
            {
                if (float.IsNaN(_headWidthFactor))
                    _headWidthFactor = widthCurve != null && widthCurve.length > 0 ? widthCurve.Evaluate(0f) : 1f;
                return headWidth * _headWidthFactor;
            }
        }

        /// <summary>Seconds a point lives.</summary>
        public float Lifetime => time;

        /// <summary>Triangles drawn this frame (for tests and the perf overlay).</summary>
        public int TriangleCount { get; private set; }

        /// <summary>Tint (or otherwise override) the shared material for this streak alone. Null clears it.</summary>
        public void SetPropertyBlock(MaterialPropertyBlock properties) => _props = properties;

        /// <summary>Drop every point laid so far (as TrailRenderer.Clear): a teleport, a respawn, a pool return.</summary>
        public void Clear()
        {
            _sampleCount = 0;
            _hasDropped = false;
            TriangleCount = 0;
        }

        void Awake() => Allocate();

        void OnValidate() => _headWidthFactor = float.NaN;

        void OnEnable() => Clear();

        void OnDisable() => Clear();

        void OnDestroy()
        {
            if (_mesh) Destroy(_mesh);
        }

        void Allocate()
        {
            if (_samplePos != null && _samplePos.Length == maxSamples) return;
            _samplePos = new Vector3[maxSamples];
            _sampleAxis = new Vector3[maxSamples];
            _sampleBirth = new float[maxSamples];
            int points = maxSamples + 2;   // + the tapered tail, + the head
            _points = new Vector3[points];
            _axes = new Vector3[points];
            _widths = new float[points];
            _vertices = new Vector3[VolumeTrailGeometry.MaxVertices(points)];
            _normals = new Vector3[_vertices.Length];
            _indices = new int[VolumeTrailGeometry.MaxIndices(points)];
            _sampleCount = 0;
            _hasDropped = false;
        }

        void LateUpdate()
        {
            Allocate();
            float now = Time.time;
            Vector3 head = transform.position;
            Vector3 axis = WidthAxis.sqrMagnitude > 1e-8f ? WidthAxis : transform.up;

            Age(now);
            if (emitting) Lay(head, axis, now);

            int count = Gather(head, axis, now);
            TriangleCount = 0;
            if (!material || count < 2) return;

            if (!VolumeTrailGeometry.Build(_points, _axes, _widths, count, depthRatio,
                                           _vertices, _normals, _indices, out int vc, out int ic))
                return;

            if (!_mesh)
            {
                _mesh = new Mesh { name = name + " (VolumeTrail)" };
                _mesh.MarkDynamic();
            }
            _mesh.Clear();
            _mesh.SetVertices(_vertices, 0, vc);
            _mesh.SetNormals(_normals, 0, vc);
            _mesh.SetIndices(_indices, 0, ic, MeshTopology.Triangles, 0, true);
            TriangleCount = ic / 3;

            var rp = new RenderParams(material)
            {
                layer = gameObject.layer,
                shadowCastingMode = ShadowCastingMode.Off,
                receiveShadows = false,
                matProps = _props,
            };
            Graphics.RenderMesh(rp, _mesh, 0, Matrix4x4.identity);
        }

        /// <summary>Shed the points older than <c>time</c>, keeping the last one shed for the tail's taper.</summary>
        void Age(float now)
        {
            int shed = 0;
            while (shed < _sampleCount && now - _sampleBirth[shed] >= time) shed++;
            if (shed == 0) return;
            _hasDropped = true;
            _droppedPos = _samplePos[shed - 1];
            _droppedAxis = _sampleAxis[shed - 1];
            _droppedBirth = _sampleBirth[shed - 1];
            Shift(shed);
        }

        void Lay(Vector3 head, Vector3 axis, float now)
        {
            if (_sampleCount > 0 &&
                (head - _samplePos[_sampleCount - 1]).sqrMagnitude < minVertexDistance * minVertexDistance)
                return;
            if (_sampleCount == maxSamples)
            {
                _hasDropped = true;
                _droppedPos = _samplePos[0];
                _droppedAxis = _sampleAxis[0];
                _droppedBirth = _sampleBirth[0];
                Shift(1);
            }
            _samplePos[_sampleCount] = head;
            _sampleAxis[_sampleCount] = axis;
            _sampleBirth[_sampleCount] = now;
            _sampleCount++;
        }

        void Shift(int by)
        {
            int keep = _sampleCount - by;
            for (int i = 0; i < keep; i++)
            {
                _samplePos[i] = _samplePos[i + by];
                _sampleAxis[i] = _sampleAxis[i + by];
                _sampleBirth[i] = _sampleBirth[i + by];
            }
            _sampleCount = keep;
        }

        /// <summary>
        /// The path the volume is built on, oldest first: a point exactly where the streak ages out
        /// (width zero, so the tail always tapers to nothing), the live samples, then the emitter itself.
        /// </summary>
        int Gather(Vector3 head, Vector3 axis, float now)
        {
            int n = 0;
            if (_hasDropped && _sampleCount > 0)
            {
                float span = _sampleBirth[0] - _droppedBirth;
                float u = span > 1e-6f ? Mathf.Clamp01((now - time - _droppedBirth) / span) : 1f;
                _points[n] = Vector3.Lerp(_droppedPos, _samplePos[0], u);
                _axes[n] = Vector3.Lerp(_droppedAxis, _sampleAxis[0], u);
                _widths[n] = 0f;
                n++;
            }
            for (int i = 0; i < _sampleCount; i++)
            {
                _points[n] = _samplePos[i];
                _axes[n] = _sampleAxis[i];
                _widths[n] = WidthAt(now - _sampleBirth[i]);
                n++;
            }
            bool headIsLastSample = _sampleCount > 0 && (head - _samplePos[_sampleCount - 1]).sqrMagnitude < 1e-8f;
            if (emitting && !headIsLastSample)
            {
                _points[n] = head;
                _axes[n] = axis;
                _widths[n] = WidthAt(0f);
                n++;
            }
            return n;
        }

        float WidthAt(float age)
        {
            float u = Mathf.Clamp01(age / time);
            float f = widthCurve != null && widthCurve.length > 0 ? widthCurve.Evaluate(u) : 1f - u;
            return headWidth * Mathf.Max(0f, f);
        }
    }
}
