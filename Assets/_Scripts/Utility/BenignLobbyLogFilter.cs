#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Threading;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Decides what the console shows for the three things the UGS Lobby SDK logs from its own event
    /// task (<c>LobbyChannel</c>), where no await of ours can catch them:
    /// <list type="bullet">
    /// <item>the benign <see cref="ArgumentOutOfRangeException"/> from
    /// <c>LobbyPatcher.ApplyPatchesToLobby</c> when a WebSocket "lobby changed" delta references a stale
    /// player/data index: dropped;</item>
    /// <item>the <see cref="ObjectDisposedException"/> from <c>LobbyChannel.UnsubscribeAsync</c> after
    /// Play stopped (B34): dropped;</item>
    /// <item>the SDK's own lobby re-read refused with HTTP 429 (B31, 2026-12-01): counted as a rate
    /// limit and shown as ONE warning line. It is the same recoverable failure a refused read of ours
    /// logs as a warning, and as an exception it opened the development build's error console over
    /// half the screen with one failure's 700-line async stack.</item>
    /// <item>the SDK's own re-read of a lobby that is gone (404 "lobby not found", B62), queued before
    /// we left that lobby or its host deleted it: ONE warning line. Our own next read finds a lobby
    /// that vanished under us and recovers;</item>
    /// <item>the two error lines the SDK writes when a lobby's events subscription fails, just before
    /// it throws the same failure to the create or join that asked (B62): ONE warning line each. The
    /// thrown copy is retried by the policy, and a caller that gives up logs its own error.</item>
    /// </list>
    /// It also reads one line of the Vivox package's: the <see cref="ArgumentException"/>
    /// "'server' is null or empty" it logs inside <c>UnityServices.InitializeAsync</c> on a machine whose
    /// Vivox project settings are empty (bug ledger E-ca127debd0). Nothing failed: Vivox is not set up
    /// there, and only the Port's faction messages use it. Shown as ONE warning that says so.
    ///
    /// The SDK reaches Unity through the <c>LogFormat</c> route
    /// (Debug.LogError / unityLogger.Log(LogType.Exception, e)) - NOT <c>LogException</c> - so we
    /// decorate Unity's global <see cref="ILogHandler"/> and apply the rules on both overrides;
    /// every other log is forwarded to the original handler verbatim.
    ///
    /// Editor / Development only - the dropped errors have only been observed in the Editor, the error
    /// console exists only in a development build, and the release behaviour of the handler swap is
    /// untested. In a release build the SDK's 429 stays in the player log as the SDK wrote it.
    /// </summary>
    public static class BenignLobbyLogFilter
    {
        /// <summary>
        /// The line shown for the SDK's own refused lobby re-read. "Rate-limited" is the word
        /// <c>Tools/Build/net_logs.py</c> counts in a test's console.
        /// </summary>
        internal const string SdkRereadRateLimitedLine =
            "[Lobby SDK] Rate-limited (HTTP 429) on the SDK's own lobby re-read after a change event " +
            "(LobbyChannel.ProcessEvent). The SDK dropped that one event; the next lobby read brings the lobby " +
            "up to date. No request of ours was refused.";

<<<<<<< HEAD
        /// <summary>The line shown for the SDK's own re-read of a lobby that no longer exists (B62).</summary>
        internal const string SdkRereadLobbyGoneLine =
            "[Lobby SDK] The SDK's own lobby re-read after a change event found the lobby gone (HTTP 404, " +
            "LobbyChannel). The event was queued before we left that lobby or its host deleted it. " +
            "No request of ours failed.";

        /// <summary>The prefix of the line shown for the SDK's own "events subscription failed" error (B62).</summary>
        internal const string SdkEventsSubscribeFailedPrefix =
            "[Lobby SDK] A lobby's events subscription failed; the create or join that asked for it gets " +
            "the same failure and is retried. The SDK said: ";
=======
        /// <summary>The line shown in place of the Vivox package's "'server' is null or empty" exception.</summary>
        internal const string VivoxNotConfiguredLine =
            "[Vivox] Not set up on this machine: Edit > Project Settings > Services > Vivox holds no server, " +
            "so faction messages in the Port stay offline. Nothing else uses Vivox. To switch it on: " +
            "Tools/UGS/README.md, \"Switching on faction messages (Vivox)\".";

        /// <summary>
        /// True for the one line the Vivox package logs when its project settings are empty
        /// (<c>VivoxServiceInternal</c>'s constructor, under the package's "[Vivox]" tag). An empty domain or
        /// issuer beside a set server is a real misconfiguration and is not matched.
        /// </summary>
        internal static bool IsVivoxNotConfigured(string rendered) =>
            rendered != null
            && rendered.StartsWith("[Vivox]", StringComparison.Ordinal)
            && rendered.Contains("ArgumentException")
            && rendered.Contains("'server' is null or empty");
>>>>>>> origin/bleeding-edge

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void Install()
        {
            // Idempotent: never wrap our own wrapper (guards Editor re-inits / repeated calls).
            if (Debug.unityLogger.logHandler is FilteringLogHandler) return;

            Debug.unityLogger.logHandler = new FilteringLogHandler(Debug.unityLogger.logHandler);
            CSDebug.LogVerbose(CSLogChannel.Party, "[BenignLobbyLogFilter] Installed - suppressing the benign LobbyPatcher ArgumentOutOfRangeException.");
        }

        /// <summary>Internal, not private, so the edit-mode tests can wrap a recording handler.</summary>
        internal sealed class FilteringLogHandler : ILogHandler
        {
            private readonly ILogHandler _inner;

            // UgsRequestTelemetry is main-thread only (its clock is Unity's). The handler is built on the
            // main thread (BeforeSceneLoad), and a log from any other thread is reported but not counted.
            private readonly int _mainThreadId;

            public FilteringLogHandler(ILogHandler inner)
            {
                _inner        = inner;
                _mainThreadId = Thread.CurrentThread.ManagedThreadId;
            }

            public void LogException(Exception exception, UnityEngine.Object context)
            {
                if (UgsRequestPolicy.IsLobbyPatcherStaleIndex(exception)) return;
                // B34: the SDK resetting a lobby whose subscription Wire disposed when Play stopped.
                if (UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(exception)) return;
                if (UgsRequestPolicy.IsSdkLobbyRereadRateLimited(exception))
                {
                    ReportSdkRereadRateLimited(context);
                    return;
                }
                if (UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(exception))
                {
                    _inner.LogFormat(LogType.Warning, context, "{0}", SdkRereadLobbyGoneLine);
                    return;
                }
                _inner.LogException(exception, context);
            }

            public void LogFormat(LogType logType, UnityEngine.Object context, string format, params object[] args)
            {
                // The Lobby SDK surfaces its exceptions through this route - via
                // Debug.LogError / unityLogger.Log(LogType.Exception, e) - not LogException.
                if (logType == LogType.Exception || logType == LogType.Error)
                {
                    if (IsBenignLobbyPatcherLogFormat(format, args)) return;
                    if (IsSdkRereadRateLimitedLogFormat(format, args))
                    {
                        ReportSdkRereadRateLimited(context);
                        return;
                    }
<<<<<<< HEAD
                    // B62. Rendered once: both rules read the same text.
                    string rendered = Render(format, args);
                    if (IsSdkRereadLobbyGone(rendered, args))
                    {
                        _inner.LogFormat(LogType.Warning, context, "{0}", SdkRereadLobbyGoneLine);
                        return;
                    }
                    if (UgsRequestPolicy.IsSdkLobbyEventsSubscribeFailedLine(rendered))
                    {
                        _inner.LogFormat(LogType.Warning, context, "{0}", SdkEventsSubscribeFailedPrefix + rendered);
=======
                    if (IsVivoxNotConfigured(Render(format, args)))
                    {
                        _inner.LogFormat(LogType.Warning, context, "{0}", VivoxNotConfiguredLine);
>>>>>>> origin/bleeding-edge
                        return;
                    }
                }

                _inner.LogFormat(logType, context, format, args);
            }

            // B31: counted where every other 429 is (so a test's record says "429s 1", not 0), and one
            // warning line in place of the exception. Never dropped: a rate limit is a fact about the
            // run, and a rise in these is how a pacing regression shows.
            private void ReportSdkRereadRateLimited(UnityEngine.Object context)
            {
                if (Thread.CurrentThread.ManagedThreadId == _mainThreadId)
                    UgsRequestTelemetry.Count(UgsRequestCounter.RateLimited);
                _inner.LogFormat(LogType.Warning, context, "{0}", SdkRereadRateLimitedLine);
            }

            // The LobbyPatcher rule is UgsRequestPolicy.IsLobbyPatcherStaleIndex - the same test the
            // refresh catches read through UgsRequestPolicy.Classify, so the console and the retry
            // layer can never disagree about which exception is the SDK's stale-index patch. This
            // filter deliberately keeps that NARROW rule rather than the whole Benign class: it
            // decides what the console shows, and only the one shape has ever spammed it.

            // The SDK conveys the exception either as an Exception argument or pre-rendered into
            // the message string (whose ToString() carries the LobbyPatcher throw stack). Cover both.
            private static bool IsBenignLobbyPatcherLogFormat(string format, object[] args)
            {
                if (args != null)
                {
                    foreach (var a in args)
                        if (a is Exception ex && (UgsRequestPolicy.IsLobbyPatcherStaleIndex(ex) ||
                                                  UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown(ex)))
                            return true;
                }

                string rendered = Render(format, args);
                return rendered != null
                    && rendered.Contains("LobbyPatcher")
                    && rendered.Contains("ArgumentOutOfRangeException");
            }

            // The SDK's Logger hands Unity the exception as an object under its "[Multiplayer]" tag, and
            // Unity renders it ("{0}: {1}", tag, exception.ToString()) before the handler sees it. Both
            // shapes are read by the one rule, UgsRequestPolicy.IsSdkLobbyRereadRateLimited.
            private static bool IsSdkRereadRateLimitedLogFormat(string format, object[] args)
            {
                if (args != null)
                {
                    foreach (var a in args)
                        if (a is Exception ex && UgsRequestPolicy.IsSdkLobbyRereadRateLimited(ex))
                            return true;
                }

                return UgsRequestPolicy.IsSdkLobbyRereadRateLimited(Render(format, args));
            }

            private static bool IsSdkRereadLobbyGone(string rendered, object[] args)
            {
                if (args != null)
                {
                    foreach (var a in args)
                        if (a is Exception ex && UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(ex))
                            return true;
                }

                return UgsRequestPolicy.IsSdkLobbyRereadLobbyGone(rendered);
            }

            // Null when the message cannot be rendered safely: a rule that cannot read it never matches.
            private static string Render(string format, object[] args)
            {
                try { return (args is { Length: > 0 }) ? string.Format(format, args) : format; }
                catch { return null; }
            }
        }
    }
}
#endif
