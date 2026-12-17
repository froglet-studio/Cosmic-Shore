using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Every word the cloud save layer shows the player. Loaded from <c>Resources/CloudSaveNoticeConfig</c>, the same
    /// way as <see cref="FairPlayNoticeConfigSO"/>. An empty field shows nothing: that is how a notice is switched off.
    /// </summary>
    [CreateAssetMenu(fileName = "CloudSaveNoticeConfig", menuName = "ScriptableObjects/System/Cloud Save Notice Config")]
    public class CloudSaveNoticeConfigSO : ScriptableObject
    {
        public const string ResourcePath = "CloudSaveNoticeConfig";

        [Header("Toasts")]
        [Tooltip("Shown once when a save has failed on every retry while online. {error} is the service's error message.")]
        [SerializeField] string saveFailed = "Failed to save data: {error}";

        [TextArea(2, 4)]
        [Tooltip("Shown once a session when the cloud holds a record written by a NEWER build. This build stops " +
                 "uploading that record, so the newer fields it cannot read are never lost.")]
        [SerializeField] string newerBuildRecord =
            "Your progress was saved by a newer version of Cosmic Shore. Update the game to keep it in sync.";

        public string SaveFailed => saveFailed ?? string.Empty;
        public string NewerBuildRecord => newerBuildRecord ?? string.Empty;

        static CloudSaveNoticeConfigSO s_loaded;

        public static CloudSaveNoticeConfigSO LoadOrDefault()
        {
            if (s_loaded) return s_loaded;
            s_loaded = Resources.Load<CloudSaveNoticeConfigSO>(ResourcePath);
            if (!s_loaded) s_loaded = CreateInstance<CloudSaveNoticeConfigSO>();
            return s_loaded;
        }
    }
}
