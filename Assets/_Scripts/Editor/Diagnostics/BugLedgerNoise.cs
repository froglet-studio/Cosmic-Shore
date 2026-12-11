using System;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Console errors the Bug Ledger never files, because no change to the game can fix them: they
    /// describe this computer, the editor's own state, or a tool a session was driving.
    /// <see cref="BugLedger"/> asks <see cref="IsNoise"/> before it queues a captured error.
    ///
    /// Measured on 2026-11-30: 100 of the 215 open issues seen that month were of these kinds (62 from
    /// one machine's video codec on one day), and they hid the game errors among them.
    ///
    /// A rule belongs here only when the message can never be a game bug. Anything a code or asset
    /// change could fix stays out, however loud it is. Each rule names the issue that prompted it.
    /// Tests: <c>BugLedgerNoiseTests</c>.
    /// </summary>
    public static class BugLedgerNoise
    {
        // Matched anywhere in the message.
        static readonly string[] MessageMarkers =
        {
            // This computer cannot decode the preview videos (E-011f8d520d and 61 more, one day).
            "WindowsVideoMedia error ",
            "Error while reading movie: ",
            // Unity describing the editor's state, a consequence of something already reported.
            "All compiler errors have to be fixed before you can enter playmode",   // E-a771e8a767
            "Error building Player because scripts are compiling",                  // E-249c17f05d
            // The Android device tool is not set up on this computer (E-33f6725d3d, 61 sightings).
            "Unity Remote requirements check failed",
            // The external script editor points at a Rider install with no Unity plugin (E-15034bdc73).
            @"plugins\rider-unity\EditorPlugin",
            "plugins/rider-unity/EditorPlugin",
        };

        // Matched anywhere in the stack.
        static readonly string[] StackMarkers =
        {
            // The unity CLI's bridge: a command a session sent, or code it ran through eval. The
            // bridge hands the error back to that session (E-ba3a604f7b, E-8909c619e5, E-fa89fca07b).
            "Unity.Pipeline.",
            "PipelineEvaluation.PipelineEval_",
        };

        /// <summary>True when the ledger should drop this error instead of filing it.</summary>
        public static bool IsNoise(string message, string stack)
        {
            if (!string.IsNullOrEmpty(message))
                foreach (var marker in MessageMarkers)
                    if (message.Contains(marker, StringComparison.Ordinal)) return true;

            if (!string.IsNullOrEmpty(stack))
                foreach (var marker in StackMarkers)
                    if (stack.Contains(marker, StringComparison.Ordinal)) return true;

            return false;
        }
    }
}
