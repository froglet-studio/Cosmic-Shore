using System;
using System.Collections;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What the cell just decided about its config, raised by <see cref="Cell.ConfigChosen"/>.
    /// </summary>
    public readonly struct CellConfigChange
    {
        public CellConfigChange(CellConfigDataSO config, bool isSwap, bool clearLooseTrailMass)
        {
            Config = config;
            IsSwap = isSwap;
            ClearLooseTrailMass = clearLooseTrailMass;
        }

        /// <summary>The config the cell is (or is becoming).</summary>
        public CellConfigDataSO Config { get; }

        /// <summary>True for a <see cref="Cell.RequestCellSwap"/> that is starting (the old world and its whole
        /// population are about to retire); false for the boot choice.</summary>
        public bool IsSwap { get; }

        /// <summary>The swap's "also retire the loose trail" flag (false for the boot choice).</summary>
        public bool ClearLooseTrailMass { get; }
    }

    /// <summary>
    /// The cell's networked CONFIG (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S1, decision 4): the host decides
    /// which config a cell is - the boot choice and every Cell Selector swap - and every guest becomes the
    /// same one. The transport is <see cref="CellNetworkSync"/>; this file is the cell's side of it, and the
    /// two seams the population syncs hook into (<see cref="ConfigChosen"/>, <see cref="PopulationReady"/>).
    ///
    /// <para><b>Inert unless asked for.</b> Only a cell whose <see cref="CellNetworkSync"/> has
    /// <c>hostDecidesConfig</c> on (Menu_Main's lava lamp) ever waits for, or routes to, the host. Offline,
    /// solo (the solo player is its own host), tool scenes and the minigame cells behave exactly as before:
    /// the authority rule is <see cref="FaunaNetworkSync.IsSimAuthority"/>, unchanged.</para>
    /// </summary>
    public partial class Cell
    {
        /// <summary>
        /// Raised when the cell's config is DECIDED: the boot choice (<c>AssignConfig</c>) and the START of every
        /// swap (before the old world retires). On the host this is what <see cref="CellNetworkSync"/> puts on the
        /// wire; a population sync clears its server-side book on an <see cref="CellConfigChange.IsSwap"/> here,
        /// because the old population is about to retire with the old world.
        /// </summary>
        public event Action<CellConfigChange> ConfigChosen;

        /// <summary>
        /// Raised when the cell can hold life for its current config: once, when life first starts (the
        /// first-crystal bootstrap), and again at the END of every swap, after the new world is laid and the
        /// spawner restarted. A guest's population syncs rebuild the host's flora slots and fauna HERE - not
        /// before, because anything placed during a swap is placed into the world that is retiring, or resolved
        /// against the config that is leaving.
        /// </summary>
        public event Action<Cell> PopulationReady;

        /// <summary>
        /// May replicated life be placed into this cell right now? It has a config, it is not mid-swap and life
        /// has started. A sync that is told "no" drops the event and replays its whole list on
        /// <see cref="PopulationReady"/>.
        /// <para>A guest of a host-decided cell that still stands on a config of its OWN (a world it grew before the
        /// join, or the host-config fallback's) says no as well: that world is about to be retired for the host's, and
        /// a slot's profile index or a creature placed now would resolve against, and be planted into, the wrong one.</para>
        /// </summary>
        public bool CanPlaceReplicatedLife =>
            cellConfigData && postInitilized && !_swapping &&
            (_configFromHost || ComputeWorldIsTheHosts(FaunaNetworkSync.IsSimAuthority, HostDecidesConfig, configFromHost: false));

        /// <summary>The pure rule (held by the ecology sync harness): the world a peer stands on is the one replicated
        /// life belongs in unless that peer is a guest of a host-decided cell whose config did not come from the host.</summary>
        public static bool ComputeWorldIsTheHosts(bool simAuthority, bool hostDecidesConfig, bool configFromHost) =>
            simAuthority || !hostDecidesConfig || configFromHost;

        /// <summary>The index of <paramref name="config"/> in this cell's <c>CellConfigs</c>, or -1. The config id
        /// on the wire is this index (S2's species catalog will name configs globally; until then the host and
        /// the guest load the same scene, so the same list).</summary>
        public int ConfigIndexOf(CellConfigDataSO config) =>
            config && CellConfigs != null ? CellConfigs.IndexOf(config) : -1;

        /// <summary>The config at <paramref name="index"/> in <c>CellConfigs</c>, or null when out of range.</summary>
        public CellConfigDataSO ConfigAt(int index) =>
            CellConfigs != null && index >= 0 && index < CellConfigs.Count ? CellConfigs[index] : null;

        /// <summary>True when the current config was taken from the host rather than chosen on this peer.</summary>
        public bool ConfigCameFromHost => _configFromHost && cellConfigData;

        /// <summary>True while the cell holds its boot back until the host's config arrives.</summary>
        public bool IsAwaitingHostConfig => _awaitingHostConfig;

        // The host's config, pinned before this peer chose one (consumed by AssignConfig).
        CellConfigDataSO _hostConfigPin;
        bool _configFromHost;
        bool _awaitingHostConfig;
        bool _hostConfigWaitExpired;
        Coroutine _hostConfigWait;

        [SerializeField, Tooltip("Networked lava lamp only (a CellNetworkSync with Host Decides Config): how long a " +
                                 "guest's cell holds its boot for the host's config before it chooses locally. A " +
                                 "fallback for a host whose cell never reaches this guest - the cell must never " +
                                 "stay empty.")]
        [Min(1f)] float hostConfigWaitSeconds = 10f;

        /// <summary>Where a <see cref="RequestCellSwap"/> goes.</summary>
        public enum SwapRoute : byte
        {
            /// <summary>This peer decides: offline, solo, the host, or a cell that does not replicate its config.</summary>
            Local = 0,
            /// <summary>A guest of a host-decided cell: the request goes to the host (a ServerRpc).</summary>
            AskHost = 1,
            /// <summary>A guest of a host-decided cell that cannot reach the host yet: nothing happens. A guest
            /// never swaps locally.</summary>
            Refuse = 2,
        }

        /// <summary>
        /// The pure routing rule (unit-tested): an authority swaps locally; a guest of a cell whose config the
        /// host decides asks the host when its sync is spawned and refuses otherwise; every other cell keeps its
        /// old local behaviour.
        /// </summary>
        public static SwapRoute ComputeSwapRoute(bool simAuthority, bool hostDecidesConfig, bool syncSpawned)
        {
            if (simAuthority || !hostDecidesConfig) return SwapRoute.Local;
            return syncSpawned ? SwapRoute.AskHost : SwapRoute.Refuse;
        }

        /// <summary>
        /// The pure boot rule (unit-tested): only a guest of a host-decided cell waits, only until the host's
        /// config is pinned, and only until the wait expires.
        /// </summary>
        public static bool ComputeWaitsForHostConfig(bool simAuthority, bool hostDecidesConfig, bool hasPin,
            bool waitExpired) =>
            !simAuthority && hostDecidesConfig && !hasPin && !waitExpired;

        bool HostDecidesConfig => TryGetComponent(out CellNetworkSync sync) && sync.HostDecidesConfig;

        SwapRoute CurrentSwapRoute =>
            ComputeSwapRoute(FaunaNetworkSync.IsSimAuthority, HostDecidesConfig,
                TryGetComponent(out CellNetworkSync sync) && sync.IsSpawned);

        /// <summary>True when a swap asked on this peer is decided by the host (the Cell Selector says so).</summary>
        public bool SwapIsDecidedByHost => CurrentSwapRoute != SwapRoute.Local;

        /// <summary>
        /// Called by <c>AssignConfig</c> before it chooses. True means "do not choose yet": a guest's cell holds its
        /// boot until <see cref="PinHostConfig"/> arrives (or the wait expires), exactly as an IntensityWise cell
        /// holds for the game config.
        /// </summary>
        bool HoldBootForHostConfig()
        {
            if (!ComputeWaitsForHostConfig(FaunaNetworkSync.IsSimAuthority, HostDecidesConfig,
                    _hostConfigPin, _hostConfigWaitExpired))
                return false;

            _awaitingHostConfig = true;
            if (_hostConfigWait == null && isActiveAndEnabled)
                _hostConfigWait = StartCoroutine(HostConfigWaitRoutine());
            CSDebug.LogVerbose(CSLogChannel.Ecology, $"[Cell {ID}] Config choice held for the host's config.");
            return true;
        }

        IEnumerator HostConfigWaitRoutine()
        {
            float deadline = Time.unscaledTime + hostConfigWaitSeconds;
            while (_awaitingHostConfig && Time.unscaledTime < deadline) yield return null;
            _hostConfigWait = null;
            if (!_awaitingHostConfig) yield break;

            CSDebug.LogWarning($"[Cell {ID}] The host's cell config did not arrive in {hostConfigWaitSeconds:F0}s - " +
                               "choosing locally so the cell is not left empty.");
            _hostConfigWaitExpired = true;
            _awaitingHostConfig = false;
            Initialize();
        }

        /// <summary>
        /// The host's config is <paramref name="config"/>. Before this peer has chosen, it is pinned and
        /// <c>AssignConfig</c> takes it (a held boot resumes now). After, the caller swaps instead
        /// (<see cref="ApplyHostConfigSwap"/>).
        /// </summary>
        public void PinHostConfig(CellConfigDataSO config)
        {
            if (!config) return;
            _hostConfigPin = config;
            if (!_awaitingHostConfig) return;

            _awaitingHostConfig = false;
            if (_hostConfigWait != null)
            {
                StopCoroutine(_hostConfigWait);
                _hostConfigWait = null;
            }
            Initialize();
        }

        /// <summary>Released when the cell stops being networked (despawn): the next boot chooses locally again.</summary>
        public void ReleaseHostConfig()
        {
            _hostConfigPin = null;
            _hostConfigWaitExpired = false;
            // The world this cell stands on is no longer "the host's": the host is gone. Left set, a guest that
            // joins ANOTHER host on the same config without a scene reload reads as "already took this host's pin"
            // (CellNetworkSync.DecideGuestConfigAction's Adopt) and keeps the first host's world under the second's.
            _configFromHost = false;
        }

        /// <summary>
        /// The host swapped (or this guest joined a host whose world differs from the one grown here): retire
        /// this peer's world and whole population and become <paramref name="config"/>. Bypasses the routing in
        /// <see cref="RequestCellSwap"/> - this IS the host's decision arriving. False when a swap is already in
        /// flight; the caller retries on <see cref="PopulationReady"/>.
        /// </summary>
        public bool ApplyHostConfigSwap(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            if (!BeginLocalSwap(config, clearLooseTrailMass)) return false;
            _configFromHost = true;
            return true;
        }

        /// <summary>Takes the pin, if it names a config in this cell's list (consumed by <c>AssignConfig</c>).</summary>
        int TakeHostConfigIndex()
        {
            int index = ConfigIndexOf(_hostConfigPin);
            _configFromHost = index >= 0;
            if (_hostConfigPin && index < 0)
                CSDebug.LogWarning($"[Cell {ID}] The host's config '{_hostConfigPin.name}' is not in this cell's " +
                                   "CellConfigs - choosing locally.");
            return index;
        }

        void RaiseConfigChosen(CellConfigDataSO config, bool isSwap, bool clearLooseTrailMass) =>
            ConfigChosen?.Invoke(new CellConfigChange(config, isSwap, clearLooseTrailMass));

        void RaisePopulationReady() => PopulationReady?.Invoke(this);
    }
}
