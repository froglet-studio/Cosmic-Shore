using System;
using System.IO;
using CosmicShore.Content;
using CosmicShore.Content.Scenes;
using CosmicShore.Engine;
using CosmicShore.Engine.Events;
using Object = CosmicShore.Engine.Object;
using static CosmicShore.Tests.ClonePersistentCallTests;

namespace CosmicShore.Tests;

// ─────────────────────────────────────────────────────────────────────────────
// SetPersistentListenerState switches one inspector-authored call on or off. The
// game copies a button and silences the copy's authored calls before giving it its
// own listener (FriendProfilePopup.CopyInviteRow, ToyCrossingOffer.Rewire):
//
//     button.onClick.RemoveAllListeners();
//     for (int i = 0; i < button.onClick.GetPersistentEventCount(); i++)
//         button.onClick.SetPersistentListenerState(i, UnityEventCallState.Off);
//
// The port's SetPersistentListenerState did nothing, so a copied button still ran
// the original's inspector action as well as its new one.
//
// In the original the state is part of each call's serialized data (m_CallState):
// Instantiate copies it, and a clone's change stays on the clone. The loader also
// keeps every authored call in its list, Off ones and ones that name nothing, so an
// index means the same call in both engines.
// ─────────────────────────────────────────────────────────────────────────────
public class PersistentCallStateTests : IDisposable
{
    static GameObject DormantTemplate(string name)
    {
        var assets = new GameObject("__prefab_assets");
        assets.SetActive(false);
        var template = new GameObject(name);
        template.transform.SetParent(assets.transform, false);
        return template;
    }

    [Fact]
    public void Off_SilencesOneCall_AndEitherOtherState_FiresItAgain()
    {
        using var loop = new GameLoop();
        var first = new GameObject("First").AddComponent<ClonedCallProbe>();
        var second = new GameObject("Second").AddComponent<ClonedCallProbe>();
        int runtime = 0;
        var evt = new UnityEvent();
        evt.AddPersistentListener(new UnityAction(first.ReturnToFactory));
        evt.AddPersistentListener(new UnityAction(second.ReturnToFactory));
        evt.AddListener(() => runtime++);
        Assert.Equal(UnityEventCallState.RuntimeOnly, evt.GetPersistentListenerState(0));

        evt.SetPersistentListenerState(0, UnityEventCallState.Off);
        evt.Invoke();
        Assert.Equal(UnityEventCallState.Off, evt.GetPersistentListenerState(0));
        Assert.Equal(0, first.returned);
        Assert.Equal(1, second.returned);
        Assert.Equal(1, runtime);
        Assert.Equal(2, evt.GetPersistentEventCount()); // an Off call is still counted and named
        Assert.Same(first, evt.GetPersistentTarget(0));

        evt.SetPersistentListenerState(0, UnityEventCallState.RuntimeOnly);
        evt.Invoke();
        evt.SetPersistentListenerState(0, UnityEventCallState.EditorAndRuntime); // a player is always at runtime
        evt.Invoke();
        Assert.Equal(2, first.returned);
        Assert.Equal(3, second.returned);
    }

    [Fact]
    public void CopiedButton_SilencedAsTheGameDoes_RunsOnlyItsNewListener()
    {
        using var loop = new GameLoop();
        var invite = DormantTemplate("Invite").AddComponent<ClonedCallProbe>();
        var scenePanel = new GameObject("Panel").AddComponent<ClonedCallProbe>();
        invite.onRoundEnd.AddPersistentListener(new UnityAction(invite.ReturnToFactory));     // inside the copied tree
        invite.onRoundEnd.AddPersistentListener(new UnityAction(scenePanel.ReturnToFactory)); // outside it: the call is shared

        var copy = Object.Instantiate(invite);
        int copyClicks = 0;
        copy.onRoundEnd.RemoveAllListeners();
        for (int i = 0; i < copy.onRoundEnd.GetPersistentEventCount(); i++)
            copy.onRoundEnd.SetPersistentListenerState(i, UnityEventCallState.Off);
        copy.onRoundEnd.AddListener(() => copyClicks++);

        copy.onRoundEnd.Invoke();
        Assert.Equal(1, copyClicks);
        Assert.Equal(0, copy.returned);
        Assert.Equal(0, scenePanel.returned);

        invite.onRoundEnd.Invoke(); // the original button still does what it was authored to do
        Assert.Equal(1, invite.returned);
        Assert.Equal(1, scenePanel.returned);
        Assert.Equal(1, copyClicks);
    }

    [Fact]
    public void Clone_StartsWithItsSourcesStates_ThenEachKeepsItsOwn()
    {
        using var loop = new GameLoop();
        var template = DormantTemplate("Missile").AddComponent<ClonedCallProbe>();
        var sceneObject = new GameObject("Spawner").AddComponent<ClonedCallProbe>();
        template.onRoundEnd.AddPersistentListener(new UnityAction(template.ReturnToFactory));    // re-aimed at each clone
        template.onRoundEnd.AddPersistentListener(new UnityAction(sceneObject.ReturnToFactory)); // shared by every clone
        template.onRoundEnd.SetPersistentListenerState(1, UnityEventCallState.Off);

        var clone = Object.Instantiate(template);
        Assert.Equal(UnityEventCallState.RuntimeOnly, clone.onRoundEnd.GetPersistentListenerState(0));
        Assert.Equal(UnityEventCallState.Off, clone.onRoundEnd.GetPersistentListenerState(1));

        clone.onRoundEnd.SetPersistentListenerState(0, UnityEventCallState.Off);
        clone.onRoundEnd.SetPersistentListenerState(1, UnityEventCallState.RuntimeOnly); // the shared call: on for the clone only
        Assert.Equal(UnityEventCallState.RuntimeOnly, template.onRoundEnd.GetPersistentListenerState(0));
        Assert.Equal(UnityEventCallState.Off, template.onRoundEnd.GetPersistentListenerState(1));

        clone.onRoundEnd.Invoke();
        Assert.Equal(0, clone.returned);
        Assert.Equal(1, sceneObject.returned);

        template.onRoundEnd.Invoke();
        Assert.Equal(1, template.returned);
        Assert.Equal(1, sceneObject.returned);
    }

