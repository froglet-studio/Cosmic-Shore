using System.Collections.Generic;
using CosmicShore.Core;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// Which sign-in providers each platform offers, in what order, and which one signs the player in on its own
    /// (Docs/MENU_REDESIGN_B.md §54, the approved Rev 9 boards; §57 R9b). Read by the sign-in scene's
    /// <see cref="SignInChooser"/> and the settings window's <see cref="AccountSettingsView"/>. A provider shows only
    /// when the build can use it (<see cref="IPlatformSignIn.IsAvailable"/>), or, while <see cref="showUnavailableAsLocked"/>
    /// is on, as a LOCKED button in every build (Shombith, 2026-11-29: the sign-in UI stays while the providers are not
    /// switched on; pressing one says it is not available yet). <see cref="showUnavailableInDevBuilds"/> still shows them
    /// in the editor and development builds when the locked buttons are off.
    /// </summary>
    [CreateAssetMenu(fileName = "SignInProviders", menuName = "ScriptableObjects/UI/Sign-In Providers")]
    public class SignInProvidersSO : ScriptableObject
    {
        public enum PlatformGroup
        {
            Desktop = 0,
            IPhone = 1,
            Android = 2,
            Web = 3,
        }

        public enum EditorPreview
        {
            Auto = 0,
            Desktop = 1,
            IPhone = 2,
            Android = 3,
            Web = 4,
        }

        [Header("Order per platform (top to bottom; Play as guest is always last)")]
        [SerializeField] List<SignInProvider> desktopOrder = new() { SignInProvider.Steam, SignInProvider.Google, SignInProvider.Apple };
        [SerializeField] List<SignInProvider> iPhoneOrder = new() { SignInProvider.Apple, SignInProvider.Google };
        [SerializeField] List<SignInProvider> androidOrder = new() { SignInProvider.Google, SignInProvider.Apple };
        [SerializeField] List<SignInProvider> webOrder = new() { SignInProvider.Google, SignInProvider.Apple };

        [Header("Signs in on its own")]
        [Tooltip("Desktop: the provider tried silently before the chooser shows (Steam: the game signs you in with Steam). " +
                 "None always shows the chooser.")]
        [SerializeField] SignInProvider desktopSilentProvider = SignInProvider.Steam;

        [Header("Sign-in buttons (the providers' own artwork, never restyled)")]
        [Tooltip("The sign-in window's button face per provider (Docs/MENU_REDESIGN_B.md §57, R9b): Google's dark " +
                 "\"Sign in with Google\" image from its branding kit, Apple's white \"Sign in with Apple\" image from its " +
                 "button image service, both untouched. Steam has none: a Steam build signs in on its own, and Valve allows " +
                 "only its approved artwork.")]
        [SerializeField] Sprite googleButton;
        [SerializeField] Sprite appleButton;

        [Header("Marks (Settings > Account rows)")]
        [Tooltip("Each provider's logo-only button beside its Account row. Empty shows no mark - Steam's stays empty until " +
                 "Valve-approved artwork is added.")]
        [SerializeField] Sprite steamMark;
        [SerializeField] Sprite googleMark;
        [SerializeField] Sprite appleMark;

        [Header("Testing")]
        [Tooltip("In the editor and development builds, show providers this build cannot use yet; pressing one answers " +
                 "\"not ready in this build\". Release builds never show them.")]
        [SerializeField] bool showUnavailableInDevBuilds = true;
        [Tooltip("In EVERY build, show the providers this build cannot use yet as locked buttons: dimmed, and pressing one " +
                 "shows a \"not available yet\" toast instead of starting a sign-in. Off hides them in release builds.")]
        [SerializeField] bool showUnavailableAsLocked = true;
        [Tooltip("Editor only: lay the sign-in screen out as this platform would.")]
        [SerializeField] EditorPreview editorPreview = EditorPreview.Auto;

        public PlatformGroup CurrentGroup
        {
            get
            {
#if UNITY_EDITOR
                if (editorPreview != EditorPreview.Auto)
                    return (PlatformGroup)((int)editorPreview - 1);
#endif
                return Application.platform switch
                {
                    RuntimePlatform.IPhonePlayer => PlatformGroup.IPhone,
                    RuntimePlatform.Android => PlatformGroup.Android,
                    RuntimePlatform.WebGLPlayer => PlatformGroup.Web,
                    _ => PlatformGroup.Desktop,
                };
            }
        }

        public IReadOnlyList<SignInProvider> OrderFor(PlatformGroup group) => group switch
        {
            PlatformGroup.IPhone => iPhoneOrder,
            PlatformGroup.Android => androidOrder,
            PlatformGroup.Web => webOrder,
            _ => desktopOrder,
        };

        public SignInProvider SilentProvider => CurrentGroup == PlatformGroup.Desktop ? desktopSilentProvider : SignInProvider.None;

        public Sprite ButtonFor(SignInProvider provider) => provider switch
        {
            SignInProvider.Google => googleButton,
            SignInProvider.Apple => appleButton,
            _ => null,
        };

        public Sprite MarkFor(SignInProvider provider) => provider switch
        {
            SignInProvider.Steam => steamMark,
            SignInProvider.Google => googleMark,
            SignInProvider.Apple => appleMark,
            _ => null,
        };

        /// <summary>A provider's button shows on this platform.</summary>
        public bool Shows(SignInProvider provider, IPlatformSignIn service)
        {
            if (!Offers(provider)) return false;
            if (service != null && service.IsAvailable(provider)) return true;
            return showUnavailableAsLocked || (showUnavailableInDevBuilds && Debug.isDebugBuild);
        }

        /// <summary>This platform's order names the provider.</summary>
        public bool Offers(SignInProvider provider)
        {
            var order = OrderFor(CurrentGroup);
            for (int i = 0; i < order.Count; i++)
                if (order[i] == provider) return true;
            return false;
        }
    }
}
