namespace CosmicShore.Core
{
    /// <summary>
    /// The ways a player can sign in (Docs/MENU_REDESIGN_B.md §54). Guest is UGS anonymous sign-in, which
    /// works today; the others are filled in by the login branch through <see cref="IPlatformSignIn"/>.
    /// </summary>
    public enum SignInProvider
    {
        None = 0,
        Guest = 1,
        Steam = 2,
        Google = 3,
        Apple = 4,
        /// <summary>
        /// UGS username and password: TEMPORARY cross-play sign-in until the platform providers are on (Shombith,
        /// 2026-11-29). Switched by <c>PasswordSignInConfigSO</c>; <see cref="PasswordPlatformSignIn"/> runs it.
        /// </summary>
        UsernamePassword = 5,
    }

    public enum SignInStatus
    {
        Succeeded = 0,
        /// <summary>The player closed the provider's page or sheet.</summary>
        Cancelled = 1,
        /// <summary>The provider or UGS refused; <see cref="SignInOutcome.Reason"/> says why, for the log.</summary>
        Failed = 2,
        /// <summary>This build cannot use the provider (no SDK yet, wrong platform).</summary>
        Unavailable = 3,
        /// <summary>Linking only: the provider's account already belongs to another pilot. Pilots never merge.</summary>
        AlreadyHasPilot = 4,
    }

    /// <summary>What the link-conflict window shows of a pilot.</summary>
    public readonly struct PilotSummary
    {
        public readonly string Name;
        public readonly int Crystals;
        public readonly int Vessels;
        public readonly int QuestsDone;
        /// <summary>The three counts are this pilot's. False when only the name is known (a pilot the game is not
        /// signed in as cannot be read), and the window then shows no counts instead of zeros.</summary>
        public readonly bool StatsKnown;

        public PilotSummary(string name, int crystals, int vessels, int questsDone)
        {
            Name = name;
            Crystals = crystals;
            Vessels = vessels;
            QuestsDone = questsDone;
            StatsKnown = true;
        }

        PilotSummary(string name)
        {
            Name = name ?? string.Empty;
            Crystals = 0;
            Vessels = 0;
            QuestsDone = 0;
            StatsKnown = false;
        }

        /// <summary>A pilot known by name only.</summary>
        public static PilotSummary NameOnly(string name) => new(name);
    }

    public readonly struct SignInOutcome
    {
        public readonly SignInStatus Status;
        /// <summary>A diagnostic reason for the log. Never shown to the player: the UI's lines are authored.</summary>
        public readonly string Reason;
        /// <summary><see cref="SignInStatus.AlreadyHasPilot"/> only: the pilot signed in now.</summary>
        public readonly PilotSummary ThisPilot;
        /// <summary><see cref="SignInStatus.AlreadyHasPilot"/> only: the pilot the provider's account owns.</summary>
        public readonly PilotSummary OtherPilot;

        public SignInOutcome(SignInStatus status, string reason = null, PilotSummary thisPilot = default, PilotSummary otherPilot = default)
        {
            Status = status;
            Reason = reason;
            ThisPilot = thisPilot;
            OtherPilot = otherPilot;
        }

        public bool Succeeded => Status == SignInStatus.Succeeded;
        public static SignInOutcome Unavailable(SignInProvider provider) => new(SignInStatus.Unavailable, $"{provider} sign-in is not in this build.");
    }
}
