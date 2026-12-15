#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using CosmicShore.Data;
// Kept for enums that live in the Assembly-CSharp monolith. This suite is under a folder
// literally named Editor, so it compiles into Assembly-CSharp-Editor, which implicitly
// references the monolith - no asmdef, no wiring.
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Enum Integrity Tests - Guard against Unity serialization drift.
    ///
    /// WHY THIS MATTERS:
    /// Unity serializes enums by their integer value, not their name. If someone
    /// accidentally reorders enum members or changes their numeric values, every
    /// ScriptableObject, prefab, and save file that references that enum will
    /// silently point to the wrong value. These tests lock down the exact
    /// integer ↔ name mapping so that any drift is caught immediately.
    /// </summary>
    [TestFixture]
    public class EnumIntegrityTests
    {
        #region VesselClassType

        [Test]
        public void VesselClassType_HasExpectedMemberCount()
        {
            // If someone adds or removes a vessel, this test forces them to
            // update the test suite - ensuring new vessels get tested too.
            var values = Enum.GetValues(typeof(VesselClassType));
            Assert.AreEqual(28, values.Length,
                "VesselClassType member count changed. Update tests if a vessel was added/removed.");
        }

        [Test]
        [TestCase(VesselClassType.Any, -1)]
        [TestCase(VesselClassType.Random, 0)]
        [TestCase(VesselClassType.Manta, 1)]
        [TestCase(VesselClassType.Dolphin, 2)]
        [TestCase(VesselClassType.Rhino, 3)]
        [TestCase(VesselClassType.Urchin, 4)]
        [TestCase(VesselClassType.Grizzly, 5)]
        [TestCase(VesselClassType.Squirrel, 6)]
        [TestCase(VesselClassType.Serpent, 7)]
        [TestCase(VesselClassType.Termite, 8)]
        [TestCase(VesselClassType.Falcon, 9)]
        [TestCase(VesselClassType.Shrike, 10)]
        [TestCase(VesselClassType.Sparrow, 11)]
        [TestCase(VesselClassType.Scarab, 12)]
        [TestCase(VesselClassType.Butterfly, 13)]
        [TestCase(VesselClassType.Thresher, 14)]
        [TestCase(VesselClassType.Stoat, 15)]
        [TestCase(VesselClassType.BrittleStar, 16)]
        [TestCase(VesselClassType.Angler, 17)]
        [TestCase(VesselClassType.Goby, 18)]
        [TestCase(VesselClassType.Wrasse, 19)]
        [TestCase(VesselClassType.Orca, 20)]
        [TestCase(VesselClassType.Starling, 21)]
        [TestCase(VesselClassType.Jacks, 22)]
        [TestCase(VesselClassType.Honeyguide, 23)]
        [TestCase(VesselClassType.Meerkat, 28)]
        [TestCase(VesselClassType.TigerMoth, 29)]
        [TestCase(VesselClassType.Swordfish, 30)]
        [TestCase(VesselClassType.JewelWasp, 31)]
        public void VesselClassType_HasCorrectIntegerValue(VesselClassType vessel, int expectedValue)
        {
            // Locks the serialized integer value so Unity assets don't drift.
            Assert.AreEqual(expectedValue, (int)vessel,
                $"VesselClassType.{vessel} integer value changed from {expectedValue} to {(int)vessel}. " +
                "This will break all serialized references to this vessel.");
        }

        [Test]
        public void VesselClassType_AllValuesAreUnique()
        {
            // Two enum members sharing the same int would cause ambiguous deserialization.
            var values = Enum.GetValues(typeof(VesselClassType)).Cast<int>().ToList();
            var duplicates = values.GroupBy(v => v).Where(g => g.Count() > 1).Select(g => g.Key);
            Assert.IsEmpty(duplicates, "Duplicate integer values found in VesselClassType.");
        }

        [Test]
        public void VesselClassType_MetaValues_AreNonPositive()
        {
            // Any and Random are meta-selectors, not real vessels.
            // They must stay at ≤ 0 so game logic can filter them out easily.
            Assert.LessOrEqual((int)VesselClassType.Any, 0);
            Assert.LessOrEqual((int)VesselClassType.Random, 0);
        }

        [Test]
        public void VesselClassType_PlayableVessels_ArePositive()
        {
            // All real vessel types must have positive IDs.
            var playable = Enum.GetValues(typeof(VesselClassType))
                .Cast<VesselClassType>()
                .Where(v => v != VesselClassType.Any && v != VesselClassType.Random);

            foreach (var vessel in playable)
            {
                Assert.Greater((int)vessel, 0,
                    $"Playable vessel {vessel} must have a positive integer value.");
            }
        }

        #endregion

        #region Domains

        [Test]
        public void Domains_HasExpectedMemberCount()
        {
            var values = Enum.GetValues(typeof(Domains));
            Assert.AreEqual(4, values.Length,
                "Domains member count changed. Update tests if a domain was added/removed.");
        }

        [Test]
        [TestCase(Domains.Jade, 1)]
        [TestCase(Domains.Ruby, 2)]
        [TestCase(Domains.Blue, 3)]
        [TestCase(Domains.Gold, 4)]
        public void Domains_HasCorrectIntegerValue(Domains domain, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)domain,
                $"Domains.{domain} integer value changed. This will break team assignments in saved data.");
        }

        [Test]
        public void Domains_AllValuesAreUnique()
        {
            var values = Enum.GetValues(typeof(Domains)).Cast<int>().ToList();
            var duplicates = values.GroupBy(v => v).Where(g => g.Count() > 1).Select(g => g.Key);
            Assert.IsEmpty(duplicates, "Duplicate integer values found in Domains.");
        }

        [Test]
        public void Domains_PlayableTeams_ArePositive()
        {
            // Jade, Ruby, Blue, Gold are real teams - they must be > 0.
            Assert.Greater((int)Domains.Jade, 0);
            Assert.Greater((int)Domains.Ruby, 0);
            Assert.Greater((int)Domains.Blue, 0);
            Assert.Greater((int)Domains.Gold, 0);
        }

        #endregion

        #region GameModes

        [Test]
        public void GameModes_HasExpectedMemberCount()
        {
            // 61 = IDs 0..63 with 7, 31 and 47 deliberately skipped (retired Freestyle /
            // never assigned / retired Drumfire — see GameModes.cs). Deliberately a hard-coded
            // number rather than one derived from the enum: the whole point is that ADDING a
            // mode fails here, so a human confirms the addition was intended and that its ID
            // reuses none of 7, 31 or 47.
            // It has drifted nine times now (33 -> 42 -> 43 -> 44 -> 45 -> 46 -> 47 -> 46 ->
            // 47 -> 49 across two modes in one merge window),
            // so GameModes.cs carries a pointer back to this test and the next mode can update
            // it at the source. Skein took 51 rather than 48: Tollway and Headlong claimed 48
            // and 49 while its branch was in flight, and Breakwater claimed 50 between that
            // branch's review pass and its push. Three renumbers, one enum - the
            // parallel-branch collision DRUMFIRE.md records, and the reason
            // check_switch_label_collisions.py has to be re-run after every merge.
            // GrizzlyCharge took 54 at the 2026-09-12 grizzly-v2 merge, after 44 (Salvo)
            // and 45 (Switchback) were both taken from under it - the fifth such collision -
            // and 62 at the 2026-10-02 merge, after WreckingBall took 54: the sixth.
            // 61 -> 59 on 2026-10-08: MultiplayerFreestyle (28) and OnlineDuelForTheCell (29)
            // retired; both IDs stay reserved. 59 -> 60 the same day: Slingshot (64), the Stoat's.
            // 60 -> 61 on 2026-10-09: Warpline (65), the Stoat's time race.
            // 61 -> 62 on 2026-10-13: ThresherTime (66), the Thresher's circuit race.
            // 62 -> 63 on 2026-10-20: WrasseRun (68), the Wrasse and Grouper's race (67 is SerpentCharge's,
            // in flight on another branch).
            // 63 -> 64 on 2026-10-25: Tandava (69), the co-op swarm hunt - authored as 62 on its branch, renumbered at
            // the merge (the seventh collision).
            // 64 -> 65 on 2026-10-26: TandavaSevering (70), Voyage 2 - Tandava's fork with the severing work. When
            // SerpentCharge (67) lands this becomes 66.
            // 65 -> 66 on 2026-10-27: BurrowRun (71), the Meerkat's time race (67 is still SerpentCharge's, in flight).
            // 66 -> 69 on 2026-10-27: ScarabRally (72), SerpentTime (73), BrittleStarTime (74) - Time races for
            // three hulls that had none (merged with BurrowRun from Ys-bleeding-edge).
            // 69 -> 70 on 2026-10-31: WaystationPrototype (76), the Tiger Moth's Drop Tower race beside Waystation
            // (72-74 are ScarabRally, SerpentTime and BrittleStarTime; 75 is LanternRun's, in flight).
            // 70 -> 71 on 2026-10-31: SerpentGulag (77, renamed SerpentHood 2026-11-09), the Serpent's sniper duel (67 is still SerpentCharge's and
            // 75 LanternRun's, both in flight).
            // 71 -> 70 on 2026-11-01: WaystationPrototype (76) folded into Waystation (58); 76 is retired and reserved.
            // 70 -> 71 on 2026-11-01: LanternRun (75), the Angler's Time race.
            // 71 -> 72 on 2026-11-07: Thornline (79), the Shrike's Time race (78 was SpeedPainter's on its branch).
            // 72 -> 73 on 2026-11-07: DecoyRun (80), the Jacks' Time race.
            // 73 -> 74 on 2026-11-07: PerchRun (81), the Goby's Time race.
            // 74 -> 75 on 2026-11-07: SlipLine (82), the Honeyguide's Time race.
            // 75 -> 76 on 2026-11-07: Breach (83), the Orca's Time race.
            // 76 -> 77 on 2026-11-09: Jackstraw (85), the Thresher's Charge game. It first took 84, which the Brittle Star's
            // Flatline (84, claude/great-rubin-rur3xs, in flight) had claimed; Shombith gave 84 to Flatline. When both land
            // this becomes 78.
            // 77 -> 78 on 2026-11-09: Flatline (84), the Brittle Star's charge game (Shombith gave it 84 after both claimed it).
            // 78 -> 79 on 2026-11-09: Kelpwood (86), the Angler's Charge game.
            // 79 -> 80 on 2026-11-10: Corona (87), the Manta's Charge game (87 free on every branch that day).
            // 80 -> 81 on 2026-11-10: Harvest (88), the Thresher's Space game (88 free on every recent branch that day).
            // 81 -> 82 on 2026-11-10: Shatterplane (90), the Brittle Star's Space game. It first took 88, which Harvest
            // landed with first; 89 is Glasshouse's on claude/peaceful-cerf-vpl3x8 (in flight), so it moved to 90.
            // 82 -> 83 on 2026-11-11: Glasshouse (89), the Angler's Mass game. It first took 88, which Harvest
            // pushed first; 89 was free on every branch.
            // 83 -> 86 on 2026-11-15: Larder (102), Thornbush (103) and Lancefall (104), the Shrike's Charge, Mass and
            // Space games, on the ids GAME_KIT_ROSTER.md reserved for them (other roster games land beside them).
            // 86 -> 88 on 2026-11-15: Shockfront (119) and Fulmen (120), the Stoat's Charge and Space games, on its reserved ids.
            // 88 -> 91 on 2026-11-15: Spearline (96), Riposte (97) and Palisade (98), the Swordfish's Time, Charge and
            // Mass games, on their reserved ids.
            // 91 -> 94 on 2026-11-15: the Honeyguide's Flitstrike (108), Honeycomb (109) and Woodpecker (110), on its reserved ids.
            // 94 -> 96 on 2026-11-15: Stingherd (117) and Trawl (118), the Jacks' Charge and Space games.
            // 96 -> 99 on 2026-11-15: PodHunt (99), IceShelf (100), DepthCharge (101), the Orca's Charge, Mass and Space
            // games, on the ids Docs/ElementalLoop/GAME_KIT_ROSTER.md reserved for them (parallel sessions build the
            // other rows' games at the same time; each adds its own count).
            // 99 -> 100 on 2026-11-15: Railrush (124), the Urchin's Charge game, on its reserved id.
            // 100 -> 103 on 2026-11-15: Bullrush (121), Windrow (122) and Landslide (123), the Rhino's Charge, Mass and
            // Space games, on their reserved ids.
            // 103 -> 108 on 2026-11-15: Chum (91), Starweave (92), Haul (93), Hedgerow (94) and Longshot (95), rows 1-5 of
            // GAME_KIT_ROSTER.md's reserved ids.
            var values = Enum.GetValues(typeof(GameModes));

            // 108 -> 111 on 2026-11-15: Sentry (105), Warren (106) and CaveIn (107), the Meerkat's Charge, Mass and Space
            // games, on their reserved ids.
            // 111 -> 112 on 2026-11-15: Standoff (125), the Grizzly's Charge game, on the id GAME_KIT_ROSTER.md reserved (row 35).
            // 112 -> 115 on 2026-11-15: CleanerRam (111), Reefbuild (112) and Blastline (113), the Wrasse's Charge, Mass
            // and Space games, on the ids GAME_KIT_ROSTER.md reserved for them (rows 21-23).
            // 115 -> 118 on 2026-11-15: Snap (114), DenBuilder (115), Riptide (116), the Goby & Pistol's Charge, Mass and
            // Space games, on the ids Docs/ElementalLoop/GAME_KIT_ROSTER.md reserved for them.
            // 118 -> 120 on 2026-11-16: Marionette (126) and Gorge (127), the Jewel Wasp's Charge and Space games (rows 36-37).
            // 120 -> 121 on 2026-12-01: Treeline (128), the Squirrel's Mass-Space game.
            // 121 -> 122 on 2026-12-03: Undermine (129), the Meerkat's Mass-Space game.
            // 122 -> 123 on prototype-level: Friction (200), the prototype-level Rhino-hunter crystal race, ported onto
            // bleeding-edge outside the sequential range so it cannot collide with a roster id.
            Assert.AreEqual(123, values.Length,
                "GameModes member count changed. Update tests if a game mode was added/removed.");
        }

        [Test]
        public void GameModes_AllValuesAreUnique()
        {
            // Routed through the shared helper rather than the inline GroupBy the other enums
            // use, because this is the enum that actually collided: it names the colliding
            // MEMBERS, which is the difference between a failure you can read and one you have
            // to go hunting for. See the "Parallel-branch value collisions" region.
            AssertNoDuplicateValues(typeof(GameModes));
        }

        [Test]
        [TestCase(GameModes.Random, 0)]
        [TestCase(GameModes.Multiplayer2v2CoOpVsAI, 30)]
        [TestCase(GameModes.CoOpWildlifeBlitz, 32)]
        [TestCase(GameModes.SkimRace, 33)]
        [TestCase(GameModes.Joust, 34)]
        [TestCase(GameModes.Scurry, 35)]
        // The newest modes are pinned deliberately, not for completeness: Switchback and
        // Drumfire were authored on PARALLEL branches, both claimed 45, and git merged the two
        // additions cleanly into a file that then carried 45 twice. The member that lost its
        // explicit value in that merge took the next IMPLICIT one - a shift no reflection test
        // can see, because the compiler bakes the value in and keeps no record that it was
        // ever written down. Pinning the tail of the enum is the only thing that catches it.
        // It happened a SECOND time while Breakwater was in flight: Tollway took 48 and Headlong
        // 49 on bleeding-edge, so Breakwater moved to 50 at merge. 47 is Drumfire's grave.
        [TestCase(GameModes.Switchback, 45)]
        [TestCase(GameModes.Hijack, 46)]
        [TestCase(GameModes.Tollway, 48)]
        [TestCase(GameModes.Headlong, 49)]
        [TestCase(GameModes.Breakwater, 50)]
        [TestCase(GameModes.Bloomrush, 52)]
        [TestCase(GameModes.Redline, 53)]
        [TestCase(GameModes.GrizzlyCharge, 62)]
        [TestCase(GameModes.GrizzlyTime, 63)]
        [TestCase(GameModes.Slingshot, 64)]
        [TestCase(GameModes.Warpline, 65)]
        [TestCase(GameModes.ThresherTime, 66)]
        [TestCase(GameModes.WrasseRun, 68)]
        [TestCase(GameModes.BurrowRun, 71)]
        [TestCase(GameModes.ScarabRally, 72)]
        [TestCase(GameModes.SerpentTime, 73)]
        [TestCase(GameModes.BrittleStarTime, 74)]
        [TestCase(GameModes.Thornline, 79)]
        [TestCase(GameModes.DecoyRun, 80)]
        [TestCase(GameModes.PerchRun, 81)]
        [TestCase(GameModes.SlipLine, 82)]
        [TestCase(GameModes.Breach, 83)]
        [TestCase(GameModes.Flatline, 84)]
        [TestCase(GameModes.Corona, 87)]
        [TestCase(GameModes.Shatterplane, 90)]
        [TestCase(GameModes.Chum, 91)]
        [TestCase(GameModes.Starweave, 92)]
        [TestCase(GameModes.Haul, 93)]
        [TestCase(GameModes.Hedgerow, 94)]
        [TestCase(GameModes.Longshot, 95)]
        [TestCase(GameModes.Spearline, 96)]
        [TestCase(GameModes.Riposte, 97)]
        [TestCase(GameModes.Palisade, 98)]
        [TestCase(GameModes.Shockfront, 119)]
        [TestCase(GameModes.Fulmen, 120)]
        [TestCase(GameModes.Sentry, 105)]
        [TestCase(GameModes.Warren, 106)]
        [TestCase(GameModes.CaveIn, 107)]
        [TestCase(GameModes.Standoff, 125)]
        [TestCase(GameModes.Marionette, 126)]
        [TestCase(GameModes.Gorge, 127)]
        [TestCase(GameModes.Treeline, 128)]
        [TestCase(GameModes.Undermine, 129)]
        public void GameModes_KeyValues_AreCorrect(GameModes mode, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)mode,
                $"GameModes.{mode} value changed. This will break saved game mode selections.");
        }

        [Test]
        public void GameModes_AllValuesAreNonNegative()
        {
            foreach (GameModes mode in Enum.GetValues(typeof(GameModes)))
            {
                Assert.GreaterOrEqual((int)mode, 0,
                    $"GameModes.{mode} has negative value {(int)mode}. Game modes should be non-negative.");
            }
        }

        [Test]
        public void GameModes_MultiplayerModes_AreFlaggedMultiplayerOnTheirCards()
        {
            // A multiplayer mode is marked by its card's SO_Game.IsMultiplayer, not by its name:
            // the domain modes were named Joust and Scurry when they replaced the Multiplayer*
            // prototypes, so the old "name contains Multiplayer" convention no longer holds.
            var multiplayerModes = new[]
            {
                GameModes.Multiplayer2v2CoOpVsAI,
                GameModes.CoOpWildlifeBlitz,
                GameModes.Joust,
                GameModes.Scurry
            };

            var cards = UnityEditor.AssetDatabase.FindAssets("t:SO_Game")
                .Select(UnityEditor.AssetDatabase.GUIDToAssetPath)
                .Select(UnityEditor.AssetDatabase.LoadAssetAtPath<CosmicShore.ScriptableObjects.SO_Game>)
                .Where(card => card)
                .ToList();

            foreach (var mode in multiplayerModes)
            {
                var forMode = cards.Where(card => card.Mode == mode).ToList();
                Assert.IsNotEmpty(forMode, $"Multiplayer mode {mode} has no SO_Game card.");
                foreach (var card in forMode)
                    Assert.IsTrue(card.IsMultiplayer,
                        $"{UnityEditor.AssetDatabase.GetAssetPath(card)} is the {mode} card and must set IsMultiplayer.");
            }
        }

        #endregion

        #region Element

        [Test]
        public void Element_HasExpectedMemberCount()
        {
            var values = Enum.GetValues(typeof(Element));
            Assert.AreEqual(6, values.Length,
                "Element member count changed.");
        }

        [Test]
        [TestCase(Element.None, 0)]
        [TestCase(Element.Charge, 1)]
        [TestCase(Element.Mass, 2)]
        [TestCase(Element.Space, 3)]
        [TestCase(Element.Time, 4)]
        [TestCase(Element.Omni, 5)]
        public void Element_HasCorrectIntegerValue(Element element, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)element,
                $"Element.{element} value changed from {expectedValue}. This breaks crystal and XP data.");
        }

        [Test]
        public void Element_AllValuesAreUnique()
        {
            var values = Enum.GetValues(typeof(Element)).Cast<int>().ToList();
            var duplicates = values.GroupBy(v => v).Where(g => g.Count() > 1).Select(g => g.Key);
            Assert.IsEmpty(duplicates, "Duplicate integer values found in Element.");
        }

        [Test]
        public void Element_CoreElements_ArePositive()
        {
            // The four core gameplay elements must be positive.
            Assert.Greater((int)Element.Charge, 0);
            Assert.Greater((int)Element.Mass, 0);
            Assert.Greater((int)Element.Space, 0);
            Assert.Greater((int)Element.Time, 0);
        }

        #endregion

        #region ShipActions

        [Test]
        [TestCase(ShipActions.Boost, 1)]
        [TestCase(ShipActions.Invulnerability, 2)]
        [TestCase(ShipActions.Drift, 16)]
        [TestCase(ShipActions.ExplosiveAcorn, 20)]
        public void ShipActions_HasCorrectIntegerValue(ShipActions action, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)action,
                $"ShipActions.{action} value changed. This breaks action bindings in saved data.");
        }

        [Test]
        public void ShipActions_AllValuesAreUnique()
        {
            var values = Enum.GetValues(typeof(ShipActions)).Cast<int>().ToList();
            var duplicates = values.GroupBy(v => v).Where(g => g.Count() > 1).Select(g => g.Key);
            Assert.IsEmpty(duplicates, "Duplicate integer values found in ShipActions.");
        }

        [Test]
        public void ShipActions_AllValuesArePositive()
        {
            foreach (ShipActions action in Enum.GetValues(typeof(ShipActions)))
            {
                Assert.Greater((int)action, 0,
                    $"ShipActions.{action} should have a positive value.");
            }
        }

        #endregion

        #region ResourceType

        [Test]
        [TestCase(ResourceType.Gauge, 0)]
        [TestCase(ResourceType.Item, 1)]
        public void ResourceType_HasCorrectIntegerValue(ResourceType type, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)type);
        }

        [Test]
        public void ResourceType_HasExpectedMemberCount()
        {
            Assert.AreEqual(2, Enum.GetValues(typeof(ResourceType)).Length);
        }

        #endregion

        #region PrismscapeDimension

        // The values ARE the dimension (0D singleton .. 3D volume) - consumers may do
        // arithmetic/ordering on them, so drift here is worse than a wrong label.
        [Test]
        [TestCase(PrismscapeDimension.Singleton, 0)]
        [TestCase(PrismscapeDimension.Trail, 1)]
        [TestCase(PrismscapeDimension.Surface, 2)]
        [TestCase(PrismscapeDimension.Volume, 3)]
        public void PrismscapeDimension_ValueIsTheDimension(PrismscapeDimension d, int expectedValue)
        {
            Assert.AreEqual(expectedValue, (int)d);
        }

        [Test]
        public void PrismscapeDimension_HasExpectedMemberCount()
        {
            Assert.AreEqual(4, Enum.GetValues(typeof(PrismscapeDimension)).Length);
        }

        #endregion

        #region Parallel-branch value collisions

        // WHY THIS REGION EXISTS:
        // Switchback and Drumfire were built on parallel branches and both claimed mode 45,
        // metric 9 and comeback source 8. git merged the two additions cleanly - a merge sees
        // two files each adding a line at a different place and has no idea the lines say the
        // same number - and the result compiled, ran, and shipped an enum carrying each value
        // twice. The comeback's ScoreDifferenceSource came out worse than the other two: the
        // member that lost its explicit value in the merge silently took the next IMPLICIT one
        // and landed on Jousts = 7, so a mode's comeback layer read another mode's stat. (That
        // enum is retired - the comeback now reads ScoringRuleSO.DomainValue - but the lesson
        // stands for every enum left here.)
        //
        // The "always assign explicit values" comment at the top of each of those enums cannot
        // prevent this - both branches DID assign explicit values, and both were right in
        // isolation. Only a check over the whole enum sees it. The duplicate check below names
        // the colliding MEMBERS rather than just the value, because "duplicate value 9" sends
        // you looking through an enum by hand while "9 = SwitchesThreaded, VolumeDestroyed"
        // is the whole diagnosis.

        [Test]
        public void ScoringMetric_AllValuesAreUnique()
        {
            AssertNoDuplicateValues(typeof(ScoringMetric));
        }

        // GameModes' own uniqueness test lives up in the GameModes region with every other
        // enum's, so it stays findable where a reader expects it; it routes through the same
        // helper for the same named diagnosis.

        /// <summary>
        /// Fails when two members of <paramref name="enumType"/> share an integer value, naming
        /// every colliding member. Reads the NAMES rather than the values, because
        /// <see cref="Enum.GetValues"/> yields one entry per member and a duplicate is only
        /// visible once you can say which two members produced it.
        /// </summary>
        static void AssertNoDuplicateValues(Type enumType)
        {
            var collisions = Enum.GetNames(enumType)
                .Select(name => new
                {
                    Name = name,
                    Value = Convert.ToInt64(Enum.Parse(enumType, name)),
                })
                .GroupBy(member => member.Value)
                .Where(group => group.Count() > 1)
                .Select(group => $"{group.Key} = " + string.Join(", ", group.Select(m => m.Name)))
                .ToList();

            Assert.IsEmpty(collisions,
                $"Duplicate integer values in {enumType.Name} - two members serialize as the " +
                "same number, so every asset referencing either one is ambiguous:\n" +
                string.Join("\n", collisions));
        }

        #endregion
    }
}
#endif
