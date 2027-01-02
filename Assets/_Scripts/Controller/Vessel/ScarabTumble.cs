using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>How the Scarab's triggers fly it. The names are the Vessel Studio's own (scarab-sim.js MODES).</summary>
    public enum ScarabFlightStyle
    {
        /// <summary>"Unity today": RT is the analog engine, LT the drift, the Snap Dash a double-tap (SCARAB.md §3.2).</summary>
        UnityToday = 0,
        /// <summary>"Tumble, plain": RT rolls forward, LT rolls backward; no chain, no wind, no half roll.</summary>
        TumblePlain = 1,
        /// <summary>"Tumble, full": the rolls with the landing chain, the wind launch and the half roll.</summary>
        TumbleFull = 2,
    }

    /// <summary>What just happened in a tumble, for the cosmetics (the page's <c>tell</c> kinds).</summary>
    public enum ScarabTumbleCue
    {
        RollForward = 1,
        RollBack = 2,
        WindowOpen = 3,
        CleanLanding = 4,
        TooEarly = 5,
        LinkFaded = 6,
        ChainLost = 7,
        Launch = 8,
        HalfRoll = 9,
    }

    /// <summary>Every number of the Tumble, in the studio's keys and units (scarab-sim.js SHIPPED). Authored on
    /// <see cref="ScarabTumbleConfigSO"/>.</summary>
    public struct ScarabTumbleTuning
    {
        public float RollTime, Push, Glide, CoastDrag;
        public int Links, HeldRolls;
        public float LinkGain, Early, Late, Tighten, ChainHold;
        public float Brake, Store, WindCap, WindFade, BackNose, Reverse;
        public bool Flip;
        public float FlipKeep, BallPower;
        public float LaunchTime, OverDrag, HardMax, FlipTime, FlipPress, LinkKick, JukeClean;
    }

    /// <summary>
    /// The Scarab's Tumble (SCARAB.md §3.12): one RT press is one forward somersault that pushes along the nose, one LT
    /// press is one backward somersault that brakes, stores the speed it shed as WIND, and past a standstill flies the
    /// hull backward. A press that lands inside the landing window links the rolls into a chain that raises the top speed.
    /// RT after a back roll releases the wind along the new nose. Both triggers together turn the hull round.
    ///
    /// Ported line for line from the Vessel Studio's Scarab page (<c>Docs/Studios/VesselStudio/scarab-sim.js</c>:
    /// <c>edge</c>, <c>windowOf</c>, <c>startRoll</c>, <c>press</c>, <c>stepPilot</c>), and held to it by
    /// <c>ScarabTumbleTests</c>, whose golden numbers come from running the page's own function. Pure: no scene, no
    /// input device, no clock of its own beyond the seconds it is given. The caller owns steering, position and the
    /// Snap Dash.
    ///
    /// Two callers. The machine that flies the hull calls <see cref="Step"/> (<see cref="ScarabVesselTransformer"/>);
    /// every other machine calls <see cref="Replay"/> on its own copy with the pilot's replicated triggers, which
    /// turns the visible hull and touches no flight state (<see cref="ScarabTumbleVisual"/>).
    /// </summary>
    public sealed class ScarabTumble
    {
        /// <summary>The page's fixed step. Longer frames are cut into steps this size, so a slow machine rolls on the same beat.</summary>
        public const float StepSeconds = 1f / 120f;

        const float PressOn = 0.35f, PressOff = 0.15f;     // the page's edge(): a press past .35, let go under .15
        const float LeastTurn = 0.66f;                     // a roll is never less than two thirds of a turn
        const float MinWind = 8f;                          // u/s of wind worth a launch
        const float FullWindShare = 0.85f;                 // this much of the wind cap also asks for the Snap Dash
        const double Tau = Math.PI * 2.0;

        struct Trigger { public bool On; public double At; }

        struct Roll
        {
            public int Dir;                // +1 forward, -1 backward, 0 = no roll
            public double P;               // 0..1 through the roll
            public float Depth;
            public bool Clean, Opened;
            public double From, To;        // the spin it turns between, radians
            public int NextDir;            // a queued press, 0 = none
            public bool NextClean;
            public float NextDepth;
        }

        /// <summary>The numbers. Set every frame by the caller, so an edit in the Inspector is felt at once.</summary>
        public ScarabTumbleTuning K;

        /// <summary>Raised as things happen. Cosmetics only: nothing here waits on it.</summary>
        public event Action<ScarabTumbleCue> Cue;

        ScarabFlightStyle _style = ScarabFlightStyle.TumbleFull;
        Trigger _rt, _lt;
        Roll _roll;
        double _t, _landT, _cleanUntil;
        double _spin;
        int _want, _held;
        float _launchLeft, _launchRate;
        bool _launching;
        bool _flipping;
        double _flipS;
        Vector3 _flipV0;

        public ScarabTumble() => Reset();

        // ---- what the outside reads -------------------------------------------------------------

        public ScarabFlightStyle Style => _style;
        /// <summary>+1 rolling forward, -1 rolling backward, 0 not rolling.</summary>
        public int RollDirection => _roll.Dir;
        /// <summary>0..1 through this roll.</summary>
        public float RollProgress => _roll.Dir != 0 ? Mathf.Clamp01((float)_roll.P) : 0f;
        /// <summary>Rolls started since the last reset: a new number is a new roll.</summary>
        public int RollCount { get; private set; }
        /// <summary>Clean landings in a row, 0..links.</summary>
        public int Chain { get; private set; }
        public float Chain01 => K.Links > 0 ? Mathf.Clamp01(Chain / (float)K.Links) : 0f;
        /// <summary>Speed stored by back rolls, u/s.</summary>
        public float Wind { get; private set; }
        public float Wind01 => K.WindCap > 0f ? Mathf.Clamp01(Wind / K.WindCap) : 0f;
        /// <summary>The hull is flying backward: its velocity is along minus its nose.</summary>
        public bool Reversing { get; private set; }
        /// <summary>A half roll is turning the hull round; steering waits for it.</summary>
        public bool Flipping => _flipping;
        /// <summary>The landing window is open: a press now links.</summary>
        public bool WindowOpen => _style == ScarabFlightStyle.TumbleFull
                                  && (_roll.Dir != 0 ? _roll.Opened : _t - _landT <= Window().late);
        public bool RightHeld => _rt.On;
        /// <summary>This frame's launch emptied a nearly full wind: the caller fires the Snap Dash if it may.</summary>
        public bool FullWindLaunch { get; private set; }
        /// <summary>The visible somersault, degrees about the hull's own right axis, nose down positive (a forward roll).
        /// The page turns a right-handed hull whose nose is -Z, so its negative spin is Unity's positive pitch.</summary>
        public float SpinDegrees => (float)(-_spin * 180.0 / Math.PI);
        /// <summary>The live top speed as a multiple of the hull's own.</summary>
        public float TopSpeedScale => _style == ScarabFlightStyle.TumbleFull ? 1f + K.LinkGain * Chain : 1f;
        /// <summary>The landing window now, seconds before and after a landing. It shrinks as the chain grows.</summary>
        public (float early, float late) Window()
        {
            float k = Mathf.Lerp(1f, K.Tighten, K.Links > 0 ? Chain / (float)K.Links : 0f);
            return (K.Early * k, K.Late * k);
        }
        /// <summary>Seconds left in this roll.</summary>
        public float RollSecondsLeft => _roll.Dir != 0 ? Mathf.Max(0f, (float)(1.0 - _roll.P) * K.RollTime) : 0f;

        // ---- what the outside does --------------------------------------------------------------

        /// <summary>Swap how the hull flies, in flight (the page's <c>setMode</c>). A no-op when nothing changed.</summary>
        public void SetStyle(ScarabFlightStyle style)
        {
            if (style == _style) return;
            _style = style;
            Chain = 0; Wind = 0f; _roll = default; _launching = false; _flipping = false; _spin = 0; _want = 0; Reversing = false;
        }

        public void Reset()
        {
            _rt = _lt = new Trigger { On = false, At = -9 };
            _roll = default;
            _t = 0; _landT = -9; _cleanUntil = -9; _spin = 0;
            _want = 0; _held = 0; RollCount = 0; Chain = 0; Wind = 0f;
            _launching = false; _launchLeft = _launchRate = 0f;
            _flipping = false; _flipS = 0; _flipV0 = Vector3.zero;
            Reversing = false; FullWindLaunch = false;
        }

        /// <summary>A committed juke is a landing: the next press links.</summary>
        public void NoteCommittedJuke()
        {
            if (_style == ScarabFlightStyle.TumbleFull) _cleanUntil = _t + K.JukeClean;
        }

        /// <summary>A danger prism or an opponent's debuff: the chain is gone.</summary>
        public void BreakChain()
        {
            if (Chain == 0) return;
            Chain = 0;
            Cue?.Invoke(ScarabTumbleCue.ChainLost);
        }

        /// <summary>One press with no trigger behind it (the phone slider's flick): a full-depth forward tap.</summary>
        public void Tap()
        {
            Press(1, 1f, Vector3.zero, allowFlip: false);
        }

        /// <summary>
        /// One frame of flight on the machine that flies the hull. <paramref name="velocity"/> is the hull's own velocity;
        /// <paramref name="topSpeed"/> and <paramref name="accelScale"/> are the live Time-scaled values;
        /// <paramref name="convergence"/> is how much of the gap to the nose the velocity closes this frame (the shipped
        /// drift grip). Returns the yaw the hull must turn about its own up this frame, in degrees: 0 outside a half roll.
        /// </summary>
        public float Step(ref Vector3 velocity, Vector3 nose, Vector3 up, float rt, float lt, float accelScale,
                          float topSpeed, float convergence, float dt)
        {
            FullWindLaunch = false;
            float yaw = 0f;
            bool gripped = false;
            int steps = StepsIn(dt);
            float h = dt / steps;
            for (int i = 0; i < steps; i++)
            {
                _t += h;
                StepTriggers(rt, lt, velocity, accelScale, h, out float thrust, out float brake, out float drag);
                if (_flipping)
                {
                    float turned = StepFlip(h);
                    yaw += turned;
                    nose = Quaternion.AngleAxis(turned, up) * nose;
                    velocity = FlipVelocity(nose);
                    continue;
                }

                // ---- the course: how much of the velocity the nose takes ----
                float v = velocity.magnitude;
                if (!gripped && v > 1e-3f)
                {
                    velocity = Vector3.Slerp(velocity / v, Reversing ? -nose : nose, convergence) * v;
                    gripped = true;
                }
                StepSpeed(ref velocity, v, nose, thrust, brake, drag, topSpeed * TopSpeedScale, h);
            }
            return yaw;
        }

        /// <summary>One frame of the visible roll only, on a machine that does not fly the hull.</summary>
        public void Replay(float rt, float lt, float dt)
        {
            int steps = StepsIn(dt);
            float h = dt / steps;
            for (int i = 0; i < steps; i++)
            {
                _t += h;
                StepTriggers(rt, lt, Vector3.zero, 1f, h, out _, out _, out _);
                if (_flipping) StepFlip(h);
            }
        }

        static int StepsIn(float dt) => Mathf.Clamp(Mathf.CeilToInt(dt / StepSeconds - 0.05f), 1, 60);

        // ---- the page, line for line -------------------------------------------------------------

        static bool Edge(double t, ref Trigger b, float x)
        {
            if (!b.On && x > PressOn) { b.On = true; b.At = t; return true; }
            if (b.On && x < PressOff) b.On = false;
            return false;
        }

        void StartRoll(int dir, bool clean, float depth, bool auto = false)
        {
            bool full = _style == ScarabFlightStyle.TumbleFull;
            RollCount++;
            if (full && dir > 0)
            {
                if (clean)
                {
                    _held = 0;
                    if (Chain < K.Links) Chain++;
                    Cue?.Invoke(ScarabTumbleCue.CleanLanding);
                }
                else if (auto && ++_held >= K.HeldRolls)
                {
                    _held = 0;
                    if (Chain > 0) { Chain--; Cue?.Invoke(ScarabTumbleCue.LinkFaded); }
                }
                if (Wind > MinWind)
                {
                    _launching = true;
                    _launchLeft = Wind;
                    _launchRate = Wind / Mathf.Max(0.01f, K.LaunchTime);
                    if (Wind > K.WindCap * FullWindShare) FullWindLaunch = true;
                    Wind = 0f;
                    Cue?.Invoke(ScarabTumbleCue.Launch);
                }
            }
            // the hull keeps the angle it has and rolls on to the next whole turn, never less than two thirds of one
            double turns = _spin / Tau;
            bool whole = Math.Abs(turns - Math.Round(turns)) < 1e-3;
            double to = dir > 0 ? Math.Floor(turns + 1e-6) * Tau - (whole ? Tau : 0)
                                : Math.Ceiling(turns - 1e-6) * Tau + (whole ? Tau : 0);
            if (Math.Abs(to - _spin) < Tau * LeastTurn) to -= dir * Tau;
            _roll = new Roll { Dir = dir, P = 0, Depth = depth, Clean = clean, From = _spin, To = to };
            Cue?.Invoke(dir > 0 ? ScarabTumbleCue.RollForward : ScarabTumbleCue.RollBack);
        }

        void Press(int dir, float depth, Vector3 velocity, bool allowFlip = true)
        {
            bool full = _style == ScarabFlightStyle.TumbleFull;
            var win = Window();
            if (_flipping) return;   // a half roll finishes first: a trigger still held then rolls on
            if (allowFlip && full && K.Flip && Math.Abs(_rt.At - _lt.At) < K.FlipPress && _rt.On && _lt.On)
            {   // both triggers together
                _flipping = true; _flipS = 0; _flipV0 = velocity;
                _roll = default; _spin = Math.Round(_spin / Tau) * Tau; _launching = false; Wind = 0f;
                FullWindLaunch = false;
                Cue?.Invoke(ScarabTumbleCue.HalfRoll);
                return;
            }
            if (_roll.Dir == 0) { StartRoll(dir, full && (_t - _landT <= win.late || _t < _cleanUntil), depth); return; }
            double left = (1.0 - _roll.P) * K.RollTime;
            if (_roll.Dir != dir) { StartRoll(dir, full && left <= win.early, depth); return; }   // changing direction never waits
            if (!full) { Queue(dir, false, depth); return; }
            if (left <= win.early || _t < _cleanUntil) { Queue(dir, true, depth); return; }
            if (_roll.P < 0.12) return;   // the same press
            if (dir > 0 && Chain > 0) Chain--;
            Cue?.Invoke(ScarabTumbleCue.TooEarly);
            Queue(dir, false, depth);
        }

        void Queue(int dir, bool clean, float depth)
        {
            _roll.NextDir = dir; _roll.NextClean = clean; _roll.NextDepth = depth;
        }

        void StepTriggers(float rtRaw, float ltRaw, Vector3 velocity, float accelScale, float dt,
                          out float thrust, out float brake, out float drag)
        {
            thrust = brake = drag = 0f;
            bool full = _style == ScarabFlightStyle.TumbleFull;
            float rt = _flipping ? 0f : Mathf.Clamp01(rtRaw), lt = _flipping ? 0f : Mathf.Clamp01(ltRaw);
            bool rtE = Edge(_t, ref _rt, rtRaw), ltE = Edge(_t, ref _lt, ltRaw);

            if (rtE) { _want = 1; Press(1, Mathf.Max(rt, PressOn), velocity); }
            if (ltE) { _want = -1; Press(-1, Mathf.Max(lt, PressOn), velocity); }
            if (_want > 0 && !_rt.On) _want = _lt.On ? -1 : 0;
            if (_want < 0 && !_lt.On) _want = _rt.On ? 1 : 0;
            if (_roll.Dir == 0 && _want != 0 && !_flipping && _t > _landT + 1e-6)
                StartRoll(_want, false, _want > 0 ? rt : lt, auto: true);

            if (_roll.Dir != 0)
            {
                _roll.Depth = Mathf.Max(_roll.Depth, _roll.Dir > 0 ? rt : lt);
                float rollTime = Mathf.Max(0.05f, K.RollTime);
                // the push swells and fades with the turn; its mean is 1
                float pulse = Mathf.PI / 2f * Mathf.Sin(Mathf.PI * Mathf.Min(1f, (float)_roll.P));
                if (_roll.Dir > 0) thrust = K.Push / rollTime * accelScale * _roll.Depth * pulse * (_roll.Clean ? K.LinkKick : 1f);
                else brake = K.Brake / rollTime * _roll.Depth * pulse;
                _roll.P += dt / rollTime;
                double q = Math.Min(1.0, Math.Max(0.0, _roll.P)), sm = q * q * (3 - 2 * q);
                _spin = _roll.From + (_roll.To - _roll.From) * (q + (sm - q) * 0.35);
                if (!_roll.Opened && (1.0 - _roll.P) * rollTime <= Window().early)
                {
                    _roll.Opened = true;
                    if (full) Cue?.Invoke(ScarabTumbleCue.WindowOpen);
                }
                if (_roll.P >= 1.0)
                {
                    Roll done = _roll;
                    _spin = 0; _landT = _t; _roll = default;
                    if (done.NextDir != 0 && !_flipping) StartRoll(done.NextDir, done.NextClean, done.NextDepth);
                    else if (_want != 0 && !_flipping) StartRoll(_want, false, _want > 0 ? rt : lt, auto: true);
                }
            }
            else
            {
                drag = full ? K.Glide : K.CoastDrag;
            }

            if (!full) return;
            if (_roll.Dir == 0 && Chain > 0 && _t - Math.Max(_landT, _cleanUntil) > K.ChainHold && !_flipping) BreakChain();
            if (_roll.Dir >= 0 && Wind > 0f) Wind = Mathf.Max(0f, Wind - K.WindCap / Mathf.Max(0.05f, K.WindFade) * dt);
        }

        // the half roll: the hull yaws half a turn on a smooth curve while its velocity runs down through zero and
        // comes back along the new nose with a share of its speed
        float StepFlip(float dt)
        {
            double s0 = _flipS;
            _flipS += dt / Mathf.Max(0.05f, K.FlipTime);
            if (_flipS > 1.0 - 1e-6) _flipS = 1.0;
            Reversing = false;
            if (_flipS >= 1.0) { _flipping = false; _landT = _t; }
            return (float)(180.0 * (Smooth(_flipS) - Smooth(s0)));
        }

        Vector3 FlipVelocity(Vector3 noseNow) => _flipping
            ? _flipV0 * (1f - (1f + K.FlipKeep) * (float)Smooth(_flipS))
            : noseNow * (_flipV0.magnitude * K.FlipKeep);

        static double Smooth(double s) => s * s * (3 - 2 * s);

        void StepSpeed(ref Vector3 velocity, float v0, Vector3 nose, float thrust, float brake, float drag, float top, float dt)
        {
            if (_launching)
            {
                float d = Mathf.Min(_launchLeft, _launchRate * dt);
                velocity += nose * d;
                _launchLeft -= d;
                if (_launchLeft <= 0f) _launching = false;
            }
            if (thrust > 0f) velocity += nose * (thrust * dt);
            if (Reversing && Vector3.Dot(velocity, nose) > 0f) Reversing = false;
            float v = velocity.magnitude;
            if (brake > 0f)
            {
                if (!Reversing)
                {
                    float cut = Mathf.Min(v, brake * dt);
                    if (_style == ScarabFlightStyle.TumbleFull) Wind = Mathf.Min(K.WindCap, Wind + cut * K.Store);
                    v -= cut;
                    if (v <= 0.5f) { Reversing = K.Reverse > 0f; v = 0f; }
                    velocity = SetLength(velocity, v);
                }
                else
                {
                    v = Mathf.Min(K.Reverse, v + brake * dt);
                    velocity = nose * -v;
                }
            }
            else if (drag > 0f && v > 0f)
            {
                v = Mathf.Max(0f, v - drag * dt);
                velocity = SetLength(velocity, v);
                if (v <= 0f) Reversing = false;
            }

            v = velocity.magnitude;
            float limit = Reversing ? Mathf.Max(K.Reverse, 1f) : Mathf.Max(top, Mathf.Min(v0, K.HardMax));
            if (_launching && !Reversing) { if (v > K.HardMax) velocity = SetLength(velocity, K.HardMax); }
            else if (v > limit) velocity = SetLength(velocity, limit);
            v = velocity.magnitude;
            if (!_launching && v > top && !Reversing) velocity = SetLength(velocity, Mathf.Max(top, v - K.OverDrag * dt));
        }

        static Vector3 SetLength(Vector3 v, float length)
        {
            float m = v.magnitude;
            return m > 1e-6f && length > 0f ? v * (length / m) : Vector3.zero;
        }

        // ---- the ball (the page's strike) ---------------------------------------------------------

        /// <summary>A ball met during a BACK roll goes over the hull's head and behind it.</summary>
        public static Vector3 OverheadKick(Vector3 nose, Vector3 up, float strikerSpeed, float hitBoost, float ballPower)
            => (nose * -0.8f + up * 0.6f).normalized * (Mathf.Max(120f, strikerSpeed * hitBoost * 0.8f) * ballPower);

        /// <summary>A ball met during a FORWARD roll: the pop is this much harder and aims with the pilot, then the
        /// result leans on to the nose.</summary>
        public static Vector3 PowerShot(Vector3 bounced, Vector3 normal, Vector3 strikerVelocity, Vector3 nose,
                                        float hitBoost, float ballPower)
        {
            float speed = strikerVelocity.magnitude;
            Vector3 aim = speed > 1e-4f ? Vector3.Slerp(normal, strikerVelocity / speed, 0.85f).normalized : normal;
            Vector3 v = bounced + aim * (speed * Mathf.Max(0f, hitBoost - 1f) * ballPower);
            float size = v.magnitude;
            return size > 1e-4f ? Vector3.Slerp(v / size, nose, 0.6f).normalized * size : v;
        }
    }
}
