using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// What the game says about the episodes that are coming (Shombith, 2026-12-22; spec
    /// <c>Docs/UI/specs/episodes-screen.md</c>): the Episodes button in the Voyages window and the screen it opens
    /// (<see cref="CosmicShore.UI.VoyageEpisodesPage"/>). Every word is a field here (CLAUDE.md, the words rule); an empty
    /// field shows nothing.
    ///
    /// <para>There is exactly one asset, at <c>Assets/Resources/UpcomingEpisodes.asset</c>, loaded with no scene wiring, as
    /// the What's new words are. Naming the first episode, changing the pictures, or taking the button down
    /// (<see cref="Show"/>) is an asset edit. No price and no date belongs here: the store owns the first, and nobody has
    /// given the second.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "UpcomingEpisodes", menuName = "ScriptableObjects/UI/Upcoming Episodes")]
    public class UpcomingEpisodesSO : ScriptableObject
    {
        /// <summary>Where <see cref="Load"/> looks.</summary>
        public const string ResourcePath = "UpcomingEpisodes";

        [Header("The button in the Voyages window")]
        [SerializeField, Tooltip("Off takes the Episodes button out of the Voyages window, which is the screen's only door.")]
        bool show = true;
        [SerializeField, Tooltip("The button's word.")]
        string buttonLabel = "Episodes";

        [Header("The screen's words")]
        [SerializeField, TextArea(1, 2)]
        string title = "Episodes are on their way";
        [SerializeField, Tooltip("The next episode's own name, once it has one. Empty shows nothing.")]
        string nextEpisode = "";
        [SerializeField, TextArea(1, 3), Tooltip("Under the title.")]
        string line = "New voyages, characters and pilots.\nComing soon.";
        [SerializeField] string backLabel = "Back";
        [SerializeField, Tooltip("The keycap before Back. Empty: none.")]
        string backKey = "B";

        [Header("The screen's pictures")]
        [SerializeField, Tooltip("What fills the screen behind the Ark.")]
        Sprite sea;
        [SerializeField, Tooltip("The Ark, on a clear background.")]
        Sprite ark;

        [Header("The Ark's arrival")]
        [SerializeField, Min(0.1f), Tooltip("Seconds the Ark takes to fly in when the screen opens.")]
        float arriveSeconds = 2.8f;
        [SerializeField, Range(0.05f, 1f), Tooltip("How large the Ark is, far away, when it starts.")]
        float arriveFrom = 0.12f;
        [SerializeField, Min(0f), Tooltip("How far the Ark drifts once it is there, in units of a 1920 x 1080 screen.")]
        float drift = 16f;

        public bool Show => show;
        public string ButtonLabel => buttonLabel;
        public string Title => title;
        public string NextEpisode => nextEpisode;
        public string Line => line;
        public string BackLabel => backLabel;
        public string BackKey => backKey;
        public Sprite Sea => sea;
        public Sprite Ark => ark;
        public float ArriveSeconds => arriveSeconds;
        public float ArriveFrom => arriveFrom;
        public float Drift => drift;

        static UpcomingEpisodesSO s_Loaded;

        public static UpcomingEpisodesSO Load()
        {
            if (!s_Loaded) s_Loaded = Resources.Load<UpcomingEpisodesSO>(ResourcePath);
            return s_Loaded;
        }
    }
}
