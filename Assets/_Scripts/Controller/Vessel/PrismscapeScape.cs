using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A SCAPE is one laid structure: the prisms of one <see cref="Trail"/> container, or of one flora plant
    /// (<see cref="HealthPrism.LifeForm"/>). The Urchin's half-pipe and guided-flight rides read only their own scape,
    /// so a neighbouring plant or a passing wake never becomes part of the floor or the network.
    ///
    /// Also here: each scape's own SCALE (median prism size and spacing, which sizes the ride's reach), and the
    /// plant-wide ride dimension (lab round 3, "Route by the scape"): a plant rides as one thing, so a Space gyroid
    /// whose crowded prisms count as 3D one by one still rides as the surface it is.
    /// </summary>
    public static class PrismscapeScape
    {
        /// <summary>A scape's scale: its median prism extent and its median nearest-neighbour spacing.</summary>
        public readonly struct Scale
        {
            public readonly float MedianExtent;
            public readonly float Spacing;

            public Scale(float medianExtent, float spacing)
            {
                MedianExtent = medianExtent;
                Spacing = spacing;
            }

            /// <summary>The scape's reach for a ride: <paramref name="multiple"/> x the larger of a prism and two gaps.</summary>
            public float Reach(float multiple) => multiple * Mathf.Max(MedianExtent, 2f * Spacing);
        }

        /// <summary>The scape a prism belongs to: its Trail container, else its plant, else null (loose prisms).</summary>
        public static object KeyOf(Prism prism)
        {
            if (!prism) return null;
            if (prism.Trail != null) return prism.Trail;
            if (prism is HealthPrism hp && hp.LifeForm) return hp.LifeForm;
            return null;
        }

        /// <summary>True when <paramref name="prism"/> is live and belongs to the scape <paramref name="key"/>.</summary>
        public static bool InScape(Prism prism, object key) => prism && ReferenceEquals(KeyOf(prism), key);

        /// <summary>A prism's largest authored extent (TargetScale, so a block blooming in reads its full size).</summary>
        public static float ExtentOf(Prism prism)
        {
            Vector3 s = prism.TargetScale;
            if (s.x == 0f && s.y == 0f && s.z == 0f) s = prism.transform.lossyScale;
            return Mathf.Max(Mathf.Abs(s.x), Mathf.Max(Mathf.Abs(s.y), Mathf.Abs(s.z)));
        }

        const int SampleCap = 32;
        static readonly List<Prism> s_query = new(256);
        static readonly List<Prism> s_sample = new(SampleCap);
        static readonly List<float> s_values = new(SampleCap);

        /// <summary>
        /// Measure the scale of <paramref name="seed"/>'s scape from the prisms of it near the seed (at most 32,
        /// spread over what is in reach). Once per attach, never per frame. Main-thread only.
        /// </summary>
        public static Scale Measure(Prism seed)
        {
            float seedExtent = Mathf.Max(0.5f, ExtentOf(seed));
            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable) return new Scale(seedExtent, seedExtent);

            object key = KeyOf(seed);
            index.QuerySphere(seed.transform.position, Mathf.Max(12f, seedExtent * 8f), s_query);
            Sample(s_query, key, s_sample);
            if (s_sample.Count < 2) return new Scale(seedExtent, seedExtent);

            s_values.Clear();
            for (int i = 0; i < s_sample.Count; i++) s_values.Add(ExtentOf(s_sample[i]));
            float medianExtent = Median(s_values);

            s_values.Clear();
            for (int i = 0; i < s_sample.Count; i++)
            {
                Vector3 p = s_sample[i].transform.position;
                float best = float.MaxValue;
                for (int j = 0; j < s_query.Count; j++)
                {
                    var other = s_query[j];
                    if (!InScape(other, key) || other == s_sample[i]) continue;
                    float d = (other.transform.position - p).sqrMagnitude;
                    if (d > 1e-6f && d < best) best = d;
                }
                if (best < float.MaxValue) s_values.Add(Mathf.Sqrt(best));
            }
            float spacing = s_values.Count > 0 ? Median(s_values) : medianExtent;
            return new Scale(Mathf.Max(0.5f, medianExtent), Mathf.Max(0.5f, spacing));
        }

        /// <summary>Up to <see cref="SampleCap"/> prisms of the scape, strided evenly over the query so a large plant
        /// is sampled across what is in reach rather than at whichever end the index returned first.</summary>
        static void Sample(List<Prism> from, object key, List<Prism> into)
        {
            into.Clear();
            int inScape = 0;
            for (int i = 0; i < from.Count; i++) if (InScape(from[i], key)) inScape++;
            int stride = Mathf.Max(1, Mathf.CeilToInt(inScape / (float)SampleCap));
            int seen = 0;
            for (int i = 0; i < from.Count && into.Count < SampleCap; i++)
            {
                if (!InScape(from[i], key)) continue;
                if (seen++ % stride == 0) into.Add(from[i]);
            }
        }

        static float Median(List<float> values)
        {
            values.Sort();
            int n = values.Count;
            return n % 2 == 1 ? values[n / 2] : 0.5f * (values[n / 2 - 1] + values[n / 2]);
        }

        // ---- The plant-wide ride dimension ----

        const float RouteMemorySeconds = 2f;
        static readonly Dictionary<object, (PrismscapeDimension dim, float at)> s_routes = new();

        /// <summary>
        /// The dimension to RIDE <paramref name="prism"/> as. A trail prism and a layered plant keep
        /// <see cref="PrismscapeTopology.DimensionOf"/>'s answer (both are declared, not counted). Any other plant
        /// rides as the MAJORITY of its prisms near the contact, remembered for two seconds per plant, so one plant
        /// never splits into two different rides prism by prism. Loose prisms keep their own count.
        /// </summary>
        public static PrismscapeDimension RideDimensionOf(Prism prism)
        {
            if (!prism || prism.Trail != null || PrismscapeTopology.LayeredOwnerOf(prism) != null)
                return PrismscapeTopology.DimensionOf(prism);
            if (!(prism is HealthPrism hp) || !hp.LifeForm) return PrismscapeTopology.DimensionOf(prism);

            object key = hp.LifeForm;
            float now = Time.time;
            if (s_routes.TryGetValue(key, out var memo) && now - memo.at < RouteMemorySeconds) return memo.dim;

            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable) return PrismscapeTopology.DimensionOf(prism);

            index.QuerySphere(prism.transform.position, Mathf.Max(12f, ExtentOf(prism) * 6f), s_query);
            Sample(s_query, key, s_sample);
            int trail = 0, surface = 0, volume = 0;
            for (int i = 0; i < s_sample.Count; i++)
            {
                switch (PrismscapeTopology.DimensionOf(s_sample[i]))
                {
                    case PrismscapeDimension.Trail:   trail++;   break;
                    case PrismscapeDimension.Surface: surface++; break;
                    case PrismscapeDimension.Volume:  volume++;  break;
                }
            }

            PrismscapeDimension dim = PrismscapeDimension.Singleton;
            if (surface > 0 || volume > 0 || trail > 0)
                dim = volume > surface && volume >= trail ? PrismscapeDimension.Volume
                    : surface >= trail ? PrismscapeDimension.Surface
                    : PrismscapeDimension.Trail;

            if (s_routes.Count > 64) s_routes.Clear();
            s_routes[key] = (dim, now);
            return dim;
        }
    }
}
