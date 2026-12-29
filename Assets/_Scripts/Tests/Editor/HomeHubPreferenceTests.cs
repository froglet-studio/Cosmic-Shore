#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The home hub's "remember my last setup" contract (<see cref="LaunchPreference"/> +
    /// <see cref="LaunchPreferenceRules"/>): a card re-opens on what it was last launched with,
    /// and every remembered value is a WISH that is re-validated against the card, the unlocks
    /// and the party before it is seeded. These hold the pure half; the store itself is a thin
    /// list over the disk accessor and is exercised by the modal in play.
    /// </summary>
    public class HomeHubPreferenceTests
    {
        // ── Intensity ────────────────────────────────────────────────────────

        [Test]
        public void Intensity_NeverWritten_OpensOnCardMinimum()
        {
            Assert.AreEqual(1, LaunchPreferenceRules.ResolveIntensity(0, 1, 4, 4));
            Assert.AreEqual(2, LaunchPreferenceRules.ResolveIntensity(0, 2, 4, 4));
        }

        [Test]
        public void Intensity_Remembered_IsRestored()
        {
            Assert.AreEqual(3, LaunchPreferenceRules.ResolveIntensity(3, 1, 4, 4));
        }

        [Test]
        public void Intensity_Remembered_IsClampedToUnlocks()
        {
            // Saved 4, but only 1..2 unlocked: opens on 2, never on a locked button.
            Assert.AreEqual(2, LaunchPreferenceRules.ResolveIntensity(4, 1, 4, 2));
        }

        [Test]
        public void Intensity_Remembered_IsClampedToCardRange()
        {
            Assert.AreEqual(3, LaunchPreferenceRules.ResolveIntensity(4, 1, 3, 4));
            Assert.AreEqual(2, LaunchPreferenceRules.ResolveIntensity(1, 2, 4, 4));
        }

        // ── AI placements ────────────────────────────────────────────────────

        [Test]
        public void AiPlacements_KeepOrder_AndDropBlue()
        {
            var saved = new List<Domains> { Domains.Ruby, Domains.Blue, Domains.Gold };
            var got = LaunchPreferenceRules.ResolveAiPlacements(saved, 4);
            CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Gold }, got);
        }

        [Test]
        public void AiPlacements_AreCutToFreeSeats()
        {
            // A party that grew since the launch gets fewer bots back, in placement order.
            var saved = new List<Domains> { Domains.Ruby, Domains.Ruby, Domains.Gold };
            var got = LaunchPreferenceRules.ResolveAiPlacements(saved, 1);
            CollectionAssert.AreEqual(new[] { Domains.Ruby }, got);
            Assert.IsEmpty(LaunchPreferenceRules.ResolveAiPlacements(saved, 0));
            Assert.IsEmpty(LaunchPreferenceRules.ResolveAiPlacements(null, 3));
        }

        [Test]
        public void AiPlacements_OnATeamTheCardDoesNotSeat_ComeBackAsDefaultSeats()
        {
            // A record an older build wrote for a card that seats two teams (Astro League): its panel offered Gold.
            var saved = new List<Domains> { Domains.Ruby, Domains.Gold, Domains.Gold };
            var byHand = new List<bool> { true, true, false };

            var got = LaunchPreferenceRules.ResolveAiPlacements(saved, byHand, 4, 2, out var flags);
            CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Jade, Domains.Jade }, got,
                "every seat is kept, and none stands on a team the card does not seat");
            CollectionAssert.AreEqual(new[] { true, false, false }, flags,
                "a seat that lost its team is a default seat: the panel deals it among the card's teams");

            // A card that seats all three restores them where they stood, as does a caller that holds no card.
            got = LaunchPreferenceRules.ResolveAiPlacements(saved, byHand, 4, 3, out flags);
            CollectionAssert.AreEqual(saved, got);
            CollectionAssert.AreEqual(byHand, flags);
            CollectionAssert.AreEqual(saved, LaunchPreferenceRules.ResolveAiPlacements(saved, byHand, 4, out _));
        }

        // ── Domain count ─────────────────────────────────────────────────────

        [Test]
        public void DomainCount_NeverWritten_AnswersFallback()
        {
            Assert.AreEqual(3, LaunchPreferenceRules.ResolveDomainCount(0, 3, 1, 3, null));
        }

        [Test]
        public void DomainCount_CoversEveryPlacement()
        {
            // A Gold bot needs all three domains even if the launch was saved at two.
            var placed = new List<Domains> { Domains.Gold };
            Assert.AreEqual(3, LaunchPreferenceRules.ResolveDomainCount(2, 3, 1, 3, placed));
        }

        [Test]
        public void DomainCount_IsClampedToTheCard()
        {
            // Astro League pins two domains: a saved three collapses to two.
            Assert.AreEqual(2, LaunchPreferenceRules.ResolveDomainCount(3, 3, 1, 2, null));
            // Joust's minimum of two floors a saved one.
            Assert.AreEqual(2, LaunchPreferenceRules.ResolveDomainCount(1, 2, 2, 3, null));
        }

        // ── Pilot domain ─────────────────────────────────────────────────────

        [Test]
        public void PilotDomain_Unwritten_IsJade()
        {
            Assert.AreEqual(Domains.Jade, LaunchPreferenceRules.ResolvePilotDomain(Domains.Blue, 3));
        }

        [Test]
        public void PilotDomain_InsideThePrefix_IsRestored()
        {
            Assert.AreEqual(Domains.Gold, LaunchPreferenceRules.ResolvePilotDomain(Domains.Gold, 3));
            Assert.AreEqual(Domains.Ruby, LaunchPreferenceRules.ResolvePilotDomain(Domains.Ruby, 2));
        }

        [Test]
        public void PilotDomain_OutsideThePrefix_FallsBackToJade()
        {
            // Gold on a card that seats two teams (Astro League): its tile is not offered.
            Assert.AreEqual(Domains.Jade, LaunchPreferenceRules.ResolvePilotDomain(Domains.Gold, 2));
        }

        // ── The two halves of the record ─────────────────────────────────────

        [Test]
        public void HostTerms_WriteBothHalves()
        {
            var record = LaunchPreference.Empty(GameModes.ScarabScramble)
                .WithHostTerms(3, 3, new List<Domains> { Domains.Ruby, Domains.Ruby },
                               AIDifficulty.Hard, Domains.Gold, VesselClassType.Scarab);

            Assert.IsTrue(record.HasHostTerms);
            Assert.IsTrue(record.HasPilotChoice);
            Assert.AreEqual(3, record.Intensity);
            Assert.AreEqual(3, record.DomainCount);
            CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Ruby }, record.AIDomains);
            Assert.AreEqual(AIDifficulty.Hard, record.AIDifficulty);
            Assert.AreEqual(Domains.Gold, record.Domain);
            Assert.AreEqual(VesselClassType.Scarab, record.Vessel);
        }

        [Test]
        public void PilotChoice_LeavesHostTermsAlone()
        {
            // A guest readying on a card this machine once hosted must not clobber the host
            // terms it last launched with.
            var hosted = LaunchPreference.Empty(GameModes.ScarabScramble)
                .WithHostTerms(3, 3, new List<Domains> { Domains.Ruby }, AIDifficulty.Easy,
                               Domains.Jade, VesselClassType.Scarab);
            var asGuest = hosted.WithPilotChoice(Domains.Ruby, VesselClassType.Scarab);

            Assert.IsTrue(asGuest.HasHostTerms);
            Assert.AreEqual(3, asGuest.Intensity);
            Assert.AreEqual(3, asGuest.DomainCount);
            CollectionAssert.AreEqual(new[] { Domains.Ruby }, asGuest.AIDomains);
            Assert.AreEqual(AIDifficulty.Easy, asGuest.AIDifficulty,
                "the AI difficulty is a HOST term - a guest's ready press must not clobber it");
            Assert.AreEqual(Domains.Ruby, asGuest.Domain);
        }

        [Test]
        public void Copies_DoNotShareTheirPlacementList()
        {
            var a = LaunchPreference.Empty(GameModes.Rampage)
                .WithHostTerms(1, 3, new List<Domains> { Domains.Ruby }, AIDifficulty.Medium,
                               Domains.Jade, VesselClassType.Dolphin);
            var b = a.WithPilotChoice(Domains.Gold, VesselClassType.Dolphin);
            b.AIDomains.Add(Domains.Gold);

            Assert.AreEqual(1, a.AIDomains.Count);
        }

        [Test]
        public void Empty_HasNeitherHalf()
        {
            var empty = LaunchPreference.Empty(GameModes.Rampage);
            Assert.IsFalse(empty.HasHostTerms);
            Assert.IsFalse(empty.HasPilotChoice);
            Assert.AreEqual(Domains.Blue, empty.Domain);
            Assert.AreEqual(VesselClassType.Random, empty.Vessel);
        }

        // ── AI difficulty ────────────────────────────────────────────────────

        [Test]
        public void AIDifficulty_NeverWritten_OpensOnMedium()
        {
            // An empty record, and every record saved before difficulty existed, reads the field
            // as 0 - which is not a difficulty, and must open the card on the default.
            var empty = LaunchPreference.Empty(GameModes.SkimRace);
            Assert.AreEqual(AIDifficulty.Medium, AIDifficultyRules.Resolve(empty.AIDifficulty));
        }

        [Test]
        public void AIDifficulty_Remembered_IsRestored()
        {
            var launched = LaunchPreference.Empty(GameModes.SkimRace)
                .WithHostTerms(1, 1, new List<Domains>(), AIDifficulty.Hard, Domains.Jade, VesselClassType.Squirrel);

            // The toughest AI at intensity 1 is a legal, remembered setup - difficulty is not
            // derived from intensity.
            Assert.AreEqual(1, launched.Intensity);
            Assert.AreEqual(AIDifficulty.Hard, AIDifficultyRules.Resolve(launched.AIDifficulty));
        }
    }
}
#endif
