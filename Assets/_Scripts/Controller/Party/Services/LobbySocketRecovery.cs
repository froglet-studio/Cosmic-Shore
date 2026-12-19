// ─────────────────────────────────────────────────────────────────────────────
// LobbySocketRecovery.cs
//
// B65 (Docs/PartySystem/BUGS.md). Every lobby this game sits in (the party session and the presence
// lobby) shares ONE websocket to Unity's lobby service (the Wire package). When that socket dies the
// service marks the player disconnected and, 120 s later (its default "disconnect removal time"),
// removes them from every lobby: a host's party ends under a match that was running fine on Relay.
//
// The Wire package reconnects its socket by itself, but nothing tells the lobby service the player
// is back: the Sessions layer never hears of the drop (its state stays Connected, so
// ISession.ReconnectAsync returns at once). The lobby service's own Reconnect call is that message.
// This class sends it, for each lobby we are in, a few times inside the 120 s.
//
// The only sign the SDK gives of a dead socket is the line its websocket library logs
// ("[Wire - ws#]: ... FATAL ..."), so that line is the trigger. A socket the server closes cleanly
// logs nothing and is NOT covered (the ledger entry says so).
//
// Pure where it can be: the clock, the lobby ids and the reconnect call are passed in, so the
// EditMode tests drive every path (LobbySocketRecoveryTests).
// ─────────────────────────────────────────────────────────────────────────────

