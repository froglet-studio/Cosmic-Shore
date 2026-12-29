using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The TEMPORARY username-and-password sign-in (UGS Authentication's own username/password accounts; Shombith,
    /// 2026-11-29): one account a player can sign in to from any device, so a PC test build and a phone fly the same
    /// pilot before Steam, Google and Apple sign-in are switched on. Loaded from <c>Resources/PasswordSignInConfig</c>.
    /// Every word the sign-in and link window shows is here; an empty field shows nothing. Turn <see cref="Enabled"/>
    /// off to take the option out of every screen once the platform providers are live.
    /// </summary>
    [CreateAssetMenu(fileName = "PasswordSignInConfig", menuName = "ScriptableObjects/System/Password Sign-In Config")]
    public class PasswordSignInConfigSO : ScriptableObject
    {
        public const string ResourcePath = "PasswordSignInConfig";

        [Header("Switch")]
        [Tooltip("Offer username and password sign-in in the sign-in window and Settings > Account.")]
        [SerializeField] bool offered = true;

        [Header("Names")]
        [Tooltip("The option's name in the sign-in window, Settings > Account and the sign-in messages ({provider}).")]
        [SerializeField] string providerName = "Username";

        [Header("Window")]
        [SerializeField] string signInEyebrow = "Username and password";
        [SerializeField] string signInTitle = "Sign in to your pilot";
        [TextArea(2, 4)]
        [SerializeField] string signInBody = "Use the same username and password on every device to fly the same pilot.";
        [SerializeField] string linkEyebrow = "Username and password";
        [SerializeField] string linkTitle = "Save this pilot to a username";
        [TextArea(2, 4)]
        [SerializeField] string linkBody = "Pick a username and password, then sign in with them on your other devices to fly this pilot there.";
        [SerializeField] string usernamePlaceholder = "Username";
        [SerializeField] string passwordPlaceholder = "Password";
        [TextArea(2, 4)]
        [Tooltip("Under the fields: UGS's own rules for both.")]
        [SerializeField] string rulesLine = "Username: 3 to 20 letters, numbers or . - @ _. Password: 8 to 30 characters with an upper case and a lower case letter, a number and a symbol.";
        [SerializeField] string signInLabel = "Sign in";
        [SerializeField] string createLabel = "Create account";
        [SerializeField] string saveLabel = "Save";
        [SerializeField] string cancelLabel = "Cancel";
        [SerializeField] string workingLine = "One moment...";

        [Header("Create account (Rev 160)")]
        [Tooltip("The sign-in window's Create account opens this screen: a new pilot, with the password typed twice.")]
        [SerializeField] string createEyebrow = "Username and password";
        [SerializeField] string createTitle = "Create your pilot";
        [TextArea(2, 4)]
        [SerializeField] string createBody = "A new pilot that starts fresh. Sign in with this username and password on any device to fly it.";
        [SerializeField] string confirmPlaceholder = "Type the password again";
        [SerializeField] string backLabel = "Back";
        [SerializeField] string passwordsDifferLine = "The two passwords are not the same.";

        [Header("Errors")]
        [SerializeField] string badUsernameLine = "That username will not work. Use 3 to 20 letters, numbers or . - @ _.";
        [SerializeField] string badPasswordLine = "That password will not work. Use 8 to 30 characters with an upper case and a lower case letter, a number and a symbol.";
        [SerializeField] string signInFailedLine = "The username or password did not match.";
        [SerializeField] string createFailedLine = "That username is taken, or the account could not be made. Try another username.";
        [SerializeField] string alreadyHasUsernameLine = "This pilot already has a username.";
        [SerializeField] string offlineLine = "No connection. Check your network and try again.";
        [Tooltip("The sign-in service timed out, is down, or is refusing requests for now: the username and password may be right.")]
        [SerializeField] string serviceBusyLine = "The sign-in service is not answering. Wait a moment and try again.";

        [Header("Settings > Account")]
        [Tooltip("The row's line when this pilot has no username yet.")]
        [SerializeField] string notSavedLine = "Not saved to a username";
        [Tooltip("The confirm window when a GUEST signs out to sign in with a username made elsewhere.")]
        [SerializeField] string guestSignOutTitle = "Leave this guest pilot?";
        [TextArea(2, 4)]
        [SerializeField] string guestSignOutBody = "This guest pilot has no username, so you cannot come back to it. Save it to a username first to keep it. The game closes; open it again to sign in.";
        [SerializeField] string guestSignOutConfirm = "Sign out";
        [Tooltip("The sign-out confirm's body when the pilot has a username. Signing out closes the game, so the next " +
                 "pilot starts from a clean launch.")]
        [TextArea(2, 4)]
        [SerializeField] string signOutBody = "The game closes. Open it again and sign in with your username, or another way.";

        public bool Enabled => offered;
        public string ProviderName => providerName ?? string.Empty;
        public string SignInEyebrow => signInEyebrow ?? string.Empty;
        public string SignInTitle => signInTitle ?? string.Empty;
        public string SignInBody => signInBody ?? string.Empty;
        public string LinkEyebrow => linkEyebrow ?? string.Empty;
        public string LinkTitle => linkTitle ?? string.Empty;
        public string LinkBody => linkBody ?? string.Empty;
        public string UsernamePlaceholder => usernamePlaceholder ?? string.Empty;
        public string PasswordPlaceholder => passwordPlaceholder ?? string.Empty;
        public string RulesLine => rulesLine ?? string.Empty;
        public string SignInLabel => signInLabel ?? string.Empty;
        public string CreateLabel => createLabel ?? string.Empty;
        public string SaveLabel => saveLabel ?? string.Empty;
        public string CancelLabel => cancelLabel ?? string.Empty;
        public string WorkingLine => workingLine ?? string.Empty;
        public string CreateEyebrow => createEyebrow ?? string.Empty;
        public string CreateTitle => createTitle ?? string.Empty;
        public string CreateBody => createBody ?? string.Empty;
        public string ConfirmPlaceholder => confirmPlaceholder ?? string.Empty;
        public string BackLabel => backLabel ?? string.Empty;
        public string PasswordsDifferLine => passwordsDifferLine ?? string.Empty;
        public string BadUsernameLine => badUsernameLine ?? string.Empty;
        public string BadPasswordLine => badPasswordLine ?? string.Empty;
        public string SignInFailedLine => signInFailedLine ?? string.Empty;
        public string CreateFailedLine => createFailedLine ?? string.Empty;
        public string AlreadyHasUsernameLine => alreadyHasUsernameLine ?? string.Empty;
        public string OfflineLine => offlineLine ?? string.Empty;
        public string ServiceBusyLine => serviceBusyLine ?? string.Empty;
        public string NotSavedLine => notSavedLine ?? string.Empty;
        public string GuestSignOutTitle => guestSignOutTitle ?? string.Empty;
        public string GuestSignOutBody => guestSignOutBody ?? string.Empty;
        public string GuestSignOutConfirm => guestSignOutConfirm ?? string.Empty;
        public string SignOutBody => signOutBody ?? string.Empty;

        static PasswordSignInConfigSO s_loaded;

        public static PasswordSignInConfigSO LoadOrDefault()
        {
            if (s_loaded) return s_loaded;
            s_loaded = Resources.Load<PasswordSignInConfigSO>(ResourcePath);
            if (!s_loaded) s_loaded = CreateInstance<PasswordSignInConfigSO>();
            return s_loaded;
        }
    }
}
