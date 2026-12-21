using System;
using System.IO;
using System.Reflection;
using CosmicShore.Content;
using CosmicShore.Content.Scenes;
using CosmicShore.Engine;
using CosmicShore.Engine.Events;
using CosmicShore.Engine.Soap;
using Object = CosmicShore.Engine.Object;

namespace CosmicShore.Tests;

/// <summary>A pooled object as the game's prefabs build one: an event it owns tells IT to go back to its pool.</summary>
public class ClonedCallProbe : MonoBehaviour
{
    public UnityEvent onRoundEnd = new();

    [NonSerialized] public int returned;
    [NonSerialized] public Transform taken;

    public void ReturnToFactory() => returned++;
    public void Take(Transform part) => taken = part;
}

/// <summary>An asset a persistent call can target: outside every cloned tree.</summary>
public class ClonedCallAsset : ScriptableObject
{
    public UnityEvent onUsed = new();

    [NonSerialized] public int counted;

    public void Count() => counted++;
}

// ─────────────────────────────────────────────────────────────────────────────
// An inspector-wired (persistent) UnityEvent call is DATA in the original engine:
// m_Target, m_MethodName, m_Arguments. Instantiate therefore re-aims a call whose
// target sits inside the cloned tree at the clone's counterpart, like any other
// serialized reference, and leaves a target outside the tree shared.
//
// The port wired each call as a finished closure over the object the loader
// resolved, and cloned the event's listener list by reference. Every clone of a
// prefab then called the prefab TEMPLATE's component. In Breakwater a launched
// missile's round-end listener (SkyBurstProjectile: EventListenerNoParam ->
// Projectile.ReturnToFactory) returned the dormant template, which has no pool:
// the game destroyed it, and the rematch's missile pool cloned a destroyed object
// (NullReferenceException in GenericPoolManager.CreateInstance, from Awake).
// ─────────────────────────────────────────────────────────────────────────────
public class ClonePersistentCallTests : IDisposable
{
    // ══════════════════════════════════════════════════════════════════════
    // Hand-built rigs: the engine's clone rule on its own.
    // ══════════════════════════════════════════════════════════════════════

