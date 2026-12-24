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
            Assert.GreaterOrEqual(seen, 10);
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
            Assert.GreaterOrEqual(seen, 10);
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
            Assert.GreaterOrEqual(seen, 10);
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
                        Assert.IsTrue(d >= CytoplasmLayouts.Keep && d <= 1f, $"{layout}: density {d}");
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
            Assert.GreaterOrEqual(seen, 9);
        }
    }
}
