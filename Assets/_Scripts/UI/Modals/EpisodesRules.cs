using CosmicShore.ScriptableObjects;

namespace CosmicShore.UI
{
    /// <summary>The Episodes window's rules (<see cref="EpisodesModal"/>), apart from it so the edit-mode tests hold them
    /// (<c>EpisodesRulesTests</c>).</summary>
    public static class EpisodesRules
    {
        /// <summary>The most kinds of thing the window lists.</summary>
        public const int MostParts = 4;

        /// <summary>True when Home carries the Episodes card. Never in the browser Toybox, which has no episodes.</summary>
        public static bool ShowsCard(UpcomingEpisodesSO data, bool webToybox) => data && data.Show && !webToybox;

        /// <summary>What the player holds, in words: nothing for none, so nobody is told they have no tokens.</summary>
        public static string Holding(int tokens, string one, string many) =>
            tokens <= 0 ? string.Empty
            : tokens == 1 ? one ?? string.Empty
            : TemplateText.Fill(many, "count", tokens.ToString());
    }
}
