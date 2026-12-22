using System;
using System.Collections.Generic;
using System.Text;
using System.Threading;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;

namespace CosmicShore.Core
{
    /// <summary>
    /// The code a release build from <c>development</c> asks for before the game starts (Shombith, 2026-12-22), and the
    /// purchases such a code carries. The store's Worker knows the codes; the game only asks it (<c>POST /redeem</c>),
    /// at first entry and again at every start, so a refunded code stops opening the game. Whether a build asks is
    /// decided when it is built (<see cref="BuildStampData.accessCode"/>). Docs/LAUNCH/ACCESS_CODES.md.
    ///
    /// <para>This is a door, not a vault: the game's source is public and the check runs on the player's computer.</para>
    /// </summary>
    public static class AccessCodes
    {
        const string RecordKey = "AccessCodes.Record";
        const string Provider = "code";

        static AccessCodeConfigSO s_config;

        public static AccessCodeConfigSO Config =>
            s_config ? s_config : s_config = Resources.Load<AccessCodeConfigSO>(AccessCodeConfigSO.ResourcePath);

        /// <summary>True once the store's server has an address, so a code can be checked. Never in the browser Toybox.</summary>
        public static bool CanRedeem => !WebToybox.IsBuild && Config && Config.ServerUrl.Length > 0;

        /// <summary>True when this build must not reach the menu without a good code.</summary>
        public static bool IsRequired => IsRequiredFor(BuildStamp.Current, CanRedeem);

        internal static bool IsRequiredFor(BuildStampData stamp, bool canRedeem) =>
            canRedeem && stamp is { accessCode: true, development: false };

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_config = null;

        /// <summary>
        /// Asks the server about every saved code. Returns whether the game may start; when it may not, <c>why</c> is the
        /// refusal, or Unreachable when the offline days ran out, or null when no code was ever entered here.
        /// </summary>
        public static async UniTask<(bool open, AccessAnswer? why)> CheckSavedAsync(string playerId, CancellationToken ct)
        {
            var record = Load();
            if (!record.HasCode) return (false, null);

            var codes = record.codes.ToArray();
            var asks = new List<UniTask<AccessResult>>();
            foreach (var entry in codes) asks.Add(AskAsync(entry.code, playerId, Config.StartCheckSeconds, ct));
            var results = await UniTask.WhenAll(asks);

            bool open = false;
            AccessAnswer? refusal = null;
            for (int i = 0; i < codes.Length; i++)
            {
                if (results[i].Accepted)
                {
                    open = true;
                    record.lastGoodUtcMs = NowUtcMs();
                    CreditAsync(codes[i].code, results[i]).Forget();
                }
                else if (results[i].Refused)
                {
                    refusal = results[i].Answer;
                    record.Remove(codes[i].code);
                    if (results[i].Answer == AccessAnswer.Off) TakeBackAsync(codes[i].code, codes[i].tokens).Forget();
                }
            }
            Save(record);

            if (open || record.WithinGrace(NowUtcMs(), Config.OfflineGraceDays)) return (true, null);
            return (false, refusal ?? AccessAnswer.Unreachable);
        }

        /// <summary>Checks a code the player typed, and on a yes saves it and credits what it carries.</summary>
        public static async UniTask<AccessResult> RedeemAsync(string code, string playerId, CancellationToken ct)
        {
            if (AccessCodeRecord.Normalize(code).Length == 0) return new AccessResult(AccessAnswer.Unknown);

            var result = await AskAsync(code, playerId, Config.SubmitSeconds, ct);
            if (!result.Accepted) return result;

            var record = Load();
            record.Add(code, result.Tokens);
            record.lastGoodUtcMs = NowUtcMs();
            Save(record);
            CreditAsync(code, result).Forget();
            return result;
        }

        [Serializable]
        class Question
        {
            public string code;
            public string player;
        }

        static async UniTask<AccessResult> AskAsync(string code, string playerId, int timeoutSeconds, CancellationToken ct)
        {
            // The server counts a code's players, so it cannot answer for a player it cannot name.
            if (!CanRedeem || string.IsNullOrEmpty(playerId)) return default;

            string json = JsonUtility.ToJson(new Question { code = code, player = playerId });
            using var request = new UnityWebRequest($"{Config.ServerUrl}/redeem", UnityWebRequest.kHttpVerbPOST)
            {
                uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(json)),
                downloadHandler = new DownloadHandlerBuffer(),
                timeout = timeoutSeconds,
            };
            request.SetRequestHeader("Content-Type", "application/json");

            try
            {
                await request.SendWebRequest().ToUniTask(cancellationToken: ct);
            }
            catch (UnityWebRequestException)
            {
                // Any non-2xx throws, a refusal (403) included; the answer is read below.
            }
            catch (Exception e) when (e is not OperationCanceledException)
            {
                CSDebug.LogWarning($"[AccessCodes] The code server could not be asked: {e.Message}");
                return default;
            }

            var result = AccessResult.Parse(request.responseCode, request.downloadHandler?.text);
            if (result.Answer == AccessAnswer.Unreachable)
                CSDebug.LogWarning($"[AccessCodes] No usable answer from the code server ({request.responseCode}).");
            else
                CSDebug.LogVerbose(CSLogChannel.Boot, $"[AccessCodes] The code server answered {result.Answer}.");
            return result;
        }

        // The wallet lives in the cloud profile, which may still be loading. A credit missed because the game closed first
        // is made at the next start, when the same code is asked about again.
        static async UniTaskVoid CreditAsync(string code, AccessResult result)
        {
            if (result.Tokens <= 0 && !result.Lifetime) return;
            if (!await ProfileLoadedAsync()) return;
            string order = AccessCodeRecord.OrderIdFor(code);
            if (result.Lifetime) EpisodeTokenService.GrantLifetimeAccess(order);
            if (result.Tokens > 0)
                await EpisodeTokenService.GrantTokensAsync(
                    new EpisodeTokenService.OrderReceipt(order, string.Empty, result.Tokens, Provider));
        }

        static async UniTaskVoid TakeBackAsync(string code, int tokens)
        {
            if (await ProfileLoadedAsync()) EpisodeTokenService.RevokeOrder(AccessCodeRecord.OrderIdFor(code), tokens);
        }

        static async UniTask<bool> ProfileLoadedAsync()
        {
            bool cancelled = await UniTask.WaitUntil(
                    () => PlayerDataService.Instance is { IsInitialized: true },
                    cancellationToken: Application.exitCancellationToken)
                .SuppressCancellationThrow();
            return !cancelled;
        }

        static long NowUtcMs() => DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();

        static AccessCodeRecord Load() => AccessCodeRecord.FromJson(PlayerPrefs.GetString(RecordKey, string.Empty));

        static void Save(AccessCodeRecord record)
        {
            PlayerPrefs.SetString(RecordKey, JsonUtility.ToJson(record));
            PlayerPrefs.Save();
        }
    }
}
