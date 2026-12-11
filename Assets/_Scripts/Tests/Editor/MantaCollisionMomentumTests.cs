using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A prism hit bleeds the Manta's momentum (Garrett, 2026-12-09: "manta needs to be slowed more from collisions").
    /// Before, <see cref="VesselChangeSpeedByPrismEffectSO"/> only dipped the hull's OUTPUT speed for a second while its
    /// tracked speed, Soar included, stayed whole, so a Soaring Manta ploughed through prisms for about a quarter of a
    /// second's distance. Now a full-strength hit also keeps only <c>momentumRetained</c> of the tracked speed (never
    /// below the unboosted cruise), so the Manta winds its Soar back up at its own 1.5/s.
    ///
    /// <para>Locks the curve (<see cref="VesselChangeSpeedByPrismEffectSO.MomentumKept"/>), the shipped Manta value, and
    /// that no other hull's slow asset moved: the field defaults to 1, every hull before this change.</para>
    /// </summary>
    public class MantaCollisionMomentumTests
    {
        const string Folder = "Assets/_SO_Assets/Effects/Vessel Prism Effects/";
        const string MantaPath = Folder + "MantaVesselChangeSpeedByPrism.asset";

        static float Field(Object asset, string name) => new SerializedObject(asset).FindProperty(name).floatValue;

        static VesselChangeSpeedByPrismEffectSO Make(float maxSlow, float retained)
        {
            var so = ScriptableObject.CreateInstance<VesselChangeSpeedByPrismEffectSO>();
            var s = new SerializedObject(so);
            s.FindProperty("maxSlowStrength").floatValue = maxSlow;
            s.FindProperty("momentumRetained").floatValue = retained;
            s.ApplyModifiedPropertiesWithoutUndo();
            return so;
        }

        [Test]
        public void A_full_hit_keeps_momentum_retained_and_a_lighter_one_keeps_more()
        {
            var so = Make(0.5f, 0.5f);
            try
            {
                Assert.AreEqual(0.5f, so.MomentumKept(0.5f), 1e-5f, "a hit at the cap keeps momentumRetained");
                Assert.AreEqual(0.75f, so.MomentumKept(0.25f), 1e-5f, "half the cap bleeds half as much");
                Assert.AreEqual(1f, so.MomentumKept(0f), 1e-5f, "a weightless prism bleeds nothing");
                Assert.AreEqual(0.5f, so.MomentumKept(1.5f), 1e-5f, "a danger prism (3x the cap) bleeds no more than the cap");
            }
            finally { Object.DestroyImmediate(so); }
        }

        [Test]
        public void The_default_leaves_momentum_alone()
        {
            var so = ScriptableObject.CreateInstance<VesselChangeSpeedByPrismEffectSO>();
            try
            {
                Assert.AreEqual(1f, Field(so, "momentumRetained"), 1e-6f, "the default must be every hull before 2026-12-09");
                Assert.AreEqual(1f, so.MomentumKept(10f), 1e-6f);
            }
            finally { Object.DestroyImmediate(so); }
        }

        [Test]
        public void The_shipped_manta_loses_half_its_soar_to_a_full_hit()
        {
            var manta = AssetDatabase.LoadAssetAtPath<VesselChangeSpeedByPrismEffectSO>(MantaPath);
            Assert.IsNotNull(manta, MantaPath);
            Assert.AreEqual(0.5f, Field(manta, "momentumRetained"), 1e-6f, "momentumRetained");
            Assert.AreEqual(0.5f, Field(manta, "maxSlowStrength"), 1e-6f, "maxSlowStrength (the output dip is unchanged)");
            Assert.AreEqual(1f, Field(manta, "speedModifierDuration"), 1e-6f, "speedModifierDuration");
        }

        [Test]
        public void No_other_hull_bleeds_momentum()
        {
            foreach (string guid in AssetDatabase.FindAssets("t:VesselChangeSpeedByPrismEffectSO", new[] { Folder.TrimEnd('/') }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (path == MantaPath) continue;
                var asset = AssetDatabase.LoadAssetAtPath<VesselChangeSpeedByPrismEffectSO>(path);
                Assert.AreEqual(1f, Field(asset, "momentumRetained"), 1e-6f, $"{path} bleeds momentum: give it its own test");
            }
        }
    }
}
