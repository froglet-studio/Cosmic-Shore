#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The breathing crystal (Docs/ECOSYSTEM.md 37.15): a quasicrystal flora whose struts glide
    /// between lattice places in symmetric sets while the cages they close decide each strut's
    /// state. Each element watches one kind of cage and wears one state on it (37.16). Everything
    /// it does at play time is a cursor walking its element's baked table, so the tests hold the
    /// tables, the cursor and the shipped assets to what the bake promised: every table loads and
    /// speaks the lattice's own axes, the four agree on where the struts go and differ only in
    /// which cage they watch, the crystal reaches its resting shape and comes back to it every
    /// lap, a frame budget never tears a symmetric set, and the Breathing Crystals cell holds
    /// three crystals of each element and nothing else.
    /// </summary>
    public class BreathingCrystalTests
    {
        const string CellPath = "Assets/_SO_Assets/Cell Configs/Breathing Crystals Cell/Breathing Crystals Cell Config.asset";
        const string PrefabPath = "Assets/_Prefabs/FloraAndFauna/BreathingCrystalFlora.prefab";
        const string MenuScenePath = "Assets/_Scenes/Menu_Main.unity";
        const string Author = "Tools/Build/author_breathing_crystal_assets.py";

        static readonly Element[] Elements = { Element.Charge, Element.Mass, Element.Space, Element.Time };

        static BreathingCrystalTable Table(Element element = Element.Time)
        {
            BreathingCrystalTable.ResetStatics();
            var table = BreathingCrystalTable.For(element);
            Assert.IsNotNull(table,
                $"Resources/{BreathingCrystalTable.ResourcePathFor(element)}.bytes is missing or damaged - run {Author}.");
            return table;
        }

        /// <summary>A body that only keeps count, and checks every order against its own book.</summary>
        sealed class Book : IBreathingCrystalBody
        {
            public readonly bool[] Standing;
            public readonly byte[] Wears;
            public int Struts, Orders, Faults;

            public Book(int places)
            {
                Standing = new bool[places];
                Wears = new byte[places];
            }

            public void StandUp(int place, bool fromHeart)
            {
                Orders++;
                if (Standing[place]) Faults++;
                Standing[place] = true;
                Wears[place] = 0;
                Struts++;
            }

            public void DrawIn(int place)
            {
                Orders++;
                if (!Standing[place]) Faults++;
                Standing[place] = false;
                Wears[place] = 0;
                Struts--;
            }

            public void Glide(int from, int to)
            {
                Orders++;
                if (!Standing[from] || Standing[to]) Faults++;
                Standing[from] = false;
                Standing[to] = true;
                Wears[to] = Wears[from];
                Wears[from] = 0;
            }

            public void Wear(int place, int cageClass)
            {
                Orders++;
                if (!Standing[place]) Faults++;
                Wears[place] = (byte)cageClass;
            }

            public uint Hash()
            {
                uint hash = 2166136261u;
                for (int i = 0; i < Standing.Length; i++)
                {
                    hash ^= (uint)(Standing[i] ? Wears[i] + 1 : 0);
                    hash *= 16777619u;
                }
                return hash;
            }
        }

        [Test]
        public void EveryElement_HasItsOwnTable_AndTheyDifferOnlyInTheCageTheyWatch()
        {
            // Garrett, 2026-12-12: Mass shields thin rhombohedra, Charge makes icosahedra dangerous,
            // Space shields rhombic dodecahedra, Time makes triacontahedra dangerous.
            var family = new Dictionary<Element, int>
            {
                { Element.Mass, BreathingCrystalTable.ThinRhombohedron },
                { Element.Charge, BreathingCrystalTable.RhombicIcosahedron },
                { Element.Space, BreathingCrystalTable.RhombicDodecahedron },
                { Element.Time, BreathingCrystalTable.RhombicTriacontahedron },
            };
            BreathingCrystalTable.ResetStatics();
            var time = BreathingCrystalTable.For(Element.Time);
            Assert.IsNotNull(time);
            foreach (var element in Elements)
            {
                var table = BreathingCrystalTable.For(element);
                Assert.IsNotNull(table,
                    $"Resources/{BreathingCrystalTable.ResourcePathFor(element)}.bytes is missing or damaged - run {Author}.");
                Assert.AreEqual(family[element], (int)table.Family, $"{element} watches the wrong cage.");
                Assert.AreSame(table, BreathingCrystalTable.For(element), $"{element}: the table was parsed twice.");

                // The struts move the same way whatever the element; only the states differ.
                Assert.AreEqual(time.PlaceCount, table.PlaceCount, $"{element}: a different lattice.");
                Assert.AreEqual(time.StrutCount, table.StrutCount, $"{element}: a different resting shape.");
                Assert.AreEqual(time.HeartCount, table.HeartCount);
                Assert.AreEqual(time.Period, table.Period, 1e-4f, $"{element}: a different breath.");
                Assert.AreEqual(time.Reach, table.Reach, 1e-4f);
                for (int i = 0; i < table.PlaceCount; i += 97)
                    Assert.Less((time.PlaceMid[i] - table.PlaceMid[i]).magnitude, 1e-4f, $"{element}: place {i} moved.");
            }
            Assert.AreSame(time, BreathingCrystalTable.For(Element.None), "an element with no rule breathes as Time does.");
        }

        [Test]
        public void EveryElement_PlaysItsLoopHome_AndBothStateChangesHappen()
        {
            foreach (var element in Elements)
            {
                var table = Table(element);
                var player = new BreathingCrystalPlayer(table);
                var book = new Book(table.PlaceCount);
                player.Advance(table.GrownAt - 0.5, book);
                Assert.AreEqual(0, book.Faults, $"{element}: growth contradicted itself.");
                Assert.AreEqual(table.StrutCount, book.Struts, $"{element}: growth did not lay every resting strut.");
                uint resting = book.Hash();
                int caged = 0;
                for (int i = 0; i < table.PlaceCount; i++)
                    if (book.Standing[i] && book.Wears[i] == BreathingCrystalTable.Caged) caged++;
                Assert.Greater(caged, 0, $"{element}: no cage is closed at rest, so the crystal shows no state.");
                Assert.Less(caged, table.StrutCount, $"{element}: every strut is caged at rest, so the crystal shows one state.");

                int orders = book.Orders;
                player.Advance(table.GrownAt - player.Clock + 1e-4, book);
                Assert.IsTrue(player.Grown);
                // A hair short of the lap's end: its last order has played, the next lap's first has not.
                player.Advance(table.Period - player.Clock - 1e-5, book);
                Assert.AreEqual(0, book.Faults, $"{element}: an order contradicted the crystal's own state.");
                Assert.Greater(book.Orders, orders, $"{element}: the loop is empty.");
                Assert.AreEqual(resting, book.Hash(), $"{element}: the loop does not close.");
            }
        }

        [Test]
        public void TheTable_Loads_AndIsWhole()
        {
            var table = Table();
            Assert.Greater(table.PlaceCount, table.StrutCount, "the crystal needs spare places to breathe into.");
            Assert.Greater(table.StrutCount, 1000);
            Assert.Greater(table.HeartCount, 0);
            Assert.Greater(table.Period, 10f);
            Assert.Greater(table.Growth.Count, 0);
            Assert.Greater(table.Loop.Count, 0);
            Assert.AreEqual(table.PlaceCount, table.PlaceMid.Length);
            Assert.AreEqual(table.PlaceCount, table.PlaceAxis.Length);
            Assert.AreEqual(table.PlaceCount, table.PlaceHeart.Length);
            for (int i = 1; i < table.Loop.Count; i++)
                Assert.GreaterOrEqual(table.Loop.Time[i], table.Loop.Time[i - 1], "the loop's entries are out of order.");
            for (int i = 0; i < table.PlaceCount; i++)
                Assert.LessOrEqual(table.PlaceMid[i].magnitude, table.Reach + 0.51f, "a place lies outside the crystal's stated reach.");
        }

        [Test]
        public void TheTable_SpeaksTheLatticesOwnAxes()
        {
            var table = Table();
            Assert.AreEqual(QuasicrystalLatticeData.AxisCount, table.Axes.Length);
            for (int axis = 0; axis < table.Axes.Length; axis++)
            {
                var want = QuasicrystalLatticeData.AxisUnit(axis);
                Assert.Less((table.Axes[axis] - want).magnitude, 1e-4f,
                    $"axis {axis}: the bake and the lattice disagree, so every strut would point the wrong way.");
            }
            Assert.Less((table.Rays[0] - Vector3.forward).magnitude, 1e-4f,
                "the five-fold ray is the axis the flora turns toward its growth direction.");
        }

        [Test]
        public void TheTable_RefusesADamagedFile()
        {
            var asset = Resources.Load<TextAsset>(BreathingCrystalTable.ResourcePathFor(Element.Time));
            Assert.IsNotNull(asset);
            var bytes = asset.bytes;
            Assert.IsTrue(BreathingCrystalTable.TryParse(bytes, out _, out _));

            var flipped = (byte[])bytes.Clone();
            flipped[flipped.Length / 2] ^= 0x10;
            Assert.IsFalse(BreathingCrystalTable.TryParse(flipped, out _, out string problem));
            StringAssert.Contains("checksum", problem);

            var cut = new byte[bytes.Length / 2];
            System.Array.Copy(bytes, cut, cut.Length);
            Assert.IsFalse(BreathingCrystalTable.TryParse(cut, out _, out _));
        }

        [Test]
        public void TheCrystal_GrowsToItsRestingShape_AndEveryLapEndsOnIt()
        {
            var table = Table();
            var player = new BreathingCrystalPlayer(table);
            var book = new Book(table.PlaceCount);

            player.Advance(table.GrownAt - 0.5, book);
            Assert.AreEqual(0, book.Faults);
            Assert.AreEqual(table.StrutCount, book.Struts, "growth did not lay every resting strut.");
            for (int i = 0; i < table.Home.Length; i++)
                Assert.IsTrue(book.Standing[table.Home[i]], "a resting place is empty after growth.");
            uint resting = book.Hash();

            player.Advance(table.GrownAt - player.Clock + 1e-4, book);
            Assert.IsTrue(player.Grown);
            for (int lap = 1; lap <= 3; lap++)
            {
                // Stop a hair short of the lap's end: its last order has played, the next lap's first has not.
                player.Advance(table.Period - player.Clock - 1e-5, book);
                Assert.AreEqual(lap - 1, player.Laps);
                Assert.AreEqual(0, book.Faults, $"lap {lap}: an order contradicted the crystal's own state.");
                Assert.AreEqual(table.StrutCount, book.Struts, $"lap {lap}: the crystal did not come home.");
                Assert.AreEqual(resting, book.Hash(), $"lap {lap}: the loop does not close.");
                player.Advance(2e-5, book);
            }
            Assert.AreEqual(3, player.Laps);
        }

        [Test]
        public void ABudget_NeverTearsASymmetricSet_AndTheCrystalStillComesHome()
        {
            var table = Table();
            var player = new BreathingCrystalPlayer(table);
            var book = new Book(table.PlaceCount);
            var unbudgeted = new Book(table.PlaceCount);
            new BreathingCrystalPlayer(table).Advance(table.GrownAt - 0.5, unbudgeted);

            // A budget of one order a frame: every structural set must still arrive whole, and no more than one.
            int frames = 0;
            while (!player.Grown && player.Clock < table.GrownAt - 0.5 && frames++ < 200000)
            {
                int before = book.Struts;
                player.Advance(1.0 / 60.0, book, maxEvents: 1);
                Assert.LessOrEqual(Mathf.Abs(book.Struts - before), 5, "a frame laid more than one symmetric set.");
                Assert.AreEqual(0, book.Faults);
            }
            Assert.IsFalse(player.Grown);
            Assert.AreEqual(table.StrutCount, book.Struts, "a starved crystal never finished growing.");
            Assert.AreEqual(unbudgeted.Hash(), book.Hash(), "a starved crystal grew a different shape.");
        }

        [Test]
        public void TheConfig_Loads_AndNamesEachElementsState()
        {
            BreathingCrystals.InvalidateConfig();
            var config = BreathingCrystals.Config;
            Assert.IsNotNull(config, $"Resources/{BreathingCrystals.ConfigResourcePath}.asset is missing - run {Author}.");
            foreach (var element in Elements)
                Assert.AreEqual(BreathingCrystalStrutState.Bare, config.StateFor(element, BreathingCrystalTable.NoCage),
                    $"{element}: a strut on no complete cage is bare.");
            Assert.AreEqual(BreathingCrystalStrutState.Shield, config.StateFor(Element.Mass, BreathingCrystalTable.Caged));
            Assert.AreEqual(BreathingCrystalStrutState.Danger, config.StateFor(Element.Charge, BreathingCrystalTable.Caged));
            Assert.AreEqual(BreathingCrystalStrutState.Shield, config.StateFor(Element.Space, BreathingCrystalTable.Caged));
            Assert.AreEqual(BreathingCrystalStrutState.Danger, config.StateFor(Element.Time, BreathingCrystalTable.Caged));
            Assert.GreaterOrEqual(config.LapsPerBud, 1, "a crystal that buds more than once a breath is a flood.");
            Assert.GreaterOrEqual(config.BudGapEdges, 0f);
            Assert.Greater(config.BudTries, 0);
            Assert.Greater(config.FrameBudgetMs, 0f);
            Assert.Greater(config.MaxEventsPerFrame, 5, "the budget must fit one five-fold set.");
        }

        [Test]
        public void ThePrefab_IsABreathingCrystal_WithAStrutAndAHeart()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
            Assert.IsNotNull(prefab, $"{PrefabPath} is missing - run {Author}.");
            Assert.IsTrue(prefab.TryGetComponent<BreathingCrystalFlora>(out var flora),
                "the prefab carries no BreathingCrystalFlora.");
            Assert.IsFalse(prefab.TryGetComponent<AssembledFlora>(out _),
                "the prefab still carries the shipped lattice flora beside the new one.");
            Assert.Greater(flora.EdgeLength, 1f);
        }

        [Test]
        public void EveryElement_HasASpawnableSpecies()
        {
            foreach (var element in Elements)
            {
                string path = $"Assets/_SO_Assets/Lifeforms/Breathing Crystal Flora {element}.asset";
                var species = AssetDatabase.LoadAssetAtPath<FloraConfigurationSO>(path);
                Assert.IsNotNull(species, $"{path} is missing - run {Author}.");
                Assert.AreEqual(element, species.Element);
                Assert.IsTrue(species.FloraPrefab is BreathingCrystalFlora, $"{species.name}: not a breathing crystal.");
                Assert.IsTrue(species.Variant.Enabled, $"{species.name}: the element identity is not applied.");
                Assert.AreEqual(1, species.InitialSpawnCount, $"{species.name}: one press plants one crystal.");
                Assert.AreEqual(3, species.MaxLivePopulation, $"{species.name}: three whole crystals is the most one population holds.");
            }
        }

        [Test]
        public void TheCell_IsOptIn_HoldsNoFauna_AndTheSelectorListsIt()
        {
            var cell = AssetDatabase.LoadAssetAtPath<CellConfigDataSO>(CellPath);
            Assert.IsNotNull(cell, $"{CellPath} is missing - run {Author}.");
            Assert.AreEqual("Breathing Crystals", cell.CellName);
            Assert.IsFalse(cell.BootDefault, "the cell must stay opt-in, never a scene's boot world.");
            Assert.IsNull(cell.EnvironmentPrefab, "the cell's whole environment is its twelve crystals.");
            Assert.IsNotNull(cell.SpawnProfile);
            Assert.IsEmpty(cell.SpawnProfile.SupportedFaunas, "a grazer would eat the specimens.");

            string guid = AssetDatabase.AssetPathToGUID(CellPath);
            StringAssert.Contains($"guid: {guid}", File.ReadAllText(MenuScenePath),
                "Menu_Main's Cell.CellConfigs does not list the cell, so the Cell Selector never offers it.");
        }

        [Test]
        public void TheCell_HoldsThreeCrystalsOfEachElement_EachAtItsOwnPlace()
        {
            var cell = AssetDatabase.LoadAssetAtPath<CellConfigDataSO>(CellPath);
            Assert.IsNotNull(cell);
            var floras = cell.SpawnProfile.SupportedFloras;
            Assert.AreEqual(12, floras.Count);

            var count = new Dictionary<Element, int>();
            var places = new List<Vector3>();
            foreach (var flora in floras)
            {
                Assert.IsNotNull(flora);
                Assert.IsTrue(flora.FloraPrefab is BreathingCrystalFlora, $"{flora.name}: not a breathing crystal.");
                Assert.IsTrue(flora.Variant.Enabled, $"{flora.name}: the element identity is not applied.");
                Assert.AreEqual(1, flora.InitialSpawnCount, $"{flora.name}: one config, one crystal.");
                Assert.AreEqual(1, flora.MaxLivePopulation, $"{flora.name}: one config, one crystal.");
                Assert.AreEqual(1, flora.PlantingPens.Count, $"{flora.name}: one crystal, one place.");
                var pen = flora.PlantingPens[0];
                Assert.AreEqual(0f, pen.HalfAngle, $"{flora.name}: the pen is a cone, so the crystal's place is a roll.");
                Assert.AreEqual(pen.InnerFraction, pen.OuterFraction, $"{flora.name}: the pen is a shell, so the crystal's place is a roll.");
                Assert.Greater(pen.Axis.sqrMagnitude, 0.5f, $"{flora.name}: the pen names no direction.");
                places.Add(pen.Axis.normalized * pen.OuterFraction);
                count.TryGetValue(flora.Element, out int n);
                count[flora.Element] = n + 1;
            }

            foreach (var element in Elements)
            {
                count.TryGetValue(element, out int n);
                Assert.AreEqual(3, n, $"{element}: the cell shows three of each element.");
            }
            for (int a = 0; a < places.Count; a++)
                for (int b = a + 1; b < places.Count; b++)
                    Assert.Greater((places[a] - places[b]).magnitude, 0.3f, "two crystals share a place.");
        }
    }
}
#endif
