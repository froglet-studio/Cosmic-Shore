using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>
    /// The greeting when Unity opens (Frogma Rev 148, the Compare board): once per editor start, after bleeding-edge
    /// has been read in the background, and only when an essential or a fix landed that the tester has not seen.
    /// A push of tools alone never greets. "Show me" opens Source Control's What's New tab
    /// (<see cref="FrogletSourceControlWindow.OpenWhatsNew"/>); "Later" waits for the
    /// next start. Off in batch mode, and off for a tester who switched it off in the window's footer.
    /// </summary>
    [InitializeOnLoad]
    public static class TesterWhatsNewStartup
    {
        const string SessionKey = "CosmicShore.TesterWhatsNew.Greeted";

        static TesterWhatsNewStartup()
        {
            if (Application.isBatchMode || SessionState.GetBool(SessionKey, false)) return;
            SessionState.SetBool(SessionKey, true);
            if (TesterWhatsNewState.Load().GreetOff) return;
            EditorApplication.delayCall += () =>
            {
                TesterWhatsNewSource.Changed += OnRead;
                TesterWhatsNewSource.Refresh();
            };
        }

        static void OnRead()
        {
            TesterWhatsNewSource.Changed -= OnRead;
            var r = TesterWhatsNewSource.Latest;
            if (r == null || !string.IsNullOrEmpty(r.Error)) return;
            var s = TesterWhatsNewState.Load();
            if (s.GreetOff || !TesterWhatsNewFeed.ShouldGreet(r.Changes, s.LastSeen, s.Marked, s.Removed)) return;
            if (EditorWindow.HasOpenInstances<FrogletSourceControlWindow>()) return;
            TesterWhatsNewGreeting.Present(r, s);
        }
    }
}
