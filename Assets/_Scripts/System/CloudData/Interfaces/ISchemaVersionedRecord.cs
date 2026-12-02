namespace CosmicShore.Core
{
    /// <summary>
    /// A Cloud Save record that carries a schema version, so a build can tell a record written by a NEWER build from
    /// its own. <see cref="CloudDataRepository{T}"/> reads it after every load and refuses to upload over a newer
    /// record: an older build deserializes it, silently drops the fields it does not know, and would save the rest back.
    ///
    /// <para>Implement it EXPLICITLY (<c>int ISchemaVersionedRecord.StoredSchemaVersion =&gt; SchemaVersion;</c>).
    /// Newtonsoft serializes every public property, so a public implementation would add a field to the stored record;
    /// an explicit one is private to the type and never reaches the cloud.</para>
    /// </summary>
    public interface ISchemaVersionedRecord
    {
        /// <summary>The version the stored record says it was written with.</summary>
        int StoredSchemaVersion { get; }

        /// <summary>The newest version THIS build knows how to write.</summary>
        int BuildSchemaVersion { get; }
    }
}
