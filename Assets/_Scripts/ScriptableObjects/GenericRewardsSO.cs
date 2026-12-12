using System;
using System.Collections.Generic;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The generic rewards (Frogma Rev 186, the RewardTypes board; Shombith, 2026-12-09: "there should be generic rewards
    /// as well like welcome rewards ... Everytime a reward is given it is given in app shell using the rewards UI").
    /// Explicit values: serialized, and the earned ledger keys on the number.
    /// </summary>
    public enum GenericRewardKind
    {
        /// <summary>Welcome to Cosmic Shore: the first calm moment in the menu. Once.</summary>
        Welcome = 0,
        /// <summary>Training complete: the FTUE quest finished. Once.</summary>
        TrainingComplete = 1,
        /// <summary>First win: the first arcade or arena match won. Once.</summary>
        FirstWin = 2,
        /// <summary>On a roll: a set number of matches finished in one app session. Once per session.</summary>
        OnARoll = 3,
        /// <summary>New ladder step: a lifetime title reached. Once per title step (the caller's key).</summary>
        NewLadderStep = 4,
        /// <summary>Unbroken: the same match title 10 matches running. Once per title (the caller's key).</summary>
        Unbroken = 5,
    }

    /// <summary>One generic reward: the header the popup shows for it and the cards it deals.</summary>
    [Serializable]
    public class GenericRewardEntry
    {
        public GenericRewardKind Kind;

        [Tooltip("The header's first part (\"Welcome reward\", \"Ten in a row\"). {title} is filled for title rewards.")]
        public string Kicker;

        [Tooltip("The header's second part (\"Welcome to Cosmic Shore\", \"Unbroken\"). {title} is filled for title rewards.")]
        public string Result;

        [Tooltip("The big line in place of the popup's title (\"Welcome to Cosmic Shore\"). Empty keeps the title.")]
        public string Headline;

        [Tooltip("One line under the headline. Empty shows nothing.")]
        public string Subline;

        [Tooltip("The cards dealt, in order. A kind with no cards pays nothing and shows nothing (Shombith, 2026-12-12: " +
                 "no placeholder rewards).")]
        public List<RewardCard> Cards = new();

        [Header("A gift title (Frogma Rev 190)")]
        [Tooltip("A gift title from the title catalog (\"welcome\") given with this reward and put on the card's banner " +
                 "when it is empty. Empty: no title.")]
        public string GiftTitle;

        [Header("The reward's own button (Frogma Rev 190: Later, Wear it)")]
        [Tooltip("Where its button goes. None: Continue closes the popup.")]
        public RewardDealGoTo GoTo;
        public string GoLabel;
        public string GoKey;
        [Tooltip("The button that closes without going.")]
        public string LaterLabel;
        public string LaterKey;
    }

    /// <summary>
    /// What each generic reward deals and when (Docs/UI/specs/rev186-generic-rewards.md). One asset, at
    /// <c>Assets/Resources/GenericRewards.asset</c>, loaded with no scene wiring. Every word is a field here (CLAUDE.md,
    /// the words rule); an empty field shows nothing. <see cref="CosmicShore.UI.GenericRewards"/> reads it and hands each
    /// earned reward to the reward cards popup (<see cref="CosmicShore.UI.RewardCardsQueue"/>).
    /// </summary>
    [CreateAssetMenu(fileName = "GenericRewards", menuName = "ScriptableObjects/UI/Generic Rewards")]
    public class GenericRewardsSO : ScriptableObject
    {
        /// <summary>Where <see cref="Load"/> looks.</summary>
        public const string ResourcePath = "GenericRewards";

        [Header("Triggers")]
        [Tooltip("Off: no generic reward is earned or shown (nothing is recorded, so each still pays once this is on). " +
                 "Kept off while the cards are placeholders; FrogletTools > Interface > Preview Generic Rewards shows " +
                 "them in Play Mode either way.")]
        [SerializeField] bool live;

        [Tooltip("The quest whose completion is \"Training complete\" (the FTUE's quest id).")]
        [SerializeField] string trainingQuestId = "MainQuest";

        [Tooltip("Arcade or arena matches finished in one app session that pay \"On a roll\".")]
        [Min(1)]
        [SerializeField] int onARollMatches = 5;

        [Header("Rewards (one entry per kind; a kind with no entry or no cards pays nothing)")]
        [SerializeField] List<GenericRewardEntry> rewards = new();

        public bool Live => live;
        public string TrainingQuestId => trainingQuestId;
        public int OnARollMatches => Mathf.Max(1, onARollMatches);
        public IReadOnlyList<GenericRewardEntry> Rewards => rewards;

        /// <summary>The entry for a kind, or null when none is authored.</summary>
        public GenericRewardEntry Find(GenericRewardKind kind)
        {
            if (rewards == null) return null;
            foreach (var entry in rewards)
                if (entry != null && entry.Kind == kind)
                    return entry;
            return null;
        }

        static GenericRewardsSO s_Loaded;

        public static GenericRewardsSO Load()
        {
            if (!s_Loaded) s_Loaded = Resources.Load<GenericRewardsSO>(ResourcePath);
            return s_Loaded;
        }
    }
}
