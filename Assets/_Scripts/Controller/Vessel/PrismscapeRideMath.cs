using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The pure formulas behind the Urchin's three prismscape rides (1D rail, 2D half-pipe, 3D guided flight), kept
    /// free of scene state so they can be tested on their own. Each one is the formula the Urchin Controls Lab
    /// (<c>Docs/Studios/UrchinControlsLab.html</c>, rounds 2-4) measured and Garrett chose; the lab names are given
    /// so the two can be compared line by line.
    /// </summary>
    public static class PrismscapeRideMath
    {
        /// <summary>Hermite smoothstep of <paramref name="x"/> from <paramref name="a"/> (0) to
        /// <paramref name="b"/> (1), clamped. The lab's <c>smooth01</c>.</summary>
        public static float SmoothStep01(float a, float b, float x)
        {
            if (Mathf.Approximately(a, b)) return x >= b ? 1f : 0f;
            float t = Mathf.Clamp01((x - a) / (b - a));
            return t * t * (3f - 2f * t);
        }

        /// <summary>
        /// Rail CARVE (lab <c>edgeMode</c> 1): this frame's roll round the rail, in radians, from where the nose points.
        /// Steering ACROSS the rail while moving rolls the rider round it toward the side the nose points to, so a
        /// held turn walks you over the prism's edge onto the next face. Strongest 22.5 degrees off the rail, nothing
        /// along it, and nothing past 45 degrees, so aiming wide (to look or shoot) never carves.
        /// </summary>
        /// <param name="forward">The hull's commanded forward.</param>
        /// <param name="axis">The rail's axis at the rider (either sign).</param>
        /// <param name="radial">The hull's up flattened across the rail (unit).</param>
        /// <param name="grind">The smoothed grind throttle; its size scales the carve, a parked rider carves nothing.</param>
        /// <param name="rateDegPerSec">Degrees round the rail per second at full effect.</param>
        public static float CarveRollRadians(Vector3 forward, Vector3 axis, Vector3 radial, float grind,
                                             float rateDegPerSec, float dt)
        {
            Vector3 circ = Vector3.Cross(axis, radial);
            float a = Vector3.Dot(forward, axis);
            float c = Vector3.Dot(forward, circ);
            float beta = Mathf.Atan2(Mathf.Abs(c), Mathf.Abs(a));
            if (beta >= Mathf.PI * 0.25f || c == 0f) return 0f;
            return rateDegPerSec * Mathf.Deg2Rad * dt * Mathf.Abs(grind) * Mathf.Sin(4f * beta) * Mathf.Sign(c);
        }

        /// <summary>
        /// The support (distance from centre to surface) of a box ROUNDED toward a pipe, along a unit direction whose
        /// components on the box's three axes are <paramref name="dirOnAxes"/>. <paramref name="cornerRound"/> 0 is the
        /// exact box (the shipped ride: a 3 x 3 rail holds you 1.5 u out on a face, 2.12 over an edge); 1 rounds the
        /// cross-section fully (the box shrunk by its smaller half-width, then grown back by a sphere of that radius),
        /// so rolling round the rail never bumps over a corner. Lab <c>cornerRound</c>.
        /// </summary>
        public static float RoundedBoxSupport(Vector3 half, Vector3 dirOnAxes, float cornerRound)
        {
            float rho = Mathf.Clamp01(cornerRound) * Mathf.Min(half.x, half.y);
            return Mathf.Max(0f, half.x - rho) * Mathf.Abs(dirOnAxes.x)
                 + Mathf.Max(0f, half.y - rho) * Mathf.Abs(dirOnAxes.y)
                 + Mathf.Max(0f, half.z - rho) * Mathf.Abs(dirOnAxes.z)
                 + rho;
        }

        /// <summary>
        /// Half-pipe: a faster top speed scales pull, push and grip by (top / reference)^2, so the same arcs are swung
        /// faster rather than flung wider (lab round 4, <c>gs</c>). Never below 1.
        /// </summary>
        public static float HalfPipeForceScale(float topSpeed, float referenceSpeed)
        {
            if (referenceSpeed <= 0f) return 1f;
            float r = Mathf.Max(1f, topSpeed / referenceSpeed);
            return r * r;
        }

        /// <summary>
        /// Guided flight: the throttle-target multiplier while the network carries you. At no guidance it is 1 (plain
        /// flight); at full guidance your speed is the terrain's. Lab round 4: <c>1 + (terrain / flightTop - 1) * s</c>.
        /// </summary>
        public static float GuidedSpeedFactor(float terrainSpeed, float flightTopSpeed, float guidance) =>
            flightTopSpeed <= 0f ? 1f : 1f + (terrainSpeed / flightTopSpeed - 1f) * Mathf.Clamp01(guidance);

        /// <summary>What a prism offers the network to fly along (lab <c>guideOf</c>).</summary>
        public enum GuideShape
        {
            /// <summary>Neither long nor thin: the network reads it through the bonds to its neighbours.</summary>
            Blob = 0,
            /// <summary>A strut: its longest axis is at least 3x its next. Fly along that axis.</summary>
            Line = 1,
            /// <summary>A plate: its thinnest axis is under 0.7x its next. Fly anywhere in its plane.</summary>
            Plane = 2,
        }

        /// <summary>
        /// Classify a prism by its scale (any sign) and pick the axis that matters: the long axis of a
        /// <see cref="GuideShape.Line"/>, the thin axis (the plane's normal) of a <see cref="GuideShape.Plane"/>.
        /// <paramref name="axisIndex"/> is 0, 1 or 2 for local x, y, z; it is -1 for a <see cref="GuideShape.Blob"/>.
        /// </summary>
        public static GuideShape ClassifyGuide(Vector3 scale, out int axisIndex)
        {
            float sx = Mathf.Abs(scale.x), sy = Mathf.Abs(scale.y), sz = Mathf.Abs(scale.z);
            int max = sx >= sy && sx >= sz ? 0 : sy >= sz ? 1 : 2;
            int min = sx < sy && sx < sz ? 0 : sy < sz ? 1 : 2;
            if (min == max) min = (max + 1) % 3;
            int mid = 3 - max - min;
            float smax = Component(scale, max), smid = Component(scale, mid), smin = Component(scale, min);

            if (smax > 3f * smid) { axisIndex = max; return GuideShape.Line; }
            if (smin < 0.7f * smid) { axisIndex = min; return GuideShape.Plane; }
            axisIndex = -1;
            return GuideShape.Blob;
        }

        static float Component(Vector3 v, int i) => Mathf.Abs(i == 0 ? v.x : i == 1 ? v.y : v.z);

        /// <summary>
        /// One prism's say in a guided-flight field: its weight by distance (<c>q^2</c>, 0 at the reach) times how
        /// close the course already is to the direction it offers (a smoothstep from the cone's edge to dead on).
        /// </summary>
        public static float GuideWeight(float distance, float reach, float alignment, float coneCos)
        {
            if (reach <= 0f) return 0f;
            float q = 1f - (distance / reach) * (distance / reach);
            if (q <= 0f) return 0f;
            return q * q * SmoothStep01(coneCos, 1f, alignment);
        }

        /// <summary>
        /// One prism's weight in the half-pipe floor (lab <c>hpField</c>): distance <c>q^2</c>, times soft gates that
        /// drop a plate crossing the floor square-on (<paramref name="normalAgreement"/> = |dot(its +Z, the floor's
        /// normal)|) and a sheet above you or far below you (<paramref name="heightAbove"/> = your height over its
        /// plane), so prisms fade in and out of the floor instead of popping.
        /// </summary>
        public static float FloorWeight(float distance, float reach, float normalAgreement, float heightAbove, float hover)
        {
            if (reach <= 0f) return 0f;
            float q = 1f - (distance / reach) * (distance / reach);
            if (q <= 0f) return 0f;
            float gate = SmoothStep01(0.3f, 0.6f, normalAgreement)
                       * SmoothStep01(-3f, -1f, heightAbove)
                       * (1f - SmoothStep01(hover + reach * 0.4f, hover + reach * 0.7f, heightAbove));
            return q * q * gate;
        }
    }
}
