using System.Collections.Generic;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A game mode's coach for the AI's sword hand (<see cref="SwordfishSwordAutopilot.Coach"/>). Asked every frame
    /// before the hand's own decisions; while it answers true it owns the trigger mirrors that frame, and the hand's own
    /// stroke / combo / energize choice waits. It writes nothing itself: the hand writes what it returns, through the
    /// same mirrors a pilot's fingers do, so the AI still acts through input only and the vessel's sword code is
    /// unchanged. Spearline's (<c>SpearlineController.SwordCoach</c>) holds the stroke that cuts the seal open.
    /// </summary>
    public interface ISwordfishSwordCoach
    {
        /// <summary>True while the coach holds the triggers this frame (<paramref name="left"/>,
        /// <paramref name="right"/> in 0..1).</summary>
        bool TryHold(Transform ship, out float left, out float right);
    }

    /// <summary>
    /// The AI's sword hand. An autopiloted Rhino used to fly with its blade parked: the sword is
    /// posed by the triggers and nothing in <see cref="AIPilot"/> writes triggers, so an AI Rhino
    /// never swung, never energized, and therefore never popped a super-shield or laid an
    /// afterimage - the whole kit was a human-only feature. This writes the trigger MIRRORS
    /// (<c>InputStatus.LeftTriggerAnalog / RightTriggerAnalog</c>) the way a pilot's fingers do, on
    /// the machine that owns the AI's input, so the pose, the stance, the swipe recovery and the
    /// energize all run through the shipped sword code and replicate exactly as a human's do
    /// (<see cref="ShieldSwipeActionExecutor"/>).
    ///
    /// <para><b>What it decides</b>, every <see cref="thinkSeconds"/>:</para>
    /// <list type="bullet">
    /// <item><b>Energize</b> when the blade is ready (no cooldown) and hardened mass is near, or a crowd
    /// of hostile prisms is in reach: hold both triggers - the chop stance - until the blade ignites.
    /// (There is no energy to spend since 2026-10-26.)</item>
    /// <item><b>Combo</b> (2026-10-26): sometimes, instead of one stroke, TAP a string of triggers - two
    /// taps for a combo, three for a finisher, the first on the target's side - quickly enough that the
    /// shipped detector links them (<see cref="SwordfishSwordComboDetector"/>, under its combo window and
    /// tap length). The detector reads the same mirrors, so the AI's flourish plays on every peer.</item>
    /// <item><b>Swing</b> at the nearest hostile prism in reach: pull the trigger on its side for one
    /// stroke, release, and let the swipe recovery run before the next.</item>
    /// <item>Otherwise hold the blade at rest.</item>
    /// </list>
    /// <para>It never steers (the pilot owns the sticks) and never fights a human: it drives only
    /// while the vessel's autopilot is on, and lets go of both triggers the frame it stops.</para>
    /// </summary>
    public sealed class SwordfishSwordAutopilot : MonoBehaviour
    {
        [Header("Refs")]
        [Tooltip("The sword's brain (ScaleSkimmerObject). Found under the vessel when empty.")]
        [SerializeField] ShieldSkimmerScaleDriver sword;

        [Tooltip("The Rhino's VesselStatus (this GameObject's).")]
        [SerializeField] VesselStatus vesselStatus;

        [Header("Decisions")]
        [Tooltip("Seconds between target searches.")]
        [SerializeField, Min(0.02f)] float thinkSeconds = 0.15f;

        [Tooltip("Reach searched for a target, as a multiple of the blade's current length.")]
        [SerializeField, Min(0.5f)] float reachMultiple = 1.1f;

        [Tooltip("How long one stroke holds its trigger, seconds.")]
        [SerializeField, Min(0.05f)] float strokeSeconds = 0.3f;

        [Tooltip("Pause after a stroke before the next, seconds - longer than the swipe recovery so a " +
                 "stroke is never swallowed by it.")]
        [SerializeField, Min(0f)] float restSeconds = 0.45f;

        [Header("Energize")]
        [Tooltip("With no hardened mass near, energize anyway once this many hostile prisms are in reach.")]
        [SerializeField, Min(1)] int energizeCrowd = 6;

        [Tooltip("Hardened (super-shielded) mass within this multiple of the reach makes energizing worth it.")]
        [SerializeField, Min(0.5f)] float hardenedSearchMultiple = 1.6f;

        [Tooltip("Give up holding the stance after this long, seconds (the blade could not ignite).")]
        [SerializeField, Min(0.5f)] float stanceTimeoutSeconds = 2f;

        [Header("Combos")]
        [Tooltip("Chance (0..1) that a swing at a target is a combo string instead of one stroke.")]
        [SerializeField, Range(0f, 1f)] float comboChance = 0.35f;
        [Tooltip("Chance (0..1) that a combo is a three-tap FINISHER rather than two taps (always a finisher " +
                 "while the blade is energized - the energized flourishes are the bigger ones).")]
        [SerializeField, Range(0f, 1f)] float finisherChance = 0.4f;
        [Tooltip("Seconds each tap holds its trigger. Keep it under the combo library's tapMaxHoldSeconds " +
                 "(0.3), or the press reads as a HOLD and breaks the chain.")]
        [SerializeField, Min(0.02f)] float comboTapSeconds = 0.08f;
        [Tooltip("Seconds between one tap's release and the next press. Tap + gap must stay under the " +
                 "library's comboWindowSeconds (0.35), or the taps never link.")]
        [SerializeField, Min(0.02f)] float comboGapSeconds = 0.1f;
        [Tooltip("Seconds the hand rests after a combo, so the flourish plays out before the next swing.")]
        [SerializeField, Min(0f)] float comboRecoverSeconds = 0.9f;

        enum Intent { Rest = 0, Stroke = 1, Recover = 2, Stance = 3, Combo = 4 }

        readonly List<Prism> _nearby = new(64);
        System.Predicate<Prism> _ownAfterimage;
        Intent _intent;
        float _intentUntil;
        float _nextThink;
        float _strokeSign;
        bool _driving;

        // The combo being tapped: its letters, the one being played, and whether its trigger is down.
        readonly char[] _combo = new char[SwordfishSwordComboDetector.MaxLength];
        int _comboLength, _comboIndex;
        bool _comboPressed;
        System.Random _rng;

        IVesselStatus Status => vesselStatus;

        /// <summary>True while this component owns the trigger mirrors - the swipe executor follows
        /// them through an autopilot instead of dropping them.</summary>
        public bool DrivesTriggers => _driving;

        /// <summary>A mode's coach, asked first every frame (<see cref="ISwordfishSwordCoach"/>). Set by the mode
        /// when it arms the AI; null (the default) leaves the hand to its own decisions.</summary>
        public ISwordfishSwordCoach Coach { get; set; }

        void Awake()
        {
            if (!vesselStatus) TryGetComponent(out vesselStatus);
            if (!sword) sword = GetComponentInChildren<ShieldSkimmerScaleDriver>(true);
            // Its own generator, never UnityEngine.Random: that is global state deterministic systems seed.
            _rng = new System.Random(GetInstanceID());
        }

        void OnDisable() => LetGo();

        void Update()
        {
            var input = ShouldDrive() ? Status.InputStatus : null;
            if (input == null)
            {
                LetGo();
                return;
            }

            _driving = true;
            float now = Time.time;
            if (Coach != null && Coach.TryHold(Status.ShipTransform, out float coachLeft, out float coachRight))
            {
                // The coach's frame: the hand's own intent is dropped, so it picks afresh once the coach lets go.
                _intent = Intent.Rest;
                _comboPressed = false;
                _nextThink = now + thinkSeconds;
                input.LeftTriggerAnalog = Mathf.Clamp01(coachLeft);
                input.RightTriggerAnalog = Mathf.Clamp01(coachRight);
                return;
            }
            if (now >= _nextThink)
            {
                _nextThink = now + thinkSeconds;
                Think(now);
            }

            float lt = 0f, rt = 0f;
            switch (_intent)
            {
                case Intent.Stance:
                    lt = rt = 1f;
                    if (sword.IsEnergized || now >= _intentUntil) Begin(Intent.Rest, now, 0f);
                    break;
                case Intent.Stroke:
                    if (_strokeSign > 0f) rt = 1f; else lt = 1f;
                    if (now >= _intentUntil) Begin(Intent.Recover, now, restSeconds);
                    break;
                case Intent.Recover:
                    if (now >= _intentUntil) Begin(Intent.Rest, now, 0f);
                    break;
                case Intent.Combo:
                    if (now >= _intentUntil) StepCombo(now);
                    if (_comboPressed)
                    {
                        if (_combo[_comboIndex] == 'R') rt = 1f; else lt = 1f;
                    }
                    break;
            }

            input.LeftTriggerAnalog = lt;
            input.RightTriggerAnalog = rt;
        }

        // The machine that writes this vessel's input: the server for an AI player (its owner), the
        // local machine off the network. A write anywhere else would land in InputStatus's local
        // fallback and do nothing, so this is a correctness gate as much as a cost one.
        bool ShouldDrive()
        {
            if (!sword || vesselStatus == null || !Status.AutoPilotEnabled) return false;
            var player = Status.Player;
            if (player == null) return false;
            return player.IsNetworkOwner || player is not NetworkBehaviour { IsSpawned: true };
        }

        void Think(float now)
        {
            // A stroke or a stance plays out; a recover waits. Only a resting hand picks anew.
            if (_intent != Intent.Rest) return;

            var swing = sword.Skimmer ? sword.Skimmer.SwingKinematics : null;
            var index = PrismSpatialIndex.Instance;
            if (swing == null || !swing.IsReady || index == null || !index.IsAvailable) return;

            Transform ship = Status.ShipTransform;
            float reach = Mathf.Max(5f, 2f * swing.HalfLength) * reachMultiple;
            _ownAfterimage ??= sword.IsOwnAfterimage;
            var look = Look(index, _nearby, ship.position, reach, hardenedSearchMultiple, Status.Domain,
                CanEnergize(), sword.SuperShieldUpgradeActive, energizeCrowd, _ownAfterimage);

            if (look.Energize)
            {
                Begin(Intent.Stance, now, stanceTimeoutSeconds);
                return;
            }

            var nearest = look.Nearest;
            if (!nearest) return;
            float side = ship.InverseTransformPoint(nearest.transform.position).x;
            _strokeSign = side >= 0f ? 1f : -1f;

            if (_rng.NextDouble() < comboChance)
            {
                BeginCombo(now, sword.IsEnergized || _rng.NextDouble() < finisherChance ? 3 : 2);
                return;
            }
            Begin(Intent.Stroke, now, strokeSeconds);
        }

        /// <summary>What one look around decides: <see cref="Energize"/> now, or else swing at
        /// <see cref="Nearest"/> (null when no hostile prism is in reach).</summary>
        internal readonly struct SwordLook
        {
            public readonly bool Energize;
            public readonly Prism Nearest;

            public SwordLook(bool energize, Prism nearest)
            {
                Energize = energize;
                Nearest = nearest;
            }
        }

        /// <summary>
        /// The hand's search (2026-12-02). Energize when the blade can charge and either hardened mass
        /// (only once it can pop it) is within <paramref name="hardenedSearchMultiple"/> x reach or
        /// <paramref name="energizeCrowd"/> hostile prisms are in reach; otherwise the nearest hostile prism
        /// in reach. Own-domain prisms and the hand's own afterimages never count.
        ///
        /// <para>It decides what the search before it decided, for less. In Cleave I4 the wide sphere
        /// held most of the arena and the loop read every prism's transform: 12-19 ms a look on an offline
        /// host, 47-66 ms in a frame where three of the four AIs looked. Now it searches the wide sphere
        /// only when hardened mass there can change the answer (the blade can charge and pop), and the
        /// reach otherwise; it reads a prism's transform only after the domain test; and it stops at the
        /// first prism that settles an energize, since the target is not used then. Both searches pick
        /// prisms by the index's stored position, so they agree wherever that position is the prism's
        /// (the movers contract, <see cref="Prism.NotifyPositionChanged"/>). Pinned against the old search
        /// on seeded fields by <c>SwordfishSwordSearchTests</c>.</para>
        /// </summary>
        internal static SwordLook Look(PrismSpatialIndex index, List<Prism> nearby, Vector3 shipPosition,
            float reach, float hardenedSearchMultiple, CosmicShore.Data.Domains domain, bool canEnergize,
            bool canPop, int energizeCrowd, System.Predicate<Prism> isOwnAfterimage)
        {
            // Hardened mass beyond the reach decides only an energize the blade can pop with; the crowd
            // count decides only an energize. With neither, only the reach can change the answer.
            bool wantHardened = canEnergize && canPop;
            float reachSq = reach * reach;
            index.QuerySphere(shipPosition, wantHardened ? reach * hardenedSearchMultiple : reach, nearby);

            Prism nearest = null;
            float nearestSq = reachSq;
            int inReach = 0;
            bool energize = false;
            for (int i = 0; i < nearby.Count; i++)
            {
                // QuerySphere returns only live objects and nothing runs between it and this loop.
                var p = nearby[i];
                if (p.destroyed || p.Domain == domain) continue;
                float sq = (p.transform.position - shipPosition).sqrMagnitude;
                bool hardened = wantHardened && p.prismProperties is { IsSuperShielded: true };
                if (sq >= reachSq && !hardened) continue;
                if (isOwnAfterimage(p)) continue;
                if (hardened || (canEnergize && sq < reachSq && ++inReach >= energizeCrowd))
                {
                    energize = true;
                    break;
                }
                if (sq < nearestSq)
                {
                    nearestSq = sq;
                    nearest = p;
                }
            }
            nearby.Clear();
            return new SwordLook(energize, energize ? null : nearest);
        }

        // The blade can charge: not already charging, lit or cooling down.
        bool CanEnergize() => sword.EnergizePhase == SwordfishSwordEnergizePhase.Idle;

        /// <summary>A string of <paramref name="length"/> taps, the first on the target's side, the rest
        /// picked at random so the AI plays the whole library rather than one move.</summary>
        void BeginCombo(float now, int length)
        {
            _comboLength = Mathf.Clamp(length, 2, _combo.Length);
            _combo[0] = _strokeSign > 0f ? 'R' : 'L';
            for (int i = 1; i < _comboLength; i++) _combo[i] = _rng.Next(2) == 0 ? 'R' : 'L';
            _comboIndex = 0;
            _comboPressed = true;
            Begin(Intent.Combo, now, comboTapSeconds);
        }

        // One edge of the string: a tap lifts after comboTapSeconds, the next tap comes comboGapSeconds
        // later, and after the last lift the hand rests while the flourish plays.
        void StepCombo(float now)
        {
            if (_comboPressed)
            {
                _comboPressed = false;
                if (_comboIndex >= _comboLength - 1)
                {
                    Begin(Intent.Recover, now, comboRecoverSeconds);
                    return;
                }
                _intentUntil = now + comboGapSeconds;
                return;
            }
            _comboIndex++;
            _comboPressed = true;
            _intentUntil = now + comboTapSeconds;
        }

        void Begin(Intent intent, float now, float seconds)
        {
            _intent = intent;
            _intentUntil = now + seconds;
        }

        void LetGo()
        {
            if (!_driving) return;
            _driving = false;
            _intent = Intent.Rest;
            _comboPressed = false;
            var input = vesselStatus != null ? Status.InputStatus : null;
            if (input == null) return;
            input.LeftTriggerAnalog = 0f;
            input.RightTriggerAnalog = 0f;
        }
    }
}
