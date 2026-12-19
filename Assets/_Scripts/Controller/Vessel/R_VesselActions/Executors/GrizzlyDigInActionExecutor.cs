using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Utility;
using CosmicShore.Soap;
using Reflex.Attributes;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Grizzly Dig In: translation-restricted turret stance that BRACES the hull: energy regenerates and the charged
    /// cannon winds up faster by the Time dial (<see cref="GrizzlyDigInActionSO.FillFor"/>), read live every frame. Charge
    /// widens the blast of a trigger bomb fired while dug in (<see cref="GrizzlyTriggerBombConfigSO.DugInBlastFor"/>).
    ///
    /// Every stuck-state from the restoration branch is closed here:
    ///  - un-plant ALWAYS routes through VesselController.SetTranslationRestricted so the
    ///    NetworkVariable stays in sync (never a bare IVesselStatus write),
    ///  - gain-rate restore is idempotent (recomputed from initialResourceGainRate, never
    ///    compounded), and runs on turn end, disable, AND re-Initialize,
    ///  - external un-plants (e.g. being launched by your own blast — see
    ///    VesselImpulseByExplosionEffectSO) are reconciled lazily in ReapplyRegen.
    ///
    /// <para><b>Battle Sight (Charge level 5).</b> While dug in with the Charge upgrade live, every
    /// RIVAL vessel within <see cref="battleSightRadius"/> is marked in its own domain colour (hull
    /// tint plus the through-mass halo) by the same highlighter the Dolphin's Echo Sight uses, so a
    /// parked turret sees who is coming, through mass. A targeting aid for the pilot, so it is
    /// drawn on the local pilot's machine only; it fades out when the Grizzly un-plants or the
    /// upgrade relocks.</para>
    /// </summary>
    public sealed class GrizzlyDigInActionExecutor : ShipActionExecutorBase
    {
        [Header("Scene Refs")]
        [SerializeField] VesselPrismController vesselPrismController;

        [Header("Battle Sight (Charge level 5)")]
        [Tooltip("Rivals within this distance of the dug-in Grizzly are marked while the Charge " +
                 "upgrade is live.")]
        [SerializeField, Min(1f)] float battleSightRadius = 600f;
        [Tooltip("Seconds a mark takes to bloom in or fade out.")]
        [SerializeField, Min(0.01f)] float battleSightFadeSeconds = 0.25f;
        [SerializeField, Min(1f)] float battleSightGain = 4f;
        [SerializeField, Range(0f, 1f)] float battleSightSaturation = 0.85f;
        [SerializeField, Min(1.05f)] float battleSightHaloScale = 2.4f;
        [SerializeField, Min(0f)] float battleSightHaloIntensity = 1.4f;
        [SerializeField, Range(0f, 0.5f)] float battleSightHaloMinScreenRadius = 0.055f;

        [Header("Events")]
        [SerializeField] ScriptableEventBool stationaryModeChanged;
        [SerializeField] ScriptableEventNoParam OnMiniGameTurnEnd;

        /// <summary>For the HUD: dug-in state changes.</summary>
        public event System.Action<bool> OnDugInChanged;
        public bool IsDugIn { get; private set; }

        /// <summary>How much faster the charged cannon winds up right now: the Time dial while dug in, else 1.</summary>
        public float CannonChargeMultiplier =>
            IsDugIn && _activeConfig != null && _status != null ? _activeConfig.FillFor(_status) : 1f;

        IVesselStatus _status;
        GrizzlyDigInActionSO _activeConfig;
        int _lastToggleFrame = -1;

        // The live roster, injected (vessels get GameObjectInjector.InjectRecursive at spawn).
        [Inject] GameDataSO _gameData;
        EchoSightVesselHighlighter _battleSight;
        readonly System.Collections.Generic.List<IPlayer> _rivals = new();

        void OnEnable()
        {
            if (OnMiniGameTurnEnd)
                OnMiniGameTurnEnd.OnRaised += End;
        }

        void OnDisable()
        {
            if (OnMiniGameTurnEnd)
                OnMiniGameTurnEnd.OnRaised -= End;
            End();
            _battleSight?.ClearAll();
        }

        void Update()
        {
            // The brace follows the live Time level (a crystal, a debuff) while planted, and notices an external
            // un-plant (a self-launch) the frame it happens.
            if (IsDugIn) ReapplyRegen();

            bool sight = IsDugIn
                         && _status?.Player != null && _status.Player.IsLocalPilot && !_status.AutoPilotEnabled
                         && _status.ElementalAbilityHandler != null
                         && _status.ElementalAbilityHandler.IsUpgradeActive(Element.Charge);

            if (!sight && _battleSight == null) return;

            _battleSight ??= new EchoSightVesselHighlighter(
                battleSightFadeSeconds, battleSightGain, battleSightSaturation, battleSightHaloScale,
                battleSightHaloIntensity, battleSightHaloMinScreenRadius, true);

            _rivals.Clear();
            var self = _status?.Vessel;
            if (sight && _gameData?.Players != null && self?.Transform)
            {
                var own = _status.Domain;
                var players = _gameData.Players;
                for (int i = 0; i < players.Count; i++)
                {
                    var p = players[i];
                    if (p?.Vessel != null && p.Domain != own) _rivals.Add(p);
                }
            }

            // Fed zero rather than skipped when the sight is off, so marks fade out instead of sticking.
            var volume = sight && self?.Transform
                ? LitVolume.Sphere(self.Transform.position, battleSightRadius)
                : default;
            _battleSight.Tick(sight ? _rivals : null, self, volume, sight ? 1f : 0f, Time.deltaTime,
                              ResolveDomainSignalColor);
        }

        /// <summary>A vessel's own domain colour, read live off the worn colour set (as Echo Sight does).</summary>
        Color ResolveDomainSignalColor(IVessel vessel)
        {
            var colorSet = _gameData?.ThemeManagerData?.ColorSet;
            var status = vessel?.VesselStatus;
            var domain = status?.Player != null ? status.Domain : Domains.Blue;
            return colorSet != null ? colorSet.GetDomainSignalColor(domain) : Color.white;
        }

        public override void Initialize(IVesselStatus shipStatus)
        {
            // A re-initialize (vessel swap / respawn) must never inherit a stale plant.
            if (_status != null && !ReferenceEquals(_status, shipStatus))
                End();

            _status = shipStatus;

            if (vesselPrismController == null)
                vesselPrismController = shipStatus?.VesselPrismController;
        }

        public void Toggle(GrizzlyDigInActionSO so, IVesselStatus status)
        {
            if (!so || status == null) return;

            // Local press + server RPC echo can land in one frame — dedupe.
            if (Time.frameCount == _lastToggleFrame) return;
            _lastToggleFrame = Time.frameCount;

            var controller = status.Vessel as VesselController;
            if (!controller)
            {
                CSDebug.LogWarning("[GrizzlyDigIn] No VesselController — cannot toggle safely.");
                return;
            }

            bool netActive = NetworkManager.Singleton && NetworkManager.Singleton.IsListening &&
                             (NetworkManager.Singleton.IsClient || NetworkManager.Singleton.IsServer);
            bool hasAuthority = !netActive || NetworkManager.Singleton.IsServer || controller.IsOwner;
            if (!hasAuthority) return;

            bool digIn = !status.IsTranslationRestricted;

            controller.SetTranslationRestricted(digIn);

            if (digIn)
            {
                vesselPrismController?.StopSpawn();
                _activeConfig = so;
            }
            else
            {
                vesselPrismController?.StartSpawn();
            }

            ApplyRegen(so, digIn);
            if (!digIn) _activeConfig = null;

            IsDugIn = digIn;
            OnDugInChanged?.Invoke(digIn);
            stationaryModeChanged?.Raise(digIn);
        }

        /// <summary>
        /// Recomputes the boosted rate from base values — safe to call repeatedly and
        /// used by the HUD/elemental layer when Time levels shift while dug in.
        /// Also reconciles external un-plants (self-launch blasts a dug-in Grizzly out
        /// of stance without going through Toggle).
        /// </summary>
        public void ReapplyRegen()
        {
            if (_activeConfig == null || _status == null) return;

            if (!_status.IsTranslationRestricted)
            {
                // Something external un-planted us — restore base rate and clear state.
                End();
                return;
            }

            ApplyRegen(_activeConfig, true);
        }

        void ApplyRegen(GrizzlyDigInActionSO so, bool boosted)
        {
            if (_status?.ResourceSystem == null || so == null) return;
            var resources = _status.ResourceSystem.Resources;
            if (so.EnergyIndex < 0 || so.EnergyIndex >= resources.Count) return;

            var resource = resources[so.EnergyIndex];
            if (boosted)
                resource.resourceGainRate = resource.initialResourceGainRate * so.FillFor(_status);
            else
                resource.resourceGainRate = resource.initialResourceGainRate;
        }

        void End()
        {
            var so = _activeConfig;
            _activeConfig = null;

            if (_status != null)
            {
                // Idempotent restore even if we were never (or are no longer) planted.
                if (so != null) ApplyRegen(so, false);

                if (_status.IsTranslationRestricted)
                {
                    // Netvar-safe when the controller is available; the raw write is a
                    // last-resort fallback so a local vessel can never be stuck planted.
                    if (_status.Vessel is VesselController controller)
                        controller.SetTranslationRestricted(false);
                    else
                        _status.IsTranslationRestricted = false;

                    vesselPrismController?.StartSpawn();
                }
            }

            if (IsDugIn)
            {
                IsDugIn = false;
                OnDugInChanged?.Invoke(false);
                stationaryModeChanged?.Raise(false);
            }
        }
    }
}
