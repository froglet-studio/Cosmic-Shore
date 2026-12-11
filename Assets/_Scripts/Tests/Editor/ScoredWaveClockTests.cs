#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;
using Refusals = CosmicShore.Gameplay.IntensityWiseLifeSpawner.ScoredWaveRefusals;
using Tally = CosmicShore.Gameplay.IntensityWiseLifeSpawner.ScoredWaveTally;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The opt-in scored wave clock (<see cref="SpawnProfileSO.UseScoredWaveClock"/>; Docs/ECOSYSTEM.md §13): its safe
    /// default, the setups it refuses, its start-roll rule, and its per-frame budget. Every helper tested here is the
    /// one the real clock calls.
    ///
    /// <para>These do NOT prove that a wave runs. A SOAP event does nothing outside Play, and timing, the claim
    /// snapshot, real births, one event per wave and the OFF path all need a running Cell. Those are editor Play
    /// checks in Docs/UNITY_VERIFICATION_CHECKLIST.md.</para>
    /// </summary>
    [TestFixture]
    public class ScoredWaveClockTests
    {
        // The setting's serialized name. A generator that turns the clock on must write exactly this.
        const string SettingName = "useScoredWaveClock";

        const string TadpolePath =
            "Assets/_SO_Assets/Cell Configs/Nucleus Rush Cell/Nucleus Rush Tadpole Fauna Config Data.asset";

        readonly List<Object> _created = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var created in _created)
                if (created) Object.DestroyImmediate(created);
            _created.Clear();
        }

        T Keep<T>(T created) where T : Object
        {
            _created.Add(created);
            return created;
        }

        static List<SpawnProfileSO> WithTheClockOn(IEnumerable<SpawnProfileSO> profiles) =>
            profiles.Where(p => p.UseScoredWaveClock).ToList();

        static List<SpawnProfileSO> EveryProfileAsset()
        {
            var profiles = new List<SpawnProfileSO>();
            foreach (string guid in AssetDatabase.FindAssets("t:" + nameof(SpawnProfileSO)))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var profile = AssetDatabase.LoadAssetAtPath<SpawnProfileSO>(path);
                Assert.IsTrue(profile, $"{path} did not load as a {nameof(SpawnProfileSO)}");
                profiles.Add(profile);
            }
            Assert.IsNotEmpty(profiles, "no spawn profile was found, so this would check nothing");
            return profiles;
        }

        /// <summary>A profile the clock accepts: full waves, no rings, no flora.</summary>
        SpawnProfileSO SupportedProfile()
        {
            var profile = Keep(ScriptableObject.CreateInstance<SpawnProfileSO>());
            profile.SeedFullWaveEveryTick = true;
            profile.HerbivoreSpawnPointCount = 0;
            profile.PredatorSpawnPointCount = 0;
            profile.SupportedFloras = new List<FloraConfigurationSO>();
            return profile;
        }

        static Refusals Find(SpawnProfileSO profile, bool isSatellite = false, bool hasSpecies = true) =>
            IntensityWiseLifeSpawner.FindScoredWaveRefusals(profile, isSatellite, hasSpecies);

        static string Describe(Refusals refusals) =>
            IntensityWiseLifeSpawner.DescribeScoredWaveRefusals(refusals);

        // ---- The setting ----

        [Test]
        public void ANewProfile_HasTheClockOff()
        {
            Assert.IsFalse(Keep(ScriptableObject.CreateInstance<SpawnProfileSO>()).UseScoredWaveClock);
        }

        [Test]
        public void EveryProfileAsset_HasTheClockOff()
        {
            // When a game first turns the clock on, replace this with an explicit profile-to-game list. Don't weaken it.
            var on = WithTheClockOn(EveryProfileAsset());
            Assert.IsEmpty(on, "the clock is on in: " + string.Join(", ", on.Select(p => AssetDatabase.GetAssetPath(p))));
        }

        [Test]
        public void TheProfileCheck_FindsACopyWithTheClockOn()
        {
            // The check above would pass on anything if it could not see a profile that is on.
            var copy = Keep(Object.Instantiate(EveryProfileAsset()[0]));
            var serialized = new SerializedObject(copy);
            var setting = serialized.FindProperty(SettingName);
            Assert.IsNotNull(setting, $"{nameof(SpawnProfileSO)} has no serialized '{SettingName}'");
            setting.boolValue = true;
            serialized.ApplyModifiedPropertiesWithoutUndo();

            CollectionAssert.AreEqual(new[] { copy }, WithTheClockOn(new[] { copy }));
        }

        // ---- Refusals ----

        [Test]
        public void ASupportedSetup_IsNotRefused()
        {
            Assert.AreEqual(Refusals.None, Find(SupportedProfile()));
        }

        [Test]
        public void WithoutFullWaves_IsRefused()
        {
            var profile = SupportedProfile();
            profile.SeedFullWaveEveryTick = false;
            Assert.AreEqual(Refusals.FullWavesOff, Find(profile));
        }

        [TestCase(1, 400f, false, TestName = "AHerbivoreRing_OfOnePoint_IsNotActive")]
        [TestCase(2, 0f, false, TestName = "AHerbivoreRing_WithNoRadius_IsNotActive")]
        [TestCase(2, 400f, true, TestName = "AHerbivoreRing_OfTwoPoints_IsRefused")]
        public void HerbivoreRing(int points, float radius, bool refused)
        {
            var profile = SupportedProfile();
            profile.HerbivoreSpawnPointCount = points;
            profile.HerbivoreSpawnRadius = radius;
            Assert.AreEqual(refused ? Refusals.SpawnRing : Refusals.None, Find(profile));
        }

        [TestCase(0, 600f, false, TestName = "APredatorRing_OfNoPoints_IsNotActive")]
        [TestCase(1, 0f, false, TestName = "APredatorRing_WithNoRadius_IsNotActive")]
        [TestCase(1, 600f, true, TestName = "APredatorRing_OfOnePoint_IsRefused")]
        public void PredatorRing(int points, float radius, bool refused)
        {
            var profile = SupportedProfile();
            profile.PredatorSpawnPointCount = points;
            profile.PredatorSpawnRadius = radius;
            Assert.AreEqual(refused ? Refusals.SpawnRing : Refusals.None, Find(profile));
        }

        [Test]
        public void AnyFloraEntry_IsRefused()
        {
            var profile = SupportedProfile();
            profile.SupportedFloras.Add(null);
            Assert.AreEqual(Refusals.Flora, Find(profile), "even an empty entry: a GO restart would repeat a flora batch");
        }

        [Test]
        public void ASatellite_AndNoSpecies_AreEachRefused()
        {
            Assert.AreEqual(Refusals.Satellite, Find(SupportedProfile(), isSatellite: true));
            Assert.AreEqual(Refusals.NoSpecies, Find(SupportedProfile(), hasSpecies: false));
        }

        [Test]
        public void EveryProblem_IsReportedTogether()
        {
            var profile = SupportedProfile();
            profile.SeedFullWaveEveryTick = false;
            profile.PredatorSpawnPointCount = 1;
            profile.PredatorSpawnRadius = 600f;
            profile.SupportedFloras.Add(null);

            var all = Find(profile, isSatellite: true, hasSpecies: false);
            string message = Describe(all);
            var seen = new HashSet<string>();
            foreach (Refusals refusal in Enum.GetValues(typeof(Refusals)))
            {
                if (refusal == Refusals.None) continue;
                Assert.AreEqual(refusal, all & refusal, $"{refusal} was not found");

                string reason = Describe(refusal);
                Assert.IsNotEmpty(reason, $"{refusal} has no text");
                Assert.IsTrue(seen.Add(reason), $"{refusal} repeats another reason's text");
                StringAssert.Contains(reason, message, $"{refusal} is missing from the combined message");
            }
        }

        [Test]
        public void TheFloraReason_SaysFloraIsNotStopped()
        {
            StringAssert.Contains("does NOT stop the flora", Describe(Refusals.Flora));
        }

        // ---- Species and start rolls ----

        [Test]
        public void ASpecies_NeedsAConfig_APrefab_AndAChanceAboveZero()
        {
            var tadpole = AssetDatabase.LoadAssetAtPath<FaunaConfigurationSO>(TadpolePath);
            Assert.IsTrue(tadpole, $"missing: {TadpolePath}");
            var species = Keep(Object.Instantiate(tadpole));
            Assert.IsTrue(species.FaunaPrefab, "the test species needs a real prefab");

            species.SpawnProbability = 0.01f;
            Assert.IsTrue(IntensityWiseLifeSpawner.CanHatchInScoredWave(species));

            species.SpawnProbability = 0f;
            Assert.IsFalse(IntensityWiseLifeSpawner.CanHatchInScoredWave(species), "a chance of 0 never hatches");

            species.SpawnProbability = 1f;
            species.FaunaPrefab = null;
            Assert.IsFalse(IntensityWiseLifeSpawner.CanHatchInScoredWave(species), "there is nothing to hatch");

            Assert.IsFalse(IntensityWiseLifeSpawner.CanHatchInScoredWave(null));
        }

        [TestCase(0.999f, true, TestName = "AChanceBelowOne_Rolls")]
        [TestCase(1f, false, TestName = "AChanceOfExactlyOne_NeverRolls")]
        [TestCase(1.5f, false, TestName = "AChanceAboveOne_NeverRolls")]
        public void StartRoll(float chance, bool rolls)
        {
            Assert.AreEqual(rolls, IntensityWiseLifeSpawner.NeedsScoredWaveStartRoll(chance));
        }

        // ---- The per-frame budget ----

        [Test]
        public void TheBudgetAndJitter_AreTheNumbersRandomUses()
        {
            // Pinned numbers. They can't notice RandomLifeSpawner changing: only comparing real hatches can.
            Assert.AreEqual(6, IntensityWiseLifeSpawner.ScoredWaveAttemptsPerFrame);
            Assert.AreEqual(150f, IntensityWiseLifeSpawner.ScoredWaveSpawnJitter);
        }

        [Test]
        public void SixAttempts_FillAFrame_AndTheNextFrameStartsEmpty()
        {
            var tally = new Tally();
            for (int i = 0; i < 6; i++)
            {
                Assert.IsFalse(tally.MustWait(i, 12, 0f, 0f), $"attempt {i} fits in the frame");
                tally.RecordAttempt(true);
            }
            Assert.IsTrue(tally.MustWait(6, 12, 0f, 0f), "the seventh attempt waits");

            tally.StartFrame();
            Assert.IsFalse(tally.MustWait(6, 12, 0f, 0f));
            Assert.AreEqual(6, tally.Born, "a new frame keeps the wave's births");
        }

        [Test]
        public void OneTally_SharesItsFrameAcrossSpecies()
        {
            var tally = new Tally();
            for (int i = 0; i < 4; i++) tally.RecordAttempt(true);

            // A second species starts again at attempt 0, but only two places are left in this frame.
            for (int i = 0; i < 2; i++)
            {
                Assert.IsFalse(tally.MustWait(i, 6, 0f, 0f));
                tally.RecordAttempt(true);
            }
            Assert.IsTrue(tally.MustWait(2, 6, 0f, 0f));
        }

        [Test]
        public void AFailedSpawn_UsesItsPlace_ButIsNotABirth()
        {
            var tally = new Tally();
            tally.RecordAttempt(true);
            for (int i = 0; i < 5; i++) tally.RecordAttempt(false);

            Assert.AreEqual(1, tally.Born);
            Assert.IsTrue(tally.MustWait(6, 12, 0f, 0f), "failed spawns still filled the frame");
        }

        [Test]
        public void AReleaseWindow_HoldsEachAttemptUntilItsShare()
        {
            var tally = new Tally();
            Assert.IsFalse(tally.MustWait(0, 40, 0f, 0.75f), "the first hatches at once");
            Assert.IsTrue(tally.MustWait(1, 40, 0f, 0.75f), "the second waits, even in an empty frame");
            Assert.IsFalse(tally.MustWait(19, 40, 0.375f, 0.75f), "twenty are due half way through");
            Assert.IsTrue(tally.MustWait(20, 40, 0.375f, 0.75f));
            Assert.IsFalse(tally.MustWait(39, 40, 0.75f, 0.75f), "all are due by the end");
            Assert.IsFalse(tally.MustWait(39, 40, 0f, 0f), "no window: all are due at once");
        }

        [Test]
        public void ADueAttempt_StillWaitsForAFullFrame()
        {
            var tally = new Tally();
            for (int i = 0; i < 6; i++) tally.RecordAttempt(true);
            Assert.IsTrue(tally.MustWait(6, 40, 0.75f, 0.75f));
        }
    }
}
#endif
