using CosmicShore.Data;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The Diorama card's act library (Frogma Rev 132 M3): its paths and the shipped asset.</summary>
    public class CardActLibraryTests
    {
        const string AssetPath = "Assets/_SO_Assets/Arcade Game Config/CardActLibrary.asset";

        [Test]
        public void Sample_HitsTheEndsOfEverySegment()
        {
            var chain = new[]
            {
                new Vector2(0, 0), new Vector2(10, 0), new Vector2(20, 0), new Vector2(30, 0),
                new Vector2(40, 0), new Vector2(50, 0), new Vector2(60, 0),
            };
            Assert.AreEqual(new Vector2(0, 0), CardActLibrarySO.Sample(chain, 0f));
            Assert.AreEqual(30f, CardActLibrarySO.Sample(chain, 0.5f).x, 1e-4f);
            Assert.AreEqual(new Vector2(60, 0), CardActLibrarySO.Sample(chain, 1f));
            Assert.AreEqual(new Vector2(60, 0), CardActLibrarySO.Sample(chain, 2f), "t is clamped");
            Assert.AreEqual(Vector2.zero, CardActLibrarySO.Sample(null, 0.5f));
        }

        [Test]
        public void ShippedLibrary_HasALookForEveryKind_AndScarabScrambleScores()
        {
            var library = AssetDatabase.LoadAssetAtPath<CardActLibrarySO>(AssetPath);
            Assert.IsNotNull(library, AssetPath);
            foreach (CardActKind kind in System.Enum.GetValues(typeof(CardActKind)))
                Assert.IsNotNull(library.LookFor(kind), $"no look for {kind}");
            var scarab = library.ActFor(GameModes.ScarabScramble);
            Assert.IsNotNull(scarab, "Scarab Scramble has no act");
            Assert.AreEqual(CardActKind.Score, scarab.Kind);
            Assert.IsNotEmpty(library.LookFor(CardActKind.Score).ShotPath, "the ball has no path");
        }
    }
}
