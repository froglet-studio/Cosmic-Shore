using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The icosahedral STAR FIELD of the quasicrystal flora (Docs/ECOSYSTEM.md 37.12): the
    /// three-dimensional counterpart of the light that ripples through a Penrose tiling,
    /// whose bright tiles gather into ten-pointed rosettes round the local ten-fold centres.
    ///
    /// <para><b>The field.</b> Six plane waves along the icosahedron's six five-fold axes - the
    /// same six axes the cut-and-project lattice is built on - with their phases set by ONE
    /// slow offset <c>u</c> in perp space:
    /// <c>I(x; u) = sum_j cos(pi a_j.x + pi b_j.(u + gamma))</c>. It runs from -6 to +6 and
    /// reaches +6 only where all six waves agree.</para>
    ///
    /// <para><b>It never needs the physical position.</b> At a lattice vertex
    /// <c>a_j.x = 2 n_j - b_j.w</c> with <c>w</c> the vertex's perp image, so the field
    /// collapses to <c>sum_j cos(pi b_j.(u - w))</c>. That is exact, not an approximation, and
    /// it is why the field is evaluated from perp coordinates alone: they are bounded, so
    /// float precision never degrades as the colony grows, and no colony frame is involved.
    /// Near a vertex it is <c>6 - pi^2 |u - w|^2</c> in every direction: a vertex is bright
    /// exactly when its perp image is close to <c>u</c>.</para>
    ///
    /// <para><b>Why the offset lives in perp space.</b> Six phases have six degrees of freedom.
    /// Three are physical translations, which slide the pattern off the lattice; the other
    /// three are this offset, which leaves the pattern on the lattice and changes WHICH
    /// vertices are its centres. At <c>u = 0</c> the brightest vertices are the plant hearts.</para>
    ///
    /// <para><b>Why a strut reads its ENDS, not its midpoint.</b> A rosette is every tile round
    /// a bright centre. Here the centres are vertices and the tiles round one are its struts,
    /// so a strut is as bright as the brighter of its two ends, and the struts round a bright
    /// vertex light together: an icosahedral star, twelve struts when the vertex is
    /// twelve-coordinated. Sampling the midpoint instead was measured and rejected - it
    /// lights the struts of a star unevenly, and at any moment under half of the lit struts
    /// belonged to a whole star, against 99% this way.</para>
    ///
    /// <para>Pure and deterministic: no state, no allocation, no Unity object.</para>
    /// </summary>
    public static class QuasicrystalStarField
    {
        /// <summary>The value at a vertex whose perp image is exactly the offset.</summary>
        public const float Peak = 6f;

        /// <summary>
        /// Beyond this offset radius the bright vertices stop being reliably twelve-coordinated,
        /// so their stars are partial. A path kept inside it shows whole stars (measured at the
        /// default thresholds: 99% of lit struts in a whole star at 0.3, 90% at 0.45).
        /// </summary>
        public const float FullStarRadius = 0.3f;

        // The six perp axes, flattened once so the sweep reads floats and not a 2D double table.
        static readonly float[] Bx = new float[QuasicrystalLatticeData.AxisCount];
        static readonly float[] By = new float[QuasicrystalLatticeData.AxisCount];
        static readonly float[] Bz = new float[QuasicrystalLatticeData.AxisCount];

        // b_j . b_axis, row per axis: how far each wave's phase moves from a strut's minus end to its plus end.
        static readonly float[] AxisStep = new float[QuasicrystalLatticeData.AxisCount * QuasicrystalLatticeData.AxisCount];

        static QuasicrystalStarField()
        {
            for (int j = 0; j < QuasicrystalLatticeData.AxisCount; j++)
            {
                var b = QuasicrystalLatticeData.PerpAxisUnit(j);
                Bx[j] = b.x;
                By[j] = b.y;
                Bz[j] = b.z;
            }

            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                for (int j = 0; j < QuasicrystalLatticeData.AxisCount; j++)
                    AxisStep[axis * QuasicrystalLatticeData.AxisCount + j] =
                        Bx[j] * Bx[axis] + By[j] * By[axis] + Bz[j] * Bz[axis];
        }

        /// <summary>
        /// The field at a lattice vertex. <paramref name="vertexPerp"/> is
        /// <see cref="QuasicrystalLatticeData.VertexPerp"/> (window-centred) and
        /// <paramref name="offset"/> the window-centred offset <c>u</c>. Six dot products and
        /// six cosines.
        /// </summary>
        public static float AtVertex(in Vector3 vertexPerp, in Vector3 offset) =>
            AtVertex(offset.x - vertexPerp.x, offset.y - vertexPerp.y, offset.z - vertexPerp.z);

        static float AtVertex(float dx, float dy, float dz)
        {
            float sum = 0f;
            for (int j = 0; j < QuasicrystalLatticeData.AxisCount; j++)
                sum += Mathf.Cos(Mathf.PI * (Bx[j] * dx + By[j] * dy + Bz[j] * dz));
            return sum;
        }

        /// <summary>
        /// The field a STRUT reads: the brighter of its two ends. <paramref name="minusEndPerp"/>
        /// is the perp image of the strut's minus end and <paramref name="axis"/> its edge axis
        /// 0..5; the plus end is one perp axis step away, so a strut carries one vector and
        /// one byte.
        ///
        /// <para>This is the sweep's inner loop, so its twelve cosines are the folded-parabola
        /// kind (<see cref="CosPi"/>, within 0.0011 each): the result is within
        /// <see cref="StrutTolerance"/> of the exact field, against thresholds that sit half a
        /// point apart.</para>
        /// </summary>
        public static float AtStrut(in Vector3 minusEndPerp, int axis, in Vector3 offset)
        {
            float dx = offset.x - minusEndPerp.x;
            float dy = offset.y - minusEndPerp.y;
            float dz = offset.z - minusEndPerp.z;
            int row = axis * QuasicrystalLatticeData.AxisCount;

            float minus = 0f, plus = 0f;
            for (int j = 0; j < QuasicrystalLatticeData.AxisCount; j++)
            {
                float phase = Bx[j] * dx + By[j] * dy + Bz[j] * dz;
                minus += CosPi(phase);
                plus += CosPi(phase - AxisStep[row + j]);
            }
            return minus > plus ? minus : plus;
        }

        /// <summary>How far <see cref="AtStrut"/> may sit from the exact field (six cosines, 0.0011 each).</summary>
        public const float StrutTolerance = 0.007f;

        /// <summary>
        /// <c>cos(pi x)</c> for any <paramref name="x"/>, within 0.0011: fold to one turn, then a
        /// parabola with one correction term. No table and no transcendental call.
        /// </summary>
        public static float CosPi(float x)
        {
            // cos(pi x) = sin(2 pi t) with t = x/2 + 1/4, folded into [-1/2, 1/2).
            float t = 0.5f * x + 0.25f;
            t -= Mathf.Floor(t + 0.5f);
            float y = 8f * t - 16f * t * (t < 0f ? -t : t);
            return 0.225f * (y * (y < 0f ? -y : y) - y) + y;
        }

        /// <summary>
        /// The same field written as plane waves in PHYSICAL space, at a physical point in
        /// edge units. Not used at runtime: it exists so a test can hold
        /// <see cref="AtVertex(in Vector3, in Vector3)"/> to the definition it is a shortcut for.
        /// </summary>
        public static double EvaluatePlaneWaves(in Vector3 physicalUnits, in Vector3 offset)
        {
            var gamma = QuasicrystalLatticeData.WindowOffset;
            double sum = 0.0;
            for (int j = 0; j < QuasicrystalLatticeData.AxisCount; j++)
            {
                var a = QuasicrystalLatticeData.AxisUnit(j);
                var b = QuasicrystalLatticeData.PerpAxisUnit(j);
                double phase = (double)a.x * physicalUnits.x + (double)a.y * physicalUnits.y +
                               (double)a.z * physicalUnits.z +
                               (double)b.x * (offset.x + gamma.x) + (double)b.y * (offset.y + gamma.y) +
                               (double)b.z * (offset.z + gamma.z);
                sum += System.Math.Cos(System.Math.PI * phase);
            }
            return sum;
        }

        /// <summary>
        /// The offset's path: a closed three-frequency Lissajous curve, exactly periodic in
        /// <paramref name="phase01"/> (integer frequencies), so the loop has no seam. With
        /// pairwise coprime frequencies the curve does not retrace itself inside one loop.
        /// Every point lies within <paramref name="radius"/> of the window centre: each
        /// component swings radius/sqrt(3), so the corner where all three peak is the bound.
        /// </summary>
        public static Vector3 OffsetAt(double phase01, float radius, Vector3Int frequencies, in Vector3 phaseShift)
        {
            const double tau = 2.0 * System.Math.PI;
            double turn = (phase01 - System.Math.Floor(phase01)) * tau;
            float amplitude = radius * 0.57735027f;
            return new Vector3(
                amplitude * (float)System.Math.Sin(frequencies.x * turn + phaseShift.x),
                amplitude * (float)System.Math.Sin(frequencies.y * turn + phaseShift.y),
                amplitude * (float)System.Math.Sin(frequencies.z * turn + phaseShift.z));
        }

        /// <summary>
        /// Whether a strut is armoured, with hysteresis: it arms at <paramref name="armAt"/> and
        /// stays armed until the field falls to <paramref name="dropAt"/>. Without the gap a
        /// strut sitting on the threshold would arm and drop on alternate sweeps.
        /// </summary>
        public static bool Armed(float field, bool armedNow, float armAt, float dropAt) =>
            armedNow ? field > dropAt : field >= armAt;
    }
}
