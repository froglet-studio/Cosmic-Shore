using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The Scarab prefab flies the Tumble, with the studio's numbers, and turns only the model under its hull.</summary>
    public class ScarabTumbleConfigTests
    {
        const string Prefab = "Assets/_Prefabs/Spacevessels/Scarab.prefab";

        static GameObject Load() => AssetDatabase.LoadAssetAtPath<GameObject>(Prefab);

        [Test]
        public void ThePrefab_FliesTheFullTumble()
        {
            var transformer = Load().GetComponent<ScarabVesselTransformer>();
            Assert.IsNotNull(transformer.TumbleConfig);
            Assert.AreEqual(ScarabFlightStyle.TumbleFull, transformer.TumbleConfig.Style);
            Assert.IsTrue(transformer.Tumbles);
            Assert.IsTrue(transformer.CanReverse);
        }

        [Test]
        public void HoldingRT_AcceleratesAsTheEngineDid()
        {
            var k = Load().GetComponent<ScarabVesselTransformer>().TumbleConfig.Tuning(120f);
            Assert.AreEqual(120f, k.Push / k.RollTime, 0.5f, "the push of a held forward roll is the shipped 120 u/s2 engine");
        }

        [Test]
        public void TheSomersault_TurnsTheModel_NeverTheHullOrTheRoot()
        {
            var prefab = Load();
            var visual = prefab.GetComponent<ScarabTumbleVisual>();
            Assert.IsNotNull(visual);
            var target = new SerializedObject(visual).FindProperty("spinTarget").objectReferenceValue as Transform;
            Assert.IsNotNull(target);
            Assert.AreEqual("ScarabHull", target.parent.name, "the juke turns ScarabHull; the somersault its child");
            Assert.AreNotEqual(prefab.transform, target);
        }
    }
}
