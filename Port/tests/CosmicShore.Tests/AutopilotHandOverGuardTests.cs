using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

namespace CosmicShore.Tests;

/// <summary>
/// Every control-port verb that hands the local pilot's hull to the AI must go through
/// <c>IdleAutopilot.HandOver</c>, the game's own hand-over (PilotControl.TrySetAIFlies): it pauses the pilot's
/// InputController before the AI starts. A bare <c>ToggleAIPilot(true)</c> leaves the input strategy (the pad's
/// when one is connected, else the keyboard's) rewriting the resting sticks and triggers every frame before the
/// hull reads them; on the Urchin, whose throttle is RT - LT and parks at rest, `do arcade autopilot` then
/// reported "autopilot on 1 local vessel(s)" while the hull sat at its spawn for the whole match
/// (Railrush, Hijack, 2026-12-23). The player project cannot be linked into the tests (Port/CLAUDE.md), so the
/// guard reads its source, as <see cref="NetworkWiringGuardTests"/> does.
/// </summary>
public class AutopilotHandOverGuardTests
{
    static string Source(string relative)
    {
        var f = Path.Combine(ContentYamlTests.ProjectRoot!, "Port", "src", relative);
        return Regex.Replace(File.ReadAllText(f), @"//[^\n]*|/\*.*?\*/", "", RegexOptions.Singleline);
    }

    [Fact]
    public void TheHandOver_PausesThePilotsInput_BeforeTheAIStarts()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        var idle = Source(Path.Combine("CosmicShore.Player", "IdleAutopilot.cs"));
        int body = idle.IndexOf("public static void HandOver(", System.StringComparison.Ordinal);
        Assert.True(body >= 0, "IdleAutopilot.HandOver is gone: every autopilot verb hands over through it");
        int pause = idle.IndexOf("SetPause(true)", body, System.StringComparison.Ordinal);
        int start = idle.IndexOf("ToggleAIPilot(true)", body, System.StringComparison.Ordinal);
        Assert.True(pause >= 0 && start >= 0 && pause < start,
            "IdleAutopilot.HandOver no longer pauses the pilot's InputController before ToggleAIPilot(true): " +
            "the input strategy overwrites the AI's throttle every frame and an Urchin never moves");
    }

    [Fact]
    public void TheHandOver_SurvivesTheGo_WhichUnpausesAHumansInput()
    {
        // Player.StartPlayer (the game's, at the go) calls ToggleInputPause(false) for a human. A hand-over made during
        // the countdown must re-assert its pause every frame, or the strategy takes the throttle back at the go.
        if (ContentYamlTests.ProjectRoot == null) return;
        var game = File.ReadAllText(Path.Combine(ContentYamlTests.ProjectRoot!, "Assets", "_Scripts", "Controller", "Player", "Player.cs"));
        Assert.Contains("ToggleInputPause(false)", game);
        var idle = Source(Path.Combine("CosmicShore.Player", "IdleAutopilot.cs"));
        int tick = idle.IndexOf("public static void Tick(", System.StringComparison.Ordinal);
        Assert.True(tick >= 0, "IdleAutopilot.Tick is gone");
        int hold = idle.IndexOf("HoldPauses();", tick, System.StringComparison.Ordinal);
        int firstReturn = idle.IndexOf("return;", tick, System.StringComparison.Ordinal);
        Assert.True(hold >= 0 && hold < firstReturn,
            "IdleAutopilot.Tick no longer re-asserts the hand-over's pause before its own early returns: a hand-over " +
            "made before the go is undone by Player.StartPlayer and the AI's throttle is overwritten every frame");
    }

    [Fact]
    public void NoPlayerVerb_StartsTheAIWithoutTheHandOver()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        var dir = Path.Combine(ContentYamlTests.ProjectRoot!, "Port", "src", "CosmicShore.Player");
        var offenders = Directory.GetFiles(dir, "*.cs", SearchOption.AllDirectories)
            .Where(f => !f.Contains($"{Path.DirectorySeparatorChar}obj{Path.DirectorySeparatorChar}") &&
                        !f.Contains($"{Path.DirectorySeparatorChar}bin{Path.DirectorySeparatorChar}"))
            .Where(f => Path.GetFileName(f) != "IdleAutopilot.cs")
            .Where(f => Source(Path.Combine("CosmicShore.Player", Path.GetRelativePath(dir, f))).Contains("ToggleAIPilot(true)"))
            .Select(Path.GetFileName)
            .ToList();
        Assert.True(offenders.Count == 0,
            $"{string.Join(", ", offenders)} start the AI with a bare ToggleAIPilot(true): hand over through " +
            "IdleAutopilot.HandOver, which pauses the pilot's input first");
    }
}
