using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.UI
{
    /// <summary>Where a deal's own button takes the player. Explicit values: serialized in the generic rewards.</summary>
    public enum RewardDealGoTo
    {
        /// <summary>No button of its own: Continue closes the popup.</summary>
        None = 0,
        /// <summary>Profile > Customize, where titles are worn (Frogma Rev 190, the Welcome reward's Wear it).</summary>
        ProfileCustomize = 1,
    }

    /// <summary>One popup's worth of rewards: the header that says why (the kicker and the result, "Skim Race" and
    /// "First place", "Welcome back" and "Day 4 of 7") and the cards, in the order they are dealt.</summary>
    public sealed class RewardDeal
    {
        public readonly string Kicker;
        public readonly string Result;
        public readonly List<RewardCard> Cards;

        /// <summary>True when no other deal's cards may join this one (it says why it was earned).</summary>
        public bool OwnHeader { get; internal set; }

        /// <summary>The big line in place of the window's title ("Welcome to Cosmic Shore"); empty keeps the title.</summary>
        public string Headline { get; set; }

        /// <summary>One line under the headline; empty shows nothing.</summary>
        public string Subline { get; set; }

        /// <summary>Where the deal's own button goes; <see cref="RewardDealGoTo.None"/> keeps Continue.</summary>
        public RewardDealGoTo GoTo { get; set; }

        /// <summary>The deal's own button and its pad key ("Wear it", "A").</summary>
        public string GoLabel { get; set; }
        public string GoKey { get; set; }

        /// <summary>The button that closes without going ("Later", "B").</summary>
        public string LaterLabel { get; set; }
        public string LaterKey { get; set; }

        public RewardDeal(string kicker, string result, IEnumerable<RewardCard> cards)
        {
            Kicker = kicker;
            Result = result;
            Cards = cards != null ? new List<RewardCard>(cards) : new List<RewardCard>();
        }
    }

    /// <summary>
    /// Rewards waiting to be shown (Frogma Rev 169, the notes board: "rewards that arrive meanwhile wait and stack into one
    /// popup"). Anything that grants rewards - after a game, at sign-in, after a quest or an action - hands its deal here
    /// and grants the rewards itself; the popup only shows them (Shombith, 2026-12-08: granted on close or Continue, no
    /// Claim step). <see cref="ScreenSwitcher"/> opens the popup when the menu is at rest
    /// (<see cref="ShouldOpen"/>). Static, so a grant made before the menu loads still waits.
    /// </summary>
    public static class RewardCardsQueue
    {
        /// <summary>The most cards one popup deals; more wait for the next popup.</summary>
        public const int MaxCards = 4;

        static readonly List<RewardDeal> s_Waiting = new();

        /// <summary>Raised when a deal joins the queue.</summary>
        public static event Action Changed;

        public static bool HasWaiting => s_Waiting.Count > 0;

        /// <summary>Queue a deal. While another deal waits with room, the cards join it under the first deal's header;
        /// with <paramref name="ownHeader"/> the deal keeps its header and opens as a popup of its own (the generic rewards,
        /// <see cref="GenericRewards"/>: each says why it was earned, Frogma Rev 186).</summary>
        public static void Enqueue(RewardDeal deal, bool ownHeader = false)
        {
            if (deal == null || deal.Cards.Count == 0) return;
            Merge(s_Waiting, deal, MaxCards, ownHeader);
            Changed?.Invoke();
        }

        /// <summary>Take the next deal to show; false when none waits.</summary>
        public static bool TryTake(out RewardDeal deal)
        {
            deal = s_Waiting.Count > 0 ? s_Waiting[0] : null;
            if (deal != null) s_Waiting.RemoveAt(0);
            return deal != null;
        }

        public static void Clear() => s_Waiting.Clear();

        /// <summary>The stacking rule, pure for the tests: cards join the last waiting deal while it has room, the rest
        /// (and any deal when none waits, or one that keeps its own header) start a new deal with their own header.</summary>
        public static void Merge(List<RewardDeal> waiting, RewardDeal deal, int maxCards, bool ownHeader = false)
        {
            int next = 0;
            if (waiting.Count > 0 && !ownHeader && !waiting[^1].OwnHeader)
            {
                var last = waiting[^1];
                while (next < deal.Cards.Count && last.Cards.Count < maxCards)
                    last.Cards.Add(deal.Cards[next++]);
            }
            while (next < deal.Cards.Count)
            {
                int take = Math.Min(maxCards, deal.Cards.Count - next);
                waiting.Add(new RewardDeal(deal.Kicker, deal.Result, deal.Cards.GetRange(next, take))
                {
                    OwnHeader = ownHeader, Headline = deal.Headline, Subline = deal.Subline, GoTo = deal.GoTo,
                    GoLabel = deal.GoLabel, GoKey = deal.GoKey, LaterLabel = deal.LaterLabel, LaterKey = deal.LaterKey,
                });
                next += take;
            }
        }

        /// <summary>The popup opens only on a calm screen: never over a guided path, a flight, another window or the way
        /// back to a launched card (the What's new window's rule, <see cref="WhatsNewRules"/>).</summary>
        public static bool ShouldOpen(bool hasWaiting, bool guided, bool inFreestyle, bool windowOpen, bool returningToCard) =>
            hasWaiting && !guided && !inFreestyle && !windowOpen && !returningToCard;
    }
}
