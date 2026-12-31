#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The shapeshifters (Docs/Studios/SHAPESHIFTERS.md): a fauna whose body is, at any moment, one body of the fauna
    /// ladder or on its way to another, and the cell that holds nothing else. What can break without anybody seeing
    /// is held here from the shipped library, prefabs and configs alone: a prism count with no body, a line that
    /// leads to the wrong count, a skin that is not a number, a kaiju that swims through the cell it should circle, a
    /// prefab that lost its body, a cell that is not all shapeshifters, a cell the selector never lists.
    /// <para>The lab holds the same library to its own Python (Tools/Build/shapeshifter_harness, eleven bars); these
    /// are the checks only Unity can make, because they read assets.</para>
    /// </summary>
    public class ShapeshifterTests
    {
        const string ShapesPath = "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset";
        const string FreePrefabPath = "Assets/_Prefabs/FloraAndFauna/Shapeshifter.prefab";
        const string MemberPrefabPath = "Assets/_Prefabs/FloraAndFauna/ShapeshifterMember.prefab";
        const string ColonyPrefabPath = "Assets/_Prefabs/FloraAndFauna/ShapeshifterColony.prefab";
        const string CellConfigPath = "Assets/_SO_Assets/Cell Configs/Shapeshifter Cell/Shapeshifter Cell Config.asset";
        const string MenuScenePath = "Assets/_Scenes/Menu_Main.unity";
        const int MostPrisms = 20;

        static ShapeshifterLibraryAsset Shapes()
        {
            var shapes = AssetDatabase.LoadAssetAtPath<ShapeshifterLibraryAsset>(ShapesPath);
            Assert.IsNotNull(shapes, $"{ShapesPath} is missing (run Tools/Build/author_shapeshifter_cell.py).");
            return shapes;
        }

        static ShapeshifterLibrary Library()
        {
            var lib = Shapes().Library;
            Assert.IsNotNull(lib, "the shapeshifter library did not parse (run Tools/Build/fauna_kit/shapeshifter/unity_export.py).");
            return lib;
        }

        static T OnPrefab<T>(string path) where T : Component
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Assert.IsNotNull(prefab, $"{path} is missing.");
            Assert.IsTrue(prefab.TryGetComponent<T>(out var found), $"{path} has no {typeof(T).Name}.");
            return found;
        }

        // ── The library ─────────────────────────────────────────────────────

        [Test]
        public void EveryPrismCountHasABody()
        {
            var lib = Library();
            var counts = new HashSet<int>();
            foreach (var f in lib.Forms)
                if (!f.IsPart) counts.Add(f.PrismCount);
            for (int n = 1; n <= MostPrisms; n++)
                Assert.IsTrue(counts.Contains(n), $"no body has {n} prisms: a shapeshifter hurt down to {n} would have nothing to become.");
        }

        [Test]
        public void ALineLeadsToTheCountItSays()
        {
            var lib = Library();
            for (int i = 0; i < lib.Forms.Length; i++)
            {
                var f = lib.Forms[i];
                if (f.IsPart) continue;
                if (f.Down >= 0) Assert.AreEqual(f.PrismCount - 1, lib.Forms[f.Down].PrismCount, $"{f.Name}: its line down");
                if (f.Up >= 0) Assert.AreEqual(f.PrismCount + 1, lib.Forms[f.Up].PrismCount, $"{f.Name}: its line up");
                for (int k = 0; k < f.Side.Length; k++)
                {
                    Assert.AreEqual(f.PrismCount, lib.Forms[f.Side[k]].PrismCount, $"{f.Name}: a drift changes no prism count");
                    Assert.IsFalse(lib.Forms[f.Side[k]].IsPart, $"{f.Name}: a free body never drifts into a colony part");
                    Assert.Greater(f.SideSeconds[k], 0f, $"{f.Name}: a drift with no pace");
                }
            }
        }

        [Test]
        public void EveryBodyCanBecomeEveryCount()
        {
            // the size ladder: a body dies down rung by rung to one prism and grows back up to twenty
            var lib = Library();
            for (int i = 0; i < lib.Forms.Length; i++)
            {
                if (lib.Forms[i].IsPart) continue;
                int at = i;
                for (int n = lib.Forms[i].PrismCount - 1; n >= 1; n--)
                {
                    at = lib.BodyOfCount(at, n);
                    Assert.GreaterOrEqual(at, 0, $"{lib.Forms[i].Name}: nothing to become at {n} prisms");
                    Assert.AreEqual(n, lib.Forms[at].PrismCount);
                    Assert.IsFalse(lib.Forms[at].IsPart);
                }
                at = i;
                for (int n = lib.Forms[i].PrismCount + 1; n <= MostPrisms; n++)
                {
                    at = lib.BodyOfCount(at, n);
                    Assert.GreaterOrEqual(at, 0, $"{lib.Forms[i].Name}: nothing to become at {n} prisms");
                    Assert.AreEqual(n, lib.Forms[at].PrismCount);
                }
            }
        }

        [Test]
        public void EverySkinIsFiniteAndAChangeEndsOnItsForms()
        {
            var lib = Library();
            var genome = Shapes().Genome;
            var a = new float[genome.VertexCount * 3];
            var b = new float[genome.VertexCount * 3];
            var mid = new float[lib.Dim];
            for (int i = 0; i < lib.Forms.Length; i++)
            {
                var f = lib.Forms[i];
                genome.Decode(lib.Genomes, i * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, a);
                for (int k = 0; k < a.Length; k++)
                    if (float.IsNaN(a[k]) || float.IsInfinity(a[k])) Assert.Fail($"{f.Name}: its skin has a vertex that is not a number");
                foreach (var seat in f.Prisms)
                    Assert.Less(seat.Vertex, genome.VertexCount, $"{f.Name}: a prism rides a vertex the skin does not have");

                int to = f.Down >= 0 ? f.Down : f.Side.Length > 0 ? f.Side[0] : -1;
                if (to < 0) continue;
                // t = 1 along the turning line is the other form, to the last bit the decoder keeps
                genome.Shift(lib.Genomes, i * lib.Dim, lib.Genomes, to * lib.Dim, 1f, mid);
                var g = lib.Forms[to];
                genome.Decode(mid, 0, g.Cx, g.Cy, g.Cz, g.Scale, a);
                genome.Decode(lib.Genomes, to * lib.Dim, g.Cx, g.Cy, g.Cz, g.Scale, b);
                float worst = 0f;
                for (int k = 0; k < a.Length; k++) worst = Mathf.Max(worst, Mathf.Abs(a[k] - b[k]));
                Assert.Less(worst, 1e-3f * Mathf.Max(1f, g.Scale), $"{f.Name} -> {g.Name}: the change does not end on the form it goes to");
            }
        }

        [Test]
        public void ElementSizesFollowTheElementLaw()
        {
            var lib = Library();
            foreach (var f in lib.Forms)
            {
                for (int e = 1; e <= 4; e++)
                    Assert.Greater(f.ElementScale(e), 0f, $"{f.Name}: element {e} has no size");
                Assert.AreEqual(1f, f.ElementScale((int)Element.None), $"{f.Name}: a body with no element yet is its own size");
                if (f.IsPart)
                    Assert.AreEqual(1f, f.MassScale, $"{f.Name}: a colony part is the size its station gives it");
                else
                    Assert.GreaterOrEqual(f.SpaceScale, f.MassScale, $"{f.Name}: a Space body is never smaller than the Mass one");
            }
        }

        // ── The kaiju ───────────────────────────────────────────────────────

        [Test]
        public void AKaijuCirclesOutsideTheCell()
        {
            var lib = Library();
            var colony = OnPrefab<ShapeshifterColony>(ColonyPrefabPath);
            var so = new SerializedObject(colony);
            float clearance = so.FindProperty("orbitClearance").floatValue;
            float membrane = so.FindProperty("fallbackMembraneRadius").floatValue;
            Assert.Greater(clearance, 1f, "the kaiju's clearance puts it inside the membrane");

            int kaiju = 0;
            foreach (var c in lib.Colonies)
            {
                if (c.Tier != (int)ShapeshifterColonyTier.Kaiju) continue;
                kaiju++;
                for (int n = c.Lo; n <= c.Hi; n += Mathf.Max(1, (c.Hi - c.Lo) / 4))
                {
                    ShapeshifterColonyPose.Extent(lib, c, n, out float length, out float halfWidth, out _);
                    // a serpent's S is in its path, not its stations: the circle leaves room for its sway toward the cell
                    if (c.IsSerpent) halfWidth += c.ShapeAt(n).Ax;
                    float radius = ShapeshifterOrbit.RadiusFor(membrane, clearance, halfWidth, length);
                    Assert.LessOrEqual(length, 2f * Mathf.PI * radius * ShapeshifterOrbit.MostOfCircle + 1f, $"{c.Name} at {n}: its head meets its tail");
                    var orbit = ShapeshifterOrbit.Around(0f, 0f, 0f, radius, 0.4f, 1.1f);
                    ShapeshifterSerpent path = null;
                    if (c.IsSerpent)
                    {
                        path = new ShapeshifterSerpent { Orbit = orbit };
                        path.Set(c.ShapeAt(n), c.SwellWave, c.SwellRise, c.SwellOut);
                    }
                    foreach (int r in c.Layout(n))
                    {
                        ref readonly var s = ref c.Records[r];
                        for (int k = 0; k < 4; k++)
                        {
                            ShapeshifterColonyPose.Posed(c, s, k * 0.37f, out float x, out float y, out float z, out _, out _, out _, out _);
                            float px, py, pz;
                            if (path != null)
                            {
                                path.Trace(0.9f * radius + k * 1700f, 2000f, length + 200f);
                                path.Place(x, y, z, out px, out py, out pz, out _, out _, out _, out _);
                            }
                            else orbit.Place(0.9f, x, y, z, out px, out py, out pz, out _, out _, out _, out _);
                            float from = Mathf.Sqrt(px * px + py * py + pz * pz);
                            Assert.Greater(from, membrane, $"{c.Name} at {n} crystals: a member swims inside the membrane ({from:0} u from the centre)");
                        }
                    }
                }
            }
            Assert.GreaterOrEqual(kaiju, 2, "'a random kaiju' needs more than one to choose from");
        }

        [Test]
        public void AColonyHasALayoutForEveryCrystalItCanLose()
        {
            var lib = Library();
            for (int i = 0; i < lib.Colonies.Length; i++)
            {
                var c = lib.Colonies[i];
                for (int n = c.HurtTo; n <= c.Hi; n++)
                {
                    var layout = c.Layout(n);
                    Assert.AreEqual(n, layout.Length, $"{c.Name} at {n} crystals has {layout.Length} stations");
                    foreach (int r in layout)
                        Assert.IsTrue(lib.Forms[c.Records[r].Form].IsPart, $"{c.Name}: a station holds a body that is not a colony part");
                }
                // losing crystals ends somewhere: the chain of smaller colonies has no loop
                int at = i;
                for (int guard = 0; guard <= lib.Colonies.Length && at >= 0; guard++)
                {
                    Assert.Less(guard, lib.Colonies.Length, $"{c.Name}: what it becomes loops back on itself");
                    at = lib.Colonies[at].Becomes;
                }
            }
        }

        // ── The prefabs ─────────────────────────────────────────────────────

        [Test]
        public void TheFreeShapeshifterIsABodyWaitingToBeBuilt()
        {
            var fauna = OnPrefab<ShapeshifterFauna>(FreePrefabPath);
            var so = new SerializedObject(fauna);
            Assert.IsNotNull(so.FindProperty("shapes").objectReferenceValue, "no library");
            var spindle = so.FindProperty("body").objectReferenceValue as Spindle;
            var skin = so.FindProperty("skin").objectReferenceValue as MeshFilter;
            Assert.IsNotNull(spindle, "no body spindle");
            Assert.IsNotNull(skin, "no skin");
            Assert.AreSame(spindle.gameObject, skin.gameObject, "the skin must be the spindle's own mesh, or the prisms made under the spindle do not sway with it");
            Assert.IsNull(skin.sharedMesh, "the skin is made at run time; a mesh authored here would show for a frame");
            Assert.IsEmpty(fauna.GetComponentsInChildren<HealthPrism>(true), "the body's prisms are made at run time from the library");
            Assert.IsNotNull(fauna.GetComponentInChildren<Crystal>(true), "a shapeshifter is a lifeform: it carries a heart");
            Assert.AreEqual(Vector3.one, fauna.transform.localScale, "the root is sized by its form and element at run time");
            Assert.AreEqual(0f, so.FindProperty("starvationSeconds").floatValue, "its cell grows no food, so it must not starve");
        }

        [Test]
        public void TheKaijuIsAHeartlessAnchorOfMembersThatEachCarryAHeart()
        {
            var colony = OnPrefab<ShapeshifterColony>(ColonyPrefabPath);
            var so = new SerializedObject(colony);
            Assert.IsNull(colony.GetComponentInChildren<Crystal>(true), "a colony root is a population, not a lifeform: only its members carry hearts");
            Assert.AreEqual((int)ShapeshifterColonyTier.Kaiju, so.FindProperty("tier").intValue);
            var born = so.FindProperty("bornWithCrystals").vector2IntValue;
            Assert.GreaterOrEqual(born.x, 50, "a kaiju has 50 to 100 crystals (the size ladder)");
            Assert.LessOrEqual(born.y, 100);
            var member = so.FindProperty("memberPrefab").objectReferenceValue as ShapeshifterMember;
            Assert.IsNotNull(member, "no member prefab");
            Assert.IsNotNull(member.GetComponentInChildren<Crystal>(true), "every colony member carries its own heart");
            Assert.IsEmpty(member.GetComponentsInChildren<HealthPrism>(true), "a member's prisms are made at run time from its part");
        }

        /// <summary>A jousted member's limb withers (its spindle's object is destroyed) while its prisms ride on at its root
        /// (Docs/ECOSYSTEM.md section 26.11), so the spindle must be an object of its own under the root.</summary>
        [Test]
        public void AMembersLimbCanWitherAwayFromTheBodyItLeaves()
        {
            var colony = OnPrefab<ShapeshifterColony>(ColonyPrefabPath);
            var member = new SerializedObject(colony).FindProperty("memberPrefab").objectReferenceValue as ShapeshifterMember;
            Assert.IsNotNull(member, "no member prefab");
            var limb = new SerializedObject(member).FindProperty("body").objectReferenceValue as Spindle;
            Assert.IsNotNull(limb, "a member's body is a spindle");
            Assert.AreNotSame(member.gameObject, limb.gameObject, "the limb is the member's root: its wither would take the prisms with it");
            Assert.IsTrue(limb.transform.IsChildOf(member.transform));
        }

        [Test]
        public void EverySpeciesAShapeshifterCanBecomeIsARealOne()
        {
            var shapes = Shapes();
            var lib = shapes.Library;
            var so = new SerializedObject(shapes);
            var species = so.FindProperty("species");
            Assert.Greater(species.arraySize, 0, "no species to restore");
            for (int i = 0; i < species.arraySize; i++)
            {
                var row = species.GetArrayElementAtIndex(i);
                string form = row.FindPropertyRelative("Form").stringValue;
                int at = lib.FindForm(form);
                Assert.GreaterOrEqual(at, 0, $"species row '{form}' names no form of the library");
                Assert.IsFalse(lib.Forms[at].IsPart, $"'{form}' is a colony part");
                int configs = 0;
                foreach (var e in new[] { Element.Charge, Element.Mass, Element.Space, Element.Time })
                {
                    var config = shapes.SpeciesFor(at, e);
                    if (!config) continue;
                    configs++;
                    Assert.IsNotNull(config.FaunaPrefab, $"{config.name} has no prefab");
                    Assert.IsFalse(config.FaunaPrefab is ShapeshifterFauna or ShapeshifterColony, $"{config.name}: a shapeshifter is converted to a fauna, not to another shapeshifter");
                }
                Assert.Greater(configs, 0, $"species row '{form}' has no config");
            }
        }

        /// <summary>The species are named by KEY (Docs/ON_DEMAND_ASSETS.md). As references they loaded about 29,700 files
        /// with any world that has a shapeshifter in it: a 16.5 s frame when Volvox was previewed in the Toy Box while
        /// hosting (2026-12-28). The only creatures the shapes may hold by reference are its own five.</summary>
        [Test]
        public void TheShapesLoadNoSpeciesUntilOneIsMade()
        {
            var shapes = Shapes();
            int held = 0;
            foreach (var path in AssetDatabase.GetDependencies(AssetDatabase.GetAssetPath(shapes), false))
                if (AssetDatabase.GetMainAssetTypeAtPath(path) == typeof(FaunaConfigurationSO)) held++;
            Assert.LessOrEqual(held, 5, "the shapes hold species by reference again: every one loads with the shapes");
        }

        [Test]
        public void AskingWhetherThereIsASpeciesAgreesWithTheSpecies()
        {
            var shapes = Shapes();
            var lib = shapes.Library;
            var elements = new[] { Element.Charge, Element.Mass, Element.Space, Element.Time };
            int asked = 0;
            for (int i = 0; i < lib.Forms.Length && asked < 40; i++)
                foreach (var e in elements)
                {
                    bool has = shapes.HasSpecies(i, e);
                    if (has) asked++;
                    var config = shapes.SpeciesFor(i, e);
                    Assert.AreEqual(has, (bool)config, $"{lib.Forms[i].Name} {e}");
                    if (config) Assert.AreEqual(e, config.Element, $"{lib.Forms[i].Name}: the key in the {e} slot is another element's");
                }
            Assert.Greater(asked, 0, "no form is a species");
            Assert.IsFalse(shapes.HasSpecies(-1, Element.Mass));
            Assert.IsFalse(shapes.HasSpecies(0, Element.None));
        }

        // ── The cell ────────────────────────────────────────────────────────

        [Test]
        public void TheCellIsAllShapeshiftersWithOneKaiju()
        {
            var config = AssetDatabase.LoadAssetAtPath<CellConfigDataSO>(CellConfigPath);
            Assert.IsNotNull(config, $"{CellConfigPath} is missing.");
            Assert.IsFalse(string.IsNullOrEmpty(config.CellName), "the selector shows the cell's name");
            Assert.IsNotNull(config.SpawnProfile);
            Assert.IsEmpty(config.SpawnProfile.SupportedFloras, "100% shapeshifters: no flora");
            Assert.IsNotEmpty(config.SpawnProfile.SupportedFaunas);

            int kaiju = 0, free = 0;
            var elements = new HashSet<Element>();
            foreach (var fauna in config.SpawnProfile.SupportedFaunas)
            {
                Assert.IsNotNull(fauna);
                Assert.IsNotNull(fauna.FaunaPrefab, $"{fauna.name} has no prefab");
                if (fauna.FaunaPrefab is ShapeshifterColony)
                {
                    kaiju += fauna.PopulationSize;
                    Assert.IsTrue(fauna.SpreadElements, "the kaiju's element is rolled at each birth");
                }
                else
                {
                    Assert.IsInstanceOf<ShapeshifterFauna>(fauna.FaunaPrefab, $"{fauna.name} is not a shapeshifter");
                    free += fauna.PopulationSize;
                    elements.Add(fauna.Element);
                    Assert.AreEqual(fauna.PopulationSize, fauna.MaxLivePopulation, $"{fauna.name}: the floor is the cap (nothing is culled, nothing overshoots)");
                }
                Assert.AreEqual(0, fauna.FeedsPerOffspring, $"{fauna.name}: a shapeshifter grows, it does not breed");
            }
            Assert.AreEqual(1, kaiju, "one kaiju circles the cell");
            Assert.Greater(free, 0);
            Assert.AreEqual(4, elements.Count, "free shapeshifters of all four elements");

            var t = config.PhaseThresholds;
            Assert.Less(t.RestlessExitVolume, t.RestlessEnterVolume);
            Assert.Less(t.RestlessEnterVolume, t.FrenzyExitVolume);
            Assert.Less(t.FrenzyExitVolume, t.FrenzyEnterVolume);
        }

        [Test]
        public void TheCellSelectorListsTheCell()
        {
            string guid = AssetDatabase.AssetPathToGUID(CellConfigPath);
            Assert.IsFalse(string.IsNullOrEmpty(guid));
            StringAssert.Contains($"guid: {guid}", File.ReadAllText(MenuScenePath),
                "Menu_Main's Cell.CellConfigs does not list the Shapeshifters cell, so the Cell Selector never offers it.");
        }

        // ── Large, Giant and Kaiju (Garrett, 2026-12-13, items 5 and 12) ─────────────────────────────────────────────

        [Test]
        public void EveryColonyHasARecipeThatMakesIt()
        {
            var shapes = Shapes();
            var recipes = shapes.Recipes;
            Assert.IsNotNull(recipes, "Shapeshifter Shapes.asset has no recipe table that fits its library (run sync.py).");
            var lib = shapes.Library;
            for (int ci = 0; ci < lib.Colonies.Length; ci++)
            {
                var col = lib.Colonies[ci];
                var top = (int[])recipes.Recipe(ci, col.Hi).Clone();
                int n = 0;
                foreach (int k in top) n += k;
                Assert.AreEqual(col.Hi, n, $"{col.Key}: its recipe at {col.Hi} is not one crystal a member");
                Assert.IsTrue(recipes.Converge(top, out int got, out int c), $"{col.Key}: its own recipe makes nothing");
                Assert.AreEqual((ci, col.Hi), (got, c), $"{col.Key}: its own recipe converges to {lib.Colonies[got].Key} at {c}");
            }
        }

        [Test]
        public void AMergeNeedsTheWholeRecipe()
        {
            var shapes = Shapes();
            var recipes = shapes.Recipes;
            var lib = shapes.Library;
            for (int ci = 0; ci < lib.Colonies.Length; ci++)
            {
                var col = lib.Colonies[ci];
                var have = (int[])recipes.Recipe(ci, col.Lo).Clone();
                // one crystal short of its smallest body: it cannot be this colony
                for (int t = 0; t < have.Length; t++)
                    if (have[t] > 0) { have[t]--; break; }
                if (recipes.Converge(have, out int got, out _))
                    Assert.AreNotEqual(ci, got, $"{col.Key}: a swarm one crystal short of its recipe still merged into it");
            }
        }

        [Test]
        public void ASplitMakesNoCrystal()
        {
            var shapes = Shapes();
            var recipes = shapes.Recipes;
            var rng = new System.Random(20261213);
            var made = new List<(int colony, int crystals)>();
            for (int k = 0; k < 50; k++)
            {
                var have = new int[ShapeshifterRecipes.Tokens];
                int n = 0;
                for (int t = 0; t < have.Length; t++) { have[t] = rng.Next(0, 8); n += have[t]; }
                var left = (int[])have.Clone();
                recipes.Split(left, made);
                int after = 0;
                foreach (var m in made) after += m.crystals;
                foreach (int v in left) { Assert.GreaterOrEqual(v, 0); after += v; }
                Assert.AreEqual(n, after, "a split made or lost crystals");
            }
        }

        [Test]
        public void TheVolvoxBuds()
        {
            var shapes = Shapes();
            int volvox = shapes.Library.FindColony("volvox");
            Assert.GreaterOrEqual(volvox, 0);
            Assert.IsTrue(shapes.Recipes.BudsDaughters(volvox), "the recipe table does not mark the Volvox as budding");
        }

        [Test]
        public void TheLargestCarryOmniHearts()
        {
            var shapes = Shapes();
            Assert.IsNotNull(shapes.OmniCrystal, "no omni crystal for the Giant and Kaiju hearts");
            Assert.IsNotNull(shapes.SeedMembrane, "no membrane for the Kaiju's little cell");
            Assert.IsNotNull(shapes.ColonyConfig, "no config for a colony a swarm merges into");
            foreach (Element e in new[] { Element.Charge, Element.Mass, Element.Space, Element.Time })
                Assert.IsNotNull(shapes.FreeConfig(e), $"no free shapeshifter config for {e}");
        }

        // ── Networked (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): the form on channel 16, the topology on channel 17 ──

        [Test]
        public void AFormEventRoundTrips()
        {
            var sent = new ShapeshifterFormState { Epoch = 65535, Form = 301, Target = 17, Prisms = 12, StartTime = 1234.5f, Seconds = 2.25f };
            var bytes = new byte[ShapeshifterFormState.Size];
            sent.Write(bytes);
            Assert.IsTrue(ShapeshifterFormState.TryRead(bytes, out var got));
            Assert.AreEqual(sent, got, "every field of the form event survives the wire");
            Assert.LessOrEqual(ShapeshifterFormState.Size, FaunaExtraState.MaxPayload);

            bytes[0] = 99;   // another version: refused, never misread
            Assert.IsFalse(ShapeshifterFormState.TryRead(bytes, out _));
            Assert.IsFalse(ShapeshifterFormState.TryRead(new byte[ShapeshifterFormState.Size - 1], out _));
            Assert.IsTrue(ShapeshifterFormState.IsNewer(0, 65535), "the epoch wraps");
            Assert.AreEqual(0.5f, new ShapeshifterFormState { Form = 1, Target = 2, StartTime = 10f, Seconds = 4f }.ProgressAt(12f), 1e-5f);
        }

        [Test]
        public void TheMintedCrystalsRoundTripSoAGuestFreesTheSameLime()
        {
            var sent = new System.Collections.Generic.List<int> { 0, 15, 7, 7 };
            var bytes = new byte[ShapeshifterMintedWire.MaxSize];
            int n = ShapeshifterMintedWire.Write(sent, bytes);
            Assert.AreEqual(6, n);
            Assert.LessOrEqual(ShapeshifterMintedWire.MaxSize, FaunaExtraState.MaxPayload);
            var got = new System.Collections.Generic.List<int> { 3 };
            Assert.IsTrue(ShapeshifterMintedWire.TryRead(new System.ReadOnlySpan<byte>(bytes, 0, n), got, ShapeshifterRecipes.Tokens));
            CollectionAssert.AreEqual(sent, got, "every token survives the wire, in order");

            n = ShapeshifterMintedWire.Write(new int[0], bytes);
            Assert.IsTrue(ShapeshifterMintedWire.TryRead(new System.ReadOnlySpan<byte>(bytes, 0, n), got, ShapeshifterRecipes.Tokens));
            Assert.AreEqual(0, got.Count, "an empty set clears what the puppet carried");

            bytes[0] = 99;   // another version: refused, and the puppet keeps what it had
            got.Add(5);
            Assert.IsFalse(ShapeshifterMintedWire.TryRead(new System.ReadOnlySpan<byte>(bytes, 0, 2), got, ShapeshifterRecipes.Tokens));
            Assert.AreEqual(1, got.Count);
            Assert.IsFalse(ShapeshifterMintedWire.TryRead(new byte[] { ShapeshifterMintedWire.Version, 3, 1 }, got, ShapeshifterRecipes.Tokens),
                "a count past its bytes is refused");
        }

        [Test]
        public void AKaijuTopologyRoundTripsAndTheLargestColonyFitsOneChannel()
        {
            var members = new byte[100];
            for (int i = 0; i < members.Length; i++) members[i] = (byte)(99 - i);
            members[7] = KaijuTopologyState.NoMember;
            var sent = new KaijuTopologyState
            {
                Epoch = 7, Colony = 9, Tilt = 0.3f, Heading = 1.1f, Theta = 5f, Radius = 1500f, Clock = 33f,
                Time = 99f, MovedAt = 97f, DeathStyle = (byte)LifeformDeathStyle.Jousted, Members = members,
                Flags = (byte)(KaijuTopologyState.FlagInside | KaijuTopologyState.FlagPath), WantRadius = 640f, Left = new byte[] { 100, 127 },
                GrowShown = 0.3f, GrowTo = 0.6f, GrowFrom = 0.14f,
            };
            var bytes = new byte[sent.SizeOf];
            Assert.IsTrue(sent.TryWrite(bytes, out int n));
            Assert.AreEqual(bytes.Length, n);
            Assert.IsTrue(KaijuTopologyState.TryRead(bytes, out var got));
            Assert.AreEqual(sent.Epoch, got.Epoch);
            Assert.AreEqual(sent.Colony, got.Colony);
            Assert.AreEqual(sent.Tilt, got.Tilt);
            Assert.AreEqual(sent.Heading, got.Heading);
            Assert.AreEqual(sent.Theta, got.Theta);
            Assert.AreEqual(sent.Radius, got.Radius);
            Assert.AreEqual(sent.Clock, got.Clock);
            Assert.AreEqual(sent.Time, got.Time);
            Assert.AreEqual(sent.MovedAt, got.MovedAt);
            Assert.AreEqual(sent.DeathStyle, got.DeathStyle);
            CollectionAssert.AreEqual(sent.Members, got.Members);
            CollectionAssert.AreEqual(sent.Left, got.Left, "the members that left alive");
            Assert.AreEqual(sent.WantRadius, got.WantRadius);
            Assert.AreEqual(sent.GrowShown, got.GrowShown, "a merged colony's size now");
            Assert.AreEqual(sent.GrowTo, got.GrowTo, "the size its mass has paid for");
            Assert.AreEqual(sent.GrowFrom, got.GrowFrom, "the size it was born at");
            Assert.IsFalse(got.Grown, "a colony still growing reads as growing");
            Assert.IsTrue(new KaijuTopologyState().Grown, "a payload that never set its growth is a colony its own size");
            Assert.IsTrue(new KaijuTopologyState { GrowShown = 1f, GrowTo = 1f, GrowFrom = 0.2f }.Grown, "a grown colony");
            Assert.IsTrue(got.Inside && got.SwimsPath && !got.Departing, "the flags");
            Assert.IsFalse(WormTopologyState.TryRead(bytes, out _), "a kaiju payload is never read as a worm's");
            Assert.IsFalse(KaijuTopologyState.TryRead(new System.ReadOnlySpan<byte>(bytes, 0, bytes.Length - 1), out _), "a payload cut short of its leavers is refused");
            Assert.IsFalse(new KaijuTopologyState { Members = new byte[200], Left = new byte[KaijuTopologyState.MostMembers - 199] }.TryWrite(new byte[1024], out _),
                "stations and leavers together fit one channel, or nothing is written");

            // Every colony of the shipped library, at its largest, fits one channel: no second channel is needed.
            var lib = Library();
            foreach (var colony in lib.Colonies)
            {
                Assert.LessOrEqual(colony.Hi, KaijuTopologyState.MostMembers, $"{colony.Name} at {colony.Hi} crystals");
                Assert.LessOrEqual(colony.Hi, KaijuTopologyState.MostMemberId + 1, $"{colony.Name}: member ids must fit 7 bits, less the one that marks nobody");
                for (int c = colony.HurtTo; c <= colony.Hi; c++)
                    Assert.AreEqual(c, colony.Layout(c).Length, $"{colony.Name}: the layout for {c} crystals names {c} stations");
            }
        }

        [Test]
        public void ACircleThroughAPointIsSentAsALeanAndAHeading()
        {
            // A colony a swarm merged into circles through where the swarm met (ShapeshifterOrbit.Through); the topology
            // carries a circle as Around takes it. The two must be the same circle, place for place.
            var rng = new System.Random(20261213);
            for (int k = 0; k < 40; k++)
            {
                float F() => (float)(rng.NextDouble() * 2.0 - 1.0);
                float cx = 300f * F(), cy = 300f * F(), cz = 300f * F();
                float px = cx + 900f * F(), py = cy + (k == 0 ? 0f : 900f * F()), pz = cz + 900f * F();
                if (k == 1) { px = cx; pz = cz; }       // straight above the centre: the plane round the x axis
                var through = ShapeshifterOrbit.Through(cx, cy, cz, px, py, pz);
                var around = through.AsAround(out float tilt, out float heading, out float theta0);
                var rebuilt = ShapeshifterOrbit.Around(cx, cy, cz, through.Radius, tilt, heading);
                for (int j = 0; j < 6; j++)
                {
                    float a = 1.3f * j, x = 12f * F(), y = 12f * F(), z = 40f * F();
                    through.Place(a, x, y, z, out float ax, out float ay, out float az, out float aqx, out float aqy, out float aqz, out float aqw);
                    rebuilt.Place(theta0 + a, x, y, z, out float bx, out float by, out float bz, out float bqx, out float bqy, out float bqz, out float bqw);
                    Assert.Less((new Vector3(ax, ay, az) - new Vector3(bx, by, bz)).magnitude, 0.05f, $"case {k}: the same place");
                    Assert.Greater(Mathf.Abs(Quaternion.Dot(new Quaternion(aqx, aqy, aqz, aqw), new Quaternion(bqx, bqy, bqz, bqw))), 0.9999f, $"case {k}: the same facing");
                }
                Assert.AreEqual(around.Radius, rebuilt.Radius);
            }
        }

        [Test]
        public void AKaijuTopologyTellsALateJoinerWhomTheBodyCarries()
        {
            // station 0 lives, station 1 was jousted and is carried, station 2 is empty, station 3 holds the highest id
            var sent = new KaijuTopologyState
            {
                Epoch = 3, DeathStyle = (byte)LifeformDeathStyle.Withered,
                Members = new[] { (byte)0, KaijuTopologyState.Carried(5), KaijuTopologyState.NoMember, KaijuTopologyState.Carried(KaijuTopologyState.MostMemberId) },
                Left = new byte[] { 9 },
            };
            var bytes = new byte[sent.SizeOf];
            Assert.IsTrue(sent.TryWrite(bytes, out _));
            Assert.AreEqual(KaijuTopologyState.HeaderSize + 5, bytes.Length, "a carried member costs its station's byte and no more");
            Assert.IsTrue(KaijuTopologyState.TryRead(bytes, out var got));

            Assert.AreEqual(ColonyMemberFate.Lives, got.FateOf(0));
            Assert.AreEqual(ColonyMemberFate.Carried, got.FateOf(5));
            Assert.AreEqual(ColonyMemberFate.Carried, got.FateOf(KaijuTopologyState.MostMemberId));
            Assert.AreEqual(ColonyMemberFate.Left, got.FateOf(9));
            Assert.AreEqual(ColonyMemberFate.Died, got.FateOf(7));
            Assert.IsTrue(got.AnyoneLives);

            Assert.IsTrue(KaijuTopologyState.TryStation(got.Members[1], out byte id, out bool carried));
            Assert.AreEqual(5, id);
            Assert.IsTrue(carried);
            Assert.IsFalse(KaijuTopologyState.TryStation(got.Members[2], out _, out _), "an empty station names nobody");

            got.Members[0] = KaijuTopologyState.NoMember;
            Assert.IsFalse(got.AnyoneLives, "a body of carried dead alone is laid down");
        }

        [Test]
        public void NoCarriedMemberReadsAsAnEmptyStationOrAsAnotherMember()
        {
            for (int i = 0; i <= KaijuTopologyState.MostMemberId; i++)
            {
                Assert.IsTrue(KaijuTopologyState.TryStation((byte)i, out byte id, out bool carried));
                Assert.IsTrue(id == i && !carried, $"living {i}");
                Assert.IsTrue(KaijuTopologyState.TryStation(KaijuTopologyState.Carried((byte)i), out id, out carried));
                Assert.IsTrue(id == i && carried, $"carried {i}");
            }
            Assert.AreEqual(KaijuTopologyState.NoMember, KaijuTopologyState.Carried(KaijuTopologyState.MostMemberId + 1));
        }

        [Test]
        public void AWormTopologyRoundTripsAndTheLongestWormFitsOneChannel()
        {
            var sent = new WormTopologyState
            {
                Epoch = 3, DeathStyle = (byte)LifeformDeathStyle.Consumed, WhipUntil = 12.5f,
                Ids = new ushort[] { 500, 7, 65000 }, Roles = new byte[] { 0, 1, 2 },
            };
            var bytes = new byte[sent.SizeOf];
            Assert.IsTrue(sent.TryWrite(bytes, out int n));
            Assert.AreEqual(bytes.Length, n);
            Assert.IsTrue(WormTopologyState.TryRead(bytes, out var got));
            Assert.AreEqual(sent.Epoch, got.Epoch);
            Assert.AreEqual(sent.DeathStyle, got.DeathStyle);
            Assert.AreEqual(sent.WhipUntil, got.WhipUntil);
            CollectionAssert.AreEqual(sent.Ids, got.Ids);
            CollectionAssert.AreEqual(sent.Roles, got.Roles);
            Assert.IsFalse(KaijuTopologyState.TryRead(bytes, out _));

            foreach (var g in AssetDatabase.FindAssets("t:WormColonyConfigSO"))
            {
                var cfg = AssetDatabase.LoadAssetAtPath<WormColonyConfigSO>(AssetDatabase.GUIDToAssetPath(g));
                if (cfg) Assert.LessOrEqual(cfg.MaxSegmentsPerWorm, WormTopologyState.MostSegments, cfg.name);
            }
        }

        [Test]
        public void AMemberPrismPacksOnTheColonysStreamId()
        {
            ColonyMemberPrism.Unpack(ColonyMemberPrism.Pack(99, 17), out int member, out int prism);
            Assert.AreEqual(99, member);
            Assert.AreEqual(17, prism);
            ColonyMemberPrism.Unpack(ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember, ColonyMemberPrism.MostPrism), out member, out prism);
            Assert.AreEqual(ColonyMemberPrism.MostMember, member);
            Assert.AreEqual(ColonyMemberPrism.MostPrism, prism);
            Assert.LessOrEqual(ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember, ColonyMemberPrism.MostPrism), ushort.MaxValue);
            Assert.AreEqual(-1, ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember + 1, 0));
            Assert.AreEqual(-1, ColonyMemberPrism.Pack(0, ColonyMemberPrism.MostPrism + 1));
        }

        [Test]
        public void APuppetAppliesAFormEventAndRefusesALocalDrift()
        {
            var host = new ShapeshifterFormReplica();
            Assert.IsTrue(host.MayDecide, "the host decides drift, step down, step up and convert");
            var first = host.Decide(form: 3, target: 3, prisms: 5, startTime: 0f, seconds: 0f);
            var drift = host.Decide(form: 3, target: 8, prisms: 5, startTime: 1f, seconds: 2f);
            Assert.IsTrue(ShapeshifterFormState.IsNewer(drift.Epoch, first.Epoch));
            Assert.AreEqual(ShapeshifterFormAction.Ignore, host.Receive(drift, false, 3), "the host never takes an event");

            var guest = new ShapeshifterFormReplica();
            guest.EnterPuppet();
            Assert.IsFalse(guest.MayDecide, "a puppet refuses every local drift: no timer, rest or meal decides its form");
            Assert.AreEqual(ShapeshifterFormAction.Reseat, guest.Receive(first, false, 40), "its first event replaces the body it rolled itself");
            Assert.AreEqual(ShapeshifterFormAction.Ignore, guest.Receive(first, false, 3), "a repeated event changes nothing");
            Assert.AreEqual(ShapeshifterFormAction.Begin, guest.Receive(drift, false, 3), "the host's drift starts here through the same change");
            Assert.IsFalse(guest.MayDecide);

            var stepDown = host.Decide(form: 8, target: 2, prisms: 4, startTime: 3f, seconds: 1f);
            Assert.AreEqual(ShapeshifterFormAction.Queue, guest.Receive(stepDown, true, 3), "a change is never interrupted");
            Assert.AreEqual(ShapeshifterFormAction.Begin, guest.TakePending(8, out var pending));
            Assert.AreEqual(stepDown, pending);
            Assert.AreEqual(ShapeshifterFormAction.Ignore, guest.TakePending(2, out _));

            var older = drift;
            Assert.AreEqual(ShapeshifterFormAction.Ignore, guest.Receive(older, false, 2), "an older event is ignored");
            var mismatch = host.Decide(form: 11, target: 11, prisms: 4, startTime: 5f, seconds: 0f);
            Assert.AreEqual(ShapeshifterFormAction.Reseat, guest.Receive(mismatch, false, 2), "a body that no longer matches the host's is reseated");
        }

        [Test]
        public void APrismLossPastTheCurrentFormsPrismsIsDropped()
        {
            var guest = new ShapeshifterFormReplica();
            guest.EnterPuppet();
            Assert.IsTrue(guest.AcceptsPrismLoss(30), "before any event (an unstreamed body) every index is taken");
            guest.Receive(new ShapeshifterFormState { Epoch = 1, Form = 2, Target = 2, Prisms = 4 }, false, 2);
            Assert.IsTrue(guest.AcceptsPrismLoss(0));
            Assert.IsTrue(guest.AcceptsPrismLoss(3));
            Assert.IsFalse(guest.AcceptsPrismLoss(4), "an index past the form's prisms named an older body");
            Assert.IsFalse(guest.AcceptsPrismLoss(-1));
        }

        [Test]
        public void TheShapeshiftersFlyOnTheStream()
        {
            int opted = 0;
            // The configs the Shapeshifters cell spawns, and the canonical Lifeforms ones the library asset names: a
            // colony a swarm merges into, a budded daughter and a member that goes free are born under those.
            foreach (var g in AssetDatabase.FindAssets("Shapeshifter t:FaunaConfigurationSO",
                         new[] { "Assets/_SO_Assets/Cell Configs/Shapeshifter Cell", "Assets/_SO_Assets/Lifeforms" }))
            {
                var cfg = AssetDatabase.LoadAssetAtPath<FaunaConfigurationSO>(AssetDatabase.GUIDToAssetPath(g));
                if (!cfg || !cfg.FaunaPrefab || cfg.FaunaPrefab is not (ShapeshifterFauna or ShapeshifterColony)) continue;
                Assert.IsTrue(cfg.NetworkSynced, $"{cfg.name} is not opted in to the fauna stream");
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(cfg.FaunaPrefab), $"{cfg.name}: its class is a dead opt-in");
                opted++;
            }
            Assert.Greater(opted, 0);
            Assert.IsFalse(FaunaNetworkSync.StreamFlies(AssetDatabase.LoadAssetAtPath<ShapeshifterMember>(MemberPrefabPath)),
                "a member rides its colony's topology, never on its own");
            var shapes = Shapes();
            Assert.IsTrue(shapes.ColonyConfig && shapes.ColonyConfig.NetworkSynced,
                "the config a merged or budded colony is born under is not on the stream: a guest would see the swarm die and no colony");
            foreach (Element e in new[] { Element.Charge, Element.Mass, Element.Space, Element.Time })
                Assert.IsTrue(shapes.FreeConfig(e) && shapes.FreeConfig(e).NetworkSynced, $"the free shapeshifter config for {e} is not on the stream");
        }
    }
}
#endif
