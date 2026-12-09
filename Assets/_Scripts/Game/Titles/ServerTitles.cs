using System;
using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.CloudCode;

namespace CosmicShore.Titles
{
    /// <summary>
    /// Switches the title server calls on. Off until Tools/UGS/CloudCode/titles.js is deployed (Shombith approves
    /// anything posted to the live backend). Titles ride the match reports, so the matchReports kill switch stops them
    /// too. While off, every peer still picks and shows the match's titles; nothing is counted.
    /// </summary>
    public static class TitleReportGate
    {
        public static readonly bool Enabled = false;

        public static bool IsActive => LaunchFlags.Gate(Enabled, LaunchKillSwitch.MatchReports);
    }

    /// <summary>The titles script's answer (field names match titles.js).</summary>
    [Serializable]
    public class ServerTitlesResult
    {
        public bool ok;
        public string reason;
        public TitleData data;
        public List<TitleEarned> earned = new();
    }

    /// <summary>
    /// The client of the <c>titles</c> Cloud Code script: the server keeps TITLE_DATA (counts, ten in a row, the
    /// once-per-title omni reward) and is the only writer. One endpoint, one parameter <c>action</c>:
    /// <c>state</c>, and <c>record</c> with the match's id, mode and every pilot's title (the server counts the
    /// caller's own).
    /// </summary>
    public static class ServerTitles
    {
        public const string Endpoint = "titles";
        static readonly SemaphoreSlim s_oneAtATime = new(1, 1);

        [Serializable]
        public struct Award
        {
            public string id;
            public string key;
            public float value;
        }

        public static UniTask<ServerTitlesResult> StateAsync() =>
            CallAsync(new Dictionary<string, object> { { "action", "state" } });

        public static UniTask<ServerTitlesResult> RecordAsync(string matchId, string mode, List<Award> awards) =>
            CallAsync(new Dictionary<string, object>
                { { "action", "record" }, { "matchId", matchId }, { "mode", mode }, { "awards", awards } });

        static async UniTask<ServerTitlesResult> CallAsync(Dictionary<string, object> args)
        {
            await s_oneAtATime.WaitAsync();
            try
            {
                var result = await CloudCodeService.Instance.CallEndpointAsync<ServerTitlesResult>(Endpoint, args)
                    .AsMainThread();
                if (result is { ok: false })
                    CSDebug.LogVerbose(CSLogChannel.CloudData, $"[Titles] {args["action"]} refused: {result.reason}");
                return result;
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[Titles] {args["action"]} could not reach the server: {e.Message}");
                return null;
            }
            finally
            {
                s_oneAtATime.Release();
            }
        }
    }
}
