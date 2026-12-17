using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text.RegularExpressions;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// <c>amoebius://play/MODE?i=2&amp;p=1&amp;seed=7&amp;scene=ID[&amp;at=X,Y&amp;size=WxH]</c> (or <c>amoebius://start</c>, the whole game): an Amoebius test scene opened from a link (the
    /// Froglet Atlas's Tests view, a PR comment, a QA item). The launcher starts the game from its workspace as PLAY
    /// does, with the arcade mode opened at that intensity and seat count, so a person can fly it for a feel check and
    /// sign it off on the atlas (Tools/Build/amoebius_scenes.py lists the scenes and makes the links).
    /// <para><b>Safety.</b> A link is a request from a web page, so it only ever becomes these fixed player flags with
    /// validated values: a mode name (letters and digits), small integers, a scene id (letters, digits, <c>/._-</c>).
    /// Anything else is refused; a link never passes free text to the player or a shell.</para>
    /// </summary>
    public static class TestSceneLink
    {
        public const string Scheme = "amoebius";

        /// <summary>Where the scene's window opens, in desktop pixels: <c>at=X,Y&amp;size=WxH</c> on the link. The Froglet
        /// Hub sets them so the scene plays in place, over the Froglet Atlas circle it was opened from, with no frame.</summary>
        public sealed record Placement(int X, int Y, int Width, int Height);

        public sealed record Scene(string Mode, int Intensity, int Players, int? Seed, string Id, Placement? At = null)
        {
            /// <summary>The extra player arguments for one PLAY (<see cref="LauncherJobs.Play(IReadOnlyList{string})"/>).</summary>
            public IReadOnlyList<string> PlayerArgs()
            {
                // amoebius://start is the whole game, as START opens it: no arcade card
                var a = Mode.Length > 0 ? new List<string> { "--arcade", Mode } : new List<string>();
                if (Intensity > 0) { a.Add("--arcade-intensity"); a.Add(Intensity.ToString(CultureInfo.InvariantCulture)); }
                if (Players > 0) { a.Add("--arcade-players"); a.Add(Players.ToString(CultureInfo.InvariantCulture)); }
                if (Seed is int s) { a.Add("--seed"); a.Add(s.ToString(CultureInfo.InvariantCulture)); }
                if (At is { } p)
                {
                    a.Add("--position"); a.Add(string.Create(CultureInfo.InvariantCulture, $"{p.X},{p.Y}"));
                    a.Add("--size"); a.Add(string.Create(CultureInfo.InvariantCulture, $"{p.Width}x{p.Height}"));
                    a.Add("--borderless");
                }
                return a;
            }

            public string Label => Mode.Length == 0 ? "the whole game" : $"{Id} ({Mode}{(Intensity > 0 ? $" I{Intensity}" : "")}{(Players > 0 ? $", {Players} seats" : "")})";
        }

        static readonly Regex ModeRx = new("^[A-Za-z][A-Za-z0-9]{1,40}$", RegexOptions.CultureInvariant);
        static readonly Regex IdRx = new("^[A-Za-z0-9][A-Za-z0-9/._-]{0,80}$", RegexOptions.CultureInvariant);

        /// <summary>True when a command-line argument is one of our links (the OS passes the clicked URL as one argument).</summary>
        public static bool IsLink(string? arg) =>
            arg != null && arg.StartsWith(Scheme + "://", StringComparison.OrdinalIgnoreCase);

        /// <summary>Parse a link; null with <paramref name="error"/> set when it is not a valid test-scene link.</summary>
        public static Scene? Parse(string link, out string error)
        {
            error = "";
            if (!IsLink(link) || link.Length > 400) { error = "not an amoebius:// link"; return null; }
            string rest = link[(Scheme.Length + 3)..];
            string query = "";
            int q = rest.IndexOf('?');
            if (q >= 0) { query = rest[(q + 1)..]; rest = rest[..q]; }
            var parts = rest.Trim('/').Split('/', StringSplitOptions.RemoveEmptyEntries);
            // amoebius://start[?at=X,Y&size=WxH]: the whole game with no card opened (the Froglet Hub's Play on a game)
            bool whole = parts.Length == 1 && parts[0].Equals("start", StringComparison.OrdinalIgnoreCase);
            if (!whole && (parts.Length != 2 || !parts[0].Equals("play", StringComparison.OrdinalIgnoreCase))) { error = "expected amoebius://play/MODE or amoebius://start"; return null; }
            string mode = whole ? "" : Uri.UnescapeDataString(parts[1]);
            if (!whole && !ModeRx.IsMatch(mode)) { error = $"bad mode '{mode}'"; return null; }
            int intensity = 0, players = 0; int? seed = null; string id = whole ? "game" : mode;
            (int x, int y)? at = null; (int w, int h)? size = null;
            foreach (var pair in query.Split('&', StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = pair.IndexOf('=');
                string k = eq < 0 ? pair : pair[..eq], v = eq < 0 ? "" : Uri.UnescapeDataString(pair[(eq + 1)..]);
                if (whole && k is "i" or "p" or "seed" or "scene") continue; // a card's keys mean nothing without a card
                switch (k)
                {
                    case "i":
                        if (!int.TryParse(v, NumberStyles.None, CultureInfo.InvariantCulture, out intensity) || intensity < 1 || intensity > 4) { error = $"bad intensity '{v}'"; return null; }
                        break;
                    case "p":
                        if (!int.TryParse(v, NumberStyles.None, CultureInfo.InvariantCulture, out players) || players < 1 || players > 12) { error = $"bad seat count '{v}'"; return null; }
                        break;
                    case "seed":
                        if (!int.TryParse(v, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out int s)) { error = $"bad seed '{v}'"; return null; }
                        seed = s;
                        break;
                    case "scene":
                        if (!IdRx.IsMatch(v) || v.Contains("..")) { error = $"bad scene id '{v}'"; return null; }
                        id = v;
                        break;
                    case "at":
                        if (!TryPair(v, ',', -32000, 32000, out var xy)) { error = $"bad position '{v}'"; return null; }
                        at = xy;
                        break;
                    case "size":
                        if (!TryPair(v, 'x', 160, 16000, out var wh)) { error = $"bad size '{v}'"; return null; }
                        size = wh;
                        break;
                    default: break; // unknown keys are ignored, so newer links still open older launchers
                }
            }
            var place = at is { } a && size is { } b ? new Placement(a.x, a.y, b.w, b.h) : null;
            return new Scene(mode, intensity, players, seed, id, place);
        }

        /// <summary>Two integers in [min, max] joined by one separator ("120,-40", "1280x720").</summary>
        static bool TryPair(string v, char sep, int min, int max, out (int, int) pair)
        {
            pair = default;
            var parts = v.Split(sep);
            if (parts.Length != 2) return false;
            if (!int.TryParse(parts[0], NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out int a) || a < min || a > max) return false;
            if (!int.TryParse(parts[1], NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out int b) || b < min || b > max) return false;
            pair = (a, b);
            return true;
        }

        /// <summary>
        /// Make clicking an amoebius:// link open this launcher (per user, no admin rights): the registry's
        /// HKCU\Software\Classes\amoebius on Windows, an xdg desktop entry on Linux. Quiet and idempotent; called at
        /// start-up of an installed launcher. macOS needs the URL type in the app bundle's Info.plist (not done yet).
        /// </summary>
        public static string Register(string exePath)
        {
            try
            {
                if (string.IsNullOrEmpty(exePath) || !File.Exists(exePath)) return "launcher path unknown";
                if (OperatingSystem.IsWindows())
                {
                    string key = @"HKCU\Software\Classes\" + Scheme;
                    Reg("add", key, "/ve", "/d", "URL:Amoebius test scene", "/f");
                    Reg("add", key, "/v", "URL Protocol", "/d", "", "/f");
                    Reg("add", key + @"\shell\open\command", "/ve", "/d", $"\"{exePath}\" \"%1\"", "/f");
                    return "registered";
                }
                if (OperatingSystem.IsLinux())
                {
                    string dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".local", "share", "applications");
                    Directory.CreateDirectory(dir);
                    File.WriteAllText(Path.Combine(dir, "amoebius-link.desktop"),
                        "[Desktop Entry]\nType=Application\nName=Amoebius\nNoDisplay=true\n" +
                        $"Exec=\"{exePath}\" %u\nMimeType=x-scheme-handler/{Scheme};\n");
                    Run("xdg-mime", "default", "amoebius-link.desktop", $"x-scheme-handler/{Scheme}");
                    return "registered";
                }
                return "not supported on this OS";
            }
            catch (Exception e) { return "could not register: " + e.Message; }
        }

        static void Reg(params string[] args) => Run("reg", args);

        static void Run(string file, params string[] args)
        {
            var psi = new ProcessStartInfo(file) { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true };
            foreach (var a in args) psi.ArgumentList.Add(a);
            using var p = Process.Start(psi);
            p?.WaitForExit(5000);
        }
    }
}
