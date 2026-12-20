using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The arcade and arena cards the new window's level picker offers, read from the workspace the way
    /// Port/tools/amoebius_scenes.py reads them: each ArcadeGame*.asset in the Arcade or Arena list, its mode's name from
    /// GameModes.cs (the name <c>--arcade</c> and the control port's <c>play</c> take), and its intensity range.
    /// </summary>
    public static class ArcadeCards
    {
        public sealed record Card(string Label, string Mode, int Lo, int Hi, bool Arena);

        public static IReadOnlyList<Card> Load(string repo)
        {
            var list = new List<Card>();
            try
            {
                string games = Path.Combine(repo, "Assets", "_SO_Assets", "Games");
                string enumFile = Path.Combine(repo, "Assets", "_Scripts", "Data", "Enums", "GameModes.cs");
                if (!Directory.Exists(games) || !File.Exists(enumFile)) return list;
                var modes = new Dictionary<int, string>();
                foreach (Match m in Regex.Matches(File.ReadAllText(enumFile), @"^\s+(\w+)\s*=\s*(\d+)", RegexOptions.Multiline))
                    modes[int.Parse(m.Groups[2].Value)] = m.Groups[1].Value;
                HashSet<string> Guids(string name)
                {
                    var p = Path.Combine(games, "GameLists", name + ".asset");
                    return File.Exists(p) ? Regex.Matches(File.ReadAllText(p), @"guid: (\w+)").Select(m => m.Groups[1].Value).ToHashSet() : new();
                }
                var arcade = Guids("ArcadeGames");
                var arena = Guids("ArenaGames");
                foreach (var path in Directory.GetFiles(games, "ArcadeGame*.asset").OrderBy(p => p, StringComparer.Ordinal))
                {
                    var meta = path + ".meta";
                    if (!File.Exists(meta)) continue;
                    var guid = Regex.Match(File.ReadAllText(meta), @"^guid: (\w+)", RegexOptions.Multiline).Groups[1].Value;
                    bool inArena = arena.Contains(guid);
                    if (!arcade.Contains(guid) && !inArena) continue;
                    string text = File.ReadAllText(path);
                    var mode = Regex.Match(text, @"^\s+Mode: (\d+)", RegexOptions.Multiline);
                    if (!mode.Success || !modes.TryGetValue(int.Parse(mode.Groups[1].Value), out var name)) continue;
                    string Field(string key) => Regex.Match(text, $@"^  {key}: (.*)$", RegexOptions.Multiline).Groups[1].Value.Trim().Trim('\'', '"');
                    int lo = int.TryParse(Field("MinIntensity"), out var l) ? Math.Max(1, l) : 1;
                    int hi = int.TryParse(Field("MaxIntensity"), out var h) ? Math.Max(lo, h) : lo;
                    string label = Field("DisplayName");
                    list.Add(new Card(label.Length > 0 ? label : name, name, lo, Math.Min(hi, 4), inArena && !arcade.Contains(guid)));
                }
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
            return list.OrderBy(c => c.Arena).ThenBy(c => c.Label, StringComparer.OrdinalIgnoreCase).ToList();
        }
    }
}
