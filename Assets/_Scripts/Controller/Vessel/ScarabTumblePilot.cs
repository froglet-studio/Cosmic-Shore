using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How an autopilot works the Scarab's two triggers under the Tumble (<see cref="ScarabTumble"/>): it taps RT in the
    /// landing window, as well as this pilot can time it, and holds LT through a corner it would overshoot. Input only:
    /// its whole output is two trigger depths, and it never touches the hull. Ported from the studio page's
    /// <c>aiInput</c> (scarab-sim.js); the sticks and the juke stay with <see cref="AIPilot"/> and the mode.
    ///
    /// The page counted a missed ring to make a circling pilot slow down. The game's autopilot has no one ring to
    /// count, so the same rule reads the turn instead: a target that swings behind the hull three times in
    /// <see cref="CircleSeconds"/> is a circle, and the pilot slows down and threads it in every flight style.
    /// </summary>
    public sealed class ScarabTumblePilot
    {
        const float BrakeAngle = 60f, BrakeSpeed = 110f, ReleaseAngle = 26f, ReleaseSpeed = 70f;
        const float BehindAngle = 100f, AheadAngle = 60f, CircleSeconds = 8f, CircleSpeed = 120f;

        uint _rng = 1;
        bool _corner, _behind;
        int _rollSeen = -1, _misses;
        double _t, _pressAt, _lastMissAt = -99;

        /// <summary>Holding LT through a corner (what the drift reads).</summary>
        public bool Braking => _corner;

        public void Reset(uint seed)
        {
            _rng = seed == 0 ? 1u : seed;
            _corner = _behind = false;
            _rollSeen = -1; _misses = 0;
            _t = 0; _pressAt = 0; _lastMissAt = -99;
        }

        /// <summary>How badly a pilot times a landing (seconds, one spread), from its nose follow rate, which is the
        /// AI level's own number in the Scarab's modes: the page's Easy 3.5/s and .13 s, Medium 5 and .08, Hard 8 and .03.
        /// A pilot with no rate set flies as Medium.</summary>
        public static float LandingSpread(float noseFollowPerSecond)
        {
            if (noseFollowPerSecond <= 0f) return 0.08f;
            return noseFollowPerSecond < 5f
                ? Mathf.Lerp(0.13f, 0.08f, Mathf.InverseLerp(3.5f, 5f, noseFollowPerSecond))
                : Mathf.Lerp(0.08f, 0.03f, Mathf.InverseLerp(5f, 8f, noseFollowPerSecond));
        }

        /// <param name="angleToTarget">Degrees between the nose and what the pilot is flying for.</param>
        public void Decide(ScarabTumble tumble, float angleToTarget, float speed, float landingSpread, float dt,
                           out float rt, out float lt)
        {
            _t += dt;
            rt = lt = 0f;

            if (!_behind && angleToTarget > BehindAngle) { _behind = true; _misses++; _lastMissAt = _t; }
            else if (_behind && angleToTarget < AheadAngle) _behind = false;
            if (_t - _lastMissAt > CircleSeconds) _misses = 0;

            if (!_corner && angleToTarget > BrakeAngle && speed > BrakeSpeed) _corner = true;
            if (_corner && (angleToTarget < ReleaseAngle || speed < ReleaseSpeed)) _corner = false;

            if (_misses > 2) { rt = speed < CircleSpeed ? 1f : 0f; _corner = false; _pressAt = 0; return; }
            if (_corner) { lt = 1f; _pressAt = 0; return; }
            if (tumble.Style != ScarabFlightStyle.TumbleFull || tumble.K.Links <= 0 || _misses > 1) { rt = 1f; return; }

            // tap in the landing window
            if (tumble.RollDirection <= 0) { rt = tumble.RightHeld && tumble.RollDirection == 0 ? 0f : 1f; return; }
            if (_rollSeen != tumble.RollCount)
            {
                _rollSeen = tumble.RollCount;
                var win = tumble.Window();
                _pressAt = _t + tumble.RollSecondsLeft + (win.late - win.early) * 0.5f + Gauss() * landingSpread;
            }
            rt = tumble.RollProgress < 0.3f || _t >= _pressAt ? 1f : 0f;
        }

        float Next01()
        {
            _rng ^= _rng << 13; _rng ^= _rng >> 17; _rng ^= _rng << 5;
            return _rng / 4294967296f;
        }

        float Gauss() => (Next01() + Next01() + Next01() + Next01() - 2f) * 1.73f;   // four rolls: a spread of 1
    }
}
