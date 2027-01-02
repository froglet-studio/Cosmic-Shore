using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: a domain pick made before the local Player is resolved waits for it.
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>
        /// How long a domain pick waits for the local Player before it is reported as dropped. A guest's card opens
        /// from the host's lobby change, which can land before this copy has paired its own Player (after a party
        /// join or a return from a match); the pairing follows within a few frames to a couple of seconds.
        /// </summary>
        const float PendingDomainPickSeconds = 10f;

        bool _hasPendingDomainPick;
        Domains _pendingDomainPick;
        OwnDomainPick _pendingDomainPickBy;
        SO_ArcadeGame _pendingDomainPickGame;
        float _pendingDomainPickSince;

        /// <summary>
        /// Hold a pick that cannot reach the server yet: no owned local Player resolved. It was dropped before
        /// (Bug Ledger E-9befe1d612, Garrett's and Andrew's machines): the remembered domain a guest restores when
        /// the host opens a card was lost, and the guest flew the Jade default unless they picked again by hand.
        /// The tile is not lit while the pick waits (the screen still shows only what the server holds); the
        /// newest pick wins.
        /// </summary>
        void ParkDomainPick(Domains domain, OwnDomainPick by)
        {
            _hasPendingDomainPick = true;
            _pendingDomainPick = domain;
            _pendingDomainPickBy = by;
            _pendingDomainPickGame = _selectedGame;
            _pendingDomainPickSince = Time.unscaledTime;
        }

        /// <summary>
        /// Send the parked pick the first frame the local Player resolves, through
        /// <see cref="HandleDomainSelected"/> so it is the same server request a tap makes. A pick for a card no
        /// longer open is forgotten; one that outwaits <see cref="PendingDomainPickSeconds"/> is reported, as the
        /// drop was, because the player is then on a domain the screen does not show.
        /// </summary>
        void TickPendingDomainPick()
        {
            if (!_hasPendingDomainPick) return;
            if (_selectedGame != _pendingDomainPickGame || DomainSetByChallenge)
            {
                _hasPendingDomainPick = false;
                return;
            }

            // A host arming Add AI meanwhile turns a tile tap into "put a bot here": wait, never place a bot.
            if (!_addAiArmed && ResolveLocalOwnedPlayer() != null)
            {
                _hasPendingDomainPick = false;
                HandleDomainSelected(_pendingDomainPick, _pendingDomainPickBy);
                return;
            }

            if (Time.unscaledTime - _pendingDomainPickSince < PendingDomainPickSeconds) return;
            _hasPendingDomainPick = false;
            CSDebug.LogError($"[ArcadeConfigModal] Domain pick '{_pendingDomainPick}' DROPPED - no owned local " +
                             $"Player resolved within {PendingDomainPickSeconds:0} s (pair-init incomplete?). " +
                             "Pick not sent to server; tile selection unchanged.");
        }
    }
}
