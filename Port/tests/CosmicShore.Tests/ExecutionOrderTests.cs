using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using CosmicShore.Content;
using CosmicShore.Engine;

namespace CosmicShore.Tests;

/// <summary>
/// Unity's script execution order, from both sources (the [DefaultExecutionOrder] attribute and
/// the per-script executionOrder a project keeps in each script's .meta), applied to a scene
/// load's Awake/OnEnable, to Start, and to the per-frame phases.
/// </summary>
public class ExecutionOrderTests
{
    static List<string>? s_log;

    class Plain : MonoBehaviour
    {
        void Awake() => s_log?.Add("plain.Awake");
        void OnEnable() => s_log?.Add("plain.OnEnable");
        void Start() => s_log?.Add("plain.Start");
        void Update() => s_log?.Add("plain.Update");
    }

    [DefaultExecutionOrder(-100)]
    class Early : MonoBehaviour
    {
        void Awake() => s_log?.Add("early.Awake");
        void OnEnable() => s_log?.Add("early.OnEnable");
        void Start() => s_log?.Add("early.Start");
        void Update() => s_log?.Add("early.Update");
    }

    [DefaultExecutionOrder(-100)]
    class AttributeSaysEarly : MonoBehaviour
    {
        void Update() => s_log?.Add("overridden.Update");
    }

    [Fact]
    public void SceneLoad_AwakeAndOnEnable_FollowExecutionOrder_NotHierarchyOrder()
    {
        using var loop = new GameLoop();
        s_log = new List<string>();
        // The default-order behaviour comes first in the hierarchy; the -100 one must still wake first.
        var first = new GameObject("first"); first.SetActive(false); first.AddComponent<Plain>();
        var second = new GameObject("second"); second.SetActive(false);
        var child = new GameObject("child"); child.transform.SetParent(second.transform, false); child.AddComponent<Early>();

        GameObject.ActivateSceneRoots(new[] { first, second }, null);

        Assert.Equal(new[] { "early.Awake", "early.OnEnable", "plain.Awake", "plain.OnEnable" }, s_log);
        s_log = null;
    }

    [Fact]
    public void SceneLoad_AnAwakeThatDeactivatesALaterObject_KeepsItAsleep()
    {
        using var loop = new GameLoop();
        s_log = new List<string>();
        var victim = new GameObject("victim"); victim.SetActive(false); victim.AddComponent<Plain>();
        var killer = new GameObject("killer"); killer.SetActive(false);
        killer.AddComponent<Early>();
        killer.AddComponent<Deactivator>().Target = victim;

        GameObject.ActivateSceneRoots(new[] { victim, killer }, null);

        Assert.DoesNotContain("plain.Awake", s_log);
        s_log = null;
    }

    [DefaultExecutionOrder(-50)]
    class Deactivator : MonoBehaviour
    {
        public GameObject? Target;
        void Awake() => Target?.SetActive(false);
    }

    [Fact]
    public void Start_RunsInExecutionOrder()
    {
        using var loop = new GameLoop();
        s_log = new List<string>();
        var a = new GameObject("a"); a.AddComponent<Plain>();
        var b = new GameObject("b"); b.AddComponent<Early>();
        s_log.Clear();

        loop.Tick(0.016f);

        Assert.True(s_log.IndexOf("early.Start") < s_log.IndexOf("plain.Start"));
        Assert.True(s_log.IndexOf("early.Update") < s_log.IndexOf("plain.Update"));
        s_log = null;
    }

    [Fact]
    public void MetaExecutionOrder_OverridesTheAttribute()
    {
        using var loop = new GameLoop();
        ScriptExecutionOrder.Set(typeof(AttributeSaysEarly), 500);
        try
        {
            s_log = new List<string>();
            new GameObject("o").AddComponent<AttributeSaysEarly>();
            new GameObject("p").AddComponent<Plain>();
            loop.Tick(0.016f);
            Assert.True(s_log.IndexOf("plain.Update") < s_log.IndexOf("overridden.Update"));
        }
        finally
        {
            ScriptExecutionOrder.Set(typeof(AttributeSaysEarly), 0);
            s_log = null;
        }
    }

    [Fact]
    public void AssetDatabase_ReadsExecutionOrderFromScriptMetas()
    {
        var root = Path.Combine(Path.GetTempPath(), "amoebius-exec-" + Guid.NewGuid().ToString("N"));
        var assets = Path.Combine(root, "Assets");
        Directory.CreateDirectory(assets);
        try
        {
            File.WriteAllText(Path.Combine(assets, "Ordered.cs"), "class Ordered {}");
            File.WriteAllText(Path.Combine(assets, "Ordered.cs.meta"),
                "fileFormatVersion: 2\nguid: 0123456789abcdef0123456789abcdef\nMonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: -56\n  icon: {instanceID: 0}\n");
            File.WriteAllText(Path.Combine(assets, "Default.cs"), "class Default {}");
            File.WriteAllText(Path.Combine(assets, "Default.cs.meta"),
                "fileFormatVersion: 2\nguid: fedcba9876543210fedcba9876543210\nMonoImporter:\n  executionOrder: 0\n");

            var orders = new AssetDatabase(root).ScriptExecutionOrders();

            Assert.Equal(-56, orders["0123456789abcdef0123456789abcdef"]);
            Assert.False(orders.ContainsKey("fedcba9876543210fedcba9876543210"));
        }
        finally { Directory.Delete(root, true); }
    }

