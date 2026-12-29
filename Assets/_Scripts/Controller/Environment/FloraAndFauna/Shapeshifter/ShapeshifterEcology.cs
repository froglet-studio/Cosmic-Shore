using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The SHAPESHIFTER ECOLOGY's controller (Garrett, 2026-12-17: "the ecology test was great. now get everything into
    /// the game"): a cell with flora sets a DEMAND, the grazing that holds its flora at a target share of what it can
    /// hold, and its shapeshifters meet it with four levers. When they eat faster than the demand: no body grows
    /// (the grow gate), bodies split later, and a swarm holding a colony's recipe converges, schools as its mimic and
    /// becomes it (one mouth eats less than many). When they eat too slowly: bodies split sooner (more mouths), and a
    /// colony a swarm made breaks apart into free shapeshifters again.
    ///
    /// <para>Line for line the lab's <c>eco.js</c> <c>control()</c>, <c>splitSize()</c> and grow gate
    /// (/mnt/project-files/shapeshifter-eco/; its settings were learned by search over held-out scenes, memory
    /// shapeshifter-eco.md), in the lab's steps. <see cref="Step"/> is one lab step; <see cref="Tick"/> runs the lab steps
    /// a game frame owes at <see cref="Settings.StepsPerSecond"/> and estimates the flora's regrowth from the game's own
    /// numbers, which the lab's model knew exactly.</para>
    ///
    /// <para>Pure C# (no Unity type): the shapeshifter harness holds it to a trace of eco.js (bar B23).</para>
    /// </summary>
    public sealed class ShapeshifterEcology
    {
        public sealed class Settings
        {
            /// <summary>
            /// The transitions model's controller search of 2026-12-24 under the game's rules as built (2 CMA seeds,
            /// held-out flora error 0.161 / 0.162 against 0.173 for these defaults; more merges and Kaiju). Offered to
            /// the game's default since Garrett's yes (2026-12-24); these class defaults stay the lab page's tuning (the A/B control, bar B23).
            /// </summary>
            public static Settings Tuned20261224(float target, float stepsPerSecond) => new()
            {
                Target = target, StepsPerSecond = stepsPerSecond,
                Ema = 0.0185f, TauD = 610f, HoldBreak = 17f, HoldMerge = 390f, Band = 0.22f, SplitMid = 6,
            };

            /// <summary>The flora stock the cell holds, a share of its capacity.</summary>
            public float Target = 0.5f;
            /// <summary>Lab steps over which a stock away from the target is brought back.</summary>
            public float TauD = 1248.9543f;
            /// <summary>The share a lab step moves the measured consumption and demand toward this step's.</summary>
            public float Ema = 0.0022803578f;
            /// <summary>Consumption over demand may leave 1 by this much before a lever moves.</summary>
            public float Band = 0.20333659f;
            /// <summary>Lab steps the swarm must eat too fast / too slowly before a merge / a break.</summary>
            public float HoldMerge = 83f, HoldBreak = 30f;
            /// <summary>The prism count a body splits at: too slow, a little slow, a little fast (too fast: never).</summary>
            public int SplitLow = 4, SplitMid = 5, SplitHigh = 20;
            /// <summary>The grow gate closes at 1 + Band x this.</summary>
            public float GateAt = 0.0040048f;
            /// <summary>A colony must be this many lab steps old before it may break.</summary>
            public float MinGiant = 100f;
            /// <summary>The most swarms converging at once, and the most colonies a cell holds.</summary>
            public int MaxForming = 2, MaxColonies = 5;
            /// <summary>Lab steps a game second (the lab page ran ~20 a second at 60 frames).</summary>
            public float StepsPerSecond = 20f;
        }

        public readonly Settings P;
        /// <summary>Consumption and demand (volume a lab step, smoothed), and their ratio.</summary>
        public float C, D, Rho = 1f;
        /// <summary>Lab steps it has eaten too fast / too slowly in a row.</summary>
        public float Hi, Lo;
        bool _init;

        // the game's side: what was eaten since the last tick, and the stock then
        float _eaten, _lastB = -1f, _regrowth;
        bool _regInit;

        public ShapeshifterEcology(Settings settings) { P = settings ?? new Settings(); }

        /// <summary>One lab step. <paramref name="intake"/> = volume eaten this step, <paramref name="regrowth"/> = what
        /// the flora regrow this step at its stock, <paramref name="b"/> / <paramref name="k"/> = flora stock and capacity,
        /// <paramref name="floor"/> = the least demand (the lab: a tenth of the flora's most yield).</summary>
        public void Step(float intake, float regrowth, float b, float k, float floor) => Advance(1f, intake, regrowth, b, k, floor);

        void Advance(float steps, float intake, float regrowth, float b, float k, float floor)
        {
            float bt = P.Target * k;
            float d = Math.Max(floor, regrowth + (b - bt) / P.TauD);
            if (!_init) { _init = true; C = intake; D = d; }
            float a = steps == 1f ? P.Ema : 1f - MathF.Pow(1f - P.Ema, steps);
            C += (intake - C) * a;
            D += (d - D) * a;
            Rho = C / Math.Max(1e-4f, D);
            Hi = Rho > 1f + P.Band ? Hi + steps : 0f;
            Lo = Rho < 1f - P.Band ? Lo + steps : 0f;
        }

        /// <summary>The prism count at which a body splits now (99: none splits).</summary>
        public int SplitSize => Rho < 1f - P.Band ? P.SplitLow : Rho < 1f ? P.SplitMid : Rho < 1f + P.Band ? P.SplitHigh : 99;

        /// <summary>No body grows while the swarm eats faster than the demand.</summary>
        public bool GrowBlocked => Rho > 1f + P.Band * P.GateAt;

        /// <summary>A swarm should converge into a colony (the caller then calls <see cref="MergeTried"/>).</summary>
        public bool WantsMerge => Hi > P.HoldMerge;

        /// <summary>A colony should break apart (the caller then calls <see cref="BreakDone"/> when one did).</summary>
        public bool WantsBreak => Lo > P.HoldBreak;

        /// <summary>After <see cref="WantsMerge"/>: a swarm started converging (the count starts again), or none could
        /// (it asks again in half the time).</summary>
        public void MergeTried(bool started) => Hi = started ? 0f : P.HoldMerge * 0.5f;

        public void BreakDone() => Lo = 0f;

        /// <summary>Lab steps as game seconds.</summary>
        public float Seconds(float labSteps) => labSteps / Math.Max(1e-3f, P.StepsPerSecond);

        // ---------------------------------------------------------------- the game's side

        /// <summary>Volume its shapeshifters ate (called from every meal).</summary>
        public void Eat(float volume) { if (volume > 0f) _eaten += volume; }

        /// <summary>
        /// One game frame of <paramref name="dt"/> seconds: the lab steps it owes, from the volume eaten since the last
        /// tick, the cell's environment stock <paramref name="b"/> and capacity <paramref name="k"/>. The flora's regrowth
        /// is what the stock gained plus what was eaten, smoothed as the demand is.
        /// </summary>
        public void Tick(float dt, float b, float k)
        {
            if (dt <= 0f || k <= 0f) return;
            float steps = dt * P.StepsPerSecond;
            float intake = _eaten / steps;
            _eaten = 0f;
            float gained = _lastB < 0f ? 0f : (b - _lastB) / steps;
            _lastB = b;
            float reg = gained + intake;
            float a = 1f - MathF.Pow(1f - P.Ema, steps);
            if (!_regInit) { _regInit = true; _regrowth = Math.Max(0f, reg); }
            else _regrowth += (reg - _regrowth) * a;
            // the lab's floor is a tenth of the flora's most yield; the game knows its regrowth only as measured
            float floor = Math.Max(1e-6f * k, 0.1f * Math.Max(0f, _regrowth));
            Advance(steps, intake, Math.Max(0f, _regrowth), b, k, floor);
        }
    }
}
