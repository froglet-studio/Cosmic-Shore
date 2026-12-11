// ─────────────────────────────────────────────────────────────────────────────
// StaleLobbyMembership.cs
// A lobby membership nobody holds a session handle for: the player is listed in
// the lobby, but this game has no ISession for it, so every join answers
// "player is already a member of the lobby" and nothing ever leaves it.
//
// WHERE THEY COME FROM (the four-player test of 2026-10-30, net_logs.py show 1):
//   1. A join whose Relay step fails. The SDK joins the LOBBY first, then the Relay
//      allocation; when the allocation is gone ("join code not found", a frozen or
//      departed host), its own cleanup's leave fails before it removes the player, so
//      the membership stays. Caleb's next three joins into that party were refused
//      "already a member".
//   2. A Play stopped without a leave (the Editor's Stop, a crash). The next Play's
//      presence join was refused "already a member" (Garrett 1271 s, Caleb 1798 s),
//      and Caleb's presence converge then failed every ~22 s for nine minutes, so he
//      never saw the others' lobby.
//
//   3. A client's leave that failed (PartySessionService.LeaveAsync swallowed it): the
//      party was left on this machine and not in the lobby. Will left Caleb's party at
//      3860.9 s and his next join into it, 44 s later, was "already a member" (the
//      three-PC test of 2026-12-02). That leave now removes us when it fails.
//
// THE RULE. On "already a member", remove ourselves from that lobby and join again,
// at most MaxClears times; a clear after the first waits SettleMs first. After any other
// failed party join (bar a full party or a throttle, where the lobby never took us),
// remove ourselves best-effort so the failure leaves nothing behind - an "already a
// member" that outlived every clear included. Removing a player that is not there is a
// 404 the helper swallows.
//
// WHY TWICE (B40 again, 2026-12-02, Garrett and Will, the same shape both times): the
// first press cleared the membership, its rejoin was refused "already a member" again,
// the error went red and the membership was left in place; the second press, 20 s later,
// cleared it and joined. The policy also no longer spends its Conflict retry on this
// refusal (UgsRequestPolicy.IsAlreadyLobbyMember), so each round costs one join request.
// Each clear is marked `staleMembership` in the test log, with whether the removal went
// through, so the next test says which step did not take.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.Lobbies;
using Unity.Services.Multiplayer;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Clears lobby memberships this game holds no session for, and joins through them. See the file header.
    /// </summary>
    public static class StaleLobbyMembership
    {
        /// <summary>How many times one join clears an "already a member" membership and joins again.</summary>
        public const int MaxClears = 2;

        /// <summary>The unscaled wait before a clear after the first: the previous removal had not landed yet.</summary>
        public const int SettleMs = 1500;

        /// <summary>True when UGS refused a join because this player is already listed in that lobby.</summary>
        public static bool IsAlreadyMember(Exception e) => UgsRequestPolicy.IsAlreadyLobbyMember(e);

        /// <summary>
        /// Whether a failed join may have left us in the lobby: everything except a refusal at the lobby's door
        /// (full, throttled) and our own cancel.
        /// </summary>
        public static bool MayHaveLeftAMembership(Exception e) =>
            UgsRequestPolicy.Classify(e) is not (UgsFailureClass.Full or UgsFailureClass.RateLimited or UgsFailureClass.Cancelled);

        /// <summary>
        /// Join through <paramref name="join"/>. On "already a member", remove ourselves from
        /// <paramref name="lobbyId"/> and join again, up to <see cref="MaxClears"/> times. With
        /// <paramref name="leaveOnFailure"/>, any failure that may have left a membership removes it before the
        /// exception goes on.
        /// </summary>
        public static UniTask<ISession> JoinAsync(
            UgsRequestPolicy policy, string lobbyId, Func<UniTask<ISession>> join, bool leaveOnFailure, string tag) =>
            JoinAsync(lobbyId, join, leaveOnFailure, tag,
                () => TryRemoveSelfAsync(policy, lobbyId, tag),
                ms => UniTask.Delay(ms, ignoreTimeScale: true));

        /// <summary>
        /// The rule, with the removal and the wait handed in (tests substitute recorders; the game passes
        /// <see cref="TryRemoveSelfAsync"/> and an unscaled delay).
        /// </summary>
        public static async UniTask<T> JoinAsync<T>(
            string lobbyId, Func<UniTask<T>> join, bool leaveOnFailure, string tag,
            Func<UniTask<bool>> removeSelf, Func<int, UniTask> wait)
        {
            for (int clears = 0; ; clears++)
            {
                try
                {
                    return await join();
                }
                catch (Exception e) when (IsAlreadyMember(e) && clears < MaxClears)
                {
                    if (clears == 0)
                        CSDebug.LogWarning($"[{tag}] Still listed in {lobbyId} from an earlier join or Play - leaving it and joining again.");
                    else
                        await wait(SettleMs); // the last removal had not landed when the join was made
                    bool removed = await removeSelf();
                    NetSessionRecorder.Mark("staleMembership", $"{tag}: clear {clears + 1}/{MaxClears}, removed={removed}");
                }
                catch (Exception e) when (leaveOnFailure && (MayHaveLeftAMembership(e) || IsAlreadyMember(e)))
                {
                    // Leave nothing behind for the next press, an "already a member" that outlived every clear included.
                    bool removed = await removeSelf();
                    if (IsAlreadyMember(e))
                        NetSessionRecorder.Mark("staleMembership", $"{tag}: still listed after {MaxClears} clears, removed={removed}");
                    throw;
                }
            }
        }

        /// <summary>Removes the signed-in player from <paramref name="lobbyId"/>. Never throws; true when the call succeeded.</summary>
        public static async UniTask<bool> TryRemoveSelfAsync(UgsRequestPolicy policy, string lobbyId, string tag)
        {
            if (string.IsNullOrEmpty(lobbyId)) return false;
            string playerId;
            try { playerId = AuthenticationService.Instance?.PlayerId; }
            catch (Exception) { return false; }
            if (string.IsNullOrEmpty(playerId)) return false;

            try
            {
                await (policy ?? UgsRequestPolicy.CreateDefault()).ExecuteAsync($"lobby:remove-self:{lobbyId}",
                    async () => await LobbyService.Instance.RemovePlayerAsync(lobbyId, playerId).AsMainThread());
                CSDebug.LogVerbose(CSLogChannel.Party, $"[{tag}] Removed our stale membership of {lobbyId}.");
                return true;
            }
            catch (Exception e)
            {
                // Not a member (404), the lobby is gone, or the service is down: nothing more to do here.
                CSDebug.LogVerbose(CSLogChannel.Party, $"[{tag}] Removing ourselves from {lobbyId} did not go through ({e.GetType().Name}): {e.Message}");
                return false;
            }
        }
    }
}
