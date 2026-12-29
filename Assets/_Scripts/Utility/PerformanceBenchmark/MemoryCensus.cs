#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Profiling;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// One-shot breakdown of what the process holds, taken once at the end of a saved diagnostic: the managed heap,
    /// the graphics driver, a count and size per asset type, and the largest groups of RUNTIME-CREATED assets by
    /// name.
    ///
    /// Why it exists (2026-12-19): one collaborator's editor climbed from 1.2 GB to 5.5 GB of Unity-allocated memory
    /// in 105 minutes on 2026-10-31 (each minigame visited added 300-500 MB, and the menu did not give it back), and
    /// sat at 6-8.5 GB in every capture from 2026-12-02 on, with Windows at 83-93 % memory load. <c>allocMB</c> alone
    /// cannot say WHAT grows. The renderer count resets with each scene, so it is not scene objects; the usual cause
    /// is meshes, materials or textures made at runtime with <c>HideFlags.DontSave</c> (which includes
    /// <c>DontUnloadUnusedAsset</c>, so neither a scene change nor leaving Play frees them) and never destroyed, made
    /// worse by Play mode without a domain reload (<c>EnterPlayModeOptions</c> 3), which keeps statics alive across
    /// Play sessions. <see cref="topRuntime"/> names such a leak directly: the same name, many copies, growing from
    /// one capture to the next.
    ///
    /// Taken once per capture, after the diag and Profiler windows (like <see cref="RendererCensus"/>), and written as
    /// the bundle's top-level <c>memory</c> object: <c>FindObjectsOfTypeAll</c> over every loaded object is a spike of
    /// its own. <c>perf_capture_report.py</c> prints it as section 5.
    /// </summary>
    [Serializable]
    public class MemoryCensus
    {
        [Serializable]
        public class TypeRow
        {
            public string type;
            public int count;
            public long mb;
            /// <summary>Of <see cref="count"/>, objects created at runtime rather than loaded from an asset file
            /// (editor only; in a development build there is no way to tell, and these stay 0).</summary>
            public int runtimeCount;
            public long runtimeMB;
        }

        public long monoUsedMB, monoHeapMB, gfxDriverMB;

        /// <summary>Minutes since the editor (or player) started: memory that only climbs is read against this.</summary>
        public double uptimeMin;

        /// <summary>
        /// Play sessions entered since scripts last reloaded. With domain reload off, statics live this long, so a
        /// leak that grows per Play session grows with this number, and recompiling scripts resets it.
        /// </summary>
        public int playSessionsSinceReload;

        public TypeRow[] types;

        /// <summary>Largest groups of runtime-created assets by type and name, "Mesh 'name' x count = N MB",
        /// descending (editor only).</summary>
        public string[] topRuntime;

        public float takenAt;

        public const int TopRuntimeCount = 10;

        static int s_playSessions;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void CountPlaySession() => s_playSessions++;

        static readonly Type[] Counted =
        {
            typeof(Mesh), typeof(Texture2D), typeof(RenderTexture), typeof(Texture3D), typeof(Cubemap),
            typeof(Material), typeof(AudioClip), typeof(AnimationClip), typeof(ScriptableObject), typeof(GameObject),
        };

        const long MB = 1024 * 1024;

        public static MemoryCensus Take()
        {
            var c = new MemoryCensus
            {
                takenAt = Time.unscaledTime,
                monoUsedMB = Profiler.GetMonoUsedSizeLong() / MB,
                monoHeapMB = Profiler.GetMonoHeapSizeLong() / MB,
                gfxDriverMB = Profiler.GetAllocatedMemoryForGraphicsDriver() / MB,
#if UNITY_EDITOR
                uptimeMin = UnityEditor.EditorApplication.timeSinceStartup / 60.0,
#else
                uptimeMin = Time.realtimeSinceStartupAsDouble / 60.0,
#endif
                playSessionsSinceReload = s_playSessions,
            };

            var rows = new List<TypeRow>(Counted.Length);
            var groups = new Dictionary<(string type, string name), (int count, long bytes)>(256);
            foreach (var type in Counted)
            {
                var row = new TypeRow { type = type.Name };
                long bytes = 0, runtimeBytes = 0;
                foreach (var o in Resources.FindObjectsOfTypeAll(type))
                {
                    if (!o) continue;
                    long size = Profiler.GetRuntimeMemorySizeLong(o);
                    row.count++;
                    bytes += size;
                    if (!IsRuntimeCreated(o)) continue;
                    row.runtimeCount++;
                    runtimeBytes += size;
                    if (type == typeof(GameObject) || type == typeof(ScriptableObject)) continue;
                    var key = (type.Name, o.name);
                    groups.TryGetValue(key, out var g);
                    groups[key] = (g.count + 1, g.bytes + size);
                }
                row.mb = bytes / MB;
                row.runtimeMB = runtimeBytes / MB;
                rows.Add(row);
            }
            c.types = rows.ToArray();

            var top = new List<KeyValuePair<(string type, string name), (int count, long bytes)>>(groups);
            top.Sort((a, b) => b.Value.bytes.CompareTo(a.Value.bytes));
            int n = Mathf.Min(TopRuntimeCount, top.Count);
            c.topRuntime = new string[n];
            for (int i = 0; i < n; i++)
            {
                var (type, name) = top[i].Key;
                var (count, bytes) = top[i].Value;
                c.topRuntime[i] = $"{type} '{(string.IsNullOrEmpty(name) ? "(unnamed)" : name)}' x{count} = {bytes / (double)MB:0.0} MB";
            }
            return c;
        }

        // A runtime-made asset has no file behind it. Scene objects (GameObjects in a loaded scene) count as runtime
        // too, which is right for the GameObject row's count and why its names are not grouped.
        static bool IsRuntimeCreated(UnityEngine.Object o)
        {
#if UNITY_EDITOR
            return !UnityEditor.EditorUtility.IsPersistent(o);
#else
            return false;
#endif
        }
    }
}
#endif
