namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A side-by-side TRIAL of the learned turn field (Garrett, 2026-12-20: "make something i can use to test and de-risk
    /// your suggestions ... compare both the advanced and simplified versions to make sure we don't lose quality in the
    /// pursuit of simplicity"). The defaults are the matrix plus the fixes that passed a
    /// headless A/B against the game as shipped; each one can be switched back (FrogletTools ▸ Fauna ▸ Turn Field Trial, in Play mode); nothing is saved into any asset.
    ///
    /// <list type="bullet">
    /// <item><see cref="Field"/>: which version bends a grown body. <see cref="Version.Matrix"/>, the single-matrix twin
    /// (FaunaTurnFields.bytes v2, fit_matrix.py), is the default since Garrett's comparison (2026-12-20: "the single
    /// matrix seems just as good"); <see cref="Version.Network"/> is the trained network it replaced, kept for
    /// comparison; <see cref="Version.Split"/> puts every other creature on the network, so both swim in one shot.</item>
    /// <item><see cref="BlendSamples"/>: the field's weights are drawn between the last two 30 Hz samples by where the
    /// frame sits between them, instead of held for several frames and then stepped. Costs one sample (33 ms) of lag.</item>
    /// <item><see cref="KeepRowsThroughFades"/>: the twelve rows are written on every skin write while the body bends,
    /// so a spindle fade that clears the renderer's block cannot leave a bent body drawn straight (or snap).</item>
    /// <item><see cref="CapBend"/>: no vertex moves further than <see cref="CapShare"/> body lengths, the margin the
    /// mesh bounds were grown by, so a hard turn cannot push a body out of its own culling bounds.</item>
    /// <item><see cref="SampleAfterMove"/>: the history is sampled in LateUpdate, after LightFauna moved the body this
    /// frame, instead of before it (one frame stale on the simulation's authority).</item>
    /// <item><see cref="SmoothHitches"/>: after a long frame the owed samples are placed along the frame's motion instead
    /// of all at the end pose (which zeroes the rotation lags and pops the bend).</item>
    /// </list>
    ///
    /// <para><see cref="Measure"/> has each body also work out the other version and report how far apart the two would
    /// draw it (<see cref="GapNow"/>, <see cref="GapWorst"/>, in body lengths, at its riders' seats). Pure C#: no Unity
    /// type, so the shapeshifter harness can compile it.</para>
    /// </summary>
    public static class FaunaTurnTrial
    {
        public enum Version { Matrix = 0, Network = 1, Split = 2 }

        // Defaults (2026-12-24 headless A/B against the game as shipped, 9 unseen bodies; Tools/Build/fauna_kit/turn_field/TRIAL.md):
        // the fade fix, the cap, sampling after the move and hitch smoothing passed and are on; blending failed (it
        // delays the bend a sample and costs ~15% follow-through for 0.13% of body length of judder) and is off.
        public static Version Field = Version.Matrix;
        public static bool BlendSamples;
        public static bool KeepRowsThroughFades = true;
        public static bool CapBend = true;
        public static bool SampleAfterMove = true;
        public static bool SmoothHitches = true;
        public static bool Measure;

        /// <summary>Every switch to its default (above).</summary>
        public static void ResetToDefaults()
        {
            Field = Version.Matrix; BlendSamples = false; KeepRowsThroughFades = CapBend = SampleAfterMove = SmoothHitches = true;
            Measure = false;
        }

        /// <summary>The game as it shipped before the trial (2026-12-19): the network, no fixes. For comparison.</summary>
        public static void OldGame()
        {
            Field = Version.Network; BlendSamples = KeepRowsThroughFades = CapBend = SampleAfterMove = SmoothHitches = false;
        }

        /// <summary>The cap: unity_port.py grows each grown mesh's bounds by this share of its length (basis.py REACH_SHARE).</summary>
        public const float CapShare = 0.4f;

        /// <summary>True when every switch is at its default.</summary>
        public static bool AtDefaults => Field == Version.Matrix && !BlendSamples && KeepRowsThroughFades && CapBend
                                         && SampleAfterMove && SmoothHitches && !Measure;

        // ── what the bodies report (written on the main thread by GrownLimbDriver) ──
        /// <summary>Bodies bending with the network / the matrix at the last count.</summary>
        public static int OnNetwork, OnMatrix;
        /// <summary>With <see cref="Measure"/>: the mean gap between the two versions over bodies that are turning, now
        /// (body lengths), and the largest single gap since <see cref="ResetStats"/>.</summary>
        public static float GapNow, GapWorst;
        /// <summary>With <see cref="CapBend"/>: how many samples the cap shortened since <see cref="ResetStats"/>.</summary>
        public static int Capped;

        static float s_gapSum; static int s_gapCount, s_frameStamp = -1, s_netCount, s_matCount;

        public static void ResetStats() { GapNow = GapWorst = 0f; Capped = 0; s_gapSum = 0f; s_gapCount = 0; }

        /// <summary>A body's report for frame <paramref name="frame"/>: which version it used and, when measured, its gap.</summary>
        public static void Report(int frame, bool matrix, float gap)
        {
            if (frame != s_frameStamp)
            {
                OnNetwork = s_netCount; OnMatrix = s_matCount;
                GapNow = s_gapCount > 0 ? s_gapSum / s_gapCount : 0f;
                s_netCount = s_matCount = 0; s_gapSum = 0f; s_gapCount = 0;
                s_frameStamp = frame;
            }
            if (matrix) s_matCount++; else s_netCount++;
            if (gap >= 0f)
            {
                s_gapSum += gap; s_gapCount++;
                if (gap > GapWorst) GapWorst = gap;
            }
        }

        /// <summary>Whether the body with this id bends with the matrix twin under the current <see cref="Field"/>.</summary>
        public static bool UsesMatrix(int id) => Field == Version.Matrix || (Field == Version.Split && (id & 1) == 0);
    }
}