    static void Set(object target, string field, object value)
    {
        for (var t = target.GetType(); t != null; t = t.BaseType)
        {
            var f = t.GetField(field, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
            if (f != null) { f.SetValue(target, value); return; }
        }
        throw new MissingFieldException(target.GetType().Name, field);
    }

    /// <summary>Prefab assets sit dormant under an inactive root: only their clones ever wake.</summary>
    static GameObject DormantTemplate(string name)
    {
        var assets = new GameObject("__prefab_assets");
        assets.SetActive(false);
        var template = new GameObject(name);
        template.transform.SetParent(assets.transform, false);
        return template;
    }

    /// <summary>The missile's shape: a SOAP listener whose response calls a component on the same object.</summary>
    static (ClonedCallProbe Template, ScriptableEventNoParam Channel) BuildMissileTemplate()
    {
        var go = DormantTemplate("Missile");
        var probe = go.AddComponent<ClonedCallProbe>();

        var channel = ScriptableObject.CreateInstance<ScriptableEventNoParam>();
        var response = new EventListenerNoParam.EventResponse();
        Set(response, "_scriptableEvent", channel);
        var whenRaised = new UnityEvent();
        whenRaised.AddPersistentListener(new UnityAction(probe.ReturnToFactory));
        Set(response, "_response", whenRaised);

        var listener = go.AddComponent<EventListenerNoParam>();
        Set(listener, "_eventResponses", new[] { response });
        Set(listener, "_binding", Enum.ToObject(typeof(EventListenerBase).GetNestedType("Binding", BindingFlags.NonPublic)!, 1)); // UNTIL_DISABLE
        return (probe, channel);
    }

    [Fact]
    public void ClonedListener_CallsItsOwnComponent_NeverTheTemplates()
    {
        using var loop = new GameLoop();
        var (template, channel) = BuildMissileTemplate();
        var first = Object.Instantiate(template);
        var second = Object.Instantiate(template);

        channel.Raise(); // round end, with two missiles out

        Assert.Equal(0, template.returned); // the template was never launched: nothing may call it
        Assert.Equal(1, first.returned);
        Assert.Equal(1, second.returned);
    }

    [Fact]
    public void ClonedEvent_NamesTheClonesComponentAsItsTarget()
    {
        using var loop = new GameLoop();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        template.onRoundEnd.AddPersistentListener(new UnityAction(template.ReturnToFactory));

        var clone = Object.Instantiate(template);

        Assert.NotSame(template.onRoundEnd, clone.onRoundEnd);
        Assert.Equal(1, clone.onRoundEnd.GetPersistentEventCount());
        Assert.Same(clone, clone.onRoundEnd.GetPersistentTarget(0));
        Assert.Equal(nameof(ClonedCallProbe.ReturnToFactory), clone.onRoundEnd.GetPersistentMethodName(0));
        // The template's own event still names the template.
        Assert.Same(template, template.onRoundEnd.GetPersistentTarget(0));
    }

    [Fact]
    public void CloneOfAClone_IsAimedAtItself()
    {
        using var loop = new GameLoop();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        template.onRoundEnd.AddPersistentListener(new UnityAction(template.ReturnToFactory));

        var clone = Object.Instantiate(template);
        var cloneOfClone = Object.Instantiate(clone);
        cloneOfClone.onRoundEnd.Invoke();

        Assert.Equal(0, template.returned);
        Assert.Equal(0, clone.returned);
        Assert.Equal(1, cloneOfClone.returned);
    }

    [Fact]
    public void CallOnAnObjectOutsideTheClonedTree_StaysShared()
    {
        using var loop = new GameLoop();
        var sceneObject = new GameObject("Scoreboard").AddComponent<ClonedCallProbe>();
        var asset = ScriptableObject.CreateInstance<ClonedCallAsset>();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        template.onRoundEnd.AddPersistentListener(new UnityAction(sceneObject.ReturnToFactory));
        template.onRoundEnd.AddPersistentListener(new UnityAction(asset.Count));

        var clone = Object.Instantiate(template);
        clone.onRoundEnd.Invoke();

        Assert.Equal(1, sceneObject.returned); // another scene object: the same one for every clone
        Assert.Equal(1, asset.counted);        // an asset: shared by design
        Assert.Same(sceneObject, clone.onRoundEnd.GetPersistentTarget(0));
        Assert.Same(asset, clone.onRoundEnd.GetPersistentTarget(1));
        Assert.Equal(0, clone.returned);
        Assert.Equal(0, template.returned);
    }

    [Fact]
    public void CallAuthoredAsData_IsReAimedWithItsObjectArgument()
    {
        using var loop = new GameLoop();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        var flame = new GameObject("Flame");
        flame.transform.SetParent(template.transform, false);
        // The loader's form: target, method and argument as data, and the recipe that binds them.
        template.onRoundEnd.AddPersistentListener(template, nameof(ClonedCallProbe.Take), flame.transform,
            static (target, argument) => new UnityAction(() => ((ClonedCallProbe)target).Take((Transform)argument)));

        var clone = Object.Instantiate(template);
        clone.onRoundEnd.Invoke();

        Assert.Same(clone.transform.GetChild(0), clone.taken); // the clone's own flame, not the template's
        Assert.NotSame(flame.transform, clone.taken);
        Assert.Null(template.taken);
    }

    [Fact]
    public void ListenerThatNamesNoObject_IsSharedByEveryClone()
    {
        using var loop = new GameLoop();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        int fired = 0;
        template.onRoundEnd.AddPersistentListener(new UnityAction(() => fired++));

        var clone = Object.Instantiate(template);
        clone.onRoundEnd.Invoke();
        template.onRoundEnd.Invoke();

        Assert.Equal(2, fired);
        Assert.Null(clone.onRoundEnd.GetPersistentTarget(0));
    }

    [Fact]
    public void ClonedAsset_KeepsItsCalls_OnAnEventOfItsOwn()
    {
        using var loop = new GameLoop();
        var sceneObject = new GameObject("Scoreboard").AddComponent<ClonedCallProbe>();
        var asset = ScriptableObject.CreateInstance<ClonedCallAsset>();
        asset.onUsed.AddPersistentListener(new UnityAction(sceneObject.ReturnToFactory));

        var copy = Object.Instantiate(asset);
        int copyOnly = 0;
        copy.onUsed.AddListener(() => copyOnly++);
        copy.onUsed.Invoke();
        asset.onUsed.Invoke();

        Assert.NotSame(asset.onUsed, copy.onUsed);
        Assert.Equal(2, sceneObject.returned); // both events still call the one scene object
        Assert.Equal(1, copyOnly);             // a listener added to the copy stays on the copy
    }

    // ══════════════════════════════════════════════════════════════════════
    // The whole path: a prefab file read by the loader, then cloned as a pool clones it.
    // Root "Missile": the probe (three calls on a direct event) and a SOAP round-end listener
    // (the SkyBurstProjectile shape). Child "Flame": a probe whose call targets the ROOT.
    // ══════════════════════════════════════════════════════════════════════

    internal const string ProbeGuid = "c10e0000000000000000000000000001";
    const string ListenerGuid = "c10e0000000000000000000000000002";
    const string ChannelScriptGuid = "c10e0000000000000000000000000003";
    const string ChannelGuid = "c10e0000000000000000000000000004";
    const string PrefabGuid = "c10e0000000000000000000000000005";

    internal const string Header =
        "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n";

    internal static string Call(string indent, long target, string method, int mode, long objectArgument = 0, int boolArgument = 0, int callState = 2) =>
        $"{indent}- m_Target: {{fileID: {target}}}\n" +
        $"{indent}  m_TargetAssemblyTypeName: \n" +
        $"{indent}  m_MethodName: {method}\n" +
        $"{indent}  m_Mode: {mode}\n" +
        $"{indent}  m_Arguments:\n" +
        $"{indent}    m_ObjectArgument: {{fileID: {objectArgument}}}\n" +
        $"{indent}    m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine\n" +
        $"{indent}    m_IntArgument: 0\n" +
        $"{indent}    m_FloatArgument: 0\n" +
        $"{indent}    m_StringArgument: \n" +
        $"{indent}    m_BoolArgument: {boolArgument}\n" +
        $"{indent}  m_CallState: {callState}\n";

    internal static string GameObjectDoc(long id, string name, params long[] components)
    {
        string list = "";
        foreach (long c in components) list += $"  - component: {{fileID: {c}}}\n";
        return $"--- !u!1 &{id}\nGameObject:\n{Header}  serializedVersion: 6\n  m_Component:\n{list}" +
               $"  m_Layer: 0\n  m_Name: {name}\n  m_TagString: Untagged\n  m_Icon: {{fileID: 0}}\n" +
               "  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: 1\n";
    }

    internal static string TransformDoc(long id, long gameObject, long father, params long[] children)
    {
        string list = children.Length == 0 ? "  m_Children: []\n" : "  m_Children:\n";
        foreach (long c in children) list += $"  - {{fileID: {c}}}\n";
        return $"--- !u!4 &{id}\nTransform:\n{Header}  m_GameObject: {{fileID: {gameObject}}}\n  serializedVersion: 2\n" +
               "  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n  m_LocalPosition: {x: 0, y: 0, z: 0}\n  m_LocalScale: {x: 1, y: 1, z: 1}\n" +
               $"  m_ConstrainProportionsScale: 0\n{list}  m_Father: {{fileID: {father}}}\n  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}\n";
    }

    internal static string ScriptDoc(long id, long gameObject, string scriptGuid, string body) =>
        $"--- !u!114 &{id}\nMonoBehaviour:\n{Header}  m_GameObject: {{fileID: {gameObject}}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n" +
        $"  m_Script: {{fileID: 11500000, guid: {scriptGuid}, type: 3}}\n  m_Name: \n  m_EditorClassIdentifier: \n{body}";

    const long Missile = 100, MissileTransform = 101, MissileProbe = 102, MissileListener = 103;
    const long Flame = 200, FlameTransform = 201, FlameProbe = 202;

    static readonly string MissilePrefab =
        "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" +
        GameObjectDoc(Missile, "Missile", MissileTransform, MissileProbe, MissileListener) +
        TransformDoc(MissileTransform, Missile, father: 0, FlameTransform) +
        ScriptDoc(MissileProbe, Missile, ProbeGuid,
            "  onRoundEnd:\n    m_PersistentCalls:\n      m_Calls:\n" +
            Call("      ", MissileProbe, "ReturnToFactory", mode: 1) +
            Call("      ", Flame, "SetActive", mode: 6, boolArgument: 0) +
            Call("      ", MissileProbe, "Take", mode: 2, objectArgument: FlameTransform)) +
        ScriptDoc(MissileListener, Missile, ListenerGuid,
            "  _binding: 1\n  _disableAfterSubscribing: 0\n  _eventResponses:\n  - Delay: 0\n" +
            $"    ScriptableEvent: {{fileID: 11400000, guid: {ChannelGuid}, type: 2}}\n" +
            "    Response:\n      m_PersistentCalls:\n        m_Calls:\n" +
            Call("        ", MissileProbe, "ReturnToFactory", mode: 1)) +
        GameObjectDoc(Flame, "Flame", FlameTransform, FlameProbe) +
        TransformDoc(FlameTransform, Flame, father: MissileTransform) +
        ScriptDoc(FlameProbe, Flame, ProbeGuid,
            "  onRoundEnd:\n    m_PersistentCalls:\n      m_Calls:\n" +
            Call("      ", MissileProbe, "ReturnToFactory", mode: 1));

    static readonly string ChannelAsset =
        "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n" + Header +
        "  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n" +
        $"  m_Script: {{fileID: 11500000, guid: {ChannelScriptGuid}, type: 3}}\n  m_Name: RoundEnd\n  m_EditorClassIdentifier: \n" +
        "  CategoryIndex: 0\n  Description: \n  _debugLogEnabled: 0\n";

    readonly string _root;

    public ClonePersistentCallTests()
    {
        _root = Path.Combine(Path.GetTempPath(), "cs-clone-calls-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(Path.Combine(_root, "Assets"));
        Directory.CreateDirectory(Path.Combine(_root, "ProjectSettings"));
        // A script resolves as in Unity: class name = file name, namespace read from the file.
        Write("Assets/ClonedCallProbe.cs", "namespace CosmicShore.Tests { }\n", ProbeGuid);
        Write("Assets/EventListenerNoParam.cs", "namespace Obvious.Soap { }\n", ListenerGuid);
        Write("Assets/ScriptableEventNoParam.cs", "namespace Obvious.Soap { }\n", ChannelScriptGuid);
        Write("Assets/RoundEnd.asset", ChannelAsset, ChannelGuid);
        Write("Assets/Missile.prefab", MissilePrefab, PrefabGuid);
    }

    public void Dispose() { try { Directory.Delete(_root, recursive: true); } catch (IOException) { } }

    void Write(string rel, string text, string guid)
    {
        string path = Path.Combine(_root, rel);
        File.WriteAllText(path, text);
        File.WriteAllText(path + ".meta", $"fileFormatVersion: 2\nguid: {guid}\n");
    }

    /// <summary>The prefab as the runtime holds a prefab asset: fully wired, dormant under an inactive root.</summary>
    (ClonedCallProbe Missile, ClonedCallProbe Flame, ScriptableEventNoParam Channel) LoadTemplate()
    {
        var db = new AssetDatabase(_root);
        var loader = new AssetLoader(db, new ScriptTypeMap(db, new[] { typeof(GameObject).Assembly, typeof(ClonedCallProbe).Assembly }));
        var assets = new GameObject("__prefab_assets");
        assets.SetActive(false);
        var loaded = new SceneInstantiator(loader, new InstantiateOptions { Activate = false, Parent = assets.transform })
            .Instantiate(PrefabGraph.Build(db, db.LoadPath("Assets/Missile.prefab")));
        Assert.Empty(loaded.Warnings);

        var missile = Assert.Single(loaded.Roots).GetComponent<ClonedCallProbe>();
        var flame = missile.transform.GetChild(0).GetComponent<ClonedCallProbe>();
        var responses = (EventListenerNoParam.EventResponse[])typeof(EventListenerNoParam)
            .GetField("_eventResponses", BindingFlags.Instance | BindingFlags.NonPublic)!
            .GetValue(missile.GetComponent<EventListenerNoParam>());
        return (missile, flame, Assert.Single(responses).ScriptableEvent);
    }

    [Fact]
    public void LoadedPrefab_RoundEndWithMissilesOut_ReturnsEachMissile_NotTheTemplate()
    {
        using var loop = new GameLoop();
        var (template, _, roundEnd) = LoadTemplate();
        var first = Object.Instantiate(template);  // what the pool hands out
        var second = Object.Instantiate(template);
        Assert.Equal(2, roundEnd.ListenerCount);   // the two live missiles; the dormant template never listens

        roundEnd.Raise();

        Assert.Equal(0, template.returned);
        Assert.Equal(1, first.returned);
        Assert.Equal(1, second.returned);
    }

    [Fact]
    public void LoadedPrefab_EveryCallOfAClone_LandsInsideTheClone()
    {
        using var loop = new GameLoop();
        var (template, _, _) = LoadTemplate();
        var clone = Object.Instantiate(template);
        var cloneFlame = clone.transform.GetChild(0);

        clone.onRoundEnd.Invoke();

        // Void call on its own component.
        Assert.Equal(1, clone.returned);
        Assert.Equal(0, template.returned);
        // Bool call on a child GameObject: the clone's flame goes out, the template's stays lit.
        Assert.False(cloneFlame.gameObject.activeSelf);
        Assert.True(template.transform.GetChild(0).gameObject.activeSelf);
        // Object argument inside the tree: the clone is handed its own flame.
        Assert.Same(cloneFlame, clone.taken);
        Assert.Null(template.taken);

        Assert.Equal(3, clone.onRoundEnd.GetPersistentEventCount());
        Assert.Same(clone, clone.onRoundEnd.GetPersistentTarget(0));
        Assert.Same(cloneFlame.gameObject, clone.onRoundEnd.GetPersistentTarget(1));
        Assert.Equal("SetActive", clone.onRoundEnd.GetPersistentMethodName(1));
    }

    [Fact]
    public void LoadedPrefab_CallOnAnObjectAboveTheClonedPart_StaysShared()
    {
        using var loop = new GameLoop();
        var (template, templateFlame, _) = LoadTemplate();

        // Only the flame is cloned: the missile it calls is outside the cloned tree.
        var flame = Object.Instantiate(templateFlame);
        flame.onRoundEnd.Invoke();

        Assert.Same(template, flame.onRoundEnd.GetPersistentTarget(0));
        Assert.Equal(1, template.returned);
        Assert.Equal(0, flame.returned);
    }
}
