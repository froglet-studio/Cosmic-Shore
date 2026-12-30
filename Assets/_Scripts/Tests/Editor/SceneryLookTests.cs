using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The scenery paint (<see cref="PrismLook.Scenery"/>, SKIMRACE.md §5f): the look is a blend of two colours of
    /// the worn set and authors none; Skim Race's four cells name it; an environment's lays take it from the scope
    /// the cell opens. How it reads on screen is a hand test (Docs/UNITY_VERIFICATION_CHECKLIST.md).
    /// </summary>
    public class SceneryLookTests
    {
        const string LookPath = "Assets/_SO_Assets/Cell Configs/Time Game Scenery Look.asset";
        const string CellFolder = "Assets/_SO_Assets/Cell Configs/Skim Race Cell Life";

        [Test]
        public void TheLookIsASlightTintOfTheOwnerOnBlue()
        {
            var look = AssetDatabase.LoadAssetAtPath<SceneryLookSO>(LookPath);
            Assert.IsNotNull(look, "written by Tools/Build/author_skimrace_cell_life_assets.py");
            Assert.Greater(look.DomainTint, 0f, "with no tint the three owners cannot be told apart");
            Assert.LessOrEqual(look.DomainTint, 0.35f, "past a slight tint a piece reads as its domain again");

            var blue = new Color(0.1f, 0.3f, 1f, 1f);
            var ruby = new Color(1f, 0.1f, 0.4f, 0.5f);
            var painted = look.Paint(blue, ruby);
            var expected = Color.LerpUnclamped(blue, ruby, look.DomainTint) * look.Brightness;
            Assert.AreEqual(expected.r, painted.r, 1e-5f);
            Assert.AreEqual(expected.g, painted.g, 1e-5f);
            Assert.AreEqual(expected.b, painted.b, 1e-5f);
            Assert.AreEqual(ruby.a, painted.a, 1e-5f, "alpha is the owner's");
            Assert.Greater(painted.b, painted.r, "it still reads as blue");
        }

        [Test]
        public void EverySkimRaceCellNamesTheLook()
        {
            var look = AssetDatabase.LoadAssetAtPath<SceneryLookSO>(LookPath);
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var cell = AssetDatabase.LoadAssetAtPath<CellConfigDataSO>($"{CellFolder}/Skim Race I{intensity} Cell Config.asset");
                Assert.IsNotNull(cell, $"intensity {intensity}");
                Assert.AreSame(look, cell.SceneryLook, $"intensity {intensity} paints its scenery with the Time game look");
            }
        }

        [Test]
        public void AnEnvironmentsLaysTakeTheScopesLook()
        {
            var lays = new System.Collections.Generic.List<PrismLay>
            {
                new(new SpawnPoint(Vector3.zero, Quaternion.identity, Vector3.one), Domains.Jade, PrismKind.Danger),
            };
            Assert.AreEqual(PrismLook.Domain, PrismLayLook.Current, "no scope, no scenery");
            Assert.AreSame(lays, PrismLayLook.In(lays, PrismLayLook.Current), "a cell with no look lays the list it was given");
            using (PrismLayLook.At(PrismLook.Scenery))
            {
                var painted = PrismLayLook.In(lays, PrismLayLook.Current);
                Assert.AreEqual(PrismLook.Scenery, painted[0].Look);
                Assert.AreEqual(Domains.Jade, painted[0].Domain, "ownership is untouched");
                Assert.AreEqual(PrismKind.Danger, painted[0].Kind);
                Assert.AreEqual(PrismLook.Domain, lays[0].Look, "the cached list is left as it was");
            }
            Assert.AreEqual(PrismLook.Domain, PrismLayLook.Current, "the scope closes");
        }
    }
}
