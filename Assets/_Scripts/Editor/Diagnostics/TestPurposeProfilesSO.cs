using System;
using System.Collections.Generic;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>What a play test is for: the tester's answer to the Play-time question (<see cref="TestPurposePicker"/>).</summary>
    public enum TestPurpose
    {
        Multiplayer = 0,
        Performance = 1,
        GameModes = 2,
        Vessels = 3,
        AIs = 4,
        JustPlaying = 5,
    }

    /// <summary>How a purpose changes the verbose log channels for its run.</summary>
    public enum TestChannelMode
    {
        /// <summary>Adds the purpose's channels to the ones the Logging window has on.</summary>
        Add = 0,
        /// <summary>Exactly the purpose's channels, every other one off (a performance run: logging costs frames).</summary>
        Only = 1,
        /// <summary>Leaves the channels as the Logging window has them.</summary>
        Keep = 2,
    }

    /// <summary>What one choice switches on for the run. Every field is the tester-facing switch, nothing more.</summary>
    [Serializable]
    public struct TestPurposeProfile
    {
        [Tooltip("The choice this row describes.")]
        public TestPurpose Purpose;
        [Tooltip("The button label in the picker.")]
        public string Label;
        [Tooltip("One line under the label.")]
        public string Hint;
        [Tooltip("The word written into every record of the run (the testPurpose mark, perf captures, fun cards).")]
        public string Tag;
        [Tooltip("Verbose log channels this run needs (FrogletTools > Toolbox > Logging).")]
        public CSLogChannel Channels;
        [Tooltip("Add to the Logging window's channels, use exactly these, or leave the channels alone.")]
        public TestChannelMode ChannelMode;
        [Tooltip("Open the multiplayer overlay (Ctrl+Shift+M) at Play.")]
        public bool OpenMultiplayerOverlay;
        [Tooltip("Open the AI Diagnose panel (F2) when a gameplay scene has one.")]
        public bool OpenAIDiagnose;
        [Tooltip("Tick Release mode in the picker for this choice (a Debug editor recompiles before Play).")]
        public bool WantsRelease;
    }

    /// <summary>
    /// The choices of the Play-time picker as an editable asset (Create > Froglet > Test Purpose Profiles). Without
    /// one the built-in <see cref="Defaults"/> apply, so nothing needs creating for the picker to work.
    /// </summary>
    [CreateAssetMenu(menuName = "Froglet/Test Purpose Profiles", fileName = "TestPurposeProfiles")]
    public sealed class TestPurposeProfilesSO : ScriptableObject
    {
        [Tooltip("One row per choice. A choice missing here falls back to its built-in row.")]
        [SerializeField] List<TestPurposeProfile> profiles = new(Defaults);

        /// <summary>The row for <paramref name="purpose"/>: this asset's, else the built-in one.</summary>
        public TestPurposeProfile Find(TestPurpose purpose) => FindIn(profiles, purpose);

        public static TestPurposeProfile FindIn(IReadOnlyList<TestPurposeProfile> rows, TestPurpose purpose)
        {
            if (rows != null)
                for (int i = 0; i < rows.Count; i++)
                    if (rows[i].Purpose == purpose) return rows[i];
            for (int i = 0; i < Defaults.Length; i++)
                if (Defaults[i].Purpose == purpose) return Defaults[i];
            return Defaults[^1];
        }

        /// <summary>The built-in choices (the design Yash confirmed on 2026-12-04).</summary>
        public static readonly TestPurposeProfile[] Defaults =
        {
            new()
            {
                Purpose = TestPurpose.Multiplayer, Label = "Multiplayer", Hint = "party, lobby, joins", Tag = "multiplayer",
                Channels = CSLogChannel.Party | CSLogChannel.NetworkFlow | CSLogChannel.ArcadeMatch | CSLogChannel.Boot,
                ChannelMode = TestChannelMode.Add, OpenMultiplayerOverlay = true,
            },
            new()
            {
                Purpose = TestPurpose.Performance, Label = "Performance", Hint = "frame rate, memory", Tag = "performance",
                Channels = CSLogChannel.None, ChannelMode = TestChannelMode.Only, WantsRelease = true,
            },
            new()
            {
                Purpose = TestPurpose.GameModes, Label = "Game modes", Hint = "rules, ready, scoring", Tag = "gamemodes",
                Channels = CSLogChannel.ArcadeMatch | CSLogChannel.ArcadeLaunch | CSLogChannel.MenuUI,
                ChannelMode = TestChannelMode.Add,
            },
            new()
            {
                Purpose = TestPurpose.Vessels, Label = "Vessels", Hint = "abilities, controls", Tag = "vessels",
                Channels = CSLogChannel.VesselTelemetry | CSLogChannel.Input | CSLogChannel.SparrowStrafingRoll |
                           CSLogChannel.MouseFlight | CSLogChannel.PrismShieldShatter | CSLogChannel.SerpentScope |
                           CSLogChannel.ScarabDash | CSLogChannel.ButterflyFold,
                ChannelMode = TestChannelMode.Add,
            },
            new()
            {
                Purpose = TestPurpose.AIs, Label = "AIs", Hint = "how the AI flies", Tag = "ai",
                Channels = CSLogChannel.AITraining | CSLogChannel.VesselTelemetry,
                ChannelMode = TestChannelMode.Add, OpenAIDiagnose = true,
            },
            new()
            {
                Purpose = TestPurpose.JustPlaying, Label = "Just playing", Hint = "change nothing", Tag = "play",
                Channels = CSLogChannel.None, ChannelMode = TestChannelMode.Keep,
            },
        };
    }

    /// <summary>When the picker asks, and what a choice does to the channels. Pure, so the tests drive it.</summary>
    public static class TestPurposeRules
    {
        public enum Decision
        {
            /// <summary>Show the picker.</summary>
            Ask = 0,
            /// <summary>Apply the last choice without asking.</summary>
            UseLast = 1,
            /// <summary>Change nothing: an automated run (batch mode, a launcher's AI test) owns this Play.</summary>
            LeaveAlone = 2,
        }

        /// <summary>
        /// The order matters: an automated run is never touched; a press already answered (SceneBootstrapper restarting
        /// Play from Bootstrap, or the Play after a Release recompile) is not asked twice; an MPPM virtual player follows
        /// the main editor; an unfocused editor (a script or the unity CLI pressed Play) and "Ask every Play" off reuse
        /// the last choice.
        /// </summary>
        public static Decision Decide(bool batchMode, bool automatedRun, bool answeredThisPress, bool virtualPlayer,
            bool editorFocused, bool askEveryPlay)
        {
            if (batchMode || automatedRun) return Decision.LeaveAlone;
            if (answeredThisPress || virtualPlayer || !editorFocused || !askEveryPlay) return Decision.UseLast;
            return Decision.Ask;
        }

        /// <summary>The channels the run uses, from the ones the Logging window had on.</summary>
        public static CSLogChannel ChannelsFor(TestPurposeProfile profile, CSLogChannel logWindowChannels) =>
            profile.ChannelMode switch
            {
                TestChannelMode.Only => profile.Channels,
                TestChannelMode.Keep => logWindowChannels,
                _ => logWindowChannels | profile.Channels,
            };

        /// <summary>Whether Play must wait for a recompile first: Release asked for while the editor compiles Debug.</summary>
        public static bool NeedsRecompile(bool releaseTicked, bool editorInDebug) => releaseTicked && editorInDebug;
    }
}
