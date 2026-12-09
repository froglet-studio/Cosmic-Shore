using System;
using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Row entry for the Online section of FriendsListPanel.
    /// Shows avatar, username, lobby/match status, plus an Invite button and a
    /// Cancel/Kick (✕) button. The Invite button is shown only when the player can be
    /// invited (Online / IN PARTY). The ✕ is shown when an outgoing invite is pending
    /// (click = cancel the invite) OR the player is in YOUR party and you are the host
    /// (click = kick them). Sending an invite tints the row yellowish and pulses until
    /// the target accepts/declines/times out. Invite, cancel and kick all pass through
    /// a shared cooldown so the buttons can't be spam-clicked.
    ///
    /// <para>A third button, JOIN / SPECTATE, is ONE control with two verbs decided by the
    /// row's status (<see cref="JoinMode"/>): JOIN their party directly with no invite (blue;
    /// disabled while their party is full), or - when they are in a match - SPECTATE it
    /// (yellow eye), which is then the row's only live control. Both need the player to
    /// advertise a party session (<c>PartyPlayerData.PartySessionId</c>); without one the button
    /// is drawn inert rather than hidden, so "you cannot" reads differently from "there is no
    /// such thing". See Docs/PartySystem/SPECTATOR.md.</para>
    ///
    /// <para>What each state LOOKS like goes through the virtual Draw / SetPartShown hooks, so the
    /// style-B row (<see cref="KitOnlineRow"/>) draws the same states without a second copy of the
    /// invite, kick and join rules. This class draws the legacy look.</para>
    /// </summary>
    public class OnlineInfoEntry : MonoBehaviour, IFriendProfileSource
    {
        [Header("Display")]
        [SerializeField] private Image avatarIcon;
        [SerializeField] private TMP_Text usernameText;
        [SerializeField] private TMP_Text labelText;

        [Header("Invite / Cancel Buttons")]
        [Tooltip("The row background image. Receives the yellowish pending tint " +
                 "while an invite to this player is in-flight.")]
        [SerializeField] private Image backgroundImage;
        [Tooltip("Invite button. Click sends an invite to this player. Shown only " +
                 "while the player can be invited (Online / IN PARTY).")]
        [SerializeField] private Button inviteButton;
        [Tooltip("Cancel / Kick (✕) button. Shown while an outgoing invite is pending (click " +
                 "retracts it) OR when this player is in your party and you're the host (click " +
                 "kicks them). Leave unassigned to disable the affordance.")]
        [SerializeField] private Button cancelButton;

        [Header("Join / Spectate Button")]
        [Tooltip("ONE button, two verbs. JOIN (blue): join this player's party directly, no invite " +
                 "- shown whenever they advertise a party session and are not already in yours, " +
                 "DISABLED while their party is full. SPECTATE (yellow eye): when they are in a " +
                 "match it is the ONLY control left on the row and watches their game. Leave " +
                 "unassigned to disable both affordances.")]
        [SerializeField] private Button joinButton;
        [Tooltip("The join button's icon Image - swapped between joinSprite and spectateSprite " +
                 "and tinted joinTint / spectateTint. Defaults to the button's own Image.")]
        [SerializeField] private Image joinButtonIcon;
        [SerializeField] private Sprite joinSprite;
        [SerializeField] private Sprite spectateSprite;
        [Tooltip("Icon tint in JOIN mode (blue).")]
        [SerializeField] private Color joinTint = new(0.4f, 0.885f, 1f, 1f);
        [Tooltip("Icon tint in SPECTATE mode (yellow).")]
        [SerializeField] private Color spectateTint = new(1f, 0.85f, 0.25f, 1f);
        [Tooltip("Icon alpha while the button is shown but cannot be pressed (party full, no session).")]
        [SerializeField, Range(0f, 1f)] private float joinDisabledAlpha = 0.35f;

        [Header("Status Colors (applied to Label Text)")]
        [SerializeField] private Color onlineColor = Color.white;
        [SerializeField] private Color inLobbyColor = new(0.4f, 0.8f, 1f, 1f);
        [SerializeField] private Color inMatchColor = new(0.9f, 0.2f, 0.2f, 1f);
        [SerializeField] private Color lobbyFullColor = new(0.5f, 0.5f, 0.5f, 1f);
        [Tooltip("Label colour when this player is already in the local player's party (non-invitable).")]
        [SerializeField] private Color inYourPartyColor = new(0.6f, 0.9f, 0.6f, 1f);

        [Header("Row Tints")]
        [Tooltip("Background tint when no invite is pending.")]
        [SerializeField] private Color defaultTint = Color.white;
        [Tooltip("Background tint while an invite is in-flight (awaiting response). Pulses between this and pendingInviteTintBright.")]
        [SerializeField] private Color pendingInviteTint = new(1f, 0.75f, 0.1f, 1f);
        [Tooltip("Bright end of the pending-tint pulse.")]
        [SerializeField] private Color pendingInviteTintBright = new(1f, 0.95f, 0.5f, 1f);
        [Tooltip("Background tint when this row cannot be invited (in-match / lobby-full).")]
        [SerializeField] private Color disabledTint = new(0.35f, 0.35f, 0.35f, 1f);

        [Header("Pending Pulse")]
        [Tooltip("Seconds for one full pulse cycle (default→bright→default).")]
        [SerializeField] private float pendingPulsePeriodSeconds = 1.1f;
        [Tooltip("Text label shown while invite is pending.")]
        [SerializeField] private string pendingRequestLabel = "PENDING REQUEST";

        [Header("Entry Animation")]
        [Tooltip("Seconds to fade in on spawn (uses CanvasGroup if present).")]
        [SerializeField] private float entryFadeInSeconds = 0.25f;
        [Tooltip("Duration of the invite-click punch scale.")]
        [SerializeField] private float invitePressPunchSeconds = 0.2f;
        [Tooltip("Scale multiplier at the peak of the invite-click punch.")]
        [SerializeField] private float invitePressPunchScale = 1.08f;

        [Header("Anti-Spam")]
        [Tooltip("Minimum seconds between consecutive invite/cancel actions on this row. " +
                 "Throttles double-taps and rapid invite↔cancel toggling so the buttons " +
                 "can't be spam-clicked. Shared by both buttons.")]
        [SerializeField] private float actionCooldownSeconds = 0.4f;

        public enum Status { Online = 0, InLobby = 1, InMatch = 2, LobbyFull = 3, InYourParty = 4 }

        /// <summary>What the row's join/spectate button is doing for this player.</summary>
        public enum JoinMode
        {
            /// <summary>No button - already in your party, or nothing to join.</summary>
            Hidden = 0,
            /// <summary>JOIN their party directly.</summary>
            Join = 1,
            /// <summary>JOIN drawn but inert - their party is full.</summary>
            JoinDisabled = 2,
            /// <summary>SPECTATE their match (the only control on the row).</summary>
            Spectate = 3,
            /// <summary>SPECTATE drawn but inert - in a match that advertises no session.</summary>
            SpectateDisabled = 4,
        }

        string _playerId;
        string _displayName;
        Sprite _avatar;
        Action<string> _onInvite;
        Action<string> _onCancel;
        Action<string> _onKick;
        Action<string> _onJoin;
        Action<string> _onSpectate;
        bool _invitable;
        bool _kickable;
        JoinMode _joinMode = JoinMode.Hidden;
        Status _lastStatus;
        int _lastPartyMemberCount;
        int _lastPartyMaxSlots;
        string _lastMatchName;
        bool _isPending;
        float _nextActionAllowedTime;
        Coroutine _pulseCoroutine;
        CanvasGroup _canvasGroup;

        public string PlayerId => _playerId;

        /// <summary>The status the row last drew (FriendsListPanel groups rows by it, Rev 40 E).</summary>
        public Status CurrentStatus => _lastStatus;

        /// <summary>What the row's join / spectate button does now.</summary>
        public JoinMode CurrentJoinMode => _joinMode;

        /// <summary>True while our invite to this pilot is out (the row shows its cancel).</summary>
        public bool IsInvitePending => _isPending;

        /// <summary>Raised after the row's pilot, status or invite state changes (the profile popup follows it).</summary>
        public event Action ProfileChanged;

        /// <summary>The row as a profile (Rev 7, <see cref="FriendProfilePopup"/>): the same state the row draws.</summary>
        public bool TryGetProfile(out FriendProfile profile)
        {
            profile = new FriendProfile(_playerId, _displayName, _avatar, null, _lastStatus, _lastPartyMemberCount,
                                        _lastPartyMaxSlots, _lastMatchName, _invitable && !_isPending, _isPending, _joinMode,
                                        _titleCard);
            return !string.IsNullOrEmpty(_playerId);
        }

        string _titleCard = string.Empty;

        /// <summary>The pilot's title card (TitleCardData compact form) as their presence published it; empty: none
        /// (Rev 186 Seen). The row draws its banner title; the profile popup draws the card.</summary>
        public string TitleCard => _titleCard;

        /// <summary>Sets the pilot's title card (after <see cref="Populate"/>, which keeps it). Empty clears it.</summary>
        public void SetTitleCard(string compact)
        {
            compact ??= string.Empty;
            if (compact == _titleCard) return;
            _titleCard = compact;
            DrawTitleCard(compact);
            ProfileChanged?.Invoke();
        }

        /// <summary>Draws the pilot's banner title on the row. Legacy rows draw nothing.</summary>
        protected virtual void DrawTitleCard(string compact) { }

        /// <summary>The profile popup's INVITE: exactly this row's Invite press (cooldown, pending look and all).</summary>
        public void RequestInvite()
        {
            if (!_isPending) HandleInviteClicked();
        }

        /// <summary>The profile popup's JOIN / SPECTATE: exactly this row's join press.</summary>
        public void RequestJoin()
        {
            if (_joinMode == JoinMode.Join || _joinMode == JoinMode.Spectate) HandleJoinClicked();
        }

        protected Button InviteButton => inviteButton;
        protected Button CancelButton => cancelButton;
        protected Button JoinButton => joinButton;
        protected TMP_Text LabelText => labelText;

        /// <summary>Shows or hides one of the row's buttons. Legacy: the GameObject.</summary>
        protected virtual void SetPartShown(Component part, bool shown) => part.gameObject.SetActive(shown);

        /// <summary>Writes the status line. <paramref name="color"/> is the legacy palette's colour.</summary>
        protected virtual void DrawLabel(Status status, bool pending, string text, Color color)
        {
            if (!labelText) return;
            labelText.text = text;
            labelText.color = color;
        }

        /// <summary>Paints the join / spectate button for its verb and whether it can be pressed.</summary>
        protected virtual void DrawJoinButton(bool spectate, bool live)
        {
            var icon = joinButtonIcon ? joinButtonIcon : joinButton.GetComponent<Image>();
            if (!icon) return;

            var sprite = spectate ? spectateSprite : joinSprite;
            if (sprite) icon.sprite = sprite;
            var tint = spectate ? spectateTint : joinTint;
            if (!live) tint.a *= joinDisabledAlpha;
            icon.color = tint;
        }

        /// <summary>Called whenever the row enters or leaves the invite-pending state.</summary>
        protected virtual void OnInvitePendingChanged(bool pending) { }

        /// <summary>
        /// Populates the entry with online player data.
        /// </summary>
        /// <param name="playerId">Remote player's UGS player ID.</param>
        /// <param name="displayName">Display name shown next to avatar.</param>
        /// <param name="avatar">Resolved avatar sprite (may be null).</param>
        /// <param name="status">High-level status bucket.</param>
        /// <param name="partyMemberCount">Members in their party (for InLobby/LobbyFull).</param>
        /// <param name="partyMaxSlots">Max party slots (for InLobby/LobbyFull rendering).</param>
        /// <param name="matchName">Match name text (for InMatch status).</param>
        /// <param name="onInvite">Invite callback; null (or a non-invitable status) hides the Invite button.</param>
        /// <param name="onCancel">Cancel-invite callback, fired by the ✕ while an invite is pending.</param>
        /// <param name="onKick">Kick callback; pass non-null only for a kickable party member (host view) - its presence shows the ✕ in kick mode.</param>
        /// <param name="joinMode">What the join/spectate button does for this row (see <see cref="JoinMode"/>).</param>
        /// <param name="onJoin">Direct-join callback for <see cref="JoinMode.Join"/>.</param>
        /// <param name="onSpectate">Spectate callback for <see cref="JoinMode.Spectate"/>.</param>
        public void Populate(
            string playerId,
            string displayName,
            Sprite avatar,
            Status status,
            int partyMemberCount,
            int partyMaxSlots,
            string matchName,
            Action<string> onInvite,
            Action<string> onCancel = null,
            Action<string> onKick = null,
            JoinMode joinMode = JoinMode.Hidden,
            Action<string> onJoin = null,
            Action<string> onSpectate = null)
        {
            _playerId = playerId;
            _displayName = displayName;
            _avatar = avatar;
            _onInvite = onInvite;
            _onCancel = onCancel;
            _onKick = onKick;
            _onJoin = onJoin;
            _onSpectate = onSpectate;

            if (usernameText)
                usernameText.text = displayName ?? "Unknown";

            if (avatarIcon)
            {
                avatarIcon.sprite = avatar;
                avatarIcon.enabled = avatar != null;
            }

            SetStatus(status, partyMemberCount, partyMaxSlots, matchName);

            // Invite button shows ONLY when the status permits an invite
            // (Online / InLobby) and a callback is provided - hidden otherwise.
            _invitable = onInvite != null &&
                         (status == Status.Online || status == Status.InLobby);

            // Kick affordance: this row is a kickable member of MY party.
            // FriendsListPanel passes onKick only when I'm the host.
            _kickable = onKick != null;

            if (inviteButton)
            {
                inviteButton.onClick.RemoveAllListeners();
                if (_invitable)
                    inviteButton.onClick.AddListener(HandleInviteClicked);
                inviteButton.interactable = _invitable;
                SetPartShown(inviteButton, _invitable);
            }

            // Cancel / Kick (✕) - one button, two roles. Wired once; visible when an
            // invite is pending (cancel) OR this is a kickable party member (kick). The
            // pending case is (re)applied by FriendsListPanel via SetInvitePending right
            // after Populate, so here we only seed the kick-mode visibility.
            if (cancelButton)
            {
                cancelButton.onClick.RemoveAllListeners();
                cancelButton.onClick.AddListener(HandleCancelClicked);
                cancelButton.interactable = true;
                SetPartShown(cancelButton, _kickable);
            }

            // Join / Spectate - one button, two verbs (see JoinMode). In a MATCH it is the only
            // control left on the row: a pilot mid-game can be watched but not invited or kicked.
            ApplyJoinMode(joinMode);

            // Reset visual pending state when re-populating (unless
            // FriendsListPanel explicitly re-applies it via SetInvitePending).
            StopPulse();
            _isPending = false;
            ApplyRowTint(RowIsLive ? defaultTint : disabledTint);
            OnInvitePendingChanged(false);
            ProfileChanged?.Invoke();
        }

        /// <summary>The row reads as live when ANY of its controls can be pressed.</summary>
        bool RowIsLive =>
            _invitable || _joinMode == JoinMode.Join || _joinMode == JoinMode.Spectate;

        void ApplyJoinMode(JoinMode mode)
        {
            _joinMode = mode;
            if (!joinButton) return;

            bool shown = mode != JoinMode.Hidden;
            bool live  = mode == JoinMode.Join || mode == JoinMode.Spectate;
            bool spectate = mode == JoinMode.Spectate || mode == JoinMode.SpectateDisabled;

            joinButton.onClick.RemoveAllListeners();
            if (live) joinButton.onClick.AddListener(HandleJoinClicked);
            joinButton.interactable = live;
            SetPartShown(joinButton, shown);
            DrawJoinButton(spectate, live);
        }

        public void SetStatus(Status status, int partyMemberCount = 0, int partyMaxSlots = 0, string matchName = null)
        {
            _lastStatus = status;
            _lastPartyMemberCount = partyMemberCount;
            _lastPartyMaxSlots = partyMaxSlots;
            _lastMatchName = matchName;

            // While pending, the label is overridden - don't clobber it.
            if (!_isPending) ApplyStatusLabel(status, partyMemberCount, partyMaxSlots, matchName);
            ProfileChanged?.Invoke();
        }

        void ApplyStatusLabel(Status status, int partyMemberCount, int partyMaxSlots, string matchName)
        {
            string text;
            Color color;

            switch (status)
            {
                case Status.InLobby:
                    text = partyMaxSlots > 0
                        ? $"IN PARTY {partyMemberCount}/{partyMaxSlots}"
                        : "IN PARTY";
                    color = inLobbyColor;
                    break;
                case Status.LobbyFull:
                    text = "PARTY FULL";
                    color = lobbyFullColor;
                    break;
                case Status.InMatch:
                    text = string.IsNullOrEmpty(matchName)
                        ? "IN A MATCH"
                        : $"IN A MATCH - {matchName.ToUpperInvariant()}";
                    color = inMatchColor;
                    break;
                case Status.InYourParty:
                    text = partyMaxSlots > 0
                        ? $"IN YOUR PARTY {partyMemberCount}/{partyMaxSlots}"
                        : "IN YOUR PARTY";
                    color = inYourPartyColor;
                    break;
                default:
                    text = "ONLINE";
                    color = onlineColor;
                    break;
            }

            DrawLabel(status, false, text, color);
        }

        /// <summary>
        /// Marks the row as "invite pending" - tints the background yellowish,
        /// swaps the label to "PENDING REQUEST", starts the pulse animation,
        /// and disables further invite clicks until reset.
        /// </summary>
        public void SetInvitePending()
        {
            if (inviteButton) SetPartShown(inviteButton, false);
            if (cancelButton) SetPartShown(cancelButton, true);
            // Two ways to end up in the same party is one too many: while our invite is out,
            // the direct join stands down (the ✕ retracts the invite if they change their mind).
            if (joinButton) SetPartShown(joinButton, false);

            _isPending = true;

            DrawLabel(_lastStatus, true, pendingRequestLabel, pendingInviteTintBright);
            OnInvitePendingChanged(true);

            StopPulse();
            if (isActiveAndEnabled)
                _pulseCoroutine = StartCoroutine(PulsePending());
            else
                ApplyRowTint(pendingInviteTint);
            ProfileChanged?.Invoke();
        }

        /// <summary>Restores the row to its post-populate state.</summary>
        public void ResetInviteState()
        {
            StopPulse();
            _isPending = false;

            // The ✕ stays visible only if this row is a kickable party member.
            if (cancelButton) SetPartShown(cancelButton, _kickable);
            if (inviteButton)
            {
                inviteButton.interactable = _invitable;
                SetPartShown(inviteButton, _invitable);
            }
            ApplyJoinMode(_joinMode);
            ApplyRowTint(RowIsLive ? defaultTint : disabledTint);

            // Restore the proper status label.
            ApplyStatusLabel(_lastStatus, _lastPartyMemberCount, _lastPartyMaxSlots, _lastMatchName);
            OnInvitePendingChanged(false);
            ProfileChanged?.Invoke();
        }

        IEnumerator PulsePending()
        {
            float period = Mathf.Max(0.1f, pendingPulsePeriodSeconds);
            float elapsed = 0f;

            while (_isPending)
            {
                // sin wave 0→1→0 over the period.
                float t = 0.5f * (1f + Mathf.Sin((elapsed / period) * Mathf.PI * 2f - Mathf.PI * 0.5f));
                ApplyRowTint(Color.Lerp(pendingInviteTint, pendingInviteTintBright, t));

                elapsed += Time.unscaledDeltaTime;
                yield return null;
            }
        }

        void StopPulse()
        {
            if (_pulseCoroutine != null)
            {
                StopCoroutine(_pulseCoroutine);
                _pulseCoroutine = null;
            }
        }

        void OnEnable()
        {
            if (_isPending && _pulseCoroutine == null)
                _pulseCoroutine = StartCoroutine(PulsePending());

            StartCoroutine(FadeIn());
        }

        void OnDisable()
        {
            StopPulse();
        }

        IEnumerator FadeIn()
        {
            if (entryFadeInSeconds <= 0f) yield break;

            if (!_canvasGroup)
                _canvasGroup = GetComponent<CanvasGroup>();
            if (!_canvasGroup) yield break;

            _canvasGroup.alpha = 0f;

            float elapsed = 0f;
            while (elapsed < entryFadeInSeconds)
            {
                elapsed += Time.unscaledDeltaTime;
                _canvasGroup.alpha = Mathf.Clamp01(elapsed / entryFadeInSeconds);
                yield return null;
            }
            _canvasGroup.alpha = 1f;
        }

        protected virtual void ApplyRowTint(Color c)
        {
            if (backgroundImage) backgroundImage.color = c;
        }

        void HandleInviteClicked()
        {
            if (!_invitable) return;
            if (!TryBeginAction()) return;
            StartCoroutine(PunchScale(transform));
            SetInvitePending();
            _onInvite?.Invoke(_playerId);
        }

        void HandleJoinClicked()
        {
            if (!TryBeginAction()) return;
            StartCoroutine(PunchScale(transform));

            switch (_joinMode)
            {
                case JoinMode.Join:
                    // Joining moves THIS machine into their session; the whole panel goes with
                    // it, so there is nothing to keep pressable here.
                    if (joinButton) joinButton.interactable = false;
                    _onJoin?.Invoke(_playerId);
                    break;
                case JoinMode.Spectate:
                    if (joinButton) joinButton.interactable = false;
                    _onSpectate?.Invoke(_playerId);
                    break;
            }
        }

        void HandleCancelClicked()
        {
            if (!TryBeginAction()) return;

            if (_isPending)
            {
                // Retract the pending invite. ResetInviteState (also driven by
                // OutgoingInviteCleared) reverts the row to its online state; call it
                // optimistically too so the ✕ feels instant.
                _onCancel?.Invoke(_playerId);
                ResetInviteState();
            }
            else if (_kickable)
            {
                // Kick this member from my party. The host's RemovePartyMember +
                // OnPartyMemberKicked refresh re-renders the row; hide the ✕ immediately
                // so it can't be re-clicked during the async gap.
                _onKick?.Invoke(_playerId);
                if (cancelButton) SetPartShown(cancelButton, false);
            }
        }

        /// <summary>
        /// Anti-spam gate shared by the Invite and Cancel buttons. Returns false (and
        /// ignores the click) when called within <see cref="actionCooldownSeconds"/> of the
        /// previous accepted action; otherwise arms the next cooldown window and returns true.
        /// Unscaled so it still throttles while the menu is paused (timeScale 0).
        /// </summary>
        bool TryBeginAction()
        {
            if (Time.unscaledTime < _nextActionAllowedTime)
                return false;
            _nextActionAllowedTime = Time.unscaledTime + Mathf.Max(0f, actionCooldownSeconds);
            return true;
        }

        IEnumerator PunchScale(Transform target)
        {
            if (!target) yield break;

            Vector3 baseScale = target.localScale;
            Vector3 peakScale = baseScale * Mathf.Max(1.01f, invitePressPunchScale);
            float half = Mathf.Max(0.02f, invitePressPunchSeconds * 0.5f);
            float elapsed = 0f;

            while (elapsed < half && target)
            {
                elapsed += Time.unscaledDeltaTime;
                target.localScale = Vector3.Lerp(baseScale, peakScale, elapsed / half);
                yield return null;
            }
            if (!target) yield break;

            elapsed = 0f;
            while (elapsed < half && target)
            {
                elapsed += Time.unscaledDeltaTime;
                target.localScale = Vector3.Lerp(peakScale, baseScale, elapsed / half);
                yield return null;
            }
            if (target) target.localScale = baseScale;
        }
    }
}
