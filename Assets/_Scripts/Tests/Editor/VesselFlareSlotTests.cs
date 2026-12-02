#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The boost glow and the shove glow land on the slots their materials name, never on a fixed index.
    ///
    /// WHY THIS MATTERS:
    /// Unity orders an FBX's submeshes by the order the polygons first use each material, not by the file's material
    /// list (Docs/VesselModels/COLOR.md). <c>VesselAnimation</c> used to brighten slot 3 as the engine and slot 0 as the
    /// domain, which lit the glass or the domain on the Goby, Grizzly, Jewel Wasp, Meerkat, Starling, Wrasse, Dolphin,
    /// Serpent and Urchin, and the whole body on most hulls whenever a velocity modifier decayed. The flares now find
    /// the slots by identity: the engine flare every slot wearing <c>EngineVesselMaterial</c>, the body flare the domain
    /// slots <c>VesselCustomization</c> paints. <c>Tools/Build/author_engine_flare_assets.py</c> wires the material.
    /// </summary>
    public class VesselFlareSlotTests
    {
        sealed class FlareTestAnimation : VesselAnimation
        {
            protected override void AssignTransforms() { }
            protected override void PerformShipPuppetry(float p, float y, float r, float t) { }
        }

        static readonly int ColorMultiplier = Shader.PropertyToID("_ColorMultiplier");
        readonly List<Object> _made = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var made in _made)
                if (made) Object.DestroyImmediate(made);
            _made.Clear();
        }

        T Track<T>(T made) where T : Object
        {
            _made.Add(made);
            return made;
        }

        Material Mat(string name) => Track(new Material(Shader.Find("Hidden/InternalErrorShader")) { name = name });

        SkinnedMeshRenderer Hull(string name, params Material[] slots)
        {
            var mesh = Track(new Mesh { name = name });
            mesh.vertices = new[] { Vector3.zero, Vector3.right, Vector3.up };
            mesh.subMeshCount = slots.Length;
            for (int i = 0; i < slots.Length; i++) mesh.SetTriangles(new[] { 0, 1, 2 }, i);

            var renderer = Track(new GameObject(name)).AddComponent<SkinnedMeshRenderer>();
            renderer.sharedMesh = mesh;
            renderer.sharedMaterials = slots;
            return renderer;
        }

        VesselCustomization Customization(Material domainIdentity, params SkinnedMeshRenderer[] painted)
        {
            var customization = Track(new GameObject("Customization")).AddComponent<VesselCustomization>();
            var so = new SerializedObject(customization);
            var geometries = so.FindProperty("_shipGeometries");
            geometries.arraySize = painted.Length;
            for (int i = 0; i < painted.Length; i++)
                geometries.GetArrayElementAtIndex(i).objectReferenceValue = painted[i].gameObject;
            var identities = so.FindProperty("_domainReplacesMaterials");
            identities.arraySize = domainIdentity ? 1 : 0;
            if (domainIdentity) identities.GetArrayElementAtIndex(0).objectReferenceValue = domainIdentity;
            so.ApplyModifiedPropertiesWithoutUndo();
            return customization;
        }

        FlareTestAnimation Animation(SkinnedMeshRenderer animated, Material engine)
        {
            var animation = Track(new GameObject("Animation")).AddComponent<FlareTestAnimation>();
            animation.SkinnedMeshRenderer = animated;
            animation.EngineMaterial = engine;
            return animation;
        }

        static float Multiplier(Renderer renderer, int slot)
        {
            var block = new MaterialPropertyBlock();
            renderer.GetPropertyBlock(block, slot);
            return block.isEmpty ? 0f : block.GetFloat(ColorMultiplier);
        }

        [Test]
        public void AHullWhoseEngineIsNotSlotThree_FlaresItsEngineSlot()
        {
            // The Goby / Grizzly order: Body, Domain, Engine, Window. Slot 3 is the glass.
            var engine = Mat("EngineVesselMaterial");
            var domain = Mat("GreenAccent");
            var hull = Hull("Hull", Mat("Body"), domain, engine, Mat("Window"));
            var animation = Animation(hull, engine);
            animation.ResolveFlareTargets(Customization(domain, hull));

            animation.FlareEngine();
            Assert.AreEqual(5f, Multiplier(hull, 2), "the slot wearing the engine material glows");
            Assert.AreEqual(0f, Multiplier(hull, 3), "slot 3, the glass here, is never touched");
            Assert.AreEqual(0f, Multiplier(hull, 0), "the body does not glow with the boost");

            animation.StopFlareEngine();
            Assert.AreEqual(1f, Multiplier(hull, 2), "stopping returns the engine to rest");
        }

        [Test]
        public void TheBodyFlare_BrightensTheDomainSlots_NotSlotZero()
        {
            var engine = Mat("EngineVesselMaterial");
            var domain = Mat("GreenAccent");
            var hull = Hull("Hull", Mat("Body"), domain, engine, Mat("Window"));
            var animation = Animation(hull, engine);
            animation.ResolveFlareTargets(Customization(domain, hull));

            animation.FlareBody(1f);
            Assert.AreEqual(5f, Multiplier(hull, 1), "the domain stripes brighten");
            Assert.AreEqual(0f, Multiplier(hull, 0), "the body is left alone");
            Assert.AreEqual(0f, Multiplier(hull, 2), "the engine is the boost's, not the shove's");
        }

        [Test]
        public void TheSlotsAreTheAuthoredOnes_EvenAfterTheDomainPaint()
        {
            // VesselCustomization replaces the placeholder with the domain material; the flare must still find it.
            var engine = Mat("EngineVesselMaterial");
            var placeholder = Mat("GreenAccent");
            var hull = Hull("Hull", Mat("Body"), placeholder, engine, Mat("Window"));
            var customization = Customization(placeholder, hull);
            var animation = Animation(hull, engine);
            animation.ResolveFlareTargets(customization);

            var painted = hull.sharedMaterials;
            painted[1] = Mat("RubyDomain");
            hull.sharedMaterials = painted;

            animation.FlareBody();
            Assert.AreEqual(5f, Multiplier(hull, 1));
        }

        [Test]
        public void WithNoDomainIdentities_TheBodyFlareFollowsTheSlotIndexPaint()
        {
            // ShipHelper.ApplyShipMaterial paints a skinned hull's slot 0 when no identities are named.
            var engine = Mat("EngineVesselMaterial");
            var hull = Hull("Hull", Mat("Domain"), Mat("Body"), Mat("Window"), engine);
            var animation = Animation(hull, engine);
            animation.ResolveFlareTargets(Customization(null, hull));

            animation.FlareBody();
            Assert.AreEqual(5f, Multiplier(hull, 0));
            animation.FlareEngine();
            Assert.AreEqual(5f, Multiplier(hull, 3), "the engine is found by identity wherever it sits");
        }

        [Test]
        public void TheDrawnHullGlows_WhenTheAnimatedMeshIsAnother()
        {
            // The Wrasse: VesselAnimation's mesh is the hidden SparrowModel1, the drawn hull is the one the domain paints.
            var engine = Mat("EngineVesselMaterial");
            var domain = Mat("GreenAccent");
            var hidden = Hull("Hidden", domain, Mat("Body"), Mat("Engine (embedded)"), Mat("Window"));
            var drawn = Hull("Drawn", Mat("Body"), domain, engine, Mat("Window"));
            var animation = Animation(hidden, engine);
            animation.ResolveFlareTargets(Customization(domain, drawn));

            animation.FlareEngine();
            animation.FlareBody();
            Assert.AreEqual(5f, Multiplier(drawn, 2), "the drawn hull's engine glows");
            Assert.AreEqual(5f, Multiplier(drawn, 1), "the drawn hull's domain glows");
            Assert.AreEqual(0f, Multiplier(hidden, 0), "the hidden mesh gets no domain flare");
        }

        [Test]
        public void EveryVesselPrefab_NamesTheEngineMaterial_AndWearsItByName()
        {
            var engine = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Materials/EngineVesselMaterial.mat");
            Assert.IsNotNull(engine, "EngineVesselMaterial moved; update this test and author_engine_flare_assets.py");

            int checkedHulls = 0;
            foreach (var guid in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/_Prefabs/Spacevessels" }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                foreach (var animation in prefab.GetComponentsInChildren<VesselAnimation>(true))
                {
                    checkedHulls++;
                    Assert.AreSame(engine, animation.EngineMaterial,
                        $"{path}: VesselAnimation does not name EngineVesselMaterial (run author_engine_flare_assets.py)");
                }

                // An engine slot wearing the model's own imported material is outside the colour set and invisible
                // to the flare: the model's .meta remaps it by name.
                foreach (var renderer in prefab.GetComponentsInChildren<Renderer>(true))
                foreach (var material in renderer.sharedMaterials)
                {
                    if (!material || !AssetDatabase.GetAssetPath(material).EndsWith(".fbx", System.StringComparison.OrdinalIgnoreCase))
                        continue;
                    var role = System.Text.RegularExpressions.Regex.Replace(material.name, @"\.\d+$", "");
                    Assert.IsFalse(role == "Engine" || role == "N",
                        $"{path}: '{renderer.name}' wears the model's embedded '{material.name}', not EngineVesselMaterial");
                }
            }
            Assert.Greater(checkedHulls, 20, "the vessel prefabs moved");
        }
    }
}
#endif
