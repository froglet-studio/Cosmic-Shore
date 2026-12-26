using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace CosmicShore.UI
{
    /// <summary>
    /// The UI theme the worn colour set gives (<see cref="ColorSetUITheme"/>), live in play: every
    /// <see cref="UITheme.Resolve"/> answers from it, and <see cref="Wear"/> repaints the UI already on screen
    /// (Shombith, 2026-11-09: the theme affects all UI, as on the analytics console and the Fleet Codex).
    ///
    /// <para>What a repaint reaches:</para>
    /// <list type="bullet">
    /// <item>the kit, which paints from tokens (<see cref="KitThemedGraphic"/>, <see cref="KitText"/>, every
    /// <see cref="KitSelectableBase"/>): asked to paint again;</item>
    /// <item>any other Graphic whose colour IS a theme token (a colour a generator or a person typed from the theme):
    /// its colour moves to the same token in the new theme, alpha kept;</item>
    /// <item>every other colour a canvas draws that the colour trace knows (<see cref="ColorTrace"/>, role ui: a
    /// Graphic's colour, a TextMesh Pro vertex gradient, a ColorTint selectable's colours, a shadow or outline, an
    /// input field's caret and selection): the worn set's value for it, alpha kept (Garrett, 2026-11-10: "no pixel
    /// anywhere should ever receive a color that can be traced somewhere but a colorset"). Pure white and black are
    /// the same in every set and never traced, so white art tints are never dyed;</item>
    /// <item>the sea lines (CosmicShore/UI/SeaLines): drawn with a run-time copy of their material in the set's Jade,
    /// Blue and Ruby rims. The material assets are never written.</item>
    /// </list>
    /// UI that appears later is born in the theme: the UI prefab assets in memory are painted where they live (as the
    /// world colour trace paints world prefabs; in the editor each change is put back when play ends), and the kit
    /// reads the live tokens on enable. For what comes from elsewhere, a root canvas whose hierarchy changed is swept
    /// again within a quarter of a second (<see cref="Tick"/>; the list of root canvases is refreshed once a second):
    /// what is new on it at once, what was already there a slice a frame. Every canvas of a newly loaded scene is swept
    /// whole. A view that paints from data takes the new theme at its next refresh,
    /// or listens to <see cref="Changed"/>.
    /// </summary>
    public static class UIThemeLive
    {
        /// <summary>Raised after the UI on screen is repainted in a new theme (or back in the authored one).</summary>
        public static event Action Changed;

        static ColorSetUITheme.Palette _live;       // null: the authored theme
        static ColorSetUITheme.Palette _authored;   // what prefabs and scenes were authored in

        static readonly Dictionary<Material, Material> SeaCopies = new();   // asset -> run-time copy
        static readonly HashSet<Material> SeaCopySet = new();
        static readonly Dictionary<int, int> CanvasCounts = new();           // root canvas id -> hierarchyCount
        static readonly Dictionary<int, float> CanvasSwept = new();          // root canvas id -> when it was last swept
        static readonly HashSet<int> CanvasDirty = new();                    // root canvases changed since their last sweep
        const float SweepEvery = 0.25f;   // a canvas whose hierarchy keeps changing is swept at most this often
        static readonly List<Canvas> RootCanvases = new(16);

        // What sweeps know of one root canvas. Two things are kept per component:
        //  - that it was seen at all: a component a sweep has not seen is NEW, and is painted in the sweep's own frame;
        //  - for a graphic, the colour and material the last paint left it with. A paint is a fixed point, so a graphic
        //    that still has both is skipped.
        // The components already seen are checked again over the next frames (ContinueSweeps): the menu's root canvas
        // holds thousands, closed windows included, and asking them all in the frame a toast or a card came was a 21-41
        // ms spike (editor captures, December 2026). Forgotten whenever the worn theme or the colour trace changes.
        sealed class CanvasRecord
        {
            public GameObject Root;
            public Dictionary<int, Settled> Seen = new(256);
            public readonly List<MonoBehaviour> Items = new(256);   // the last walk, kept while a recheck is under way
            public int Cursor;   // where in Items the next slice starts (the recheck is a ring)
            public int Left;     // how many of Items the recheck still has to visit
        }

        static readonly Dictionary<int, CanvasRecord> Records = new();   // root id -> record
        static readonly List<CanvasRecord> Rechecks = new(8);            // records with a recheck under way
        static readonly List<MonoBehaviour> Fresh = new(256);
        static readonly List<GameObject> RestartRoots = new(8);
        static readonly List<int> GoneRoots = new(8);
        static int _settledTraceVersion = int.MinValue;
        static ColorSetUITheme.Palette _settledPalette;

        const double RecheckBudgetSeconds = 0.001;   // main-thread time a frame gives to rechecks (one slice at least)
        const int SliceSize = 64;                    // components between two looks at the clock

        readonly struct Settled
        {
            readonly Color _color;
            readonly Material _material;
            readonly bool _painted;   // false: seen, never settled

            public Settled(Color color, Material material)
            {
                _color = color;
                _material = material;
                _painted = true;
            }

            public bool Is(Color color, Material material) =>
                _painted && ReferenceEquals(material, _material) &&
                color.r == _color.r && color.g == _color.g && color.b == _color.b && color.a == _color.a;
        }

        static readonly ProfilerMarker SweepMarker = new("UIThemeLive.Sweep");
        static readonly ProfilerMarker RecheckMarker = new("UIThemeLive.Recheck");
        static readonly ProfilerMarker CollectMarker = new("UIThemeLive.Sweep.Collect");
        static readonly ProfilerMarker ColoursMarker = new("UIThemeLive.Sweep.Colours");
        static readonly ProfilerMarker KitMarker = new("UIThemeLive.Sweep.Kit");
        static float _nextTick;
        static bool _sceneHooked;
        static int _prefabPaintFrame;            // 0: none pending; else the frame the prefab assets are painted on
        const int PrefabPaintDelayFrames = 2;    // out of the scene load's own frame and the first one after it

        static readonly int LineColorId = Shader.PropertyToID("_LineColor");
        static readonly int LineColorMidId = Shader.PropertyToID("_LineColorMid");
        static readonly int LineColorEndId = Shader.PropertyToID("_LineColorEnd");
        static readonly int GlowColorId = Shader.PropertyToID("_GlowColor");

        // The tokens a raw colour is matched against: every token, each the worn set's own (TracedColors ui-token ids).
        static readonly UIColorToken[] Swapped =
        {
            UIColorToken.TextLight, UIColorToken.TextInactive, UIColorToken.InactiveLight, UIColorToken.SurfaceBlack,
            UIColorToken.SurfaceVeryDark, UIColorToken.SurfaceDark, UIColorToken.SurfaceLight, UIColorToken.NeutralLightest,
            UIColorToken.Cta, UIColorToken.Danger, UIColorToken.ControlActive, UIColorToken.Purchase, UIColorToken.Selection,
            UIColorToken.Tooltip, UIColorToken.ElementCharge, UIColorToken.ElementMass, UIColorToken.ElementSpace,
            UIColorToken.ElementTime,
        };

        /// <summary>Half a step of an 8-bit channel: a typed token and its float in a YAML file are the same colour.</summary>
        const float Tolerance = 0.6f / 255f;

        public static bool IsLive => _live != null;

        /// <summary>How many graphics the last canvas sweep painted, its recheck so far included (the rest it skipped as
        /// settled). For tests and Profiler reading.</summary>
        public static int LastSweepPainted { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _live = null;
            _authored = null;
            SeaCopies.Clear();
            SeaCopySet.Clear();
            CanvasCounts.Clear();
            CanvasSwept.Clear();
            CanvasDirty.Clear();
            RootCanvases.Clear();
            ForgetSettled();
            _nextTick = 0f;
            _prefabPaintFrame = 0;
            Changed = null;
        }

        /// <summary>The live colour of <paramref name="token"/>, if a colour set's theme is worn.</summary>
        public static bool TryGet(UIColorToken token, out Color color)
        {
            int i = (int)token;
            if (_live != null && i >= 0 && i < _live.Tokens.Length)
            {
                color = _live.Tokens[i];
                return true;
            }
            color = default;
            return false;
        }

        /// <summary>
        /// Wears <paramref name="palette"/> (null: back to the authored theme) and repaints the UI on screen.
        /// <paramref name="authoredTheme"/> is the theme the prefabs were authored in, what a raw colour is matched to.
        /// </summary>
        public static void Wear(ColorSetUITheme.Palette palette, UIThemeSO authoredTheme)
        {
            _authored ??= ColorSetUITheme.Authored(authoredTheme);
            var previous = _live ?? _authored;
            _live = palette;
            if (!_sceneHooked && palette != null)
            {
                SceneManager.sceneLoaded += OnSceneLoaded;
                _sceneHooked = true;
            }
            // Only in play: in the editor's edit mode (a test) a repaint would write into the open scenes.
            if (Application.isPlaying) RepaintAll(previous);
            Changed?.Invoke();
        }

        /// <summary>Back to the authored theme (the theme manager going). Repaints what is still on screen.</summary>
        public static void Clear()
        {
            if (_live == null) return;
            Wear(null, null);
            if (_sceneHooked) SceneManager.sceneLoaded -= OnSceneLoaded;
            _sceneHooked = false;
        }

        // A scene load repaints only that scene's canvases, and the prefab assets two frames later (B45,
        // Docs/PartySystem/BUGS.md). It used to repaint everything loaded inside the load's own frame: eleven
        // FindObjects passes, each walking every MonoBehaviour alive, so with a match's 50,000-70,000 prisms it cost
        // 0.85-2.3 s of a frame that Relay drops a host for at 10 s. What was loaded before this scene is already in
        // the theme; the scene's own UI is painted here, before it draws.
        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (_live == null || !Application.isPlaying) return;
            foreach (var canvas in Object.FindObjectsByType<Canvas>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                if (canvas.gameObject.scene != scene || !IsTopCanvas(canvas)) continue;
                SweepCanvas(canvas.gameObject, _live);
                CanvasCounts[canvas.GetInstanceID()] = canvas.transform.hierarchyCount;
            }
            // The UI prefab assets this scene brought into memory: painted out of the load's frame, so rows built from
            // them are born in the theme. A row built before then is caught by the canvas sweep (Tick).
            _prefabPaintFrame = Time.frameCount + PrefabPaintDelayFrames;
            _nextTick = 0f;   // the root canvas list is read again on the next Tick
        }

        // A canvas with no canvas above it (inactive ones included, which isRootCanvas does not answer for).
        static bool IsTopCanvas(Canvas canvas)
        {
            var parent = canvas.transform.parent;
            return !parent || !parent.GetComponentInParent<Canvas>(true);
        }

        /// <summary>
        /// Every frame (ThemeManager.Update), sweeps again each root canvas whose hierarchy grew or shrank since the last
        /// sweep: rows, cards and windows instantiated from prefabs authored in the base theme, repainted within a quarter
        /// of a second (a canvas is swept at most that often, so a HUD that changes every frame costs four sweeps a
        /// second). What the canvas already held is checked again over the frames that follow. Cheap otherwise: an int compare per root canvas; the list of root canvases is refreshed once a
        /// second (unscaled), so a brand-new root canvas waits at most that long.
        /// </summary>
        public static void Tick(float unscaledTime)
        {
            if (_live == null || !Application.isPlaying) return;
            if (_prefabPaintFrame > 0 && Time.frameCount >= _prefabPaintFrame)
            {
                _prefabPaintFrame = 0;
                PaintPrefabAssets(_live);
            }
            if (unscaledTime >= _nextTick)
            {
                _nextTick = unscaledTime + 1f;
                RootCanvases.Clear();
                foreach (var canvas in Object.FindObjectsByType<Canvas>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
                    if (canvas.isRootCanvas) RootCanvases.Add(canvas);
                ForgetGoneRoots();
            }
            bool swept = false;
            foreach (var canvas in RootCanvases)
            {
                if (!canvas) continue;
                int id = canvas.GetInstanceID(), count = canvas.transform.hierarchyCount;
                // Every change of the count marks the canvas, so a change seen while it waits out its SweepEvery is
                // still swept when the wait ends, even if the count has come back to the last one by then (a toast
                // gone and another come).
                if (!CanvasCounts.TryGetValue(id, out var was) || was != count)
                {
                    CanvasCounts[id] = count;
                    CanvasDirty.Add(id);
                }
                if (!CanvasDirty.Contains(id)) continue;
                // A HUD whose rows come and go every frame is swept at most SweepEvery seconds apart.
                if (CanvasSwept.TryGetValue(id, out var at) && unscaledTime - at < SweepEvery) continue;
                CanvasDirty.Remove(id);
                CanvasSwept[id] = unscaledTime;
                SweepChanged(canvas.gameObject);
                swept = true;
            }
            if (!swept) ContinueSweeps(RecheckBudgetSeconds);   // never on top of a sweep's own frame
        }

        /// <summary>
        /// Sweeps <paramref name="root"/> and everything under it into the worn theme now, all of it in this call: every colour a canvas draws, then the kit asked to paint. Nothing when
        /// no colour set's theme is worn. A second sweep of an unchanged root changes nothing and skips every graphic
        /// the first one settled.
        /// </summary>
        public static void Sweep(GameObject root)
        {
            if (_live == null || !root) return;
            SweepCanvas(root, _live);
        }

        /// <summary>
        /// What <see cref="Tick"/> does for a root canvas whose hierarchy changed: paints what is new under
        /// <paramref name="root"/> now, and leaves what earlier sweeps have seen to <see cref="ContinueSweeps"/>.
        /// </summary>
        public static void SweepChanged(GameObject root)
        {
            if (_live == null || !root) return;
            using var _ = SweepMarker.Auto();
            var record = Collect(root);
            PaintRange(Fresh, 0, Fresh.Count, record, _live);
            // All of it was new (a first sweep): nothing is left to check.
            bool all = Fresh.Count == record.Items.Count;
            Fresh.Clear();
            if (all)
            {
                StopRecheck(record);
                return;
            }
            // The ring goes on from where the last recheck stood, so a canvas that changes all the time is still
            // checked to its end. The list may have moved under the cursor: start on a whole control.
            record.Left = record.Items.Count;
            record.Cursor = GroupStart(record.Items, record.Cursor);
            if (!Rechecks.Contains(record)) Rechecks.Add(record);
        }

        /// <summary>Goes on checking what changed canvases already held, for about <paramref name="budgetSeconds"/> (one
        /// slice at least). True while there is more to check.</summary>
        public static bool ContinueSweeps(double budgetSeconds)
        {
            if (_live == null || Rechecks.Count == 0) return false;
            if (IsRecordStale())
            {
                // The theme or the trace changed under the recheck: what was seen no longer counts, so start again.
                RestartRoots.Clear();
                foreach (var r in Rechecks) RestartRoots.Add(r.Root);
                ForgetSettled();
                foreach (var root in RestartRoots) SweepChanged(root);
                RestartRoots.Clear();
                return Rechecks.Count > 0;
            }

            using var _ = RecheckMarker.Auto();
            double until = Time.realtimeSinceStartupAsDouble + budgetSeconds;
            do
            {
                var record = Rechecks[0];
                if (record.Root) RecheckSlice(record);
                else record.Left = 0;
                if (record.Left <= 0) StopRecheck(record);
            } while (Rechecks.Count > 0 && Time.realtimeSinceStartupAsDouble < until);

            if (Rechecks.Count > 1)
            {
                // Canvases take turns, so a large one does not hold up the rest.
                var first = Rechecks[0];
                Rechecks.RemoveAt(0);
                Rechecks.Add(first);
            }
            return Rechecks.Count > 0;
        }

        static void StopRecheck(CanvasRecord record)
        {
            record.Items.Clear();   // holds no destroyed component between sweeps
            record.Left = 0;
            Rechecks.Remove(record);
        }

        static void RecheckSlice(CanvasRecord record)
        {
            var items = record.Items;
            int start = record.Cursor < items.Count ? record.Cursor : 0;
            int end = GroupEnd(items, start, Mathf.Min(start + Mathf.Min(SliceSize, record.Left), items.Count));
            PaintRange(items, start, end, record, _live);
            record.Left -= end - start;
            record.Cursor = end < items.Count ? end : 0;
        }

        // A slice never ends inside a control: a kit control paints the graphics under it after their own colours were
        // traced, and a kit text or themed graphic paints the graphic beside it, so each must be in one slice with them.
        static int GroupEnd(List<MonoBehaviour> items, int start, int end)
        {
            Transform control = null;
            for (int i = start; i < end; i++) control = Outermost(control, items[i]);
            while (end < items.Count)
            {
                var b = items[end];
                if (b && !(control && b.transform.IsChildOf(control)) && !SameObject(items[end - 1], b)) break;
                control = Outermost(control, b);
                end++;
            }
            return end;
        }

        // The first place at or after `at` that is not inside a control (see GroupEnd); 0 past the end.
        static int GroupStart(List<MonoBehaviour> items, int at)
        {
            if (at <= 0) return 0;
            for (; at < items.Count; at++)
            {
                var b = items[at];
                if (!b || SameObject(items[at - 1], b)) continue;
                var parent = b.transform.parent;
                if (!parent || !parent.GetComponentInParent<KitSelectableBase>(true)) return at;
            }
            return 0;
        }

        static Transform Outermost(Transform control, MonoBehaviour b) =>
            b is KitSelectableBase && b && !(control && b.transform.IsChildOf(control)) ? b.transform : control;

        static bool SameObject(MonoBehaviour a, MonoBehaviour b) => a && b && a.gameObject == b.gameObject;

        // All of `root`, in this call.
        static void SweepCanvas(GameObject root, ColorSetUITheme.Palette from)
        {
            using var _ = SweepMarker.Auto();
            var record = Collect(root);
            Fresh.Clear();
            PaintRange(record.Items, 0, record.Items.Count, record, from);
            StopRecheck(record);
        }

        // ONE walk of the hierarchy into the root's record, with the components no sweep had seen in Fresh.
        static CanvasRecord Collect(GameObject root)
        {
            if (IsRecordStale())
            {
                ForgetSettled();
                _settledTraceVersion = ColorTrace.Version;
                _settledPalette = _live;
            }
            int rootId = root.GetInstanceID();
            if (!Records.TryGetValue(rootId, out var record))
                Records[rootId] = record = new CanvasRecord { Root = root };

            using (CollectMarker.Auto())
            {
                var items = record.Items;
                items.Clear();
                root.GetComponentsInChildren(true, items);
                Fresh.Clear();
                foreach (var b in items)
                    if (b && record.Seen.TryAdd(b.GetInstanceID(), default)) Fresh.Add(b);
                if (record.Seen.Count > items.Count * 2 + 256) DropGone(record);
            }
            LastSweepPainted = 0;
            return record;
        }

        // Destroyed components leave their entry behind; dropped once they outnumber the living.
        static void DropGone(CanvasRecord record)
        {
            var living = new Dictionary<int, Settled>(record.Items.Count);
            foreach (var b in record.Items)
                if (b && record.Seen.TryGetValue(b.GetInstanceID(), out var settled)) living[b.GetInstanceID()] = settled;
            record.Seen = living;
        }

        static bool IsRecordStale() =>
            _settledTraceVersion != ColorTrace.Version || !ReferenceEquals(_settledPalette, _live);

        // Every colour of items[start..end) into the current theme (graphics, then the colours that are not Graphics),
        // then the kit asked to paint.
        static void PaintRange(List<MonoBehaviour> items, int start, int end, CanvasRecord record,
                               ColorSetUITheme.Palette from)
        {
            using (ColoursMarker.Auto())
            {
                // Each kind paints its own fields, so one pass in hierarchy order is the same as one pass per kind.
                for (int i = start; i < end; i++)
                {
                    switch (items[i])
                    {
                        case Graphic g: SwapUnlessSettled(g, from, record.Seen); break;
                        case TMP_InputField f: RetraceTint(f, from); RetraceInput(f, from); break;
                        case Selectable sel: RetraceTint(sel, from); break;
                        case Shadow sh: RetraceShadow(sh, from); break;
                    }
                }
            }

            // The kit, in the order it was always painted (a selectable last, so it wins over a themed graphic it owns).
            // Asked for life first: a component seen some frames ago may be gone.
            using (KitMarker.Auto())
            {
                for (int i = start; i < end; i++)
                    if (items[i] is KitThemedGraphic t && t) t.Apply();
                for (int i = start; i < end; i++)
                    if (items[i] is KitText t && t) t.Apply();
                for (int i = start; i < end; i++)
                    if (items[i] is KitSelectableBase s && s) s.RepaintTheme();
            }
        }

        // Swap, unless the graphic is still exactly what the last sweep of this canvas left it as (same palette, same
        // colour trace): a sweep is a fixed point, so it would change nothing. A text with a vertex gradient and a sea-lines
        // graphic are never settled (their gradient and their material's colours are not in the record).
        static void SwapUnlessSettled(Graphic g, ColorSetUITheme.Palette from, Dictionary<int, Settled> seen)
        {
            if (!g) return;
            int id = g.GetInstanceID();
            // Asked every time: a text that turned its gradient on since it was settled has colours the record never saw.
            bool gradient = g is TMP_Text text && text.enableVertexGradient;
            if (!gradient && seen.TryGetValue(id, out var settled) && settled.Is(g.color, MaterialOf(g))) return;
            LastSweepPainted++;
            Swap(g, from);
            seen[id] = default;
            if (gradient) return;
            var m = MaterialOf(g);
            if (m && (SeaCopySet.Contains(m) || m.HasProperty(LineColorId))) return;
            seen[id] = new Settled(g.color, m);
        }

        // A TMP sub-mesh's `material` getter clones its shared material (see SwapSea); its shared material is the read.
        static Material MaterialOf(Graphic g) => g is TMP_SubMeshUI subMesh ? subMesh.sharedMaterial : g.material;

        // The records of root canvases that were destroyed (a scene unloaded, a window's own canvas gone): without this
        // each one's few thousand entries stayed until the next theme change. Run with the once-a-second root refresh.
        static void ForgetGoneRoots()
        {
            GoneRoots.Clear();
            foreach (var pair in Records)
                if (!pair.Value.Root) GoneRoots.Add(pair.Key);
            foreach (var id in GoneRoots)
            {
                StopRecheck(Records[id]);
                Records.Remove(id);
            }
        }

        static void ForgetSettled()
        {
            Records.Clear();
            Rechecks.Clear();
            _settledTraceVersion = int.MinValue;
            _settledPalette = null;
        }

        static void RepaintAll(ColorSetUITheme.Palette previous)
        {
            ForgetSettled();
            foreach (var g in Object.FindObjectsByType<Graphic>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                Swap(g, previous);
            foreach (var sel in Object.FindObjectsByType<Selectable>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                RetraceTint(sel, previous);
            foreach (var sh in Object.FindObjectsByType<Shadow>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                RetraceShadow(sh, previous);
            foreach (var f in Object.FindObjectsByType<TMP_InputField>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                RetraceInput(f, previous);
            PaintPrefabAssets(previous);
            RepaintKit();
            CanvasCounts.Clear();
            CanvasDirty.Clear();
            RootCanvases.Clear();
            foreach (var canvas in Object.FindObjectsByType<Canvas>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (!canvas.isRootCanvas) continue;
                RootCanvases.Add(canvas);
                CanvasCounts[canvas.GetInstanceID()] = canvas.transform.hierarchyCount;
            }
        }

        // ------------------------------------------------------------------ UI prefab assets in memory
        // Painted where they live, so the rows, cards and windows instantiated from them are born in the theme (a list
        // rebuilt with as many rows as it had never changes its canvas's count, so the sweep alone would miss it). The
        // same colours as on screen: a Graphic's, a vertex gradient, a ColorTint selectable's, a shadow's, an input
        // field's. Never the sea lines' material: a prefab asset never takes a run-time copy. In the editor every change
        // is recorded and put back when play ends (WorldColorTrace.RecordAssetChange).

        // ONE pass over everything in memory (every kind painted here is a UIBehaviour): each FindObjectsOfTypeAll walks
        // every MonoBehaviour loaded, prisms included, so four passes cost four times one.
        static void PaintPrefabAssets(ColorSetUITheme.Palette from)
        {
            if (WorldColorTrace.IsStopped) return;   // play is ending: the editor has put the assets back
            foreach (var b in Resources.FindObjectsOfTypeAll<UIBehaviour>())
            {
                switch (b)
                {
                    case Graphic g: PaintPrefabGraphic(g, from); break;
                    case TMP_InputField f: PaintPrefabTint(f, from); PaintPrefabInput(f, from); break;
                    case Selectable sel: PaintPrefabTint(sel, from); break;
                    case Shadow sh: PaintPrefabShadow(sh, from); break;
                }
            }
        }

        static void PaintPrefabGraphic(Graphic g, ColorSetUITheme.Palette from)
        {
            if (!IsPrefabAsset(g)) return;
            var was = g.color;
            var to = Retraced(was, from);
            if (!Same(was, to))
            {
                bool records = WorldColorTrace.RecordsAsset(g);
                g.color = to;
                if (records) RecordGraphic(g, was, to);
            }
            if (g is TMP_Text text && text.enableVertexGradient)
            {
                var v = text.colorGradient;
                var w = new VertexGradient(Retraced(v.topLeft, from), Retraced(v.topRight, from),
                                           Retraced(v.bottomLeft, from), Retraced(v.bottomRight, from));
                if (!SameGradient(v, w))
                {
                    bool records = WorldColorTrace.RecordsAsset(text);
                    text.colorGradient = w;
                    if (records) RecordGradient(text, v, w);
                }
            }
        }

        static void PaintPrefabTint(Selectable sel, ColorSetUITheme.Palette from)
        {
            if (sel is KitSelectableBase || sel.transition != Selectable.Transition.ColorTint || !IsPrefabAsset(sel)) return;
            var b = sel.colors;
            var to = b;
            to.normalColor = Retraced(b.normalColor, from);
            to.highlightedColor = Retraced(b.highlightedColor, from);
            to.pressedColor = Retraced(b.pressedColor, from);
            to.selectedColor = Retraced(b.selectedColor, from);
            to.disabledColor = Retraced(b.disabledColor, from);
            if (to == b) return;
            bool records = WorldColorTrace.RecordsAsset(sel);
            sel.colors = to;
            if (records) RecordTint(sel, b, to);
        }

        static void PaintPrefabShadow(Shadow sh, ColorSetUITheme.Palette from)
        {
            if (!IsPrefabAsset(sh)) return;
            var was = sh.effectColor;
            var to = Retraced(was, from);
            if (Same(was, to)) return;
            bool records = WorldColorTrace.RecordsAsset(sh);
            sh.effectColor = to;
            if (records) RecordShadow(sh, was, to);
        }

        static void PaintPrefabInput(TMP_InputField f, ColorSetUITheme.Palette from)
        {
            if (!IsPrefabAsset(f)) return;
            var caret = f.caretColor;
            var caretTo = Retraced(caret, from);
            var sel = f.selectionColor;
            var selTo = Retraced(sel, from);
            if (Same(caret, caretTo) && Same(sel, selTo)) return;
            bool records = WorldColorTrace.RecordsAsset(f);
            f.caretColor = caretTo;
            f.selectionColor = selTo;
            if (records) RecordInput(f, caret, caretTo, sel, selTo);
        }

        // A component of a prefab asset (not in any scene): in the editor, what lives in an asset file.
        static bool IsPrefabAsset(Component c) =>
            c && (WorldColorTrace.Editor != null ? WorldColorTrace.RecordsAsset(c) : !c.gameObject.scene.IsValid());

        static bool SameGradient(VertexGradient a, VertexGradient b) =>
            a.topLeft == b.topLeft && a.topRight == b.topRight && a.bottomLeft == b.bottomLeft && a.bottomRight == b.bottomRight;

        static bool Exact(Color a, Color b) =>
            Mathf.Abs(a.r - b.r) < 1e-6f && Mathf.Abs(a.g - b.g) < 1e-6f && Mathf.Abs(a.b - b.b) < 1e-6f && Mathf.Abs(a.a - b.a) < 1e-6f;

        // The closures live here, made only when the editor records a change (never in a player).
        static void RecordGraphic(Graphic g, Color was, Color painted) =>
            WorldColorTrace.RecordAssetChange(g, 1, was, painted, () => g.color, v => g.color = v, Exact);

        static void RecordGradient(TMP_Text t, VertexGradient was, VertexGradient painted) =>
            WorldColorTrace.RecordAssetChange(t, 2, was, painted, () => t.colorGradient, v => t.colorGradient = v, SameGradient);

        static void RecordTint(Selectable s, ColorBlock was, ColorBlock painted) =>
            WorldColorTrace.RecordAssetChange(s, 1, was, painted, () => s.colors, v => s.colors = v, (a, b) => a == b);

        static void RecordShadow(Shadow sh, Color was, Color painted) =>
            WorldColorTrace.RecordAssetChange(sh, 1, was, painted, () => sh.effectColor, v => sh.effectColor = v, Exact);

        static void RecordInput(TMP_InputField f, Color caret, Color caretTo, Color sel, Color selTo)
        {
            WorldColorTrace.RecordAssetChange(f, 1, caret, caretTo, () => f.caretColor, v => f.caretColor = v, Exact);
            WorldColorTrace.RecordAssetChange(f, 2, sel, selTo, () => f.selectionColor, v => f.selectionColor = v, Exact);
        }

        // The kit paints from tokens: ask everything loaded to paint again (a canvas sweep asks its own, SweepCanvas).
        static void RepaintKit()
        {
            foreach (var t in Object.FindObjectsByType<KitThemedGraphic>(FindObjectsInactive.Include, FindObjectsSortMode.None)) t.Apply();
            foreach (var t in Object.FindObjectsByType<KitText>(FindObjectsInactive.Include, FindObjectsSortMode.None)) t.Apply();
            foreach (var s in Object.FindObjectsByType<KitSelectableBase>(FindObjectsInactive.Include, FindObjectsSortMode.None)) s.RepaintTheme();
        }

        /// <summary>
        /// One graphic into the current theme: its colour, when it is a token of <paramref name="from"/> or of the
        /// authored theme, becomes that token now (alpha kept); a sea-lines material becomes its painted copy.
        /// </summary>
        static void Swap(Graphic g, ColorSetUITheme.Palette from)
        {
            if (!g) return;
            var now = _live ?? _authored;
            var c = g.color;
            if (TokenOf(c, from, out var token) || TokenOf(c, _authored, out token))
            {
                var to = now.Tokens[(int)token];
                if (!Same(c, to)) g.color = new Color(to.r, to.g, to.b, c.a);
            }
            else if (ColorTrace.TryRetrace(ColorTrace.Ui, c, out var traced) && !Same(c, traced))
            {
                g.color = traced;
            }
            if (g is TMP_Text text && text.enableVertexGradient) RetraceGradient(text, from);
            SwapSea(g);
        }

        // A colour into the current theme: a token of `from` or of the authored theme becomes that token now, any other
        // colour the trace knows becomes the worn set's value for it, alpha kept; anything else is itself.
        static Color Retraced(Color c, ColorSetUITheme.Palette from)
        {
            if (TokenOf(c, from, out var token) || TokenOf(c, _authored, out token))
            {
                var to = (_live ?? _authored).Tokens[(int)token];
                return new Color(to.r, to.g, to.b, c.a);
            }
            return ColorTrace.Retrace(ColorTrace.Ui, c);
        }

        static void RetraceGradient(TMP_Text text, ColorSetUITheme.Palette from)
        {
            var v = text.colorGradient;
            var to = new VertexGradient(Retraced(v.topLeft, from), Retraced(v.topRight, from),
                                        Retraced(v.bottomLeft, from), Retraced(v.bottomRight, from));
            if (to.topLeft != v.topLeft || to.topRight != v.topRight || to.bottomLeft != v.bottomLeft || to.bottomRight != v.bottomRight)
                text.colorGradient = to;
        }

        // A ColorTint selectable's five colours (the kit's selectables paint their own graphics and use no tint).
        static void RetraceTint(Selectable sel, ColorSetUITheme.Palette from)
        {
            if (!sel || sel is KitSelectableBase || sel.transition != Selectable.Transition.ColorTint) return;
            var b = sel.colors;
            var to = b;
            to.normalColor = Retraced(b.normalColor, from);
            to.highlightedColor = Retraced(b.highlightedColor, from);
            to.pressedColor = Retraced(b.pressedColor, from);
            to.selectedColor = Retraced(b.selectedColor, from);
            to.disabledColor = Retraced(b.disabledColor, from);
            if (to != b) sel.colors = to;
        }

        static void RetraceShadow(Shadow sh, ColorSetUITheme.Palette from)
        {
            if (!sh) return;
            var to = Retraced(sh.effectColor, from);
            if (!Same(to, sh.effectColor)) sh.effectColor = to;
        }

        static void RetraceInput(TMP_InputField f, ColorSetUITheme.Palette from)
        {
            if (!f) return;
            var caret = Retraced(f.caretColor, from);
            if (!Same(caret, f.caretColor)) f.caretColor = caret;
            var sel = Retraced(f.selectionColor, from);
            if (!Same(sel, f.selectionColor)) f.selectionColor = sel;
        }

        public static bool TokenOf(Color c, ColorSetUITheme.Palette palette, out UIColorToken token)
        {
            token = default;
            if (palette == null) return false;
            foreach (var t in Swapped)
                if (Same(c, palette.Tokens[(int)t]))
                {
                    token = t;
                    return true;
                }
            return false;
        }

        static bool Same(Color a, Color b) =>
            Mathf.Abs(a.r - b.r) <= Tolerance && Mathf.Abs(a.g - b.g) <= Tolerance && Mathf.Abs(a.b - b.b) <= Tolerance;

        static void SwapSea(Graphic g)
        {
            // A TMP sub-mesh's `material` getter is not a read: it clones the sub-mesh's shared material on the
            // spot (one more material instance per sweep), and throws when that shared material was destroyed
            // with the font fallback it came from. Its shared material answers the same question.
            var m = g is TMP_SubMeshUI subMesh ? subMesh.sharedMaterial : g.material;
            if (!m || !m.HasProperty(LineColorId) || !m.HasProperty(LineColorMidId) || !m.HasProperty(LineColorEndId)) return;
            bool isCopy = SeaCopySet.Contains(m);
            if (_live == null)
            {
                // Back to the authored theme: the asset again.
                if (!isCopy) return;
                foreach (var pair in SeaCopies)
                    if (pair.Value == m) { g.material = pair.Key; break; }
                return;
            }
            if (!isCopy)
            {
                if (!SeaCopies.TryGetValue(m, out var copy) || !copy)
                {
                    copy = new Material(m) { name = m.name + " (colour set)" };
                    SeaCopies[m] = copy;
                    SeaCopySet.Add(copy);
                }
                g.material = copy;
                m = copy;
            }
            m.SetColor(LineColorId, Opaque(_live.SeaLine, m.GetColor(LineColorId).a));
            m.SetColor(LineColorMidId, Opaque(_live.SeaMid, m.GetColor(LineColorMidId).a));
            m.SetColor(LineColorEndId, Opaque(_live.SeaEnd, m.GetColor(LineColorEndId).a));
            if (m.HasProperty(GlowColorId)) m.SetColor(GlowColorId, Opaque(_live.SeaGlow, m.GetColor(GlowColorId).a));
        }

        static Color Opaque(Color c, float alpha) => new Color(c.r, c.g, c.b, alpha);
    }
}
