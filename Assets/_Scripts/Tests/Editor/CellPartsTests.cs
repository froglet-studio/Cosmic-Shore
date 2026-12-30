using CosmicShore.Core;
using CosmicShore.Game;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The cell kit's drawn nuclei, membranes and cytoplasm (Tools/Build/cell_kit/cell_parts.py) keep the rules
    /// the game reads off them: the control radius, a playable bake, a mote the instanced path accepts.</summary>
    public class CellPartsTests
    {
        const string Folder = "Assets/_Prefabs/Environment/CellParts";

        static System.Collections.Generic.IEnumerable<GameObject> Prefabs(string kind)
        {
            foreach (string guid in AssetDatabase.FindAssets($"t:Prefab {kind}", new[] { Folder }))
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(guid));
                if (prefab && prefab.name.StartsWith(kind + " ")) yield return prefab;
            }
        }

        [Test]
        public void EveryNucleusKeepsTheControlRadius()
        {
            int seen = 0;
            foreach (var prefab in Prefabs("Nucleus"))
            {
                var mesh = prefab.GetComponent<MeshFilter>().sharedMesh;
                Assert.IsNotNull(mesh, prefab.name);
                Vector3 extents = Vector3.Scale(mesh.bounds.extents, prefab.transform.localScale);
                Assert.AreEqual(391.911f, extents.x, 0.01f, prefab.name);
                Assert.AreEqual(391.911f, extents.y, 0.01f, prefab.name);
                Assert.AreEqual(391.911f, extents.z, 0.01f, prefab.name);
                Assert.IsNull(prefab.GetComponentInChildren<Collider>(), prefab.name);
                seen++;
            }
            Assert.GreaterOrEqual(seen, 24);
        }

        [Test]
        public void ANucleusWithWorkingPartsKeepsThemInsideHoweverTheyTurn()
        {
            int seen = 0;
            foreach (var prefab in Prefabs("Nucleus"))
            {
                if (!prefab.TryGetComponent(out NucleusMotion _)) continue;
                foreach (var filter in prefab.GetComponentsInChildren<MeshFilter>())
                {
                    if (filter.transform == prefab.transform) continue;
                    Assert.AreEqual(Vector3.zero, filter.transform.localPosition, $"{prefab.name}: a part turns about the centre");
                    Assert.AreEqual(Vector3.one, filter.transform.localScale, prefab.name);
                    foreach (Vector3 v in filter.sharedMesh.vertices)
                        Assert.LessOrEqual(v.magnitude, 1.001f, $"{prefab.name}: {filter.name} would leave the control zone as it turns");
                }
                seen++;
            }
            Assert.GreaterOrEqual(seen, 5);
        }

        [Test]
        public void EveryMembranePlaysItsBakeAtTheSharedRadius()
        {
            int seen = 0;
            foreach (var prefab in Prefabs("Membrane"))
            {
                var membrane = prefab.GetComponent<CapsuleMembrane>();
                var preset = membrane.AnimationPreset;
                Assert.IsTrue(preset && preset.IsValid, prefab.name);
                Assert.IsTrue(preset.Signature.Matches(membrane.CurrentSignature), $"{prefab.name}: the bake is stale");
                Assert.AreEqual(1200f, membrane.Radius, 0.01f, prefab.name);
                Assert.IsNotNull(preset.PieceScales, $"{prefab.name}: one size per piece");
                Assert.AreEqual(preset.FrameCount * preset.CapsuleCount, preset.Rotations.Length, prefab.name);
                seen++;
            }
            Assert.GreaterOrEqual(seen, 24);
        }

        [Test]
        public void EveryMoteIsOneMeshAndNothingElse()
        {
            int seen = 0;
            foreach (var prefab in Prefabs("Shard"))
            {
                Assert.AreEqual(0, prefab.transform.childCount, prefab.name);
                Assert.AreEqual(3, prefab.GetComponents<Component>().Length, $"{prefab.name}: transform, filter, renderer");
                Assert.AreEqual(1, prefab.GetComponent<MeshRenderer>().sharedMaterials.Length, prefab.name);
                Assert.IsNotNull(prefab.GetComponent<MeshFilter>().sharedMesh, prefab.name);
                seen++;
            }
            Assert.GreaterOrEqual(seen, 24);
        }

        [Test]
        public void EveryLayoutStaysInTheCellAndLeavesNoPlaceEmpty()
        {
            var state = Random.state;
            Random.InitState(3);
            try
            {
                foreach (CytoplasmLayout layout in System.Enum.GetValues(typeof(CytoplasmLayout)))
                {
                    var octants = new int[8];
                    for (int i = 0; i < 4000; i++)
                    {
                        Vector3 p = CytoplasmLayouts.Place(layout, 1200f);
                        Assert.LessOrEqual(p.magnitude, 1200.1f, layout.ToString());
                        float d = CytoplasmLayouts.Density(layout, p / 1200f);
                        Assert.IsTrue(d >= CytoplasmLayouts.KeepOf(layout) && d <= 1f, $"{layout}: density {d}");
                        octants[(p.x > 0 ? 1 : 0) | (p.y > 0 ? 2 : 0) | (p.z > 0 ? 4 : 0)]++;
                    }
                    foreach (int n in octants) Assert.Greater(n, 80, $"{layout}: an eighth of the cell is nearly bare");
                }
            }
            finally
            {
                Random.state = state;
            }
        }

        [Test]
        public void EverySkyIsTheGamesOwnSkyInItsOwnColours()
        {
            var shared = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat");
            Assert.IsNotNull(shared);
            int seen = 0;
            foreach (string guid in AssetDatabase.FindAssets("t:Material", new[] { "Assets/_Graphics/Skyboxes/CellParts" }))
            {
                var sky = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(guid));
                Assert.AreSame(shared.shader, sky.shader, sky.name);
                for (int i = 0; i < shared.shader.GetPropertyCount(); i++)
                {
                    if (shared.shader.GetPropertyType(i) != UnityEngine.Rendering.ShaderPropertyType.Color) continue;
                    int id = shared.shader.GetPropertyNameId(i);
                    Assert.AreEqual(shared.GetColor(id), sky.GetColor(id), $"{sky.name} {shared.shader.GetPropertyName(i)}");
                }
                seen++;
            }
            Assert.GreaterOrEqual(seen, 37);
        }

        [Test]
        public void EveryNumberASkyIsMadeOfIsInTheShaderAndTheSharedSkyHasTheNewOnesOff()
        {
            var shared = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat");
            foreach (string strength in new[] { "_CurtainStrength", "_SisterStrength", "_ShaftStrength", "_CurrentStrength", "_RidgeStrength", "_HaloStrength",
                "_TrunkStrength", "_RockStrength", "_TownStrength", "_CanvasStrength", "_DrapeStrength", "_SeaStrength", "_ArchStrength", "_ShelfStrength", "_CloudStrength", "_WheelStrength", "_PageStrength", "_StandStrength", "_PipeStrength", "_PaneStrength", "_GlobeStrength", "_GrassStrength" })
            {
                Assert.GreaterOrEqual(shared.shader.FindPropertyIndex(strength), 0, strength);
                Assert.AreEqual(0f, shared.GetFloat(strength), $"{strength}: only a cell's own sky lights this");
            }
            Assert.IsFalse(UnityEditor.ShaderUtil.ShaderHasError(shared.shader));
        }

        /// <summary>What only the next world's sky has is not in this one's compiled variant, so it must wait for the
        /// dark half way instead of being mixed in from the start.</summary>
        [Test]
        public void SceneryOnlyOneSkyHasComesUpInItsOwnHalfOfAPassage()
        {
            var from = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat");
            var to = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/CellParts/Sky Savanna.mat");
            Assert.IsTrue(to.IsKeywordEnabled("_SKY_STAND_0"));
            // Laid exactly as the next world's, only not lit: the case a plain mix would start too early.
            var bare = new Material(to);
            bare.SetFloat("_StandStrength", 0f);
            bare.shaderKeywords = from.shaderKeywords;
            var drawn = new Material(from);
            try
            {
                SkyPassage.Blend(drawn, bare, to, 0.4f);
                Assert.AreEqual(0f, drawn.GetFloat("_StandStrength"), 1e-4f);
                Assert.IsFalse(drawn.IsKeywordEnabled("_SKY_STAND_0"));
                SkyPassage.Blend(drawn, bare, to, 0.75f);
                Assert.AreEqual(to.GetFloat("_StandStrength") * 0.5f, drawn.GetFloat("_StandStrength"), 1e-4f);
                Assert.IsTrue(drawn.IsKeywordEnabled("_SKY_STAND_0"));
            }
            finally
            {
                Object.DestroyImmediate(drawn);
                Object.DestroyImmediate(bare);
            }
        }

        /// <summary>Two kinds of shard: each kind's are numbered without gaps at every count, so each fills its own array
        /// and a field that grows never moves one. An <c>every</c> below 2 is a field of one kind.</summary>
        [Test]
        public void TwoKindsOfShardEachFillTheirOwnArray([Values(0, 1, 2, 5)] int every)
        {
            int first = 0, second = 0;
            for (int i = 0; i < 200; i++)
            {
                bool companion = CytoplasmKinds.IsCompanion(i, every);
                Assert.AreEqual(companion ? second++ : first++, CytoplasmKinds.Slot(i, every), $"shard {i}, one in {every}");
                Assert.AreEqual(second, CytoplasmKinds.Companions(i + 1, every), $"of {i + 1}, one in {every}");
            }
            Assert.AreEqual(every > 1 ? 200 / every : 0, second);
        }

        [Test]
        public void ASkyBeginsOutsideTheWallAndIsWholeInside()
        {
            const float radius = 3000f, far = 1e6f;
            Assert.AreEqual(0f, SkyPassage.Arrival(radius * SkyPassage.Begins, radius, far), 1e-4f);
            Assert.AreEqual(1f, SkyPassage.Arrival(radius * (SkyPassage.Begins - SkyPassage.Length), radius, far), 1e-4f);
            Assert.AreEqual(1f, SkyPassage.Arrival(0f, radius, far), 1e-4f);
            Assert.AreEqual(0f, SkyPassage.Arrival(100f, 0f, far), "a membrane not yet built has no sky");
            // Half way between two worlds that nearly touch, neither has the sky.
            Assert.AreEqual(0f, SkyPassage.Arrival(3050f, radius, 3050f), 1e-4f);
        }

        [Test]
        public void ASkyPassageIsEachSkyAtItsEndsAndDarkBetween()
        {
            var from = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat");
            var to = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/CellParts/Sky Nursery.mat");
            var drawn = new Material(from);
            // The clouds of this one are laid as the scene's are, only brighter; its stars are not.
            var alike = new Material(from);
            alike.SetFloat("_NebulaStrength", 1f);
            alike.SetFloat("_StarDensity", 120f);
            try
            {
                Assert.AreNotEqual(from.GetFloat("_NebulaScale"), to.GetFloat("_NebulaScale"), "this test needs a sky with clouds of its own");
                foreach (var (arrival, sky, light) in new[] { (0f, from, 1f), (0.25f, from, 0.5f), (0.5f, to, 0f), (0.75f, to, 0.5f), (1f, to, 1f) })
                {
                    SkyPassage.Blend(drawn, from, to, arrival);
                    Assert.AreEqual(sky.GetFloat("_NebulaStrength") * light, drawn.GetFloat("_NebulaStrength"), 1e-4f, $"at {arrival}");
                    Assert.AreEqual(sky.GetFloat("_NebulaScale"), drawn.GetFloat("_NebulaScale"), 1e-4f, $"at {arrival}: a shape changes only in the dark");
                    Assert.AreEqual(sky.GetColor("_NebulaColor1"), drawn.GetColor("_NebulaColor1"));
                }
                SkyPassage.Blend(drawn, from, alike, 0.5f);
                Assert.AreEqual((from.GetFloat("_NebulaStrength") + 1f) * 0.5f, drawn.GetFloat("_NebulaStrength"), 1e-4f, "clouds laid alike never go dark");
                Assert.AreEqual(0f, drawn.GetFloat("_StarBrightness"), 1e-4f, "stars laid differently do");
            }
            finally
            {
                Object.DestroyImmediate(drawn);
                Object.DestroyImmediate(alike);
            }
        }
    }
}
