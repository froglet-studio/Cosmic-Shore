// ─────────────────────────────────────────────────────────────────────────────
// PartyDropReasons.cs
// Writes WHY a player left a party into the test log, on both machines.
//
// WHY (B68, Docs/PartySystem/BUGS.md; playtest of 2026-12-29): a guest was dropped 16 s before the host
// launched. The host's log had only the effects ("partyRemove", "clientLeft"), the guest's only "Host
// disconnected", which was not true: the guest's own machine had closed the link. A kick, a removal by the lobby
// service and a leave all looked the same.
//
// THE MARKS (verbs in Tools/Build/net_scenarios.py MARKS). Host:
//   partyKick <name>: by <method>      the host's ✕, the console or the fair-play check removed them
//                                      (a refusal by the lobby service is a warning in the same log)
//   partyGone <name>: <why>            the roster lost them with no kick on this machine
// Guest:
//   sessionLost <why>                  the lobby service told this machine it is out of the party session
//   linkClosed <who>[; <reason>]       who closed the Netcode link: this machine, or the other end
// Either:
//   sessionLeft host|guest             this machine's own code left (or, as host, deleted) the session: Leave, a quit,
//                                      a join elsewhere, or the recovery after a sessionLost / linkClosed
//
// THREAD SAFETY: SessionLossReport.Note may be called from any thread; everything else is main thread only.
// ─────────────────────────────────────────────────────────────────────────────

using System.Threading;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>The words the drop marks use, in one place so the tests and the log agree.</summary>
    public static class PartyDropReasons
    {
        public const string SaidGone    = "the lobby service said they left or were removed";
        public const string Spectating  = "they became a spectator";
        public const string RemovedByOthers = "removed from the session (a kick by the host, or the lobby service)";
        public const string SessionDeleted  = "the session was deleted (its host left, or the lobby service closed it)";

        /// <summary>Why the roster diff removed a member (<see cref="PartyMemberService.SyncFromSession"/>).</summary>
        public static string ForRosterRemoval(bool spectator, bool stated) =>
            spectator ? Spectating
            : stated  ? SaidGone
            : $"missing from {AbsenceStrikes.ReadsBeforeRemoval} party reads in a row, nothing said they left";

        /// <summary>Marks a removal this machine asked for, before the row goes. <paramref name="by"/>: the method that asked.</summary>
        public static void MarkKick(HostConnectionDataSO data, string playerId, string by)
        {
            string name = "Pilot";
            if (data.PartyMembers != null)
                foreach (var member in data.PartyMembers)
                    if (member.PlayerId == playerId) name = member.DisplayName;
            NetSessionRecorder.Mark("partyKick", $"{name}: by {by}");
        }

        /// <summary>
        /// Who closed a client's Netcode link. Netcode raises the client's disconnect callback inside its own shutdown
        /// when this machine closed the link, and before any shutdown when the other end did (or it timed out).
        /// </summary>
        public static string ForClosedLink(bool ownShutdownInProgress, string netcodeReason)
        {
            string who = ownShutdownInProgress ? "by this machine" : "by the host, or timed out";
            return string.IsNullOrEmpty(netcodeReason) ? who : $"{who}; {netcodeReason}";
        }
    }

    /// <summary>
    /// What the session's own events said ended it, noted on whatever thread the SDK raises on and taken once on the
    /// main thread (the recorder reads Unity's clock).
    /// </summary>
    public sealed class SessionLossReport
    {
        string _why;

        /// <summary>Any thread. The first reason since the last <see cref="Take"/> is kept.</summary>
        public void Note(string why) => Interlocked.CompareExchange(ref _why, why, null);

        /// <summary>The reason noted since the last call, or null.</summary>
        public string Take() => Interlocked.Exchange(ref _why, null);
    }
}
