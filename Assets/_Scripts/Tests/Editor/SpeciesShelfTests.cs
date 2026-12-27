using System.IO;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The lists that name every species name them only (<see cref="SpeciesRef"/>): Unity loads what a scene references,
    /// and the menu reaches all three, so one direct reference per species would put the whole bestiary in memory there.
    /// </summary>
    public class SpeciesShelfTests
    {
        const string Matrix = "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset";
        const string Catalog = "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset";
        const string Shapes = "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset";

        /// <summary>Every row names a config; one row in <see cref="Stride"/> is loaded, because loading them all at once is
        /// what the shelves exist to avoid. author_species_shelves.py --check resolves every name without loading.</summary>
        const int Stride = 60;

        [Test]
        public void SpawnMatrixRowsFindTheirConfigs()
        {
            var matrix = AssetDatabase.LoadAssetAtPath<SpawnMatrixToyDefinitionSO>(Matrix);
            Assert.IsNotNull(matrix, $"{Matrix} is missing");
            for (int i = 0; i < matrix.Fauna.Length; i++)
            {
                var row = matrix.Fauna[i];
                Assert.IsTrue(row.HasConfigs, $"{row.Name} has no config");
                if (i % Stride != 0) continue;
                foreach (var config in row.ElementConfigs) Assert.IsNotNull(config, $"{row.Name}: a config is not on its shelf");
            }
            for (int i = 0; i < matrix.Flora.Length; i++)
            {
                var row = matrix.Flora[i];
                Assert.IsTrue(row.HasConfigs, $"{row.Name} has no config");
                if (i % Stride != 0) continue;
                foreach (var config in row.ElementConfigs) Assert.IsNotNull(config, $"{row.Name}: a config is not on its shelf");
            }
        }

        [TestCase(Matrix, 0)]
        [TestCase(Catalog, 0)]
        [TestCase(Shapes, 5)]       // the colony's config and the four free shapeshifters', which its own code spawns
        public void AListOfEverySpeciesReferencesNone(string path, int allowed)
        {
            // "type: 2" is how a reference to another asset file stands in the YAML; a SpeciesRef is plain text
            int held = File.ReadAllText(path).Split("type: 2}").Length - 1;
            Assert.LessOrEqual(held, allowed, $"{path} references assets that load with it: name a species with SpeciesRef");
        }

        [Test]
        public void ARefToNothingIsAQuietMiss()
        {
            var none = new SpeciesRef();
            Assert.IsFalse(none.IsSet);
            Assert.AreEqual("", none.ConfigName);
            Assert.IsNull(none.Fauna);
            Assert.IsNull(none.Flora);
        }
    }
}
