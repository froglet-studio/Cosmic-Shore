using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Server-authoritative phase + dominant-domain replication for a <see cref="Cell"/>.
    /// Cell drives its own phase compute locally (see <see cref="Cell.Update"/>); this
    /// component's job is replication only:
    ///
    ///   - Server: mirror Cell.Phase + Cell.DominantDomain into NetworkVariables every
    ///     tick so clients see the authoritative values.
    ///   - Client: on NetworkVariable change, overwrite Cell's locally-computed values
    ///     with the server's via <see cref="Cell.ApplyAuthoritativePhaseAndDomain"/>.
    ///   - Both: the config's authored STARTING controller (<see cref="Cell.StartingController"/>)
    ///     is resolved on the server - against the host's pilot - and pinned on clients, so
    ///     an unclaimed cell spawns ONE colour on every peer instead of each client's own.
    ///
    /// Flora and fauna spawning is non-deterministic per-side (each client runs its own
    /// IntensityWiseLifeSpawner with local Random.value rolls), so per-side LiveBlockCount
    /// drifts. Server replication keeps shared gameplay rules (fauna goals, weights,
    /// danger immunity) consistent on top of that drift.
    ///
    /// This component is OPTIONAL: Cell works without it in single-player or in scenes
    /// where the Cell GameObject has no NetworkObject. Add it (alongside a NetworkObject)
    /// to scene-placed Cells in networked game scenes (SkimRace, Joust, etc.) to get
    /// server-authoritative phase across all clients.
    ///
    /// <para><b>The host-decided config (<see cref="HostDecidesConfig"/>, Menu_Main's lava lamp;
    /// Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S1).</b> The host's config choice - the boot roll and
    /// every Cell Selector swap - goes on the wire as a <see cref="CellConfigChoice"/> (an index into
    /// the cell's own <c>CellConfigs</c>, and a swap counter so a re-pick of the same config, the
    /// reset, replicates too). A guest's cell holds its boot until it arrives
    /// (<see cref="Cell.PinHostConfig"/>); a guest that already grew a world of its own before the
    /// join, or sees the host swap, retires its world and whole population and becomes the host's
    /// (<see cref="Cell.ApplyHostConfigSwap"/>). The population syncs then rebuild on
    /// <see cref="Cell.PopulationReady"/>. A guest's swap request is sent to the host
    /// (<see cref="AskHostToSwap"/>); the guest never swaps locally. Off on every other cell, which
    /// keeps choosing its config per peer as before.</para>
    /// </summary>
    [RequireComponent(typeof(Cell))]
    public class CellNetworkSync : NetworkBehaviour
    {
        [Tooltip("Server-side mirror interval. Lower = phase changes propagate faster, " +
                 "higher = less bandwidth.")]
        [Min(0.05f)] [SerializeField] float serverMirrorIntervalSeconds = 0.5f;

        [SerializeField] Cell cell;

        [Tooltip("The HOST decides this cell's config (the boot choice and every Cell Selector swap) and every " +
                 "guest becomes it, retiring its own world and population first. On for Menu_Main's lava lamp; off " +
                 "for the minigame cells, which choose per peer from the replicated game config.")]
        [SerializeField] bool hostDecidesConfig;

        /// <summary>
        /// The host's config choice on the wire. <see cref="Index"/> is an index into the cell's
        /// <c>CellConfigs</c> (-1 = not chosen yet); <see cref="Epoch"/> counts the host's swaps, so a swap
        /// to the config the cell already is (the freestyle reset) still reaches every guest.
        /// </summary>
        public struct CellConfigChoice : INetworkSerializable, System.IEquatable<CellConfigChoice>
        {
            public short Index;
            public ushort Epoch;
            public bool ClearLooseTrailMass;

            public static CellConfigChoice None => new() { Index = -1 };

            public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
            {
                serializer.SerializeValue(ref Index);
                serializer.SerializeValue(ref Epoch);
                serializer.SerializeValue(ref ClearLooseTrailMass);
            }

            public bool Equals(CellConfigChoice other) =>
                Index == other.Index && Epoch == other.Epoch && ClearLooseTrailMass == other.ClearLooseTrailMass;

            public override bool Equals(object obj) => obj is CellConfigChoice other && Equals(other);
            public override int GetHashCode() => (Index << 17) ^ (Epoch << 1) ^ (ClearLooseTrailMass ? 1 : 0);
        }

        /// <summary>What a guest does with the host's <see cref="CellConfigChoice"/>.</summary>
        public enum GuestConfigAction : byte
        {
            /// <summary>Nothing: the host has not chosen, or this guest already is the host's choice.</summary>
            None = 0,
            /// <summary>This guest has not chosen yet: pin the host's config, the boot takes it.</summary>
            Pin = 1,
            /// <summary>This guest's world differs (another config, a reset, or a world grown before the
            /// join): retire it and become the host's.</summary>
            Swap = 2,
            /// <summary>A swap is in flight here: decide again when it ends (<see cref="Cell.PopulationReady"/>).</summary>
            Wait = 3,
            /// <summary>Already the host's config, taken from the host: record the epoch, nothing to rebuild.</summary>
            Adopt = 4,
        }

        /// <summary>
        /// The pure guest rule (unit-tested). <paramref name="localIndex"/> is the guest's current config index
        /// (-1 = none yet); <paramref name="appliedEpoch"/> the host epoch this guest last became (-1 = never).
        /// </summary>
        public static GuestConfigAction DecideGuestConfigAction(CellConfigChoice host, int localIndex,
            bool localFromHost, bool swapping, int appliedEpoch)
        {
            if (host.Index < 0) return GuestConfigAction.None;
            if (localIndex < 0) return GuestConfigAction.Pin;
            if (swapping) return GuestConfigAction.Wait;
            if (localIndex == host.Index)
            {
                if (appliedEpoch == host.Epoch) return GuestConfigAction.None;
                // The boot took the host's pin: same world, nothing to tear down.
                if (appliedEpoch < 0 && localFromHost) return GuestConfigAction.Adopt;
            }
            return GuestConfigAction.Swap;
        }

        /// <summary>True when this cell's config is the host's to decide (Menu_Main's lava lamp).</summary>
        public bool HostDecidesConfig => hostDecidesConfig;

        readonly NetworkVariable<CellConfigChoice> _netConfig = new(CellConfigChoice.None);
        int _appliedEpoch = -1;
        bool _subscribed;
        bool _guestReconcilePending;

        readonly NetworkVariable<int> _netLiveBlockCount = new(0);
        readonly NetworkVariable<CellPhase> _netPhase = new(CellPhase.Calm);
        readonly NetworkVariable<Domains> _netDominantDomain = new(Domains.Blue);
        readonly NetworkVariable<Domains> _netStartingController = new(Domains.Blue);

        float _nextMirrorAt;

        void Awake()
        {
            if (!cell) cell = GetComponent<Cell>();
        }

        public override void OnNetworkSpawn()
        {
            if (hostDecidesConfig && cell)
            {
                _netConfig.OnValueChanged += OnNetConfigChanged;
                cell.ConfigChosen += OnCellConfigChosen;
                cell.PopulationReady += OnCellPopulationReady;
                _subscribed = true;
                _appliedEpoch = -1;

                // The host publishes the config it already stands on (its Relay host starts after the menu
                // has loaded and chosen, B36); a guest reconciles with the value it arrived with.
                // A guest reconciles on its next Update, NOT here. Reconciling can resume the cell's boot or start a
                // swap synchronously, and this component spawns before its siblings on the same NetworkObject
                // (FloraNetworkSync, FaunaPopulationSync): a boot resumed from inside this callback seeds the world
                // while the flora list is not spawned yet, so the client gate (FloraNetworkSync.CanReplicate) lets
                // the guest plant every replicated species itself, and then the host's list plants them again; and a
                // swap started here raises Cell.ConfigChosen before either population sync has subscribed to it.
                if (IsServer) PublishConfig(cell.Config, swapped: false, clearLooseTrailMass: false);
                else _guestReconcilePending = true;
            }

            _netPhase.OnValueChanged += OnNetPhaseChanged;
            _netDominantDomain.OnValueChanged += OnNetDominantDomainChanged;
            _netStartingController.OnValueChanged += OnNetStartingControllerChanged;

            // Late-joiners arrive with NetworkVariables already at server's last value
            // but no OnValueChanged event. Apply once on spawn so the joining client's
            // Cell lines up with server immediately rather than waiting for the next
            // server-side mirror tick.
            if (!IsServer && cell)
            {
                // Pin the client's DominantDomain read to the server's answer - fauna
                // spawn color and node-control consumers must match the server even
                // when client-local trail reconstruction drifts near the nucleus
                // boundary. Cell.Update keeps recomputing phase locally; the pinned
                // dominant read overrides only the control answer.
                cell.SetReplicatedDominantDomain(_netDominantDomain.Value);
                cell.SetReplicatedStartingController(_netStartingController.Value);
                cell.ApplyAuthoritativePhaseAndDomain(_netPhase.Value, _netDominantDomain.Value);
            }

            _nextMirrorAt = 0f;
        }

        public override void OnNetworkDespawn()
        {
            if (_subscribed)
            {
                _netConfig.OnValueChanged -= OnNetConfigChanged;
                if (cell)
                {
                    cell.ConfigChosen -= OnCellConfigChosen;
                    cell.PopulationReady -= OnCellPopulationReady;
                    if (!IsServer) cell.ReleaseHostConfig();
                }
                _subscribed = false;
            }
            _guestReconcilePending = false;

            _netPhase.OnValueChanged -= OnNetPhaseChanged;
            _netDominantDomain.OnValueChanged -= OnNetDominantDomainChanged;
            _netStartingController.OnValueChanged -= OnNetStartingControllerChanged;

            // Release the pinned control read - after despawn the Cell is local-only
            // again (single-player fallback semantics).
            if (!IsServer && cell)
            {
                cell.SetReplicatedDominantDomain(null);
                cell.SetReplicatedStartingController(null);
            }
        }

        void Update()
        {
            // Server-side mirror. Cell.Update already ran the threshold rules locally
            // and set Cell.Phase / wrote runtime SO - we just push the result onto the
            // wire so clients can reconcile.
            if (IsSpawned && !IsServer && _guestReconcilePending)
            {
                _guestReconcilePending = false;
                ReconcileGuestConfig();
            }
            if (!IsServer || !IsSpawned) return;
            if (!cell) return;
            if (Time.time < _nextMirrorAt) return;
            _nextMirrorAt = Time.time + Mathf.Max(0.05f, serverMirrorIntervalSeconds);

            int liveCount = cell.LiveBlockCount;
            var phase = cell.Phase;
            var dominant = cell.DominantDomain;
            var starting = cell.StartingController;

            if (_netLiveBlockCount.Value != liveCount) _netLiveBlockCount.Value = liveCount;
            if (_netPhase.Value != phase) _netPhase.Value = phase;
            if (_netDominantDomain.Value != dominant) _netDominantDomain.Value = dominant;
            if (_netStartingController.Value != starting) _netStartingController.Value = starting;
        }

        void OnNetPhaseChanged(CellPhase _, CellPhase next)
        {
            // Server already updated its local Cell via Cell.Update; replication on the
            // server's side is a no-op. Only clients need to overwrite their (drifting)
            // local Cell with the server's authoritative phase.
            if (IsServer) return;
            if (cell) cell.ApplyAuthoritativePhaseAndDomain(next, _netDominantDomain.Value);
        }

        void OnNetDominantDomainChanged(Domains _, Domains next)
        {
            if (IsServer) return;
            if (cell)
            {
                cell.SetReplicatedDominantDomain(next);
                cell.ApplyAuthoritativePhaseAndDomain(_netPhase.Value, next);
            }
        }

        void OnNetStartingControllerChanged(Domains _, Domains next)
        {
            if (IsServer) return;
            if (cell) cell.SetReplicatedStartingController(next);
        }
    
        // ------------------------------------------------------------------
        //  The host-decided config (S1)
        // ------------------------------------------------------------------

        /// <summary>Host: the cell chose (boot) or started a swap - put it on the wire.</summary>
        void OnCellConfigChosen(CellConfigChange change)
        {
            if (!IsServer || !IsSpawned) return;
            PublishConfig(change.Config, change.IsSwap, change.ClearLooseTrailMass);
        }

        void PublishConfig(CellConfigDataSO config, bool swapped, bool clearLooseTrailMass)
        {
            if (!config) return;
            int index = cell.ConfigIndexOf(config);
            if (index < 0 || index > short.MaxValue)
            {
                CSDebug.LogWarning($"[CellNetworkSync] '{config.name}' is not in the cell's CellConfigs - guests " +
                                   "cannot be told to become it and keep their current world.");
                return;
            }

            var current = _netConfig.Value;
            var next = new CellConfigChoice
            {
                Index = (short)index,
                Epoch = swapped ? unchecked((ushort)(current.Epoch + 1)) : current.Epoch,
                ClearLooseTrailMass = swapped && clearLooseTrailMass,
            };
            if (!next.Equals(current)) _netConfig.Value = next;
        }

        void OnNetConfigChanged(CellConfigChoice _, CellConfigChoice next)
        {
            if (IsServer) return;
            _guestReconcilePending = false;   // this is the newer word
            ReconcileGuestConfig();
        }

        /// <summary>Guest: a swap ended (or life started) - a host decision that landed mid-swap is applied now.</summary>
        void OnCellPopulationReady(Cell _)
        {
            if (!IsSpawned) return;
            if (IsServer)
            {
                // A swap that STARTED before this sync spawned (the Relay host starts after the menu, B36, and a
                // player can already have picked a world) raised its ConfigChosen to nobody, and OnNetworkSpawn
                // published the config that was leaving. Publish the one the cell stands on now; a no-op otherwise.
                PublishConfig(cell.Config, swapped: false, clearLooseTrailMass: false);
                return;
            }
            ReconcileGuestConfig();
        }

        void ReconcileGuestConfig()
        {
            if (!cell) return;
            var host = _netConfig.Value;
            var action = DecideGuestConfigAction(host, cell.ConfigIndexOf(cell.Config), cell.ConfigCameFromHost,
                cell.IsSwappingConfig, _appliedEpoch);

            if (action != GuestConfigAction.None)
                CSDebug.LogVerbose(CSLogChannel.Ecology,
                    $"[CellNetworkSync] guest: {action} the host's config {host.Index} (epoch {host.Epoch}).");

            switch (action)
            {
                case GuestConfigAction.Pin:
                    // Recorded first: the pin can resume the boot synchronously, which raises PopulationReady
                    // and comes back here.
                    _appliedEpoch = host.Epoch;
                    cell.PinHostConfig(cell.ConfigAt(host.Index));
                    break;
                case GuestConfigAction.Adopt:
                    _appliedEpoch = host.Epoch;
                    break;
                case GuestConfigAction.Swap:
                    var target = cell.ConfigAt(host.Index);
                    if (!target)
                    {
                        CSDebug.LogWarning($"[CellNetworkSync] The host's config index {host.Index} is outside this " +
                                           "cell's CellConfigs - the scenes differ between the builds.");
                        return;
                    }
                    if (cell.ApplyHostConfigSwap(target, host.ClearLooseTrailMass)) _appliedEpoch = host.Epoch;
                    break;
            }
        }

        /// <summary>
        /// Guest: ask the host to swap this cell to <paramref name="config"/>. The swap reaches this guest as the
        /// host's replicated config, like every other peer. False when the config is not in the cell's list or the
        /// sync is not spawned.
        /// </summary>
        public bool AskHostToSwap(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            if (!IsSpawned || IsServer || !cell) return false;
            int index = cell.ConfigIndexOf(config);
            if (index < 0) return false;
            RequestConfigSwap_ServerRpc(index, clearLooseTrailMass);
            return true;
        }

        [ServerRpc(RequireOwnership = false)]
        void RequestConfigSwap_ServerRpc(int index, bool clearLooseTrailMass, ServerRpcParams rpcParams = default)
        {
            if (!hostDecidesConfig || !cell) return;
            var config = cell.ConfigAt(index);
            if (!config)
            {
                CSDebug.LogWarning($"[CellNetworkSync] Client {rpcParams.Receive.SenderClientId} asked for cell " +
                                   $"config {index}, which this cell does not have - ignored.");
                return;
            }

            // The host's own swap: refused while one is in flight, exactly as the host's own Cell Selector is.
            if (!cell.RequestCellSwap(config, clearLooseTrailMass))
                CSDebug.LogVerbose(CSLogChannel.Ecology,
                    $"[CellNetworkSync] Client {rpcParams.Receive.SenderClientId}'s cell swap was refused (a swap is in flight).");
        }
    }
}
