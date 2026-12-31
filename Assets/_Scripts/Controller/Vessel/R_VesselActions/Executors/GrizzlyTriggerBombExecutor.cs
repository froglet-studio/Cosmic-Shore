using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Utility;
using CosmicShore.Soap;
using Reflex.Attributes;
using Reflex.Injectors;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Grizzly's TRIGGER BOMBS - LT and RT each own one bomb. A TAP plants it; a HOLD throws it
    /// (plant and pop, Yash, 2026-12-30; Docs/Studios/GRIZZLY_BOMB_LAB.md):
    ///
    ///   Idle -pull-> Arming -let go inside the tap time-> Planted -pull-> (detonate) -> Idle
    ///   Idle -pull-> Arming -let go later-> InFlight -pull-> Frozen -release-> (detonate) -> Idle
    ///
    /// A PLANTED bomb appears already frozen just ahead of the muzzle: fly over it and pull again to pop it
    /// behind you. The second line is the gesture before 2026-12-30, the charged cannon's lifecycle
    /// (GRIZZLY_CHARGED_CANNON.md) with PRESSURE where the cannon has hold time.
    ///
    /// <b>Only the trigger detonates a bomb</b> (design ask, 2026-10-08). There is no fuse and no
    /// contact detonation. The bomb CRUISES (<see cref="Projectile.Cruises"/>): constant velocity,
    /// no drag, no range limit, THROUGH prisms - lighting them as it passes
    /// (<see cref="GrizzlyBombVisual"/>, Docs/LIT.md) - and breaking none (its impact container,
    /// GrizzlyBombProjectileImpactContainer, is empty). Two things stop it: the trigger's next
    /// pull, and touching ANOTHER vessel (<see cref="Projectile.VesselStruck"/>; its own hull is
    /// ignored). Either way it is Frozen where it stopped, and the trigger's next release blows it.
    ///
    /// The release that fires reads the PEAK analog pressure of that pull: it sets the ammo
    /// spent, the bomb's visible size and the blast's size together (config
    /// <see cref="GrizzlyTriggerBombConfigSO"/>). Every detonation is spawned with
    /// <c>AffectSelfOverride = false</c> - the blast spares the pilot's own domain, so their own
    /// trail survives it - and the executor LAUNCHES a Grizzly inside its own blast AWAY FROM THE
    /// BOMB itself (<see cref="LaunchSelf"/>), strongest at the bomb and easing toward the edge.
    /// (The charged cannon's self-launch, through <see cref="VesselImpulseByExplosionEffectSO"/>,
    /// steers by the nose instead; the bombs were asked to push you away from them, 2026-10-08,
    /// and an always-forward launch was tried and declined, 2026-11-25.) The one exception is a RUSH
    /// (B, <see cref="GrizzlyRushActionExecutor"/>): a blast that catches a Grizzly mid-burst throws it along
    /// its nose, whatever side the bomb is on (the design owner's ask of 2026-11-25, first built on the
    /// branch grizzly-v4). A pop that throws the pilot forward with the bomb close behind is a CLEAN POP and
    /// gives powder back (<see cref="GrizzlyTriggerBombConfigSO.IsCleanPop"/>).
    /// The bombs own the triggers only in EXPLOSIVES mode: in the claw or sniper modes the triggers
    /// drive those weapons (<see cref="GrizzlyBombActionSO"/>), presses here are ignored, and
    /// leaving Explosives retires every live bomb without a blast.
    ///
    /// <para><b>Every peer simulates.</b> Presses and releases reach this executor on every
    /// peer (owner -> server -> all, <c>R_VesselActionHandler</c>), exactly as the cannon's do,
    /// and each peer fires its own local bomb. The pressure is read from
    /// <c>InputStatus.Left/RightTriggerAnalog</c>, an owner-written NetworkVariable every peer
    /// can read, so peers size the bomb from the same pull. A tap shorter than one network tick
    /// can be sampled lower on a remote peer than on the owner; the owner's blast is the one that
    /// launches the owner's hull, and the hull's transform is what replicates.</para>
    ///
    /// <para><b>Pressure is tracked from the raw input, not from the callbacks.</b> A press
    /// reaches the executor only after the round trip, so a quick pull can be over before its
    /// press arrives; <see cref="Update"/> records each pull's peak and the release consumes it.
    /// A device with no analog reading (mouse buttons, shift keys, touch, an autopilot) is a full
    /// press.</para>
    ///
    /// <para><b>Tap or hold is timed on each peer</b>, from its own receipt of the press to its own receipt of
    /// the release, as the charged cannon timed its hold. Peers can disagree only for a pull let go within the
    /// network's jitter of the tap time; an autopilot sends both in one frame, a tap everywhere. The clean pop's
    /// powder is likewise worked on every peer from its own copy of the hull and the bomb, because each peer
    /// keeps its own copy of the pool.</para>
    ///
    /// <para><b>A bomb never leaks.</b> A live bomb is silently returned (no blast) on turn end,
    /// disable and re-<see cref="Initialize"/>; stale-shell races are guarded with
    /// <see cref="Projectile.FlightGeneration"/> snapshots, the cannon's pattern. A bomb that
    /// can fly forever is exactly the one that could leak, so these three are the whole of its
    /// retirement: the trigger, the turn, the vessel - a bomb nobody freezes cruises on until one
    /// of them, however far that takes it (its range is unlimited by design).</para>
    /// </summary>
    public sealed class GrizzlyTriggerBombExecutor : ShipActionExecutorBase
    {
        public enum BombState { Idle = 0, Arming = 1, InFlight = 2, Frozen = 3, Planted = 4 }

        /// <summary>HUD hook: a trigger's bomb changed state.</summary>
        public event Action<GrizzlyBombActionSO.TriggerSide, BombState> OnBombStateChanged;

        /// <summary>HUD hook: a bomb left the muzzle. Params = side, size 0..1.</summary>
        public event Action<GrizzlyBombActionSO.TriggerSide, float> OnBombFired;

        /// <summary>HUD hook: a bomb went off. Params = side, size 0..1.</summary>
        public event Action<GrizzlyBombActionSO.TriggerSide, float> OnBombDetonated;

        /// <summary>HUD hook: a pop was clean and gave powder back. Param = side.</summary>
        public event Action<GrizzlyBombActionSO.TriggerSide> OnCleanPop;

        [SerializeField, Tooltip("All trigger-bomb tuning. A missing wire means the triggers do nothing - the executor logs it.")]
        GrizzlyTriggerBombConfigSO config;

        [Header("Scene Refs")]
        [SerializeField, Tooltip("The muzzle the bombs leave from - the charged cannon's Gun (it is shared: Gun keeps no per-shot state the two would fight over).")]
        Gun gun;

        [Header("Events")]
        [SerializeField, Tooltip("A live bomb is silently returned at turn end - no surprise blasts across turns.")]
        ScriptableEventNoParam OnMiniGameTurnEnd;

        [Inject] GameDataSO gameData;

        /// <summary>Analog value a pull must exceed to count. Matches the input strategies' trigger deadzone.</summary>
        const float GestureThreshold = 0.05f;

        /// <summary>Seconds an autopilot waits for its own replicated press/release to land
        /// before it may send another for the same trigger.</summary>
        const float AiCommandTimeoutSeconds = 0.5f;

        /// <summary>The lifetime handed to the gun. Meaningless for a bomb - it cruises
        /// (<see cref="Projectile.Cruises"/>) and never runs out - but the gun's API asks for one.</summary>
        const float NominalFlightSeconds = 1f;

        /// <summary>The longest an autopilot holds a frozen bomb before detonating it anyway -
        /// a hull that turned away from its bomb would otherwise wait on it forever.</summary>
        const float AiMaxFrozenSeconds = 1.5f;

        sealed class Slot
        {
            public GrizzlyBombActionSO.TriggerSide Side;
            public BombState State;

            // Pressure gesture, tracked from the raw analog every frame.
            public bool InGesture;
            public float GesturePeak;
            public float CompletedPeak;
            public float PressedAt;      // when this peer heard the pull that armed the trigger (tap or hold)

            public Projectile Shot;
            public int ShotGeneration;
            public float Size01;
            public float BlastMul = 1f;   // Charge: a bomb fired while dug in blasts wider (config.DugInBlastFor)
            public float FrozenSince;

            // Autopilot: the input event this trigger is bound to, and an outstanding command.
            public InputEvents? BoundInput;
            public bool AiPending;
            public float AiPendingSince;
        }

        readonly Slot[] _slots =
        {
            new Slot { Side = GrizzlyBombActionSO.TriggerSide.Left },
            new Slot { Side = GrizzlyBombActionSO.TriggerSide.Right },
        };

        IVesselStatus _status;
        ResourceSystem _resources;
        GrizzlyWeaponModeExecutor _modes;
        bool _warnedAmmoIndex;
        float _aiLastFireTime = float.NegativeInfinity;
        readonly List<ShipActionSO> _bindScratch = new();

        // The hull's place at the end of the last two frames, and the teleport tally at the older one, so a blast
        // tests the path the hull flew rather than only where it is (LaunchSelf). Simulating machine only.
        Vector3 _hullAtLastFrame, _hullAtFrameBefore;
        int _hullTeleportsAtFrameBefore, _hullTeleportsAtLastFrame, _hullSamples;

        public GrizzlyTriggerBombConfigSO Config => config;

        public BombState StateOf(GrizzlyBombActionSO.TriggerSide side) => _slots[(int)side].State;

        void OnEnable()
        {
            if (OnMiniGameTurnEnd)
                OnMiniGameTurnEnd.OnRaised += HandleTurnEnd;
        }

        void OnDisable()
        {
            if (OnMiniGameTurnEnd)
                OnMiniGameTurnEnd.OnRaised -= HandleTurnEnd;
            ResetSlots();
        }

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            _resources = shipStatus.ResourceSystem;
            if (gun) gun.Initialize(shipStatus);
            ResetSlots();
            _hullSamples = 0;

            // The bombs are OFF while another weapon is active (design ask, 2026-10-16): the
            // triggers belong to that weapon, and leaving Explosives retires any live bomb.
            if (_modes != null) _modes.OnModeChanged -= HandleModeChanged;
            _modes = TryGetComponent<ActionExecutorRegistry>(out var registry)
                ? registry.Get<GrizzlyWeaponModeExecutor>()
                : null;
            if (_modes != null) _modes.OnModeChanged += HandleModeChanged;

            if (!config)
                CSDebug.LogError("[GrizzlyTriggerBomb] No GrizzlyTriggerBombConfigSO wired on the executor - " +
                                 "the Grizzly's triggers do nothing. Wire it on Grizzly.prefab's " +
                                 "GrizzlyTriggerBombExecutor.");
            if (!gun)
                CSDebug.LogError("[GrizzlyTriggerBomb] No Gun wired on the executor - the Grizzly's triggers " +
                                 "cannot fire. Wire the charged cannon's Gun on Grizzly.prefab's " +
                                 "GrizzlyTriggerBombExecutor.");
        }

        void ResetSlots()
        {
            foreach (var slot in _slots)
            {
                ResolveSilently(slot);
                slot.InGesture = false;
                slot.GesturePeak = 0f;
                slot.CompletedPeak = 0f;
                slot.AiPending = false;
                slot.BoundInput = null;
                SetState(slot, BombState.Idle);
            }
        }

        void HandleTurnEnd() => ResetSlots();

        void OnDestroy()
        {
            if (_modes != null) _modes.OnModeChanged -= HandleModeChanged;
        }

        void HandleModeChanged(GrizzlyWeaponModeExecutor.WeaponMode mode)
        {
            if (mode != GrizzlyWeaponModeExecutor.WeaponMode.Explosives) ResetSlots();
        }

        /// <summary>True while the trigger bombs own the triggers.</summary>
        bool BombsActive => _modes == null ||
                            _modes.CurrentMode == GrizzlyWeaponModeExecutor.WeaponMode.Explosives;

        // ── Pressure tracking (every peer) + autopilot (simulating machine only) ──

        void Update()
        {
            if (_status == null) return;
            var input = _status.InputStatus;
            if (input == null) return;

            Track(_slots[0], input.LeftTriggerAnalog);
            Track(_slots[1], input.RightTriggerAnalog);

            if (BombsActive && IsAutopilotDriven && IsSimAuthority(_status))
                AutopilotDrive(input);
        }

        /// <summary>Remember where the hull ended this frame (after it moved: LateUpdate), for <see cref="LaunchSelf"/>.</summary>
        void LateUpdate()
        {
            if (_status == null || !IsSimAuthority(_status)) { _hullSamples = 0; return; }
            var hull = _status.Transform;
            var transformer = _status.VesselTransformer;
            if (!hull || !transformer) { _hullSamples = 0; return; }
            _hullAtFrameBefore = _hullAtLastFrame;
            _hullTeleportsAtFrameBefore = _hullTeleportsAtLastFrame;
            _hullAtLastFrame = hull.position;
            _hullTeleportsAtLastFrame = transformer.TeleportCount;
            if (_hullSamples < 2) _hullSamples++;
        }

        /// <summary>
        /// How close the hull's path from <paramref name="from"/> to <paramref name="to"/> came to a blast at
        /// <paramref name="centre"/>: the distance from the centre to the nearest point of the segment.
        /// </summary>
        public static float ClosestApproach(Vector3 centre, Vector3 from, Vector3 to)
        {
            Vector3 d = to - from;
            float len2 = d.sqrMagnitude;
            float t = len2 > 1e-6f ? Mathf.Clamp01(Vector3.Dot(centre - from, d) / len2) : 1f;
            return Vector3.Distance(from + d * t, centre);
        }

        static void Track(Slot s, float analog)
        {
            if (analog > GestureThreshold)
            {
                if (!s.InGesture) { s.InGesture = true; s.GesturePeak = analog; }
                else if (analog > s.GesturePeak) s.GesturePeak = analog;
            }
            else if (s.InGesture)
            {
                s.InGesture = false;
                s.CompletedPeak = Mathf.Max(s.CompletedPeak, s.GesturePeak);
                s.GesturePeak = 0f;
            }
        }

        /// <summary>The pull a fire-release belongs to: still in progress (the round trip beat
        /// the finger) or the one that just finished. Consumed so it pays out once. No analog
        /// source at all reads 0 here, and a press with no pressure reading is a FULL press.</summary>
        static float ConsumePressure(Slot s)
        {
            float pressure = s.InGesture ? Mathf.Max(s.GesturePeak, s.CompletedPeak) : s.CompletedPeak;
            s.CompletedPeak = 0f;
            if (s.InGesture) s.GesturePeak = 0f;
            return pressure <= GestureThreshold ? 1f : pressure;
        }

        // ── Action callbacks (arrive on every peer after the round trip) ──────

        public void OnPress(GrizzlyBombActionSO.TriggerSide side)
        {
            if (!BombsActive) return;
            var s = _slots[(int)side];
            switch (s.State)
            {
                case BombState.Idle:
                    Arm(s);
                    break;

                case BombState.InFlight:
                    if (ShotIsLive(s))
                        FreezeShot(s);
                    else
                    {
                        // The bomb died between frames - this pull arms a new one.
                        Forget(s);
                        Arm(s);
                    }
                    break;

                case BombState.Planted:
                    // The pop: a planted bomb goes off on the PULL, so plant and pop are two taps.
                    if (ShotIsLive(s))
                        DetonateFrozen(s);
                    else
                    {
                        Forget(s);
                        Arm(s);
                    }
                    break;

                case BombState.Arming:
                case BombState.Frozen:
                    break;   // presses are idempotent here
            }
        }

        void Arm(Slot s)
        {
            s.PressedAt = Time.time;
            SetState(s, BombState.Arming);
        }

        public void OnRelease(GrizzlyBombActionSO.TriggerSide side)
        {
            var s = _slots[(int)side];
            switch (s.State)
            {
                case BombState.Arming:
                    // A tap plants the bomb at the nose; a longer pull throws it down range.
                    Fire(s, config && config.IsPlantTap(Time.time - s.PressedAt));
                    break;

                case BombState.Frozen:
                    DetonateFrozen(s);
                    break;

                case BombState.Idle:
                case BombState.InFlight:
                case BombState.Planted:   // the let-go of the tap that planted it, or of the pull that popped it
                    break;
            }
        }

        /// <summary>Stops the bomb where it is and ARMS it - the trigger's pull, or another
        /// vessel's hull. The trigger's next release detonates it.</summary>
        void FreezeShot(Slot s)
        {
            s.Shot.Freeze();
            if (s.Shot.TryGetComponent<GrizzlyBombVisual>(out var visual)) visual.Freeze();
            s.FrozenSince = Time.time;
            SetState(s, BombState.Frozen);
        }

        // ── Fire ──────────────────────────────────────────────────────────────

        /// <summary>
        /// The release of an armed trigger. <paramref name="plant"/> (a tap) sets the bomb down already frozen,
        /// <see cref="GrizzlyTriggerBombConfigSO.PlantAheadDistance"/> ahead of the muzzle, at no less than
        /// <see cref="GrizzlyTriggerBombConfigSO.PlantSizeFloor"/>; otherwise the bomb is thrown and cruises.
        /// </summary>
        void Fire(Slot s, bool plant)
        {
            float pressure = ConsumePressure(s);
            if (!config || !gun || _status == null || !TryGetAmmo(out float ammo))
            {
                SetState(s, BombState.Idle);
                return;
            }

            float asked = config.SizeForPressure(pressure);
            float size = config.AffordableSize(plant ? config.PlantedSize(asked) : asked, ammo);
            if (size < 0f)
            {
                SetState(s, BombState.Idle);   // the pool cannot buy even a minimum bomb
                return;
            }
            _resources.ChangeResourceAmount(config.AmmoIndex, -config.AmmoCostForSize(size));

            // In turret stance the bomb leaves along the gun's facing and inherits nothing; in
            // free flight it inherits the hull's course and speed (the cannon's rule), so it
            // always leaves FASTER than the Grizzly that fired it.
            var gunTf = gun.transform;
            var inherited = _status.IsTranslationRestricted ? Vector3.zero : _status.Course * _status.Speed;
            float yaw = s.Side == GrizzlyBombActionSO.TriggerSide.Left ? -config.SideYawDegrees : config.SideYawDegrees;
            var aim = Quaternion.AngleAxis(yaw, gunTf.up) * gunTf.forward;

            gun.FireGun(
                gunTf,
                plant ? 0f : config.ProjectileSpeedFor(_status),    // Space: the throw's reach
                plant ? Vector3.zero : inherited,                   // a planted bomb stays where it is set down
                config.ProjectileScaleForSize(size),
                true,                                  // ignoreCooldown - each trigger owns its rhythm
                NominalFlightSeconds,
                size,                                  // Projectile.Charge carries the size to the blast
                FiringPatterns.Default,
                0,
                detachAfterSpawn: true,                // a frozen bomb must not ride the ship
                stopOnFirstPrismImpact: false,         // it flies THROUGH mass - only the trigger detonates it
                spareOwnDomain: false,
                aimDirection: aim);

            s.Shot = gun.LastProjectile;
            if (s.Shot == null)
            {
                SetState(s, BombState.Idle);
                return;
            }

            // No fuse, no drag, no range: it flies on at this velocity until it is frozen.
            s.Shot.Cruises = true;
            s.Size01 = size;
            s.BlastMul = config.DugInBlastFor(_status);
            s.ShotGeneration = s.Shot.FlightGeneration;
            if (s.Shot.TryGetComponent<GrizzlyBombVisual>(out var visual))
                visual.Arm(BombColor(s.Side), _status.Domain);
            bool left = s.Side == GrizzlyBombActionSO.TriggerSide.Left;
            s.Shot.FlightEnded += left ? HandleLeftFlightEnded : HandleRightFlightEnded;
            s.Shot.VesselStruck += left ? HandleLeftVesselStruck : HandleRightVesselStruck;
            if (plant)
            {
                // Set down just ahead of the muzzle and frozen at once: the hull flies over it, and the
                // trigger's next pull pops it behind.
                s.Shot.transform.position = gunTf.position + aim * config.PlantAheadDistance;
                s.Shot.Freeze();
                if (visual) visual.Freeze();
                s.FrozenSince = Time.time;
                SetState(s, BombState.Planted);
            }
            else
                SetState(s, BombState.InFlight);

            PlayAt(config.FireEvent, gunTf.position);
            OnBombFired?.Invoke(s.Side, size);
        }

        bool TryGetAmmo(out float ammo)
        {
            ammo = 0f;
            var list = _resources != null ? _resources.Resources : null;
            int i = config.AmmoIndex;
            if (list == null || i < 0 || i >= list.Count)
            {
                if (!_warnedAmmoIndex)
                {
                    _warnedAmmoIndex = true;
                    CSDebug.LogError($"[GrizzlyTriggerBomb] Ammo index {i} is not a resource on this vessel's " +
                                     "ResourceSystem - the triggers cannot fire. Grizzly.prefab must list an " +
                                     "'Ammo' resource at that index.");
                }
                return false;
            }
            ammo = list[i].CurrentAmount;
            return true;
        }

        // ── Detonate ──────────────────────────────────────────────────────────

        void HandleLeftFlightEnded(Projectile p, bool stoppedByImpact) => HandleFlightEnded(_slots[0], p);
        void HandleRightFlightEnded(Projectile p, bool stoppedByImpact) => HandleFlightEnded(_slots[1], p);

        void HandleLeftVesselStruck(Projectile p, VesselImpactor vessel) => HandleVesselStruck(_slots[0], p, vessel);
        void HandleRightVesselStruck(Projectile p, VesselImpactor vessel) => HandleVesselStruck(_slots[1], p, vessel);

        /// <summary>
        /// The flying bomb touched a hull. Any vessel but the one that fired it stops it dead -
        /// Frozen, exactly as the trigger's pull would - and the trigger's next release blows it.
        /// Raised from inside the projectile's swept vessel query, which every peer runs on its
        /// own copy of the bomb against its own copy of the hulls.
        /// </summary>
        void HandleVesselStruck(Slot s, Projectile p, VesselImpactor vessel)
        {
            if (p != s.Shot || s.State != BombState.InFlight || !ShotIsLive(s)) return;
            if (vessel == null || _status == null) return;
            if (ReferenceEquals(vessel.Vessel, _status.Vessel)) return;   // its own hull, at the muzzle
            FreezeShot(s);
        }

        /// <summary>
        /// Something OTHER than the trigger ended this bomb's flight. Nothing should: the bomb
        /// cruises with no lifetime and its impact container is empty. If anything ever
        /// does, the bomb is simply gone (whoever ended it owns the pool return) - it does NOT
        /// detonate, because only the trigger detonates a bomb.
        /// </summary>
        void HandleFlightEnded(Slot s, Projectile p)
        {
            if (p != s.Shot) return;
            Forget(s);
            SetState(s, BombState.Idle);
        }

        /// <summary>The player's release on a frozen bomb: blast where it hangs, return the shell.</summary>
        void DetonateFrozen(Slot s)
        {
            if (!ShotIsLive(s))
            {
                Forget(s);
                SetState(s, BombState.Idle);
                return;
            }

            var shot = s.Shot;
            var pos = shot.transform.position;
            var rot = shot.transform.rotation;
            var di = shot.TryGetComponent<ProjectileImpactor>(out var impactor) ? impactor.DIContainer : null;
            float size = s.Size01;
            float blastMul = s.BlastMul;

            Forget(s);
            shot.ReturnToFactory();
            SetState(s, BombState.Idle);
            SpawnBlast(s, pos, rot, size, di, blastMul);
        }

        /// <summary>
        /// One trigger-bomb blast. <c>AffectSelfOverride = false</c>: the blast spares the pilot's
        /// own domain (their trail shields instead of breaking, teammates are untouched) while
        /// enemy mass and pilots inside it are hit and knocked back radially as by any Grizzly
        /// blast. The pilot's own launch is applied here, AWAY from the bomb - see
        /// <see cref="LaunchSelf"/>.
        /// </summary>
        void SpawnBlast(Slot s, Vector3 pos, Quaternion rot, float size01, Reflex.Core.Container di, float blastMul = 1f)
        {
            if (!config || config.AoePrefabs == null || _status == null) return;

            // Charge (Dig In): a bomb fired while dug in blasts wider, captured at the fire (Slot.BlastMul).
            float scale = config.BlastScaleForSize(size01) * Mathf.Max(1f, blastMul);
            float blastSeconds = 0f;
            foreach (var prefab in config.AoePrefabs)
            {
                if (!prefab) continue;
                var spawned = Instantiate(prefab, pos, rot);
                if (di != null)
                    GameObjectInjector.InjectRecursive(spawned.gameObject, di);
                spawned.Initialize(new AOEExplosion.InitializeStruct
                {
                    OwnDomain           = _status.Domain,
                    Vessel              = _status.Vessel,
                    MaxScale            = scale,
                    OverrideMaterial    = _status.AOEExplosionMaterial,
                    AnnonymousExplosion = false,
                    SpawnPosition       = pos,
                    SpawnRotation       = rot,
                    AffectSelfOverride  = false,
                });
                spawned.Detonate();
                if (blastSeconds <= 0f) blastSeconds = spawned.Duration;
            }

            bool rushing = IsRushing();
            LaunchSelf(pos, scale, blastSeconds, rushing);

            PlayAt(config.DetonateEvent, pos);
            OnBombDetonated?.Invoke(s.Side, size01);
            PayCleanPop(s, pos, scale, size01, rushing);
        }

        /// <summary>True while this hull's Rush burst is live, or ended inside the config's grace, and the
        /// Rush launch is on. Rush runs on every peer, so every peer answers alike.</summary>
        bool IsRushing()
        {
            if (!config || !config.RushLaunchesForward) return false;
            if (!TryGetComponent<ActionExecutorRegistry>(out var registry)) return false;
            var rush = registry.Get<GrizzlyRushActionExecutor>();
            return rush && rush.IsRushing(config.RushLaunchGraceSeconds);
        }

        /// <summary>SPACE level 5, Wide Pop: a clean pop counts from further away. Read off the replicated upgrade bits
        /// at the pop, so every peer pays the same pop the same way.</summary>
        bool WidePopActive() =>
            _status?.ElementalAbilityHandler != null && _status.ElementalAbilityHandler.IsUpgradeActive(Element.Space);

        /// <summary>
        /// A CLEAN POP gives powder back (<see cref="GrizzlyTriggerBombConfigSO.IsCleanPop"/>): the throw points
        /// forward and the bomb is close behind. Worked on EVERY peer from its own copy of the hull and the bomb,
        /// because each peer keeps its own copy of the pool and sizes the next bomb from it.
        /// </summary>
        void PayCleanPop(Slot s, Vector3 blastPos, float blastScale, float size01, bool rushing)
        {
            if (_status == null || _resources == null) return;
            var hull = _status.Transform;
            if (!hull || !TryGetAmmo(out _)) return;
            if (!config.IsCleanPop(hull.position - blastPos, hull.forward, rushing, blastScale * 0.5f, WidePopActive())) return;
            _resources.ChangeResourceAmount(config.AmmoIndex, config.CleanPopRefundForSize(size01));
            OnCleanPop?.Invoke(s.Side);
        }

        /// <summary>
        /// Throws the pilot AWAY from their own bomb when the blast catches them: direction is
        /// bomb -> hull, so a bomb left behind you throws you forward, one beside you throws you
        /// sideways, and one ahead of you stops you dead. MID-RUSH (B) the throw is along the nose instead,
        /// whatever side the bomb is on (<see cref="GrizzlyTriggerBombConfigSO.LaunchDirection"/>). Strength is the blast's own impulse
        /// (<c>scale / ExplosionDuration</c>, the AOE's <c>Impulse</c>) times
        /// <c>selfLaunchMultiplier</c>, full at the bomb and eased to <c>selfLaunchEdgeStrength</c>
        /// at the blast's edge (radius = half its scale - the AOE sphere's collider radius is 0.5),
        /// and nothing outside it. It rides <c>VesselTransformer.ModifyVelocity</c> with its own
        /// ceiling, <c>selfLaunchCeiling</c> (300 u/s): the launch was asked to throw three times
        /// as hard as the shared 100 u/s cap every other shove sits under, and raising the cap
        /// only for the launch's own lifetime keeps every knock-back the Grizzly takes where it was.
        ///
        /// <para>Applied on the SIMULATING machine only (the owner, or the server for an AI): the
        /// hull's transform is what replicates, and a peer pushing its copy of someone else's
        /// vessel would only fight that replication.</para>
        /// </summary>
        void LaunchSelf(Vector3 blastPos, float blastScale, float blastSeconds, bool rushing)
        {
            if (_status == null || !IsSimAuthority(_status)) return;
            var hull = _status.Transform;
            var transformer = _status.VesselTransformer;
            if (!hull || !transformer || blastSeconds <= 0f) return;

            float radius = blastScale * 0.5f;
            Vector3 away = hull.position - blastPos;

            // The blast catches the hull if the PATH it flew over the last frame came inside it, not only if the
            // hull is inside it now. At a low frame rate one frame carries a fast Grizzly a long way, and a pilot
            // who released as they passed their bomb could be tested on the far side of it and thrown nowhere
            // (Garrett, 2026-12-09). The path starts where the hull ended the frame before last - so it holds at
            // least one whole frame of flight whichever of this and the mover ran first - unless it teleported.
            Vector3 from = hull.position;
            if (_hullSamples >= 2 && _hullTeleportsAtFrameBefore == transformer.TeleportCount)
                from = _hullAtFrameBefore;
            float distance = ClosestApproach(blastPos, from, hull.position);
            if (distance > radius) return;

            // Away from the bomb as the hull is NOW, so one that flew past it is thrown on. Sitting on the bomb has
            // no "away"; the one direction the pilot controls stands in. Mid-Rush the nose wins outright.
            Vector3 direction = config.LaunchDirection(away, hull.forward, rushing);
            float falloff = Mathf.Lerp(1f, config.SelfLaunchEdgeStrength, radius > 0f ? distance / radius : 0f);
            float speed = blastScale / blastSeconds * config.SelfLaunchMultiplier * falloff;

            // A dug-in Grizzly is blasted out of turret stance, as the cannon's blast does - routed
            // through the controller so the replicated flag stays in sync.
            if (_status.IsTranslationRestricted && _status.Vessel is VesselController controller)
            {
                controller.SetTranslationRestricted(false);
                if (TryGetComponent<ActionExecutorRegistry>(out var registry))
                    registry.Get<GrizzlyDigInActionExecutor>()?.ReapplyRegen();
            }

            transformer.ModifyVelocity(direction * speed, config.SelfLaunchSeconds, false, config.SelfLaunchCeiling);
        }

        /// <summary>This trigger's bomb colour: the palette's DANGER signal colour
        /// (<c>GetDangerSignalColor</c>), turned a little one way for LT and the other for RT
        /// (<see cref="GrizzlyTriggerBombConfigSO.BombColor"/>). Read live; the config's fallback
        /// danger red stands in when no theme is resolvable yet.</summary>
        public Color BombColor(GrizzlyBombActionSO.TriggerSide side)
        {
            if (!config) return default;
            var theme = gameData ? gameData.ThemeManagerData : null;
            var colors = theme ? theme.ColorSet : null;
            var danger = colors ? colors.GetDangerSignalColor() : default;
            return config.BombColor(side == GrizzlyBombActionSO.TriggerSide.Left, danger);
        }

        static void PlayAt(FMODUnity.EventReference ev, Vector3 pos)
        {
            if (!ev.IsNull && AudioSystem.Instance)
                AudioSystem.Instance.PlaySFXEvent(ev, pos);
        }

        /// <summary>Returns a live bomb to the pool with no blast - turn end, disable, re-init.</summary>
        void ResolveSilently(Slot s)
        {
            if (!ShotIsLive(s)) { Forget(s); return; }
            var shot = s.Shot;
            Forget(s);
            shot.ReturnToFactory();
        }

        bool ShotIsLive(Slot s) =>
            s.Shot != null && s.Shot.isActiveAndEnabled && s.Shot.FlightGeneration == s.ShotGeneration;

        void Forget(Slot s)
        {
            if (s.Shot != null)
            {
                bool left = s.Side == GrizzlyBombActionSO.TriggerSide.Left;
                s.Shot.FlightEnded -= left ? HandleLeftFlightEnded : HandleRightFlightEnded;
                s.Shot.VesselStruck -= left ? HandleLeftVesselStruck : HandleRightVesselStruck;
            }
            s.Shot = null;
        }

        void SetState(Slot s, BombState next)
        {
            s.AiPending = false;   // whatever the autopilot was waiting for has landed
            if (s.State == next) return;
            s.State = next;
            OnBombStateChanged?.Invoke(s.Side, next);
        }

        // ── Autopilot drive ───────────────────────────────────────────────────

        /// <summary>True while an autopilot flies this hull - an AI player, a released companion,
        /// or the menu's lava-lamp autopilot. Gated on the PILOT, so every autopilot flies the
        /// same kit a human does (REDLINE.md §5's rule).</summary>
        bool IsAutopilotDriven => _status.AIPilot != null && _status.AIPilot.AutoPilotEnabled;

        /// <summary>
        /// The bomb-jump an autopilot cannot press. Each trigger in turn, on the simulating
        /// machine: TAP while the stick is straight (inside
        /// <see cref="GrizzlyTriggerBombConfigSO.AiFireStickBand"/>) and the pool can pay for a full bomb,
        /// which PLANTS it at the nose; fly over it; and pop it once it is behind
        /// (<see cref="AutopilotShouldDetonate"/>) - inside its blast, so the hull is thrown forward, away
        /// from it. With planting off (<see cref="GrizzlyTriggerBombConfigSO.PlantTapSeconds"/> 0) the same
        /// tap throws the bomb, and the drive freezes it
        /// <see cref="GrizzlyTriggerBombConfigSO.AiFreezeDistance"/> ahead and blows it behind. Every step
        /// goes through the REPLICATED press/release, so every peer runs the same bomb a human's
        /// pull would have produced (an autopilot writes no analog, so every peer reads a full
        /// press).
        /// </summary>
        void AutopilotDrive(IInputStatus input)
        {
            if (!config || config.AiFireStickBand <= 0f) return;
            var handler = _status.ActionHandler;
            if (handler == null) return;

            float stick = Mathf.Max(Mathf.Abs(input.XSum), Mathf.Abs(input.YSum));
            var hull = _status.Transform;

            for (int i = 0; i < _slots.Length; i++)
            {
                var s = _slots[i];
                if (s.AiPending && Time.time - s.AiPendingSince < AiCommandTimeoutSeconds) continue;
                if (!ResolveBoundInput(s, handler)) continue;
                var ie = s.BoundInput.Value;

                switch (s.State)
                {
                    case BombState.Idle:
                        if (stick > config.AiFireStickBand) break;
                        if (Time.time - _aiLastFireTime < config.AiFireIntervalSeconds) break;
                        if (!TryGetAmmo(out float ammo) || ammo + 1e-5f < config.MaxAmmoCost) break;
                        if (hull && config.AiLaunchMinRange > 0f &&
                            (_status.AIPilot.ObjectivePosition - hull.position).sqrMagnitude <
                            config.AiLaunchMinRange * config.AiLaunchMinRange) break;
                        _aiLastFireTime = Time.time;
                        Command(s);
                        handler.PerformShipControllerActionsReplicated(ie);   // arm
                        handler.StopShipControllerActionsReplicated(ie);      // a tap: plant (or fire, with planting off)
                        break;

                    case BombState.Planted:
                        if (!AutopilotShouldDetonate(s, hull)) break;
                        Command(s);
                        handler.PerformShipControllerActionsReplicated(ie);   // pop
                        handler.StopShipControllerActionsReplicated(ie);      // an autopilot never holds a trigger
                        break;

                    case BombState.InFlight:
                        if (!ShotIsLive(s) || !hull) break;
                        if ((s.Shot.transform.position - hull.position).sqrMagnitude <
                            config.AiFreezeDistance * config.AiFreezeDistance) break;
                        Command(s);
                        handler.PerformShipControllerActionsReplicated(ie);   // freeze
                        break;

                    case BombState.Frozen:
                        if (!AutopilotShouldDetonate(s, hull)) break;
                        Command(s);
                        handler.StopShipControllerActionsReplicated(ie);      // detonate
                        break;

                    case BombState.Arming:
                        // An autopilot never holds a trigger; an Arming slot is a press whose
                        // release is still in flight, or one a human left armed when autopilot
                        // took over. Release it.
                        Command(s);
                        handler.StopShipControllerActionsReplicated(ie);
                        break;
                }
            }
        }

        /// <summary>
        /// Whether an autopilot blows its frozen or planted bomb now. The old drive (<see cref="GrizzlyTriggerBombConfigSO.AiLaunchAimDegrees"/>
        /// 180) flies <see cref="GrizzlyTriggerBombConfigSO.AiDetonateBehindDistance"/> past it. An aimed drive waits until the
        /// launch - straight away from the bomb, and not steerable - points at <see cref="AIPilot.ObjectivePosition"/>, or
        /// until the hull is about to leave the blast and would get nothing.
        /// </summary>
        bool AutopilotShouldDetonate(Slot s, Transform hull)
        {
            if (!ShotIsLive(s) || !hull || Time.time - s.FrozenSince >= AiMaxFrozenSeconds) return true;
            Vector3 away = hull.position - s.Shot.transform.position;
            if (config.AiLaunchAimDegrees >= 180f)
                return Vector3.Dot(away, hull.forward) >= config.AiDetonateBehindDistance;

            float separation = away.magnitude;
            float leaving = config.MaxBlastScale * 0.5f * 0.85f;
            if (separation >= leaving) return true;
            if (separation < config.AiLaunchMinSeparation) return false;
            Vector3 toObjective = _status.AIPilot.ObjectivePosition - hull.position;
            return toObjective.sqrMagnitude > 1e-4f && Vector3.Angle(away, toObjective) <= config.AiLaunchAimDegrees;
        }

        void Command(Slot s)
        {
            s.AiPending = true;
            s.AiPendingSince = Time.time;
        }

        /// <summary>Which input event this trigger's action is bound to on THIS vessel - read
        /// off the binding maps rather than assumed, and retried until it succeeds (the maps are
        /// populated after executors initialize, vessel contract rule 6).</summary>
        bool ResolveBoundInput(Slot s, R_VesselActionHandler handler)
        {
            if (s.BoundInput.HasValue) return true;
            foreach (InputEvents ie in Enum.GetValues(typeof(InputEvents)))
            {
                _bindScratch.Clear();
                handler.CollectBoundActions(ie, _bindScratch);
                foreach (var action in _bindScratch)
                {
                    if (action is GrizzlyBombActionSO bomb && bomb.Side == s.Side)
                    {
                        s.BoundInput = ie;
                        _bindScratch.Clear();
                        return true;
                    }
                }
            }
            _bindScratch.Clear();
            return false;
        }

        /// <summary>
        /// True on the machine that simulates this vessel's motion: the network owner (a human's
        /// own client, or the server for an AI), or any machine when no network session is live.
        /// </summary>
        static bool IsSimAuthority(IVesselStatus status)
        {
            var player = status?.Player;
            if (player == null) return false;
            if (player.IsNetworkOwner) return true;
            var nm = Unity.Netcode.NetworkManager.Singleton;
            return nm == null || !nm.IsListening;
        }
    }
}