    /// <summary>The guids and orders kept between starts: only a meta that changed is opened, and a damaged index is read past.</summary>
    [Fact]
    public void AssetDatabase_OpensOnlyTheMetasThatChangedSinceTheLastStart()
    {
        var root = Path.Combine(Path.GetTempPath(), "amoebius-index-" + Guid.NewGuid().ToString("N"));
        var assets = Directory.CreateDirectory(Path.Combine(root, "Assets", "Deep")).FullName;
        var kept = MetaIndex.Folder;
        MetaIndex.Folder = Path.Combine(root, "index");
        try
        {
            const string first = "0123456789abcdef0123456789abcdef", second = "fedcba9876543210fedcba9876543210", third = "00000000000000000000000000000abc";
            string script = Path.Combine(assets, "Ordered.cs.meta"), art = Path.Combine(assets, "Art.png.meta");
            File.WriteAllText(script, $"fileFormatVersion: 2\nguid: {first}\nMonoImporter:\n  executionOrder: -56\n");
            File.WriteAllText(art, $"fileFormatVersion: 2\nguid: {second}\nTextureImporter:\n  executionOrder: 9\n");
            void Same(AssetDatabase db, string artGuid)
            {
                Assert.Equal(2, db.AssetCount);
                Assert.Equal(Path.Combine(assets, "Ordered.cs"), db.PathOf(first));
                Assert.Equal(artGuid, db.GuidOf(Path.Combine(assets, "Art.png")));
                Assert.Equal(-56, Assert.Single(db.ScriptExecutionOrders()).Value);
            }

            Same(new AssetDatabase(root), second);
            Assert.Equal(2, MetaIndex.Opened);
            Same(new AssetDatabase(root), second);
            Assert.Equal(0, MetaIndex.Opened);

            File.WriteAllText(art, $"fileFormatVersion: 2\nguid: {third}\nTextureImporter:\n  executionOrder: 9\n"); // same size
            File.SetLastWriteTimeUtc(art, DateTime.UtcNow.AddSeconds(5));
            Same(new AssetDatabase(root), third);
            Assert.Equal(1, MetaIndex.Opened);

            var index = Assert.Single(Directory.GetFiles(MetaIndex.Folder));
            File.WriteAllText(index, File.ReadAllText(index)[..60]);
            Same(new AssetDatabase(root), third);
            Assert.Equal(2, MetaIndex.Opened);
        }
        finally { MetaIndex.Folder = kept; Directory.Delete(root, true); }
    }

    /// <summary>A boot reads the last boot's pictures on another thread, and gets the same picture as reading it in place.</summary>
    [Fact]
    public void ReadAhead_GivesTheSamePictureAsReadingItInPlace()
    {
        var root = Path.Combine(Path.GetTempPath(), "amoebius-ahead-" + Guid.NewGuid().ToString("N"));
        var assets = Directory.CreateDirectory(Path.Combine(root, "Assets")).FullName;
        var kept = MetaIndex.Folder;
        MetaIndex.Folder = Path.Combine(root, "index");
        try
        {
            const string good = "0123456789abcdef0123456789abcdef", broken = "fedcba9876543210fedcba9876543210";
            // a 2x1 RGBA bitmap: red, then blue
            var bmp = Convert.FromHexString("424D3E000000000000003600000028000000020000000100000001001800000000000800000000000000000000000000000000000000" + "0000FFFF00000000");
            File.WriteAllBytes(Path.Combine(assets, "Two.bmp"), bmp);
            File.WriteAllText(Path.Combine(assets, "Two.bmp.meta"), $"fileFormatVersion: 2\nguid: {good}\nTextureImporter:\n  maxTextureSize: 2048\n");
            File.WriteAllText(Path.Combine(assets, "Bad.png"), "not a picture");
            File.WriteAllText(Path.Combine(assets, "Bad.png.meta"), $"fileFormatVersion: 2\nguid: {broken}\nTextureImporter:\n  maxTextureSize: 2048\n");

            (byte[] pixels, int taken) Boot()
            {
                var db = new AssetDatabase(root);
                db.Ahead = ReadAhead.Begin(db, threads: 1);
                var textures = new CosmicShore.Content.Textures.TextureImporter(db);
                var two = textures.LoadTexture(new ObjRef(CosmicShore.Content.Textures.TextureImporter.TextureFileId, good, 3));
                Assert.Null(textures.LoadTexture(new ObjRef(CosmicShore.Content.Textures.TextureImporter.TextureFileId, broken, 3)));
                db.Ahead.Finish();
                return (two.GetPixels32().SelectMany(c => new[] { c.r, c.g, c.b, c.a }).ToArray(), db.Ahead.Taken);
            }

            var first = Boot();
            var second = Boot();
            Assert.Equal(0, first.taken);
            Assert.Equal(2, second.taken);
            Assert.Equal(new byte[] { 255, 0, 0, 255, 0, 0, 255, 255 }, first.pixels);
            Assert.Equal(first.pixels, second.pixels);
        }
        finally { MetaIndex.Folder = kept; Directory.Delete(root, true); }
    }
}
