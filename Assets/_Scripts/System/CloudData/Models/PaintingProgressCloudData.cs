using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;

namespace CosmicShore.Core
{
    /// <summary>
    /// The fly-by-numbers painting COUNTERS (Cloud key PAINTING_PROGRESS, Backend Codex step 11, Shombith's call:
    /// "counters cloud, prisms local"): strokes done and times finished per painting, the same entries
    /// <see cref="PaintingProgressStore"/> keeps on the device. The painted prisms stay in the scene.
    /// </summary>
    [Serializable]
    public class PaintingProgressCloudData : ISchemaVersionedRecord
    {
        public const int CurrentSchemaVersion = 1;
        public int SchemaVersion = CurrentSchemaVersion;
        int ISchemaVersionedRecord.StoredSchemaVersion => SchemaVersion;
        int ISchemaVersionedRecord.BuildSchemaVersion => CurrentSchemaVersion;

        /// <summary>Painting id to its counters.</summary>
        public Dictionary<string, PaintingProgressStore.Entry> Paintings = new();

        /// <summary>UTC ticks of the device change this copy came from.</summary>
        public long ModifiedUtcTicks;
    }
}
