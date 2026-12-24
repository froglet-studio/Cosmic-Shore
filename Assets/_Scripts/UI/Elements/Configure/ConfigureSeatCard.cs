using System;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The picked seat's card under <see cref="ConfigureSeatLineup"/> (Docs/MENU_REDESIGN_B.md section 259, the
    /// Rev 164 boards): which seat it is, and a tile per team that moves the seat there in one press. The team
    /// stepper's arrows on every pedestal are gone; the AI's difficulty row sits on this card, shown for an AI.
    ///
    /// <para>It is a VIEW. The modal hands it the seat (<see cref="Show"/>) and answers
    /// <see cref="OnDomainPicked"/> with the methods a domain pick always went through.</para>
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI Kit/Configure Seat Card")]
    public class ConfigureSeatCard : MonoBehaviour
    {
        /// <summary>One team's tile: its dot, its name (authored on the label) and how many pilots it holds.</summary>
        [Serializable]
        public struct DomainTile
        {
            [Tooltip("The team this tile moves the seat to.")]
            public Domains Domain;
            [Tooltip("The tile's group: hidden on a card that has fewer teams.")]
            public CanvasGroup Group;
            public Button Button;
            [Tooltip("The picked plate, tinted the team's colour; shown on the seat's own team.")]
            public Image Picked;
            [Tooltip("The team's dot, tinted its colour.")]
            public Image Dot;
            [Tooltip("The team's name. Its words are authored here; the card only colours it.")]
            public TMP_Text Name;
            [Tooltip("How many pilots the team holds.")]
            public TMP_Text Count;
        }

        /// <summary>The picked seat, as the modal sees it.</summary>
        public struct State
        {
            public int SeatNumber;
            public string Name;
            public string Role;
            public Domains Domain;
            /// <summary>How many of the tiles the card offers (Jade, Ruby, Gold in that order); under 2 hides the row.</summary>
            public int Teams;
            public int[] Counts;
            public bool CanChangeTeam;
            /// <summary>True while a weekly challenge pins the terms: the card says so and dims the teams not flown.</summary>
            public bool SetByChallenge;
            public bool ShowDifficulty;
            /// <summary>True when the picked seat's hull has crew seats: the crew stage shows, the rows sit under it.</summary>
            public bool ShowCrew;
        }

        [Header("Seat")]
        [Tooltip("The seat's dot, tinted its team's colour.")]
        [SerializeField] private Image seatDot;
        [SerializeField] private TMP_Text seatText;
        [SerializeField] private TMP_Text nameText;
        [SerializeField] private TMP_Text roleText;
        [Tooltip("The seat's line. {n} is its number.")]
        [SerializeField] private string seatLine = "Seat {n}";

        [Header("Rows")]
        [Tooltip("The AI difficulty row: shown while the picked seat is an AI.")]
        [SerializeField] private CanvasGroup difficultyRow;
        [Tooltip("The domain row: hidden on a card with one team.")]
        [SerializeField] private CanvasGroup domainRow;
        [Tooltip("The two rows' rects: the domain row moves up into the difficulty row's place while that row is " +
                 "hidden (a pilot's own seat), so the card leaves no gap. Optional.")]
        [SerializeField] private RectTransform difficultyRowRect;
        [SerializeField] private RectTransform domainRowRect;
        [Tooltip("The team tiles, in the order Jade, Ruby, Gold.")]
        [SerializeField] private DomainTile[] tiles = { };

        [Header("Crew (Rev 170 B)")]
        [Tooltip("The crew stage under the seat's head: the hull with a face on each seat, and the seats' list. Optional; " +
                 "shown only for a vessel with crew seats.")]
        [SerializeField] private ConfigureCrewStage crewStage;
        [SerializeField] private CanvasGroup crewStageGroup;
        [Tooltip("How far the rows under the crew stage move up while it is hidden (its height and the gap under it).")]
        [SerializeField] private float crewShift;

        [Header("Weekly challenge")]
        [Tooltip("The line in the role's place while the weekly challenge sets the terms. Empty: the role shows as usual.")]
        [SerializeField] private string setByChallengeLine = "Set by challenge";
        [Tooltip("The opacity of the team tiles the challenge does not fly (the picked one stays lit).")]
        [SerializeField, Range(0f, 1f)] private float lockedTeamAlpha = 0.4f;

        [Header("Colour")]
        [Tooltip("The domain palette: the dots and the picked plate take the team's colour.")]
        [SerializeField] private SO_ColorSet colorSet;
        [Tooltip("The chrome theme. Unwired falls back to the authored values.")]
        [SerializeField] private UIThemeSO theme;

        /// <summary>A team's tile was pressed: move the picked seat there.</summary>
        public event Action<Domains> OnDomainPicked;

        /// <summary>The crew stage, or null on a card without one.</summary>
        public ConfigureCrewStage Crew => crewStage;

        float _domainY, _difficultyY;

        void Awake()
        {
            if (domainRowRect) _domainY = domainRowRect.anchoredPosition.y;
            if (difficultyRowRect) _difficultyY = difficultyRowRect.anchoredPosition.y;
            foreach (var tile in tiles)
            {
                if (!tile.Button) continue;
                var domain = tile.Domain;
                tile.Button.onClick.AddListener(() => OnDomainPicked?.Invoke(domain));
            }
        }

        /// <summary>The team tile's button for <paramref name="domain"/> while that tile is offered, else null. For a
        /// scripted press through the same onClick a pointer reaches (the arcade fidelity run).</summary>
        public Button DomainButton(Domains domain)
        {
            foreach (var tile in tiles)
                if (tile.Domain == domain && tile.Button && (!tile.Group || tile.Group.alpha > 0f))
                    return tile.Button;
            return null;
        }

        public void Show(State state)
        {
            var palette = CosmicShore.Gameplay.ThemeManager.LiveOr(colorSet);
            var lit = UITheme.Resolve(theme, UIColorToken.TextLight);
            var quiet = UITheme.Resolve(theme, UIColorToken.NeutralLightest);

            if (seatDot) seatDot.color = palette ? palette.GetDomainSignalColor(state.Domain) : lit;
            if (seatText) seatText.text = TemplateText.Fill(seatLine, "n", state.SeatNumber.ToString());
            if (nameText) nameText.text = state.Name ?? string.Empty;
            if (roleText)
                roleText.text = state.SetByChallenge && !string.IsNullOrEmpty(setByChallengeLine)
                    ? setByChallengeLine : state.Role ?? string.Empty;

            bool crew = state.ShowCrew && crewStage;
            KitVisibility.SetShown(crewStageGroup, crew);
            float lift = crew ? 0f : crewShift;
            KitVisibility.SetShown(difficultyRow, state.ShowDifficulty);
            KitVisibility.SetShown(domainRow, state.Teams > 1);
            if (difficultyRowRect)
            {
                var at = difficultyRowRect.anchoredPosition;
                at.y = _difficultyY + lift;
                difficultyRowRect.anchoredPosition = at;
            }
            if (domainRowRect && difficultyRowRect)
            {
                var at = domainRowRect.anchoredPosition;
                at.y = (state.ShowDifficulty ? _domainY : _difficultyY) + lift;
                domainRowRect.anchoredPosition = at;
            }

            for (int i = 0; i < tiles.Length; i++)
            {
                var tile = tiles[i];
                bool offered = i < state.Teams && state.Teams > 1;
                bool picked = offered && tile.Domain == state.Domain;
                KitVisibility.SetShown(tile.Group, offered);
                if (tile.Group && offered && state.SetByChallenge && !picked) tile.Group.alpha = lockedTeamAlpha;
                var colour = palette ? palette.GetDomainSignalColor(tile.Domain) : lit;
                if (tile.Dot) tile.Dot.color = colour;
                if (tile.Picked)
                {
                    tile.Picked.color = colour;
                    tile.Picked.enabled = picked;
                }
                if (tile.Name) tile.Name.color = picked ? lit : quiet;
                if (tile.Count)
                    tile.Count.text = state.Counts != null && i < state.Counts.Length ? state.Counts[i].ToString() : string.Empty;
                if (tile.Button) tile.Button.interactable = offered && state.CanChangeTeam;
            }
        }
    }
}
