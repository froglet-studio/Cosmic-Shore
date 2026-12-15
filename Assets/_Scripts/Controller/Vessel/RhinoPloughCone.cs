using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's SPACE ability since the 2026-12-14 rework (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c>
    /// section 6): the <b>Plow</b>, "a conical plow with the cone tip on the horn tip". One convex trigger
    /// <see cref="MeshCollider"/> built here at run time (Unity has no cone collider): its apex is the horn tip
    /// <see cref="tipForward"/> ahead of this object, its base a circle <see cref="length"/> behind the tip. It is an
    /// ordinary hull collider (an <see cref="ImpactCollider"/> under the root Rigidbody), so
    /// <see cref="VesselImpactor.HullColliders"/> includes it and the plough's clearance is measured off it.
    ///
    /// <para><b>Space scales the radius</b> (Garrett 2026-12-14): <see cref="baseRadius"/> 7 u at rest to 20 u at Space 10.
    /// The length stays LOW ("the cone height should remain low, but can scale if needed too"): it is an
    /// <see cref="ElementalFloat"/> authored the same at both ends, so it can be given a slope later. Both are read at the
    /// REPLICATED Space level, so every peer ploughs with the same cone; the mesh is rebuilt only when either changes.</para>
    ///
    /// <para>The horn tip itself (<see cref="TipWorld"/>, <see cref="TipRadius"/>) destroys what it touches
    /// (<see cref="RhinoPloughPrismEffectSO"/>). Kept the Blade's guid (<c>RhinoPloughBlade</c> until 2026-12-14).</para>
    /// </summary>
    [RequireComponent(typeof(MeshCollider))]
    public sealed class RhinoPloughCone : MonoBehaviour
    {
        [Header("Radius (Space)")]
        [Tooltip("The cone's base radius in world units: 7 at rest (the old blade's 14 u width, halved), 20 at Space 10, " +
                 "floored at 3.5 in the deficit band.")]
        [SerializeField] ElementalFloat baseRadius = ElementalFloat.Multiplier(7f, 20f, Element.Space, 3.5f);

        [Header("Length (low)")]
        [Tooltip("Tip to base, world units. Authored equal at both ends: the cone stays low (Garrett 2026-12-14) but can " +
                 "be given a slope with Space if play asks.")]
        [SerializeField] ElementalFloat length = ElementalFloat.Multiplier(12f, 12f, Element.Space, 6f);

        [Header("Horn tip")]
        [Tooltip("How far ahead of this object the horn tip (the cone's apex) sits, world units.")]
        [SerializeField] float tipForward = 6f;

        [Tooltip("The horn tip's reach, world units: a prism whose box comes this close to the apex is destroyed, not " +
                 "ploughed.")]
        [SerializeField, Min(0.1f)] float tipRadius = 1.5f;

        [Tooltip("Sides of the cone's mesh. 8 keeps the convex hull cheap; the plough measures its reach by the " +
                 "collider's bounds anyway.")]
        [SerializeField, Range(6, 24)] int sides = 8;

        MeshCollider _collider;
        Mesh _mesh;
        IVesselStatus _status;
        float _appliedRadius = -1f;
        float _appliedLength = -1f;

        /// <summary>The live base radius, world units.</summary>
        public float Radius => Mathf.Max(0.1f, baseRadius.EvaluateReplicated(_status));

        /// <summary>The live tip-to-base length, world units.</summary>
        public float Length => Mathf.Max(0.5f, length.EvaluateReplicated(_status));

        /// <summary>The horn tip (the cone's apex) in world space.</summary>
        public Vector3 TipWorld => transform.TransformPoint(Vector3.forward * (tipForward / Mathf.Max(1e-4f, Mathf.Abs(transform.lossyScale.z))));

        /// <summary>The horn tip's reach, world units.</summary>
        public float TipRadius => tipRadius;

        void Awake()
        {
            _collider = GetComponent<MeshCollider>();
            _status = GetComponentInParent<IVesselStatus>();
            _collider.convex = true;
            _collider.isTrigger = true;
        }

        void OnEnable()
        {
            _appliedRadius = -1f;
            Rebuild();
        }

        void OnDestroy()
        {
            if (_mesh) Destroy(_mesh);
        }

        void Update() => Rebuild();

        void Rebuild()
        {
            if (!_collider) return;
            float r = Radius, l = Length;
            if (Mathf.Approximately(r, _appliedRadius) && Mathf.Approximately(l, _appliedLength)) return;
            _appliedRadius = r;
            _appliedLength = l;
            Vector3 scale = transform.lossyScale;
            var verts = RhinoConeGeometry.Vertices(r, l, tipForward, sides, scale);
            if (!_mesh) _mesh = new Mesh { name = "RhinoPloughCone" };
            _mesh.Clear();
            _mesh.SetVertices(verts);
            _mesh.SetTriangles(RhinoConeGeometry.Triangles(sides), 0);
            _mesh.RecalculateBounds();
            _collider.sharedMesh = null;   // re-cook
            _collider.sharedMesh = _mesh;
        }
    }

    /// <summary>The cone's mesh and the horn tip's test, pure so <c>RhinoReworkTests</c> can hold them.</summary>
    public static class RhinoConeGeometry
    {
        /// <summary>Apex first (at +<paramref name="tipForward"/> on local z), then the base ring
        /// <paramref name="length"/> behind it, in LOCAL units (divided by the object's world scale).</summary>
        public static Vector3[] Vertices(float radius, float length, float tipForward, int sides, Vector3 lossyScale)
        {
            sides = Mathf.Max(3, sides);
            float sx = Mathf.Max(1e-4f, Mathf.Abs(lossyScale.x));
            float sy = Mathf.Max(1e-4f, Mathf.Abs(lossyScale.y));
            float sz = Mathf.Max(1e-4f, Mathf.Abs(lossyScale.z));
            var v = new Vector3[sides + 1];
            v[0] = new Vector3(0f, 0f, tipForward / sz);
            float baseZ = (tipForward - length) / sz;
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2f / sides;
                v[i + 1] = new Vector3(Mathf.Cos(a) * radius / sx, Mathf.Sin(a) * radius / sy, baseZ);
            }
            return v;
        }

        /// <summary>The cone's faces: a fan from the apex, and the base cap.</summary>
        public static int[] Triangles(int sides)
        {
            sides = Mathf.Max(3, sides);
            var t = new int[sides * 6 - 6];
            int k = 0;
            for (int i = 0; i < sides; i++)
            {
                t[k++] = 0;
                t[k++] = 1 + i;
                t[k++] = 1 + (i + 1) % sides;
            }
            for (int i = 1; i < sides - 1; i++)
            {
                t[k++] = 1;
                t[k++] = 1 + i + 1;
                t[k++] = 1 + i;
            }
            return t;
        }

        /// <summary>True when a prism at <paramref name="prismCentre"/> with half-size <paramref name="prismHalf"/> is
        /// within the horn tip's reach.</summary>
        public static bool TouchesTip(Vector3 tip, float tipRadius, Vector3 prismCentre, float prismHalf)
            => (prismCentre - tip).sqrMagnitude <= Mathf.Pow(Mathf.Max(0f, tipRadius) + Mathf.Max(0f, prismHalf), 2f);

        /// <summary>The direction a plough throws a prism: straight out from the cone's axis on the side it already sat
        /// (a prism above the nose goes up). Dead on the axis it goes to the hull's right.</summary>
        public static Vector3 RadialOut(Vector3 offset, Vector3 forward, Vector3 right)
        {
            Vector3 radial = offset - forward * Vector3.Dot(offset, forward);
            return radial.sqrMagnitude > 1e-6f ? radial.normalized : right;
        }
    }
}
