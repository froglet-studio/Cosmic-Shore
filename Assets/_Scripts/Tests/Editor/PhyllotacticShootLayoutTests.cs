using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A fan is flat and a cone is not (PhyllotacticFlora.ShootLayout, Docs/ECOSYSTEM.md section 72), read off the
    /// plants the game grows through <see cref="Flora.TryPreviewGrowth"/>.
    /// </summary>
    public class PhyllotacticShootLayoutTests
    {
        const string Folder = "Assets/_Prefabs/FloraAndFauna/";

        static List<SpawnPoint> Grow(string prefab)
        {
            var plant = AssetDatabase.LoadAssetAtPath<PhyllotacticFlora>(Folder + prefab + ".prefab");
            Assert.IsNotNull(plant, prefab);
            var laid = new List<SpawnPoint>();
            Assert.IsTrue(plant.TryPreviewGrowth(5000, 1, laid), prefab + " grew nothing");
            return laid;
        }

        /// <summary>The preview grows up +Y, so a fan's plane faces along the horizontal axis square to it.</summary>
        static float Thickness(List<SpawnPoint> laid)
        {
            Vector3 lo = laid[0].Position, hi = lo;
            foreach (var p in laid)
            {
                lo = Vector3.Min(lo, p.Position);
                hi = Vector3.Max(hi, p.Position);
            }
            return Mathf.Min(hi.x - lo.x, hi.z - lo.z);
        }

        [Test]
        public void APeacockIsAFlatFanWithAnEyeOnEveryStalk()
        {
            var laid = Grow("PeacockFlora");
            Assert.Greater(laid.Count, 15 * (1 + 11 + 4), "the budget ran out before the eyes opened");
            Assert.Less(Thickness(laid), 0.01f);
        }

        [Test]
        public void AConePlantStillStandsInTheRound() => Assert.Greater(Thickness(Grow("ArborFlora")), 1f);
    }
}
