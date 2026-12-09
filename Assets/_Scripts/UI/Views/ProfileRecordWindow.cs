using System;
using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using Reflex.Attributes;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The pilot record, opened from the Profile pilot card's expand button (Docs/MENU_REDESIGN_B.md §56, the approved
    /// Rev 10 boards; the Profile screen itself stays as it was). On a solid background with the lattice over it:
    /// <list type="bullet">
    /// <item>fly time, games, sessions and the month the pilot started (PlayerProfileData.Lifecycle);</item>
    /// <item>favourite vessel - the most flown, read from the hangar's per-vessel flight time
    /// (HangarCloudData.PreferredVessel / VesselRecord.FlightTimeSeconds, Shombith's cloud data, read only), with its
    /// games, best drift, best boost and prisms broken (the same VesselRecord);</item>
    /// <item>favourite pilot - the player's pick (ProfileIdentity.FavouritePilot), CHANGE opens
    /// <see cref="FavouritePilotPicker"/>;</item>
    /// <item>fly time by vessel - the flown hulls as bars, most flown first, then the Hangar's hulls not flown yet
    /// (dimmed), so the panel is a fleet checklist rather than two rows and a gap (the owner, 2026-10-18: "the UI
    /// seems too empty");</item>
    /// <item>the Audio Studio (<see cref="AudioStudioPanel"/>), its own component on the right.</item>
    /// </list>
    /// Every word is an authored field.
    /// </summary>
    public class ProfileRecordWindow : MonoBehaviour
    {
        [Serializable]
        public struct VesselRow
        {
            public CanvasGroup group;
            public Image icon;
            public TMP_Text nameText;
            [Tooltip("The bar's fill: its anchorMax.x is set to the vessel's share of the most-flown vessel's time.")]
            public RectTransform fill;
            public Image fillImage;
            public TMP_Text timeText;
        }

        [Header("Window")]
        [SerializeField] CanvasGroup group;
        [SerializeField] Button closeButton;
        [SerializeField] FavouritePilotPicker picker;

        [Header("Data")]
        [SerializeField] SO_VesselList vessels;
        [Tooltip("Each painted pilot's close-up (Tools/Build/author_pilot_scene_assets.py), the favourite pilot's portrait.")]
        [SerializeField] PilotSceneCatalogSO scenes;
        [Tooltip("What a by-vessel bar fills in (neutral: Docs/UI_COLOR_RULES.md, no element colours in the UI).")]
        [SerializeField] CosmicShore.UI.UIColorToken vesselBarTint = CosmicShore.UI.UIColorToken.ControlActive;

        [Header("Pilot")]
        [SerializeField] TMP_Text nameText;
        [SerializeField] TMP_Text flightTimeText;
        [SerializeField] TMP_Text gamesText;
        [SerializeField] TMP_Text sessionsText;
        [SerializeField] TMP_Text sinceText;

        [Header("Favourite vessel")]
        [SerializeField] TMP_Text favouriteVesselName;
        [SerializeField] TMP_Text favouriteVesselLine;
        [SerializeField] Image favouriteVesselIcon;
        [SerializeField] TMP_Text favouriteVesselGames;
        [SerializeField] TMP_Text favouriteVesselDrift;
        [SerializeField] TMP_Text favouriteVesselBoost;
        [SerializeField] TMP_Text favouriteVesselPrisms;

        [Header("Favourite pilot")]
        [SerializeField] TMP_Text favouritePilotName;
        [SerializeField] TMP_Text favouritePilotLine;
        [SerializeField] Image favouritePilotPortrait;
        [SerializeField] Button changePilotButton;

        [Header("Fly time by vessel")]
        [SerializeField] VesselRow[] rows = new VesselRow[8];
        [SerializeField] TMP_Text noFlightLine;
        [Tooltip("A not-yet-flown hull's row alpha.")]
        [SerializeField, Range(0f, 1f)] float notFlownAlpha = 0.45f;

        [Header("Words (empty shows nothing)")]
        [Tooltip("Fly time with hours. {h} hours, {m} minutes.")]
        [SerializeField] string hoursTemplate = "{h}h {m}m";
        [Tooltip("Fly time under an hour. {m} minutes.")]
        [SerializeField] string minutesTemplate = "{m}m";
        [Tooltip("Under the favourite vessel. {time} is its fly time.")]
        [SerializeField] string mostFlownTemplate = "Most flown - {time}";
        [SerializeField] string noVesselName = "None yet";
        [SerializeField] string noVesselLine = "Fly any vessel and your favourite shows here.";
        [SerializeField] string noPilotName = "None picked";
        [SerializeField] string noPilotLine = "Pick the pilot you fly for.";
        [Tooltip("Under the favourite pilot and on each picker tile. {callsign}, {species} (the two animals' blend) and {faction}.")]
        [SerializeField] string pilotLineTemplate = "{callsign} - {faction}";
        [SerializeField] string noFlightText = "Your fly time per vessel appears after your first flight.";
        [Tooltip("The time column of a hull not flown yet.")]
        [SerializeField] string notFlownText = "Not flown yet";
        [Tooltip("Best drift / boost. {s} seconds, one decimal.")]
        [SerializeField] string secondsTemplate = "{s}s";
        [Tooltip("What a favourite-vessel stat shows when there is none yet.")]
        [SerializeField] string noStatText = "-";
        [Tooltip("The pilot-since date, a .NET date format (\"MMM yyyy\" reads \"Oct 2026\").")]
        [SerializeField] string sinceFormat = "MMM yyyy";

        [Inject] UGSDataService _data;

        PlayerDataService Profiles => PlayerDataService.Instance;
        GameObject _returnFocus;

        /// <summary>True while the record is open, including while the Colour sets tab hides it (§126).</summary>
        public bool IsOpen => _open;

        /// <summary>Raised when the record opens (the Profile coming up) and when it closes (the Profile going).</summary>
        public event System.Action Opened, Closed;

        bool _open;
        bool _hidden;

        /// <summary>True while the favourite-pilot picker is up (it owns LB / RB then).</summary>
        public bool IsPickerOpen => picker && picker.IsOpen;

        void Awake()
        {
            if (closeButton) closeButton.onClick.AddListener(Close);
            if (changePilotButton) changePilotButton.onClick.AddListener(OpenPicker);
            SetShown(false);
        }

        void OnEnable()
        {
            if (Profiles != null) Profiles.OnProfileChanged += OnProfileChanged;
        }

        void OnDisable()
        {
            if (Profiles != null) Profiles.OnProfileChanged -= OnProfileChanged;
            SetShown(false);
        }

        void OnProfileChanged(PlayerProfileData _)
        {
            if (IsOpen) Refresh();
        }

        public void Open()
        {
            var events = EventSystem.current;
            _returnFocus = events ? events.currentSelectedGameObject : null;
            Refresh();
            SetShown(true);
            if (events && changePilotButton) events.SetSelectedGameObject(changePilotButton.gameObject);
            Opened?.Invoke();
        }

        public void Close()
        {
            if (picker && picker.IsOpen) { picker.Close(); return; }
            SetShown(false);
            var events = EventSystem.current;
            if (events && _returnFocus) events.SetSelectedGameObject(_returnFocus);
            Closed?.Invoke();
        }

        /// <summary>
        /// Hides the open record without closing it: the Profile's Colour sets tab shows the cell where the record was
        /// (Rev 54 A, §126). The record stays open (<see cref="IsOpen"/>), so leaving the Profile still closes it.
        /// </summary>
        public void SetHidden(bool hidden)
        {
            _hidden = hidden;
            SetShown(_open);
        }

        /// <summary>Closes the favourite-pilot picker if it is open; true when it was (Back answers the picker first).</summary>
        public bool ClosePicker()
        {
            if (!picker || !picker.IsOpen) return false;
            picker.Close();
            return true;
        }

        void OpenPicker()
        {
            if (picker) picker.Open();
        }

        /// <summary>Opens the favourite-pilot picker (the Profile's Customize tab sends its pilot slot here).</summary>
        public void OpenPilotPicker() => OpenPicker();

        public void Refresh()
        {
            var profile = Profiles != null ? Profiles.CurrentProfile : null;
            Set(nameText, profile?.Identity.DisplayName ?? string.Empty);
            var life = profile?.Lifecycle;
            Set(flightTimeText, life != null ? FlightTime(life.TotalFlightTimeSeconds) : string.Empty);
            Set(gamesText, life != null ? life.GamesCompleted.ToString("N0", CultureInfo.InvariantCulture) : string.Empty);
            Set(sessionsText, life != null ? life.SessionCount.ToString("N0", CultureInfo.InvariantCulture) : string.Empty);
            Set(sinceText, life != null && life.FirstSeenUtcMs > 0 && !string.IsNullOrEmpty(sinceFormat)
                ? DateTimeOffset.FromUnixTimeMilliseconds(life.FirstSeenUtcMs).ToLocalTime().ToString(sinceFormat, CultureInfo.CurrentCulture)
                : noStatText);
            RefreshVessels();
            RefreshPilot(profile?.Identity.FavouritePilot);
        }

        void RefreshVessels()
        {
            var hangar = _data != null && _data.Hangar != null && _data.Hangar.IsLoaded ? _data.Hangar.Data : null;
            var flown = new List<(VesselClassType type, string name, VesselRecord record)>();
            if (hangar?.Vessels != null)
                foreach (var kv in hangar.Vessels)
                    if (kv.Value != null && kv.Value.FlightTimeSeconds >= 60f && Enum.TryParse(kv.Key, out VesselClassType type))
                        flown.Add((type, kv.Key, kv.Value));
            flown.Sort((a, b) => b.record.FlightTimeSeconds.CompareTo(a.record.FlightTimeSeconds));

            if (flown.Count > 0)
            {
                var top = flown[0];
                var vessel = Find(top.type);
                Set(favouriteVesselName, vessel ? vessel.Name : top.name);
                Set(favouriteVesselLine, TemplateText.Fill(mostFlownTemplate, "time", FlightTime(top.record.FlightTimeSeconds)));
                SetSprite(favouriteVesselIcon, vessel ? vessel.IconActive : null);
                Set(favouriteVesselGames, top.record.GamesPlayed.ToString("N0", CultureInfo.InvariantCulture));
                Set(favouriteVesselDrift, Seconds(top.record.BestDriftTimeSeconds));
                Set(favouriteVesselBoost, Seconds(top.record.BestBoostTimeSeconds));
                Set(favouriteVesselPrisms, top.record.TotalPrismsDamaged.ToString("N0", CultureInfo.InvariantCulture));
            }
            else
            {
                Set(favouriteVesselName, noVesselName);
                Set(favouriteVesselLine, noVesselLine);
                SetSprite(favouriteVesselIcon, null);
                Set(favouriteVesselGames, noStatText);
                Set(favouriteVesselDrift, noStatText);
                Set(favouriteVesselBoost, noStatText);
                Set(favouriteVesselPrisms, noStatText);
            }

            // Flown hulls first (bars), then the Hangar's hulls not flown yet (dimmed), until the rows run out.
            float best = flown.Count > 0 ? flown[0].record.FlightTimeSeconds : 1f;
            int r = 0;
            foreach (var f in flown)
            {
                if (r >= rows.Length) break;
                var vessel = Find(f.type);
                DrawRow(rows[r++], vessel, vessel ? vessel.Name : f.name, FlightTime(f.record.FlightTimeSeconds),
                        Mathf.Clamp(f.record.FlightTimeSeconds / best, 0.02f, 1f), 1f);
            }
            if (vessels != null && vessels.VesselList != null)
                foreach (var v in vessels.VesselList)
                {
                    if (r >= rows.Length) break;
                    if (!v || flown.Exists(f => f.type == v.Class)) continue;
                    DrawRow(rows[r++], v, v.Name, notFlownText, 0f, notFlownAlpha);
                }
            for (; r < rows.Length; r++) KitVisibility.SetShown(rows[r].group, false);
            Set(noFlightLine, flown.Count == 0 && (vessels == null || vessels.VesselList == null || vessels.VesselList.Count == 0)
                ? noFlightText : string.Empty);
        }

        void DrawRow(VesselRow row, SO_Vessel vessel, string name, string time, float share, float alpha)
        {
            KitVisibility.SetShown(row.group, true);
            if (row.group) row.group.alpha = alpha;
            Set(row.nameText, name);
            Set(row.timeText, time);
            SetSprite(row.icon, vessel ? vessel.IconActive : null);
            if (row.fill)
            {
                row.fill.gameObject.SetActive(share > 0f);
                row.fill.anchorMax = new Vector2(share, row.fill.anchorMax.y);
            }
            if (row.fillImage) row.fillImage.color = CosmicShore.UI.UITheme.Resolve(null, vesselBarTint);
        }

        string Seconds(float s) => s > 0f
            ? TemplateText.Fill(secondsTemplate, "s", s.ToString("0.0", CultureInfo.InvariantCulture))
            : noStatText;

        void RefreshPilot(string key)
        {
            var pilot = FindPilot(key);
            if (pilot == null)
            {
                Set(favouritePilotName, noPilotName);
                Set(favouritePilotLine, noPilotLine);
                SetSprite(favouritePilotPortrait, null);
                return;
            }
            Set(favouritePilotName, pilot.DisplayName());
            Set(favouritePilotLine, PilotLine(pilot));
            SetSprite(favouritePilotPortrait, scenes && scenes.TryGetFor(pilot, out var entry) ? entry.closeUp : null);
        }

        public string PilotLine(PilotRecord pilot) =>
            TemplateText.Fill(pilotLineTemplate, "callsign", pilot.CallsignWord(), "species", pilot.SpeciesBlend(),
                "faction", pilot.FactionName ?? string.Empty);

        public string FlightTime(float seconds) => ProfileScreen.FormatFlightTime(seconds, hoursTemplate, minutesTemplate);

        SO_Vessel Find(VesselClassType type)
        {
            if (vessels == null || vessels.VesselList == null) return null;
            foreach (var v in vessels.VesselList)
                if (v && v.Class == type) return v;
            return null;
        }

        /// <summary>The crew's person the favourite names (a pilot id); null for none, or for a pick saved before the
        /// picker listed the crew (an old captain asset name names nobody in it).</summary>
        static PilotRecord FindPilot(string key) => PilotLoadoutStore.TryGetPilot(key, out var pilot) ? pilot : null;

        void SetShown(bool on)
        {
            _open = on;
            if (!group) return;
            bool visible = on && !_hidden;
            group.alpha = visible ? 1f : 0f;
            group.interactable = visible;
            group.blocksRaycasts = visible;
        }

        static void Set(TMP_Text t, string s)
        {
            if (t) t.text = s ?? string.Empty;
        }

        static void SetSprite(Image img, Sprite sprite)
        {
            if (!img) return;
            img.sprite = sprite;
            img.enabled = sprite;
        }
    }
}
