using CosmicShore.ScriptableObjects;

namespace CosmicShore.UI
{
    /// <summary>The Episodes screen's rules (<see cref="VoyageEpisodesPage"/>), apart from it so the edit-mode tests hold
    /// them (<c>EpisodesRulesTests</c>).</summary>
    public static class EpisodesRules
    {
        /// <summary>The narrowest steps row that has room for the Episodes button beside the three steps.</summary>
        public const float RowRoom = 1290f;

        /// <summary>True when the Voyages window carries the Episodes button. Never in the browser Toybox, which has no
        /// episodes.</summary>
        public static bool Shows(UpcomingEpisodesSO data, bool webToybox) => data && data.Show && !webToybox;

        /// <summary>True when the button stands at the right of the steps; false puts it at the window's foot (a phone held
        /// upright, a tablet), where the quay leaves room under itself.</summary>
        public static bool FitsBesideSteps(float width) => width >= RowRoom;
    }
}
