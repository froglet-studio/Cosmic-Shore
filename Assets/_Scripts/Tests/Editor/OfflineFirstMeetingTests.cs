#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What was done on a device nobody has signed in on must not replace what the account already holds when a pilot signs
    /// in there: the galaxy, the painting counters and the favourites, through the real stores and repositories against a
    /// cloud that is offline until the sign-in.
    /// </summary>
    public class OfflineFirstMeetingTests
    {
        const string GalaxyKey = "voyage.state.v1";
        const string GalaxyTicksKey = "voyage.state.modifiedUtcTicks";
        const string PaintingTicksKey = "CosmicShore.Paintings.ModifiedUtcTicks";
        const string FavoritesTicksKey = "CosmicShore.Favorites.ModifiedUtcTicks";
        const string ColorSetTicksKey = "CosmicShore.ColorSet.ModifiedUtcTicks";
        static readonly string[] Prefs = { GalaxyKey, GalaxyTicksKey, PaintingTicksKey, FavoritesTicksKey, ColorSetTicksKey };
        static readonly string[] Files = { "painting_progress.data", "game_favorites.data" };

        /// <summary>The account's own save: older than anything done in the test.</summary>
        const long AccountTicks = 1000;

        /// <summary>One account's records. Every load fails until <see cref="Online"/>.</summary>
        class Cloud : ICloudSaveProvider
        {
            public bool Online;
            public readonly Dictionary<string, object> Records = new();
            public int Saves;
            public bool IsAvailable => Online;

            public Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new()
            {
                if (!Online) return Task.FromResult(new CloudLoadResult<T>(CloudLoadStatus.Failed));
                return Task.FromResult(Records.TryGetValue(key, out var record)
                    ? new CloudLoadResult<T>(CloudLoadStatus.Loaded, (T)record)
                    : new CloudLoadResult<T>(CloudLoadStatus.Missing));
            }
            public Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() => Task.FromResult<T>(null);
            public Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class => Task.FromResult(true);
            public Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
            {
                if (!Online) return Task.FromResult(CloudSaveOutcome.Unavailable);
                Saves++;
                Records[key] = data;
                return Task.FromResult(CloudSaveOutcome.Saved);
            }
            public Task<bool> DeleteAsync(string key, CancellationToken ct = default) => Task.FromResult(true);
        }

        readonly Dictionary<string, string> _prefs = new();
        readonly Dictionary<string, byte[]> _files = new();
        readonly List<ICloudDataWriter> _repos = new();
        static readonly FieldInfo s_cacheRoot =
            typeof(LocalCloudDataCache).GetField("_rootPath", BindingFlags.Static | BindingFlags.NonPublic);
        object _cacheRootBefore;
        Cloud _cloud;

        static string PathOf(string file) => Application.persistentDataPath + "/" + file;

        static void ResetStatics(System.Type store) =>
            store.GetMethod("ResetStatics", BindingFlags.Static | BindingFlags.NonPublic).Invoke(null, null);

        static void ForgetMemory()
        {
            ResetStatics(typeof(VoyageStore));
            ResetStatics(typeof(PaintingProgressStore));
            ResetStatics(typeof(RoamingPreferences));
            ResetStatics(typeof(FavoriteSystem));
        }

        /// <summary>The person running this may have a galaxy of their own on this machine: everything touched is put back.</summary>
        [SetUp]
        public void FreshDevice()
        {
            foreach (var key in Prefs)
            {
                _prefs[key] = PlayerPrefs.HasKey(key) ? PlayerPrefs.GetString(key) : null;
                PlayerPrefs.DeleteKey(key);
            }
            foreach (var file in Files)
            {
                _files[file] = File.Exists(PathOf(file)) ? File.ReadAllBytes(PathOf(file)) : null;
                File.Delete(PathOf(file));
            }
            _cacheRootBefore = s_cacheRoot.GetValue(null);
            s_cacheRoot.SetValue(null, null);   // no local snapshots
            ForgetMemory();
            _cloud = new Cloud();
        }

        [TearDown]
        public void PutTheDeviceBack()
        {
            foreach (var repo in _repos) repo.ForgetPlayer();   // nothing left for a debounced save
            _repos.Clear();
            foreach (var pair in _prefs)
                if (pair.Value == null) PlayerPrefs.DeleteKey(pair.Key);
                else PlayerPrefs.SetString(pair.Key, pair.Value);
            PlayerPrefs.Save();
            foreach (var pair in _files)
                if (pair.Value == null) File.Delete(PathOf(pair.Key));
                else File.WriteAllBytes(PathOf(pair.Key), pair.Value);
            s_cacheRoot.SetValue(null, _cacheRootBefore);
            ForgetMemory();
        }

        T Loaded<T>(T repo) where T : ICloudDataWriter, ICloudDataReloadable
        {
            _repos.Add(repo);
            repo.ReconcileAsync().GetAwaiter().GetResult();
            return repo;
        }

        /// <summary>The network is back and the pilot signed in: what UGSDataService does to each repository.</summary>
        void SignIn<T>(T repo) where T : ICloudDataWriter, ICloudDataReloadable
        {
            _cloud.Online = true;
            repo.ReconcileAsync().GetAwaiter().GetResult();
        }

        static void Upload(ICloudDataWriter repo)
        {
            if (repo.IsDirty) repo.SaveAsync().GetAwaiter().GetResult();
        }

        static string GalaxyJson(int day, string home) => JsonUtility.ToJson(new VoyageState { Day = day, Home = home });

        VoyageCloudData AccountGalaxy() => (VoyageCloudData)_cloud.Records[UGSKeys.VoyageState];

        void GiveTheAccountAGalaxy() =>
            _cloud.Records[UGSKeys.VoyageState] =
                new VoyageCloudData { StateJson = GalaxyJson(40, "jade harbour"), ModifiedUtcTicks = AccountTicks };

        [Test]
        public void An_offline_voyage_never_replaces_the_pilots_galaxy_at_sign_in()
        {
            GiveTheAccountAGalaxy();
            var repo = Loaded(new VoyageRepository(_cloud));
            VoyageStore.AttachCloud(repo);
            VoyageStore.Save(new VoyageState { Day = 1, Home = "offline harbour" });

            SignIn(repo);
            VoyageStore.AttachCloud(repo);
            Upload(repo);

            Assert.That(VoyageStore.Load().Home, Is.EqualTo("jade harbour"));
            Assert.That(VoyageStore.Load().Day, Is.EqualTo(40));
            Assert.That(AccountGalaxy().StateJson, Does.Contain("jade harbour"));
            Assert.That(_cloud.Saves, Is.EqualTo(0), "the account's galaxy is not written at all");
        }

        [Test]
        public void An_offline_voyage_never_replaces_the_pilots_galaxy_at_a_later_launch()
        {
            GiveTheAccountAGalaxy();
            VoyageStore.AttachCloud(Loaded(new VoyageRepository(_cloud)));
            VoyageStore.Save(new VoyageState { Day = 1, Home = "offline harbour" });

            ForgetMemory();
            VoyageStore.AttachCloud(Loaded(new VoyageRepository(_cloud)));   // a second offline launch
            VoyageStore.Save(new VoyageState { Day = 2, Home = "offline harbour" });

            ForgetMemory();
            _cloud.Online = true;
            var repo = Loaded(new VoyageRepository(_cloud));
            VoyageStore.AttachCloud(repo);
            Upload(repo);

            Assert.That(VoyageStore.Load().Home, Is.EqualTo("jade harbour"));
            Assert.That(AccountGalaxy().StateJson, Does.Contain("jade harbour"));
        }

        [Test]
        public void A_failed_load_after_the_sign_in_does_not_let_the_next_voyage_replace_the_galaxy()
        {
            GiveTheAccountAGalaxy();
            var repo = Loaded(new VoyageRepository(_cloud));   // signed in, but this one load failed
            VoyageStore.AttachCloud(repo);
            _cloud.Online = true;
            for (int day = 1; day <= 2; day++)
            {
                VoyageStore.Save(new VoyageState { Day = day, Home = "offline harbour" });
                Upload(repo);
            }
            Assert.That(AccountGalaxy().StateJson, Does.Contain("jade harbour"));
        }

        [Test]
        public void A_new_account_keeps_the_offline_voyage()
        {
            var repo = Loaded(new VoyageRepository(_cloud));
            VoyageStore.AttachCloud(repo);
            VoyageStore.Save(new VoyageState { Day = 3, Home = "offline harbour" });

            SignIn(repo);
            VoyageStore.AttachCloud(repo);
            Upload(repo);

            Assert.That(VoyageStore.Load().Day, Is.EqualTo(3));
            Assert.That(AccountGalaxy().StateJson, Does.Contain("offline harbour"));
            Assert.That(AccountGalaxy().ModifiedUtcTicks, Is.GreaterThan(0));

            VoyageStore.Save(new VoyageState { Day = 4, Home = "offline harbour" });
            Upload(repo);
            Assert.That(AccountGalaxy().StateJson, Is.EqualTo(GalaxyJson(4, "offline harbour")), "and goes on roaming");
        }

        [Test]
        public void The_pilots_own_device_still_sends_what_it_flew_offline()
        {
            GiveTheAccountAGalaxy();
            _cloud.Online = true;
            VoyageStore.AttachCloud(Loaded(new VoyageRepository(_cloud)));   // met the account

            ForgetMemory();
            _cloud.Online = false;
            var repo = Loaded(new VoyageRepository(_cloud));
            VoyageStore.AttachCloud(repo);
            VoyageStore.Save(new VoyageState { Day = 41, Home = "jade harbour" });

            SignIn(repo);
            VoyageStore.AttachCloud(repo);
            Upload(repo);

            Assert.That(VoyageStore.Load().Day, Is.EqualTo(41));
            Assert.That(AccountGalaxy().StateJson, Is.EqualTo(GalaxyJson(41, "jade harbour")));
        }

        [Test]
        public void Offline_painting_joins_the_accounts_counters()
        {
            _cloud.Records[UGSKeys.PaintingProgress] = new PaintingProgressCloudData
            {
                ModifiedUtcTicks = AccountTicks,
                Paintings =
                {
                    ["wave"] = new() { strokesCompleted = 7, totalStrokes = 10, timesCompleted = 2 },
                    ["reef"] = new() { strokesCompleted = 5, totalStrokes = 5, timesCompleted = 1 },
                },
            };
            var repo = Loaded(new PaintingProgressRepository(_cloud));
            PaintingProgressStore.AttachCloud(repo);
            PaintingProgressStore.SetStrokesCompleted("wave", 1, 10);
            PaintingProgressStore.SetStrokesCompleted("moon", 3, 12);

            SignIn(repo);
            PaintingProgressStore.AttachCloud(repo);
            Upload(repo);

            var account = ((PaintingProgressCloudData)_cloud.Records[UGSKeys.PaintingProgress]).Paintings;
            Assert.That(account.Keys, Is.EquivalentTo(new[] { "wave", "reef", "moon" }));
            Assert.That(account["wave"].strokesCompleted, Is.EqualTo(7));
            Assert.That(account["wave"].timesCompleted, Is.EqualTo(2));
            Assert.That(PaintingProgressStore.IsFinished("reef"), Is.True);
            Assert.That(PaintingProgressStore.GetStrokesCompleted("moon", 12), Is.EqualTo(3));
        }

        [Test]
        public void Offline_favourites_join_the_accounts()
        {
            var modes = System.Enum.GetValues(typeof(GameModes)).Cast<GameModes>().Distinct().Take(2).ToArray();
            _cloud.Records[UGSKeys.PlayerSettings] = new PlayerSettingsCloudData
            {
                FavoriteModes = new List<int> { (int)modes[0] },
                FavoritesModifiedUtcTicks = AccountTicks,
            };
            var repo = Loaded(new PlayerSettingsRepository(_cloud));
            RoamingPreferences.Attach(repo);
            FavoriteSystem.ToggleFavorite(modes[1]);

            SignIn(repo);
            RoamingPreferences.Attach(repo);
            Upload(repo);

            Assert.That(FavoriteSystem.All(), Is.EquivalentTo(modes));
            Assert.That(((PlayerSettingsCloudData)_cloud.Records[UGSKeys.PlayerSettings]).FavoriteModes,
                Is.EquivalentTo(modes.Select(m => (int)m)));
        }

        [TestCase(0, false, true)]
        [TestCase(0, true, false)]    // the account answered: this change can be compared with it
        [TestCase(500, false, false)] // this device knows the account: newer wins, as before
        public void Only_a_device_that_never_met_an_account_waits(long localTicks, bool cloudAnswered, bool waits) =>
            Assert.That(RoamingRule.AwaitsFirstMeeting(localTicks, cloudAnswered), Is.EqualTo(waits));
    }
}
#endif
