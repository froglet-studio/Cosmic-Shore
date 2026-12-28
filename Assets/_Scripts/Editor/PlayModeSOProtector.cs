#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Prevents ScriptableObject assets in _SO_Assets from persisting play-mode
    /// changes to disk.
    ///
    /// Two independent problems are solved here:
    ///
    /// 1. SOAP's built-in ResetToInitialValue() relies on a non-serialized
    ///    _initialValue field that is lost during domain reload, so it resets
    ///    to default(T) instead of the pre-play-mode value.
    ///
    /// 2. Plain ScriptableObject assets (GameDataSO, CellRuntimeDataSO, etc.)
    ///    have no reset mechanism at all - Unity persists their play-mode
    ///    mutations by design.
    ///
    /// Approach:
    ///   ExitingEditMode  → open an EMPTY snapshot folder under Library/
    ///                      (outside the AssetDatabase). Nothing is copied.
    ///   During play      → an AssetModificationProcessor records exactly which
    ///                      _SO_Assets paths UNITY SAVES while playing (Ctrl+S,
    ///                      AssetDatabase.SaveAssets from a tool, quit-save).
    ///                      OnWillSaveAssets runs BEFORE Unity writes, so the
    ///                      first time a path is seen its file on disk is still
    ///                      the pre-play content: that one file is copied into
    ///                      the snapshot then. That set — not "whatever differs
    ///                      on disk" — is what the protector is allowed to
    ///                      restore. A file written AFTER the snapshot opened
    ///                      is never copied: its content is not pre-play (an
    ///                      asset created during play, or a file git rewrote),
    ///                      so there is nothing true to put back and it is left
    ///                      exactly as it ends up.
    ///   EnteredEditMode  → schedule a deferred restore via delayCall so it
    ///                      runs AFTER SOAP's own OnPlayModeStateChanged
    ///                      callbacks (which re-dirty the assets). Restore ONLY
    ///                      the tracked, actually-different files, then batch
    ///                      force-reimport them.
    ///
    /// Why the copy is lazy (2026-12-28): until then ExitingEditMode copied
    /// EVERY .asset under _SO_Assets into the snapshot and the play exit
    /// deleted them all again. That was written for about 790 files; by
    /// 2026-12-28 the folder held 52,718 (generated cell configs), so every
    /// Play press copied and every stop deleted 52,718 files, twice when
    /// SceneBootstrapper restarted Play, although the restore only ever reads
    /// the few paths Unity saved. The cost now follows the files actually
    /// saved during play, which is normally none.
    ///
    /// Why the tracked set is load-bearing (2026-08-21): the previous version
    /// restored ANY file whose write time + length differed from the snapshot.
    /// A git branch switch (or pull) while the editor sat in play mode rewrites
    /// hundreds of _SO_Assets files — the restore then read every one of them
    /// as "changed during play", overwrote the NEW branch's content with the
    /// old branch's snapshot (silent working-tree corruption), and spent
    /// minutes doing it on the play-exit boundary. External writes never pass
    /// through Unity's save pipeline, so keying the restore on
    /// OnWillSaveAssets makes the protector structurally blind to git — which
    /// is exactly the blindness it needs. The tracked set lives in
    /// SessionState so it survives the play-exit domain reload when Enter Play
    /// Mode Options is off.
    ///
    /// Performance notes (this runs on the play-mode boundary):
    ///
    /// * The snapshot lives on disk rather than in SessionState. An earlier
    ///   implementation held ~11 MB of asset text across ~790 SessionState
    ///   string keys for the whole play session.
    /// * The common case — nothing was saved during play — is one
    ///   SessionState read and the delete of an empty folder.
    /// * A snapshot file is named by a hash of its asset path, flat in one
    ///   folder: no per-asset directories to create, and no path longer than
    ///   the asset's own (cell folder names run to 58 characters).
    /// * The reimports are batched inside StartAssetEditing/StopAssetEditing.
    ///   Unbatched, each ImportAsset triggers its own synchronous refresh.
    /// </summary>
    [InitializeOnLoad]
    static class PlayModeSOProtector
    {
        private const string SOAssetsRoot = "Assets/_SO_Assets";
        private const string SnapshotDirName = "PlayModeSOSnapshot";

        // Small SessionState flag (not the payload) so a snapshot left behind by
        // an editor crash is never replayed into a later editor session.
        private const string SnapshotValidKey = "PMSOP_SnapshotValid";

        // Newline-joined asset paths Unity saved while in play mode. SessionState
        // (not a static) so it survives the play-exit domain reload when Enter
        // Play Mode Options is disabled.
        private const string SavedDuringPlayKey = "PMSOP_SavedDuringPlay";

        // UTC ticks at which this play session's snapshot opened. A file last
        // written after this moment does not hold pre-play content.
        private const string OpenedUtcTicksKey = "PMSOP_OpenedUtcTicks";

        static PlayModeSOProtector()
        {
            EditorApplication.playModeStateChanged += OnPlayModeStateChanged;
        }

        private static string ProjectRoot =>
            Path.GetDirectoryName(UnityEngine.Application.dataPath) ?? string.Empty;

        private static string SnapshotRoot =>
            Path.Combine(ProjectRoot, "Library", SnapshotDirName);

        /// <summary>
        /// Called by <see cref="PlayModeSOSaveTracker"/> for every batch of paths
        /// Unity saves while in play mode. This ledger is the ONLY evidence the
        /// restore acts on: a file that changed on disk without passing through
        /// Unity's save pipeline changed for an external reason (git, a text
        /// editor) and must be left alone.
        /// </summary>
        internal static void RecordPlayModeSaves(string[] paths)
        {
            List<string> tracked = null;
            foreach (var p in paths)
            {
                if (p != null && p.StartsWith(SOAssetsRoot + "/", StringComparison.Ordinal)
                              && p.EndsWith(".asset", StringComparison.Ordinal))
                    (tracked ??= new List<string>()).Add(p);
            }

            if (tracked == null)
                return;

            var existing = SessionState.GetString(SavedDuringPlayKey, string.Empty);
            var set = new HashSet<string>(
                existing.Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries));

            // Unity has not written yet (this is OnWillSaveAssets), so a path seen
            // for the FIRST time still holds its pre-play content on disk: keep
            // that. A path already in the set was saved earlier this play and its
            // file now holds play-mode content, which must never become the
            // snapshot.
            bool snapshotOpen = SessionState.GetBool(SnapshotValidKey, false)
                                & long.TryParse(SessionState.GetString(OpenedUtcTicksKey, string.Empty), out var openedUtcTicks);
            var snapshotRoot = SnapshotRoot;
            foreach (var p in tracked)
            {
                if (set.Add(p) && snapshotOpen)
                    TrySnapshot(snapshotRoot, p, openedUtcTicks);
            }

            SessionState.SetString(SavedDuringPlayKey, string.Join("\n", set));
        }

        private static void OnPlayModeStateChanged(PlayModeStateChange state)
        {
            switch (state)
            {
                case PlayModeStateChange.ExitingEditMode:
                    OpenSnapshot();
                    break;
                case PlayModeStateChange.EnteredEditMode:
                    // Defer so we run AFTER SOAP's ResetToInitialValue() callbacks,
                    // which fire during this same EnteredEditMode dispatch and
                    // re-dirty assets with default(T) + EditorUtility.SetDirty().
                    EditorApplication.delayCall += RestoreAssets;
                    break;
            }
        }

        /// <summary>
        /// Opens an empty snapshot for this play session. Deliberately copies
        /// nothing: <see cref="RecordPlayModeSaves"/> copies a file the first time
        /// Unity is about to save it.
        /// </summary>
        private static void OpenSnapshot()
        {
            SessionState.EraseBool(SnapshotValidKey);
            SessionState.EraseString(OpenedUtcTicksKey);
            SessionState.EraseString(SavedDuringPlayKey);

            if (!Directory.Exists(SOAssetsRoot))
                return;

            var snapshotRoot = SnapshotRoot;

            try
            {
                if (Directory.Exists(snapshotRoot))
                    Directory.Delete(snapshotRoot, true);

                Directory.CreateDirectory(snapshotRoot);
                SessionState.SetString(OpenedUtcTicksKey, DateTime.UtcNow.Ticks.ToString());
                SessionState.SetBool(SnapshotValidKey, true);
            }
            catch (Exception e)
            {
                // A failed snapshot must not block entering play mode; it only
                // means play-mode SO mutations will persist this once.
                UnityEngine.Debug.LogWarning($"[PlayModeSOProtector] Snapshot failed: {e.Message}");
                SessionState.EraseBool(SnapshotValidKey);
                SessionState.EraseString(OpenedUtcTicksKey);
            }
        }

        private static void RestoreAssets()
        {
            var trackedRaw = SessionState.GetString(SavedDuringPlayKey, string.Empty);
            SessionState.EraseString(SavedDuringPlayKey);

            bool snapshotValid = SessionState.GetBool(SnapshotValidKey, false);
            SessionState.EraseBool(SnapshotValidKey);
            SessionState.EraseString(OpenedUtcTicksKey);

            var snapshotRoot = SnapshotRoot;

            // Fast path — the overwhelmingly common case: Unity saved nothing under
            // _SO_Assets during play, so there is nothing to restore, whatever git
            // or any other external tool did to the working tree in the meantime.
            if (!snapshotValid || trackedRaw.Length == 0)
            {
                TryDeleteSnapshot(snapshotRoot);
                return;
            }

            var tracked = trackedRaw.Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries);

            try
            {
                // Restore is opt-in per file: only paths Unity itself saved during
                // play are candidates. Everything else is left exactly as the
                // working tree has it.
                var restoredPaths = RestoreFromSnapshot(snapshotRoot, tracked);

                if (restoredPaths.Count == 0)
                    return;

                UnityEngine.Debug.Log(
                    $"[PlayModeSOProtector] Restored {restoredPaths.Count} _SO_Assets file(s) that " +
                    "Unity saved during play mode back to their pre-play content.");

                // Force-reimport each restored file so Unity reloads the SO from
                // disk and clears any dirty flags left by SOAP's reset callbacks.
                // Batched: an unbatched ImportAsset triggers a full synchronous
                // refresh per asset.
                AssetDatabase.StartAssetEditing();
                try
                {
                    foreach (var path in restoredPaths)
                        AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
                }
                finally
                {
                    AssetDatabase.StopAssetEditing();
                }
            }
            catch (Exception e)
            {
                UnityEngine.Debug.LogWarning($"[PlayModeSOProtector] Restore failed: {e.Message}");
            }
            finally
            {
                TryDeleteSnapshot(snapshotRoot);
            }
        }

        // ── Snapshot file IO. No Unity state, so the edit-mode tests drive these
        //    three directly against a temp folder (PlayModeSOProtectorTests). ──────

        /// <summary>
        /// Where the pre-play copy of <paramref name="assetPath"/> lives: one flat
        /// file named by a hash of the path, so no directories are created per
        /// asset and the name never grows with the asset's own path.
        /// </summary>
        internal static string SnapshotPathFor(string snapshotRoot, string assetPath) =>
            Path.Combine(snapshotRoot, UnityEngine.Hash128.Compute(assetPath) + ".asset");

        /// <summary>
        /// Copies <paramref name="assetPath"/> as it is on disk right now into the
        /// snapshot, once. False when nothing was copied: the path already has a
        /// snapshot (never overwritten, a later copy would hold play-mode
        /// content), the file does not exist yet or was last written after
        /// <paramref name="openedUtcTicks"/>, the moment the snapshot opened (an
        /// asset created during play, or a file something else rewrote during
        /// play, has no pre-play content on disk to go back to), or the copy
        /// failed.
        /// </summary>
        internal static bool TrySnapshot(string snapshotRoot, string assetPath, long openedUtcTicks)
        {
            try
            {
                var snapshotPath = SnapshotPathFor(snapshotRoot, assetPath);
                if (File.Exists(snapshotPath) || !File.Exists(assetPath))
                    return false;

                // CreateAsset writes a new asset's file at once, so by the time
                // Unity first SAVES it the file exists and holds whatever it was
                // created with. Restoring that would silently drop every value
                // saved after creation. The write time tells the two apart.
                if (File.GetLastWriteTimeUtc(assetPath).Ticks > openedUtcTicks)
                    return false;

                Directory.CreateDirectory(snapshotRoot);
                File.Copy(assetPath, snapshotPath, false);
                return true;
            }
            catch (Exception e)
            {
                // One file that could not be copied only means that file's
                // play-mode changes persist this once; the rest stay protected.
                UnityEngine.Debug.LogWarning(
                    $"[PlayModeSOProtector] Could not snapshot {assetPath}: {e.Message}");
                return false;
            }
        }

        /// <summary>
        /// Writes each of <paramref name="trackedPaths"/> back from its snapshot
        /// when its content differs, and returns the paths it rewrote. A path with
        /// no snapshot (created during play, or its copy failed) and a path whose
        /// file is gone are left alone.
        /// </summary>
        internal static List<string> RestoreFromSnapshot(string snapshotRoot, IEnumerable<string> trackedPaths)
        {
            var restored = new List<string>();

            foreach (var assetPath in trackedPaths)
            {
                try
                {
                    var snapshotPath = SnapshotPathFor(snapshotRoot, assetPath);
                    if (!File.Exists(assetPath) || !File.Exists(snapshotPath))
                        continue;

                    // Saved but byte-stable (the re-serialization produced
                    // identical bytes): nothing leaked.
                    if (FilesMatch(assetPath, snapshotPath))
                        continue;

                    File.Copy(snapshotPath, assetPath, true);
                    restored.Add(assetPath);
                }
                catch (Exception e)
                {
                    // Keep going: one locked file must not leave the others
                    // holding their play-mode content.
                    UnityEngine.Debug.LogWarning(
                        $"[PlayModeSOProtector] Could not restore {assetPath}: {e.Message}");
                }
            }

            return restored;
        }

        private static bool FilesMatch(string a, string b)
        {
            var bytesA = File.ReadAllBytes(a);
            var bytesB = File.ReadAllBytes(b);

            if (bytesA.Length != bytesB.Length)
                return false;

            for (int i = 0; i < bytesA.Length; i++)
            {
                if (bytesA[i] != bytesB[i])
                    return false;
            }

            return true;
        }

        private static void TryDeleteSnapshot(string snapshotRoot)
        {
            try
            {
                if (Directory.Exists(snapshotRoot))
                    Directory.Delete(snapshotRoot, true);
            }
            catch (Exception)
            {
                // Leftover snapshot is harmless - the SessionState flag gates replay.
            }
        }
    }

    /// <summary>
    /// Feeds <see cref="PlayModeSOProtector.RecordPlayModeSaves"/>. Top-level on
    /// purpose: Unity discovers AssetModificationProcessor subclasses by type
    /// scanning, and a top-level class is the one shape every Unity version
    /// reliably finds.
    /// </summary>
    sealed class PlayModeSOSaveTracker : AssetModificationProcessor
    {
        private static string[] OnWillSaveAssets(string[] paths)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode && paths != null && paths.Length > 0)
                PlayModeSOProtector.RecordPlayModeSaves(paths);
            return paths;
        }
    }
}
#endif
