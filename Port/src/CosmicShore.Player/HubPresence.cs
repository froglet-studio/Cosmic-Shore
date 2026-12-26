using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using CosmicShore.Engine;
using CosmicShore.Engine.SceneManagement;
using CosmicShore.Gameplay;

namespace CosmicShore.Player
{
    /// <summary>
    /// The presence file: what this running game is doing, for a host app beside it to read (the Froglet Hub shows
    /// teammates where a person is working, and offers them Join when the game is online). The launcher names a
    /// folder in COSMIC_SHORE_PRESENCE_DIR for the game PLAY starts, and each game writes <c>PID.json</c> there (a
    /// host's hidden warm engine and a game a person plays can run at once, so one shared file would flip between
    /// them); a run without the variable (a test, a trainer, a second player) writes nothing.
    /// <para>One small JSON object with fixed keys, rewritten when something changes and at least every five seconds
    /// (<c>at</c> is the heartbeat: a reader treats a file older than fifteen seconds, or one whose <c>pid</c> is gone,
    /// as no game). It is deleted when the game closes, and a starting game removes files a crashed one left. The file says nothing about the person: no name and no
    /// player id. <c>session</c> is the party session a teammate's <c>amoebius://join</c> link names, and it is
    /// empty offline and while this player only watches a match. docs/LAUNCHER.md "Presence file" lists the keys.</para>
    /// </summary>
    internal static class HubPresence
    {
        const string MenuScene = "Menu_Main";
        const int EveryMs = 1000, HeartbeatMs = 5000;

        static readonly string s_dir = Environment.GetEnvironmentVariable("COSMIC_SHORE_PRESENCE_DIR");
        static readonly string s_path = string.IsNullOrWhiteSpace(s_dir) ? null : Path.Combine(s_dir, Environment.ProcessId + ".json");
        static bool s_swept;
        static readonly string s_branch = Environment.GetEnvironmentVariable("COSMIC_SHORE_BRANCH") ?? "";
        static readonly string s_commit = Environment.GetEnvironmentVariable("COSMIC_SHORE_COMMIT") ?? "";
        static long s_nextAt, s_wroteAt;
        static string s_last;
        static CosmicShore.Utility.GameDataSO s_gameData;

        /// <summary>True when the launcher started this game offline (START, COSMIC_SHORE_NET=off): it has no party to join or offer.</summary>
        public static readonly bool NetOff = string.Equals(Environment.GetEnvironmentVariable("COSMIC_SHORE_NET"), "off", StringComparison.OrdinalIgnoreCase);

        public static bool Enabled => !string.IsNullOrWhiteSpace(s_path);

        /// <summary>The presence object as JSON, as the file holds it (the control port's <c>presence</c>).</summary>
        public static string Snapshot() => Json(State(), stamp: true);

        public static void Tick()
        {
            if (!Enabled) return;
            long now = Environment.TickCount64;
            if (now < s_nextAt) return;
            s_nextAt = now + EveryMs;
            try
            {
                var state = State();
                string body = Json(state, stamp: false);
                if (body == s_last && now - s_wroteAt < HeartbeatMs) return;
                // Written beside the file and moved over it, so a reader never sees half an object.
                string tmp = s_path + ".tmp";
                Directory.CreateDirectory(s_dir);
                if (!s_swept) { s_swept = true; Sweep(); }
                File.WriteAllText(tmp, Json(state, stamp: true));
                File.Move(tmp, s_path, overwrite: true);
                s_last = body;
                s_wroteAt = now;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { } // a reader holds it: the next second writes
        }

        /// <summary>Files no game has written for a minute: a game that crashed never deleted its own.</summary>
        static void Sweep()
        {
            foreach (var f in new DirectoryInfo(s_dir).GetFiles("*.json"))
                if (DateTime.UtcNow - f.LastWriteTimeUtc > TimeSpan.FromSeconds(60)) f.Delete();
        }

        /// <summary>The game is closing: no file means no game.</summary>
        public static void Close()
        {
            if (!Enabled) return;
            try { File.Delete(s_path); } catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
        }

        static string Json(Dictionary<string, object> state, bool stamp)
        {
            if (stamp) state["at"] = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ", System.Globalization.CultureInfo.InvariantCulture);
            return JsonSerializer.Serialize(state);
        }

        // The game's one GameDataSO, as the party service was handed it (an asset loaded by guid is not in the
        // engine's by-type search, so Resources.FindObjectsOfTypeAll does not find it).
        static readonly System.Reflection.FieldInfo s_gameDataField = typeof(HostConnectionService).GetField("_gameData",
            System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);

        static CosmicShore.Utility.GameDataSO GameData()
        {
            if (s_gameData) return s_gameData;
            var hcs = HostConnectionService.Instance;
            return s_gameData = hcs ? s_gameDataField?.GetValue(hcs) as CosmicShore.Utility.GameDataSO : null;
        }

        static Dictionary<string, object> State()
        {
            string scene = SceneManager.GetActiveScene()?.name ?? "";
            bool inGame = scene.Length > 0 && scene != MenuScene && ArcadeAutoStart.MenuSeen;
            var gameData = GameData();
            var hcs = HostConnectionService.Instance;
            var data = hcs ? hcs.ConnectionData : null;
            // Online once the game is in its presence lobby: signed in, and others can see this pilot.
            bool online = !NetOff && hcs && !hcs.IsOfflineSession && hcs.HasPresenceLobby;
            bool watching = data && data.IsSpectating;
            // What the game itself advertises: a session others can join, and none while this player only watches.
            string session = online && !watching ? hcs.PartySession?.Id ?? "" : "";
            string vessel = "";
            if (gameData && gameData.LocalPlayer?.Vessel?.VesselStatus is { } status) vessel = status.VesselType.ToString();
            return new Dictionary<string, object>
            {
                ["v"] = 1,
                ["pid"] = Environment.ProcessId,
                ["game"] = "cosmic-shore",
                ["engine"] = "amoebius",
                ["branch"] = s_branch,
                ["commit"] = s_commit,
                ["scene"] = scene,
                ["mode"] = inGame && gameData ? gameData.GameMode.ToString() : "",
                ["intensity"] = inGame && gameData && gameData.SelectedIntensity ? gameData.SelectedIntensity.Value : 0,
                ["vessel"] = vessel,
                ["online"] = online,
                ["session"] = session,
                ["host"] = online && data && data.IsPartyHost,
                ["watching"] = watching,
                ["members"] = online && data && data.PartyMembers ? data.PartyMembers.Count : 0,
                ["seats"] = online && data ? data.MaxPartySlots : 0,
                ["inMatch"] = online && inGame,
                ["join"] = HubJoin.Phase,
            };
        }
    }
}
