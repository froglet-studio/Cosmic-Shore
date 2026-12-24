#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Skim Race's rings on the skim line (<see cref="SkimRaceHoops"/>; SKIMRACE.md, "Rings on the skim line"), on the
    /// SHIPPED tracks (the baked copy of the scene's track) with the shipped ring's mouth: the track the rings are
    /// placed on is the one that is laid, every draw can be threaded while skimming, and each intensity asks for more.
    /// </summary>
    public class SkimRaceHoopsTests
    {
        const string BakePath = "Assets/_Prefabs/Environment/Spawners/SkimRaceWaypointTrack.prefab";
        const string RingPath = "Assets/_Prefabs/Environment/SkimRaceRingCrystal.prefab";

        static readonly float[] Draws = { 0f, 0.2f, 0.5f, 0.8f, 1f };

        GameObject _root;
        SpawnableWaypointTrack _track;
        CrystalRaceRing _ring;

        [SetUp]
        public void SetUp()
        {
            _root = PrefabUtility.LoadPrefabContents(BakePath);
            _track = _root.GetComponentInChildren<SpawnableWaypointTrack>();
            Assert.IsNotNull(_track, $"{BakePath} carries no SpawnableWaypointTrack");
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(RingPath);
            Assert.IsNotNull(prefab, $"{RingPath} is missing");
            _ring = prefab.GetComponent<CrystalRaceRing>();
            Assert.IsNotNull(_ring, $"{RingPath} carries no CrystalRaceRing");
        }

        [TearDown]
        public void TearDown() => PrefabUtility.UnloadPrefabContents(_root);

        SkimRaceHoops.Ribbon Ribbon(int intensity)
        {
            Assert.IsTrue(_track.TryGetAuthoredTrack(intensity, out var points, out var ups, out bool spline),
                $"I{intensity} has no track");
            return SkimRaceHoops.Ribbon.Build(points, ups, spline);
        }

        [Test]
        public void TheSampledTrack_IsTheTrackThatIsLaid([Values(1, 2, 3, 4)] int intensity)
        {
            var ribbon = Ribbon(intensity);
            foreach (var block in _track.GetPreviewBlocks(intensity))
            {
                var frame = ribbon.At(ribbon.ArcNearest(block.Position));
                Assert.Less(Vector3.Distance(frame.Position, block.Position), SkimRaceHoops.SampleSpacing,
                    $"I{intensity}: a plate at {block.Position} is off the sampled track");
                Assert.Less(Vector3.Angle(frame.Normal, block.Rotation * Vector3.up), 10f,
                    $"I{intensity}: the floor at {block.Position} is not the laid plate's");
            }
        }

        [Test]
        public void EveryRing_ThreadsOnTheSkimLine_OnItsOwnFace([Values(1, 2, 3, 4)] int intensity)
        {
            var ribbon = Ribbon(intensity);
            float mouth = _ring.MouthRadiusAt(intensity);
            for (float arc = 0f; arc < ribbon.Length; arc += 97f)
            {
                Vector3 anchor = ribbon.At(arc).Position;
                foreach (float along in Draws)
                foreach (float lateral in Draws)
                {
                    var hoop = SkimRaceHoops.Place(ribbon, anchor, intensity, mouth, along, lateral);
                    Assert.IsTrue(SkimRaceHoops.TryGetThreadWindow(hoop, SkimRaceHoops.SkimLine, out float low, out float high),
                        $"I{intensity}: the ring at {hoop.Centre} cannot be threaded on the skim line");
                    Assert.Greater(high - low, 2f * SkimRaceHoops.HullHalfWidth,
                        $"I{intensity}: the way through at {hoop.Centre} is narrower than the hull");
                    Assert.AreEqual(hoop.Height, Vector3.Dot(hoop.Centre - hoop.Foot.Position, hoop.Foot.Normal) * hoop.Face,
                        0.01f, "the ring stands on the side its face names");
                }
            }
        }

        [Test]
        public void IntensityOne_HangsRoundTheTrack_AndEitherFaceThreads()
        {
            var ribbon = Ribbon(1);
            foreach (float lateral in Draws)
            {
                var hoop = SkimRaceHoops.Place(ribbon, ribbon.At(500f).Position, 1, _ring.MouthRadiusAt(1), 0.5f, lateral);
                Assert.Greater(SkimRaceHoops.HangingRimClearance(hoop), 0f, "the rim cuts the plate");
                Assert.IsTrue(SkimRaceHoops.TryGetThreadWindow(hoop, SkimRaceHoops.SkimLine, out _, out _), "its own face");
                Assert.IsTrue(SkimRaceHoops.TryGetThreadWindow(hoop, -SkimRaceHoops.SkimLine, out _, out _), "the other face");
            }
        }

        [Test]
        public void FromIntensityTwo_TheRimRestsOnThePlate_AndTheOtherFaceMisses([Values(2, 3, 4)] int intensity)
        {
            var ribbon = Ribbon(intensity);
            float mouth = _ring.MouthRadiusAt(intensity);
            var hoop = SkimRaceHoops.Place(ribbon, ribbon.At(500f).Position, intensity, mouth, 0.5f, 0.5f);
            Assert.AreEqual(SkimRaceHoops.PlateTop, hoop.Height - hoop.Mouth, 1e-3f);
            Assert.IsFalse(SkimRaceHoops.TryGetThreadWindow(hoop, -SkimRaceHoops.SkimLine, out _, out _),
                "a pilot skimming the other face must not thread it");
        }

        [Test]
        public void EachIntensity_LeavesANarrowerWayThrough()
        {
            float last = float.MaxValue;
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var ribbon = Ribbon(intensity);
                var hoop = SkimRaceHoops.Place(ribbon, ribbon.At(500f).Position, intensity,
                    _ring.MouthRadiusAt(intensity), 0.5f, 1f);
                Assert.IsTrue(SkimRaceHoops.TryGetThreadWindow(hoop, SkimRaceHoops.SkimLine, out float low, out float high));
                Assert.Less(high - low, last, $"I{intensity} is no harder to line up than I{intensity - 1}");
                last = high - low;
            }
        }

        [Test]
        public void TheFace_ComesFromThePlaceOnTheLap_NotFromADraw([Values(1, 2, 3, 4)] int intensity)
        {
            var ribbon = Ribbon(intensity);
            float length = ribbon.Length;
            int changes = 0;
            float last = SkimRaceHoops.FaceAt(length - 0.5f, length, intensity);
            for (float arc = 0f; arc < length; arc += 1f)
            {
                float face = SkimRaceHoops.FaceAt(arc, length, intensity);
                if (!Mathf.Approximately(face, last)) changes++;
                last = face;
            }
            Assert.AreEqual(SkimRaceHoops.FaceChangesPerLap(intensity), changes, "changes counted round one closed lap");

            Vector3 anchor = ribbon.At(length * 0.4f).Position;
            float expected = SkimRaceHoops.FaceAt(ribbon.ArcNearest(anchor), length, intensity);
            foreach (float along in Draws)
            foreach (float lateral in Draws)
                Assert.AreEqual(expected, SkimRaceHoops.Place(ribbon, anchor, intensity, 16f, along, lateral).Face,
                    "two teams' rings at one anchor must be on the same face");
        }
    }
}
#endif
