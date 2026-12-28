#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Skim Race's planting sites (SKIMRACE.md §5c) on the SHIPPED ribbons, read from the baked copy of the scene's
    /// track (<c>SkimRaceWaypointTrack.prefab</c>) the way <see cref="SpawnableSkimRaceLifeformSites"/> reads it: every
    /// site keeps its rung's clear lane off the whole ribbon, stays out of the nucleus and inside the cell's reach, and
    /// each rung offers at least as much ground as its spawn profile has plants. The lane narrows and the ground grows
    /// from I1 to I4, and the sowing is the same on every call.
    /// </summary>
    public class SkimRaceLifeformSitesTests
    {
        const string TrackPath = "Assets/_Prefabs/Environment/Spawners/SkimRaceWaypointTrack.prefab";
        const string SitesPath = "Assets/_Prefabs/Spawnables/SpawnableSkimRaceLifeformSites.prefab";
        const int Seed = 1226;

        /// <summary>Plants in each rung's spawn profile (author_skimrace_cell_life_assets.py), I1-I4.</summary>
        static readonly int[] Plants = { 10, 20, 28, 40 };

        GameObject _root;
        SpawnableWaypointTrack _track;

        [SetUp]
        public void SetUp()
        {
            _root = PrefabUtility.LoadPrefabContents(TrackPath);
            _track = _root.GetComponentInChildren<SpawnableWaypointTrack>();
            Assert.IsNotNull(_track, $"{TrackPath} carries no SpawnableWaypointTrack");
        }

        [TearDown]
        public void TearDown() => PrefabUtility.UnloadPrefabContents(_root);

        void Ribbon(int intensity, List<Vector3> ribbon, List<Vector3> normals, List<bool> markers)
        {
            foreach (var block in _track.GetPreviewBlocks(intensity))
            {
                ribbon.Add(block.Position);
                normals.Add(block.Rotation * Vector3.up);
                markers.Add(block.IsMarker);
            }
        }

        List<FloraPlantingSite> Sow(int intensity, out List<Vector3> ribbon)
        {
            ribbon = new List<Vector3>();
            var normals = new List<Vector3>();
            var markers = new List<bool>();
            Ribbon(intensity, ribbon, normals, markers);
            var sites = new List<FloraPlantingSite>();
            SkimRaceLifeformSites.Sow(ribbon, normals, markers, Vector3.zero, intensity, Seed, sites);
            return sites;
        }

        [Test]
        public void EveryRung_KeepsItsLane_TheNucleus_AndTheCellsReach()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var rung = SkimRaceLifeformSites.ForIntensity(intensity);
                var sites = Sow(intensity, out var ribbon);
                foreach (var site in sites)
                {
                    float lane = SkimRaceLifeformSites.DistanceToRibbon(site.Position, ribbon);
                    Assert.GreaterOrEqual(lane, rung.Clear - 0.01f, $"I{intensity}: a site {lane:F0} u from the ribbon, inside the {rung.Clear} u lane");
                    float r = site.Position.magnitude;
                    Assert.GreaterOrEqual(r, SkimRaceLifeformSites.CoreRadius, $"I{intensity}: a site in the nucleus ({r:F0} u)");
                    Assert.LessOrEqual(r, SkimRaceLifeformSites.MaxSiteRadius, $"I{intensity}: a site past the cell's reach ({r:F0} u)");
                }
            }
        }

        [Test]
        public void EveryRung_OffersGroundForAllItsPlants()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var sites = Sow(intensity, out _);
                Assert.GreaterOrEqual(sites.Count, Plants[intensity - 1], $"I{intensity}: fewer sites than plants");
            }
        }

        [Test]
        public void TheLaneNarrows_AndTheGroundGrows_RungByRung()
        {
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                var lower = SkimRaceLifeformSites.ForIntensity(intensity - 1);
                var upper = SkimRaceLifeformSites.ForIntensity(intensity);
                Assert.Less(upper.Clear, lower.Clear, $"I{intensity}'s lane is no narrower than I{intensity - 1}'s");
                Assert.Greater(upper.SiteCount, lower.SiteCount, $"I{intensity} offers no more ground than I{intensity - 1}");
            }
        }

        [Test]
        public void IntensityOne_IsFarBedsOnly_WreathsFromTwo_BasketsFromThree()
        {
            var one = Sow(1, out var ribbon1);
            foreach (var site in one)
            {
                Assert.AreEqual(FloraSiteKind.Bed, site.Kind, "I1 sows beds only");
                Assert.GreaterOrEqual(SkimRaceLifeformSites.DistanceToRibbon(site.Position, ribbon1), 200f,
                    "I1's plants keep well away from the track");
            }
            Assert.IsFalse(Sow(2, out _).Exists(s => s.Kind == FloraSiteKind.Basket), "I2 hangs no basket");
            Assert.IsTrue(Sow(3, out _).Exists(s => s.Kind == FloraSiteKind.Basket), "I3 hangs baskets");
            Assert.AreEqual(0, SkimRaceLifeformSites.ForIntensity(1).Wreaths, "I1 has no wreath");
            Assert.Greater(SkimRaceLifeformSites.ForIntensity(2).Wreaths, 0, "I2 has wreaths");
        }

        [Test]
        public void EverySite_GrowsAwayFromTheLane()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var sites = Sow(intensity, out var ribbon);
                foreach (var site in sites)
                {
                    if (site.Kind == FloraSiteKind.Basket) continue;   // a basket trails down, beside the lane
                    float here = SkimRaceLifeformSites.DistanceToRibbon(site.Position, ribbon);
                    float grown = SkimRaceLifeformSites.DistanceToRibbon(site.Position + site.Up * 10f, ribbon);
                    Assert.Greater(grown, here - 1f, $"I{intensity}: a bed grows into the lane");
                }
            }
        }

        [Test]
        public void Sowing_IsTheSame_OnEveryCall()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var a = Sow(intensity, out _);
                var b = Sow(intensity, out _);
                Assert.AreEqual(a.Count, b.Count, $"I{intensity}: site count differs between calls");
                for (int i = 0; i < a.Count; i++)
                    Assert.AreEqual(a[i].Position, b[i].Position, $"I{intensity}: site {i} differs between calls");
            }
        }

        [Test]
        public void FaunaCorridor_OnlyAtOneAndTwo()
        {
            Assert.AreEqual(SkimRaceLifeformSites.ForIntensity(1).Clear, SkimRaceLifeformSites.ForIntensity(1).FaunaCorridor);
            Assert.AreEqual(SkimRaceLifeformSites.ForIntensity(2).Clear, SkimRaceLifeformSites.ForIntensity(2).FaunaCorridor);
            Assert.AreEqual(0f, SkimRaceLifeformSites.ForIntensity(3).FaunaCorridor, "I3 creatures may cross the lane");
            Assert.AreEqual(0f, SkimRaceLifeformSites.ForIntensity(4).FaunaCorridor, "I4 creatures may cross the lane");
        }

        [Test]
        public void ShippedPrefab_ReadsTheBakedTrack_AndPreparesGround()
        {
            var root = PrefabUtility.LoadPrefabContents(SitesPath);
            try
            {
                var sites = root.GetComponent<SpawnableSkimRaceLifeformSites>();
                Assert.IsNotNull(sites, $"{SitesPath} carries no SpawnableSkimRaceLifeformSites");
                Assert.IsTrue(sites.PreparesPlantingSites, "the prefab names no track, so it sows nothing");
                var path = new List<Vector3>();
                Assert.IsTrue(sites.TryGetFaunaCorridor(path, out float radius, out bool closed, out _),
                    "I1 asks for a fauna corridor");
                Assert.AreEqual(SkimRaceLifeformSites.ForIntensity(1).FaunaCorridor, radius);
                Assert.IsTrue(closed);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }
    }
}
#endif
