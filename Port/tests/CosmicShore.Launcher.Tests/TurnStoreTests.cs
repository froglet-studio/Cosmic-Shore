using System;
using System.Diagnostics;
using System.IO;
using CosmicShore.Launcher;

namespace CosmicShore.Launcher.Tests;

/// <summary>The new window's turns: snapshots never touch the person's index, and undo/redo rewrite exactly the turn's files.</summary>
public class TurnStoreTests : IDisposable
{
    readonly string _dir = Path.Combine(Path.GetTempPath(), "amoebius-turns-" + Guid.NewGuid().ToString("N"));

    public TurnStoreTests()
    {
        Directory.CreateDirectory(_dir);
        Git("init", "-q");
        Git("config", "user.email", "test@example.invalid");
        Git("config", "user.name", "test");
        File.WriteAllText(Path.Combine(_dir, "speed.txt"), "34\n");
        File.WriteAllText(Path.Combine(_dir, ".gitignore"), "ignored.log\n");
        Git("add", "-A");
        Git("commit", "-q", "-m", "start");
    }

    public void Dispose() { try { Directory.Delete(_dir, true); } catch (IOException) { } }

    string Git(params string[] args)
    {
        var psi = new ProcessStartInfo("git") { WorkingDirectory = _dir, RedirectStandardOutput = true, RedirectStandardError = true };
        foreach (var a in args) psi.ArgumentList.Add(a);
        using var p = Process.Start(psi)!;
        string o = p.StandardOutput.ReadToEnd();
        p.WaitForExit();
        return o;
    }

    string Read(string f) => File.ReadAllText(Path.Combine(_dir, f));

    [Fact]
    public void UndoAndRedoRewriteOnlyTheTurnsFiles()
    {
        var store = new TurnStore("git", _dir);
        string b1 = store.Snapshot()!;
        File.WriteAllText(Path.Combine(_dir, "speed.txt"), "48\n");
        File.WriteAllText(Path.Combine(_dir, "new.txt"), "a new file\n");
        File.WriteAllText(Path.Combine(_dir, "ignored.log"), "kept\n");
        string a1 = store.Snapshot()!;
        Assert.NotNull(store.Add("faster", "make it faster", b1, a1));

        string b2 = store.Snapshot()!;
        File.WriteAllText(Path.Combine(_dir, "speed.txt"), "60\n");
        string a2 = store.Snapshot()!;
        Assert.NotNull(store.Add("faster still", "more", b2, a2));
        Assert.Equal(2, store.Head);

        Assert.True(store.GoTo(1));
        Assert.Equal("48\n", Read("speed.txt"));
        Assert.True(store.GoTo(0));
        Assert.Equal("34\n", Read("speed.txt"));
        Assert.False(File.Exists(Path.Combine(_dir, "new.txt")));
        Assert.Equal("kept\n", Read("ignored.log"));        // ignored files are never touched
        Assert.True(store.GoTo(2));
        Assert.Equal("60\n", Read("speed.txt"));
        Assert.Equal("a new file\n", Read("new.txt"));

        // The person's own index was never changed: git status still sees the edits as unstaged.
        Assert.Contains(" M speed.txt", Git("status", "--porcelain"));
    }

    [Fact]
    public void ARequestThatChangedNothingIsNotATurn()
    {
        var store = new TurnStore("git", _dir);
        string b = store.Snapshot()!;
        string a = store.Snapshot()!;
        Assert.Null(store.Add("nothing", "look around", b, a));
        Assert.Empty(store.Turns);
    }

    [Fact]
    public void ANewTurnAfterAnUndoDropsTheUndoneOnes()
    {
        var store = new TurnStore("git", _dir);
        string b1 = store.Snapshot()!;
        File.WriteAllText(Path.Combine(_dir, "speed.txt"), "40\n");
        store.Add("one", "one", b1, store.Snapshot()!);
        Assert.True(store.GoTo(0));
        string b2 = store.Snapshot()!;
        File.WriteAllText(Path.Combine(_dir, "speed.txt"), "20\n");
        store.Add("two", "two", b2, store.Snapshot()!);
        Assert.Single(store.Turns);
        Assert.Equal("two", store.Turns[0].Title);
    }
}
