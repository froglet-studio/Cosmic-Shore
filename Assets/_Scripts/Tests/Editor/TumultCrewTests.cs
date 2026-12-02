#if UNITY_EDITOR
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The player's own Tumult pilots in their crew (<see cref="TumultCrew"/>, Docs/Pilots/TUMULT_PILOTS.md): Tumult's
    /// list is the truth, so a new pilot joins, a deleted one leaves, a changed one is rewritten, and nothing else in the
    /// crew is touched.
    /// </summary>
    [TestFixture]
    public class TumultCrewTests
    {
        const long Now = 1_764_000_000_000;

        static TumultPilot Made(string id, string callsign, string name = "Tessa Reedward", string domain = "jade") => new()
        {
            Id = id, Name = name, Callsign = callsign, Domain = domain, Bio = name + " flies as " + callsign + ".",
            Clades = new List<string> { "owl", "red_panda" }, Story = new List<string> { "Came home from the Vault." },
            At = "2026-12-02T10:00:00Z",
        };

        static AccountInventory CrewWithPainted()
        {
            var inv = new AccountInventory();
            Assert.AreEqual(AccountInventory.AddResult.Added, inv.TryAddPilot(new PilotRecord
            {
                Id = UniqueId.Compose(Callsigns.IdOf(PilotVision.Volt), 7), GivenName = "Painted", Origin = "starter", PaintedKey = "VOLT",
            }));
            return inv;
        }

        static int TumultCount(AccountInventory inv) => inv.Pilots.FindAll(p => p.Origin == TumultCrew.Origin).Count;

        [Test]
        public void ARecordCarriesTheTumultPilot()
        {
            var r = TumultCrew.ToRecord(Made("made_a1", "VOLT"), Now);
            Assert.AreEqual(Callsigns.IdOf(PilotVision.Volt), r.CallsignId);
            Assert.IsTrue(UniqueId.IsUnique(r.Id));
            Assert.AreEqual(r.Id, TumultCrew.ToRecord(Made("made_a1", "VOLT"), Now).Id, "the same Tumult pilot is the same crew pilot");
            Assert.AreEqual("Tessa", r.GivenName);
            Assert.AreEqual("Reedward", r.FamilyName);
            Assert.AreEqual(AnimalSpecies.Owl, r.SpeciesOne);
            Assert.AreEqual(AnimalSpecies.RedPanda, r.SpeciesTwo);
            Assert.AreEqual(Domains.Jade, FactionCatalog.DomainOf(r.FactionType), "a jade pilot flies for a jade faction");
            Assert.AreEqual(r.FactionType, FactionCatalog.TypeOf(r.FactionId));
            Assert.AreEqual(r.FactionName, FactionCatalog.NameOf(r.FactionId));
            Assert.AreEqual("Tessa Reedward flies as VOLT.", r.Backstory);
            Assert.AreEqual(new List<string> { "Came home from the Vault." }, r.Chronicle);
            Assert.AreEqual(1_796_205_600_000, r.MintedAtMs);
            Assert.AreEqual(TumultCrew.Origin, r.Origin);
            Assert.IsNull(TumultCrew.ToRecord(Made("made_a2", "NOPE"), Now), "an unknown callsign is no pilot");
            Assert.IsNull(TumultCrew.ToRecord(Made("", "VOLT"), Now));
        }

        [Test]
        public void EveryTumultCladeHasAnAnimal()
        {
            // Tumult's clades (src/data/clades.js), human aside, as of 2026-12-02.
            const string clades = "jerboa hopper owl octopus gecko axolotl eel flytrap cordyceps tardigrade orangutan lemur mandrill lynx " +
                "caracal ocelot tiger cheetah fennec fox jackal coyote hyena otter badger red_panda walrus orca narwhal yak bison oryx ram moose " +
                "deer zebra mouse porcupine hare black_hare sloth armadillo pangolin hedgehog kangaroo opossum platypus eagle hawk crane heron " +
                "egret ibis shoebill flamingo puffin pelican booby raven parrot toucan hummingbird peacock ostrich turkey chameleon basilisk " +
                "horned_lizard crocodile tortoise newt tree_frog koi clownfish lionfish seahorse snail jellyfish lobster mantis_shrimp beetle " +
                "butterfly firefly mantis scorpion wolf raccoon";
            foreach (var c in clades.Split(' '))
                Assert.AreNotEqual(AnimalSpecies.None, TumultCrew.SpeciesOf(c), c);
            Assert.AreEqual(AnimalSpecies.KillerWhale, TumultCrew.SpeciesOf("orca"));
            Assert.AreEqual(AnimalSpecies.None, TumultCrew.SpeciesOf("dragon"));
        }

        [Test]
        public void TheCrewFollowsTumult()
        {
            var inv = CrewWithPainted();
            var list = new List<TumultPilot> { Made("made_a", "VOLT"), Made("made_b", "BANDIT", "Bex", "ruby") };
            var first = TumultCrew.Reconcile(inv, list, Now);
            Assert.AreEqual(2, first.Added);
            Assert.AreEqual(3, inv.Pilots.Count, "the painted VOLT stays beside Tumult's VOLT");
            Assert.IsFalse(TumultCrew.Reconcile(inv, list, Now).Changed, "the same list changes nothing");

            string bex = TumultCrew.IdFor("made_b", PilotVision.Bandit);
            inv.CaptainId = bex;
            list[1].Bio = "Bex sees who comes for us.";
            var edit = TumultCrew.Reconcile(inv, list, Now);
            Assert.AreEqual(1, edit.Updated);
            Assert.AreEqual("Bex sees who comes for us.", inv.Pilot(bex).Backstory);
            Assert.AreEqual(bex, inv.CaptainId, "an edited pilot keeps their place");

            // deleted in Tumult and replaced by another
            var gone = TumultCrew.Reconcile(inv, new List<TumultPilot> { Made("made_a", "VOLT"), Made("made_c", "IVY", "Cal") }, Now);
            Assert.AreEqual(1, gone.Removed);
            Assert.AreEqual(1, gone.Added);
            Assert.IsNull(inv.Pilot(bex));
            Assert.IsNull(inv.CaptainId, "a pilot gone from Tumult leaves the captain's chair");
            Assert.IsNotNull(inv.PaintedPilot("VOLT"), "the painted crew is never touched");

            TumultCrew.Reconcile(inv, new List<TumultPilot>(), Now);
            Assert.AreEqual(0, TumultCount(inv));
            Assert.AreEqual(1, inv.Pilots.Count);
        }

        [Test]
        public void AtMostFiveOneACallsign()
        {
            var inv = new AccountInventory();
            var list = new List<TumultPilot>
            {
                Made("made_1", "VOLT"), Made("made_2", "VOLT"), Made("made_3", "IVY"), Made("made_4", "DOE"),
                Made("made_5", "TALON"), Made("made_6", "HORNET"), Made("made_7", "FLUME"),
            };
            TumultCrew.Reconcile(inv, list, Now);
            Assert.AreEqual(TumultCrew.Max, TumultCount(inv));
            Assert.IsNotNull(inv.Pilot(TumultCrew.IdFor("made_1", PilotVision.Volt)), "the first to name a callsign keeps it");
            Assert.IsNull(inv.Pilot(TumultCrew.IdFor("made_2", PilotVision.Volt)));
        }

        [Test]
        public void ATumultPilotWearsItsOwnPaintingAndJoinsTheAvatars()
        {
            var imra = Made("made_imra", "BANDIT", "Imra Vell");
            imra.Art = "SIPHON";
            var inv = CrewWithPainted();
            inv.Crew = new List<string> { "VOLT", "Siphon", "Flux" };
            TumultCrew.Reconcile(inv, new[] { imra, Made("made_lio", "VOLT", "Lio Brand") }, Now);
            string id = TumultCrew.IdFor("made_imra", PilotVision.Bandit);
            Assert.AreEqual("SIPHON", inv.Pilot(id).ArtKey, "the painting Tumult shows");
            Assert.IsTrue(string.IsNullOrEmpty(inv.Pilot(id).PaintedKey), "a picture only: it claims no painted pilot");

            // the avatar set is the crew's faces plus each Tumult pilot's own, each once in any case
            CollectionAssert.AreEqual(new[] { "VOLT", "Siphon", "Flux" }, CrewAvatars.Faces(inv), "SIPHON is Siphon, already a face");
            imra.Art = "Joriro";
            Assert.AreEqual(1, TumultCrew.Reconcile(inv, new[] { imra }, Now).Updated, "a new painting rewrites the pilot");
            CollectionAssert.AreEqual(new[] { "VOLT", "Siphon", "Flux", "Joriro" }, CrewAvatars.Faces(inv));
            var icons = new List<ProfileIcon> { new("Flux", 1, null), new("Joriro", 2, null), new("Mason", 3, null) };
            CollectionAssert.AreEqual(new[] { 1, 2 }, CrewAvatars.Offered(icons, CrewAvatars.Faces(inv)).ConvertAll(i => i.Id));
            Assert.AreEqual(0, CrewAvatars.Faces(new AccountInventory()).Count, "no crew dealt: no faces, so every avatar");
        }

        [Test]
        public void ARedeemedPilotJoinsOnceAndTheCapHolds()
        {
            var inv = CrewWithPainted();
            var ada = Made("made_r1", "VOLT");
            Assert.IsFalse(TumultCrew.Holds(inv, ada));
            Assert.AreEqual(AccountInventory.AddResult.Added, TumultCrew.Redeem(inv, ada, Now), "a callsign the painted crew holds is no bar");
            Assert.IsTrue(TumultCrew.Holds(inv, ada));
            Assert.AreEqual(AccountInventory.AddResult.DuplicateId, TumultCrew.Redeem(inv, ada, Now));
            Assert.AreEqual(AccountInventory.AddResult.Invalid, TumultCrew.Redeem(inv, Made("made_r2", "NOPE"), Now));
            string[] words = { "BANDIT", "RAMPART", "WINGMAN", "ANVIL" };
            for (int i = 0; i < words.Length; i++)
                Assert.AreEqual(AccountInventory.AddResult.Added, TumultCrew.Redeem(inv, Made("made_s" + i, words[i]), Now), words[i]);
            Assert.AreEqual(AccountInventory.AddResult.Full, TumultCrew.Redeem(inv, Made("made_s9", "CITADEL"), Now));
            Assert.AreEqual(TumultCrew.Max, TumultCount(inv));
        }
    }
}
#endif
