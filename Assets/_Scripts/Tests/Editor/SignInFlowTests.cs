#if UNITY_EDITOR
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using Unity.Services.Authentication;
using Unity.Services.Core;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The decisions of the sign-in at launch: who signs in without being asked, when the game starts offline instead of
    /// asking, which names count as "not chosen yet", what a refused sign-in tells the player, and that one player's
    /// records never stay in memory for the next.
    /// </summary>
    public class SignInFlowTests
    {
        [TestCase(false, false, false, false)]   // a new player, or one who signed out: the sign-in window asks
        [TestCase(true, false, false, true)]     // a saved session resumes on its own
        [TestCase(false, true, false, true)]     // Steam, Game Center, Play Games
        [TestCase(false, false, true, true)]     // an automatic multiplayer run has nobody to ask
        public void The_boot_signs_in_only_when_there_is_nobody_to_ask(bool saved, bool platform, bool unattended, bool signsIn) =>
            Assert.That(AuthenticationServiceFacade.BootSignsIn(saved, platform, unattended), Is.EqualTo(signsIn));

        [TestCase(false, false, false, false)]   // online with no saved session: ask
        [TestCase(true, false, false, true)]     // chose offline
        [TestCase(false, true, false, true)]     // no network
        [TestCase(false, false, true, true)]     // the saved session could not be restored
        public void Without_a_session_the_game_starts_offline_when_asking_cannot_work(
            bool preferred, bool deviceOffline, bool notRestored, bool offline) =>
            Assert.That(AuthenticationSceneController.StartsOfflineWithoutSession(preferred, deviceOffline, notRestored),
                Is.EqualTo(offline));

        [TestCase(null, true)]
        [TestCase("", true)]
        [TestCase("Pilot1234", true)]
        [TestCase("Pilot Jane", false)]
        [TestCase("PilotJane", false)]
        [TestCase("Pilot12", false)]
        [TestCase("Pilot12345", false)]
        [TestCase("Pilot_123", false)]
        [TestCase("Nova", false)]
        public void Only_a_generated_name_asks_for_a_name_again(string name, bool unchosen) =>
            Assert.That(PlayerDataService.IsUnchosenDisplayName(name), Is.EqualTo(unchosen));

        [Test]
        public void A_service_problem_does_not_blame_the_password()
        {
            var words = ScriptableObject.CreateInstance<PasswordSignInConfigSO>();
            string LineFor(int code) =>
                UgsPasswordAccount.LineFor(UgsPasswordAccount.Action.SignIn, new RequestFailedException(code, "test"), words);

            Assert.That(LineFor(CommonErrorCodes.TransportError), Is.EqualTo(words.OfflineLine));
            Assert.That(LineFor(CommonErrorCodes.Timeout), Is.EqualTo(words.ServiceBusyLine));
            Assert.That(LineFor(CommonErrorCodes.ServiceUnavailable), Is.EqualTo(words.ServiceBusyLine));
            Assert.That(LineFor(CommonErrorCodes.TooManyRequests), Is.EqualTo(words.ServiceBusyLine));
            Assert.That(LineFor(AuthenticationErrorCodes.ClientInvalidUserState), Is.EqualTo(words.ServiceBusyLine));
            Assert.That(LineFor(AuthenticationErrorCodes.InvalidParameters), Is.EqualTo(words.SignInFailedLine));
            Assert.That(LineFor(CommonErrorCodes.Unknown), Is.EqualTo(words.SignInFailedLine));
            Object.DestroyImmediate(words);
        }

        class Record { public List<string> Unlocked = new(); }

        class Repository : CloudDataRepository<Record>
        {
            public Repository(ICloudSaveProvider provider, float debounceSecs = 1.5f) : base(provider, debounceSecs) { }
            public override string CloudKey => "TEST_SIGN_IN_FLOW_RECORD";
        }

        /// <summary>A cloud that answers "no such key" and counts what is uploaded.</summary>
        class EmptyCloud : ICloudSaveProvider
        {
            public int Saves;
            public bool IsAvailable => true;
            public Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() =>
                Task.FromResult(new CloudLoadResult<T>(CloudLoadStatus.Missing));
            public Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() => Task.FromResult<T>(null);
            public Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
            {
                Saves++;
                return Task.FromResult(true);
            }
            public Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
            {
                Saves++;
                return Task.FromResult(CloudSaveOutcome.Saved);
            }
            public Task<bool> DeleteAsync(string key, CancellationToken ct = default) => Task.FromResult(true);
        }

        [Test]
        public void Another_player_does_not_inherit_what_the_last_one_held()
        {
            LocalCloudDataCache.Clear("TEST_SIGN_IN_FLOW_RECORD");
            var cloud = new EmptyCloud();
            var repo = new Repository(cloud);
            repo.LoadAsync().GetAwaiter().GetResult();
            repo.Data.Unlocked.Add("bought by the last player");
            repo.MarkDirty();

            repo.ForgetPlayer();
            Assert.That(repo.IsDirty, Is.False, "the last player's change must not be saved into the next account");
            Assert.That(repo.IsLoaded, Is.False);

            repo.LoadAsync().GetAwaiter().GetResult();
            Assert.That(repo.Data.Unlocked, Is.Empty);
            Assert.That(cloud.Saves, Is.EqualTo(0));
        }

        /// <summary>A cloud with no connection until <see cref="Online"/>; it can hold its next answer back until the test
        /// gives it.</summary>
        class LateCloud : ICloudSaveProvider
        {
            public bool Online;
            public Record Stored;
            public TaskCompletionSource<bool> HoldLoad, HoldSave;
            public bool IsAvailable => Online;
            public async Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new()
            {
                if (!Online) return new CloudLoadResult<T>(CloudLoadStatus.Failed);
                var answer = Stored as T;
                if (HoldLoad != null) await HoldLoad.Task;
                return new CloudLoadResult<T>(answer != null ? CloudLoadStatus.Loaded : CloudLoadStatus.Missing, answer);
            }
            public Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new() => Task.FromResult<T>(null);
            public async Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class =>
                await TrySaveAsync(key, data, ct) == CloudSaveOutcome.Saved;
            public async Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class
            {
                if (HoldSave != null) await HoldSave.Task;
                return CloudSaveOutcome.Unavailable;
            }
            public Task<bool> DeleteAsync(string key, CancellationToken ct = default) => Task.FromResult(true);
        }

        static Repository StartedOffline(LateCloud cloud)
        {
            LocalCloudDataCache.Clear("TEST_SIGN_IN_FLOW_RECORD");
            var repo = new Repository(cloud, 60f);
            repo.LoadAsync().GetAwaiter().GetResult();
            repo.Data.Unlocked.Add("stand-in");
            repo.MarkDirty();
            return repo;
        }

        [Test]
        public void A_late_sign_in_replaces_the_offline_stand_in_at_once()
        {
            var cloud = new LateCloud { Stored = new Record { Unlocked = { "the pilot's own" } } };
            var repo = StartedOffline(cloud);
            Assert.That(repo.CloudAnswerPending, Is.True);

            cloud.Online = true;
            repo.ReconcileAsync().GetAwaiter().GetResult();

            Assert.That(repo.Data.Unlocked, Is.EqualTo(new[] { "the pilot's own" }));
            Assert.That(repo.CloudAnswerPending, Is.False);
            Assert.That(repo.IsDirty, Is.False, "nothing of the stand-in is left to upload");
        }

        [Test]
        public void A_late_sign_in_to_a_new_account_keeps_what_was_done_offline()
        {
            var cloud = new LateCloud();
            var repo = StartedOffline(cloud);

            cloud.Online = true;
            repo.ReconcileAsync().GetAwaiter().GetResult();

            Assert.That(repo.Data.Unlocked, Is.EqualTo(new[] { "stand-in" }));
            Assert.That(repo.CloudAnswerPending, Is.False);
            Assert.That(repo.IsDirty, Is.True, "the save loop still has to upload it");
        }

        [Test]
        public void An_answer_meant_for_the_last_player_is_dropped()
        {
            var cloud = new LateCloud { Online = true, Stored = new Record { Unlocked = { "the last player's" } }, HoldLoad = new() };
            var repo = new Repository(cloud);
            var load = repo.LoadAsync();

            repo.ForgetPlayer();
            cloud.HoldLoad.SetResult(true);
            Assert.That(load.IsCompleted, Is.True);
            Assert.That(repo.Data.Unlocked, Is.Empty);
            Assert.That(repo.IsLoaded, Is.False);
        }

        [Test]
        public void A_save_that_failed_for_the_last_player_is_not_retried_for_the_next()
        {
            LocalCloudDataCache.Clear("TEST_SIGN_IN_FLOW_RECORD");
            var cloud = new LateCloud { Online = true, HoldSave = new() };
            var repo = new Repository(cloud, 0f);
            repo.MarkDirty();
            Assert.That(repo.IsDirty, Is.False, "the save is on its way");

            repo.ForgetPlayer();
            cloud.HoldSave.SetResult(true);
            Assert.That(repo.IsDirty, Is.False);
        }
    }
}
#endif
