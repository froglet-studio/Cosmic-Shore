#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Skim Race's set pieces (SKIMRACE.md §5d) on the SHIPPED ribbons, read from the baked copy of the scene's track
    /// the way <see cref="SpawnableSkimRaceLifeformSites"/> reads it: every prism keeps the lane of the piece it
    /// belongs to off the whole ribbon, the water round each ring is open, the three colours hold a near-even share of
    /// the volume, every size fits the shared prism's window, each rung comes closer than the one below, and the lay
    /// is the same on every call.
    /// </summary>
    public class SkimRaceSetPiecesTests
    {
        const string TrackPath = "Assets/_Prefabs/Environment/Spawners/SkimRaceWaypointTrack.prefab";
        const string SitesPath = "Assets/_Prefabs/Spawnables/SpawnableSkimRaceLifeformSites.prefab";
        const int Seed = 1226;

        /// <summary>The per-axis size window serialized on SpawnablePrism.prefab.</summary>
        const float MinSize = 0.5f, MaxSize = 100f;

        /// <summary>The most prisms a rung may lay: the low-end budget the frame-rate report was measured against.</summary>
        const int MostPrisms = 3800;

        /// <summary>I1 introduces the vessel (Bidipta, 2026-12-29): at most half of the 1,706 prisms it laid until
        /// then, and none within this distance (u) of the ribbon's centre line.</summary>
        const int MostPrismsAtOne = 853;
        const float OpenLaneAtOne = 80f;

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

        List<SkimRaceSetPiecePart> Lay(int intensity, out List<Vector3> ribbon, out List<bool> markers)
        {
            ribbon = new List<Vector3>();
            markers = new List<bool>();
            var normals = new List<Vector3>();
            foreach (var block in _track.GetPreviewBlocks(intensity))
            {
                ribbon.Add(block.Position);
                normals.Add(block.Rotation * Vector3.up);
                markers.Add(block.IsMarker);
            }
            var sites = new List<FloraPlantingSite>();
            SkimRaceLifeformSites.Sow(ribbon, normals, markers, Vector3.zero, intensity, Seed, sites);
            var parts = new List<SkimRaceSetPiecePart>();
            SkimRaceSetPieces.Lay(ribbon, normals, markers, Vector3.zero, intensity, Seed, sites, null, parts);
            return parts;
        }

        [Test]
        public void EveryRung_LaysSetPieces_InsideTheBudget()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var parts = Lay(intensity, out _, out _);
                Assert.Greater(parts.Count, intensity == 1 ? 500 : 800, $"I{intensity}: the course is nearly bare");
                Assert.LessOrEqual(parts.Count, MostPrisms, $"I{intensity}: more prisms than the low-end budget");
            }
        }

        [Test]
        public void IntensityOne_IsHalfAsCrowded_AndItsTrackIsOpen()
        {
            var parts = Lay(1, out var ribbon, out _);
            Assert.LessOrEqual(parts.Count, MostPrismsAtOne, "I1 is crowded again");
            foreach (var part in parts)
            {
                float clear = SkimRaceSetPieces.Clearance(part, ribbon);
                Assert.GreaterOrEqual(clear, OpenLaneAtOne, $"I1: a prism of shape {part.Shape} stands {clear:F1} u from the ribbon");
            }
        }

        [Test]
        public void EveryPrism_KeepsItsPiecesLane_OffTheRibbon()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var parts = Lay(intensity, out var ribbon, out _);
                foreach (var part in parts)
                {
                    float clear = SkimRaceSetPieces.Clearance(part, ribbon);
                    Assert.GreaterOrEqual(clear, part.Lane - 0.05f,
                        $"I{intensity}: a prism of shape {part.Shape} stands {clear:F1} u from the ribbon, inside its {part.Lane} u lane");
                }
            }
        }

        [Test]
        public void TheWaterRoundEachRing_IsOpen()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var parts = Lay(intensity, out var ribbon, out var markers);
                for (int i = 0; i < ribbon.Count; i++)
                {
                    if (!markers[i]) continue;
                    foreach (var part in parts)
                        Assert.GreaterOrEqual((part.Position - ribbon[i]).magnitude,
                            SkimRaceSetPieces.RingKeep - 0.5f * part.Scale.z - 0.05f,
                            $"I{intensity}: a prism of shape {part.Shape} stands in the water of the ring at block {i}");
                }
            }
        }

        [Test]
        public void EverySize_FitsTheSharedPrismsWindow()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                foreach (var part in Lay(intensity, out _, out _))
                {
                    Vector3 s = part.Scale;
                    Assert.IsTrue(s.x >= MinSize && s.y >= MinSize && s.z >= MinSize
                                  && s.x <= MaxSize && s.y <= MaxSize && s.z <= MaxSize,
                        $"I{intensity}: a prism of shape {part.Shape} is sized {s}, outside {MinSize}..{MaxSize}");
                }
        }

        [Test]
        public void TheThreeColours_ShareTheVolume()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                float jade = 0f, ruby = 0f, gold = 0f;
                foreach (var part in Lay(intensity, out _, out _))
                {
                    float v = Mathf.Abs(part.Scale.x * part.Scale.y * part.Scale.z);
                    switch (part.Domain)
                    {
                        case Domains.Jade: jade += v; break;
                        case Domains.Ruby: ruby += v; break;
                        case Domains.Gold: gold += v; break;
                        default: Assert.Fail($"I{intensity}: a set piece in {part.Domain}"); break;
                    }
                }
                float total = jade + ruby + gold;
                foreach (float share in new[] { jade / total, ruby / total, gold / total })
                    Assert.That(share, Is.InRange(0.22f, 0.45f), $"I{intensity}: one colour holds {share:P0} of the volume");
            }
        }

        [Test]
        public void IntensityOne_HasNothingLive_AndTheLaneNarrows_RungByRung()
        {
            Assert.IsFalse(Lay(1, out _, out _).Exists(p => p.Kind != PrismKind.Plain), "I1 lays a live prism");
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                var lower = SkimRaceSetPieces.ForIntensity(intensity - 1);
                var upper = SkimRaceSetPieces.ForIntensity(intensity);
                Assert.Less(upper.Lane, lower.Lane, $"I{intensity}'s sculptures stand no nearer than I{intensity - 1}'s");
                Assert.Less(upper.ArchRadius, lower.ArchRadius, $"I{intensity}'s arches are no tighter than I{intensity - 1}'s");
                Assert.IsTrue(Lay(intensity, out _, out _).Exists(p => p.Kind == PrismKind.Danger), $"I{intensity} lays no live prism");
            }
            foreach (int intensity in new[] { 1, 2, 3, 4 })
                Assert.IsFalse(Lay(intensity, out _, out _).Exists(p => p.Kind is PrismKind.Shielded or PrismKind.SuperShielded),
                    $"I{intensity}: a shielded set piece (its mesh is three times the box)");
        }

        [Test]
        public void TheLay_IsTheSame_OnEveryCall()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var a = Lay(intensity, out _, out _);
                var b = Lay(intensity, out _, out _);
                Assert.AreEqual(a.Count, b.Count, $"I{intensity}: prism count differs between calls");
                for (int i = 0; i < a.Count; i++)
                {
                    Assert.AreEqual(a[i].Position, b[i].Position, $"I{intensity}: prism {i} stands elsewhere");
                    Assert.AreEqual(a[i].Domain, b[i].Domain, $"I{intensity}: prism {i} changed colour");
                }
            }
        }

        [Test]
        public void ShippedPrefab_NamesThePrism_ItsSetPiecesAreBuiltFrom()
        {
            var root = PrefabUtility.LoadPrefabContents(SitesPath);
            try
            {
                var so = new SerializedObject(root.GetComponent<SpawnableSkimRaceLifeformSites>());
                Assert.IsNotNull(so.FindProperty("prism").objectReferenceValue, "the prefab names no prism, so it lays no set piece");
                Assert.IsTrue(so.FindProperty("laySetPieces").boolValue, "the prefab has its set pieces switched off");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }
    }
}
#endif