    [Fact]
    public void AnIndexOutsideThePersistentCalls_Throws_AsTheOriginalsListDoes()
    {
        using var loop = new GameLoop();
        var probe = new GameObject("Probe").AddComponent<ClonedCallProbe>();
        var evt = new UnityEvent();
        evt.AddPersistentListener(new UnityAction(probe.ReturnToFactory));

        Assert.Throws<ArgumentOutOfRangeException>(() => evt.SetPersistentListenerState(1, UnityEventCallState.Off));
        Assert.Throws<ArgumentOutOfRangeException>(() => evt.SetPersistentListenerState(-1, UnityEventCallState.Off));
        Assert.Throws<ArgumentOutOfRangeException>(() => evt.GetPersistentListenerState(1));
    }

    // ══════════════════════════════════════════════════════════════════════
    // The loader: one button whose onClick holds every kind of authored call.
    //   [0] ReturnToFactory, switched Off in the inspector
    //   [1] no target and no function (a "None" row)
    //   [2] a method the probe does not have
    //   [3] Take(own transform), on
    // ══════════════════════════════════════════════════════════════════════

    const string ButtonPrefabGuid = "c10e0000000000000000000000000011";
    const long Button = 100, ButtonTransform = 101, ButtonProbe = 102;

    static readonly string ButtonPrefab =
        "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" +
        GameObjectDoc(Button, "Button", ButtonTransform, ButtonProbe) +
        TransformDoc(ButtonTransform, Button, father: 0) +
        ScriptDoc(ButtonProbe, Button, ProbeGuid,
            "  onRoundEnd:\n    m_PersistentCalls:\n      m_Calls:\n" +
            Call("      ", ButtonProbe, "ReturnToFactory", mode: 1, callState: 0) +
            Call("      ", 0, "", mode: 1) +
            Call("      ", ButtonProbe, "NoSuchMethod", mode: 1) +
            Call("      ", ButtonProbe, "Take", mode: 2, objectArgument: ButtonTransform));

    readonly string _root;

    public PersistentCallStateTests()
    {
        _root = Path.Combine(Path.GetTempPath(), "cs-call-state-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(Path.Combine(_root, "Assets"));
        Directory.CreateDirectory(Path.Combine(_root, "ProjectSettings"));
        Write("Assets/ClonedCallProbe.cs", "namespace CosmicShore.Tests { }\n", ProbeGuid);
        Write("Assets/Button.prefab", ButtonPrefab, ButtonPrefabGuid);
    }

    public void Dispose() { try { Directory.Delete(_root, recursive: true); } catch (IOException) { } }

    void Write(string rel, string text, string guid)
    {
        string path = Path.Combine(_root, rel);
        File.WriteAllText(path, text);
        File.WriteAllText(path + ".meta", $"fileFormatVersion: 2\nguid: {guid}\n");
    }

    [Fact]
    public void LoadedEvent_KeepsEveryAuthoredCall_InItsPlace_WithItsAuthoredState()
    {
        using var loop = new GameLoop();
        var db = new AssetDatabase(_root);
        var loader = new AssetLoader(db, new ScriptTypeMap(db, new[] { typeof(GameObject).Assembly, typeof(ClonedCallProbe).Assembly }));
        var loaded = new SceneInstantiator(loader, new InstantiateOptions())
            .Instantiate(PrefabGraph.Build(db, db.LoadPath("Assets/Button.prefab")));
        var button = Assert.Single(loaded.Roots).GetComponent<ClonedCallProbe>();
        var onClick = button.onRoundEnd;
        Assert.Contains(loaded.Warnings, w => w.Contains("NoSuchMethod"));

        Assert.Equal(4, onClick.GetPersistentEventCount());
        Assert.Equal(UnityEventCallState.Off, onClick.GetPersistentListenerState(0));
        Assert.Equal(UnityEventCallState.RuntimeOnly, onClick.GetPersistentListenerState(3));
        Assert.Null(onClick.GetPersistentTarget(1));
        Assert.Same(button, onClick.GetPersistentTarget(2));
        Assert.Equal("NoSuchMethod", onClick.GetPersistentMethodName(2));
        Assert.Equal("Take", onClick.GetPersistentMethodName(3));

        onClick.Invoke(); // only [3] fires: [0] is off, [1] and [2] name nothing that can run
        Assert.Equal(0, button.returned);
        Assert.Same(button.transform, button.taken);

        onClick.SetPersistentListenerState(0, UnityEventCallState.RuntimeOnly); // an authored-Off call can be switched on
        onClick.Invoke();
        Assert.Equal(1, button.returned);
    }
}
