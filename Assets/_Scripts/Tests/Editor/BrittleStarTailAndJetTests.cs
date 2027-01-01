using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The Brittle Star's camera sits straight behind it, so nothing it streams may cover its pilot's view.</summary>
    public class BrittleStarTailAndJetTests
    {
        const string Prefab = "Assets/_Prefabs/Spacevessels/BrittleStar.prefab";

        static GameObject Ship => AssetDatabase.LoadAssetAtPath<GameObject>(Prefab);

        [Test]
        public void ItsLongTail_IsHiddenFromItsOwnPilot() =>
            Assert.IsTrue(new SerializedObject(Ship.GetComponent<VesselTailAndJets>()).FindProperty("hideTailFromOwnPilot").boolValue);

        [Test]
        public void ItHasOnePlume_OnTheCentreEngine_WithItsMaterial()
        {
            var plumes = Ship.GetComponentsInChildren<JetPlume>(true);
            Assert.AreEqual(1, plumes.Length);
            Vector3 at = Ship.transform.InverseTransformPoint(plumes[0].transform.position);
            Assert.AreEqual(0f, at.x, 1e-3f);
            Assert.AreEqual(0f, at.y, 1e-3f);
            Assert.AreEqual("CosmicShore/JetPlume", plumes[0].GetComponent<MeshRenderer>().sharedMaterial.shader.name);
        }

        [Test]
        public void ThePlume_TiltsForItsPilotOnly()
        {
            var ship = Object.Instantiate(Ship.GetComponentInChildren<JetPlume>(true).gameObject);
            try
            {
                var plume = ship.GetComponent<JetPlume>();
                plume.Pose(45f, 0.016f, ownPilot: true);
                Assert.Less((plume.transform.rotation * Vector3.back).y, -0.3f, "the pilot sees it slope down");
                plume.Pose(45f, 0.016f, ownPilot: false);
                Assert.AreEqual(0f, (plume.transform.rotation * Vector3.back).y, 1e-4f, "everyone else sees it straight");
            }
            finally { Object.DestroyImmediate(ship); }
        }

        [Test]
        public void ThePlume_ShootsOutOnABoost_AndReelsBackIn()
        {
            var ship = Object.Instantiate(Ship.GetComponentInChildren<JetPlume>(true).gameObject);
            Material look = null;
            try
            {
                var plume = ship.GetComponent<JetPlume>();
                // Its own numbers, so tuning the material's sliders never breaks this.
                var view = ship.GetComponent<MeshRenderer>();
                view.sharedMaterial = look = new Material(view.sharedMaterial);
                look.SetFloat("_TrailSeconds", 0.3f); look.SetFloat("_CatchUpSeconds", 0.3f);
                look.SetFloat("_MaxLength", 300f); look.SetFloat("_IdleLength", 2f);
                float LengthAfter(float speed) { for (int i = 0; i < 180; i++) plume.Pose(speed, 1f / 60f, true); return plume.Length; }

                float cruise = LengthAfter(45f);
                plume.Pose(270f, 1f / 60f, true);
                Assert.Less(plume.Length, cruise * 2f, "it grows out, it does not jump");
                Assert.AreEqual(cruise * 6f, LengthAfter(270f), cruise * 0.1f);
                Assert.AreEqual(cruise, LengthAfter(45f), cruise * 0.1f);
            }
            finally { Object.DestroyImmediate(ship); Object.DestroyImmediate(look); }
        }

        [Test]
        public void ThePlume_OpensFromTheEngineBackwards()
        {
            var look = Ship.GetComponentInChildren<JetPlume>(true).GetComponent<MeshRenderer>().sharedMaterial;
            Assert.Less(look.GetFloat("_NozzleRadius") * 4f, look.GetFloat("_EndRadius"));
        }
    }
}
