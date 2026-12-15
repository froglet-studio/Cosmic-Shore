#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Net.Sockets;
using System.Threading;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using NUnit.Framework;
using Unity.Services.Core;
using Unity.Services.Multiplayer;

namespace CosmicShore.Tests
{
    /// <summary>
    /// UgsRequestPolicy Tests - the one UGS failure classifier and the one retry policy.
    ///
    /// WHY THIS MATTERS:
    /// Four divergent IsRateLimitException copies and three retry loops were collapsed into this
    /// class on 2026-10-06 (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md §3.2).
    /// A classifier that is wrong by one shape fails silently in production - a 429 that reads
    /// as Fatal is not retried and bounces the guest; a "host" that reads as Conflict loops with
    /// no delay. Every shape the retired classifiers matched is pinned here, with the negative
    /// controls that document what they wrongly matched before.
    ///
    /// The policy is driven synchronously: the clock, the delay and the random source are all
    /// injected, so every retry path runs to completion inside one NUnit call with no PlayerLoop.
    /// </summary>
    [TestFixture]
    public class UgsRequestPolicyTests
    {
        private double _now;
        private List<int> _delays;
        private UgsRequestPolicySettings _settings;

        [SetUp]
        public void SetUp()
        {
            _now = 10_000;
            _delays = new List<int>();
            _settings = new UgsRequestPolicySettings { jitterFloor = 1f }; // deterministic delays unless a test lowers it
            UgsRequestTelemetry.Reset();
            UgsRequestTelemetry.Now = () => _now;
        }

        [TearDown]
        public void TearDown()
        {
            UgsRequestTelemetry.Reset();
            UgsRequestTelemetry.Now = () => UnityEngine.Time.realtimeSinceStartupAsDouble;
        }

        private UgsRequestPolicy NewPolicy(UgsRequestPolicySettings settings = null, int seed = 7) =>
            new UgsRequestPolicy(
                settings ?? _settings,
                clock: () => _now,
                delay: (ms, ct) => { _delays.Add(ms); return UniTask.CompletedTask; },
                random: new Random(seed));

        private static SessionException Session(SessionError error, string message = "session error") =>
            new SessionException(message, error, null);

        private static T Run<T>(UniTask<T> task) => task.GetAwaiter().GetResult();

        /// <summary>A frame named like the SDK type the Benign rule looks for in the stack trace.</summary>
        private static class LobbyPatcher
        {
            public static ArgumentOutOfRangeException Throw()
            {
                try { ApplyPatchesToLobby(); }
                catch (ArgumentOutOfRangeException e) { return e; }
                throw new InvalidOperationException("unreachable");
            }

            private static void ApplyPatchesToLobby() => throw new ArgumentOutOfRangeException("index");
        }

        /// <summary>A frame named like the SDK method the B34 rule looks for in the stack trace.</summary>
        private static class LobbyChannel
        {
            public static ObjectDisposedException Throw()
            {
                try { UnsubscribeAsync(); }
                catch (ObjectDisposedException e) { return e; }
                throw new InvalidOperationException("unreachable");
            }

            // NoInlining: the rule matches the "UnsubscribeAsync" FRAME in the stack trace. Mono may
            // inline a one-line thrower into Throw(), and then the trace names only
            // "LobbyChannel.Throw" - the test failed that way in Unity 6000.3.17f1 (B47 batch,
            // Docs/PartySystem/BUGS.md). The SDK's real UnsubscribeAsync is an async state machine
            // and is never inlined, so this pins the fake to the shape the rule sees in production.
            [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
            private static void UnsubscribeAsync() => throw new ObjectDisposedException("$lobby!!!x");
        }

        private static ObjectDisposedException DisposedElsewhere()
        {
            try { throw new ObjectDisposedException("ours"); }
            catch (ObjectDisposedException e) { return e; }
        }

        #region Classify - structured

        [Test]
        public void Classify_StructuredRateLimit_IsRateLimited() =>
            Assert.AreEqual(UgsFailureClass.RateLimited, UgsRequestPolicy.Classify(Session(SessionError.RateLimitExceeded)));

        [Test]
        public void Classify_RequestFailed429_IsRateLimited() =>
            Assert.AreEqual(UgsFailureClass.RateLimited, UgsRequestPolicy.Classify(new RequestFailedException(429, "throttled")));

        [Test]
        public void Classify_RateLimitWrappedInAggregate_IsRateLimited()
        {
            var wrapped = new AggregateException(Session(SessionError.RateLimitExceeded));
            Assert.AreEqual(UgsFailureClass.RateLimited, UgsRequestPolicy.Classify(wrapped));
        }

        [TestCase(SessionError.SessionNotFound)]
        [TestCase(SessionError.SessionDeleted)]
        [TestCase(SessionError.NotInLobby)]
        [TestCase(SessionError.AllocationNotFound)]
        public void Classify_GoneErrors_AreGone(SessionError error) =>
            Assert.AreEqual(UgsFailureClass.Gone, UgsRequestPolicy.Classify(Session(error)));

        [Test]
        public void Classify_RequestFailed404_IsGone() =>
            Assert.AreEqual(UgsFailureClass.Gone, UgsRequestPolicy.Classify(new RequestFailedException(404, "nope")));

        [TestCase(SessionError.NetworkManagerNotInitialized)]
        [TestCase(SessionError.NetworkManagerStartFailed)]
        [TestCase(SessionError.NetworkSetupFailed)]
        [TestCase(SessionError.SessionConflict)]
        [TestCase(SessionError.LobbyAlreadyExists)]
        public void Classify_ConflictErrors_AreConflict(SessionError error) =>
            Assert.AreEqual(UgsFailureClass.Conflict, UgsRequestPolicy.Classify(Session(error)));

        [TestCase(SessionError.NotAuthorized)]
        [TestCase(SessionError.Forbidden)]
        [TestCase(SessionError.InvalidParameter)]
        [TestCase(SessionError.InvalidOperation)]
        public void Classify_PermissionAndParameterErrors_AreFatal(SessionError error) =>
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(Session(error)));

        [TestCase(401)]
        [TestCase(403)]
        public void Classify_RequestFailedAuth_IsFatal(int code) =>
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(new RequestFailedException(code, "denied")));

        [TestCase(500)]
        [TestCase(503)]
        [TestCase(0)]
        [TestCase(-1)]
        public void Classify_ServerAndNetworkFailures_AreTransient(int code) =>
            Assert.AreEqual(UgsFailureClass.Transient, UgsRequestPolicy.Classify(new RequestFailedException(code, "boom")));

        [Test]
        public void Classify_SocketException_IsTransient() =>
            Assert.AreEqual(UgsFailureClass.Transient, UgsRequestPolicy.Classify(new SocketException()));

