using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Machine-local settings for the shared bug ledger (<see cref="BugLedger"/>).
    ///
    /// Lives under <c>UserSettings/</c> (gitignored) per the Docs/TOOLING.md authoring contract —
    /// these tune how THIS machine captures and validates; the issues themselves are the shared,
    /// committed data under <c>BugLedger/</c> at the project root. Per-issue policy that must be
    /// deterministic for the whole team (e.g. how many clean sessions close an issue) is stamped
    /// INTO the issue file at creation, so a later local change never rewrites history.
    ///
    /// There is no settings UI any more (the Bug Ledger window was removed 2026-10-15 — "no complex
    /// UI toolboxes"); the defaults below are the policy. Edit the asset only to tune a machine.
    /// </summary>
    [FilePath("UserSettings/BugLedgerSettings.asset", FilePathAttribute.Location.ProjectFolder)]
    public sealed class BugLedgerSettings : ScriptableSingleton<BugLedgerSettings>
    {
        [SerializeField, Tooltip("File an issue automatically for every distinct error/exception/assert " +
                                 "signature. Also gates auto-validation — a clean session only counts as " +
                                 "evidence while something was listening for the error.")]
        bool autoCaptureEnabled = true;

        [SerializeField, Range(1, 10), Tooltip("Clean sessions a newly-filed issue will require before a " +
                                               "'fixed' mark auto-resolves it. Stamped into each issue at " +
                                               "creation so the team sees one deterministic policy per issue.")]
        int defaultCleanSessionsRequired = 2;

        [SerializeField, Range(0, 300), Tooltip("A play run shorter than this (seconds) is not evidence — " +
                                                "an accidental play press must not credit a clean session.")]
        int minValidationPlaySeconds = 15;

        [SerializeField, Range(0, 120), Tooltip("An editor session shorter than this (minutes) does not " +
                                                "credit edit-mode-scoped issues at quit.")]
        int minEditorSessionMinutes = 10;

        [SerializeField, Range(10, 1000), Tooltip("Hard cap on auto-filed issues. A runaway error generator " +
                                                  "must not mint files; past the cap new signatures are " +
                                                  "dropped with one console warning. Counts open issues " +
                                                  "seen in the last 30 days.")]
        int maxAutoIssues = 150;

        [SerializeField, Range(0, 240), Tooltip("Minutes between background checks for fixes Claude published " +
                                                "(one git fetch of this machine's bugledger branch). The check " +
                                                "runs when the editor opens, then after a script reload once " +
                                                "this long has passed or as soon as a pull has moved HEAD; " +
                                                "0 checks after every reload.")]
        int fixSyncMinutes = 15;

        [SerializeField, HideInInspector] string sentFingerprints = "";

        // Note: closing an issue ALWAYS stamps it into BugLedger/local/resolved/ — the archive
        // doubles as the tombstone that keeps a published-then-resolved issue from re-importing
        // off a teammate's shared copy, so it is deliberately not a setting.

        public bool AutoCaptureEnabled { get => autoCaptureEnabled; set => autoCaptureEnabled = value; }
        public int DefaultCleanSessionsRequired { get => defaultCleanSessionsRequired; set => defaultCleanSessionsRequired = Mathf.Clamp(value, 1, 10); }
        public int MinValidationPlaySeconds { get => minValidationPlaySeconds; set => minValidationPlaySeconds = Mathf.Clamp(value, 0, 300); }
        public int MinEditorSessionMinutes { get => minEditorSessionMinutes; set => minEditorSessionMinutes = Mathf.Clamp(value, 0, 120); }
        public int MaxAutoIssues { get => maxAutoIssues; set => maxAutoIssues = Mathf.Clamp(value, 10, 1000); }
        public int FixSyncMinutes { get => fixSyncMinutes; set => fixSyncMinutes = Mathf.Clamp(value, 0, 240); }
        /// <summary>"id:regressions" of every open error this machine already sent or chose not to
        /// send, newline-separated — so the after-play question is asked once per new error,
        /// never again for the same one (<see cref="BugHuntAutoSend"/>).</summary>
        public string SentFingerprints { get => sentFingerprints; set => sentFingerprints = value ?? ""; }

        public void SaveNow() => Save(true);
    }
}
