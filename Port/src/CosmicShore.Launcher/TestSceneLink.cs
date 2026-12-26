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
    /// <para><b>The warm engine.</b> <c>amoebius://warm?port=N&amp;owner=HWND[&amp;size=WxH]</c> starts the game hidden,
    /// owned by a host app's window, with a control port the host then plays levels through (the Froglet Hub keeps
    /// one running while a person is in Cosmic Shore; the player's <c>HostWindow</c>). A control port runs commands,
    /// so this link is honoured only when the launcher was started with a control key in its environment
    /// (<see cref="KeyVariable"/>, which the player then demands on every request). A web page can open a link but
    /// cannot set a variable, so a warm link from a page is refused, and it never opens the launcher's window.</para>
    /// <para><b>Joining a teammate.</b> <c>amoebius://join/SESSION[?watch=1&amp;commit=SHA&amp;at=X,Y&amp;size=WxH]</c> starts
    /// the game ONLINE and, once its menu is up, presses the game's own Join on the pilot whose party session that is
    /// (the player's <c>HubJoin</c>). The link names a session and nothing else: the game joins it only when it sees
    /// that pilot in its own online list, through the same checks as the Join button, so a link cannot take a player
    /// anywhere the game's own menu could not. <c>watch=1</c> joins as a spectator; <c>commit</c> is the commit the
    /// host's game was built from, and a build from another commit is not started without the launcher (which then
    /// gets the branch and builds it).</para>
    /// </summary>
    public static class TestSceneLink
    {
        public const string Scheme = "amoebius";

        /// <summary>Where the scene's window opens, in desktop pixels: <c>at=X,Y&amp;size=WxH</c> on the link. The Froglet
        /// Hub sets them so the scene plays in place, over the Froglet Atlas circle it was opened from, with no frame.</summary>
        public sealed record Placement(int X, int Y, int Width, int Height);

        /// <summary>The warm engine a host app asked for: its control port, the host window's handle, its first size, and
        /// whether it plays online (<c>online=1</c>: signed in to UGS as START ONLINE is, so the host app can pull a friend
        /// into a level through the game's own party; the Froglet Hub's Play together), and <c>update=1</c>: get the
        /// newest commit of the branch and build it before starting, even when the build is fresh (the Froglet Atlas's
        /// "Update to latest"; an older launcher ignores it and starts what it has). <c>ai=1</c> is a second engine beside
        /// the first, an AI seat for a party match (the player's <c>--ai-pilot</c>, AiSeat.cs): always online, in its own
        /// profile (<see cref="AiProfile"/>, its own UGS player), never updated or rebuilt by itself.</summary>
        public sealed record WarmEngine(int Port, long Owner, int Width, int Height, bool Online = false, bool Update = false, bool Ai = false);

        /// <summary>The profile an AI seat plays in: its own save slot, so its own UGS player, the same one every time.</summary>
        public const string AiProfile = "hub-ai";

        /// <summary>The variable a host app puts its control key in (the player's ControlServer reads the same one).</summary>
        public const string KeyVariable = "AMOEBIUS_CONTROL_KEY";

        static readonly Regex KeyRx = new("^[A-Za-z0-9]{32,128}$", RegexOptions.CultureInvariant);

        /// <summary>True for a warm link, whether or not it is a valid one: it must never open the launcher's window.</summary>
        public static bool IsWarm(string? arg) =>
            arg != null && arg.StartsWith(Scheme + "://warm", StringComparison.OrdinalIgnoreCase);

        /// <summary>A teammate's party to join: its session id, whether only to watch, the commit the host plays (or null).</summary>
        public sealed record JoinParty(string Session, bool Watch, string? Commit);

        public sealed record Scene(string Mode, int Intensity, int Players, int? Seed, string Id, Placement? At = null, WarmEngine? Warm = null, JoinParty? Join = null)
        {
            /// <summary>True when this link's game must run online (signed in, parties through UGS): a join.</summary>
            public bool Online => Join != null;

            /// <summary>The extra player arguments for one PLAY (<see cref="LauncherJobs.Play(IReadOnlyList{string})"/>).</summary>
            public IReadOnlyList<string> PlayerArgs()
            {
                if (Warm is { } e)
                {
                    var w = new List<string>
                    {
                        "--windowed", "--hidden", "--borderless",
                        "--size", string.Create(CultureInfo.InvariantCulture, $"{e.Width}x{e.Height}"),
                        "--owner", e.Owner.ToString(CultureInfo.InvariantCulture),
                        "--control-port", e.Port.ToString(CultureInfo.InvariantCulture),
                    };
                    if (e.Ai) w.Add("--ai-pilot");
                    return w;
                }
                // amoebius://start is the whole game, as START opens it: no arcade card
                var a = Mode.Length > 0 ? new List<string> { "--arcade", Mode } : new List<string>();
                if (Join is { } j) { a.Add("--join"); a.Add(j.Session); if (j.Watch) a.Add("--join-watch"); }
                if (Intensity > 0) { a.Add("--arcade-intensity"); a.Add(Intensity.ToString(CultureInfo.InvariantCulture)); }
                if (Players > 0) { a.Add("--arcade-players"); a.Add(Players.ToString(CultureInfo.InvariantCulture)); }
                if (Seed is int s) { a.Add("--seed"); a.Add(s.ToString(CultureInfo.InvariantCulture)); }
                if (At is { } p)
                {
                    a.Add("--position"); a.Add(string.Create(CultureInfo.InvariantCulture, $"{p.X},{p.Y}"));
                    a.Add("--size"); a.Add(string.Create(CultureInfo.InvariantCulture, $"{p.Width}x{p.Height}"));
                    a.Add("--borderless");
                    a.Add("--windowed");   // a scene laid over a circle is never full-screen, whatever SETTINGS says
                }
                return a;
            }

            public string Label => Warm != null ? "the engine, kept warm for a host app" : Join is { } j ? (j.Watch ? "watching a teammate's game" : "joining a teammate's game") : Mode.Length == 0 ? "the whole game" : $"{Id} ({Mode}{(Intensity > 0 ? $" I{Intensity}" : "")}{(Players > 0 ? $", {Players} seats" : "")})";
        }

        static readonly Regex ModeRx = new("^[A-Za-z][A-Za-z0-9]{1,40}$", RegexOptions.CultureInvariant);
        static readonly Regex IdRx = new("^[A-Za-z0-9][A-Za-z0-9/._-]{0,80}$", RegexOptions.CultureInvariant);
        static readonly Regex SessionRx = new("^[A-Za-z0-9][A-Za-z0-9_-]{7,63}$", RegexOptions.CultureInvariant);
        static readonly Regex CommitRx = new("^[0-9a-f]{7,40}$", RegexOptions.CultureInvariant);

        /// <summary>A party session id as a link or a control command may give it: 8 to 64 letters, digits, <c>_</c> and <c>-</c>.</summary>
        public static bool SessionOk(string? session) => session != null && SessionRx.IsMatch(session);

        /// <summary>True when a command-line argument is one of our links (the OS passes the clicked URL as one argument).</summary>
        public static bool IsLink(string? arg) =>
            arg != null && arg.StartsWith(Scheme + "://", StringComparison.OrdinalIgnoreCase);

        /// <summary>Parse a link; null with <paramref name="error"/> set when it is not a valid test-scene link.</summary>
        public static Scene? Parse(string link, out string error) =>
            Parse(link, Environment.GetEnvironmentVariable(KeyVariable), out error);

        /// <summary>Parse with the control key this process was started with (null or empty: none), which a warm link needs.</summary>
        public static Scene? Parse(string link, string? controlKey, out string error)
        {
            error = "";
            if (!IsLink(link) || link.Length > 400) { error = "not an amoebius:// link"; return null; }
            if (IsWarm(link)) return ParseWarm(link, controlKey, out error);
            string rest = link[(Scheme.Length + 3)..];
            string query = "";
            int q = rest.IndexOf('?');
            if (q >= 0) { query = rest[(q + 1)..]; rest = rest[..q]; }
            var parts = rest.Trim('/').Split('/', StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length > 0 && parts[0].Equals("join", StringComparison.OrdinalIgnoreCase)) return ParseJoin(parts, query, out error);
            // amoebius://start[?at=X,Y&size=WxH]: the whole game with no card opened (the Froglet Hub's Play on a game)
            bool whole = parts.Length == 1 && parts[0].Equals("start", StringComparison.OrdinalIgnoreCase);
            if (!whole && (parts.Length != 2 || !parts[0].Equals("play", StringComparison.OrdinalIgnoreCase))) { error = "expected amoebius://play/MODE, amoebius://start or amoebius://join/SESSION"; return null; }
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

        static Scene? ParseJoin(string[] parts, string query, out string error)
        {
            error = "";
            if (parts.Length != 2) { error = "expected amoebius://join/SESSION"; return null; }
            string session = Uri.UnescapeDataString(parts[1]);
            if (!SessionOk(session)) { error = "bad session id"; return null; }
            bool watch = false; string? commit = null;
            (int x, int y)? at = null; (int w, int h)? size = null;
            foreach (var pair in query.Split('&', StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = pair.IndexOf('=');
                string k = eq < 0 ? pair : pair[..eq], v = eq < 0 ? "" : Uri.UnescapeDataString(pair[(eq + 1)..]);
                switch (k)
                {
                    case "watch":
                        if (v != "0" && v != "1") { error = $"bad watch '{v}'"; return null; }
                        watch = v == "1";
                        break;
                    case "commit":
                        if (!CommitRx.IsMatch(v)) { error = $"bad commit '{v}'"; return null; }
                        commit = v;
                        break;
                    case "at":
                        if (!TryPair(v, ',', -32000, 32000, out var xy)) { error = $"bad position '{v}'"; return null; }
                        at = xy;
                        break;
                    case "size":
                        if (!TryPair(v, 'x', 160, 16000, out var wh)) { error = $"bad size '{v}'"; return null; }
                        size = wh;
                        break;
                    default: break;
                }
            }
            var place = at is { } a && size is { } b ? new Placement(a.x, a.y, b.w, b.h) : null;
            return new Scene("", 0, 0, null, "join", place, null, new JoinParty(session, watch, commit));
        }

        static Scene? ParseWarm(string link, string? controlKey, out string error)
        {
            error = "";
            if (string.IsNullOrEmpty(controlKey) || !KeyRx.IsMatch(controlKey)) { error = "a warm engine is started by a host app, not by a link"; return null; }
            string rest = link[(Scheme.Length + 3)..];
            int q = rest.IndexOf('?');
            if (!(q < 0 ? rest : rest[..q]).Trim('/').Equals("warm", StringComparison.OrdinalIgnoreCase)) { error = "expected amoebius://warm?port=N&owner=HWND"; return null; }
            int port = 0; long owner = 0; (int w, int h) size = (1280, 720); bool online = false, update = false, ai = false;
            foreach (var pair in (q < 0 ? "" : rest[(q + 1)..]).Split('&', StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = pair.IndexOf('=');
                string k = eq < 0 ? pair : pair[..eq], v = eq < 0 ? "" : pair[(eq + 1)..];
                switch (k)
                {
                    case "port":
                        if (!int.TryParse(v, NumberStyles.None, CultureInfo.InvariantCulture, out port) || port < 1024 || port > 65535) { error = $"bad port '{v}'"; return null; }
                        break;
                    case "owner":
                        if (!long.TryParse(v, NumberStyles.None, CultureInfo.InvariantCulture, out owner) || owner <= 0) { error = $"bad owner '{v}'"; return null; }
                        break;
                    case "size":
                        if (!TryPair(v, 'x', 160, 16000, out size)) { error = $"bad size '{v}'"; return null; }
                        break;
                    case "online":
                        online = v == "1";
                        break;
                    case "update":
                        if (v != "1" && v != "0") { error = $"bad update '{v}'"; return null; }
                        update = v == "1";
                        break;
                    case "ai":
                        if (v != "1" && v != "0") { error = $"bad ai '{v}'"; return null; }
                        ai = v == "1";
                        break;
                    default: break;
                }
            }
            if (port == 0 || owner == 0) { error = "a warm engine needs port= and owner="; return null; }
            return new Scene("", 0, 0, null, "warm", null, new WarmEngine(port, owner, size.w, size.h, online || ai, update && !ai, ai));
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
                    // What this launcher's links can do, for a host app that would otherwise have to try and see
                    // (an older launcher opens its window on a link it does not know): 1 = amoebius://warm.
                    Reg("add", key, "/v", "Warm", "/d", "1", "/f");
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
