using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Vessel Changer's crossing (Loop Atlas toy.changers, hole toybox 0: "a toy's exit is a crossing"): a hull picked
    /// in the Vessel Changer and flown for a while is offered its Time arcade game at Intensity 1 when the flight ends -
    /// one small card, once per hull per sitting, that hides by itself. Accepting opens that card's launch panel on
    /// Intensity 1 (the one launch pipeline every card uses: party, seats and ready-up stay its own); Not now, or waiting,
    /// lets it go. The rule is <see cref="ToyCrossingRules"/>; the words, the threshold and the hull-to-game table are
    /// <c>Assets/Resources/ToyCrossingConfig.asset</c>.
    ///
    /// <para><b>Why at the end of the flight, not in it.</b> In freestyle the menu canvas is faded out and does not take a
    /// press, the pad flies the ship, and a card over the flight would land in whatever the player is doing. Back in the
    /// menu nothing is at stake and the card is pressable by touch, mouse and pad alike - the toy's exit is the
    /// crossing.</para>
    ///
    /// <para><b>The card is the party invite popup's own design.</b> Like the scoreboard's breath (which copies Play
    /// again), it is a copy of <see cref="PartyInviteNotificationPanel"/> made in code once, so no prefab carries a second
    /// popup to keep in step: the inviter's name slot reads the offer, the party-count slot the card and intensity, the
    /// avatar the hull's icon, Accept races and Decline is Not now.</para>
    ///
    /// <para>Added by <see cref="ToyboxController"/> beside the toys it builds (Menu_Main), so no scene edit is needed.</para>
    /// </summary>
    public sealed class ToyCrossingOffer : MonoBehaviour
    {
        GameDataSO _gameData;
        MenuFreestyleEventsContainerSO _freestyleEvents;

        bool _flying;
        VesselClassType _lastHull = VesselClassType.Any;

        GameObject _card;
        CanvasGroup _group;
        TMP_Text _line;
        TMP_Text _detail;
        Image _icon;
        KitDrain _drain;
        SO_ArcadeGame _offered;
        float _hideAt = -1f;

        /// <summary>The one offer on <paramref name="host"/>, made once.</summary>
        public static ToyCrossingOffer Ensure(GameObject host, GameDataSO gameData, MenuFreestyleEventsContainerSO freestyleEvents)
        {
            if (!host || !gameData || !freestyleEvents) return null;
            if (!host.TryGetComponent(out ToyCrossingOffer offer)) offer = host.AddComponent<ToyCrossingOffer>();
            offer.Bind(gameData, freestyleEvents);
            return offer;
        }

        void Bind(GameDataSO gameData, MenuFreestyleEventsContainerSO freestyleEvents)
        {
            if (_freestyleEvents) return;
            _gameData = gameData;
            _freestyleEvents = freestyleEvents;
            // Fail loud on a missing event (SOAP fields are never null-guarded).
            _freestyleEvents.OnGameStateTransitionStart.OnRaised += HandleFlightStart;
            _freestyleEvents.OnMenuStateTransitionStart.OnRaised += HandleFlightEnd;
            _freestyleEvents.OnMenuStateTransitionEnd.OnRaised += HandleBackInMenu;
        }

        void OnDestroy()
        {
            if (!_freestyleEvents) return;
            _freestyleEvents.OnGameStateTransitionStart.OnRaised -= HandleFlightStart;
            _freestyleEvents.OnMenuStateTransitionStart.OnRaised -= HandleFlightEnd;
            _freestyleEvents.OnMenuStateTransitionEnd.OnRaised -= HandleBackInMenu;
        }

        void HandleFlightStart()
        {
            _flying = true;
            Hide();
        }

        void HandleFlightEnd()
        {
            _flying = false;
            TryGetHull(out _lastHull);
        }

        void Update()
        {
            if (_flying && TryGetHull(out var hull)) ToyCrossingRules.AddFlight(hull, Time.deltaTime);
            if (_hideAt > 0f && Time.unscaledTime >= _hideAt) Hide();
        }

        bool TryGetHull(out VesselClassType hull)
        {
            hull = VesselClassType.Any;
            var status = _gameData ? _gameData.LocalPlayer?.Vessel?.VesselStatus : null;
            // Null or mid-swap (the status destroyed): no hull to count.
            if (status == null || (status is Object o && !o)) return false;
            hull = status.VesselType;
            return true;
        }

        void HandleBackInMenu()
        {
            var hull = _lastHull;
            _lastHull = VesselClassType.Any;
            if (hull == VesselClassType.Any) return;

            var config = ToyCrossingConfigSO.Load();
            if (!config || string.IsNullOrWhiteSpace(config.OfferLine)) return;

            bool hasGame = config.TryGetTimeGame(hull, out var card);
            var progression = GameModeProgressionService.Instance;
            if (hasGame && progression && !progression.IsGameModeUnlocked(card.Mode)) hasGame = false;

            var switcher = FindAnyObjectByType<ScreenSwitcher>();
            bool blocked = !switcher || switcher.IsInFreestyle || switcher.HasActiveModal
                           || WebToybox.IsBuild || ArcadeConfigSyncManager.IsPartyClient
                           || MenuGuide.IsActive || QuestArcadeConstraints.Active || MenuReturnCard.IsArmed;

            if (!ToyCrossingRules.ShouldOffer(hull, config.SecondsInHull, hasGame, blocked)) return;
            if (!EnsureCard()) return;

            ToyCrossingRules.MarkOffered(hull);
            Show(config, card);
        }

        // ── The card ─────────────────────────────────────────────────────────

        /// <summary>The copy of the invite popup, made once. False when the scene has no popup to copy.</summary>
        bool EnsureCard()
        {
            if (_card) return true;
            var original = FindAnyObjectByType<PartyInviteNotificationPanel>(FindObjectsInactive.Include);
            if (!original || !original.transform.parent)
            {
                CSDebug.LogVerbose(CSLogChannel.ToyBox, "[ToyCrossing] No invite popup in the scene to copy - no offer drawn.");
                return false;
            }

            // Made under an inactive holder so the copy's PartyInviteNotificationPanel never wakes (it would subscribe to
            // party invites and answer them); Instantiate re-points its fields at the copy's own parts, read below.
            var holder = new GameObject("ToyCrossingOfferHolder");
            holder.SetActive(false);
            var copy = Instantiate(original, holder.transform);
            copy.name = "ToyCrossingOffer";

            _line = copy.NameText;
            _detail = copy.PartyCountText;
            _icon = copy.AvatarImage;
            _drain = copy.TimerBar;
            var accept = copy.AcceptButton;
            var decline = copy.DeclineButton;
            _card = copy.gameObject;
            DestroyImmediate(copy);

            _card.transform.SetParent(original.transform.parent, false);
            Destroy(holder);

            if (!_card.TryGetComponent(out _group)) _group = _card.AddComponent<CanvasGroup>();
            Rewire(accept, Accept);
            Rewire(decline, Hide);
            SetVisible(false);
            return true;
        }

        static void Rewire(Button button, UnityAction action)
        {
            if (!button) return;
            button.onClick.RemoveAllListeners();
            // A persistent call authored on the invite popup would now target nothing (or the original): silence it.
            for (int i = 0; i < button.onClick.GetPersistentEventCount(); i++)
                button.onClick.SetPersistentListenerState(i, UnityEventCallState.Off);
            button.onClick.AddListener(action);
            button.interactable = true;
        }

        void Show(ToyCrossingConfigSO config, SO_ArcadeGame card)
        {
            _offered = card;
            int intensity = Mathf.Clamp(config.OfferIntensity, card.MinIntensity, card.MaxIntensity);
            var vessel = card.Vessels is { Count: > 0 } ? card.Vessels[0] : null;
            string hullName = vessel ? vessel.CardName : string.Empty;

            SetText(_line, TemplateText.Fill(config.OfferLine, "hull", hullName));
            SetText(_detail, TemplateText.Fill(config.DetailLine, "game", card.DisplayName, "intensity", intensity.ToString()));
            if (_icon && vessel && vessel.IconActive) _icon.sprite = vessel.IconActive;
            if (_drain) _drain.Play(config.ShowSeconds);

            _hideAt = Time.unscaledTime + config.ShowSeconds;
            SetVisible(true);
            CSDebug.LogVerbose(CSLogChannel.ToyBox, $"[ToyCrossing] Offered {card.DisplayName} at intensity {intensity}.");
        }

        static void SetText(TMP_Text text, string value)
        {
            if (!text) return;
            if (text.TryGetComponent(out KitText kit)) kit.SetText(value);
            else text.text = value;
        }

        void Accept()
        {
            var card = _offered;
            Hide();
            if (!card) return;

            var config = ToyCrossingConfigSO.Load();
            ArcadeGameConfigureModal.OpenNextCardAt(config ? config.OfferIntensity : 1);
            var switcher = FindAnyObjectByType<ScreenSwitcher>();
            if (!switcher || !switcher.OpenGame(card))
                ArcadeGameConfigureModal.OpenNextCardAt(0);   // nothing opened: the next card opens as it always does
        }

        void Hide()
        {
            _hideAt = -1f;
            _offered = null;
            if (_card) SetVisible(false);
        }

        void SetVisible(bool visible)
        {
            if (!_group) return;
            if (visible) _card.transform.SetAsLastSibling();
            _group.alpha = visible ? 1f : 0f;
            _group.blocksRaycasts = visible;
            _group.interactable = visible;
        }
    }
}