        [Test]
        public void LobbyUnsubscribeAfterWireTeardown_MatchesOnlyTheSdkFrame()
        {
            Assert.IsTrue(UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(LobbyChannel.Throw()));
            Assert.IsTrue(UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(new AggregateException(LobbyChannel.Throw())));
            Assert.IsFalse(UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(DisposedElsewhere()));
            Assert.IsFalse(UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(new ObjectDisposedException("never thrown")));
        }

        // ── B31, 2026-12-01: the SDK's own lobby re-read refused with a 429 ──────────────────────────
        // The text is cut from a player log of that day (join3 of the four-player Breakwater run): the
        // exception the SDK logged from LobbyChannel.HandleLobbyChanges, with the frames that repeat
        // at every await removed.
        private const string SdkRereadRefusedInAPlayer =
            "Unity.Services.Lobbies.LobbyServiceException: request_rate_limited ---> " +
            "Unity.Services.Lobbies.Http.HttpException`1[Unity.Services.Lobbies.Models.ErrorStatus]: (429) HTTP/1.1 429 Too Many Requests\n" +
            "  at Unity.Services.Lobbies.Http.ResponseHandler.HandleAsyncResponse (Unity.Services.Lobbies.Http.HttpClientResponse response) [0x00074] in ResponseHandler.cs:114 \n" +
            "  at Unity.Services.Lobbies.Apis.Lobby.LobbyApiClient.GetLobbyAsync (Unity.Services.Lobbies.Lobby.GetLobbyRequest request) [0x001bf] in LobbyApi.cs:433 \n" +
            "   --- End of inner exception stack trace ---\n" +
            "  at Unity.Services.Lobbies.Internal.WrappedLobbyService.ResolveErrorWrapping (Unity.Services.Lobbies.LobbyExceptionReason reason, System.Exception exception) [0x0002e] in WrappedLobbyService.cs:632 \n" +
            "  at Unity.Services.Lobbies.Internal.WrappedLobbyService.GetLobbyAsync (System.String lobbyId) [0x000c8] in WrappedLobbyService.cs:171 \n" +
            "  at Unity.Services.Lobbies.Internal.LobbyChannel.ProcessEvent (Unity.Services.Lobbies.ILobbyChanges nextToProcess, LobbyEventCallbacks callbacks) [0x00135] in LobbyChannel.cs:202 \n" +
            "  at Unity.Services.Lobbies.Internal.LobbyChannel.HandleLobbyChanges (Unity.Services.Lobbies.ILobbyChanges changes, LobbyEventCallbacks callbacks) [0x001f7] in LobbyChannel.cs:165 ";

        // The same failure as the editor's Mono spells an async frame.
        private const string SdkRereadRefusedInTheEditor =
            "Unity.Services.Lobbies.LobbyServiceException: request_rate_limited ---> " +
            "Unity.Services.Lobbies.Http.HttpException`1[T]: (429) HTTP/1.1 429 Too Many Requests\n" +
            "  at Unity.Services.Lobbies.Internal.WrappedLobbyService+<GetLobbyAsync>d__22.MoveNext () [0x000c8] in WrappedLobbyService.cs:171 \n" +
            "  at Unity.Services.Lobbies.Internal.LobbyChannel+<ProcessEvent>d__18.MoveNext () [0x00135] in LobbyChannel.cs:202 ";

        // Negative controls: the SDK's re-read failing for another reason, and a 429 on a read of ours.
        private const string SdkRereadLobbyGone =
            "Unity.Services.Lobbies.LobbyServiceException: lobby not found ---> " +
            "Unity.Services.Lobbies.Http.HttpException`1[Unity.Services.Lobbies.Models.ErrorStatus]: (404) HTTP/1.1 404 Not Found\n" +
            "  at Unity.Services.Lobbies.Internal.WrappedLobbyService.GetLobbyAsync (System.String lobbyId) [0x000c8] in WrappedLobbyService.cs:171 \n" +
            "  at Unity.Services.Lobbies.Internal.LobbyChannel.ProcessEvent (Unity.Services.Lobbies.ILobbyChanges nextToProcess, LobbyEventCallbacks callbacks) [0x00135] in LobbyChannel.cs:202 ";

        // A read of ours answered 404: no LobbyChannel frame, so it stays the caller's to handle and log.
        private const string OurReadLobbyGone =
            "Unity.Services.Lobbies.LobbyServiceException: lobby not found ---> " +
            "Unity.Services.Lobbies.Http.HttpException`1[Unity.Services.Lobbies.Models.ErrorStatus]: (404) HTTP/1.1 404 Not Found\n" +
            "  at Unity.Services.Lobbies.Internal.WrappedLobbyService.GetLobbyAsync (System.String lobbyId) [0x000c8] in WrappedLobbyService.cs:171 \n" +
            "  at CosmicShore.Gameplay.PresenceLobbyService.RefreshAsync () [0x00090] in PresenceLobbyService.cs:66 ";

        // B62: the two lines the SDK logs itself when a lobby's events subscription fails, then throws.
        private const string SdkSubscriptionLostLine =
            "Subscription to lobby events was lost while it was busy trying to subscribe. " +
            "Exception Message: The connection was lost or dropped while attempting to subscribe.";
        private const string SdkEventsConnectFailedLine =
            "Failed to connect to lobby events. Exception Message: There was an error when trying to connect to the " +
            "lobby service for events. Ensure a valid Lobby ID was sent. Error Code[23006].";

        private const string OurReadRefused =
            "Unity.Services.Multiplayer.SessionException: request_rate_limited\n" +
            "  at Unity.Services.Multiplayer.LobbyHandler.RefreshLobbyAsync () [0x000d1] in LobbyHandler.cs:432 \n" +
            "  at CosmicShore.Utility.LobbyReadPacer.RefreshAsync (Unity.Services.Multiplayer.ISession session) [0x00090] in LobbyReadPacer.cs:66 ";

