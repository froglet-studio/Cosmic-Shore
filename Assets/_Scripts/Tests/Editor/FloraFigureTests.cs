using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Every drawn plant (FigureFlora, Docs/ECOSYSTEM.md section 73) has a table that reads, grows outward from its
    /// crystal and leaves the crystal its room, in all four elements.
    /// </summary>
    public class FloraFigureTests
    {
        const string Tables = "Assets/_SO_Assets/Lifeforms/Figures";
        const string Prefabs = "Assets/_Prefabs/FloraAndFauna/";
        static readonly Element[] Elements = { Element.Charge, Element.Mass, Element.Space, Element.Time };

        static IEnumerable<string> Species()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:TextAsset", new[] { Tables }))
                yield return System.IO.Path.GetFileNameWithoutExtension(AssetDatabase.GUIDToAssetPath(guid));
        }

        static FloraFigure Read(string species)
        {
            var asset = AssetDatabase.LoadAssetAtPath<TextAsset>($"{Tables}/{species}.bytes");
            Assert.IsTrue(FloraFigure.TryRead(asset.bytes, out var figure), $"{species} did not read");
            return figure;
        }

        [Test]
        public void EveryRingGrowsFromTheOneBeforeIt([ValueSource(nameof(Species))] string species)
        {
            var figure = Read(species);
            for (int i = 0; i < figure.Count; i++)
            {
                int parent = figure.Parents[i];
                Assert.AreEqual(parent < 0 ? 0 : figure.Wave[parent] + 1, figure.Wave[i], $"site {i}");
            }
        }

        [Test]
        public void TheCrystalHasItsRoom([ValueSource(nameof(Species))] string species)
        {
            var figure = Read(species);
            foreach (var element in Elements)
            {
                float reach = ElementalArmour.PrismReach(element);
                for (int i = 0; i < figure.Count; i++)
                {
                    // the box that holds the prism's shield, so this asks for a little more than the game does
                    Vector3 size = FloraFigure.Shape(figure.Sizes[i], element) * reach;
                    Vector3 local = Quaternion.Inverse(figure.Rotations[i]) * (figure.Positions[i] * FloraFigure.Spread(element));
                    var outside = new Vector3(Mathf.Max(0f, Mathf.Abs(local.x) - size.x), Mathf.Max(0f, Mathf.Abs(local.y) - size.y),
                                              Mathf.Max(0f, Mathf.Abs(local.z) - size.z));
                    Assert.GreaterOrEqual(outside.magnitude, ElementalArmour.HeartClearance(element), $"{element}, site {i}");
                }
            }
        }

        [Test]
        public void ThePrefabGrowsItsWholeFigure([ValueSource(nameof(Species))] string species)
        {
            var plant = AssetDatabase.LoadAssetAtPath<FigureFlora>($"{Prefabs}{species}Flora.prefab");
            Assert.IsNotNull(plant, $"no FigureFlora prefab for {species}");
            var laid = new List<SpawnPoint>();
            Assert.IsTrue(plant.TryPreviewGrowth(int.MaxValue, 1, laid));
            Assert.AreEqual(Read(species).Count, laid.Count);
        }

        [Test]
        public void SpaceOutSpansMassAndKeepsTheVolume()
        {
            var drawn = new Vector3(2f, 1f, 4f);
            Assert.Greater(FloraFigure.Spread(Element.Space), FloraFigure.Spread(Element.Mass));
            Vector3 space = FloraFigure.Shape(drawn, Element.Space);
            Assert.AreEqual(drawn.x * drawn.y * drawn.z, space.x * space.y * space.z, 1e-3f);
        }

        /// <summary>A form with a front (a curtain, a twist that leans over) is laid along a ring by the cell, so its table must
        /// say so; a round one is turned at random.</summary>
        [TestCase("Aurora", true)]
        [TestCase("TwinHelix", true)]
        [TestCase("SeaFan", true)]
        [TestCase("VenusBasket", false)]
        [TestCase("LanternCap", false)]
        public void OnlyAFormWithAFrontFaces(string species, bool faces) => Assert.AreEqual(faces, Read(species).Faces);

        [Test]
        public void ABrokenTableDoesNotRead()
        {
            Assert.IsFalse(FloraFigure.TryRead(null, out _));
            Assert.IsFalse(FloraFigure.TryRead(new byte[64], out _));
        }
    }
}
