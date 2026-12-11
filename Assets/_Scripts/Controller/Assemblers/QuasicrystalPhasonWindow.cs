using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The quasicrystal's acceptance window, SHIFTED (Docs/ECOSYSTEM.md 37.13): the arithmetic of
    /// the phason drift, with no state in it. The runtime half is <c>QuasicrystalPhasonDrift</c>.
    ///
    /// <para><b>What a shift is.</b> The lattice is the set of Z^6 points whose perp image lies
    /// inside a fixed rhombic triacontahedron (<see cref="QuasicrystalLatticeData.AcceptMargin"/>).
    /// Slide that window by a small vector u and a vertex whose image sat near one face falls out
    /// while another, a short hop away in physical space, comes in through the opposite face. That
    /// is a phason flip: the tiling re-tiles locally and stays a perfect quasicrystal throughout.
    /// With the window's centre moved to u, a vertex's depth inside it is</para>
    ///
    /// <code>margin(w; u) = S - max_k |N_k . (w - u)|</code>
    ///
    /// <para>with w the vertex's window-centred perp image
    /// (<see cref="QuasicrystalLatticeData.VertexPerp"/>), N_k the fifteen face normals and S the
    /// window's support. At u = 0 this is the shipped lattice exactly.</para>
    ///
    /// <para><b>Why no heart can ever leave.</b> A twelve-coordinated vertex has all twelve
    /// neighbours w +- b_j inside the window, so for every face |N_k . w| is under
    /// S - max_j |N_k . b_j|: such a vertex is at least <see cref="TwelveCoordinatedDepth"/> deep,
    /// whatever its address. Hearts are twelve-coordinated, so a shift shorter than that cannot
    /// reach one. That is a property of the window's shape, not a statistic of a measured patch,
    /// and it is why the heart rule, the territories and the crystal seats all stay the static
    /// lattice's while the struts between them re-tile.</para>
    ///
    /// <para>Floats throughout: perp images are bounded (they lie in or just outside the window),
    /// and the drift lays and dissolves on thresholds thousandths of an edge apart, three orders
    /// above float rounding here.</para>
    /// </summary>
    public static class QuasicrystalPhasonWindow
    {
        /// <summary>
        /// Depth of the shallowest possible twelve-coordinated vertex: max over a face normal and
        /// a perp axis of |N_k . b_j| (the cosine of the 31.72 degrees between a two-fold and a
        /// five-fold axis). No shift shorter than this moves a heart out of the window.
        /// </summary>
        public const float TwelveCoordinatedDepth = 0.8506508f;

        /// <summary>
        /// Depth of the shallowest of the ORIGIN heart's twelve neighbours in the shipped window.
        /// A shift shorter than this never takes a strut off the founding crystal's star.
        /// </summary>
        public const float OriginStarDepth = 0.4852f;

        /// <summary>
        /// The furthest the drift may carry the window, in edge lengths. Under
        /// <see cref="OriginStarDepth"/> with room for the lay margin, so the founding crystal
        /// keeps all twelve struts, and far under <see cref="TwelveCoordinatedDepth"/>.
        /// </summary>
        public const float MaxRadius = 0.4f;

        const int FaceCount = QuasicrystalLatticeData.WindowFaceCount;
        const float Support = (float)QuasicrystalLatticeData.WindowSupport;

        static readonly float[] Nx = new float[FaceCount];
        static readonly float[] Ny = new float[FaceCount];
        static readonly float[] Nz = new float[FaceCount];
        static readonly Vector3[] AxisPerp = new Vector3[QuasicrystalLatticeData.AxisCount];

        static QuasicrystalPhasonWindow()
        {
            for (int k = 0; k < FaceCount; k++)
            {
                var n = QuasicrystalLatticeData.WindowFaceNormal(k);
                Nx[k] = n.x;
                Ny[k] = n.y;
                Nz[k] = n.z;
            }
            for (int axis = 0; axis < AxisPerp.Length; axis++)
                AxisPerp[axis] = QuasicrystalLatticeData.PerpAxisUnit(axis);
        }

        /// <summary>
        /// How deep a perp image lies inside the window once the window's centre has moved to
        /// <paramref name="shift"/>: positive inside, negative outside, in edge lengths.
        /// </summary>
        public static float Margin(in Vector3 vertexPerp, in Vector3 shift)
        {
            float x = vertexPerp.x - shift.x;
            float y = vertexPerp.y - shift.y;
            float z = vertexPerp.z - shift.z;

            float furthest = 0f;
            for (int k = 0; k < FaceCount; k++)
            {
                float d = x * Nx[k] + y * Ny[k] + z * Nz[k];
                if (d < 0f) d = -d;
                if (d > furthest) furthest = d;
            }
            return Support - furthest;
        }

        /// <summary>
        /// A strut exists while BOTH its ends do, so its depth is its shallower end's. The plus
        /// end's image is the minus end's plus the strut's perp axis.
        /// </summary>
        public static float StrutMargin(in Vector3 minusEndPerp, int axis, in Vector3 shift)
        {
            float minus = Margin(minusEndPerp, shift);
            float plus = Margin(minusEndPerp + AxisPerp[axis], shift);
            return minus < plus ? minus : plus;
        }

        /// <summary>
        /// The fastest the path's point moves, in edge lengths per whole loop: the bound the
        /// drift divides its step by, so the window never moves further in one sweep than it is
        /// allowed to. The path is <see cref="QuasicrystalStarField.OffsetAt"/>'s closed
        /// Lissajous curve, whose axes each swing radius / sqrt(3).
        /// </summary>
        public static float PathSpeedBound(float radius, Vector3Int frequencies)
        {
            float turns = Mathf.Sqrt(frequencies.x * frequencies.x + frequencies.y * frequencies.y +
                                     frequencies.z * frequencies.z);
            return radius * 2f * Mathf.PI * turns * 0.57735027f;
        }
    }
}
