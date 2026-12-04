#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Haul (the Thresher's Mass game, HAUL.md): the field's ladder, the scoring rule and the AI ladders. The field is
    /// laid on every peer from the intensity alone on Chum's reef geometry; the score is a live stock (VolumeRemaining),
    /// so the rule is decided only by the clock.
    /// </summary>
    [TestFixture]
    public class HaulTests
    {
        readonly List<Object> _owned = new();
        T Track<T>(T o) where T : Object { _owned.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _owned) if (o) Object.DestroyImmediate(o);
            _owned.Clear();
        }

        HaulScoringRuleSO MakeRule()
        {
            var rule = Track(ScriptableObject.CreateInstance<HaulScoringRuleSO>());
            typeof(ScoringRuleSO).GetField("metric", System.Reflection.BindingFlags.Instance |
                                                     System.Reflection.BindingFlags.NonPublic)
                                 .SetValue(rule, ScoringMetric.VolumeRemaining);
            typeof(ScoringRuleSO).GetField("golfRules", System.Reflection.BindingFlags.Instance |
                                                        System.Reflection.BindingFlags.NonPublic)
                                 .SetValue(rule, false);
            return rule;
        }

        GameDataSO MakeMatch(int domainCount, params (string name, Domains domain, float volume, int stolen)[] pilots)
        {
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            gameData.RequestedDomainCount = domainCount;
            foreach (var (name, domain, volume, stolen) in pilots)
                gameData.RoundStatsList.Add(new FakeStats
                    { Name = name, Domain = domain, VolumeRemaining = volume, PrismStolen = stolen });
            return gameData;
        }

        [Test]
        public void Rule_NeverEndsTheRoundEarly()
        {
            var rule = MakeRule();
            var match = MakeMatch(2, ("A", Domains.Jade, 1e9f, 9), ("B", Domains.Ruby, 0f, 0));
            Assert.IsFalse(rule.IsObjectiveReached(match, out var winner), "a live stock is decided by the clock");
            Assert.AreEqual(Domains.Blue, winner);
        }

        [Test]
        public void Rule_MostVolumeStanding_Wins_SummedByDomain()
        {
            var rule = MakeRule();
            var match = MakeMatch(2, ("A", Domains.Jade, 400f, 1), ("B", Domains.Jade, 400f, 1), ("C", Domains.Ruby, 700f, 1));
            Assert.AreEqual(Domains.Jade, rule.ResolveWinner(match), "two pilots' 800 beats one pilot's 700");
        }

        [Test]
        public void Rule_Results_ReadTheAuthoredTemplates()
        {
            var rule = MakeRule();
            var match = MakeMatch(2, ("A", Domains.Jade, 900f, 150), ("B", Domains.Ruby, 300f, 50));
            rule.AssignScores(match, Domains.Jade, 90f);
            Assert.AreEqual(900f, match.RoundStatsList[0].Score, 1e-3f);
            var rows = rule.BuildResults(match);
            Assert.AreEqual("A", rows[0].Name);
            Assert.AreEqual("900 Volume", rows[0].ScoreText);
            Assert.AreEqual("150 stolen", rows[0].Secondary);
            Assert.AreEqual("50 stolen", rows[1].Secondary);
        }

        [Test]
        public void Field_GrowsEveryRung_AndOnlyTheTopRungsCarryTheRind()
        {
            int last = 0;
            for (int i = 1; i <= 4; i++)
            {
                int total = HaulField.TotalPrisms(HaulField.ForIntensity(i));
                Assert.Greater(total, last, $"I{i} lays more field than the rung below");
                Assert.Less(total, 3500, $"I{i} stays under the collider budget");
                last = total;
            }
            Assert.IsFalse(HaulField.ForIntensity(2).Rind);
            Assert.IsTrue(HaulField.ForIntensity(3).Rind && HaulField.ForIntensity(4).Rind);
        }

        [Test]
        public void Field_LaysTheCountedPrisms_BetweenNucleusAndMembrane()
        {
            var pieces = new List<HaulField.Piece>();
            for (int i = 1; i <= 4; i++)
            {
                HaulField.Lay(i, 392f, 1200f, pieces);
                Assert.AreEqual(HaulField.TotalPrisms(HaulField.ForIntensity(i)), pieces.Count, $"I{i}");
                foreach (var p in pieces)
                {
                    Assert.Greater(p.Position.magnitude, 392f, $"I{i}: a hoop prism inside the nucleus");
                    Assert.Less(p.Position.magnitude, 1200f, $"I{i}: a hoop prism outside the membrane");
                }
            }
        }

        [Test]
        public void Hoop_IsFlatRings_RoundItsAxle_AndOnlyTheInnerRingIsShielded()
        {
            var pieces = new List<HaulField.Piece>();
            for (int i = 1; i <= 4; i++)
            {
                var rung = HaulField.ForIntensity(i);
                HaulField.Lay(i, 392f, 1200f, pieces);
                foreach (var p in pieces)
                {
                    var hoop = HaulField.HoopAt(rung, p.Hoop, 392f, 1200f);
                    Vector3 to = p.Position - hoop.Centre;
                    Assert.AreEqual(0f, Vector3.Dot(to, hoop.Axis), 0.05f, $"I{i}: a prism off its hoop's plane");
                    Assert.AreEqual(HaulField.RingRadius(p.Ring), to.magnitude, 0.05f, $"I{i}: a prism off its ring");
                    Assert.AreEqual(rung.Rind && p.Ring == 0, p.Shielded, $"I{i}: the rind is the inner ring and only it");
                }
            }
        }

        [Test]
        public void Rings_AreFartherApartThanTheBallReaches_SoABallOnOneRingNeverTouchesTheNext()
        {
            // The ball takes a prism within its radius (3.1 u, ThresherConfig ballR 17 x 70 / 380) plus half the cube's
            // diagonal. Negative control: rings 9 u apart would sit inside that reach.
            float ballReach = 3.2f + 0.5f * HaulField.PrismSize * Mathf.Sqrt(3f);
            Assert.Greater(HaulField.RingSpacing, ballReach);
            Assert.Less(9f, ballReach, "the control: a 9 u spacing would let one lap take two rings");
            Assert.AreEqual(HaulField.RingSpacing, HaulField.RingRadius(1) - HaulField.RingRadius(0), 1e-4f);
        }

        [Test]
        public void Lap_IsInsideItsRing_ByTheWinchReach_AndWiderThanTheHullsTightestTurn()
        {
            // 125 u/s at 120 deg/s is a 60 u circle (Thresher.prefab): the first ring's lap must leave turn to spare.
            const float tightest = 125f / (120f * Mathf.Deg2Rad);
            for (int ring = 0; ring < 3; ring++)
            {
                Assert.AreEqual(HaulField.RingRadius(ring) - HaulField.WinchReach, HaulField.LapRadius(ring), 1e-4f);
                Assert.Greater(HaulField.LapRadius(ring), tightest * 1.3f, $"ring {ring}");
            }
        }

        [Test]
        public void Hoops_DoNotOverlap_AndFaceTheCore()
        {
            for (int i = 1; i <= 4; i++)
            {
                var rung = HaulField.ForIntensity(i);
                float reach = HaulField.RingRadius(rung.Rings - 1) + HaulField.PrismSize;
                for (int a = 0; a < rung.HoopCount; a++)
                {
                    var hoopA = HaulField.HoopAt(rung, a, 392f, 1200f);
                    Assert.AreEqual(1f, Vector3.Dot(hoopA.Axis, hoopA.Centre.normalized), 1e-3f, $"I{i}: hoop {a}'s axle");
                    for (int b = a + 1; b < rung.HoopCount; b++)
                    {
                        var hoopB = HaulField.HoopAt(rung, b, 392f, 1200f);
                        Assert.Greater((hoopA.Centre - hoopB.Centre).magnitude, 2f * reach + 60f, $"I{i}: hoops {a} and {b}");
                    }
                }
            }
        }

        [Test]
        public void LapPoint_HoldsTheHullOnTheLap_AndPullsItBackWhenItDrifts()
        {
            var hoop = new HaulField.Hoop(new Vector3(10f, 20f, 30f), Vector3.up);
            var go = Track(new GameObject("hull"));
            float lap = HaulField.LapRadius(0);

            // On the lap, heading round it: the point is ahead, in the hoop's plane, and outside the lap by the lead's
            // cosine (a hull steered at a point on its own circle settles inside it).
            go.transform.position = hoop.Centre + Vector3.right * lap;
            go.transform.rotation = Quaternion.LookRotation(Vector3.forward, Vector3.up);
            Vector3 on = HaulHauler.LapPoint(go.transform, hoop, lap, 40f) - hoop.Centre;
            Assert.AreEqual(0f, on.y, 1e-3f, "in the hoop's plane");
            Assert.Greater(Vector3.Dot(on, Vector3.forward), 0f, "ahead of the hull, the way it is flying");
            Assert.AreEqual(lap / Mathf.Cos(40f * Mathf.Deg2Rad), on.magnitude, 0.01f);

            // Inside the lap by 20 u: the point moves out, to pull the hull back. Outside by 20: it moves in.
            go.transform.position = hoop.Centre + Vector3.right * (lap - 20f);
            float inside = (HaulHauler.LapPoint(go.transform, hoop, lap, 40f) - hoop.Centre).magnitude;
            go.transform.position = hoop.Centre + Vector3.right * (lap + 20f);
            float outside = (HaulHauler.LapPoint(go.transform, hoop, lap, 40f) - hoop.Centre).magnitude;
            Assert.Greater(inside, on.magnitude);
            Assert.Less(outside, on.magnitude);

            // Flying the other way round, the point leads the other way.
            go.transform.position = hoop.Centre + Vector3.right * lap;
            go.transform.rotation = Quaternion.LookRotation(Vector3.back, Vector3.up);
            Vector3 back = HaulHauler.LapPoint(go.transform, hoop, lap, 40f) - hoop.Centre;
            Assert.Less(Vector3.Dot(back, Vector3.forward), 0f);
        }

        [Test]
        public void Settings_AiLadders_ReadByDifficulty()
        {
            var settings = Track(ScriptableObject.CreateInstance<HaulSettingsSO>());
            Assert.AreEqual(1f, HaulSettingsSO.Rung(settings.aiRaidDeficitFraction, (int)AIDifficulty.Easy),
                "Easy never raids");
            Assert.Less(HaulSettingsSO.Rung(settings.aiRetargetSeconds, (int)AIDifficulty.Legendary),
                        HaulSettingsSO.Rung(settings.aiRetargetSeconds, (int)AIDifficulty.Easy));
            Assert.Less(HaulSettingsSO.Rung(settings.aiRaidDeficitFraction, (int)AIDifficulty.Legendary),
                        HaulSettingsSO.Rung(settings.aiRaidDeficitFraction, (int)AIDifficulty.Medium));
            Assert.Less(HaulSettingsSO.Rung(settings.aiLapError, (int)AIDifficulty.Legendary),
                        HaulSettingsSO.Rung(settings.aiLapError, (int)AIDifficulty.Easy), "a better pilot holds a truer lap");
            Assert.AreEqual(0f, HaulSettingsSO.Rung(null, 2));
        }

        private sealed class FakeStats : IRoundStats
        {
        // The interface, stubbed (copied from RegattaTeamPlayTests). Only Name, Domain,
        // HostileVolumeDestroyed and FusesBeaten are read by the rules under test; the rest
        // exist so the stub compiles.
        public string Name { get; set; }
        public Domains Domain { get; set; }
        public float Score { get; set; }
        public int BlocksCreated { get; set; }
        public int BlocksDestroyed { get; set; }
        public int BlocksRestored { get; set; }
        public int PrismStolen { get; set; }
        public int PrismsRemaining { get; set; }
        public int FriendlyPrismsDestroyed { get; set; }
        public int HostilePrismsDestroyed { get; set; }
        public float VolumeCreated { get; set; }
        public float TotalVolumeDestroyed { get; set; }
        public float VolumeRestored { get; set; }
        public float VolumeStolen { get; set; }
        public float VolumeRemaining { get; set; }
        public float FriendlyVolumeDestroyed { get; set; }
        public float HostileVolumeDestroyed { get; set; }
        public int CrystalsCollected { get; set; }
        public int OmniCrystalsCollected { get; set; }
        public int ElementalCrystalsCollected { get; set; }
        public float ChargeCrystalValue { get; set; }
        public float MassCrystalValue { get; set; }
        public float SpaceCrystalValue { get; set; }
        public float TimeCrystalValue { get; set; }
        public int SkimmerShipCollisions { get; set; }
        public int JoustCollisions { get; set; }
        public int GoalsScored { get; set; }
        public int LifeformsKilled { get; set; }
        public int BulletHitsLanded { get; set; }
        public int MissileHitsLanded { get; set; }
        public int DebuffHitsLanded { get; set; }
        public int StrikeHitsLanded { get; set; }
        public int PetalsTaken { get; set; }
        public int CombatPoints { get; set; }
        public int SwitchesThreaded { get; set; }
        public int FusesBeaten { get; set; }
        public int Lives { get; set; }
        public bool IsEliminated { get; set; }
        public float FullSpeedStraightAbilityActiveTime { get; set; }
        public float RightStickAbilityActiveTime { get; set; }
        public float LeftStickAbilityActiveTime { get; set; }
        public float FlipAbilityActiveTime { get; set; }
        public float Button1AbilityActiveTime { get; set; }
        public float Button2AbilityActiveTime { get; set; }
        public float Button3AbilityActiveTime { get; set; }

#pragma warning disable 67   // never raised: the driver polls, it does not subscribe
        public event Action<IRoundStats> OnAnyStatChanged;
        public event Action OnScoreChanged;
        public event Action<IRoundStats> OnBlocksCreatedChanged;
        public event Action<IRoundStats> OnBlocksDestroyedChanged;
        public event Action<IRoundStats> OnBlocksRestoredChanged;
        public event Action<IRoundStats> OnPrismsStolenChanged;
        public event Action<IRoundStats> OnPrismsRemainingChanged;
        public event Action<IRoundStats> OnFriendlyPrismsDestroyedChanged;
        public event Action<IRoundStats> OnHostilePrismsDestroyedChanged;
        public event Action<IRoundStats> OnVolumeCreatedChanged;
        public event Action<IRoundStats> OnTotalVolumeDestroyedChanged;
        public event Action<IRoundStats> OnFriendlyVolumeDestroyedChanged;
        public event Action<IRoundStats> OnHostileVolumeDestroyedChanged;
        public event Action<IRoundStats> OnVolumeRestoredChanged;
        public event Action<IRoundStats> OnVolumeStolenChanged;
        public event Action<IRoundStats> OnVolumeRemainingChanged;
        public event Action<IRoundStats> OnCrystalsCollectedChanged;
        public event Action<IRoundStats> OnOmniCrystalsCollectedChanged;
        public event Action<IRoundStats> OnElementalCrystalsCollectedChanged;
        public event Action<IRoundStats> OnChargeCrystalValueChanged;
        public event Action<IRoundStats> OnMassCrystalValueChanged;
        public event Action<IRoundStats> OnSpaceCrystalValueChanged;
        public event Action<IRoundStats> OnTimeCrystalValueChanged;
        public event Action<IRoundStats> OnSkimmerShipCollisionsChanged;
        public event Action<IRoundStats> OnJoustCollisionChanged;
        public event Action<IRoundStats> OnGoalsScoredChanged;
        public event Action<IRoundStats> OnLifeformsKilledChanged;
        public event Action<IRoundStats> OnBulletHitsLandedChanged;
        public event Action<IRoundStats> OnMissileHitsLandedChanged;
        public event Action<IRoundStats> OnDebuffHitsLandedChanged;
        public event Action<IRoundStats> OnStrikeHitsLandedChanged;
        public event Action<IRoundStats> OnPetalsTakenChanged;
        public event Action<IRoundStats> OnCombatPointsChanged;
        public event Action<IRoundStats> OnSwitchesThreadedChanged;
        public event Action<IRoundStats> OnFusesBeatenChanged;
        public event Action<IRoundStats> OnLivesChanged;
        public event Action<IRoundStats> OnEliminatedChanged;
        public event Action<IRoundStats> OnFullSpeedStraightAbilityActiveTimeChanged;
        public event Action<IRoundStats> OnRightStickAbilityActiveTimeChanged;
        public event Action<IRoundStats> OnLeftStickAbilityActiveTimeChanged;
        public event Action<IRoundStats> OnFlipAbilityActiveTimeChanged;
        public event Action<IRoundStats> OnButton1AbilityActiveTimeChanged;
        public event Action<IRoundStats> OnButton2AbilityActiveTimeChanged;
        public event Action<IRoundStats> OnButton3AbilityActiveTimeChanged;
#pragma warning restore 67
        }
    }
}
#endif
