using CosmicShore.Data;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The match intro's line-up of title cards (Frogma Rev 186 "Match intro", Docs/MENU_REDESIGN_B.md section 268.11):
    /// after the camera intro, every pilot's title card rises in turn, team by team, Jade first, and the line holds
    /// before the camera settles behind the player's vessel. The words, the beat and the size live here; the card is
    /// the shared <see cref="TitleCardView"/>.
    ///
    /// <para>Loaded from <c>Resources/MatchIntroLineup</c> by <see cref="PreGameCinematicController"/>. With no
    /// asset, or <see cref="Enabled"/> off, the intro plays as before.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "MatchIntroLineup", menuName = "ScriptableObjects/UI/Match Intro Lineup")]
    public class MatchIntroLineupSO : ScriptableObject
    {
        public const string ResourcePath = "MatchIntroLineup";

        [Header("When")]
        [Tooltip("Shows the line-up on the loading screen after Ready (Shombith, 2026-12-09: the cards while everyone " +
                 "loads, at least the loading minimum, then the intro). Off: the loading screen as before.")]
        [SerializeField] bool enabled = true;
        [Tooltip("The least time the loading screen holds the line-up before the intro, in seconds, however fast the " +
                 "match loads.")]
        [SerializeField, Min(0f)] float loadingMinimumSeconds = 5f;
        [Tooltip("The fewest pilots (AI included) a match needs for a line-up. A solo run has nobody to line up.")]
        [SerializeField, Min(1)] int minimumPilots = 2;

        [Header("Beat (seconds)")]
        [Tooltip("Between one card starting to rise and the next (the board: one beat each, Jade first).")]
        [SerializeField, Min(0f)] float stagger = 0.15f;
        [Tooltip("How long one card takes to rise into place.")]
        [SerializeField, Min(0f)] float rise = 0.45f;
        [Tooltip("How long the full line holds once the last card has landed.")]
        [SerializeField, Min(0f)] float hold = 2.6f;
        [Tooltip("How long the line-up takes to fade out as the camera settles behind the vessel.")]
        [SerializeField, Min(0f)] float fadeOut = 0.35f;
        [Tooltip("How far a card travels up as it rises, in reference units.")]
        [SerializeField] float riseDistance = 60f;

        [Header("Size (1920 x 1080 reference units)")]
        [Tooltip("The board's card: 244 x 395. Shrunk evenly when the row does not fit (a nine-vessel match).")]
        [SerializeField] Vector2 cardSize = new(244f, 395f);
        [SerializeField, Min(0f)] float cardGap = 42f;
        [SerializeField, Min(0f)] float teamGap = 52f;
        [Tooltip("Space kept clear at the left and right of the row.")]
        [SerializeField, Min(0f)] float margin = 72f;
        [Tooltip("The card row's top edge, measured down from the top of the frame.")]
        [SerializeField] float rowTop = 236f;

        [Header("Words (empty shows nothing)")]
        [Tooltip("The small line above the heading. Tokens: {game} (the mode's intro title), {teams} (the teams' " +
                 "names joined by the separator), {sizes} (each team's count joined by the separator).")]
        [SerializeField] string contextTemplate = "{game} · {teams} · {sizes}";
        [Tooltip("Between team names and between team sizes in the context line.")]
        [SerializeField] string versusSeparator = " v ";
        [SerializeField] string heading = "The pilots";
        [Tooltip("Each team's name over its cards, by domain.")]
        [SerializeField] string jadeName = "Jade";
        [SerializeField] string rubyName = "Ruby";
        [SerializeField] string blueName = "Blue";
        [SerializeField] string goldName = "Gold";

        [Header("Look")]
        [Tooltip("The heading's font. Empty uses the intro's caption font.")]
        [SerializeField] TMP_FontAsset headingFont;
        [Tooltip("The context line's and team names' font. Empty uses the intro's detail font.")]
        [SerializeField] TMP_FontAsset labelFont;
        [SerializeField] float headingFontSize = 44f;
        [SerializeField] float labelFontSize = 15f;
        [Tooltip("How dark the backdrop behind the line-up gets (0 none, 1 opaque), so the cards read over any arena.")]
        [SerializeField, Range(0f, 1f)] float backdrop = 0.55f;

        public bool Enabled => enabled;
        public int MinimumPilots => minimumPilots;
        public float LoadingMinimumSeconds => loadingMinimumSeconds;
        public float Stagger => stagger;
        public float Rise => rise;
        public float Hold => hold;
        public float FadeOut => fadeOut;
        public float RiseDistance => riseDistance;
        public Vector2 CardSize => cardSize;
        public float CardGap => cardGap;
        public float TeamGap => teamGap;
        public float Margin => margin;
        public float RowTop => rowTop;
        public string ContextTemplate => contextTemplate;
        public string VersusSeparator => versusSeparator;
        public string Heading => heading;
        public TMP_FontAsset HeadingFont => headingFont;
        public TMP_FontAsset LabelFont => labelFont;
        public float HeadingFontSize => headingFontSize;
        public float LabelFontSize => labelFontSize;
        public float Backdrop => backdrop;

        public string TeamName(Domains team) => team switch
        {
            Domains.Jade => jadeName,
            Domains.Ruby => rubyName,
            Domains.Blue => blueName,
            Domains.Gold => goldName,
            _ => string.Empty,
        };

        /// <summary>The line-up's length for <paramref name="cards"/> cards, fade excluded.</summary>
        public float Duration(int cards) => MatchIntroLineupLayout.Duration(cards, stagger, rise, hold);

        public static MatchIntroLineupSO Load() => Resources.Load<MatchIntroLineupSO>(ResourcePath);
    }
}
