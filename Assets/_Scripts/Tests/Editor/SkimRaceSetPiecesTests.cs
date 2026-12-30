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

        GameObject _root, _sitesRoot;
        SpawnableWaypointTrack _track;
        SpawnableSkimRaceLifeformSites _ground;
        readonly List<Vector3> _normals = new();   // of the ribbon the last Lay read

        [SetUp]
        public void SetUp()
        {
            _root = PrefabUtility.LoadPrefabContents(TrackPath);
            _track = _root.GetComponentInChildren<SpawnableWaypointTrack>();
            Assert.IsNotNull(_track, $"{TrackPath} carries no SpawnableWaypointTrack");
            _sitesRoot = PrefabUtility.LoadPrefabContents(SitesPath);
            _ground = _sitesRoot.GetComponentInChildren<SpawnableSkimRaceLifeformSites>();
            Assert.IsNotNull(_ground, $"{SitesPath} carries no SpawnableSkimRaceLifeformSites");
        }

        [TearDown]
        public void TearDown()
        {
            PrefabUtility.UnloadPrefabContents(_root);
            PrefabUtility.UnloadPrefabContents(_sitesRoot);
        }

        /// <summary>One rung's set pieces as the game lays them; <paramref name="rings"/> is where its rings stand.</summary>
        List<SkimRaceSetPiecePart> Lay(int intensity, out List<Vector3> ribbon, out List<bool> rings)
        {
            ribbon = new List<Vector3>();
            var markers = new List<bool>();
            var normals = _normals;
            normals.Clear();
            foreach (var block in _track.GetPreviewBlocks(intensity))
            {
                ribbon.Add(block.Position);
                normals.Add(block.Rotation * Vector3.up);
                markers.Add(block.IsMarker);
            }
            var sites = new List<FloraPlantingSite>();
            SkimRaceLifeformSites.Sow(ribbon, normals, markers, Vector3.zero, intensity, Seed, sites);
            rings = markers;
            var anchors = _ground.RingAnchorsAt(intensity);
            if (anchors.Count > 0) SkimRaceSetPieces.RingBlocks(ribbon, anchors, rings = new List<bool>());
            var parts = new List<SkimRaceSetPiecePart>();
            SkimRaceSetPieces.Lay(ribbon, normals, rings, Vector3.zero, intensity, Seed, sites, null, parts);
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

        // ── The choices (SKIMRACE.md §5e) ────────────────────────────────

        [Test]
        public void FromI2_TheGroundKnowsWhereEveryRingStands()
        {
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                Lay(intensity, out var ribbon, out var rings);
                var anchors = _ground.RingAnchorsAt(intensity);
                Assert.Greater(anchors.Count, 0, $"I{intensity}: no ring anchors on {SitesPath}");
                Assert.AreEqual(anchors.Count, rings.FindAll(r => r).Count, $"I{intensity}: two rings share a block");
                foreach (var anchor in anchors)
                    Assert.Less(SkimRaceLifeformSites.DistanceToRibbon(anchor, ribbon), 60f,
                        $"I{intensity}: the anchor at {anchor} is off the track (re-run author_skimrace_cell_life_assets.py)");
            }
        }

        [Test]
        public void TheRoof_HangsOverTheNextRingsFaceAtI2_TheOtherAtI3_AndBothAtI4()
        {
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                var parts = Lay(intensity, out var ribbon, out var rings);
                foreach (var piece in Pieces(parts, SkimRaceSetPieces.Canopy))
                {
                    int last = Nearest(ribbon, piece[^1].Position);
                    float ring = NextRingFace(ribbon, rings, last, intensity);
                    bool over = false, under = false, live = false;
                    foreach (var part in piece)
                    {
                        int i = Nearest(ribbon, part.Position);
                        bool ringSide = Vector3.Dot(part.Position - ribbon[i], _normals[i]) * ring > 0f;
                        over |= ringSide;
                        under |= !ringSide;
                        live |= part.Kind == PrismKind.Danger;
                    }
                    Assert.IsTrue(live, $"I{intensity}: a roof near block {last} pays nothing");
                    Assert.AreEqual(intensity != 3, over, $"I{intensity}: the roof near block {last}, the next ring's face");
                    Assert.AreEqual(intensity != 2, under, $"I{intensity}: the roof near block {last}, the other face");
                }
            }
        }

        [Test]
        public void AfterARoofOnTheWrongFace_ThereIsRoomToChange_BeforeTheRing()
        {
            var parts = Lay(3, out var ribbon, out var rings);
            foreach (var piece in Pieces(parts, SkimRaceSetPieces.Canopy))
            {
                int last = Nearest(ribbon, piece[^1].Position), open = 0;
                while (!rings[(last + open) % ribbon.Count]) open++;
                Assert.GreaterOrEqual(open, SkimRaceSetPieces.CrossBlocks + SkimRaceSetPieces.ZoneBlocks,
                    $"a roof ends {open} blocks before the ring at block {(last + open) % ribbon.Count}");
            }
        }

        [Test]
        public void AFence_KeepsToOneEdgeAtI2_AndChangesEdgeAtI3()
        {
            for (int intensity = 2; intensity <= 3; intensity++)
            {
                var parts = Lay(intensity, out var ribbon, out _);
                foreach (var piece in Pieces(parts, SkimRaceSetPieces.Fence))
                {
                    bool left = false, right = false;
                    foreach (var part in piece)
                    {
                        int i = Nearest(ribbon, part.Position);
                        bool rightward = Vector3.Dot(part.Position - ribbon[i], Across(ribbon, i)) > 0f;
                        right |= rightward;
                        left |= !rightward;
                    }
                    Assert.AreEqual(intensity == 3, left && right, $"I{intensity}: a fence on {(left && right ? "both edges" : "one edge")}");
                }
            }
        }

        [Test]
        public void SteppingStones_CrossOpenWater_AndPayLive_FromI2()
        {
            Assert.IsEmpty(Pieces(Lay(1, out _, out _), SkimRaceSetPieces.Cutoff), "I1 offers a shortcut");
            for (int intensity = 2; intensity <= 4; intensity++)
            {
                var cuts = Pieces(Lay(intensity, out _, out _), SkimRaceSetPieces.Cutoff);
                Assert.IsNotEmpty(cuts, $"I{intensity} has no bend worth cutting");
                foreach (var cut in cuts)
                    Assert.IsTrue(cut.Exists(p => p.Kind == PrismKind.Danger), $"I{intensity}: a cut with no live stone never pays its boost back");
            }
        }

        [Test]
        public void TheBossEndsItsLap_OnSlalomsAndJawsAlone()
        {
            var parts = Lay(4, out var ribbon, out _);
            float lap = ArcAt(ribbon, ribbon.Count), from = 1f - SkimRaceSetPieces.ForIntensity(4).Finale;
            Assert.Less(from, 1f, "I4 has no finale");
            foreach (int shape in new[] { SkimRaceSetPieces.Arch, SkimRaceSetPieces.Canopy, SkimRaceSetPieces.RibTunnel,
                                          SkimRaceSetPieces.Vine, SkimRaceSetPieces.Fence })
                foreach (var piece in Pieces(parts, shape))
                    Assert.Less(ArcAt(ribbon, Nearest(ribbon, piece[0].Position)) / lap, from + 0.02f, $"a piece of shape {shape} in the finale");
        }

        /// <summary>Hard is not unfair: through every piece on every rung, at least one line held dead straight over one
        /// of the two faces, inside the skim band, touches nothing.</summary>
        [Test]
        public void ThroughEveryPiece_OneStraightLine_IsAlwaysOpen()
        {
            const float HullHalfWidth = 2.06f, Margin = 1.5f;
            foreach (int intensity in new[] { 2, 3, 4 })
            {
                var parts = Lay(intensity, out var ribbon, out _);
                foreach (int shape in new[] { SkimRaceSetPieces.Arch, SkimRaceSetPieces.Canopy, SkimRaceSetPieces.RibTunnel,
                             SkimRaceSetPieces.Vine, SkimRaceSetPieces.Slalom, SkimRaceSetPieces.Fence, SkimRaceSetPieces.Jaws })
                    foreach (var piece in Pieces(parts, shape))
                    {
                        float best = 0f;
                        for (int face = -1; face <= 1; face += 2)
                            for (int across = -8; across <= 8; across += 2)
                                for (int height = 4; height <= 7; height++)
                                    best = Mathf.Max(best, LineGap(piece, ribbon, face * height, across));
                        Assert.GreaterOrEqual(best, HullHalfWidth + Margin,
                            $"I{intensity}: no straight line through the piece of shape {shape} near block {Nearest(ribbon, piece[0].Position)}");
                    }
            }
        }

        /// <summary>The nearest a line at this height over the track and this far across it comes to the piece (u).</summary>
        float LineGap(List<SkimRaceSetPiecePart> piece, List<Vector3> ribbon, float height, float across)
        {
            float gap = float.MaxValue;
            foreach (var part in piece)
            {
                int near = Nearest(ribbon, part.Position);
                Vector3 right = Vector3.Cross(part.Up, part.Forward), half = part.Scale * 0.5f;
                for (int step = -8; step <= 8; step++)
                {
                    int block = near + Mathf.FloorToInt(step * 0.25f);
                    float t = step * 0.25f - Mathf.Floor(step * 0.25f);
                    Vector3 d = Vector3.Lerp(On(ribbon, block, height, across), On(ribbon, block + 1, height, across), t) - part.Position;
                    float x = Mathf.Max(0f, Mathf.Abs(Vector3.Dot(d, right)) - half.x);
                    float y = Mathf.Max(0f, Mathf.Abs(Vector3.Dot(d, part.Up)) - half.y);
                    float z = Mathf.Max(0f, Mathf.Abs(Vector3.Dot(d, part.Forward)) - half.z);
                    gap = Mathf.Min(gap, Mathf.Sqrt(x * x + y * y + z * z));
                }
            }
            return gap;
        }

        Vector3 On(List<Vector3> ribbon, int i, float height, float across)
        {
            i = (i + ribbon.Count) % ribbon.Count;
            return ribbon[i] + _normals[i] * height + Across(ribbon, i) * across;
        }

        Vector3 Across(List<Vector3> ribbon, int i)
        {
            int n = ribbon.Count;
            return Vector3.Cross(ribbon[(i + 1) % n] - ribbon[(i - 1 + n) % n], _normals[i]).normalized;
        }

        /// <summary>The prisms of each piece of one shape, in the order they were laid.</summary>
        static List<List<SkimRaceSetPiecePart>> Pieces(List<SkimRaceSetPiecePart> parts, int shape)
        {
            var pieces = new List<List<SkimRaceSetPiecePart>>();
            foreach (var part in parts)
            {
                if (part.Shape != shape) continue;
                if (pieces.Count == 0 || pieces[^1][0].Piece != part.Piece) pieces.Add(new List<SkimRaceSetPiecePart>());
                pieces[^1].Add(part);
            }
            return pieces;
        }

        static int Nearest(List<Vector3> ribbon, Vector3 point)
        {
            int best = 0;
            for (int i = 1; i < ribbon.Count; i++)
                if ((ribbon[i] - point).sqrMagnitude < (ribbon[best] - point).sqrMagnitude) best = i;
            return best;
        }

        static float ArcAt(List<Vector3> ribbon, int block)
        {
            float arc = 0f;
            for (int i = 0; i < block; i++) arc += (ribbon[(i + 1) % ribbon.Count] - ribbon[i]).magnitude;
            return arc;
        }

        static float NextRingFace(List<Vector3> ribbon, List<bool> rings, int block, int intensity)
        {
            int ring = block;
            while (!rings[ring % ribbon.Count]) ring++;
            return SkimRaceHoops.FaceAt(ArcAt(ribbon, ring % ribbon.Count), ArcAt(ribbon, ribbon.Count), intensity);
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
