using System;
using System.Collections.Generic;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A scoped, opt-in THINNING of prism trail lays: inside a scope of stride N, every dense
    /// trail keeps only every Nth prism. The SHAPE survives - the strided points are a uniform
    /// subsample along the authored lay order, so a torus is still a torus and a helicoid still
    /// a helicoid - at 1/N the prisms, colliders, spatial-index entries and draw work.
    ///
    /// <para><b>This exists for the mode preview's flight arena and nothing else.</b> A preview
    /// is a taste of a world beside a menu that is still running; the real scene builds the real
    /// world. Default stride is 1 (no effect), the scope restores on dispose, and short trails
    /// (below <see cref="MinPointsToDecimate"/>) are never thinned - a 12-prism feature IS its
    /// twelve prisms, while a 400-prism ribbon reads the same at 200.</para>
    ///
    /// <para>This is "not creating mass", which the conserved-mass law permits - nothing here
    /// removes a prism that exists. Application point: <see cref="SpawnableBase.SpawnPrismTrail"/>
    /// strides its points BEFORE handing them to the trail builder, so streamed
    /// (<c>layAcrossFrames</c>) lays that outlive the scope were already thinned at call time.</para>
    /// </summary>
    public static class PrismLayDecimation
    {
        /// <summary>Trails shorter than this are laid in full - thinning small furniture
        /// changes what it IS rather than how dense it is.</summary>
        public const int MinPointsToDecimate = 25;

        static int _stride = 1;

        /// <summary>The stride currently in effect. 1 = lay everything (the default).</summary>
        public static int Stride => _stride;

        /// <summary>Enter a decimation scope: <c>using (PrismLayDecimation.At(2)) { ... }</c>.</summary>
        public static Scope At(int stride) => new(stride);

        public readonly struct Scope : IDisposable
        {
            readonly int _previous;

            public Scope(int stride)
            {
                _previous = _stride;
                _stride = Math.Max(1, stride);
            }

            public void Dispose() => _stride = _previous;
        }

        /// <summary>The points to actually lay under the current stride. Returns the input
        /// array untouched when no thinning applies.</summary>
        public static SpawnPoint[] Apply(SpawnPoint[] points)
        {
            if (_stride <= 1 || points == null || points.Length < MinPointsToDecimate)
                return points;

            int count = (points.Length + _stride - 1) / _stride;
            var strided = new SpawnPoint[count];
            for (int i = 0; i < count; i++)
                strided[i] = points[i * _stride];
            return strided;
        }

        /// <summary>
        /// The lays to actually build under the current stride — the
        /// <see cref="CellEnvironmentSpawnableBase"/> twin of the array overload, because that
        /// family lays through <c>PrismTrailBuilder</c> with a <see cref="PrismLay"/> list and
        /// never touches <c>SpawnPrismTrail</c> (which is how every authored world — the Cleave
        /// cage, Atlantis, the freestyle seven — silently built at FULL density in previews while
        /// the stride only reached track structures). Returns the INPUT list untouched when no
        /// thinning applies; when it does, returns a strided COPY — the cached list is also
        /// sampled by the miniature builder and the planting model, which must see the full
        /// authored shape.
        /// </summary>
        public static List<PrismLay> Apply(List<PrismLay> lays)
        {
            if (_stride <= 1 || lays == null || lays.Count < MinPointsToDecimate)
                return lays;

            return Every(lays, _stride);
        }

        /// <summary>The prisms of the heaviest world a scope is sized for (Caldera and Medusae times 4 are 41-44k): at
        /// stride N a world is meant to cost at most this many over N.</summary>
        public const int HeaviestWorld = 44000;

        /// <summary>The thinning a world of <paramref name="count"/> prisms needs to cost no more than the heaviest world
        /// does at <paramref name="stride"/>: 1 (laid whole) for a world already that light, never more than the stride.</summary>
        public static int StrideFor(int count, int stride)
        {
            if (stride <= 1 || count <= 0) return 1;
            long needed = ((long)count * stride + HeaviestWorld - 1) / HeaviestWorld;
            return (int)Math.Min(stride, Math.Max(1L, needed));
        }

        /// <summary><see cref="Apply(List{PrismLay})"/> for a world whose figure is drawn prism by prism, where a strided
        /// copy is a scatter of dots: it is thinned only as far as <see cref="StrideFor"/> asks.</summary>
        public static List<PrismLay> ApplyWithinBudget(List<PrismLay> lays)
        {
            if (lays == null) return null;
            int stride = StrideFor(lays.Count, _stride);
            return stride <= 1 || lays.Count < MinPointsToDecimate ? lays : Every(lays, stride);
        }

        static List<PrismLay> Every(List<PrismLay> lays, int stride)
        {
            int count = (lays.Count + stride - 1) / stride;
            var strided = new List<PrismLay>(count);
            for (int i = 0; i < count; i++)
                strided.Add(lays[i * stride]);
            return strided;
        }
    }
}
