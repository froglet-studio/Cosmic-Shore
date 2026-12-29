using System;
using CosmicShore.Core;
using CosmicShore.Utility;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Stops Unity's search index build while the game plays, on a machine that has no room for both. The index is
    /// rebuilt at every editor start by background Unity processes, and a build that began before Play keeps going
    /// through it: on Bidipta's laptop three of them used about 85% of a core each during Skim Race, with 1 GB of memory
    /// left (<c>Docs/Reports/SKIM_RACE_LOW_END_2026-12-27.md</c>).
    ///
    /// <para>It presses the same Cancel as Background Tasks has. What was indexed is kept, and Unity carries on at the
    /// next editor start; until then the Search window can miss assets. The Project window's own search does not use the
    /// index. A machine with a graphics card and <see cref="RoomyMemoryMB"/> is left alone.</para>
    /// </summary>
    [InitializeOnLoad]
    static class QuietImportsInPlay
    {
        /// <summary>Memory (MB) from which a machine with a graphics card can index and play at once.</summary>
        internal const int RoomyMemoryMB = 20000;

        const string WorkersBeforeKey = "CosmicShore.QuietImportsInPlay.Workers";

        static QuietImportsInPlay()
        {
            if (AssetDatabase.IsAssetImportWorkerProcess()) return;
            EditorApplication.playModeStateChanged += OnPlayModeStateChanged;
        }

        static void OnPlayModeStateChanged(PlayModeStateChange state)
        {
            switch (state)
            {
                case PlayModeStateChange.ExitingEditMode:
                    if (IsTight(SettingsAutoDetector.IsIntegratedGpu(SystemInfo.graphicsDeviceName), SystemInfo.systemMemorySize))
                        Quiet();
                    break;

                // Also fires when a Play that never started is aborted, so the pair balances.
                case PlayModeStateChange.EnteredEditMode:
                    int before = SessionState.GetInt(WorkersBeforeKey, 0);
                    if (before <= 0) break;
                    SessionState.EraseInt(WorkersBeforeKey);
                    AssetDatabase.DesiredWorkerCount = before;
                    break;
            }
        }

        /// <summary>True for a machine that cannot index and play at once.</summary>
        internal static bool IsTight(bool builtInGpu, int systemMemoryMB) => builtInGpu || systemMemoryMB < RoomyMemoryMB;

        /// <summary>True for the background task of an index build ("Building assets search index", "Updating ...").
        /// "Loading ..." only reads a finished one and is left to end.</summary>
        internal static bool IsIndexBuild(string taskName) =>
            taskName != null
            && taskName.EndsWith("search index", StringComparison.OrdinalIgnoreCase)
            && (taskName.StartsWith("Building", StringComparison.OrdinalIgnoreCase)
                || taskName.StartsWith("Updating", StringComparison.OrdinalIgnoreCase));

        static void Quiet()
        {
            int stopped = 0;
            foreach (var item in Progress.EnumerateItems())
                if (item.running && item.cancellable && IsIndexBuild(item.name) && item.Cancel())
                    stopped++;

            int workers = AssetDatabase.DesiredWorkerCount;
            if (workers > 1)
            {
                SessionState.SetInt(WorkersBeforeKey, workers);
                AssetDatabase.DesiredWorkerCount = 1;   // never ForceToDesiredWorkerCount: it blocks the editor
            }

            if (stopped > 0)
                CSDebug.Log("[QuietImportsInPlay] Stopped Unity's search index build for this Play session, so the game " +
                            "gets the processor. It carries on the next time the editor starts.");
        }
    }
}
