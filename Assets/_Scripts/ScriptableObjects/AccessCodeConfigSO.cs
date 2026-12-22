using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The access-code check (Docs/LAUNCH/ACCESS_CODES.md): the server that knows the codes, how long a player may stay
    /// offline, the team's key combination, and every word on the screen. Asset: <c>Resources/AccessCodeConfig</c>.
    /// This repository is public: never put a code or the team password in here.
    /// </summary>
    [CreateAssetMenu(fileName = "AccessCodeConfig", menuName = "ScriptableObjects/Monetization/Access Code Config")]
    public class AccessCodeConfigSO : ScriptableObject
    {
        public const string ResourcePath = "AccessCodeConfig";

        [Header("Server")]
        [Tooltip("Address of the store's Worker (landing-page repo, tools/store), starting https://. " +
                 "While EMPTY no build asks for a code: a locked game that nobody can open is worse than an open one.")]
        [SerializeField] string serverUrl = "";
        [Tooltip("Seconds a check at start-up may take before the saved code is trusted for now.")]
        [SerializeField, Min(1)] int startCheckSeconds = 5;
        [Tooltip("Seconds to wait for an answer when the player presses the button.")]
        [SerializeField, Min(1)] int submitSeconds = 15;
        [Tooltip("Days a player who has entered a good code may keep playing without the server answering.")]
        [SerializeField, Min(0)] int offlineGraceDays = 14;

        [Header("Team password (opens with a key combination)")]
        [Tooltip("Held with Ctrl and Shift, this key switches the screen to the team password and back. " +
                 "On a gamepad: both bumpers and Y.")]
        [SerializeField] Key teamKey = Key.F;
        [Tooltip("On a touch screen: seconds to hold the title.")]
        [SerializeField, Min(0.5f)] float teamTouchHoldSeconds = 3f;
        [SerializeField] string teamTitle = "Team password";
        [TextArea(2, 4)]
        [SerializeField] string teamBody = "For the Froglet team.";
        [SerializeField] string teamPlaceholder = "Password";

        [Header("Words (empty = not shown)")]
        [SerializeField] string eyebrow = "Early access";
        [SerializeField] string title = "Enter your code";
        [TextArea(2, 4)]
        [SerializeField] string body = "You need a code to play this version. It came with your order email, or from the Froglet team.";
        [SerializeField] string placeholder = "FROG-XXXX-XXXX-XXXX-XXXX";
        [Tooltip("The same screen opened from the menu, to add a code bought later.")]
        [SerializeField] string redeemEyebrow = "Episodes";
        [SerializeField] string redeemTitle = "Redeem a code";
        [TextArea(2, 4)]
        [SerializeField] string redeemBody = "Enter the code from your order email.";

        [Header("Buttons")]
        [SerializeField] string submitButton = "Continue";
        [SerializeField] string quitButton = "Quit";
        [SerializeField] string cancelButton = "Cancel";
        [Tooltip("Opens the store page. Shown on computers only: the phone stores do not allow such a link.")]
        [SerializeField] string getCodeLink = "Get a code";
        [SerializeField] string getCodeUrl = "https://www.froglet.games/store/";

        [Header("Answers")]
        [SerializeField] string checkingLine = "Checking…";
        [SerializeField] string unknownLine = "That code is not right. Check it and try again.";
        [SerializeField] string usedLine = "This code has already been used by other players. Write to support if it is yours.";
        [SerializeField] string offLine = "This code is no longer active.";
        [Tooltip("No answer from the server, or no internet.")]
        [SerializeField] string unreachableLine = "We could not check your code. Check your internet connection and try again.";
        [Tooltip("The saved code was good, but it could not be checked for longer than the offline days. {days} is that number.")]
        [SerializeField] string offlineTooLongLine = "Your code has not been checked for {days} days. Connect to the internet and press the button.";
        [Tooltip("Shown after a code is redeemed from the menu. {item} is what was bought, in the store's words.")]
        [SerializeField] string redeemedLine = "On your code: {item}";

        public string ServerUrl => (serverUrl ?? string.Empty).Trim().TrimEnd('/');
        public int StartCheckSeconds => Mathf.Max(1, startCheckSeconds);
        public int SubmitSeconds => Mathf.Max(1, submitSeconds);
        public int OfflineGraceDays => Mathf.Max(0, offlineGraceDays);

        public Key TeamKey => teamKey;
        public float TeamTouchHoldSeconds => teamTouchHoldSeconds;
        public string TeamTitle => teamTitle;
        public string TeamBody => teamBody;
        public string TeamPlaceholder => teamPlaceholder;

        public string Eyebrow => eyebrow;
        public string Title => title;
        public string Body => body;
        public string Placeholder => placeholder;
        public string RedeemEyebrow => redeemEyebrow;
        public string RedeemTitle => redeemTitle;
        public string RedeemBody => redeemBody;

        public string SubmitButton => submitButton;
        public string QuitButton => quitButton;
        public string CancelButton => cancelButton;
        public string GetCodeLink => getCodeLink;
        public string GetCodeUrl => getCodeUrl;

        public string CheckingLine => checkingLine;
        public string UnknownLine => unknownLine;
        public string UsedLine => usedLine;
        public string OffLine => offLine;
        public string UnreachableLine => unreachableLine;
        public string OfflineTooLongLine => offlineTooLongLine;
        public string RedeemedLine => redeemedLine;
    }
}
