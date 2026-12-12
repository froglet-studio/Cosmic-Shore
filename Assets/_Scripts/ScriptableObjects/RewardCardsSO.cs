using System;
using System.Collections.Generic;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>How a reward's picture fills its card. Explicit values: serialized.</summary>
    public enum RewardArtFit
    {
        /// <summary>Whole, centred, as large as the card's art box allows (an icon, a crystal).</summary>
        Contain = 0,
        /// <summary>Filling the art box, cropped about the face (a pilot's portrait).</summary>
        Cover = 1,
    }

    /// <summary>One reward on one card (Frogma Rev 173). Every word is an authored field; an empty one shows nothing.</summary>
    [Serializable]
    public class RewardCard
    {
        [Tooltip("The kind, in the label over the name (\"Pilot\", \"Artifact\", \"Omni crystal\").")]
        public string Kind;

        [Tooltip("The reward's name (\"Volt\", \"Aegis\").")]
        public string Name;

        [Tooltip("One short line under the name (\"Karenth Amberweaver\", \"Shields your Ark's hull\").")]
        public string Line;

        [Tooltip("Beside the kind (\"x 3\", \"joins your crew\").")]
        public string Amount;

        [Tooltip("The picture.")]
        public Sprite Art;

        [Tooltip("Contain for an icon or a crystal; Cover for a portrait.")]
        public RewardArtFit Fit = RewardArtFit.Contain;

        [Tooltip("The rarity: the card's frame, its height and its reveal.")]
        public RewardTier Tier = RewardTier.Common;

        [Tooltip("A title from the title catalog (\"welcome\"): the card is the player's own title card wearing it, and " +
                 "its name and rarity come from the catalog (Frogma Rev 190). Empty: an ordinary reward card.")]
        public string TitleKey;
    }

    /// <summary>
    /// The reward popup's words (Frogma Rev 169 C picked, Rev 173 approved by Shombith on 2026-12-08; Docs/MENU_REDESIGN_B.md
    /// section 264): the window's title, its buttons, the rarity names, and a preview deal for the editor's
    /// FrogletTools > Interface > Preview Reward Cards. Every word on the window is a field here (CLAUDE.md, the words
    /// rule); an empty field shows nothing.
    ///
    /// <para>One asset, at <c>Assets/Resources/RewardCards.asset</c>, loaded with no scene wiring. What a deal holds
    /// (its header and its cards) comes from whatever grants the rewards, through <see cref="RewardCardsQueue"/>;
    /// no reward source is wired yet (Shombith, 2026-12-08: real rewards are named later), so the preview deal is the
    /// only one shown today.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "RewardCards", menuName = "ScriptableObjects/UI/Reward Cards")]
    public class RewardCardsSO : ScriptableObject
    {
        /// <summary>Where <see cref="Load"/> looks.</summary>
        public const string ResourcePath = "RewardCards";

        [Header("The window's words (empty shows nothing)")]
        [SerializeField] string title = "Rewards";
        [Tooltip("Between the deal's kicker and its result (\"Skim Race · First place\").")]
        [SerializeField] string headerJoin = "  ·  ";
        [Tooltip("Under the cards. {shown} and {total} are filled.")]
        [SerializeField] string countLine = "{shown} of {total} turned";
        [SerializeField] string turnLabel = "Turn";
        [SerializeField] string turnKey = "A";
        [SerializeField] string turnAllLabel = "Turn all";
        [SerializeField] string turnAllKey = "X";
        [SerializeField] string continueLabel = "Continue";
        [SerializeField] string continueKey = "A";
        [Tooltip("Between a card's kind and its amount.")]
        [SerializeField] string kindJoin = "  ·  ";

        [Header("Rarity names, Common to Legendary")]
        [SerializeField] List<string> rarityNames = new() { "Common", "Rare", "Epic", "Legendary" };

        [Header("Preview (FrogletTools > Interface > Preview Reward Cards)")]
        [SerializeField] string previewKicker = "Skim Race";
        [SerializeField] string previewResult = "First place";
        [SerializeField] List<RewardCard> preview = new();

        public string Title => title;
        public string HeaderJoin => headerJoin;
        public string CountLine => countLine;
        public string TurnLabel => turnLabel;
        public string TurnKey => turnKey;
        public string TurnAllLabel => turnAllLabel;
        public string TurnAllKey => turnAllKey;
        public string ContinueLabel => continueLabel;
        public string ContinueKey => continueKey;
        public string KindJoin => kindJoin;
        public string PreviewKicker => previewKicker;
        public string PreviewResult => previewResult;
        public IReadOnlyList<RewardCard> Preview => preview;

        /// <summary>The rarity's name, or empty when none is authored.</summary>
        public string RarityName(RewardTier tier)
        {
            int i = (int)tier;
            return rarityNames != null && i >= 0 && i < rarityNames.Count ? rarityNames[i] : string.Empty;
        }

        static RewardCardsSO s_Loaded;

        public static RewardCardsSO Load()
        {
            if (!s_Loaded) s_Loaded = Resources.Load<RewardCardsSO>(ResourcePath);
            return s_Loaded;
        }
    }
}
