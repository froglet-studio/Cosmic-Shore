using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A creature's MOOD: how it is swimming right now, so that no two of a species move alike and none moves the same
    /// way for long (Garrett, 2026-12-13: "variance in their behaviors"). A value type with no references: it costs a
    /// few floats per creature and allocates nothing. <c>Tools/Build/fauna_kit/motion/gait.py</c> runs the same machine.
    ///
    /// <para><b>Four moods</b>, each a stretch of seconds (a semi-Markov chain: a mood lasts its own time, then the
    /// next is drawn): <see cref="Kind.Cruise"/> the creature's own swim; <see cref="Kind.Glide"/> strokes slow and
    /// small, it coasts; <see cref="Kind.Dart"/> strokes fast and full, a short spurt; <see cref="Kind.Hover"/> it
    /// nearly stops and idles. Each mood sets three levels: the SPEED (x its own), the BEAT (x its stroke rate) and the
    /// SWEEP (x its stroke's size). The levels ease on springs, so a change of mood is a change of pace, never a jump.</para>
    ///
    /// <para><b>The ecology's numbers stand</b>: the speeds are divided by the chain's own long-run mean speed, so
    /// over a minute a creature covers what it always covered. A mood is how it spends that speed.</para>
    ///
    /// <para><b>One creature's temperament</b> comes from its seed (<see cref="FaunaGait.Hash01"/>): a beat a little
    /// quicker or slower than its kind's, a stroke a little larger or smaller, moods that last longer or shorter, and
    /// more or fewer spurts. The same seed is the same creature on every peer and in the lab.</para>
    /// </summary>
    public struct FaunaMood
    {
        public enum Kind { Cruise = 0, Glide = 1, Dart = 2, Hover = 3 }

        // per mood: how often it is drawn, how long it lasts (s, min and max), and its speed, beat and sweep
        static readonly float[] Weight = { 0.55f, 0.20f, 0.15f, 0.10f };
        static readonly float[] MinSeconds = { 6f, 3f, 0.8f, 2f };
        static readonly float[] MaxSeconds = { 14f, 6f, 1.6f, 4f };
        static readonly float[] SpeedOf = { 1.00f, 0.70f, 1.80f, 0.45f };
        static readonly float[] BeatOf = { 1.00f, 0.55f, 1.70f, 0.75f };
        static readonly float[] SweepOf = { 1.00f, 0.45f, 1.25f, 0.65f };

        uint _seed, _draws;
        Kind _kind;
        float _left, _dwellScale, _dartBias, _beatTrait, _sweepTrait, _meanSpeed;
        float _speed, _speedV, _beat, _beatV, _sweep, _sweepV;
        bool _started;

        /// <summary>The mood now.</summary>
        public Kind Now => _kind;

        /// <summary>Its speed now, x its own cruise (eased).</summary>
        public float Speed => _started ? _speed : 1f;

        /// <summary>Its stroke rate now, x its kind's (eased; its own temperament included).</summary>
        public float Beat => _started ? _beat : 1f;

        /// <summary>Its stroke size now, x its kind's (eased; its own temperament included).</summary>
        public float Sweep => _started ? _sweep : 1f;

        /// <summary>This creature's own stroke rate at cruise, x its kind's: its temperament alone.</summary>
        public float BeatTrait => _started ? _beatTrait : 1f;

        /// <summary>This creature's own stroke size at cruise, x its kind's.</summary>
        public float SweepTrait => _started ? _sweepTrait : 1f;

        /// <summary>Begin with <paramref name="seed"/>'s temperament, in a cruise of its own length (so a school born
        /// together breaks up at once).</summary>
        public void Start(uint seed)
        {
            _seed = seed == 0 ? 1u : seed;
            _draws = 0;
            _dwellScale = FaunaGait.HashRange(_seed, 1001, 0.75f, 1.25f);
            _dartBias = FaunaGait.HashRange(_seed, 1002, 0.6f, 1.5f);
            _beatTrait = FaunaGait.HashRange(_seed, 1003, 0.92f, 1.08f);
            _sweepTrait = FaunaGait.HashRange(_seed, 1004, 0.90f, 1.10f);
            _meanSpeed = LongRunSpeed(_dartBias);
            _kind = Kind.Cruise;
            _left = FaunaGait.HashRange(_seed, 1005, 0.1f, 1f) * MaxSeconds[0] * _dwellScale;
            _speed = SpeedOf[0] / _meanSpeed;
            _beat = _beatTrait;
            _sweep = _sweepTrait;
            _speedV = _beatV = _sweepV = 0f;
            _started = true;
        }

        /// <summary>Advance by <paramref name="dt"/> seconds. <paramref name="calm"/> holds it in a cruise (feeding,
        /// fleeing: a creature with a purpose does not dawdle or spurt).</summary>
        public void Tick(float dt, bool calm)
        {
            if (!_started) Start(1u);
            if (dt <= 0f) return;
            _left -= dt;
            if (calm && _kind != Kind.Cruise) { _kind = Kind.Cruise; _left = MinSeconds[0] * _dwellScale; }
            else if (_left <= 0f) Draw();

            int k = (int)_kind;
            // a spurt is quick to come and quick to go; a glide and a hover come on slowly
            float hz = _kind == Kind.Dart ? 1.6f : 0.6f;
            FaunaGait.Spring(ref _speed, ref _speedV, SpeedOf[k] / _meanSpeed, hz, 1f, dt);
            FaunaGait.Spring(ref _beat, ref _beatV, BeatOf[k] * _beatTrait, hz, 1f, dt);
            FaunaGait.Spring(ref _sweep, ref _sweepV, SweepOf[k] * _sweepTrait, hz * 0.8f, 1f, dt);
        }

        void Draw()
        {
            float total = 0f;
            for (int i = 0; i < Weight.Length; i++) total += WeightOf(i, _dartBias);
            float pick = FaunaGait.Hash01(_seed, 2000u + _draws) * total;
            int next = 0;
            for (int i = 0; i < Weight.Length; i++)
            {
                pick -= WeightOf(i, _dartBias);
                if (pick <= 0f) { next = i; break; }
            }
            _kind = (Kind)next;
            _left = FaunaGait.HashRange(_seed, 3000u + _draws, MinSeconds[next], MaxSeconds[next]) * _dwellScale;
            _draws++;
        }

        static float WeightOf(int i, float dartBias) => i == (int)Kind.Dart ? Weight[i] * dartBias : Weight[i];

        /// <summary>The chain's long-run mean speed: each mood's speed weighted by how often it is drawn and how long
        /// it lasts on average (a semi-Markov chain's time share). Dividing by it keeps the creature's own speed.</summary>
        public static float LongRunSpeed(float dartBias)
        {
            float time = 0f, distance = 0f;
            for (int i = 0; i < Weight.Length; i++)
            {
                float share = WeightOf(i, dartBias) * 0.5f * (MinSeconds[i] + MaxSeconds[i]);
                time += share;
                distance += share * SpeedOf[i];
            }
            return time > 0f ? distance / time : 1f;
        }
    }
}
