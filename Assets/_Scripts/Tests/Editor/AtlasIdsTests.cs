using System.Collections.Generic;
using System.Linq;
using CosmicShore.Editor.Atlas;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="AtlasIds"/> - the Froglet Atlas's ids for project files, both ways. The atlas build names vessels,
    /// cards, suites and assemblies by these rules; if a rule here drifts, the Unity window opens the wrong card or
    /// selects nothing.
    /// </summary>
    public class AtlasIdsTests
    {
        static IEnumerable<string> Fake(string filter)
        {
            var all = new[]
            {
                "Assets/_SO_Assets/Games/ArcadeGameAstroLeague.asset",
                "Assets/_Scripts/Tests/Editor/AtlasIdsTests.cs",
                "Assets/_Scripts/Tests/Editor/NotAtlasIdsTests.cs",
                "Assets/_Scripts/Data/CosmicShore.Data.asmdef",
            };
            var word = filter.Split(' ')[0];
            return all.Where(p => p.Contains(word));
        }

        [TestCase("Assets/Resources/ElementalAbilityMaps/Angler.asset", false, "V:Angler")]
        [TestCase("Assets/_SO_Assets/Games/ArcadeGameAstroLeague.asset", false, "G:AstroLeague")]
        [TestCase("Assets/_Scripts/Tests/Editor/AtlasIdsTests.cs", false, "test:AtlasIdsTests")]
        [TestCase("Assets/_Scripts/Data/CosmicShore.Data.asmdef", false, "asm:CosmicShore.Data")]
        [TestCase("Assets/_Scripts/Controller/Vessel.cs", false, "f:Assets/_Scripts/Controller/Vessel.cs")]
        [TestCase("Assets/_Scripts/Audio", true, "d:Assets/_Scripts/Audio")]
        public void IdForPath_FollowsTheAtlasNames(string path, bool folder, string id) =>
            Assert.AreEqual(id, AtlasIds.IdForPath(path, folder));

        [TestCase("V:Angler", "Assets/Resources/ElementalAbilityMaps/Angler.asset")]
        [TestCase("G:AstroLeague", "Assets/_SO_Assets/Games/ArcadeGameAstroLeague.asset")]
        [TestCase("test:AtlasIdsTests", "Assets/_Scripts/Tests/Editor/AtlasIdsTests.cs")]
        [TestCase("asm:CosmicShore.Data", "Assets/_Scripts/Data/CosmicShore.Data.asmdef")]
        [TestCase("f:Assets/X.cs", "Assets/X.cs")]
        [TestCase("f:Tools/Build/lore.py", "")]
        [TestCase("L:core", "")]
        [TestCase("nonsense", "")]
        public void PathForId_FindsTheFile(string id, string path) =>
            Assert.AreEqual(path, AtlasIds.PathForId(id, Fake));

        [Test]
        public void TryParseClip_ReadsTheUnityButton()
        {
            Assert.IsTrue(AtlasIds.TryParseClip("atlas:V:Angler Assets/Resources/ElementalAbilityMaps/Angler.asset ", out var id, out var path));
            Assert.AreEqual("V:Angler", id);
            Assert.AreEqual("Assets/Resources/ElementalAbilityMaps/Angler.asset", path);
            Assert.IsTrue(AtlasIds.TryParseClip("atlas:f:Assets/My Folder/A B.cs Assets/My Folder/A B.cs", out id, out path));
            Assert.AreEqual("Assets/My Folder/A B.cs", path);
            Assert.IsFalse(AtlasIds.TryParseClip("Some prompt\natlas:x", out _, out _));
            Assert.IsFalse(AtlasIds.TryParseClip("V:Angler", out _, out _));
        }
    }
}