        [Test]
        public void SdkLobbyRereadRateLimited_MatchesOnlyTheSdkEventReadRefusedWith429()
        {
            Assert.IsTrue(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(SdkRereadRefusedInAPlayer));
            Assert.IsTrue(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(SdkRereadRefusedInTheEditor));
            Assert.IsTrue(UgsRequestPolicy.IsSdkLobbyRereadRateLimited("[Multiplayer]: " + SdkRereadRefusedInAPlayer));

            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(SdkRereadLobbyGone), "a lobby that is gone stays an error");
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(OurReadRefused), "a 429 on a read of ours is the policy's to handle");
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(LobbyPatcher.Throw()));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(Session(SessionError.RateLimitExceeded)));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited((string)null));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited((Exception)null));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadRateLimited(string.Empty));
        }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>Stands in for Unity's own handler behind the filter and keeps what reached it.</summary>
        private sealed class RecordingLogHandler : UnityEngine.ILogHandler
        {
            public readonly List<(UnityEngine.LogType type, string text)> Lines = new();
            public readonly List<Exception> Exceptions = new();

            public void LogFormat(UnityEngine.LogType logType, UnityEngine.Object context, string format, params object[] args) =>
                Lines.Add((logType, args is { Length: > 0 } ? string.Format(format, args) : format));

            public void LogException(Exception exception, UnityEngine.Object context) => Exceptions.Add(exception);
        }

        [Test]
        public void LobbyLogFilter_TurnsTheSdkRereadRateLimitIntoOneCountedWarning()
        {
            UgsRequestTelemetry.Reset();
            try
            {
                var shown  = new RecordingLogHandler();
                var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

                // The shape the SDK's Logger produces: Debug.unityLogger.Log(LogType.Exception, "[Multiplayer]", e).
                filter.LogFormat(UnityEngine.LogType.Exception, null, "{0}: {1}", "[Multiplayer]", SdkRereadRefusedInAPlayer);

                Assert.AreEqual(1, shown.Lines.Count, "one line, not the exception's stack");
                Assert.AreEqual(UnityEngine.LogType.Warning, shown.Lines[0].type, "a refused read is a warning, as ours is");
                Assert.AreEqual(BenignLobbyLogFilter.SdkRereadRateLimitedLine, shown.Lines[0].text);
                StringAssert.IsMatch("(?i)rate[- ]limited", shown.Lines[0].text, "the words net_logs.py counts in a console");
                Assert.AreEqual(0, shown.Exceptions.Count);
                Assert.AreEqual(1, UgsRequestTelemetry.Total(UgsRequestCounter.RateLimited), "counted with every other 429");
            }
            finally { UgsRequestTelemetry.Reset(); }
        }

        [Test]
        public void LobbyLogFilter_TurnsTheSdkRereadOfAGoneLobbyIntoOneWarning()
        {
            // B62 (Bug Ledger E-0a427c50aa): a change event queued before we left a lobby, re-read by the SDK
            // after the lobby was deleted. No caller of ours awaits that task.
            var shown  = new RecordingLogHandler();
            var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

            filter.LogFormat(UnityEngine.LogType.Exception, null, "{0}: {1}", "[Multiplayer]", SdkRereadLobbyGone);

            Assert.AreEqual(1, shown.Lines.Count, "one line, not the exception's stack");
            Assert.AreEqual(UnityEngine.LogType.Warning, shown.Lines[0].type);
            Assert.AreEqual(BenignLobbyLogFilter.SdkRereadLobbyGoneLine, shown.Lines[0].text);
            Assert.AreEqual(0, shown.Exceptions.Count);
        }

        [TestCase(SdkSubscriptionLostLine)]
        [TestCase(SdkEventsConnectFailedLine)]
        public void LobbyLogFilter_TurnsTheSdkEventsSubscribeErrorIntoOneWarning(string sdkLine)
        {
            // B62 (E-cd8ad9dbfe, E-dc45515190): the SDK logs this and then throws the same failure to the create
            // or join, which the policy retries. The words stay in the line so a rise in them still shows.
            var shown  = new RecordingLogHandler();
            var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

            filter.LogFormat(UnityEngine.LogType.Error, null, "{0}: {1}", "[Multiplayer]", sdkLine);

            Assert.AreEqual(1, shown.Lines.Count);
            Assert.AreEqual(UnityEngine.LogType.Warning, shown.Lines[0].type);
            StringAssert.StartsWith(BenignLobbyLogFilter.SdkEventsSubscribeFailedPrefix, shown.Lines[0].text);
            StringAssert.Contains(sdkLine, shown.Lines[0].text);
        }

        [Test]
        public void LobbyLogFilter_LeavesEveryOtherErrorAsItWas()
        {
            UgsRequestTelemetry.Reset();
            try
            {
                var shown  = new RecordingLogHandler();
                var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

                // Negative controls: a lobby of OURS not found (no SDK event frame), a 429 of ours, any error.
                filter.LogFormat(UnityEngine.LogType.Exception, null, "{0}: {1}", "[Multiplayer]", OurReadLobbyGone);
                filter.LogFormat(UnityEngine.LogType.Error, null, "{0}", OurReadRefused);
                filter.LogFormat(UnityEngine.LogType.Error, null, "{0}", "[VesselController] something of ours broke");
                // The rule reads errors only: the same words in a plain log line pass through.
                filter.LogFormat(UnityEngine.LogType.Log, null, "{0}", SdkRereadRefusedInAPlayer);
                var ours = new InvalidOperationException("ours");
                filter.LogException(ours, null);

                Assert.AreEqual(4, shown.Lines.Count);
                Assert.AreEqual(UnityEngine.LogType.Exception, shown.Lines[0].type);
                StringAssert.Contains("lobby not found", shown.Lines[0].text);
                Assert.AreEqual(UnityEngine.LogType.Error, shown.Lines[1].type);
                Assert.AreEqual(UnityEngine.LogType.Error, shown.Lines[2].type);
                Assert.AreEqual(UnityEngine.LogType.Log, shown.Lines[3].type);
                Assert.AreEqual(1, shown.Exceptions.Count);
                Assert.AreSame(ours, shown.Exceptions[0]);
                Assert.AreEqual(0, UgsRequestTelemetry.Total(UgsRequestCounter.RateLimited), "nothing here is the SDK's refused re-read");
            }
            finally { UgsRequestTelemetry.Reset(); }
        }

        [Test]
        public void LobbyLogFilter_TurnsVivoxNotSetUpIntoOneWarning()
        {
            var shown  = new RecordingLogHandler();
            var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

            // The shape VivoxLogger.LogException produces: Debug.unityLogger.Log(LogType.Exception, "[Vivox]", e).
            filter.LogFormat(UnityEngine.LogType.Exception, null, "{0}: {1}", "[Vivox]",
                "System.ArgumentException: 'server' is null or empty\r\nParameter name: server");

            Assert.AreEqual(1, shown.Lines.Count);
            Assert.AreEqual(UnityEngine.LogType.Warning, shown.Lines[0].type);
            Assert.AreEqual(BenignLobbyLogFilter.VivoxNotConfiguredLine, shown.Lines[0].text);
            Assert.AreEqual(0, shown.Exceptions.Count);
        }

        [Test]
        public void LobbyLogFilter_LeavesOtherVivoxErrorsAsTheyWere()
        {
            var shown  = new RecordingLogHandler();
            var filter = new BenignLobbyLogFilter.FilteringLogHandler(shown);

            // Negative controls: a set server with an empty domain, another Vivox error, the same words from our code.
            filter.LogFormat(UnityEngine.LogType.Exception, null, "{0}: {1}", "[Vivox]",
                "System.ArgumentException: 'domain' is null or empty\r\nParameter name: domain");
            filter.LogFormat(UnityEngine.LogType.Error, null, "{0}: {1}", "[Vivox]", "LoginAsync: request failed");
            filter.LogFormat(UnityEngine.LogType.Error, null, "{0}",
                "[Ours] System.ArgumentException: 'server' is null or empty");

            Assert.AreEqual(3, shown.Lines.Count);
            Assert.AreEqual(UnityEngine.LogType.Exception, shown.Lines[0].type);
            Assert.AreEqual(UnityEngine.LogType.Error, shown.Lines[1].type);
            Assert.AreEqual(UnityEngine.LogType.Error, shown.Lines[2].type);
        }
