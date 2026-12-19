using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using SlotData = CosmicShore.Gameplay.FloraNetworkSync.FloraSlotData;
using SlotState = CosmicShore.Gameplay.FloraNetworkSync.SlotState;
using SpeciesSource = CosmicShore.Gameplay.FloraNetworkSync.SpeciesSource;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The flora slot is the one record a late joiner rebuilds a whole forest from, so every planting fact has to
    /// survive the pack, the wire and the unpack (Docs/ECOSYSTEM_NETWORK_SYNC.md §4, protocol 51). Each test plants
    /// a defect the packing could have: a dropped field, a field Equals does not see (a NetworkList never sends a
    /// write its Equals calls unchanged), a quaternion whose sign flips, a coordinate past the range.
    ///
    /// The per-class seam tests below hold the two planting facts the spawn arguments cannot carry: the ATTITUDE a
    /// family that turns itself on Plant() must stand in, and the BIRTH a threat-grove daughter is paid from.
    /// </summary>
    public class FloraSlotDataTests
    {
        static SlotData Sample(Vector3? up = null, bool offspring = true, SpeciesSource source = SpeciesSource.Catalog) =>
            SlotData.Create(new Vector3(-1234.56f, 78.9f, 2047.03f), Quaternion.Euler(31f, -147f, 211f), up,
                source, 517, 3, Domains.Ruby, Element.Space, SlotState.Alive, offspring);

        [Test]
        public void EveryPlantingFactSurvivesThePack()
        {
            var up = new Vector3(0.3f, -0.8f, -0.52f).normalized;
            var slot = Sample(up);

            Assert.That(Vector3.Distance(slot.CellRelativePosition, new Vector3(-1234.56f, 78.9f, 2047.03f)),
                Is.LessThanOrEqualTo(0.5f / SlotData.PositionQuantaPerUnit * Mathf.Sqrt(3f) + 1e-3f), "position");
            Assert.That(Quaternion.Angle(slot.Rotation, Quaternion.Euler(31f, -147f, 211f)), Is.LessThan(0.01f), "rotation");
            Assert.IsTrue(slot.TryGetUp(out var gotUp), "the site's up was dropped");
            Assert.That(Vector3.Angle(gotUp, up), Is.LessThan(1.5f), "up");
            Assert.AreEqual(SpeciesSource.Catalog, slot.Source);
            Assert.AreEqual(517, slot.Species);
            Assert.AreEqual(3, slot.PaletteIndex);
            Assert.AreEqual(Domains.Ruby, slot.Domain);
            Assert.AreEqual(Element.Space, slot.Element);
            Assert.AreEqual(SlotState.Alive, slot.State);
            Assert.IsTrue(slot.Offspring);
        }

        [Test]
        public void EveryDomainAndElementFitsItsBits()
        {
            foreach (Domains d in System.Enum.GetValues(typeof(Domains)))
            foreach (Element e in System.Enum.GetValues(typeof(Element)))
            {
                var slot = SlotData.Create(Vector3.zero, Quaternion.identity, null, SpeciesSource.Profile, 0, -1, d, e,
                    SlotState.Withered, false);
                Assert.AreEqual(d, slot.Domain, $"{d} does not fit the slot's domain bits");
                Assert.AreEqual(e, slot.Element, $"{e} does not fit the slot's element bits");
                Assert.AreEqual(SlotState.Withered, slot.State);
                Assert.AreEqual(-1, slot.PaletteIndex);
                Assert.IsFalse(slot.HasUp);
                Assert.IsFalse(slot.Offspring);
            }
        }

        /// <summary>q and -q are one attitude; the packer drops the largest component and sends the sign that makes
        /// it positive. A sign error rebuilds a different attitude for exactly half the plants.</summary>
        [Test]
        public void EveryAttitudeComesBackWithinAHundredthOfADegree()
        {
            var rng = new System.Random(51);
            for (int i = 0; i < 2000; i++)
            {
                var q = new Quaternion((float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1),
                    (float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1)).normalized;
                var slot = SlotData.Create(Vector3.zero, q, null, SpeciesSource.Profile, 0, -1, Domains.Jade,
                    Element.Time, SlotState.Alive, false);
                Assert.That(Quaternion.Angle(slot.Rotation, q), Is.LessThan(0.01f), $"attitude {q}");
            }
        }

        [Test]
        public void EveryUpComesBackWithinTwoDegrees()
        {
            var rng = new System.Random(7);
            for (int i = 0; i < 2000; i++)
            {
                var n = new Vector3((float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1),
                    (float)(rng.NextDouble() * 2 - 1));
                if (n.sqrMagnitude < 1e-4f) continue;
                n.Normalize();
                var slot = SlotData.Create(Vector3.zero, Quaternion.identity, n, SpeciesSource.Profile, 0, -1,
                    Domains.Jade, Element.Time, SlotState.Alive, false);
                Assert.IsTrue(slot.TryGetUp(out var got));
                Assert.That(Vector3.Angle(got, n), Is.LessThan(2f), $"up {n}");
            }
        }

        [Test]
        public void TheRangeIsWhatThePackerCanHold()
        {
            float edge = SlotData.PositionRange - 1f;
            Assert.IsTrue(SlotData.InRange(new Vector3(edge, -edge, edge)));
            Assert.IsFalse(SlotData.InRange(new Vector3(SlotData.PositionRange + 1f, 0f, 0f)));

            var slot = SlotData.Create(new Vector3(edge, -edge, 0.03125f), Quaternion.identity, null,
                SpeciesSource.Profile, 0, -1, Domains.Gold, Element.Mass, SlotState.Alive, false);
            Assert.That(Vector3.Distance(slot.CellRelativePosition, new Vector3(edge, -edge, 0.03125f)), Is.LessThan(0.05f),
                "a root at the edge of the range wrapped round");
        }

        [Test]
        public void WitheringChangesTheStateAndNothingElse()
        {
            var alive = Sample(Vector3.up);
            var dead = alive.WithState(SlotState.Withered);
            Assert.AreEqual(SlotState.Withered, dead.State);
            Assert.AreEqual(alive.Position, dead.Position);
            Assert.AreEqual(alive.Species, dead.Species);
            Assert.AreEqual(alive.Up, dead.Up);
            Assert.AreEqual(alive.PaletteIndex, dead.PaletteIndex);
            Assert.AreEqual(alive.Rotation, dead.Rotation);
            Assert.AreEqual(alive.Domain, dead.Domain);
            Assert.AreEqual(alive.Element, dead.Element);
            Assert.AreEqual(alive.Offspring, dead.Offspring);
            Assert.IsFalse(alive.Equals(dead), "a wither Equals calls unchanged is a wither NetworkList never sends");
        }

        /// <summary>NetworkList sends a write only when Equals says the value changed: bump each stored field in turn
        /// and Equals has to notice every one. By reflection, so the next field is covered too.</summary>
        [Test]
        public void EveryStoredFieldParticipatesInEquality()
        {
            var fields = typeof(SlotData).GetFields(BindingFlags.Public | BindingFlags.Instance);
            Assert.IsNotEmpty(fields);
            foreach (var f in fields)
            {
                object a = Sample(Vector3.up);
                object b = Sample(Vector3.up);
                f.SetValue(b, Bump(f.GetValue(b)));
                Assert.IsFalse(((SlotData)a).Equals((SlotData)b), $"FloraSlotData.{f.Name} is not in Equals");
            }
        }

        /// <summary>The wire: every stored field through NetworkSerialize and back, and the measured size a slot
        /// costs (the number the late-join payload is priced in).</summary>
        [Test]
        public void TheSlotCrossesTheWireWholeAtItsStatedSize()
        {
            var sent = Sample(new Vector3(0f, 0.6f, 0.8f));
            using var writer = new FastBufferWriter(64, Allocator.Temp);
            writer.WriteNetworkSerializable(sent);
            Assert.AreEqual(SlotData.WireBytesPerSlot, writer.Length, "bytes per slot");

            using var reader = new FastBufferReader(writer, Allocator.Temp);
            reader.ReadNetworkSerializable(out SlotData got);
            foreach (var f in typeof(SlotData).GetFields(BindingFlags.Public | BindingFlags.Instance))
                Assert.AreEqual(f.GetValue(sent), f.GetValue(got), $"FloraSlotData.{f.Name} is not in NetworkSerialize");
        }

        static object Bump(object v) => v switch
        {
            ulong u => u ^ 1UL,
            ushort s => (ushort)(s ^ 1),
            sbyte sb => (sbyte)(sb ^ 1),
            _ => throw new System.NotSupportedException($"FloraSlotDataTests cannot bump a {v?.GetType()}: add it here"),
        };

        /// <summary>The slot list spawns after the cell has planted (the boot grows the lava lamp before the Relay host
        /// starts, B36), so it lists the standing forest when it spawns; and a plant that buds while a swap is in flight
        /// is named by the catalog, because a profile index taken then points into the config that is leaving.</summary>
        [Test]
        public void TheListAdoptsTheStandingForestAndNeverNamesAPlantByAProfileMidSwap()
        {
            var synced = ScriptableObject.CreateInstance<CosmicShore.Utility.FloraConfigurationSO>();
            try
            {
                Assert.IsTrue(FloraNetworkSync.ShouldAdopt(synced, dying: false), "a standing plant of a replicated species was not listed");
                Assert.IsFalse(FloraNetworkSync.ShouldAdopt(synced, dying: true), "a dying plant was listed: its wither can no longer be sent");
                Assert.IsFalse(FloraNetworkSync.ShouldAdopt(null, dying: false));
            }
            finally { Object.DestroyImmediate(synced); }
            Assert.IsTrue(FloraNetworkSync.UseProfileIndex(cellIsSwapping: false));
            Assert.IsFalse(FloraNetworkSync.UseProfileIndex(cellIsSwapping: true),
                "a profile index taken mid-swap names a species of the OLD profile; every peer resolves it against the NEW one");
        }

        // ── the per-class seam: the planting facts the spawn arguments cannot carry ──

        /// <summary>The Borromean turns itself to a random face on Plant(); a replicated copy must stand in its
        /// server's face, or every peer shows a different face of the same plant.</summary>
        [Test]
        public void ABorromeanStandsInItsServersFace() =>
            AssertStandsInPinnedAttitude<BorromeanFlora>();

        [Test]
        public void AHiveStandsInItsServersAttitude() =>
            AssertStandsInPinnedAttitude<BeeHiveFlora>();

        /// <summary>The breathing crystal keeps a non-identity spawn turn; the pin also holds a server crystal that
        /// happened to stand at identity (the defect: re-aimed along the site's up).</summary>
        [Test]
        public void ABreathingCrystalStandsInItsServersPoseEvenAtIdentity()
        {
            var go = new GameObject("replicated breathing crystal");
            try
            {
                var flora = go.AddComponent<BreathingCrystalFlora>();
                flora.SetPlantPositionOverride(new Vector3(10f, 20f, 30f), Vector3.right);
                flora.ApplyReplicatedPlanting(Quaternion.identity, offspring: false);
                flora.Plant();
                Assert.That(Quaternion.Angle(go.transform.rotation, Quaternion.identity), Is.LessThan(0.01f));
                Assert.AreEqual(new Vector3(10f, 20f, 30f), go.transform.position);
            }
            finally { Object.DestroyImmediate(go); }
        }

        static void AssertStandsInPinnedAttitude<T>() where T : Flora
        {
            var pinned = Quaternion.Euler(12f, 250f, -40f);
            for (int i = 0; i < 4; i++)
            {
                var go = new GameObject($"replicated {typeof(T).Name}");
                try
                {
                    var flora = go.AddComponent<T>();
                    flora.SetPlantPositionOverride(new Vector3(5f, -6f, 7f));
                    flora.ApplyReplicatedPlanting(pinned, offspring: false);
                    flora.Plant();
                    Assert.That(Quaternion.Angle(go.transform.rotation, pinned), Is.LessThan(0.01f),
                        $"{typeof(T).Name} turned itself instead of standing in the replicated attitude");
                    Assert.AreEqual(new Vector3(5f, -6f, 7f), go.transform.position);
                }
                finally { Object.DestroyImmediate(go); }
            }
        }

        /// <summary>A threat-grove daughter is paid from her colony's reserve; a replicated copy that forgot it was
        /// born would bring a body of her own and mint mass on every client.</summary>
        [Test]
        public void AReplicatedThreatDaughterIsPaidFromHerColony()
        {
            AssertBudded<SnapTrapFlora>();
            AssertBudded<PhysarumSclerotium>();
        }

        static void AssertBudded<T>() where T : Flora
        {
            var go = new GameObject($"replicated {typeof(T).Name}");
            try
            {
                var flora = go.AddComponent<T>();
                var budded = typeof(T).GetField("_budded", BindingFlags.NonPublic | BindingFlags.Instance);
                Assert.NotNull(budded, $"{typeof(T).Name}._budded was renamed: update this test");
                flora.ApplyReplicatedPlanting(Quaternion.identity, offspring: false);
                Assert.IsFalse((bool)budded.GetValue(flora), "a SEEDED copy must bring her own body");
                Assert.IsFalse(flora.IsOffspring);
                flora.ApplyReplicatedPlanting(Quaternion.identity, offspring: true);
                Assert.IsTrue((bool)budded.GetValue(flora), $"a replicated {typeof(T).Name} daughter is not paid from her colony");
                Assert.IsTrue(flora.IsOffspring);
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
