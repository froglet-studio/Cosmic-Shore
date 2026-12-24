using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Gameplay;

namespace CosmicShore.Player
{
    /// <summary>
    /// The control port's <c>party</c> verbs: how a host app (the Froglet Hub) pulls a friend into the level it is
    /// playing (Shombith, 2026-12-20: "suppose I wanna test just switchback then I can pull someone with me to the
    /// switch back along with me from the hub and play just that level together"). It drives the game's OWN party, the
    /// one a player uses from the friends panel (HostConnectionService.SendInviteAsync, PartyInviteController's accept
    /// and leave), so a Hub game together is the game's online play and nothing beside it. The two Hubs find each other
    /// on their own live line and pass each other's player id; the game does the rest.
    ///
    ///   party                 { me, name, online, members, max, partyHost, offline, invite: { from, name } | null, names }
    ///   party invite ID       invite that player (their UGS player id, which their Hub read from their `party`)
    ///   party accept ID       accept the invite from that player when it comes (within two minutes); any other
    ///                         invite is left for the person to answer
    ///   party leave           leave the party and stand in this player's own menu again
    ///
    /// A game together starts only when everyone is ready (Shombith, 2026-12-21: "The play together should have a
    /// option to invite and unless both are ready the match cannot be started"). The game already has that gate: the
    /// party host's card opens on every member's screen, each presses Start (ready), and the host's
    /// ArcadeConfigSyncManager launches the match for the whole party once every human has. These verbs leave the
    /// pressing to the people:
    ///
    ///   party lobby MODE [I] [P]   (host) open the MODE card for the whole party and wait: nobody is pressed ready
    ///   party wait MODE            (guest) wait for the host's MODE card, opened after this, and leave it open
    ///   party ready                press this person's Ready (the open card's Start)
    ///
    /// and the state says where the game together stands:
    ///   lobby { open, mode, ready, expected, me }   the open card: how many of how many are ready, and this person
    ///   match { scene, on, pilots: [{ name, mine, client }], net }   the match: every human pilot in it as the game
    ///         sees them, so "one match" is something the Hub can show (each pilot's vessel is the same networked
    ///         object on both machines)
    /// </summary>
    internal static class HubParty
    {
        const int AcceptFrames = 60 * 120;
        static string _acceptFrom;
        static int _acceptUntil;
        static bool _accepting;

        static HostConnectionService Host => HostConnectionService.Instance;

        // the lobby's ready count, as the host last told every member (ArcadeConfigSyncManager.OnPlayerReadyCountChanged)
        static ArcadeConfigSyncManager _heard;
        static int _heardGeneration = -1, _ready, _expected;

