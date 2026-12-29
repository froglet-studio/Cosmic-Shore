using System;
using System.IO;
using System.Linq;
using CosmicShore.Launcher;

namespace CosmicShore.Launcher.Tests;

/// <summary>The new window's pieces that need no screen: Reel's takes, what a point names, and the level picker's cards.</summary>
public class NewWindowTests
{
    [Fact]
    public void TakesAreReadFromTheLastJsonBlock()
    {
        const string reply = "I looked at the Urchin's speed.\n\n```json\n{\"a\": {\"title\": \"Gentle\", \"why\": \"a little slower\", " +
                             "\"set\": [[\"Urchin\", \"VesselStatus\", \"Speed\", 30], [\"Rail Runner\", \"Rail\", \"color\", [1, 0.5, 0]]]},\n" +
                             " \"b\": {\"title\": \"Bold\", \"why\": \"much slower\", \"set\": [[\"Urchin\", \"VesselStatus\", \"Speed\", \"18.5\"]]}}\n```\nPick one.";
        var takes = ReelTakes.Parse(reply);
        Assert.NotNull(takes);
        var (a, b) = takes!.Value;
        Assert.Equal("Gentle", a.Title);
        Assert.Equal(2, a.Sets.Count);
        Assert.Equal("30", a.Sets[0].Value);
        Assert.Equal("Rail Runner", a.Sets[1].Obj);
        Assert.Equal("1,0.5,0", a.Sets[1].Value);
        Assert.Equal("18.5", b.Sets[0].Value);
    }

    /// <summary>Opening Amoebius, or the Froglet Hub's Play button (<c>--page play</c>), gives the new window.</summary>
    [Fact]
    public void AmoebiusOpensOnTheNewWindow()
    {
        static LauncherApp.Args Args(string? page = null, string? shot = null, string? auto = null, int tour = -1, string? link = null) =>
            new(shot, 0, page, false, auto, null, tour, null, link);
        Assert.True(LauncherApp.OpensNewWindow(Args(), firstRun: false));
        Assert.True(LauncherApp.OpensNewWindow(Args("play"), firstRun: false));
        Assert.False(LauncherApp.OpensNewWindow(Args("options"), firstRun: false));
        Assert.False(LauncherApp.OpensNewWindow(Args(), firstRun: true));
        Assert.False(LauncherApp.OpensNewWindow(Args(shot: "a.png"), firstRun: false));
        Assert.False(LauncherApp.OpensNewWindow(Args(auto: "update"), firstRun: false));
        // a link gets here when its game has to be built first (Program.StartDirect plays the others with no window)
        Assert.True(LauncherApp.OpensNewWindow(Args(auto: "link", link: "amoebius://play/Joust"), firstRun: false));
        Assert.True(LauncherApp.OpensNewWindow(Args(auto: "link", link: "amoebius://start"), firstRun: false));
        Assert.False(LauncherApp.OpensNewWindow(Args(auto: "link", link: "amoebius://start"), firstRun: true));
        Assert.False(LauncherApp.OpensNewWindow(Args(auto: "link", link: "amoebius://play/Joust?i=9"), firstRun: false));   // refused: PLAY says why
        Assert.False(LauncherApp.OpensNewWindow(Args(auto: "link", link: "amoebius://warm?port=5000&owner=1"), firstRun: false));
        Assert.False(LauncherApp.OpensNewWindow(Args(tour: 0), firstRun: false));
    }

    /// <summary>The bar a host app shows while the engine updates: whole JSON at every moment, over the whole job, never back.</summary>
    [Fact]
    public void AWarmStartSaysHowFarItIs()
    {
        var file = Path.Combine(Path.GetTempPath(), $"warm-{Guid.NewGuid():N}.json");
        try
        {
            var report = new WarmProgress(file);
            (string stage, double at) Read()
            {
                using var d = System.Text.Json.JsonDocument.Parse(File.ReadAllText(file));
                return (d.RootElement.GetProperty("stage").GetString()!, d.RootElement.GetProperty("progress").GetDouble());
            }
            report.Part(0.02f, 0.25f);
            report.Say("Syncing", 0.5f);
            Assert.Equal(("Syncing", 0.135), Read());
            report.Say("Checking out", 0f);          // a step that starts over does not take the bar back
            Assert.Equal(("Checking out", 0.135), Read());
            report.Part(0.3f, 1f);
            report.Say("Compiling", -1);              // not known: the part's own start
            Assert.Equal(("Compiling", 0.3), Read());
        }
        finally { File.Delete(file); }
    }

    [Fact]
    public void AReplyWithoutTakesIsNone()
    {
        Assert.Null(ReelTakes.Parse("I could not find the value, sorry."));
        Assert.Null(ReelTakes.Parse("```json\n{\"a\": {\"title\": \"x\"}}\n```"));
        Assert.Null(ReelTakes.Parse("```json\n{ not json\n```"));
    }

