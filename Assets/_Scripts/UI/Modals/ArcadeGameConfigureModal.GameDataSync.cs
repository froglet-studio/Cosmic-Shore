using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using CosmicShore.Soap;
using Reflex.Attributes;
using TMPro;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.Serialization;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal (Docs/REFACTOR_BACKLOG.md M13): this region moved here verbatim from ArcadeGameConfigureModal.cs.
    public partial class ArcadeGameConfigureModal
    {
        #region GameData sync helpers

        void SyncGameDataConfig()
        {
            if (!gameData) return;

            SyncGameDataIntensity();

            if (gameData.SelectedPlayerCount)
                gameData.SelectedPlayerCount.Value = config.PlayerCount;

            SyncSwitchbackSeedMode();
            SyncWorldPick();
        }

        /// <summary>
        /// Writes the intensity the row SHOWS (<c>config.Intensity</c>) into GameDataSO. Called when the card opens or
        /// the row moves, and again at the launch (SyncAllGameDataForLaunch), because the menu re-seeds that shared
        /// field on its own schedule (MainMenuController.ConfigureMenuGameData writes menuIntensity, the reset paths
        /// write 1): a card re-opened on a remembered Intensity 4 and started without touching LB / RB launched at 1.
        /// Remembered, arena, weekly-challenge and quest-pinned values all live in config.Intensity already.
        /// </summary>
        void SyncGameDataIntensity()
        {
            if (gameData && gameData.SelectedIntensity && config != null)
                gameData.SelectedIntensity.Value = config.Intensity;
        }

        /// <summary>At the launch: the intensity the row shows, and Switchback's seed mode
        /// (ArcadeGameConfigureModal.SwitchbackSeedPicker.cs).</summary>
        void SyncLaunchTermsFromRow()
        {
            SyncGameDataIntensity();
            // The hull too, for the same reason: the menu's seed writes the shared hull as it writes the intensity,
            // and the scene re-reads the owner's hull from it (Player.PrepareForNewScene). A pilot who had claimed a
            // Dolphin flew the menu's Squirrel when the seed landed between the claim and Start (found by
            // ArcadeLaunchFidelityMatrixTests, "the menu's seed lands before Start", every arena card).
            if (config != null && config.SelectedShip) SyncGameDataShip(config.SelectedShip);
            SyncSwitchbackSeedMode();
            SyncWorldPick();
        }

        // The AI seats the lineup last drew, in ordinal order (scratch for the launch's check).
        readonly List<Domains> _shownAiDomains = new();

        /// <summary>
        /// At the launch: the AI seats go into the launch data exactly as the panel shows them
        /// (<see cref="ArcadeSeatTerms.WriteAiSeats"/>; the lineup draws with the same rules). Every roster redraw
        /// already reconciles the placements, so the reconcile here is a backstop that changes nothing; when it does
        /// change something, or the lineup drew a different roster, the player is about to fly a roster they never
        /// saw (Yash, 2026-12-05: an AI shown on Gold flew Jade), and that is said loudly with both rosters.
        /// </summary>
        void SyncLaunchRosterAsShown()
        {
            if (config == null || !gameData) return;

            var before = string.Join(",", config.AIDomains);
            if (ReconcileAiPlacements())
                CSDebug.LogError($"[ArcadeLaunch] The AI roster moved at Start: shown [{before}], launched " +
                                 $"[{string.Join(",", config.AIDomains)}] ({CurrentPartyHumanCount} humans, " +
                                 $"{config.PlayerCount} seats). The panel was not redrawn after the seat count changed.");

            else if (_activePanel && _activePanel.SeatLineup)
            {
                _shownAiDomains.Clear();
                foreach (var seat in _lineupSeats)
                    if (seat.Kind == ConfigureSeatLineup.SeatKind.Ai) _shownAiDomains.Add(seat.Domain);
                if (ArcadeSeatTerms.FirstMismatch(_shownAiDomains, config.AIDomains) >= 0)
                    CSDebug.LogError($"[ArcadeLaunch] The lineup showed AI on [{string.Join(",", _shownAiDomains)}] " +
                                     $"but the match seats them on [{string.Join(",", config.AIDomains)}].");
            }

            ArcadeSeatTerms.WriteAiSeats(config, gameData, OffersAIDifficulty, AllyHullPickerAvailable);
        }

        /// <summary>
        /// At the launch: hold the domain every human stands on now - what their chip on the panel shows - so the
        /// match seats them there (<see cref="LaunchDomainLock"/>). The host reads the server's own values, so a
        /// guest is held where the server has them, the same value their chip draws.
        /// </summary>
        void HoldLaunchDomains()
        {
            if (!gameData) return;
            gameData.LaunchDomains.Clear();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && p.IsSpawned && p.NetworkObject.IsPlayerObject && !p.IsInitializedAsAI &&
                    !p.NetIsAI.Value)
                    gameData.LaunchDomains.Hold(p.OwnerClientId, p.NetDomain.Value);
            gameData.LaunchDomains.LocalPicks = OwnDomainPickTrail();
        }

        void SyncGameDataShip(SO_Vessel ship)
        {
            if (!gameData || !gameData.selectedVesselClass)
                return;

            VesselClassType targetClass = ship ? ship.Class : VesselClassType.Dolphin;

            gameData.selectedVesselClass.Value = targetClass;

            if (gameData.VesselClassSelectedIndex)
                gameData.VesselClassSelectedIndex.Value = (int)targetClass;
        }

        /// <summary>
        /// Writes the selected vessel class directly to the local Player's
        /// NetDefaultVesselType NetworkVariable (owner-writable - legal from the
        /// owning client, unlike NetDomain). This ensures each client's vessel
        /// choice is propagated to the server independently of
        /// gameData.selectedVesselClass (which carries the host's choice).
        /// </summary>
        void SyncLocalPlayerVesselType(SO_Vessel ship, bool commit)
        {
            var localPlayer = commit ? ResolveLocalOwnedPlayer() : LocalOwnedPlayerQuiet();
            if (localPlayer == null)
            {
                // A provisional write (card open, carousel) can run before this machine's Player
                // exists: the default hull was dropped with a red error on every such open (Bug
                // Ledger E-908f18b36f, Andrew, Garrett, Shombith). It is re-asserted at the commit,
                // which is where a missing Player really means a wrong hull.
                if (!commit) return;
                CSDebug.LogError("[ArcadeConfigModal] Vessel selection DROPPED - no owned local Player " +
                               "resolved. NetDefaultVesselType not updated; spawn would use a stale class.");
                return;
            }

            localPlayer.NetDefaultVesselType.Value = ship ? ship.Class : VesselClassType.Dolphin;
        }

        #endregion
    }
}