#endif

        [Test]
        public void Classify_LobbyPatcherStaleIndex_IsBenign() =>
            Assert.AreEqual(UgsFailureClass.Benign, UgsRequestPolicy.Classify(LobbyPatcher.Throw()));

        [Test]
        public void Classify_ArgumentOutOfRangeElsewhere_IsNotBenign()
        {
            // Negative control for the stack-trace probe: the same exception type thrown from
            // our own code is a bug, not SDK noise.
            ArgumentOutOfRangeException ours;
            try { throw new ArgumentOutOfRangeException("i"); }
            catch (ArgumentOutOfRangeException e) { ours = e; }
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(ours));
        }

        [Test]
        public void Classify_UnknownWithStaleIndexMessage_IsBenign()
        {
            // HostConnectionService's old IsBenignSdkStaleIndexError: SessionError.Unknown wrapping
            // the SDK's moving set of stale-index messages.
            Assert.AreEqual(UgsFailureClass.Benign,
                UgsRequestPolicy.Classify(Session(SessionError.Unknown, "Index was out of range. Must be non-negative")));
            Assert.AreEqual(UgsFailureClass.Benign,
                UgsRequestPolicy.Classify(Session(SessionError.Unknown, "Object reference not set to an instance of an object")));
            Assert.AreEqual(UgsFailureClass.Benign,
                UgsRequestPolicy.Classify(Session(SessionError.Unknown, "something the SDK never typed")));
        }

        [Test]
        public void Classify_UnknownWithFullOrGoneMessage_IsNotBenign()
        {
            Assert.AreEqual(UgsFailureClass.Full, UgsRequestPolicy.Classify(Session(SessionError.Unknown, "lobby is full")));
            Assert.AreEqual(UgsFailureClass.Gone, UgsRequestPolicy.Classify(Session(SessionError.Unknown, "lobby not found")));
            Assert.AreEqual(UgsFailureClass.RateLimited, UgsRequestPolicy.Classify(Session(SessionError.Unknown, "Too Many Requests")));
        }

        [Test]
        public void Classify_RelayJoinIntoADeadHost_IsGone()
        {
            // The four-player test of 2026-10-30: a frozen host's lobby outlived its Relay allocation, and every
            // join into it threw this. The words that say so are on the INNER exception.
            var relay404 = new SessionException("Failed to join allocation", SessionError.Unknown,
                new Exception("Not Found: join code not found"));
            Assert.AreEqual(UgsFailureClass.Gone, UgsRequestPolicy.Classify(relay404));
            Assert.AreEqual(UgsFailureClass.Gone,
                UgsRequestPolicy.Classify(new Exception("Received error message from Relay: allocation ID not found.")));
            Assert.AreEqual(UgsFailureClass.Benign,
                UgsRequestPolicy.Classify(new SessionException("Failed to join allocation", SessionError.Unknown, null)),
                "without the inner words the catch-all stays the stale-index noise it usually is");
        }

        [Test]
        public void Classify_SdkNreInsideSessionException_IsTransient()
        {
            // PartySessionService's old IsTransientSessionException: the SDK's own NRE on a
            // lobby-events subscription, delivered wrapped.
            var wrapped = new SessionException("subscribe failed", SessionError.InvalidOperation, new NullReferenceException());
            Assert.AreEqual(UgsFailureClass.Transient, UgsRequestPolicy.Classify(wrapped));
        }

        [Test]
        public void Classify_BareNre_IsFatal() =>
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(new NullReferenceException()));

        [Test]
        public void Classify_Cancellation_IsCancelled()
        {
            Assert.AreEqual(UgsFailureClass.Cancelled, UgsRequestPolicy.Classify(new OperationCanceledException()));
            Assert.AreEqual(UgsFailureClass.Cancelled, UgsRequestPolicy.Classify(new AggregateException(new OperationCanceledException())));
        }

        [Test]
        public void Classify_Null_IsFatal() =>
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(null));

        #endregion

        #region Classify - message floor

        [Test]
        public void Classify_TooManyRequestsMessage_IsRateLimited() =>
            Assert.AreEqual(UgsFailureClass.RateLimited, UgsRequestPolicy.Classify(new Exception("HTTP 429 Too Many Requests")));

        [Test]
        public void Classify_SessionNotFoundMessage_IsGone() =>
            Assert.AreEqual(UgsFailureClass.Gone, UgsRequestPolicy.Classify(new Exception("The session was not found")));

        [Test]
        public void Classify_NotFoundWithoutSessionWord_IsFatal() =>
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(new Exception("texture not found")));

        [TestCase("Error Code[23006] - Failed to subscribe to lobby service for events")]
        [TestCase("Index was out of range")]
        [TestCase("Object reference not set to an instance of an object")]
        [TestCase("provide a valid Lobby ID")]
        public void Classify_RetiredTransientProbes_AreTransient(string message) =>
            Assert.AreEqual(UgsFailureClass.Transient, UgsRequestPolicy.Classify(new Exception(message)));

        // B62: the events subscription of a create or join dropped. It was Fatal (never retried) when it
        // reached us unconverted, because neither its reason nor its words were known.
        [TestCase(Unity.Services.Lobbies.LobbyExceptionReason.SubscriptionToLobbyLostWhileBusy,
                  "The connection was lost or dropped while attempting to subscribe.")]
        [TestCase(Unity.Services.Lobbies.LobbyExceptionReason.LobbyEventServiceConnectionError,
                  "There was an error when trying to connect to the lobby service for events.")]
        public void Classify_LobbyEventsSubscriptionFailure_IsTransient(Unity.Services.Lobbies.LobbyExceptionReason reason, string message)
        {
            Assert.AreEqual(UgsFailureClass.Transient,
                UgsRequestPolicy.Classify(new Unity.Services.Lobbies.LobbyServiceException(reason, message)));
            // The same words with the type lost (wrapped by a layer in between) are read the same way.
            Assert.AreEqual(UgsFailureClass.Transient, UgsRequestPolicy.Classify(new Exception(message)));
        }

        [Test]
        public void SdkLobbyRereadLobbyGone_MatchesOnlyTheSdkEventReadOfAGoneLobby()
        {
            Assert.IsTrue(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(SdkRereadLobbyGone));
            Assert.IsTrue(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone("[Multiplayer]: " + SdkRereadLobbyGone));

            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(OurReadLobbyGone), "a 404 on a read of ours is the caller's to handle");
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(SdkRereadRefusedInAPlayer), "a 429 is counted, by its own rule");
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone((string)null));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyRereadLobbyGone((Exception)null));
            Assert.IsFalse(UgsRequestPolicy.IsSdkLobbyEventsSubscribeFailedLine("[HostConnectionService] something of ours broke"));
        }

        [Test]
        public void Classify_NetworkManagerMessage_IsConflict() =>
            Assert.AreEqual(UgsFailureClass.Conflict,
                UgsRequestPolicy.Classify(new InvalidOperationException("NetworkManager is already listening")));

        [Test]
        public void Classify_BareHostWord_IsNotConflict()
        {
            // Negative control for the retired IsHostConflictException, which matched any message
            // containing "host" and retried it twice with no back-off.
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(new Exception("the host left the match")));
        }

        [Test]
        public void Classify_FullMessage_IsFull() =>
            Assert.AreEqual(UgsFailureClass.Full, UgsRequestPolicy.Classify(new Exception("Lobby is full")));

        [Test]
        public void IsRetryable_Table()
        {
            Assert.IsTrue(UgsRequestPolicy.IsRetryable(UgsFailureClass.Benign));
            Assert.IsTrue(UgsRequestPolicy.IsRetryable(UgsFailureClass.RateLimited));
            Assert.IsTrue(UgsRequestPolicy.IsRetryable(UgsFailureClass.Transient));
            Assert.IsTrue(UgsRequestPolicy.IsRetryable(UgsFailureClass.Conflict));
            Assert.IsFalse(UgsRequestPolicy.IsRetryable(UgsFailureClass.Full));
            Assert.IsFalse(UgsRequestPolicy.IsRetryable(UgsFailureClass.Gone));
            Assert.IsFalse(UgsRequestPolicy.IsRetryable(UgsFailureClass.Cancelled));
            Assert.IsFalse(UgsRequestPolicy.IsRetryable(UgsFailureClass.Fatal));
        }

        #endregion

        #region Back-off

        [Test]
        public void ComputeDelay_RateLimited_DoublesUpToCap()
        {
            var policy = NewPolicy();
            Assert.AreEqual(1000, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 0));
            Assert.AreEqual(2000, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 1));
            Assert.AreEqual(4000, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 2));
            Assert.AreEqual(8000, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 3));
            Assert.AreEqual(8000, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 10), "capped");
        }

        [Test]
        public void ComputeDelay_Transient_UsesItsOwnCurve()
        {
            var policy = NewPolicy();
            Assert.AreEqual(500,  policy.ComputeDelayMs(UgsFailureClass.Transient, 0));
            Assert.AreEqual(1000, policy.ComputeDelayMs(UgsFailureClass.Transient, 1));
            Assert.AreEqual(4000, policy.ComputeDelayMs(UgsFailureClass.Transient, 9), "capped");
            Assert.AreEqual(500,  policy.ComputeDelayMs(UgsFailureClass.Benign, 0), "Benign rides the Transient curve");
        }

        [Test]
        public void ComputeDelay_Conflict_IsFlat()
        {
            var policy = NewPolicy();
            Assert.AreEqual(250, policy.ComputeDelayMs(UgsFailureClass.Conflict, 0));
            Assert.AreEqual(250, policy.ComputeDelayMs(UgsFailureClass.Conflict, 5));
        }

        [Test]
        public void ComputeDelay_Jitter_StaysBetweenFloorAndFull()
        {
            var settings = new UgsRequestPolicySettings { jitterFloor = 0.5f };
            var policy = NewPolicy(settings, seed: 1234);
            int min = int.MaxValue, max = int.MinValue;
            for (int i = 0; i < 500; i++)
            {
                int d = policy.ComputeDelayMs(UgsFailureClass.RateLimited, 2); // full = 4000
                min = Math.Min(min, d);
                max = Math.Max(max, d);
                Assert.That(d, Is.InRange(2000, 4000));
            }
            Assert.Less(min, 2600, "jitter must actually spread downward");
            Assert.Greater(max, 3400, "jitter must actually reach toward the full delay");
        }

        [Test]
        public void ComputeDelay_ZeroBase_IsZero()
        {
            var policy = NewPolicy(new UgsRequestPolicySettings { rateLimitBaseDelayMs = 0, jitterFloor = 1f });
            Assert.AreEqual(0, policy.ComputeDelayMs(UgsFailureClass.RateLimited, 3));
        }

        #endregion

        #region ExecuteAsync - retry behaviour

        [Test]
        public void Execute_SuccessFirstTry_NoDelayOneRequest()
        {
            var policy = NewPolicy();
            int calls = 0;
            int result = Run(policy.ExecuteAsync("t:ok", () => { calls++; return UniTask.FromResult(42); }));
            Assert.AreEqual(42, result);
            Assert.AreEqual(1, calls);
            Assert.IsEmpty(_delays);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Requests));
            Assert.AreEqual(0, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Retries));
        }

        [Test]
        public void Execute_RateLimitedTwiceThenOk_RetriesWithRateLimitCurve()
        {
            var policy = NewPolicy();
            int calls = 0;
            int result = Run(policy.ExecuteAsync("t:429", () =>
            {
                calls++;
                if (calls <= 2) throw Session(SessionError.RateLimitExceeded);
                return UniTask.FromResult(7);
            }));
            Assert.AreEqual(7, result);
            Assert.AreEqual(3, calls);
            CollectionAssert.AreEqual(new[] { 1000, 2000 }, _delays);
            Assert.AreEqual(2, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Retries));
            Assert.AreEqual(2, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.RateLimited));
            Assert.AreEqual(3, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Requests));
        }

        [Test]
        public void Execute_ExhaustsRetries_ThrowsTheRealException()
        {
            var policy = NewPolicy();
            int calls = 0;
            var ex = Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:exhaust", () => { calls++; throw Session(SessionError.RateLimitExceeded, "still 429"); })));
            Assert.AreEqual(SessionError.RateLimitExceeded, ex.Error);
            Assert.AreEqual(_settings.maxRetries + 1, calls, "first attempt + maxRetries");
            Assert.AreEqual(_settings.maxRetries, _delays.Count);
        }

        [Test]
        public void Execute_TransientFailure_UsesTransientCurve()
        {
            var policy = NewPolicy();
            int calls = 0;
            Run(policy.ExecuteAsync("t:5xx", () =>
            {
                calls++;
                if (calls == 1) throw new RequestFailedException(503, "unavailable");
                return UniTask.FromResult(true);
            }));
            CollectionAssert.AreEqual(new[] { 500 }, _delays);
        }

        [Test]
        public void Execute_BenignFailure_IsRetriedAtAOneShotSite()
        {
            // A stale-index fault that the refresh loop ignores is still worth one more try when
            // the caller is about to spend the result.
            var policy = NewPolicy();
            int calls = 0;
            Run(policy.ExecuteAsync("t:benign", () =>
            {
                calls++;
                if (calls == 1) throw Session(SessionError.Unknown, "Index was out of range");
                return UniTask.FromResult(true);
            }));
            Assert.AreEqual(2, calls);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Benign));
        }

        [TestCase(SessionError.SessionNotFound)]
        [TestCase(SessionError.Forbidden)]
        public void Execute_GoneAndFatal_AreNotRetried(SessionError error)
        {
            var policy = NewPolicy();
            int calls = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:noretry", () => { calls++; throw Session(error); })));
            Assert.AreEqual(1, calls);
            Assert.IsEmpty(_delays);
        }

        [Test]
        public void Execute_FullIsNotRetried()
        {
            var policy = NewPolicy();
            int calls = 0;
            Assert.Throws<InvalidOperationException>(() =>
                Run(policy.ExecuteAsync<int>("t:full", () => { calls++; throw new InvalidOperationException("Lobby is full"); })));
            Assert.AreEqual(1, calls);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Full));
        }

        [Test]
        public void Execute_Cancellation_PropagatesWithoutRetry()
        {
            var policy = NewPolicy();
            int calls = 0;
            Assert.Throws<OperationCanceledException>(() =>
                Run(policy.ExecuteAsync<int>("t:cancel", () => { calls++; throw new OperationCanceledException(); })));
            Assert.AreEqual(1, calls);
            Assert.IsEmpty(_delays);
            Assert.AreEqual(0, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Fatal), "a cancel is not a fault");
        }

        [Test]
        public void Execute_AlreadyCancelledToken_DoesNotCall()
        {
            var policy = NewPolicy();
            using var cts = new CancellationTokenSource();
            cts.Cancel();
            int calls = 0;
            Assert.Throws<OperationCanceledException>(() =>
                Run(policy.ExecuteAsync("t:pre-cancelled", () => { calls++; return UniTask.FromResult(1); }, cts.Token)));
            Assert.AreEqual(0, calls);
        }

        [Test]
        public void Execute_Conflict_RetriesExactlyOnce()
        {
            var policy = NewPolicy();
            int calls = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:conflict", () => { calls++; throw Session(SessionError.NetworkManagerStartFailed); })));
            Assert.AreEqual(2, calls, "one retry regardless of maxRetries");
            CollectionAssert.AreEqual(new[] { 250 }, _delays);
        }

        [Test]
        public void Execute_AlreadyAMember_IsNotRetried()
        {
            // B40: the lobby lists us until someone removes us, so the Conflict retry was a second refused join
            // request. StaleLobbyMembership retries it after the removal; the policy throws it at once.
            var policy = NewPolicy();
            int calls = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:member", () =>
                {
                    calls++;
                    throw Session(SessionError.SessionConflict, "[Error: SessionConflict] [Message: player is already a member of the lobby]");
                })));
            Assert.AreEqual(1, calls);
            Assert.IsEmpty(_delays);
            Assert.AreEqual(UgsFailureClass.Conflict,
                UgsRequestPolicy.Classify(Session(SessionError.SessionConflict, "player is already a member of the lobby")),
                "still a Conflict for every reader of the class; only the retry is withheld");
        }

        [Test]
        public void Execute_ZeroMaxRetries_ThrowsOnFirstFailure()
        {
            var policy = NewPolicy(new UgsRequestPolicySettings { maxRetries = 0, jitterFloor = 1f });
            int calls = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:zero", () => { calls++; throw Session(SessionError.RateLimitExceeded); })));
            Assert.AreEqual(1, calls);
        }

        [Test]
        public void Execute_NullCall_Throws()
        {
            var policy = NewPolicy();
            Assert.Throws<ArgumentNullException>(() => policy.ExecuteAsync<int>("t:null", null));
        }

        [Test]
        public void Execute_ResultlessForm_RetriesToo()
        {
            var policy = NewPolicy();
            int calls = 0;
            policy.ExecuteAsync("t:void", () =>
            {
                calls++;
                if (calls == 1) throw Session(SessionError.RateLimitExceeded);
                return UniTask.CompletedTask;
            }).GetAwaiter().GetResult();
            Assert.AreEqual(2, calls);
            CollectionAssert.AreEqual(new[] { 1000 }, _delays);
        }

        #endregion

        #region ExecuteAsync - budget

        [Test]
        public void Budget_SpentBudget_StopsRetryingUntilTheWindowRolls()
        {
            var settings = new UgsRequestPolicySettings { retryBudgetPerMinute = 2, jitterFloor = 1f };
            var policy = NewPolicy(settings);

            // Two retries spend the budget (third call succeeds).
            int calls = 0;
            Run(policy.ExecuteAsync("t:budget-1", () =>
            {
                calls++;
                if (calls <= 2) throw Session(SessionError.RateLimitExceeded);
                return UniTask.FromResult(1);
            }));
            Assert.AreEqual(2, policy.RetriesInBudgetWindow);

            // Budget spent: the next failure is thrown on its first occurrence.
            int calls2 = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:budget-2", () => { calls2++; throw Session(SessionError.RateLimitExceeded); })));
            Assert.AreEqual(1, calls2);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.BudgetExhausted));

            // Roll the window: retries are allowed again.
            _now += UgsRequestPolicy.BudgetWindowSeconds + 1;
            Assert.AreEqual(0, policy.RetriesInBudgetWindow);
            int calls3 = 0;
            Run(policy.ExecuteAsync("t:budget-3", () =>
            {
                calls3++;
                if (calls3 == 1) throw Session(SessionError.RateLimitExceeded);
                return UniTask.FromResult(1);
            }));
            Assert.AreEqual(2, calls3);
        }

        [Test]
        public void Budget_Zero_DisablesRetries()
        {
            var policy = NewPolicy(new UgsRequestPolicySettings { retryBudgetPerMinute = 0, jitterFloor = 1f });
            int calls = 0;
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("t:nobudget", () => { calls++; throw Session(SessionError.RateLimitExceeded); })));
            Assert.AreEqual(1, calls);
        }

        #endregion

        #region ExecuteAsync - single-flight

        [Test]
        public void SingleFlight_SameKeyWhilePending_CoalescesIntoOneCall()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            int calls = 0;

            var first  = policy.ExecuteAsync("party:create", () => { calls++; return gate.Task; });
            var second = policy.ExecuteAsync("party:create", () => { calls++; return gate.Task; });

            Assert.AreEqual(1, calls, "the second caller must not issue a second request");
            Assert.AreEqual(1, policy.InFlightCount);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Coalesced));

            gate.TrySetResult(99);
            Assert.AreEqual(99, Run(first));
            Assert.AreEqual(99, Run(second));
            Assert.AreEqual(0, policy.InFlightCount, "the key must drain once the call completes");
        }

        private static async UniTask<int> Consume(UniTask<int> task) => await task;

        [Test]
        public void SingleFlight_TwoConsumersAwaitingWhilePending_BothComplete()
        {
            // The case a Preserve()d UniTask cannot serve: both callers AWAIT the shared operation
            // before it completes. A memoized UniTask forwards the second awaiter to the
            // one-continuation core and throws; the completion source behind each key must not.
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            int calls = 0;
            var a = Consume(policy.ExecuteAsync("party:create", () => { calls++; return gate.Task; }));
            var b = Consume(policy.ExecuteAsync("party:create", () => { calls++; return gate.Task; }));
            Assert.AreEqual(1, calls);
            Assert.AreEqual(UniTaskStatus.Pending, a.Status);
            Assert.AreEqual(UniTaskStatus.Pending, b.Status);
            gate.TrySetResult(5);
            Assert.AreEqual(5, Run(a));
            Assert.AreEqual(5, Run(b));
            Assert.AreEqual(0, policy.InFlightCount);
        }

        [Test]
        public void SingleFlight_AwaiterSeesTheRealException()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            var a = Consume(policy.ExecuteAsync("party:join:Z", () => gate.Task));
            gate.TrySetException(new SessionException("gone", SessionError.SessionNotFound, null));
            var ex = Assert.Throws<SessionException>(() => Run(a));
            Assert.AreEqual(SessionError.SessionNotFound, ex.Error);
            Assert.AreEqual(0, policy.InFlightCount);
        }

        [Test]
        public void SingleFlight_DifferentKeys_DoNotCoalesce()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            int calls = 0;
            var a = policy.ExecuteAsync("party:join:A", () => { calls++; return gate.Task; });
            var b = policy.ExecuteAsync("party:join:B", () => { calls++; return gate.Task; });
            Assert.AreEqual(2, calls);
            Assert.AreEqual(2, policy.InFlightCount);
            gate.TrySetResult(1);
            Run(a); Run(b);
            Assert.AreEqual(0, policy.InFlightCount);
        }

        [Test]
        public void SingleFlight_NullKey_NeverCoalesces()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            int calls = 0;
            var a = policy.ExecuteAsync(null, () => { calls++; return gate.Task; });
            var b = policy.ExecuteAsync(null, () => { calls++; return gate.Task; });
            Assert.AreEqual(2, calls);
            Assert.AreEqual(0, policy.InFlightCount);
            gate.TrySetResult(1);
            Run(a); Run(b);
        }

        [Test]
        public void SingleFlight_SynchronousCompletion_LeavesNoKeyBehind()
        {
            // Regression guard for the stale-key hazard: a call that completes before ExecuteAsync
            // returns has already run its finally, so it must not be registered afterwards.
            var policy = NewPolicy();
            Run(policy.ExecuteAsync("party:create", () => UniTask.FromResult(1)));
            Assert.AreEqual(0, policy.InFlightCount);
            int calls = 0;
            Run(policy.ExecuteAsync("party:create", () => { calls++; return UniTask.FromResult(2); }));
            Assert.AreEqual(1, calls, "a stale key would have returned the first (completed) task and skipped this call");
        }

        [Test]
        public void SingleFlight_FailedCall_DrainsTheKey()
        {
            var policy = NewPolicy();
            Assert.Throws<SessionException>(() =>
                Run(policy.ExecuteAsync<int>("party:join:X", () => throw Session(SessionError.SessionNotFound))));
            Assert.AreEqual(0, policy.InFlightCount);
        }

        #endregion

        #region Defaults

        [Test]
        public void NullSettings_TakeDefaults()
        {
            var policy = new UgsRequestPolicy(null, clock: () => _now, delay: (ms, ct) => UniTask.CompletedTask, random: new Random(1));
            Assert.AreEqual(3, policy.Settings.maxRetries);
            Assert.AreEqual(1000, policy.Settings.rateLimitBaseDelayMs);
            Assert.AreEqual(8000, policy.Settings.rateLimitMaxDelayMs);
            Assert.AreEqual(500, policy.Settings.transientBaseDelayMs);
            Assert.AreEqual(4000, policy.Settings.transientMaxDelayMs);
            Assert.AreEqual(250, policy.Settings.conflictDelayMs);
            Assert.AreEqual(0.5f, policy.Settings.jitterFloor);
            Assert.AreEqual(10, policy.Settings.retryBudgetPerMinute);
        }

        #endregion

        // ─────────────────────────────────────────────────────────────────────
        // The time limit (WithDeadlineAsync) - B51, 2026-12-01: three simultaneous party joins
        // never answered and nothing failed, so nothing recovered for 5.5 minutes.
        // The injected delay completes at once, so "the limit passed" is the default here;
        // PendingDelayPolicy holds the timer open for the cases where the call answers first.
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>A policy whose delay stays pending until its token is cancelled; says whether that happened.</summary>
        private UgsRequestPolicy PendingDelayPolicy(Action onTimerCancelled) =>
            new UgsRequestPolicy(
                _settings,
                clock: () => _now,
                delay: (ms, ct) =>
                {
                    _delays.Add(ms);
                    var never = new UniTaskCompletionSource();
                    ct.Register(() => { onTimerCancelled?.Invoke(); never.TrySetCanceled(ct); });
                    return never.Task;
                },
                random: new Random(7));

        [Test]
        public void Deadline_AnswerAtOnce_ReturnsIt_AndStartsNoTimer()
        {
            var policy = NewPolicy();
            Assert.AreEqual(5, Run(policy.WithDeadlineAsync("party:join:x", () => UniTask.FromResult(5), 30_000)));
            Assert.IsEmpty(_delays, "a call that answers synchronously never arms the limit");
        }

        [Test]
        public void Deadline_AnswerBeforeTheLimit_ReturnsIt_AndCancelsTheTimer()
        {
            bool timerCancelled = false;
            var policy = PendingDelayPolicy(() => timerCancelled = true);
            var gate = new UniTaskCompletionSource<int>();
            int late = -1;
            var task = policy.WithDeadlineAsync("party:join:x", () => gate.Task, 30_000, r => late = r);
            Assert.AreEqual(UniTaskStatus.Pending, task.Status);
            CollectionAssert.AreEqual(new[] { 30_000 }, _delays);
            gate.TrySetResult(7);
            Assert.AreEqual(7, Run(task));
            Assert.IsTrue(timerCancelled, "the limit is disarmed once the call has answered");
            Assert.AreEqual(-1, late, "an answer in time is a result, never a late one");
        }

        [Test]
        public void Deadline_NoAnswer_FailsTimedOut_AndALateResultIsHandedBackToUndo()
        {
            var policy = NewPolicy(); // its delay completes at once: the limit has passed
            var gate = new UniTaskCompletionSource<int>();
            int late = -1;
            var task = policy.WithDeadlineAsync("party:join:x", () => gate.Task, 30_000, r => late = r);
            var ex = Assert.Throws<UgsCallTimedOutException>(() => Run(task));
            StringAssert.Contains("party:join:x", ex.Message);
            Assert.AreEqual(-1, late);
            gate.TrySetResult(9); // the SDK answers after all
            Assert.AreEqual(9, late, "the session nobody holds goes to the undo callback");
        }

        [Test]
        public void Deadline_NoAnswer_ThenALateFailure_IsDropped()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            bool lateCalled = false;
            var task = policy.WithDeadlineAsync("party:join:x", () => gate.Task, 30_000, _ => lateCalled = true);
            Assert.Throws<UgsCallTimedOutException>(() => Run(task));
            Assert.DoesNotThrow(() => gate.TrySetException(new InvalidOperationException("relay never answered")));
            Assert.IsFalse(lateCalled);
        }

        [Test]
        public void Deadline_FailureBeforeTheLimit_IsTheCallsOwnException()
        {
            var policy = PendingDelayPolicy(null);
            var gate = new UniTaskCompletionSource<int>();
            var task = policy.WithDeadlineAsync("party:join:x", () => gate.Task, 30_000);
            gate.TrySetException(Session(SessionError.SessionNotFound, "lobby not found"));
            Assert.Throws<SessionException>(() => Run(task));
        }

        [Test]
        public void Deadline_ZeroOrLess_IsNoLimit()
        {
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            var task = policy.WithDeadlineAsync("party:join:x", () => gate.Task, 0);
            Assert.AreEqual(UniTaskStatus.Pending, task.Status, "with no limit the instant delay must not fail the call");
            Assert.IsEmpty(_delays);
            gate.TrySetResult(3);
            Assert.AreEqual(3, Run(task));
        }

        [Test]
        public void Deadline_TimedOut_IsFatal_SoThePolicyNeverRetriesIt()
        {
            Assert.AreEqual(UgsFailureClass.Fatal, UgsRequestPolicy.Classify(new UgsCallTimedOutException("party:join:x", 30_000)));
            Assert.IsFalse(UgsRequestPolicy.IsRetryable(UgsFailureClass.Fatal));

            // The shape PartySessionService.JoinByIdAsync uses: the limit INSIDE the policy's delegate.
            var policy = NewPolicy();
            var gate = new UniTaskCompletionSource<int>();
            int attempts = 0;
            var task = policy.ExecuteAsync("party:join:x",
                () => policy.WithDeadlineAsync("party:join:x", () => { attempts++; return gate.Task; }, 30_000));
            Assert.Throws<UgsCallTimedOutException>(() => Run(task));
            Assert.AreEqual(1, attempts, "a second join would run beside the one still pending in the SDK");
            CollectionAssert.AreEqual(new[] { 30_000 }, _delays, "the only wait is the limit itself: no back-off, no retry");
            Assert.AreEqual(0, policy.InFlightCount, "the key is free for the next join");
        }

        [Test]
        public void Deadline_JoinLimit_DefaultsToThirtySeconds()
        {
            Assert.AreEqual(30, new UgsRequestPolicySettings().joinTimeoutSeconds);
        }
    }

    /// <summary>
    /// UgsRequestTelemetry Tests - the rolling counters the Phase 1 acceptance numbers are read from.
    /// </summary>
    [TestFixture]
    public class UgsRequestTelemetryTests
    {
        private double _now;

        [SetUp]
        public void SetUp()
        {
            _now = 500;
            UgsRequestTelemetry.Reset();
            UgsRequestTelemetry.Now = () => _now;
        }

        [TearDown]
        public void TearDown()
        {
            UgsRequestTelemetry.Reset();
            UgsRequestTelemetry.Now = () => UnityEngine.Time.realtimeSinceStartupAsDouble;
        }

        [Test]
        public void Count_IsVisibleInWindowAndTotal()
        {
            UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited);
            UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited);
            Assert.AreEqual(2, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.RateLimited));
            Assert.AreEqual(2, UgsRequestTelemetry.Total(UgsRequestCounter.RateLimited));
            Assert.AreEqual(0, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Retries));
        }

        [Test]
        public void Window_PrunesAfterSixtySeconds_TotalDoesNot()
        {
            UgsRequestTelemetry.Count(UgsRequestCounter.Requests);
            _now += 30;
            UgsRequestTelemetry.Count(UgsRequestCounter.Requests);
            Assert.AreEqual(2, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Requests));
            _now += 31; // first sample is now 61 s old
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Requests));
            _now += 60;
            Assert.AreEqual(0, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Requests));
            Assert.AreEqual(2, UgsRequestTelemetry.Total(UgsRequestCounter.Requests));
        }

        [Test]
        public void CountFailure_MapsEveryFaultClass_NotCancelled()
        {
            UgsRequestTelemetry.CountFailure(UgsFailureClass.RateLimited);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Transient);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Benign);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Conflict);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Full);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Gone);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Fatal);
            UgsRequestTelemetry.CountFailure(UgsFailureClass.Cancelled);
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.RateLimited));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Transient));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Benign));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Conflict));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Full));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Gone));
            Assert.AreEqual(1, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Fatal));
            Assert.AreEqual(7, UgsRequestTelemetry.Total(UgsRequestCounter.RateLimited)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Transient)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Benign)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Conflict)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Full)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Gone)
                             + UgsRequestTelemetry.Total(UgsRequestCounter.Fatal), "Cancelled is deliberately uncounted");
        }

        [Test]
        public void Describe_CarriesEveryHeadlineFigure()
        {
            UgsRequestTelemetry.Count(UgsRequestCounter.Requests);
            UgsRequestTelemetry.Count(UgsRequestCounter.LobbyReads);
            UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited);
            UgsRequestTelemetry.Count(UgsRequestCounter.PresenceForceReset);
            UgsRequestTelemetry.Count(UgsRequestCounter.OfflineFallback);
            string s = UgsRequestTelemetry.Describe();
            StringAssert.Contains("req/min=1", s);
            StringAssert.Contains("reads/min=1", s);
            StringAssert.Contains("429/min=1", s);
            StringAssert.Contains("reset=1", s);
            StringAssert.Contains("offline=1", s);
        }

        [Test]
        public void Reset_ClearsWindowsAndTotals()
        {
            UgsRequestTelemetry.Count(UgsRequestCounter.Gone);
            UgsRequestTelemetry.Reset();
            Assert.AreEqual(0, UgsRequestTelemetry.InLastMinute(UgsRequestCounter.Gone));
            Assert.AreEqual(0, UgsRequestTelemetry.Total(UgsRequestCounter.Gone));
        }
    }
}
#endif