    [Fact]
    public void AGetReplyGivesItsValueAndNamesWithSpacesAreQuoted()
    {
        Assert.Equal("34.5", ReelTakes.ValueOf("Root/Urchin VesselStatus.Speed = 34.5\n"));
        Assert.Null(ReelTakes.ValueOf("no VesselStatus on an object named 'x'"));
        Assert.Equal("\"Rail Runner\"", ReelTakes.Word("Rail Runner"));
        Assert.Equal("Urchin", ReelTakes.Word("Urchin"));
    }

    [Fact]
    public void APointNamesTheUiFirstThenTheObject()
    {
        var ui = LauncherApp.DescribePoint(
            "[dump-ui-at] (10,10) on 1280x720\n  Canvas/HUD/Start  [Image] \"START\" color=(1,1,1,1) alpha=1.00 rect=(0,0)-(9,9)\n",
            "hit Urchin/Body  distance=4.0  [MeshCollider]");
        Assert.Equal("Start (UI)", ui.what);
        Assert.StartsWith("UI element: Canvas/HUD/Start", ui.detail);

        var obj = LauncherApp.DescribePoint("[dump-ui-at] (10,10) on 1280x720", "near Track/Rail 3  distance=12.0  (no collider ...)  [MeshRenderer]\nin Track  [Transform]");
        Assert.Equal("Rail 3", obj.what);
        Assert.Contains("in Track", obj.detail);

        Assert.Equal("Nothing here", LauncherApp.DescribePoint("", "nothing").what);

        // a full-screen layer or an invisible graphic is not what the person points at
        var through = LauncherApp.DescribePoint(
            "[dump-ui-at] (10,10) on 1280x720\n  Canvas/Viewport  [Image]  color=(0,0,0,0) alpha=1.00 rect=(0,0)-(1280,720)\n" +
            "  Canvas/Fader  [Image]  color=(0,0,0,0) alpha=0.00 rect=(100,100)-(200,200)\n",
            "hit Urchin/Body  distance=4.0  [MeshCollider]");
        Assert.Equal("Body", through.what);
    }

    [Fact]
    public void LevelsAreTheListedCardsWithTheirModeNames()
    {
        string repo = Path.Combine(Path.GetTempPath(), "amoebius-cards-" + Guid.NewGuid().ToString("N"));
        try
        {
            string games = Path.Combine(repo, "Assets", "_SO_Assets", "Games");
            Directory.CreateDirectory(Path.Combine(games, "GameLists"));
            Directory.CreateDirectory(Path.Combine(repo, "Assets", "_Scripts", "Data", "Enums"));
            File.WriteAllText(Path.Combine(repo, "Assets", "_Scripts", "Data", "Enums", "GameModes.cs"),
                "public enum GameModes\n{\n    Random = 0,\n    Skein = 41,\n    Regatta = 50,\n    Unlisted = 60,\n}\n");
            void Card(string key, int mode, string guid, int lo, int hi)
            {
                File.WriteAllText(Path.Combine(games, $"ArcadeGame{key}.asset"),
                    $"MonoBehaviour:\n  m_Name: ArcadeGame{key}\n  Mode: {mode}\n  DisplayName: The {key}\n  MinIntensity: {lo}\n  MaxIntensity: {hi}\n");
                File.WriteAllText(Path.Combine(games, $"ArcadeGame{key}.asset.meta"), $"fileFormatVersion: 2\nguid: {guid}\n");
            }
            Card("Skein", 41, "aaa1", 1, 4);
            Card("Regatta", 50, "bbb2", 2, 2);
            Card("Unlisted", 60, "ccc3", 1, 4);
            File.WriteAllText(Path.Combine(games, "GameLists", "ArcadeGames.asset"), "list:\n  - {fileID: 1, guid: aaa1, type: 2}\n");
            File.WriteAllText(Path.Combine(games, "GameLists", "ArenaGames.asset"), "list:\n  - {fileID: 1, guid: bbb2, type: 2}\n");

            var cards = ArcadeCards.Load(repo);
            Assert.Equal(new[] { "Skein", "Regatta" }, cards.Select(c => c.Mode).ToArray());
            Assert.Equal("The Skein", cards[0].Label);
            Assert.False(cards[0].Arena);
            Assert.True(cards[1].Arena);
            Assert.Equal((2, 2), (cards[1].Lo, cards[1].Hi));
        }
        finally { try { Directory.Delete(repo, true); } catch (IOException) { } }
    }

    [Fact]
    public void ARealCheckoutOffersItsCards()
    {
        // The repository this test runs in: every listed card has a mode name the player's --arcade takes.
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null && !Directory.Exists(Path.Combine(dir.FullName, "Assets", "_SO_Assets", "Games"))) dir = dir.Parent;
        if (dir == null) return;   // a test run outside a checkout
        var cards = ArcadeCards.Load(dir.FullName);
        Assert.True(cards.Count > 20, $"only {cards.Count} cards");
        Assert.Contains(cards, c => c.Mode == "Skein");
        Assert.All(cards, c => Assert.InRange(c.Lo, 1, 4));
    }
}