using System;
using System.Threading;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Lobbies;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Tells Unity's lobby service "still here" after the lobby websocket failed, before the service
    /// removes the player from the party and the presence lobby. See the file header.
    /// </summary>
    public sealed class LobbySocketRecovery : IDisposable
    {
        /// <summary>The tag the Wire package's websocket library logs under.</summary>
        public const string SocketLogTag = "[Wire - ws#]";

        private readonly Func<string> _partyLobbyId;
        private readonly Func<string> _presenceLobbyId;
        private readonly Func<string, UniTask> _reconnect;
        private readonly float[] _attemptDelays;

        private int _faultSeen;          // set from any thread by the log callback, taken on the main thread
        private bool _listening;
        private float _faultAt = -1f;
        private int _nextAttempt;
        private bool _attemptRunning;

        /// <summary>Attempts still to make for the last socket failure.</summary>
        public int AttemptsLeft => _faultAt < 0f ? 0 : Mathf.Max(0, _attemptDelays.Length - _nextAttempt);

        /// <param name="partyLobbyId">The party session's id, or null when there is none.</param>
        /// <param name="presenceLobbyId">The presence lobby's id, or null when there is none.</param>
        /// <param name="attemptDelaysSeconds">Seconds after a socket failure at which to tell the lobby
        /// service we are back, in rising order. Empty switches the recovery off.</param>
        /// <param name="reconnect">The call that tells the service; null uses the lobby service's own.</param>
        public LobbySocketRecovery(Func<string> partyLobbyId, Func<string> presenceLobbyId,
            float[] attemptDelaysSeconds, Func<string, UniTask> reconnect = null)
        {
            _partyLobbyId = partyLobbyId ?? (() => null);
            _presenceLobbyId = presenceLobbyId ?? (() => null);
            _attemptDelays = attemptDelaysSeconds ?? Array.Empty<float>();
            _reconnect = reconnect ?? ReconnectThroughLobbyService;
        }

        /// <summary>Makes a recovery that uses the lobby service's own Reconnect and starts it listening.</summary>
        public static LobbySocketRecovery StartListening(Func<string> partyLobbyId, Func<string> presenceLobbyId,
            float[] attemptDelaysSeconds)
        {
            var recovery = new LobbySocketRecovery(partyLobbyId, presenceLobbyId, attemptDelaysSeconds);
            recovery.Listen();
            return recovery;
        }

        /// <summary>Starts reading the log for the websocket's failure line. Safe to call twice.</summary>
        public void Listen()
        {
            if (_listening || _attemptDelays.Length == 0) return;
            _listening = true;
            Application.logMessageReceivedThreaded += HandleLog;
        }

        public void Dispose()
        {
            if (!_listening) return;
            _listening = false;
            Application.logMessageReceivedThreaded -= HandleLog;
        }

        /// <summary>
        /// True for a line the websocket library logs when the socket has failed: its tag, and either
        /// an error or its FATAL level (which Unity receives as a plain log).
        /// </summary>
        public static bool IsSocketFault(string condition, LogType type)
        {
            if (string.IsNullOrEmpty(condition) || !condition.StartsWith(SocketLogTag, StringComparison.Ordinal))
                return false;
            return type == LogType.Error || type == LogType.Exception
                || condition.IndexOf(" FATAL ", StringComparison.Ordinal) >= 0;
        }

        // Any thread. Only sets a flag: logging from inside a log callback would re-enter it.
        private void HandleLog(string condition, string stackTrace, LogType type)
        {
            if (IsSocketFault(condition, type)) Interlocked.Exchange(ref _faultSeen, 1);
        }

        /// <summary>Records a socket failure at <paramref name="now"/> and restarts the attempts.</summary>
        public void NoteFault(float now)
        {
            if (_attemptDelays.Length == 0) return;
            bool hasLobby = !string.IsNullOrEmpty(_partyLobbyId()) || !string.IsNullOrEmpty(_presenceLobbyId());
            NetSessionRecorder.Mark("lobbySocketLost", hasLobby ? "telling the lobby service we are still here" : "in no lobby");
            if (!hasLobby) return;

            CSDebug.LogWarning("[LobbySocketRecovery] The lobby websocket failed. Telling the lobby service we are still " +
                               "here so it does not remove us from the party in 120 s.");
            _faultAt = now;
            _nextAttempt = 0;
        }

        /// <summary>Main thread, every frame: takes a failure the log callback saw and makes the attempts that are due.</summary>
        public void Tick(float now)
        {
            if (Interlocked.Exchange(ref _faultSeen, 0) == 1) NoteFault(now);

            if (_faultAt < 0f || _attemptRunning) return;
            if (_nextAttempt >= _attemptDelays.Length) { _faultAt = -1f; return; }
            if (now - _faultAt < _attemptDelays[_nextAttempt]) return;

            int attempt = ++_nextAttempt;
            RunAttemptAsync(attempt).Forget();
        }

        private async UniTaskVoid RunAttemptAsync(int attempt)
        {
            _attemptRunning = true;
            try
            {
                string party = _partyLobbyId();
                string presence = _presenceLobbyId();
                bool partyGone = await ReconnectOneAsync("party", party, attempt);
                bool presenceGone = presence != party && await ReconnectOneAsync("presence", presence, attempt);

                // Already removed from everything we were in: nothing left to save, the refresh paths take over.
                bool nothingLeft = (string.IsNullOrEmpty(party) || partyGone)
                                && (string.IsNullOrEmpty(presence) || presenceGone);
                if (nothingLeft) _faultAt = -1f;
            }
            finally
            {
                _attemptRunning = false;
            }
        }

        /// <summary>True when the service says we are no longer in <paramref name="lobbyId"/>.</summary>
        private async UniTask<bool> ReconnectOneAsync(string which, string lobbyId, int attempt)
        {
            if (string.IsNullOrEmpty(lobbyId)) return false;
            try
            {
                await _reconnect(lobbyId);
                NetSessionRecorder.Mark("lobbyReconnect", $"{which} ok ({attempt}/{_attemptDelays.Length})");
                return false;
            }
            catch (Exception e)
            {
                var failure = UgsRequestPolicy.Classify(e);
                NetSessionRecorder.Mark("lobbyReconnect", $"{which} refused {failure} ({attempt}/{_attemptDelays.Length})");
                CSDebug.LogVerbose(CSLogChannel.Party,
                    $"[LobbySocketRecovery] Reconnect of the {which} lobby did not go through ({e.GetType().Name}): {e.Message}");
                return failure == UgsFailureClass.Gone;
            }
        }

        private static async UniTask ReconnectThroughLobbyService(string lobbyId)
        {
            await UgsRequestPolicy.CreateDefault().ExecuteAsync($"lobby:reconnect:{lobbyId}",
                async () => { await LobbyService.Instance.ReconnectToLobbyAsync(lobbyId).AsMainThread(); });
        }
    }
}
