using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The episode-token wallet: the single writer for token balance and episode ownership.
    ///
    /// Design, in one line: <b>money buys tokens, tokens buy episodes, and only a verified order
    /// can create a token.</b>
    ///
    /// Two rules make this safe to point at real money:
    ///
    /// 1. <b>Grants require a verified order.</b> <see cref="GrantTokens"/> takes an
    ///    <see cref="OrderReceipt"/> that a purchase provider produces only after the storefront
    ///    confirms payment. There is deliberately no "add tokens" call a UI button can reach.
    /// 2. <b>Grants are idempotent.</b> Every receipt carries an order id, recorded in
    ///    <c>ProfileEconomy.RedeemedOrderIds</c>. Replaying the same receipt - on retry, on restart,
    ///    or because the player opened the same confirmation twice - grants nothing the second time.
    ///
    /// Spending is local and immediate because it costs the player nothing to get wrong in their
    /// favour: the token was already paid for, and ownership is permanent once written.
    ///
    /// <b>With <see cref="ServerEntitlementGate"/> on</b> (Threat Board T3), the server holds the wallet: grants and
    /// unlocks go through <see cref="GrantTokensAsync"/> and <see cref="UnlockEpisodeAsync"/>, the server verifies and
    /// records them, and the profile's fields become a mirror of its answer. The synchronous calls refuse then, because
    /// they cannot wait for the server.
    /// </summary>
    public static class EpisodeTokenService
    {
        /// <summary>Balance changed. Payload is the new token balance.</summary>
        public static event Action<int> OnTokenBalanceChanged;

        /// <summary>An episode became owned. Payload is the episode id.</summary>
        public static event Action<string> OnEpisodeUnlocked;

        /// <summary>A grant was applied. Payload is (tokens granted, new balance).</summary>
        public static event Action<int, int> OnTokensGranted;

        /// <summary>
        /// Proof that a storefront took payment. Produced by an
        /// <see cref="IEpisodeTokenPurchaseProvider"/> after verification, never by UI.
        /// </summary>
        public readonly struct OrderReceipt
        {
            /// <summary>Storefront order/transaction id. The idempotency key - must be unique and stable.</summary>
            public readonly string OrderId;

            /// <summary>SKU purchased, matched against <see cref="SO_EpisodeTokenConfig.bundles"/>.</summary>
            public readonly string ProductId;

            /// <summary>Tokens this order grants, as told by the verified order, not by the client.</summary>
            public readonly int TokenCount;

            /// <summary>Which provider verified it, for analytics and support ("steam", "stripe", ...).</summary>
            public readonly string Provider;

            public OrderReceipt(string orderId, string productId, int tokenCount, string provider)
            {
                OrderId = orderId;
                ProductId = productId;
                TokenCount = tokenCount;
                Provider = provider;
            }

            public bool IsValid =>
                !string.IsNullOrWhiteSpace(OrderId) && TokenCount > 0;
        }

        // ──────────────────────────────────────────────
        //  Reads
        // ──────────────────────────────────────────────

        static ProfileEconomy Economy => PlayerDataService.Instance?.CurrentProfile?.Economy;

        // Before the cloud profile merges, CurrentProfile is a local default that the merge throws away.
        static ProfileEconomy LoadedEconomy => PlayerDataService.Instance is { IsInitialized: true } ? Economy : null;

        /// <summary>Unspent tokens. 0 when the profile has not loaded yet.</summary>
        public static int TokenBalance => Economy?.EpisodeTokenBalance ?? 0;

        /// <summary>True when the player bought lifetime access: every episode, now and later.</summary>
        public static bool HasLifetimeAccess => Economy?.LifetimeAccessOrderIds is { Count: > 0 };

        /// <summary>True when the player already owns this episode, by a token or by lifetime access.</summary>
        public static bool OwnsEpisode(string episodeId)
        {
            var economy = Economy;
            if (economy == null || string.IsNullOrWhiteSpace(episodeId)) return false;
            if (HasLifetimeAccess) return true;
            return economy.OwnedEpisodeIds != null && economy.OwnedEpisodeIds.Contains(episodeId);
        }

        /// <summary>Episodes the player owns. Never null.</summary>
        public static IReadOnlyList<string> OwnedEpisodes =>
            Economy?.OwnedEpisodeIds ?? new List<string>();

        /// <summary>True when the player has enough tokens to unlock one more episode.</summary>
        public static bool CanUnlockEpisode(SO_EpisodeTokenConfig config) =>
            TokenBalance >= TokensPerEpisode(config);

        static int TokensPerEpisode(SO_EpisodeTokenConfig config) =>
            Mathf.Max(1, config != null ? config.TokensPerEpisode : 1);

        // ──────────────────────────────────────────────
        //  Grant (verified purchases only)
        // ──────────────────────────────────────────────

        /// <summary>
        /// Credits tokens from a verified order. Idempotent: a repeated order id is ignored and
        /// reported as success, because the player already has what they paid for.
        /// </summary>
        /// <returns>True when the receipt was accepted (granted now, or already granted before).</returns>
        public static bool GrantTokens(OrderReceipt receipt)
        {
            if (ServerEntitlementGate.IsActive)
            {
                CSDebug.LogError($"[EpisodeToken] Order '{receipt.OrderId}' sent to the local wallet while the server owns it; " +
                                 "use GrantTokensAsync.");
                return false;
            }

            if (!receipt.IsValid)
            {
                CSDebug.LogError("[EpisodeToken] Rejected an invalid receipt (missing order id or zero tokens).");
                return false;
            }

            var economy = Economy;
            // "Not loaded" is not "null": before the cloud profile merges, CurrentProfile is a
            // local DEFAULT whose Economy is non-null. A grant applied to it reported success to
            // the storefront and was then discarded by MergeCloudProfile, which replaces the
            // profile and does not carry tokens or RedeemedOrderIds across - a paid grant lost.
            var data = PlayerDataService.Instance;
            if (economy == null || data == null || !data.IsInitialized)
            {
                // Losing a paid grant is the worst outcome here, so refuse loudly rather than
                // silently dropping it. The caller is expected to retry once the profile loads.
                CSDebug.LogError($"[EpisodeToken] Cannot grant order '{receipt.OrderId}': profile not loaded. " +
                                 "The caller must retry after PlayerDataService is initialised.");
                return false;
            }

            economy.RedeemedOrderIds ??= new List<string>();

            if (economy.RedeemedOrderIds.Contains(receipt.OrderId))
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[EpisodeToken] Order '{receipt.OrderId}' already redeemed - ignoring replay.");
                return true;
            }

            economy.RedeemedOrderIds.Add(receipt.OrderId);
            economy.EpisodeTokenBalance += receipt.TokenCount;
            economy.LifetimeEpisodeTokensPurchased += receipt.TokenCount;

            PersistNow();

            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[EpisodeToken] Granted {receipt.TokenCount} token(s) from {receipt.Provider} " +
                        $"order '{receipt.OrderId}'. Balance: {economy.EpisodeTokenBalance}");

            OnTokensGranted?.Invoke(receipt.TokenCount, economy.EpisodeTokenBalance);
            OnTokenBalanceChanged?.Invoke(economy.EpisodeTokenBalance);
            return true;
        }

        /// <summary>
        /// Records a verified order for lifetime access. Repeating an order changes nothing. False when the profile has
        /// not loaded; the caller retries.
        /// </summary>
        public static bool GrantLifetimeAccess(string orderId)
        {
            var economy = LoadedEconomy;
            if (economy == null || string.IsNullOrWhiteSpace(orderId)) return false;
            economy.LifetimeAccessOrderIds ??= new List<string>();
            if (economy.LifetimeAccessOrderIds.Contains(orderId)) return true;

            economy.LifetimeAccessOrderIds.Add(orderId);
            PersistNow();
            OnTokenBalanceChanged?.Invoke(economy.EpisodeTokenBalance);
            return true;
        }

        /// <summary>
        /// Takes back a refunded order: its lifetime access, and its tokens as far as they are unspent. The order is
        /// forgotten, so it is credited again if it turns good again (a payment dispute the buyer withdraws).
        /// </summary>
        public static void RevokeOrder(string orderId, int tokens)
        {
            var economy = LoadedEconomy;
            if (economy == null) return;
            bool changed = economy.LifetimeAccessOrderIds != null && economy.LifetimeAccessOrderIds.Remove(orderId);
            if (economy.RedeemedOrderIds != null && economy.RedeemedOrderIds.Remove(orderId))
            {
                economy.EpisodeTokenBalance = Mathf.Max(0, economy.EpisodeTokenBalance - tokens);
                economy.LifetimeEpisodeTokensPurchased = Math.Max(0, economy.LifetimeEpisodeTokensPurchased - tokens);
                changed = true;
            }
            if (!changed) return;

            PersistNow();
            OnTokenBalanceChanged?.Invoke(economy.EpisodeTokenBalance);
        }

        // ──────────────────────────────────────────────
        //  Spend
        // ──────────────────────────────────────────────

        /// <summary>
        /// Spends tokens to unlock an episode permanently. Returns false when the player cannot
        /// afford it or already owns it (owning it is not an error - it just spends nothing).
        /// </summary>
        public static bool TryUnlockEpisode(string episodeId, SO_EpisodeTokenConfig config)
        {
            if (ServerEntitlementGate.IsActive)
            {
                CSDebug.LogError($"[EpisodeToken] Local unlock of '{episodeId}' while the server owns the wallet; use UnlockEpisodeAsync.");
                return false;
            }

            if (string.IsNullOrWhiteSpace(episodeId))
            {
                CSDebug.LogWarning("[EpisodeToken] TryUnlockEpisode called with no episode id.");
                return false;
            }

            var economy = Economy;
            if (economy == null) return false;

            economy.OwnedEpisodeIds ??= new List<string>();

            if (OwnsEpisode(episodeId))
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[EpisodeToken] '{episodeId}' is already owned - nothing spent.");
                return false;
            }

            int cost = TokensPerEpisode(config);
            if (economy.EpisodeTokenBalance < cost)
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[EpisodeToken] Cannot unlock '{episodeId}': need {cost}, have {economy.EpisodeTokenBalance}.");
                return false;
            }

            economy.EpisodeTokenBalance -= cost;
            economy.LifetimeEpisodeTokensSpent += cost;
            economy.OwnedEpisodeIds.Add(episodeId);

            PersistNow();

            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[EpisodeToken] Unlocked '{episodeId}' for {cost} token(s). " +
                        $"Balance: {economy.EpisodeTokenBalance}");

            OnEpisodeUnlocked?.Invoke(episodeId);
            OnTokenBalanceChanged?.Invoke(economy.EpisodeTokenBalance);
            return true;
        }

        // ──────────────────────────────────────────────
        //  Server-owned wallet (ServerEntitlementGate)
        // ──────────────────────────────────────────────

        /// <summary>
        /// Credits a verified order. With the server on, the server asks the storefront itself and counts the tokens from
        /// its own table; the receipt's count is not sent. True when the order is credited (now or before).
        /// </summary>
        public static async UniTask<bool> GrantTokensAsync(OrderReceipt receipt)
        {
            if (!ServerEntitlementGate.IsActive) return GrantTokens(receipt);

            var before = TokenBalance;
            var result = await ServerEntitlements.RedeemOrderAsync(receipt.Provider, receipt.OrderId, receipt.ProductId);
            if (result == null) return false;
            Mirror(result);
            if (result.ok && result.tokens > before) OnTokensGranted?.Invoke(result.tokens - before, result.tokens);
            return result.ok;
        }

        /// <summary>Spends tokens on an episode. With the server on, the server decides and records it.</summary>
        public static async UniTask<bool> UnlockEpisodeAsync(string episodeId, SO_EpisodeTokenConfig config)
        {
            if (!ServerEntitlementGate.IsActive) return TryUnlockEpisode(episodeId, config);

            bool ownedBefore = OwnsEpisode(episodeId);
            var result = await ServerEntitlements.UnlockEpisodeAsync(episodeId);
            if (result == null) return false;
            Mirror(result);
            return result.ok && !ownedBefore && OwnsEpisode(episodeId);
        }

        /// <summary>Loads the server's record into the profile. Called once the profile is loaded at sign-in.</summary>
        public static async UniTaskVoid RefreshFromServer()
        {
            if (!ServerEntitlementGate.IsActive) return;
            var result = await ServerEntitlements.StateAsync();
            if (result != null) Mirror(result);
        }

        /// <summary>The server's answer replaces the profile's token fields, which are only a display cache now.</summary>
        static void Mirror(ServerEntitlementsResult result)
        {
            var economy = Economy;
            if (economy == null) return;

            var newlyOwned = new List<string>();
            foreach (var id in result.episodes ?? new List<string>())
                if (economy.OwnedEpisodeIds == null || !economy.OwnedEpisodeIds.Contains(id))
                    newlyOwned.Add(id);
            bool balanceChanged = economy.EpisodeTokenBalance != result.tokens;

            economy.EpisodeTokenBalance = result.tokens;
            economy.LifetimeEpisodeTokensPurchased = result.lifetimeTokensPurchased;
            economy.LifetimeEpisodeTokensSpent = result.lifetimeTokensSpent;
            economy.OwnedEpisodeIds = new List<string>(result.episodes ?? new List<string>());
            economy.RedeemedOrderIds = new List<string>(result.orders ?? new List<string>());
            PersistNow();

            foreach (var id in newlyOwned) OnEpisodeUnlocked?.Invoke(id);
            if (balanceChanged) OnTokenBalanceChanged?.Invoke(result.tokens);
        }

        // ──────────────────────────────────────────────
        //  Persistence
        // ──────────────────────────────────────────────

        /// <summary>
        /// Entitlements are the one thing a dropped write is unacceptable for, so this pushes to
        /// Cloud Save immediately rather than riding the debounce.
        /// </summary>
        static void PersistNow()
        {
            var service = PlayerDataService.Instance;
            if (service == null) return;

            try
            {
                service.PersistProfileNow();
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[EpisodeToken] Immediate persist failed: {e.Message}. " +
                                 "The debounced save is the fallback.");
            }
        }
    }
}
