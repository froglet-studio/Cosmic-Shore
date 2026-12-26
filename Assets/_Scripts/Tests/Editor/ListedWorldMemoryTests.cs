using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The menu names what a listed world is made of and never references it: a reference would hold every world's layout
    /// and creatures in memory from the main menu on. In a file of its own because Amoebius has no GetDependencies, and one
    /// call to it keeps a whole test file from running there.
    /// </summary>
    public class ListedWorldMemoryTests
    {
        const string Library = "Assets/Resources/WorldLibrary.asset";

        [TestCase("Assets/_SO_Assets/Cell Configs/", ".bytes")]
        [TestCase("Assets/Resources/" + SpawnableAuthoredWorld.OnDemandFolder + "/", ".bytes")]
        [TestCase("Assets/Resources/" + CellConfigDataSO.OnDemandFolder + "/", ".asset")]
        public void TheMenuHoldsNo(string folder, string ending)
        {
            var held = new List<string>();
            foreach (var path in AssetDatabase.GetDependencies(Library, true))
                if (path.StartsWith(folder) && path.EndsWith(ending))
                    held.Add(path);
            Assert.That(held, Is.Empty, "a listed world references these: python3 Tools/Build/cell_kit/cell.py list moves them");
        }
    }
}
