#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The boost and velocity flares light the parts they mean on every hull (2026-12-02). Unity orders a model's
    /// submeshes by the order its polygons first use each material, so the old fixed slots (3 the engine, 0 the domain)
    /// lit the wrong part on most hulls: slot 0 was the whole body on the Manta, Goby, Honeyguide and most others.
    /// The slots are now found by the material they wear (<see cref="VesselCustomization.FindSlots"/>) and the flare
    /// is written only there (<see cref="VesselAnimation.WriteFlare"/>).
    /// </summary>
    public class VesselFlareSlotTests
    {
        static readonly int ColorMultiplierId = Shader.PropertyToID("_ColorMultiplier");
        static readonly int OtherId = Shader.PropertyToID("_VisionBand");

        static Material Mat(string name) => new Material(Shader.Find("Hidden/InternalErrorShader")) { name = name };

        [Test]
        public void TheEngine_IsFoundByItsMaterial_WhereverUnityPutIt()
        {
            var body = Mat("Body");
            var domain = Mat("Domain");
            var window = Mat("Window");
            var engine = Mat("Engine");
            var slots = new List<int>();

            // The Goby's Unity order: (Body, Domain, Engine, Window) - the engine on slot 2, not 3.
            VesselCustomization.FindSlots(new[] { body, domain, engine, window }, new[] { engine }, slots);
            CollectionAssert.AreEqual(new[] { 2 }, slots);

            // An empty slot and a missing identity list find nothing and throw nothing.
            slots.Clear();
            VesselCustomization.FindSlots(new[] { null, body }, new[] { engine }, slots);
            VesselCustomization.FindSlots(new[] { engine }, null, slots);
            Assert.IsEmpty(slots);
        }

        [Test]
        public void TheFlare_LightsOnlyItsSlots_AndKeepsTheirOtherValues()
        {
            var go = new GameObject("hull");
            try
            {
                var renderer = go.AddComponent<MeshRenderer>();
                renderer.sharedMaterials = new[] { Mat("Body"), Mat("Domain"), Mat("Engine"), Mat("Window") };

                var block = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(block, 2);
                block.SetFloat(OtherId, 0.25f);   // another writer's per-slot value (the vision band)
                renderer.SetPropertyBlock(block, 2);

                var targets = new[] { new VesselCustomization.MaterialSlot(renderer, 2) };
                VesselAnimation.WriteFlare(targets, new MaterialPropertyBlock(), 5f);

                renderer.GetPropertyBlock(block, 2);
                Assert.AreEqual(5f, block.GetFloat(ColorMultiplierId), "the engine slot is lit");
                Assert.AreEqual(0.25f, block.GetFloat(OtherId), "the slot's other writer survives");

                renderer.GetPropertyBlock(block, 0);
                Assert.AreEqual(0f, block.GetFloat(ColorMultiplierId), "the body is never touched");
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
        }
    }
}
#endif
