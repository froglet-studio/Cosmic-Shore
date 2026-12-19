using System.Collections.Generic;
using CosmicShore.Gameplay;

namespace CosmicShore.Core
{
    /// <summary>Repository for the painting counters. Cloud key: "PAINTING_PROGRESS".</summary>
    public sealed class PaintingProgressRepository : CloudDataRepository<PaintingProgressCloudData>
    {
        public override string CloudKey => UGSKeys.PaintingProgress;

        public PaintingProgressRepository(ICloudSaveProvider provider) : base(provider) { }

        protected override void OnAfterLoad(PaintingProgressCloudData data) =>
            data.Paintings ??= new Dictionary<string, PaintingProgressStore.Entry>();

        /// <summary>Two devices painted at once: keep the further of each painting (<see cref="PaintingProgressStore.Merge"/>).</summary>
        protected override void MergeOnConflict(PaintingProgressCloudData local, PaintingProgressCloudData cloud)
        {
            PaintingProgressStore.Merge(local.Paintings, cloud.Paintings);
            if (cloud.ModifiedUtcTicks > local.ModifiedUtcTicks) local.ModifiedUtcTicks = cloud.ModifiedUtcTicks;
        }
    }
}
