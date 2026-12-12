#if UNITY_EDITOR
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary><see cref="ToyCrossingRules"/>: the Vessel Changer offers a picked hull's Time game once it has been
    /// flown long enough, once per hull per sitting (Loop Atlas toy.changers).</summary>
    public class ToyCrossingRulesTests
    {
        const float Threshold = 120f;

        [SetUp, TearDown]
        public void Clean() => ToyCrossingRules.Reset();

        [Test]
        public void PickedAndFlownLongEnough_IsOffered()
        {
            ToyCrossingRules.NotePicked(VesselClassType.Squirrel);
            ToyCrossingRules.AddFlight(VesselClassType.Squirrel, 70f);
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Squirrel, Threshold, true, false), "70 s is not enough");
            ToyCrossingRules.AddFlight(VesselClassType.Squirrel, 50f);
            Assert.IsTrue(ToyCrossingRules.ShouldOffer(VesselClassType.Squirrel, Threshold, true, false), "two flights sum");
        }

        [Test]
        public void AHullNeverPickedInTheVesselChanger_DoesNotCount()
        {
            ToyCrossingRules.AddFlight(VesselClassType.Dolphin, 500f);
            Assert.AreEqual(0f, ToyCrossingRules.SecondsFlown(VesselClassType.Dolphin));
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Dolphin, Threshold, true, false));
        }

        [Test]
        public void OfferedOnce_NeverAgainThisSitting()
        {
            ToyCrossingRules.NotePicked(VesselClassType.Sparrow);
            ToyCrossingRules.AddFlight(VesselClassType.Sparrow, 200f);
            ToyCrossingRules.MarkOffered(VesselClassType.Sparrow);
            ToyCrossingRules.AddFlight(VesselClassType.Sparrow, 200f);
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Sparrow, Threshold, true, false));
        }

        [Test]
        public void NoTimeGame_OrBlocked_IsNotOffered()
        {
            ToyCrossingRules.NotePicked(VesselClassType.Starling);
            ToyCrossingRules.AddFlight(VesselClassType.Starling, 200f);
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Starling, Threshold, false, false), "no Time game");
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Starling, Threshold, true, true), "blocked");
        }

        [Test]
        public void EachHullHasItsOwnClock()
        {
            ToyCrossingRules.NotePicked(VesselClassType.Squirrel);
            ToyCrossingRules.NotePicked(VesselClassType.Manta);
            ToyCrossingRules.AddFlight(VesselClassType.Squirrel, 130f);
            ToyCrossingRules.AddFlight(VesselClassType.Manta, 10f);
            Assert.IsTrue(ToyCrossingRules.ShouldOffer(VesselClassType.Squirrel, Threshold, true, false));
            Assert.IsFalse(ToyCrossingRules.ShouldOffer(VesselClassType.Manta, Threshold, true, false));
        }

        [Test]
        public void ShippedTable_EveryRowFindsACardThatSeatsItsHull()
        {
            var config = Resources.Load<ToyCrossingConfigSO>(ToyCrossingConfigSO.ResourcePath);
            Assert.IsNotNull(config, "Assets/Resources/ToyCrossingConfig.asset is missing");
            int rows = 0;
            foreach (VesselClassType hull in System.Enum.GetValues(typeof(VesselClassType)))
            {
                if (!config.TryGetTimeGame(hull, out var card)) continue;
                rows++;
                Assert.IsTrue(card.Vessels.Exists(v => v && v.Class == hull), $"{card.DisplayName} does not seat the {hull}");
            }
            Assert.GreaterOrEqual(rows, 20, "the game kit's Time column has a game for most hulls");
        }
    }
}
#endif
