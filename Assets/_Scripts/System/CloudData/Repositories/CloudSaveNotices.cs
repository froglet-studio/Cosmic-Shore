using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The player-facing notices of the cloud save layer, shown once a session. Non-generic on purpose: the
    /// repositories are generic, and a static in a generic class is one per record type, so "once a session" would
    /// become once per key. The words are <see cref="CloudSaveNoticeConfigSO"/>'s.
    /// </summary>
    public static class CloudSaveNotices
    {
        static bool s_newerRecordShown;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_newerRecordShown = false;

        /// <summary>A record was written by a newer build, so this build stopped uploading it.</summary>
        public static void NewerRecord(string repository, string key)
        {
            Debug.LogWarning($"[{repository}] '{key}' was written by a newer build - not uploading over it.");
            // Toasts are a play-mode surface; an edit-mode test reaching here must not spawn the manager.
            if (s_newerRecordShown || !Application.isPlaying) return;
            s_newerRecordShown = true;
            var line = CloudSaveNoticeConfigSO.LoadOrDefault().NewerBuildRecord;
            if (!string.IsNullOrEmpty(line))
                ToastNotificationAPI.Show(line);
        }
    }
}
