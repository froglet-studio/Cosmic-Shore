using System;
using System.Collections.Generic;
using System.Diagnostics;

namespace CosmicShore.Render
{
    /// <summary>
    /// Where the renderer's CPU time goes, one frame split into sections that run one after another
    /// (the CPU twin of <see cref="GpuTimer"/>'s passes). The session report writes the averages as
    /// <c>cpu.renderSplitAvgMs</c>. A section's time is the time its GL calls took to return, so a
    /// call the driver blocks in (a buffer upload that waits, a swap) shows in the section that made it.
    /// Off until <see cref="Enabled"/> is set: a section change is then two timestamps.
    /// </summary>
    public static class RenderCpuSplit
    {
        public const int Textures = 0, Setup = 1, Sky = 2, Collect = 3, SceneSetup = 4, Opaque = 5, SceneCopy = 6,
            Transparent = 7, WorldText = 8, Injected = 9, Post = 10, Ui = 11, Present = 12, Count = 13;

        static readonly string[] s_names =
        {
            "textures", "setup", "sky", "collect", "sceneSetup", "opaque", "sceneCopy",
            "transparent", "worldText", "injected", "post", "ui", "present",
        };

        /// <summary>Parts measured inside a section (they are already in that section's time).</summary>
        public const int InstanceWrites = 0, Ribbons = 1, Particles = 2, Lines = 3, EntityHandOver = 4, EntityCull = 5,
            MeshUploads = 6, GraphBinds = 7, RendererWalk = 8, TransparentGroup = 9, TransparentSort = 10, Morphs = 11, DirtySlots = 12, UiText = 13, UiGraphics = 14, UiPopulate = 15, UiPush = 16, UiFlush = 17, UiCustom = 18, SubCount = 19;

        static readonly string[] s_subNames =
        {
            "instanceWrites", "collect.ribbons", "collect.particles", "collect.lines", "collect.entityHandOver",
            "collect.entityCull", "meshUploads", "graphBinds", "collect.rendererWalk", "transparent.group", "transparent.sort",
            "collect.morphs", "collect.dirtySlots", "ui.text", "ui.graphics",
            "ui.populate", "ui.push", "ui.flush", "ui.customSetup",
        };

        /// <summary>Per-frame counts.</summary>
        public const int OpaqueItems = 0, TransparentItems = 1, MeshesRebuilt = 2, VerticesRebuilt = 3, LiveRenderers = 4,
            RenderersTested = 5, Entities = 6, DirtyRenderers = 7, UiNodes = 8, UiGraphicsDrawn = 9, UiDraws = 10, CountCount = 11;

        static readonly string[] s_countNames =
        {
            "n.opaqueItems", "n.transparentItems", "n.meshesRebuilt", "n.verticesRebuilt", "n.liveRenderers", "n.renderersTested", "n.entities",
            "n.dirtyRenderers", "n.uiNodes", "n.uiGraphics", "n.uiDraws",
        };

        public static bool Enabled;

        static readonly long[] s_ticks = new long[Count];
        static readonly long[] s_sub = new long[SubCount];
        static long s_draws, s_instances;
        static readonly long[] s_counts = new long[CountCount];
        static long s_at;
        static int s_open = -1;
        static int s_frames;

        /// <summary>Closes the open section and opens <paramref name="section"/>.</summary>
        public static void Begin(int section)
        {
            if (!Enabled) return;
            long now = Stopwatch.GetTimestamp();
            if (s_open >= 0) s_ticks[s_open] += now - s_at;
            s_open = section;
            s_at = now;
        }

        /// <summary>Closes the frame. <paramref name="count"/> false drops it from the average's frame count (loading frames).</summary>
        public static void EndFrame(bool count)
        {
            if (!Enabled) return;
            long now = Stopwatch.GetTimestamp();
            if (s_open >= 0) s_ticks[s_open] += now - s_at;
            s_open = -1;
            if (count) s_frames++;
            else { Array.Clear(s_ticks); Array.Clear(s_sub); Array.Clear(s_counts); s_draws = s_instances = 0; }
        }

        /// <summary>Time of a part measured inside a section.</summary>
        public static void AddSub(int sub, long ticks) { if (Enabled) s_sub[sub] += ticks; }

        public static void AddCount(int which, long n) { if (Enabled) s_counts[which] += n; }

        /// <summary>The screen camera's draw calls and instances this frame.</summary>
        public static void AddDraws(int draws, int instances) { if (Enabled) { s_draws += draws; s_instances += instances; } }

        /// <summary>Average milliseconds per counted frame, by section; the dotted and trailing names are parts of sections; "draws" and "instances" are counts.</summary>
        public static Dictionary<string, double> Snapshot()
        {
            var d = new Dictionary<string, double>();
            if (s_frames == 0) return d;
            double k = 1000.0 / Stopwatch.Frequency / s_frames;
            for (int i = 0; i < Count; i++) d[s_names[i]] = Math.Round(s_ticks[i] * k, 3);
            for (int i = 0; i < SubCount; i++) d[s_subNames[i]] = Math.Round(s_sub[i] * k, 3);
            for (int i = 0; i < CountCount; i++) d[s_countNames[i]] = Math.Round((double)s_counts[i] / s_frames, 1);
            d["draws"] = Math.Round((double)s_draws / s_frames, 1);
            d["instances"] = Math.Round((double)s_instances / s_frames, 1);
            return d;
        }
    }
}