        /// <summary>Runs one verb; false when it could not (the reason is printed, so it is in the reply's output).</summary>
        public static bool Run(string arg, int frame, Dictionary<string, object> reply)
        {
            var w = (arg ?? "").Split(' ', 2, StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            var host = Host;
            if (host == null) { Console.WriteLine("[party] the game's party is not up yet (still booting)"); State(null, reply); return false; }
            string verb = w.Length > 0 ? w[0] : "", id = w.Length > 1 ? w[1] : "";
            switch (verb)
            {
                case "":
                case "state":
                    State(host, reply);
                    return true;
                case "invite":
                    if (!IdOk(id)) { Console.WriteLine("party invite PLAYER_ID"); return false; }
                    if (host.IsOfflineSession) { Console.WriteLine("[party] this game is offline: nobody can be invited"); return false; }
                    Console.WriteLine($"[party] inviting {id}");
                    Await("invite", host.SendInviteAsync(id));
                    return true;
                case "accept":
                    if (!IdOk(id)) { Console.WriteLine("party accept PLAYER_ID"); return false; }
                    _acceptFrom = id; _acceptUntil = frame + AcceptFrames; _accepting = false;
                    Console.WriteLine($"[party] waiting for the invite from {id}");
                    Tick(frame);
                    return true;
                case "leave":
                    _acceptFrom = null;
                    var c = PartyInviteController.Instance;
                    if (c == null) { Console.WriteLine("[party] no PartyInviteController"); return false; }
                    if (host.ConnectionData == null || host.ConnectionData.DistinctPartyMemberCount <= 1) { Console.WriteLine("[party] not in a party"); return true; }
                    Console.WriteLine("[party] leaving the party");
                    Await("leave", c.LeavePartyAndReturnToMenuAsync());
                    return true;
                case "lobby":
                {
                    // the host's card, for the whole party; nobody is pressed ready
                    var a = id.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                    int i = 0, seats = 0;
                    if (a.Length is 0 or > 3 || !ArcadeAutoStart.ModeOk(a[0])
                        || (a.Length > 1 && (!int.TryParse(a[1], out i) || i is < 0 or > 4))
                        || (a.Length > 2 && (!int.TryParse(a[2], out seats) || seats is < 0 or > 12)))
                    { Console.WriteLine("party lobby MODE [INTENSITY 1-4] [SEATS 1-12]"); return false; }
                    if (host.ConnectionData == null || host.ConnectionData.DistinctPartyMemberCount < 2) { Console.WriteLine("[party] nobody has joined the party yet"); return false; }
                    // seats: at least one for each person in the party, the rest the level's AI
                    seats = seats > 0 ? Math.Max(seats, host.ConnectionData.DistinctPartyMemberCount) : 0;
                    ArcadeAutoStart.Begin(a[0], i, seats, hold: true);
                    return true;
                }
                case "wait":
                    if (!ArcadeAutoStart.ModeOk(id)) { Console.WriteLine("party wait MODE"); return false; }
                    ArcadeAutoStart.Follow(id, hold: true);
                    return true;
                case "ready":
                {
                    bool pressed = ArcadeAutoStart.ReadyNow();
                    State(host, reply);   // the count as it stands, and `me`: a host app learns this engine knows Ready
                    return pressed;
                }
                default:
                    Console.WriteLine("party [state|invite ID|accept ID|leave|lobby MODE [I] [P]|wait MODE|ready]");
                    return false;
            }
        }

        /// <summary>Each frame: takes the invite this player was told to expect, once it has come.</summary>
        public static void Tick(int frame)
        {
            Listen();
            if (_acceptFrom == null || _accepting) return;
            if (frame > _acceptUntil) { Console.WriteLine($"[party] the invite from {_acceptFrom} did not come"); _acceptFrom = null; return; }
            var host = Host;
            var invite = host?.LastPendingInvite;
            if (invite == null || invite.Value.HostPlayerId != _acceptFrom) return;
            var c = PartyInviteController.Instance;
            if (c == null) return;
            _accepting = true;
            Console.WriteLine($"[party] accepting the invite from {invite.Value.HostDisplayName}");
            Accept(c, invite.Value);
        }

        /// <summary>Hears the ready count of the lobby object that is up now (a new one comes with each menu).</summary>
        static void Listen()
        {
            var sync = ArcadeConfigSyncManager.Instance;
            if (sync != _heard)
            {
                if (_heard) _heard.OnPlayerReadyCountChanged -= Heard;
                _heard = sync;
                _heardGeneration = -1;
                if (sync) sync.OnPlayerReadyCountChanged += Heard;
            }
            // a card opened again starts a new count (the host resets its ready set with each open)
            if (sync && sync.CurrentLobby.Generation != _heardGeneration) { _heardGeneration = sync.CurrentLobby.Generation; _ready = 0; _expected = 0; }
        }

        static void Heard(int ready, int expected) { _ready = ready; _expected = expected; }

        static Dictionary<string, object> Lobby()
        {
            var sync = ArcadeConfigSyncManager.Instance;
            if (!sync || !sync.IsSpawned) return null;
            var l = sync.CurrentLobby;
            if (!l.IsOpen) return null;
            bool me = false;
            foreach (var m in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.UI.ArcadeGameConfigureModal>(CosmicShore.Engine.FindObjectsSortMode.None))
                if (m.isActiveAndEnabled && LocalReady.GetValue(m) is true) me = true;
            return new Dictionary<string, object>
            {
                ["open"] = true,
                ["mode"] = ((CosmicShore.Data.GameModes)l.GameMode).ToString(),
                ["ready"] = _ready,
                ["expected"] = Math.Max(_expected, Math.Max(1, l.HumanCount)),
                ["me"] = me,
                ["held"] = ArcadeAutoStart.Phase == "lobby",
            };
        }

        static readonly System.Reflection.FieldInfo LocalReady = typeof(CosmicShore.UI.ArcadeGameConfigureModal)
            .GetField("_localPlayerReady", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);

        /// <summary>The match as the game sees it: every human pilot's Player, with the machine (client) it flies from.</summary>
        static Dictionary<string, object> Match()
        {
            string scene = CosmicShore.Engine.SceneManagement.SceneManager.GetActiveScene()?.name ?? "";
            var pilots = new List<Dictionary<string, object>>();
            var nm = CosmicShore.Engine.Networking.NetworkManager.Singleton;
            bool net = nm != null && nm.IsListening && (nm.IsServer || nm.IsConnectedClient);
            if (!scene.Contains("Menu", StringComparison.OrdinalIgnoreCase) && scene != "Authentication" && scene != "Bootstrap")
                foreach (var p in CosmicShore.Engine.Object.FindObjectsByType<CosmicShore.Gameplay.Player>(CosmicShore.Engine.FindObjectsSortMode.None))
                {
                    if (!p.IsSpawned || p.NetIsAI.Value || p.IsInitializedAsAI) continue;
                    string name = p.NetName.Value.ToString();
                    pilots.Add(new Dictionary<string, object> { ["name"] = string.IsNullOrEmpty(name) ? p.Name ?? "" : name, ["mine"] = p.IsOwner, ["client"] = (long)p.OwnerClientId });
                }
            return new Dictionary<string, object>
            {
                ["scene"] = scene,
                ["on"] = net && pilots.Count >= 2,
                ["pilots"] = pilots,
                ["net"] = !net ? "off" : nm.IsServer ? "host" : "guest",
            };
        }

        static async void Accept(PartyInviteController c, CosmicShore.ScriptableObjects.PartyInviteData invite)
        {
            try { await c.AcceptInviteAsync(invite); _acceptFrom = null; }
            catch (Exception e) { Console.WriteLine($"[party] accept failed ({e.GetType().Name}): {e.Message}"); }
            finally { _accepting = false; }
        }

        static async void Await(string what, Cysharp.Threading.Tasks.UniTask task)
        {
            try { await task; Console.WriteLine($"[party] {what} done"); }
            catch (Exception e) { Console.WriteLine($"[party] {what} failed ({e.GetType().Name}): {e.Message}"); }
        }

        static void State(HostConnectionService host, Dictionary<string, object> r)
        {
            var d = host?.ConnectionData;
            var invite = host?.LastPendingInvite;
            r["me"] = d?.LocalPlayerId ?? "";
            r["name"] = d?.LocalDisplayName ?? "";
            r["offline"] = host == null || host.IsOfflineSession;
            r["online"] = host != null && !host.IsOfflineSession && !string.IsNullOrEmpty(d?.LocalPlayerId);
            r["members"] = d?.DistinctPartyMemberCount ?? 0;
            r["max"] = d?.MaxPartySlots ?? 0;
            r["partyHost"] = d?.IsPartyHost ?? false;
            r["ids"] = d?.PartyMembers == null ? new List<string>() : d.PartyMembers.Select(m => m.PlayerId).Distinct().ToList();
            r["names"] = d?.PartyMembers == null ? new List<string>() : d.PartyMembers.Select(m => m.DisplayName).Distinct().ToList();
            r["invite"] = invite == null ? null : new Dictionary<string, object> { ["from"] = invite.Value.HostPlayerId, ["name"] = invite.Value.HostDisplayName };
            r["expecting"] = _acceptFrom ?? "";
            Listen();
            r["lobby"] = host == null ? null : Lobby();
            r["match"] = host == null ? null : Match();
        }

        /// <summary>A UGS player id as the Hub passes it: letters, digits, '-' and '_', at most 64.</summary>
        static bool IdOk(string id) => id.Length is > 0 and <= 64 && id.All(ch => char.IsAsciiLetterOrDigit(ch) || ch is '-' or '_');
    }
}
