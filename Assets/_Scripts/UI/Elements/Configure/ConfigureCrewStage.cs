using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The crew stage on the seat card (Docs/MENU_REDESIGN_B.md Rev 170 B, "On the hull"): the picked seat's hull drawn
    /// with the face of whoever sits at each of its seats on the seat's own place (<see cref="SO_Vessel.CrewSeats"/>), and
    /// the seats as a list beside it - the seat, the element it plays, who sits there, and what a press does. Shown only
    /// for a vessel with crew seats; the card's rows move down under it (<see cref="ConfigureSeatCard"/>).
    /// An empty seat a friend could take carries an Invite (its face's pill, and its row when a press cannot seat you there;
    /// the atlas's arc.social proposal): <see cref="OnInvitePressed"/>.
    ///
    /// <para>It is a VIEW. The modal hands it the seats (<see cref="Show"/>) and answers <see cref="OnSeatPressed"/>.</para>
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI Kit/Configure Crew Stage")]
    public class ConfigureCrewStage : MonoBehaviour
    {
        /// <summary>One face on the hull picture.</summary>
        [Serializable]
        public struct Spot
        {
            [Tooltip("The spot's rect: placed on the seat's anchor over the hull picture.")]
            public RectTransform Rect;
            [Tooltip("Hidden for a seat the hull does not have.")]
            public CanvasGroup Group;
            public Button Button;
            [Tooltip("The ring round the face: white for you, the team's colour for a friend, quiet for the AI, the " +
                     "selection blue for the picked seat.")]
            public Image Ring;
            [Tooltip("The face of whoever sits there.")]
            public Image Face;
            [Tooltip("The small AI plate on the face's corner, shown for a seat the AI flies.")]
            public CanvasGroup AiBadge;
            [Tooltip("The Invite pill under the face (the atlas's arc.social proposal: a crew vessel's empty seat is the " +
                     "invite): shown on an empty seat a friend could take; a press opens the party panel's friends list. " +
                     "Unwired: the seat's row still offers the invite.")]
            public Button Invite;
            [Tooltip("The Invite pill's group: hidden on a seat someone holds.")]
            public CanvasGroup InviteGroup;
            [Tooltip("The Invite pill's word (the stage's Invite field).")]
            public TMP_Text InviteWord;
        }

        /// <summary>One seat of the list beside the picture.</summary>
        [Serializable]
        public struct Row
        {
            [Tooltip("Hidden for a seat the hull does not have.")]
            public CanvasGroup Group;
            public Button Button;
            [Tooltip("The picked plate: shown on the seat this person holds.")]
            public Image Picked;
            [Tooltip("The seat's name (from the vessel's CrewSeats).")]
            public TMP_Text Seat;
            [Tooltip("The element the seat plays (from the vessel's CrewSeats).")]
            public TMP_Text Element;
            [Tooltip("Who sits there.")]
            public TMP_Text Occupant;
            [Tooltip("What a press does: your seat, sit here, invite, or taken.")]
            public TMP_Text Verb;
        }

        /// <summary>A seat as the modal sees it.</summary>
        public struct SeatView
        {
            public string Seat;
            public string Element;
            /// <summary>Who sits there; empty for the AI (the stage shows its AI word).</summary>
            public string Occupant;
            public Sprite Face;
            public bool Ai;
            public bool You;
            /// <summary>True when a press seats this person there.</summary>
            public bool CanSit;
            /// <summary>True when the seat is empty (the AI flies it) and a friend could take it: it offers the invite.</summary>
            public bool CanInvite;
            public Vector2 Anchor;
        }

        [Header("Hull")]
        [Tooltip("The hull's picture (the vessel's SquadImage).")]
        [SerializeField] private Image hullImage;
        [Tooltip("The square the anchors are measured on: the picture's rect.")]
        [SerializeField] private RectTransform picture;

        [Header("Seats")]
        [Tooltip("The faces on the picture, one per seat a hull may have.")]
        [SerializeField] private Spot[] spots = { };
        [Tooltip("The list beside the picture, one row per seat a hull may have.")]
        [SerializeField] private Row[] rows = { };

        [Header("Words")]
        [Tooltip("Who a seat the AI flies shows.")]
        [SerializeField] private string aiName = "AI";
        [Tooltip("The verb on your own seat.")]
        [SerializeField] private string yourSeat = "Your seat";
        [Tooltip("The verb on a seat a press takes.")]
        [SerializeField] private string sitHere = "Sit here";
        [Tooltip("The verb on a seat a friend holds.")]
        [SerializeField] private string taken = "Taken";
        [Tooltip("The word on an empty seat a friend could take (its face's pill, and its row when a press cannot seat " +
                 "you there): a press opens the friends list. Empty hides the pill.")]
        [SerializeField] private string invite = "Invite";

        [Header("Colour")]
        [Tooltip("The domain palette: a friend's ring takes the team's colour.")]
        [SerializeField] private SO_ColorSet colorSet;
        [Tooltip("The chrome theme. Unwired falls back to the authored values.")]
        [SerializeField] private UIThemeSO theme;

        /// <summary>A seat was pressed (its index on the hull).</summary>
        public event Action<int> OnSeatPressed;

        /// <summary>An empty seat's Invite was pressed (its index on the hull).</summary>
        public event Action<int> OnInvitePressed;

        void Awake()
        {
            for (int i = 0; i < spots.Length; i++)
            {
                int seat = i;
                if (spots[i].Button) spots[i].Button.onClick.AddListener(() => OnSeatPressed?.Invoke(seat));
                if (spots[i].Invite) spots[i].Invite.onClick.AddListener(() => OnInvitePressed?.Invoke(seat));
            }
            for (int i = 0; i < rows.Length; i++)
            {
                int seat = i;
                if (rows[i].Button) rows[i].Button.onClick.AddListener(() => OnSeatPressed?.Invoke(seat));
            }
        }

        /// <summary>How many seats the stage can draw.</summary>
        public int Capacity => Mathf.Min(spots.Length, rows.Length);

        /// <summary>Draw <paramref name="seats"/> on <paramref name="hull"/>, a hull of the <paramref name="domain"/> team.</summary>
        public void Show(Sprite hull, Domains domain, IReadOnlyList<SeatView> seats)
        {
            var palette = CosmicShore.Gameplay.ThemeManager.LiveOr(colorSet);
            var lit = UITheme.Resolve(theme, UIColorToken.TextLight);
            var quiet = UITheme.Resolve(theme, UIColorToken.NeutralLightest);
            var line = UITheme.Resolve(theme, UIColorToken.SurfaceLight);
            var pick = UITheme.Resolve(theme, UIColorToken.Selection);
            var team = palette ? palette.GetDomainSignalColor(domain) : lit;

            if (hullImage)
            {
                hullImage.sprite = hull;
                hullImage.enabled = hull;
            }
            var size = picture ? picture.rect.size : Vector2.zero;
            int n = seats?.Count ?? 0;

            for (int i = 0; i < spots.Length; i++)
            {
                var spot = spots[i];
                bool shown = i < n;
                KitVisibility.SetShown(spot.Group, shown);
                if (!shown) continue;
                var s = seats[i];
                // the anchor's y is measured from the picture's top; the rect's from its bottom-left
                if (spot.Rect) spot.Rect.anchoredPosition = new Vector2(s.Anchor.x * size.x, (1f - s.Anchor.y) * size.y);
                if (spot.Ring) spot.Ring.color = s.You ? lit : s.Ai ? line : team;
                if (spot.Face)
                {
                    spot.Face.sprite = s.Face;
                    spot.Face.enabled = s.Face;
                }
                KitVisibility.SetShown(spot.AiBadge, s.Ai);
                if (spot.Button) spot.Button.interactable = s.CanSit;
                bool offer = s.CanInvite && !string.IsNullOrEmpty(invite);
                KitVisibility.SetShown(spot.InviteGroup, offer);
                if (spot.InviteWord) spot.InviteWord.text = invite ?? string.Empty;
                if (spot.Invite) spot.Invite.interactable = offer;
            }

            for (int i = 0; i < rows.Length; i++)
            {
                var row = rows[i];
                bool shown = i < n;
                KitVisibility.SetShown(row.Group, shown);
                if (!shown) continue;
                var s = seats[i];
                if (row.Seat) row.Seat.text = s.Seat ?? string.Empty;
                if (row.Element) row.Element.text = s.Element ?? string.Empty;
                if (row.Occupant) row.Occupant.text = s.Ai ? aiName : s.Occupant ?? string.Empty;
                if (row.Verb)
                {
                    // a seat a press cannot take but a friend could reads Invite: the row's press then opens the friends list
                    row.Verb.text = s.You ? yourSeat : s.CanSit ? sitHere : s.CanInvite ? invite ?? string.Empty
                        : s.Ai ? string.Empty : taken;
                    row.Verb.color = s.CanSit || s.CanInvite ? pick : s.You ? lit : quiet;
                }
                if (row.Picked) row.Picked.enabled = s.You;
                if (row.Button) row.Button.interactable = s.CanSit || s.CanInvite;
            }
        }
    }
}
