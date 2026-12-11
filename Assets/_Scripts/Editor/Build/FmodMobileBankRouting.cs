using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Routes the phone platforms to the FMOD <c>Mobile</c> banks once they exist, keeps them on the
    /// <c>Desktop</c> banks until then, and refuses any build that would ship with no banks at all.
    ///
    /// <para>FMOD for Unity copies <c>&lt;SourceBankPath&gt;/&lt;BuildDirectory&gt;</c> into StreamingAssets
    /// when a player build starts (its <c>BuildProcessor</c>s, callbackOrder 0). BuildDirectory resolves
    /// through the platform's parents and defaults to <c>Desktop</c>, and Android and iOS were inactive with no
    /// value of their own, so every phone build has shipped the 36 MB desktop-encoded banks
    /// (<c>Docs/AudioSystem/CHARLES_TASKS.md</c> "Mobile banks").</para>
    ///
    /// <para>Why the setting follows what is on disk rather than being set to Mobile now: the editor's own
    /// event browser reads <c>CurrentEditorPlatform.BuildDirectory</c> for the active build target, so pointing
    /// Android at a <c>Build/Mobile</c> folder that does not exist yet breaks the editor for anyone switched to
    /// Android, and the build would copy nothing. So <see cref="Route"/> sets Android and iOS to Mobile exactly
    /// when <c>Build/Mobile</c> holds the master banks, and clears the override (inherit Desktop) otherwise.
    /// A phone build runs it first, so the day the audio owner commits the Mobile banks the next phone build
    /// uses them, and the settings asset shows up in Pending Tool Changes to commit.</para>
    ///
    /// <para>Writes go through <see cref="SerializedObject"/> on FMOD's own platform objects (FMOD's property
    /// accessors are internal to its assemblies), never through the YAML. The offline twin is
    /// <c>python3 Tools/Build/sound_slots.py --check</c>: <c>mobile-fallback</c> (a warning) while phones use
    /// Desktop, <c>no-banks</c> (a failure) when a platform is routed to an empty folder.</para>
    /// </summary>
    public sealed class FmodMobileBankRouting : IPreprocessBuildWithReport
    {
        public const string ToolName = "FMOD Mobile Bank Routing";
        public const string MobileFolder = "Mobile";
        const string SettingsAssetPath = "Assets/Plugins/FMOD/Resources/FMODStudioSettings.asset";
        static readonly BuildTarget[] PhoneTargets = { BuildTarget.Android, BuildTarget.iOS };

        // Before FMOD's BuildProcessor (0), which copies the banks, and after the release guards (-10000, -9999),
        // which should fail a doomed build first.
        public int callbackOrder => -50;

        public void OnPreprocessBuild(BuildReport report)
        {
            var target = report.summary.platform;
            var settings = FMODUnity.Settings.Instance;
            if (settings == null || string.IsNullOrEmpty(settings.SourceBankPath))
                return; // no FMOD project wired: nothing FMOD would copy, nothing to guard
            var platform = FindPlatform(settings, target);
            if (platform == null)
                return; // a target this guard does not know (a server build, say): FMOD's own rules apply

            if (IsPhone(target))
                Route();

            string folder = BankFolder(settings, platform.BuildDirectory);
            if (!HasBanks(folder, settings.MasterBanks))
                throw new BuildFailedException(
                    $"FMOD BANKS MISSING: a {target} build would ship with no sound.\n" +
                    $"FMODStudioSettings routes {target} to '{folder}', which has no master banks " +
                    $"({string.Join(", ", settings.MasterBanks)}.bank and .strings.bank).\n" +
                    "Build the banks in FMOD Studio (the audio owner's step), or run " +
                    "FrogletTools > Audio > Route FMOD Mobile Banks to fall back to the Desktop banks.");

            if (IsPhone(target) && platform.BuildDirectory != MobileFolder)
                Debug.LogWarning($"[FMOD] {target} build uses the '{platform.BuildDirectory}' banks as the fallback: " +
                                 $"no '{MobileFolder}' banks are built yet (Docs/AudioSystem/CHARLES_TASKS.md, Mobile banks).");
        }

        [MenuItem("FrogletTools/Audio/Route FMOD Mobile Banks", false, 200)]
        [FrogletTool(FrogletToolCategory.Build, Importance = 3,
            Description = "Point Android and iOS at the FMOD Mobile banks when Build/Mobile exists, else keep the " +
                          "Desktop banks as the fallback. Phone builds run it on their own.")]
        static void RouteFromMenu()
        {
            bool changed = Route();
            var settings = FMODUnity.Settings.Instance;
            var android = FindPlatform(settings, BuildTarget.Android);
            EditorUtility.DisplayDialog(ToolName,
                (changed ? "Updated FMODStudioSettings: " : "No change: ") +
                $"Android and iOS load the '{android.BuildDirectory}' banks " +
                $"({BankFolder(settings, android.BuildDirectory)}).", "OK");
        }

        /// <summary>
        /// Android and iOS to <see cref="MobileFolder"/> when its master banks are built, else back to the
        /// inherited Desktop banks. Idempotent; true when it changed the settings asset (then saved and recorded).
        /// </summary>
        public static bool Route()
        {
            var settings = FMODUnity.Settings.Instance;
            if (settings == null || !settings.HasPlatforms)
                return false;
            string want = HasBanks(BankFolder(settings, MobileFolder), settings.MasterBanks) ? MobileFolder : null;
            bool changed = false;
            foreach (var target in PhoneTargets)
            {
                var platform = FindPlatform(settings, target);
                if (platform != null && SetBuildDirectory(platform, want))
                {
                    changed = true;
                    EditorUtility.SetDirty(platform);
                }
            }
            if (!changed)
                return false;
            EditorUtility.SetDirty(settings);
            AssetDatabase.SaveAssets();
            FrogletToolChangeLedger.Record(ToolName, SettingsAssetPath);
            return true;
        }

        /// <summary>
        /// Gives <paramref name="platform"/> its own BuildDirectory (activating it, since FMOD ignores an inactive
        /// platform's values), or clears it so the parent's (Desktop) applies when <paramref name="folder"/> is null.
        /// True when anything changed.
        /// </summary>
        public static bool SetBuildDirectory(FMODUnity.Platform platform, string folder)
        {
            var so = new SerializedObject(platform);
            var active = so.FindProperty("active");
            var value = so.FindProperty("Properties.BuildDirectory.Value");
            var has = so.FindProperty("Properties.BuildDirectory.HasValue");
            if (active == null || value == null || has == null)
                throw new InvalidOperationException(
                    $"{ToolName}: FMOD's Platform no longer serialises 'active' / 'Properties.BuildDirectory' " +
                    "(an FMOD for Unity upgrade?). Update this tool before building for phones.");
            bool changed = false;
            if (folder != null)
            {
                if (!active.boolValue) { active.boolValue = true; changed = true; }
                if (!has.boolValue || value.stringValue != folder)
                {
                    has.boolValue = true;
                    value.stringValue = folder;
                    changed = true;
                }
            }
            else if (has.boolValue)
            {
                has.boolValue = false;
                changed = true;
            }
            if (changed)
                so.ApplyModifiedPropertiesWithoutUndo();
            return changed;
        }

        public static string BankFolder(FMODUnity.Settings settings, string buildDirectory) =>
            settings.HasPlatforms ? Path.Combine(settings.SourceBankPath, buildDirectory) : settings.SourceBankPath;

        /// <summary>True when every master bank and its strings bank is in <paramref name="folder"/>.</summary>
        public static bool HasBanks(string folder, IReadOnlyList<string> masterBanks)
        {
            if (string.IsNullOrEmpty(folder) || !Directory.Exists(folder))
                return false;
            if (masterBanks == null || masterBanks.Count == 0)
                return File.Exists(Path.Combine(folder, "Master.bank"));
            foreach (var master in masterBanks)
                if (!File.Exists(Path.Combine(folder, master + ".bank")) ||
                    !File.Exists(Path.Combine(folder, master + ".strings.bank")))
                    return false;
            return true;
        }

        /// <summary>
        /// FMOD's platform object for a build target: the same pairing as FMOD's editor
        /// (<c>EditorSettings.GetPlatform</c>), looked up by type so this compiles against the runtime
        /// FMODUnity assembly alone. Null for a target this guard does not cover.
        /// </summary>
        public static FMODUnity.Platform FindPlatform(FMODUnity.Settings settings, BuildTarget target)
        {
            Type type = target switch
            {
                BuildTarget.Android => typeof(FMODUnity.PlatformAndroid),
                BuildTarget.iOS => typeof(FMODUnity.PlatformIOS),
                BuildTarget.StandaloneWindows or BuildTarget.StandaloneWindows64 => typeof(FMODUnity.PlatformWindows),
                BuildTarget.StandaloneOSX => typeof(FMODUnity.PlatformMac),
                BuildTarget.StandaloneLinux64 => typeof(FMODUnity.PlatformLinux),
                BuildTarget.WebGL => typeof(FMODUnity.PlatformWebGL),
                _ => null,
            };
            if (type == null || settings == null || settings.Platforms == null)
                return null;
            foreach (var platform in settings.Platforms)
                if (platform != null && platform.GetType() == type)
                    return platform;
            return null;
        }

        static bool IsPhone(BuildTarget target) => Array.IndexOf(PhoneTargets, target) >= 0;
    }
}
