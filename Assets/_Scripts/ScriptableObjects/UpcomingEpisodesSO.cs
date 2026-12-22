using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// What the game says about the episodes that are coming (Shombith, 2026-12-22: "a proper way to show the episodes
    /// are coming in the game"; spec <c>Docs/UI/specs/episodes-window.md</c>): the Episodes card on Home and the window it
    /// opens (<see cref="CosmicShore.UI.EpisodesModal"/>). Every word is a field here (CLAUDE.md, the words rule); an
    /// empty field shows nothing.
    ///
    /// <para>There is exactly one asset, at <c>Assets/Resources/UpcomingEpisodes.asset</c>, loaded with no scene wiring, as
    /// the What's new words are. Naming the first episode, changing the picture, or taking the card down
    /// (<see cref="Show"/>) is an asset edit. No price and no date belongs here: the store owns the first, and nobody has
    /// given the second.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "UpcomingEpisodes", menuName = "ScriptableObjects/UI/Upcoming Episodes")]
    public class UpcomingEpisodesSO : ScriptableObject
    {
        /// <summary>Where <see cref="Load"/> looks.</summary>
        public const string ResourcePath = "UpcomingEpisodes";

        [Serializable]
        public class Part
        {
            [Tooltip("One kind of thing an episode brings, one word (\"Voyages\").")]
            public string Title;

            [Tooltip("What it means for the player, one short sentence.")]
            [TextArea(1, 2)]
            public string Line;
        }

        [Header("Shown at all")]
        [SerializeField, Tooltip("Off takes the Episodes card off Home, which is the window's only door.")]
        bool show = true;

        [Header("The card on Home")]
        [SerializeField, Tooltip("Beside the card's name, while it is folded.")]
        string cardSummary = "Coming soon";
        [SerializeField, Tooltip("Under it, once the card is open.")]
        string cardLine = "New voyages, characters and pilots.";

        [Header("The window")]
        [SerializeField, Tooltip("The picture. Empty shows the HyperSea.")]
        Sprite art;
        [SerializeField, Tooltip("Which part of the picture stays in view when it is cut to fit: 0,0 top left, 1,1 bottom right.")]
        Vector2 artFocus = new(0.5f, 0.5f);
        [SerializeField, Tooltip("Over the title.")]
        string status = "Coming soon";
        [SerializeField] string title = "Episodes";
        [SerializeField, TextArea(1, 3), Tooltip("Under the title.")]
        string line = "Each episode is a new part of Cosmic Shore to play.";
        [SerializeField, Tooltip("The next episode's own name, once it has one. Empty shows nothing.")]
        string nextEpisode = "";
        [SerializeField] string partsHeading = "In every episode";
        [SerializeField, Tooltip("What an episode brings, one row each. The window has room for four.")]
        List<Part> parts = new();

        [Header("Episode Tokens")]
        [SerializeField] string tokensHeading = "Episode Tokens";
        [SerializeField, TextArea(1, 2)]
        string tokensLine = "One token opens one episode, and it stays yours.";
        [SerializeField, Tooltip("What the player holds when it is exactly one token.")]
        string holdingOne = "You have 1 token ready.";
        [SerializeField, Tooltip("What the player holds when it is more than one; {count} is filled in. Holding none shows nothing.")]
        string holdingMany = "You have {count} tokens ready.";

        [Header("Close")]
        [SerializeField] string closeLabel = "Close";
        [SerializeField] string closeKey = "B";

        public bool Show => show;
        public string CardSummary => cardSummary;
        public string CardLine => cardLine;
        public Sprite Art => art;
        public Vector2 ArtFocus => artFocus;
        public string Status => status;
        public string Title => title;
        public string Line => line;
        public string NextEpisode => nextEpisode;
        public string PartsHeading => partsHeading;
        public IReadOnlyList<Part> Parts => parts;
        public string TokensHeading => tokensHeading;
        public string TokensLine => tokensLine;
        public string HoldingOne => holdingOne;
        public string HoldingMany => holdingMany;
        public string CloseLabel => closeLabel;
        public string CloseKey => closeKey;

        static UpcomingEpisodesSO s_Loaded;

        public static UpcomingEpisodesSO Load()
        {
            if (!s_Loaded) s_Loaded = Resources.Load<UpcomingEpisodesSO>(ResourcePath);
            return s_Loaded;
        }
    }
}
