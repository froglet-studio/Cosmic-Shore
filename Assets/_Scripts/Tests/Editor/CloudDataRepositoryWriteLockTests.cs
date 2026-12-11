#if UNITY_EDITOR
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Core;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The two write guards on <see cref="CloudDataRepository{T}"/>: a record a NEWER build wrote is never uploaded
    /// over (this build would strip the fields it cannot read), and a save the cloud refuses on a stale write lock
    /// reloads, merges and saves again instead of overwriting another device's write.
    /// </summary>
    public class CloudDataRepositoryWriteLockTests
    {
        const string Key = "TEST_WRITE_LOCK_RECORD";

        class Record : ISchemaVersionedRecord
        {
            public const int CurrentSchemaVersion = 2;
            public int SchemaVersion = CurrentSchemaVersion;
            public List<string> Unlocked = new();
            int ISchemaVersionedRecord.StoredSchemaVersion => SchemaVersion;
            int ISchemaVersionedRecord.BuildSchemaVersion => CurrentSchemaVersion;
        }

        class UnionRepository : CloudDataRepository<Record>
        {
            public UnionRepository(ICloudSaveProvider provider) : base(provider) { }
            public override string CloudKey => Key;

            protected override void MergeOnConflict(Record local, Record cloud)
            {
                foreach (var id in cloud.Unlocked)
                    if (!local.Unlocked.Contains(id)) local.Unlocked.Add(id);
            }
        }

        /// <summary>A cloud with one key. <see cref="ConflictsLeft"/> refuses that many saves first.</summary>
        class FakeProvider : ICloudSaveProvider
        {
            public Record Stored;
            public int ConflictsLeft;
            public int Saves;

            public bool IsAvailable => true;

            public Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() =>
                Task.FromResult(Stored == null
                    ? new CloudLoadResult<T>(CloudLoadStatus.Missing)
                    : new CloudLoadResult<T>(CloudLoadStatus.Loaded, Copy(Stored) as T));

            public async Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() =>
                (await TryLoadAsync<T>(key, ct)).Data;

            public async Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class =>
                await TrySaveAsync(key, data, ct) == CloudSaveOutcome.Saved;

            public Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
            {
                if (ConflictsLeft > 0)
                {
                    ConflictsLeft--;
                    return Task.FromResult(CloudSaveOutcome.Conflict);
                }
                Saves++;
                Stored = Copy(data as Record);
                return Task.FromResult(CloudSaveOutcome.Saved);
            }

            public Task<bool> DeleteAsync(string key, CancellationToken ct = default)
            {
                Stored = null;
                return Task.FromResult(true);
            }

            static Record Copy(Record r) => new() { SchemaVersion = r.SchemaVersion, Unlocked = new List<string>(r.Unlocked) };
        }

        [SetUp, TearDown]
        public void ClearSnapshot() => LocalCloudDataCache.Clear(Key);

        [Test]
        public void RecordFromNewerBuild_IsNeverUploaded()
        {
            var cloud = new FakeProvider { Stored = new Record { SchemaVersion = Record.CurrentSchemaVersion + 1, Unlocked = { "a" } } };
            var repo = new UnionRepository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();

            repo.Data.Unlocked.Add("b");
            bool saved = repo.SaveAsync().GetAwaiter().GetResult();

            Assert.IsTrue(saved, "a newer record is not a failure to retry");
            Assert.AreEqual(0, cloud.Saves, "nothing may be written over a newer build's record");
            CollectionAssert.AreEqual(new[] { "a" }, cloud.Stored.Unlocked);
        }

        [Test]
        public void RecordFromThisBuild_Uploads()
        {
            var cloud = new FakeProvider { Stored = new Record { Unlocked = { "a" } } };
            var repo = new UnionRepository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();

            repo.Data.Unlocked.Add("b");
            Assert.IsTrue(repo.SaveAsync().GetAwaiter().GetResult());
            Assert.AreEqual(1, cloud.Saves);
            CollectionAssert.AreEqual(new[] { "a", "b" }, cloud.Stored.Unlocked);
        }

        [Test]
        public void Conflict_ReloadsMergesAndSavesBothDevicesWork()
        {
            var cloud = new FakeProvider { Stored = new Record { Unlocked = { "a" } } };
            var repo = new UnionRepository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();

            // Another device unlocked "c" after this one read the record.
            cloud.Stored.Unlocked.Add("c");
            cloud.ConflictsLeft = 1;
            var held = repo.Data;
            held.Unlocked.Add("b");

            Assert.IsTrue(repo.SaveAsync().GetAwaiter().GetResult());
            CollectionAssert.AreEquivalent(new[] { "a", "b", "c" }, cloud.Stored.Unlocked);
            Assert.AreSame(held, repo.Data, "a merge folds into the held record; callers keep their reference");
        }

        [Test]
        public void SecondConflict_StaysUnsavedForTheNextAttempt()
        {
            var cloud = new FakeProvider { Stored = new Record { Unlocked = { "a" } } };
            var repo = new UnionRepository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();

            cloud.ConflictsLeft = 2;
            Assert.IsFalse(repo.SaveAsync().GetAwaiter().GetResult());
            Assert.AreEqual(0, cloud.Saves);
        }

        [Test]
        public void ConflictWithNewerBuildsWrite_AdoptsItAndStopsWriting()
        {
            var cloud = new FakeProvider { Stored = new Record { Unlocked = { "a" } } };
            var repo = new UnionRepository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();

            cloud.Stored = new Record { SchemaVersion = Record.CurrentSchemaVersion + 1, Unlocked = { "z" } };
            cloud.ConflictsLeft = 1;
            repo.Data.Unlocked.Add("b");

            Assert.IsTrue(repo.SaveAsync().GetAwaiter().GetResult());
            Assert.AreEqual(0, cloud.Saves);
            CollectionAssert.AreEqual(new[] { "z" }, repo.Data.Unlocked);
        }
    }
}
#endif
