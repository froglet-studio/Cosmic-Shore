using CosmicShore.Core;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Overlay notification panel that appears when the local player receives
    /// a party invite from another player.
    ///
    /// Subscribes to <see cref="HostConnectionDataSO.OnInviteReceived"/> (SOAP event)
    /// and shows the invite with Accept/Decline buttons. Accept delegates to
    /// <see cref="PartyInviteController.AcceptInviteAsync"/>, Decline to
    /// <see cref="PartyInviteController.DeclineInviteAsync"/>.
    ///
    /// The GameObject must remain active so OnEnable can subscribe to SOAP events.
    /// The panel starts visually hidden via CanvasGroup (alpha=0).
    /// </summary>
    public class PartyInviteNotificationPanel : MonoBehaviour
    {
        [Header("SOAP Data")]
        [SerializeField] private HostConnectionDataSO connectionData;

        [Header("UI References")]
        [SerializeField] private TMP_Text inviterNameText;
        [SerializeField] private Image inviterAvatarImage;
        [SerializeField] private Button acceptButton;
        [SerializeField] private Button declineButton;
        [SerializeField] private CanvasGroup canvasGroup;
        [Tooltip("Optional. \"Party 2 / 4\" - the host's party, read from the presence list.")]
        [SerializeField] private TMP_Text partyCountText;
        [Tooltip("Optional. A bar that drains over the seconds the invite stays up.")]
        [SerializeField] private KitDrain timerBar;
        [Tooltip("Optional. The drop-in played each time the popup appears (Play On Enable off - this panel " +
                 "starts it). It shares the visibility CanvasGroup and fades up to whatever alpha it finds.")]
        [SerializeField] private KitEntrance entrance;

        [Header("Data")]
        [SerializeField] private SO_ProfileIconList profileIcons;

        [Header("Timing")]
        [Tooltip("Seconds the bottom-left popup stays before it auto-HIDES. Hiding does NOT decline - " +
                 "the invite remains in the FriendsListPanel Requests list, and the host's pending " +
                 "invite clears on its own outgoing-invite timeout.")]
        [SerializeField] private float autoHideSeconds = 3f;

        [Header("Audio")]
        [Tooltip("Menu SFX category played when an invite appears.")]
        [SerializeField] private MenuAudioCategory inviteReceivedAudio = MenuAudioCategory.Confirmed;

        // The popup's parts, read by the Vessel Changer's crossing offer (ToyCrossingOffer), which copies this popup at
        // runtime the way the scoreboard's breath copies Play again, so one popup design carries both cards.
        internal TMP_Text NameText => inviterNameText;
        internal Image AvatarImage => inviterAvatarImage;
        internal Button AcceptButton => acceptButton;
        internal Button DeclineButton => declineButton;
        internal TMP_Text PartyCountText => partyCountText;
        internal KitDrain TimerBar => timerBar;

        private PartyInviteData? _pendingInvite;
        private float _timer;
        private bool _responding;

        // ─────────────────────────────────────────────────────────────────────
        // Unity Lifecycle
        // ─────────────────────────────────────────────────────────────────────

        void Awake()
        {
            if (canvasGroup == null)
                canvasGroup = GetComponent<CanvasGroup>();

            // Start visually hidden - the GO must stay active so OnEnable
            // can subscribe to the OnInviteReceived SOAP event.
            ShowPanel(false);

            acceptButton?.onClick.AddListener(OnAcceptPressed);
            declineButton?.onClick.AddListener(OnDeclinePressed);
        }

        void OnEnable()
        {
            if (connectionData?.OnInviteReceived != null)
                connectionData.OnInviteReceived.OnRaised += OnInviteReceived;
            else
                CSDebug.LogError(
                    "[INVITE-UI] connectionData or OnInviteReceived is NULL - cannot subscribe");

            // Also dismiss the popup if the same invite is resolved from a
            // different panel (e.g. FriendsListPanel Accept/Decline buttons).
            if (connectionData?.OnInviteResolved != null)
                connectionData.OnInviteResolved.OnRaised += OnInviteResolvedElsewhere;
        }

        void OnDisable()
        {
            if (connectionData?.OnInviteReceived != null)
                connectionData.OnInviteReceived.OnRaised -= OnInviteReceived;

            if (connectionData?.OnInviteResolved != null)
                connectionData.OnInviteResolved.OnRaised -= OnInviteResolvedElsewhere;
        }

        /// <summary>
        /// Called when AcceptInviteAsync or DeclineInviteAsync runs anywhere.
        /// Cancels the pending invite this popup is showing and hides it,
        /// so the user doesn't see a stale notification after handling the
        /// invite in FriendsListPanel.
        /// </summary>
        private void OnInviteResolvedElsewhere()
        {
            if (!_pendingInvite.HasValue && canvasGroup != null && canvasGroup.alpha == 0f)
                return;

            _pendingInvite = null;
            _responding = false;
            _timer = 0f;
            ShowPanel(false);
        }

        void Update()
        {
            if (!_pendingInvite.HasValue) return;

            // Unscaled so a paused / zero-timescale menu still hides the teaser.
            _timer += Time.unscaledDeltaTime;
            if (_timer >= autoHideSeconds)
            {
                // Auto-HIDE only - do NOT decline. The invite stays in the FriendsListPanel
                // Requests list for its own lifetime; the host's pending clears via its timeout.
                // (A newer invite would have already replaced _pendingInvite + reset the timer -
                // latest-wins is inherent in OnInviteReceived.)
                _pendingInvite = null;
                _timer = 0f;
                ShowPanel(false);
            }
        }

        void OnDestroy()
        {
            acceptButton?.onClick.RemoveListener(OnAcceptPressed);
            declineButton?.onClick.RemoveListener(OnDeclinePressed);
        }

        // ─────────────────────────────────────────────────────────────────────
        // SOAP Callback
        // ─────────────────────────────────────────────────────────────────────

        private void OnInviteReceived(PartyInviteData invite)
        {
            CSDebug.LogVerbose(CSLogChannel.Party,
                $"[INVITE-UI] OnInviteReceived from {invite.HostDisplayName}, " +
                $"SessionId: {invite.PartySessionId}");

            _pendingInvite = invite;
            _timer = 0f;
            _responding = false;

            if (inviterNameText != null)
                inviterNameText.text = invite.HostDisplayName;

            if (inviterAvatarImage != null)
            {
                var sprite = ResolveAvatarSprite(invite.HostAvatarId);
                if (sprite != null)
                    inviterAvatarImage.sprite = sprite;
            }

            if (partyCountText != null)
                partyCountText.text = PartyCountLabel(invite.HostPlayerId);
            if (timerBar != null)
                timerBar.Play(autoHideSeconds);

            SetButtonsInteractable(true);
            ShowPanel(true);

            AudioSystem.Instance?.PlayMenuAudio(inviteReceivedAudio);
        }

        // ─────────────────────────────────────────────────────────────────────
        // Button Handlers
        // ─────────────────────────────────────────────────────────────────────

        /// <summary>
        /// Accepts the pending invite. Delegates to <see cref="PartyInviteController.AcceptInviteAsync"/>.
        /// </summary>
        public void OnAcceptPressed()
        {
            if (_responding || !_pendingInvite.HasValue) return;
            _responding = true;

            SetButtonsInteractable(false);

            var invite = _pendingInvite.Value;
            _pendingInvite = null;

            AcceptAsync(invite);
        }

        /// <summary>
        /// Declines the pending invite. Delegates to <see cref="PartyInviteController.DeclineInviteAsync"/>.
        /// </summary>
        public void OnDeclinePressed()
        {
            if (_responding) return;
            _responding = true;

            SetButtonsInteractable(false);

            _pendingInvite = null;
            ShowPanel(false);

            DeclineAsync();
        }

        // ─────────────────────────────────────────────────────────────────────
        // Async Wrappers
        // ─────────────────────────────────────────────────────────────────────

        private async void AcceptAsync(PartyInviteData invite)
        {
            var controller = PartyInviteController.Instance;
            if (controller != null)
            {
                ShowPanel(false);
                await controller.AcceptInviteAsync(invite);
            }
            else
            {
                CSDebug.LogWarning("[PartyInviteNotificationPanel] PartyInviteController not available.");
                ShowPanel(false);
            }
        }

        private async void DeclineAsync()
        {
            var controller = PartyInviteController.Instance;
            if (controller != null)
            {
                await controller.DeclineInviteAsync();
            }
        }

        // ─────────────────────────────────────────────────────────────────────
        // Helpers
        // ─────────────────────────────────────────────────────────────────────

        private void ShowPanel(bool show)
        {
            if (canvasGroup == null) return;

            // Ensure the notification renders on top of all siblings
            // (guards against dynamic UI hierarchy changes from scene migrations).
            if (show)
                transform.SetAsLastSibling();

            bool appearing = show && canvasGroup.alpha < 0.01f;
            // A running entrance writes this same group every frame; stop it before hiding.
            if (!show && entrance) entrance.Finish();

            canvasGroup.alpha = show ? 1f : 0f;
            canvasGroup.blocksRaycasts = show;
            canvasGroup.interactable = show;

            if (appearing && entrance) entrance.Play();
        }

        private void SetButtonsInteractable(bool interactable)
        {
            if (acceptButton != null)
                acceptButton.interactable = interactable;
            if (declineButton != null)
                declineButton.interactable = interactable;
        }

        /// <summary>"Party 2 / 4" from the host's presence entry; empty when the host is not listed.</summary>
        private string PartyCountLabel(string hostPlayerId)
        {
            if (connectionData?.OnlinePlayers == null) return string.Empty;
            foreach (var player in connectionData.OnlinePlayers)
            {
                if (player.PlayerId != hostPlayerId) continue;
                return player.PartyMaxSlots > 0 ? $"Party {Mathf.Max(1, player.PartyMemberCount)} / {player.PartyMaxSlots}" : string.Empty;
            }
            return string.Empty;
        }

        private Sprite ResolveAvatarSprite(int avatarId)
        {
            if (profileIcons == null) return null;
            foreach (var icon in profileIcons.ProfileIcons)
            {
                if (icon.Id == avatarId)
                    return icon.IconSprite;
            }
            return null;
        }
    }
}
