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
    /// Treeline (the Squirrel's Mass-Space game, TREELINE.md): the avenues' geometry and the scoring rule. The field is
    /// laid on every peer from the intensity alone; the score is the volume books posted into each pilot's Score, so
    /// the rule folds a domain from those and only the clock decides the round.
    /// </summary>
    [TestFixture]
    public class TreelineTests
    {
        const float Nucleus = 392f;
        const float Membrane = 1200f;

        readonly List<Object> _owned = new();
        T Track<T>(T o) where T : Object { _owned.Add(o); return o; }

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _owned) if (o) Object.DestroyImmediate(o);
            _owned.Clear();
        }

        [Test]
        public void Grove_LaysTheRungsCount_OnEveryIntensity([Values(1, 2, 3, 4)] int intensity)
        {
            var rung = TreelineGrove.ForIntensity(intensity);
            var pieces = new List<TreelineGrove.Piece>();
            TreelineGrove.Lay(intensity, Nucleus, Membrane, pieces);
            Assert.AreEqual(rung.PrismCount, pieces.Count);
            Assert.AreEqual(rung.Avenues * rung.Rails * rung.PrismsPerRail, pieces.Count);
        }

        [Test]
        public void Grove_IsTheSameOnEveryPeer([Values(1, 4)] int intensity)
        {
            var a = new List<TreelineGrove.Piece>();
            var b = new List<TreelineGrove.Piece>();
            TreelineGrove.Lay(intensity, Nucleus, Membrane, a);
            TreelineGrove.Lay(intensity, Nucleus, Membrane, b);
            for (int i = 0; i < a.Count; i++) Assert.AreEqual(a[i].Position, b[i].Position);
        }

        [Test]
        public void Grove_StandsBetweenTheNucleusAndTheMembrane([Values(1, 2, 3, 4)] int intensity)
        {
            var pieces = new List<TreelineGrove.Piece>();
            TreelineGrove.Lay(intensity, Nucleus, Membrane, pieces);
            foreach (var piece in pieces)
            {
                float radius = piece.Position.magnitude;
                Assert.Greater(radius, Nucleus + 40f, "a rail prism stands in the nucleus");
                Assert.Less(radius, Membrane - 80f, "a rail prism stands in the membrane");
            }
        }

        [Test]
        public void Grove_EveryRailIsWithinTheRestingSkimmersReach_AndTheBoreIsOpen([Values(1, 2, 3, 4)] int intensity)
        {
            var rung = TreelineGrove.ForIntensity(intensity);
            float half = 0.5f * (rung.PrismsPerRail - 1) * TreelineGrove.Pitch;
            var pieces = new List<TreelineGrove.Piece>();
            TreelineGrove.Lay(intensity, Nucleus, Membrane, pieces);

            int index = 0;
            for (int avenue = 0; avenue < rung.Avenues; avenue++)
            for (int j = 0; j < rung.PrismsPerRail; j++)
            {
                Vector3 bore = TreelineGrove.BorePoint(rung, avenue, -half + j * TreelineGrove.Pitch, Nucleus, Membrane,
                                                       out _, out _);
                for (int k = 0; k < rung.Rails; k++, index++)
                {
                    float fromBore = (pieces[index].Position - bore).magnitude;
                    Assert.AreEqual(TreelineGrove.RailOffset, fromBore, 0.01f);
                    // The resting skimmer is a sphere 15 across; the fin's inner face must be inside it, and the
                    // hull (about 4 across) must pass between the faces.
                    Assert.Less(fromBore - TreelineGrove.FinDepth * 0.5f, 7.5f);
                    Assert.Greater(fromBore - TreelineGrove.FinDepth * 0.5f, 4.5f);
                    // The fin's own up points away from the bore, so its depth is laid outward.
                    Vector3 outward = (pieces[index].Position - bore).normalized;
                    Assert.Greater(Vector3.Dot(pieces[index].Rotation * Vector3.up, outward), 0.999f);
                }
            }
        }

        [Test]
        public void Grove_NoTwoPrismsTouch([Values(1, 2, 3, 4)] int intensity)
        {
            var pieces = new List<TreelineGrove.Piece>();
            TreelineGrove.Lay(intensity, Nucleus, Membrane, pieces);
            // Neighbours in the list are neighbours in space (rail by rail down an avenue), so a short window finds them.
            float least = float.MaxValue;
            for (int i = 0; i < pieces.Count; i++)
            for (int j = i + 1; j < Mathf.Min(pieces.Count, i + 12); j++)
                least = Mathf.Min(least, (pieces[i].Position - pieces[j].Position).magnitude);
            Assert.Greater(least, TreelineGrove.FinLength + 0.5f, "two rail prisms overlap");
        }

        [Test]
        public void Grove_AFinIsWorthMoreThanTheTrailLaidFlyingPastIt()
        {
            // The Squirrel's trail prism is 20 x 0.75 x 5.5 every 7 u (Squirrel.prefab): 82.5 volume for the same
            // 7 u of flight that passes one fin on every rail.
            var scale = TreelineGrove.PrismScale;
            float fin = scale.x * scale.y * scale.z;
            Assert.AreEqual(720f, fin, 0.01f);
            Assert.Greater(2f * fin, 10f * 82.5f, "an I1 avenue must outweigh the trail laid flying it ten times over");
        }

        [Test]
        public void Grove_TheLadderGrows()
        {
            for (int i = 1; i < 4; i++)
                Assert.Greater(TreelineGrove.ForIntensity(i + 1).PrismCount, TreelineGrove.ForIntensity(i).PrismCount);
            Assert.IsFalse(TreelineGrove.ForIntensity(2).IsShielded(0));
            Assert.IsTrue(TreelineGrove.ForIntensity(3).IsShielded(0));
            Assert.IsFalse(TreelineGrove.ForIntensity(3).IsShielded(1));
            Assert.Greater(TreelineGrove.ForIntensity(4).ArcRadius, 0f);
        }

        [Test]
        public void BoreLine_RunsFromLeadInToRunOut_ThroughBothMouths()
        {
            var rung = TreelineGrove.ForIntensity(4);
            var line = new List<Vector3>();
            TreelineGrove.BoreLine(rung, 3, Nucleus, Membrane, 6, 140f, line);
            Assert.AreEqual(8, line.Count);
            Vector3 mouth = TreelineGrove.BorePoint(rung, 3, -0.5f * rung.Length, Nucleus, Membrane, out _, out _);
            Assert.AreEqual(140f, (line[0] - mouth).magnitude, 0.01f);
            Assert.AreEqual(0f, (line[1] - mouth).magnitude, 0.01f);
        }

        TreelineScoringRuleSO MakeRule() => Track(ScriptableObject.CreateInstance<TreelineScoringRuleSO>());

        GameDataSO MakeMatch(int domainCount, params (string name, Domains domain, float books)[] pilots)
        {
            var gameData = Track(ScriptableObject.CreateInstance<GameDataSO>());
            gameData.RequestedDomainCount = domainCount;
            foreach (var (name, domain, books) in pilots)
                gameData.RoundStatsList.Add(new FakeStats { Name = name, Domain = domain, Score = books });
            return gameData;
        }

        [Test]
        public void Rule_NeverEndsTheRoundEarly()
        {
            var match = MakeMatch(2, ("A", Domains.Jade, 1e9f), ("B", Domains.Ruby, 0f));
            Assert.IsFalse(MakeRule().IsObjectiveReached(match, out var winner), "the books only grow: the clock decides");
            Assert.AreEqual(Domains.Blue, winner);
        }

        [Test]
        public void Rule_ADomainIsItsPilotsBooksAdded()
        {
            var rule = MakeRule();
            var match = MakeMatch(2, ("A", Domains.Jade, 400f), ("B", Domains.Jade, 400f), ("C", Domains.Ruby, 700f));
            Assert.AreEqual(800, rule.DomainValue(match, Domains.Jade));
            Assert.AreEqual(700, rule.DomainValue(match, Domains.Ruby));
            Assert.AreEqual(Domains.Jade, rule.ResolveWinner(match), "two pilots' 800 beats one pilot's 700");
        }

        [Test]
        public void Rule_ScoresArePostedFromTheVolumeBooks_BuiltPlusTaken()
        {
            var rule = MakeRule();
            var match = MakeMatch(2, ("A", Domains.Jade, 0f), ("B", Domains.Ruby, 0f));
            match.VolumeLedger.AddCreated("A", 500f);                                   // a ring laid
            match.VolumeLedger.AddCreated("A", 125f);                                   // a rival's rail prism stolen...
            match.VolumeLedger.BookLoss("B", Domains.Ruby, "A", Domains.Jade, 125f);    // ...counts in both books
            match.VolumeLedger.AddCreated("B", 125f);
            rule.AssignScores(match, Domains.Blue, 90f);
            Assert.AreEqual(750f, match.RoundStatsList[0].Score, 0.001f);
            Assert.AreEqual(125f, match.RoundStatsList[1].Score, 0.001f);
            Assert.AreEqual(Domains.Jade, rule.ResolveWinner(match));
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
