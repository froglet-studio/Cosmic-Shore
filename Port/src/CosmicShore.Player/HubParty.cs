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
    /// </summary>
    internal static class HubParty
    {
        const int AcceptFrames = 60 * 120;
        static string _acceptFrom;
        static int _acceptUntil;
        static bool _accepting;

        static HostConnectionService Host => HostConnectionService.Instance;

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
                default:
                    Console.WriteLine("party [state|invite ID|accept ID|leave]");
                    return false;
            }
        }

        /// <summary>Each frame: takes the invite this player was told to expect, once it has come.</summary>
        public static void Tick(int frame)
        {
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
        }

        /// <summary>A UGS player id as the Hub passes it: letters, digits, '-' and '_', at most 64.</summary>
        static bool IdOk(string id) => id.Length is > 0 and <= 64 && id.All(ch => char.IsAsciiLetterOrDigit(ch) || ch is '-' or '_');
    }
}
