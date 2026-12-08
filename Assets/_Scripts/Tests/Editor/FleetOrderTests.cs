#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fleet's one order (<see cref="FleetOrderSO"/>): the Hangar's list leads with the six vessels Shombith named
    /// (2026-11-29), and every set of a card's hulls is sorted by it without dropping or duplicating one.
    /// </summary>
    [TestFixture]
    public class FleetOrderTests
    {
        static readonly VesselClassType[] Lead =
        {
            VesselClassType.Sparrow, VesselClassType.Squirrel, VesselClassType.Dolphin,
            VesselClassType.TigerMoth, VesselClassType.Swordfish, VesselClassType.Thresher,
        };

        [Test]
        public void Sort_PutsTheOrderFirst_AndKeepsTheRestInTheirOwnOrder()
        {
            var order = new List<VesselClassType>(Lead) { VesselClassType.Manta };
            var given = new[] { VesselClassType.Rhino, VesselClassType.Manta, VesselClassType.Thresher, VesselClassType.Urchin, VesselClassType.Sparrow };
            var sorted = FleetOrderSO.Sort(given, c => c, order);
            Assert.AreEqual(new[] { VesselClassType.Sparrow, VesselClassType.Thresher, VesselClassType.Manta, VesselClassType.Rhino, VesselClassType.Urchin }, sorted);
        }

        [Test]
        public void Sort_WithNoOrder_ChangesNothing()
        {
            var given = new[] { VesselClassType.Rhino, VesselClassType.Sparrow };
            Assert.AreEqual(given, FleetOrderSO.Sort(given, c => c, null));
            Assert.AreEqual(given, FleetOrderSO.Sort(given, c => c, new List<VesselClassType>()));
        }

        [Test]
        public void TheHangarList_LeadsWithTheSixNamedVessels()
        {
            // Read off the asset's text (no AssetDatabase), so the order is pinned even before an import.
            string list = File.ReadAllText("Assets/_SO_Assets/Classes/SO_Classlist_Classes.asset");
            var guids = Regex.Matches(list, @"guid: (\w+), type: 2").Cast<Match>().Select(m => m.Groups[1].Value).Take(Lead.Length).ToList();
            var classes = guids.Select(ClassOf).ToArray();
            Assert.AreEqual(Lead, classes);
        }

        static VesselClassType ClassOf(string guid)
        {
            foreach (var meta in Directory.GetFiles("Assets/_SO_Assets/Classes", "*.asset.meta"))
            {
                if (!File.ReadAllText(meta).Contains("guid: " + guid)) continue;
                var m = Regex.Match(File.ReadAllText(meta.Substring(0, meta.Length - 5)), @"(?m)^  Class: (-?\d+)$");
                if (m.Success) return (VesselClassType)int.Parse(m.Groups[1].Value);
            }
            return VesselClassType.Any;
        }
    }
}
#endif
