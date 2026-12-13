using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The configure window's pilots as a lineup of pedestals (Docs/MENU_REDESIGN_B.md section 74, the
    /// approved R20ConfigureG2 board): every seat the match holds, each pilot standing on a pool of their
    /// team's light, and the open seats ready for an AI.
    ///
    /// <para>It is a VIEW. The modal still owns the roster - who is seated, which team each pilot and each
    /// placed AI is on, who may kick - and hands it here as a list of <see cref="Seat"/>s on every roster
    /// redraw. What a pilot does here goes back as an event the modal answers with the same methods its
    /// domain tiles always used (Add AI, a domain pick, a kick), so the network and the placement rules
    /// stay in one place.</para>
    ///
    /// <para>Rev 164 (section 259): the lineup draws the pilots and ONE open seat after them, as wide as the
    /// row allows, and a press on a pilot picks that seat for the card under the lineup
    /// (<see cref="ConfigureSeatCard"/>), which moves it between teams. A new AI joins the team with the fewest
    /// pilots - the modal decides which that is.</para>
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI Kit/Configure Seat Lineup")]
    public class ConfigureSeatLineup : MonoBehaviour
    {
        public enum SeatKind { Human = 0, Ai = 1 }

        /// <summary>One filled seat, as the modal sees it.</summary>
        public struct Seat
        {
            public SeatKind Kind;
            public string Name;
            public Sprite Avatar;
            public Domains Domain;
            public bool IsLocal;
            public bool IsHost;
            /// <summary>The AI's index in the modal's placement list (AI seats only).</summary>
            public int AiOrdinal;
            /// <summary>Whether this pilot may change the seat's team here.</summary>
            public bool CanChangeTeam;
            /// <summary>Whether the ✕ shows (a placed AI the match can spare, for the host).</summary>
            public bool CanKick;
            /// <summary>The hull this seat flies (its icon), or null when none is decided yet.</summary>
            public Sprite Hull;
            /// <summary>Whether pressing the seat points the vessel strip at it (a card whose hulls are picked).</summary>
            public bool CanPickVessel;
            /// <summary>Whether the vessel strip picks this seat's hull now.</summary>
            public bool EditingVessel;
            /// <summary>The AI's own difficulty (AI seats); 0 = none of its own, it flies the card's.</summary>
            public AIDifficulty Difficulty;
        }

        [Header("Seats")]
        [Tooltip("The pedestals, left to right. A card that seats fewer pilots hides the rest.")]
        [SerializeField] private ConfigureSeatPedestal[] pedestals = { };

        [Header("Layout")]
        [Tooltip("The gap between two seats (canvas units).")]
        [SerializeField] private float seatGap = 6f;
        [Tooltip("The widest a seat is drawn: a lobby of two does not spread across the whole row.")]
        [SerializeField] private float maxSeatWidth = 150f;

        [Header("AI portraits")]
        [Tooltip("The AI roster (MainAIProfileList). An AI seat shows the portrait of the pilot that seat flies in " +
                 "the match (SO_AIProfileList.ForSeat): the spawner seats the same pilot for the same seat. Must be " +
                 "the same list the game scenes' AI spawner uses.")]
        [SerializeField] private SO_AIProfileList aiProfiles;

        [Header("Words")]
        [Tooltip("An AI seat's name.")]
        [SerializeField] private string aiName = "AI pilot";
        [Tooltip("The status under the host's name.")]
        [SerializeField] private string hostLine = "Host";
        [Tooltip("The status under your own name when you are not the host.")]
        [SerializeField] private string youLine = "You";
        [Tooltip("The status under another pilot's name. Empty shows nothing.")]
        [SerializeField] private string pilotLine = "";
        [Tooltip("An AI's status where the card offers AI difficulty. {difficulty} is its name.")]
        [SerializeField] private string aiDifficultyLine = "{difficulty} AI";
        [Tooltip("An AI's status where the card does not offer difficulty.")]
        [SerializeField] private string aiLine = "AI";
        [Tooltip("Easy, Medium, Hard and Legendary, in that order (AIDifficulty 1-4).")]
        [SerializeField] private string[] difficultyNames = { "Easy", "Medium", "Hard", "Legendary" };
        [Tooltip("An open seat's name.")]
        [SerializeField] private string openName = "Open";
        [Tooltip("An open seat's line. {n} is its seat number.")]
        [SerializeField] private string seatLine = "Seat {n}";

        /// <summary>The open pedestal, or gamepad X.</summary>
        public event Action OnAddAiRequested;

        /// <summary>The ✕ on an AI seat: (that AI's placement ordinal).</summary>
        public event Action<int> OnKickRequested;

        /// <summary>A seat was pressed to pick its hull: (the seat's index in the last <see cref="Show"/>).</summary>
        public event Action<int> OnSeatPicked;

        bool _canAddAi;
        AIDifficulty? _difficulty;
        // The AI seats' own levels as last shown, by pedestal, so a change to the card's level redraws each.
        AIDifficulty[] _seatDifficulty = Array.Empty<AIDifficulty>();

        void Awake()
        {
            _seatDifficulty = new AIDifficulty[pedestals.Length];
            for (int i = 0; i < pedestals.Length; i++)
            {
                if (!pedestals[i]) continue;
                int index = i;
                pedestals[i].OnOpenPressed += RequestAddAi;
                pedestals[i].OnKick += ordinal => OnKickRequested?.Invoke(ordinal);
                pedestals[i].OnPicked += () => OnSeatPicked?.Invoke(index);
            }
        }

        void Update()
        {
            // X adds an AI - never while the preview holds the stick (the pad is the vessel's then).
            if (!_canAddAi || ModePreviewWindow.AnyHasFocus) return;
            var pad = Gamepad.current;
            if (pad == null || !pad.buttonWest.wasPressedThisFrame) return;
            RequestAddAi();
        }

        void RequestAddAi()
        {
            if (_canAddAi) OnAddAiRequested?.Invoke();
        }

        /// <summary>
        /// How the AI flies, or null where the card does not offer difficulty (the AI seats then say only "AI").
        /// </summary>
        public void SetDifficulty(AIDifficulty? difficulty)
        {
            _difficulty = difficulty;
            for (int i = 0; i < pedestals.Length; i++)
                if (pedestals[i] && pedestals[i].IsAi) pedestals[i].SetStatus(AiStatus(SeatDifficulty(i)));
        }

        /// <summary>
        /// Draw the roster: <paramref name="seats"/> in order, then one open seat while <paramref name="canAddAi"/>
        /// (the host, with a seat free in the match's <paramref name="seatCount"/>).
        /// </summary>
        public void Show(IReadOnlyList<Seat> seats, int seatCount, bool canAddAi)
        {
            _canAddAi = canAddAi && seats.Count < seatCount;

            int shown = Mathf.Min(seats.Count + (_canAddAi ? 1 : 0), pedestals.Length);
            float row = ((RectTransform)transform).rect.width;
            float width = shown > 0 ? Mathf.Min(maxSeatWidth, (row - seatGap * (shown - 1)) / shown) : 0f;
            for (int i = 0; i < pedestals.Length; i++)
            {
                var p = pedestals[i];
                if (!p) continue;
                if (i >= shown) { p.Hide(); continue; }
                ((RectTransform)p.transform).SetInsetAndSizeFromParentEdge(RectTransform.Edge.Left, i * (width + seatGap), width);

                if (i < seats.Count)
                {
                    var s = seats[i];
                    bool ai = s.Kind == SeatKind.Ai;
                    if (i < _seatDifficulty.Length) _seatDifficulty[i] = ai ? s.Difficulty : 0;
                    p.ShowPilot(SeatName(s), ai ? AiPortrait(s.AiOrdinal) : s.Avatar, s.Domain, SeatStatus(s), ai,
                                s.CanKick, s.AiOrdinal);
                    p.SetVessel(s.Hull, s.CanPickVessel, s.EditingVessel);
                }
                else
                {
                    p.ShowOpen(openName, TemplateText.Fill(seatLine, "n", (i + 1).ToString("00")), _canAddAi);
                }
            }
        }

        /// <summary>The name a seat is drawn with (an AI seat names no pilot: the match draws its own).</summary>
        public string SeatName(Seat s) => s.Kind == SeatKind.Ai ? aiName : s.Name;

        /// <summary>The line under a seat's name: host, you, or how the AI flies.</summary>
        public string SeatStatus(Seat s) => s.Kind == SeatKind.Ai ? AiStatus(s.Difficulty) : HumanStatus(s);

        string HumanStatus(Seat s) => s.IsHost ? hostLine : s.IsLocal ? youLine : pilotLine;

        AIDifficulty SeatDifficulty(int pedestal) => pedestal >= 0 && pedestal < _seatDifficulty.Length ? _seatDifficulty[pedestal] : 0;

        /// <summary>An AI's status: its own level where it has one, else the card's; just "AI" where the card offers
        /// no difficulty.</summary>
        string AiStatus(AIDifficulty seatDifficulty)
        {
            if (_difficulty is not { } card) return aiLine;
            var d = AIDifficultyRules.ForSeat(seatDifficulty, card);
            int i = (int)d - 1;
            string name = difficultyNames != null && i >= 0 && i < difficultyNames.Length ? difficultyNames[i] : string.Empty;
            return TemplateText.Fill(aiDifficultyLine, "difficulty", name);
        }

        // ── What the lineup draws now (read back by ArcadeFidelityProbe; read-only) ──

        /// <summary>How many pedestals the lineup has.</summary>
        public int PedestalCount => pedestals.Length;

        /// <summary>Pedestal <paramref name="index"/>, or null.</summary>
        public ConfigureSeatPedestal Pedestal(int index) =>
            index >= 0 && index < pedestals.Length ? pedestals[index] : null;

        /// <summary>
        /// The level an AI seat's status line names, read from the drawn text against the authored names. False when
        /// the line names no level (the card offers no difficulty and the seat says only "AI").
        /// </summary>
        public bool TryReadShownLevel(string status, out AIDifficulty level)
        {
            level = 0;
            if (string.IsNullOrEmpty(status) || difficultyNames == null) return false;
            for (int i = 0; i < difficultyNames.Length; i++)
            {
                if (string.IsNullOrEmpty(difficultyNames[i])) continue;
                if (status != TemplateText.Fill(aiDifficultyLine, "difficulty", difficultyNames[i])) continue;
                level = (AIDifficulty)(i + 1);
                return true;
            }
            return false;
        }

        /// <summary>A stable portrait for an AI seat: the same seat shows the same face while the lobby is open.</summary>
        Sprite AiPortrait(int ordinal)
        {
            var profile = aiProfiles ? aiProfiles.ForSeat(ordinal) : null;
            return profile?.AvatarSprite;
        }
    }
}
