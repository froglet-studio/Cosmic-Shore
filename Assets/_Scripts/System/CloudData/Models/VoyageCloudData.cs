using System;

namespace CosmicShore.Core
{
    /// <summary>
    /// The galaxy this account knows (Cloud key VOYAGE_STATE, Backend Codex step 11): a plain copy of what
    /// <see cref="VoyageStore"/> keeps on the device. The state is carried as its own JsonUtility text, the format the
    /// device store already reads, so no voyage field has to be re-described for Newtonsoft. Server-side voyage records
    /// (Docs/Voyages/VOYAGES.md §8) replace this later; until then the newer copy wins.
    /// </summary>
    [Serializable]
    public class VoyageCloudData : ISchemaVersionedRecord
    {
        public const int CurrentSchemaVersion = 1;
        public int SchemaVersion = CurrentSchemaVersion;
        int ISchemaVersionedRecord.StoredSchemaVersion => SchemaVersion;
        int ISchemaVersionedRecord.BuildSchemaVersion => CurrentSchemaVersion;

        /// <summary><c>JsonUtility.ToJson(VoyageState)</c>. Empty: this account has never voyaged.</summary>
        public string StateJson = "";

        /// <summary>UTC ticks of the device save this copy came from.</summary>
        public long ModifiedUtcTicks;
    }
}
