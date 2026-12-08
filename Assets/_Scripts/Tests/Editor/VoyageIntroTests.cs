using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The voyage intro (Shombith, 2026-11-16, Milestone 1): the escort and Crystal Run ship Rev 114's Departure: the Ark
    /// wide, the title and objective, then each wingmate and last your own vessel launching from its hangar in close-up (2026-11-17), then GO, every line it shows is authored, and its camera maths frames what each shot names.
    /// </summary>
    public class VoyageIntroTests
    {
        const string IntroPath = "Assets/Resources/Voyages/ArkEscortIntro.asset";

        static VoyageIntroSO Intro()
        {
            var intro = AssetDatabase.LoadAssetAtPath<VoyageIntroSO>(IntroPath);
            Assert.IsNotNull(intro, $"No voyage intro at {IntroPath}: the escort would open with no intro.");
            return intro;
        }

        [Test]
        public void EscortIntro_LoadsFromResources()
        {
            Assert.IsNotNull(Resources.Load<VoyageIntroSO>(VoyageIntroSO.EscortResourcePath),
                "VoyageIntroSO.LoadEscort() finds nothing at its Resources path.");
        }

        static void AssertDeparture(VoyageIntroSO intro)
        {
            var shots = intro.Shots;
            Assert.AreEqual(4, shots.Count, "The Departure is four shots and the hand-over.");
            Assert.AreEqual(VoyageIntroSO.Subject.Ark, shots[0].Subject, "Shot 1 is wide on the Ark.");
            Assert.IsTrue(string.IsNullOrEmpty(shots[0].Title) && string.IsNullOrEmpty(shots[0].Line), "Shot 1 has no words.");
            Assert.AreEqual(VoyageIntroSO.Subject.Course, shots[1].Subject, "Shot 2 is the title and the objective.");
            Assert.IsFalse(string.IsNullOrEmpty(shots[1].Title), "The course shot has no title.");
            StringAssert.Contains("{objective}", shots[1].Line, "The goal line is not the objective's own words.");
            // Shombith 2026-11-17: each vessel launches from the Ark in its own close-up, the pilot's own last, and the
            // camera follows the pilot's vessel into play.
            Assert.AreEqual(VoyageIntroSO.Subject.Wingmates, shots[2].Subject, "Shot 3 launches the wingmates, one each.");
            Assert.AreEqual(VoyageIntroSO.Subject.You, shots[3].Subject, "The last shot launches your own vessel.");
            Assert.IsTrue(shots[2].Launch && shots[3].Launch, "A vessel's close-up does not launch it.");
            Assert.IsFalse(shots[0].Launch || shots[1].Launch, "The squad leaves before its close-ups.");
            Assert.IsTrue(intro.LaunchesSquad);
            Assert.LessOrEqual(shots[3].FromDistance, 4f, "Your launch is not a close-up.");
            Assert.Greater(Mathf.Abs(Mathf.DeltaAngle(0f, shots[3].ToAzimuth)), 150f,
                "Your launch does not end behind your vessel, where play picks up.");
            var settings = VoyageToyDefinitionSO.Load();
            var formation = settings ? settings.ArkFormation : new ArkFormationSettings();
            Assert.LessOrEqual(formation.LaunchSeconds, shots[3].Seconds + intro.HandOverSeconds,
                "Your vessel is still flying to its slot when the stick comes back.");
            Assert.IsFalse(string.IsNullOrEmpty(intro.GoWord), "No GO over the hand-over.");
            StringAssert.Contains("{pilot}", intro.CardLine, "The name card does not name the pilot.");
            Assert.IsNotNull(intro.Vessels, "The intro reads no vessel list: the name cards would have no vessel.");
            Assert.That(intro.Duration(3), Is.EqualTo(12.4f).Within(0.01f), "A three-seat Departure runs 12.4 seconds.");
            Assert.That(intro.Duration(1), Is.EqualTo(7.6f).Within(0.01f), "Alone: no wingmate shots.");
            Assert.IsTrue(intro.SkippableAfterFirstRun, "The first run plays through; later ones may be skipped.");
        }

        [Test]
        public void EscortIntro_IsTheDeparture() => AssertDeparture(Intro());

        [Test]
        public void MaySkip_OnlyAfterTheFirstRun()
        {
            Assert.IsFalse(VoyageIntro.MaySkip(skippableAfterFirstRun: true, seenBefore: false));
            Assert.IsTrue(VoyageIntro.MaySkip(skippableAfterFirstRun: true, seenBefore: true));
            Assert.IsTrue(VoyageIntro.MaySkip(skippableAfterFirstRun: false, seenBefore: false));
        }

        [Test]
        public void EscortIntro_IsShortAndSkippable()
        {
            var intro = Intro();
            Assert.IsNotNull(intro.Vessels, "The intro reads no vessel list: the squad shots would have no names.");
            Assert.IsFalse(string.IsNullOrEmpty(intro.SkipHint), "The skip is not shown.");
            Assert.LessOrEqual(intro.HoldToSkipSeconds, 1f);
            Assert.LessOrEqual(intro.Duration(3), 25f, "A three-seat intro runs longer than 25 s.");
        }

        [Test]
        public void CrystalRunIntro_LoadsFromResources_AndIsTheDeparture()
        {
            var intro = Resources.Load<VoyageIntroSO>(VoyageIntroSO.CrystalRunResourcePath);
            Assert.IsNotNull(intro, "VoyageIntroSO.LoadCrystalRun() finds nothing: Crystal Run would open with no intro.");
            AssertDeparture(intro);
        }

        [Test]
        public void CrystalRunIntro_TitlesEveryVoyage_CrystalRunStillByItsOwnName()
        {
            // Every job voyage opens with this reel (Shombith, 2026-11-28): its title card names the voyage ({voyage}),
            // and a voyage with no name of its own, Crystal Run, still reads as it did.
            var intro = Resources.Load<VoyageIntroSO>(VoyageIntroSO.CrystalRunResourcePath);
            Assert.IsNotNull(intro);
            bool titled = false;
            foreach (var shot in intro.Shots)
                if (shot != null && shot.Title == "{voyage}") titled = true;
            Assert.IsTrue(titled, "No shot names the voyage: Hold the Core would open titled CRYSTAL RUN.");
            Assert.AreEqual("CRYSTAL RUN", intro.UnnamedVoyageTitle);
        }

        [Test]
        public void Orbit_AzimuthZero_IsAhead_Ninety_IsStarboard_AndLooksAtTheAim()
        {
            var frame = Quaternion.Euler(0f, 30f, 0f);
            var center = new Vector3(10f, 5f, -3f);
            var ahead = VoyageIntroFraming.Orbit(center, frame, 0f, 0f, 100f, center);
            Assert.That(Vector3.Distance(ahead.position, center + frame * Vector3.forward * 100f), Is.LessThan(0.01f));
            Assert.That(Vector3.Angle(ahead.rotation * Vector3.forward, center - ahead.position), Is.LessThan(0.1f));

            var starboard = VoyageIntroFraming.Orbit(center, frame, 90f, 0f, 100f, center);
            Assert.That(Vector3.Distance(starboard.position, center + frame * Vector3.right * 100f), Is.LessThan(0.01f));

            var above = VoyageIntroFraming.Orbit(center, frame, 180f, 30f, 100f, center);
            Assert.Greater(Vector3.Dot(above.position - center, frame * Vector3.up), 0f, "Positive elevation is below the subject.");
        }

        [Test]
        public void Evaluate_MovesFromTheStartToTheEndOfTheShot()
        {
            var shot = new VoyageIntroSO.Shot { FromAzimuth = 0f, ToAzimuth = 90f, Elevation = 0f, FromDistance = 2f, ToDistance = 1f };
            var a = VoyageIntroFraming.Evaluate(shot, Vector3.zero, Quaternion.identity, 10f, 0f);
            var b = VoyageIntroFraming.Evaluate(shot, Vector3.zero, Quaternion.identity, 10f, 1f);
            Assert.That(Vector3.Distance(a.position, new Vector3(0f, 0f, 20f)), Is.LessThan(0.01f));
            Assert.That(Vector3.Distance(b.position, new Vector3(10f, 0f, 0f)), Is.LessThan(0.01f));
        }

        [Test]
        public void Chase_SitsBehindAndAbove_LookingAhead()
        {
            var rot = Quaternion.Euler(10f, 45f, 0f);
            var pose = VoyageIntroFraming.Chase(Vector3.zero, rot, 5f, 4f, 1f);
            Assert.Less(Vector3.Dot(pose.position, rot * Vector3.forward), 0f);
            Assert.Greater(Vector3.Dot(pose.position, rot * Vector3.up), 0f);
            Assert.Greater(Vector3.Dot(pose.rotation * Vector3.forward, rot * Vector3.forward), 0.9f);
        }

        // ── Rev 153: A, B and C at random (Shombith 2026-11-29) ──────────────

        static VoyageIntroSO RunIntro()
        {
            var intro = Resources.Load<VoyageIntroSO>(VoyageIntroSO.CrystalRunResourcePath);
            Assert.IsNotNull(intro);
            return intro;
        }

        [Test]
        public void RunIntro_PicksAmongTheThreeRev153Variants()
        {
            var intro = RunIntro();
            Assert.AreEqual(3, intro.Variants.Count, "A voyage plays Stern Watch, Already Flying or Roll Call at random.");
            var seen = new System.Collections.Generic.HashSet<VoyageIntroSO>();
            for (int roll = -3; roll < 9; roll++)
            {
                var pick = intro.Pick(roll);
                Assert.IsNotNull(pick);
                Assert.Contains(pick, (System.Collections.ICollection)intro.Variants, "A pick outside the variants.");
                seen.Add(pick);
            }
            Assert.AreEqual(3, seen.Count, "Some variant can never be picked.");
            foreach (var v in intro.Variants)
                Assert.AreEqual(0, v.Variants.Count, $"{v.name} lists variants of its own: the pick would not be played.");
        }

        [Test]
        public void Pick_WithNoVariants_IsItself()
        {
            var intro = ScriptableObject.CreateInstance<VoyageIntroSO>();
            Assert.AreSame(intro, intro.Pick(7));
            Object.DestroyImmediate(intro);
        }

        [Test]
        public void SayFor_GoesRoundTheLines_AndIsEmptyWithNone()
        {
            var shot = new VoyageIntroSO.Shot();
            Assert.AreEqual(string.Empty, shot.SayFor(0));
            shot.Says.Add("one");
            shot.Says.Add("two");
            Assert.AreEqual("one", shot.SayFor(0));
            Assert.AreEqual("two", shot.SayFor(1));
            Assert.AreEqual("one", shot.SayFor(2));
        }

        [Test]
        public void Rev153Variants_NeverFollowAVesselOutOfTheTube_AndThePilotsSpeak()
        {
            foreach (var v in RunIntro().Variants)
            {
                bool speaks = false;
                foreach (var shot in v.Shots)
                {
                    // "we do not need to follow the vessel inside the tube": a launch is always seen from the Ark's frame.
                    if (shot.Launch)
                        Assert.AreEqual(VoyageIntroSO.ShotFrame.Ark, shot.Frame, $"{v.name}: a launch shot follows its vessel.");
                    if (shot.Speaker != VoyageIntroSO.ShotSpeaker.None && shot.Says.Count > 0) speaks = true;
                }
                Assert.IsTrue(speaks, $"{v.name}: no pilot says anything.");
                StringAssert.Contains("{pilot}", v.VoiceName, $"{v.name}: the voice card does not name the pilot.");
                Assert.IsNotNull(v.Vessels, $"{v.name}: no vessel list, so no vessel names.");
                Assert.LessOrEqual(v.Duration(3), 12f, $"{v.name}: longer than 12 s for three seats.");
            }
        }

        [Test]
        public void AlreadyFlying_TakesNoCamera_AndLaunchesNothing()
        {
            VoyageIntroSO flying = null;
            foreach (var v in RunIntro().Variants)
                if (!v.TakesCamera) flying = v;
            Assert.IsNotNull(flying, "No variant without a cutscene (Rev 153 B).");
            Assert.IsFalse(flying.LaunchesSquad, "B starts the squad in its slots.");
        }
    }
}
