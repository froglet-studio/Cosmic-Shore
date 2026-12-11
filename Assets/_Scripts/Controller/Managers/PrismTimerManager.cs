using UnityEngine;
using UnityEngine.SceneManagement;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Utility;
using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Centralized timer manager that replaces per-object coroutines for timed
    /// prism state changes (shield activation/deactivation with duration).
    ///
    /// Instead of each PrismStateManager allocating a coroutine on the heap,
    /// all timers are stored in two min-heaps on their end time, and a frame only
    /// touches what is due (see the heap section below). At 500 prisms
    /// with active shields, this eliminates ~500 coroutine scheduler entries and
    /// their associated heap allocations.
    ///
    /// This is also the stepping stone toward full ECS migration, where
    /// ShieldTimer (IEnableableComponent) replaces this manager entirely.
    /// </summary>
    public class PrismTimerManager : Singleton<PrismTimerManager>
    {
        // Teardown guard. Death cascades that run from OnDisable/OnDestroy while a scene is
        // closing (a Spindle evaporating, a prism exploding) reach EnsureInstance after this
        // manager is already gone; auto-creating one then leaks a [PrismTimerManager] into the
        // closing scene ("Some objects were not cleaned up when closing the scene"). So no
        // auto-create from play-mode exit / quit, nor between this manager being destroyed with
        // its scene and that scene finishing its unload. Same shape as PrismEffectsManager's.
        private static bool _isQuitting;
        private static bool _sceneClosing;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _isQuitting = false;
            _sceneClosing = false;
            // Application.quitting also fires on editor play-mode exit, and needs no live
            // instance (unlike OnApplicationQuit).
            Application.quitting -= HandleQuitting;
            Application.quitting += HandleQuitting;
            SceneManager.sceneUnloaded -= HandleSceneUnloaded;
            SceneManager.sceneUnloaded += HandleSceneUnloaded;
        }

        static void HandleQuitting() => _isQuitting = true;
        static void HandleSceneUnloaded(Scene _) => _sceneClosing = false;

        static bool IsTearingDown =>
            _isQuitting || _sceneClosing || ApplicationLifecycleManager.IsQuitting;

        /// <summary>
        /// Ensures a PrismTimerManager instance exists. If none was placed in the scene,
        /// creates one automatically so timed shield operations don't silently fail.
        /// Returns null during teardown (play-mode exit / quit / the manager's scene
        /// unloading) instead of spawning a GameObject into a closing scene - callers
        /// must null-check (<c>EnsureInstance()?.ScheduleAction(...)</c>).
        /// </summary>
        public static PrismTimerManager EnsureInstance()
        {
            if (Instance != null) return Instance;
            if (IsTearingDown) return null;

            var go = new GameObject("[PrismTimerManager]");
            go.AddComponent<PrismTimerManager>();
            CSDebug.LogVerbose(CSLogChannel.PrismRuntime, "[PrismTimerManager] Created on first use.");
            return Instance;
        }

        // ------------------------------------------------------------------
        // Both timer kinds are min-heaps on their end time (perf hunt 2026-12-01). The
        // frame cost is O(due · log n), not O(pending): the old flat lists walked every
        // pending owner (every trail prism's settle, every death effect's 7.5 s window)
        // and compared Unity objects for each one, every frame, with nothing due.
        //
        // Cancellation is O(1) and lazy. Each owner/target holds a stamp drawn from one
        // monotonic counter; every heap entry carries the stamp it was scheduled under.
        // Cancel drops the owner's stamp, so its entries are stale and are skipped when
        // they surface. A later schedule draws a NEW stamp, so an old entry can never be
        // mistaken for a live one. Kept from the flat lists: an entry fires on the first
        // Update with Time.time >= its end, a destroyed owner's callbacks never run, and
        // callbacks run after the scan so they may schedule/cancel.
        //
        // ORDER within one frame does not follow the heap. What the flat lists defined is
        // restored after the scan, whatever the end times: due shields run newest schedule
        // first, and one owner's due actions run together, newest schedule first. The order
        // BETWEEN owners was the old dictionary's and cannot be reproduced: owners now run in
        // the order their first due action leaves the heap, so it can differ from before.
        //
        // Counts and memory can include entries that are not due yet: a destroyed owner's
        // actions stay until their end time, a destroyed target's shield timer until its end
        // time or a cancel, and a cancelled entry keeps its slot until it surfaces or the heap
        // compacts. (The flat lists dropped a destroyed owner's entries on the next Update.)
        // ------------------------------------------------------------------

        static readonly Unity.Profiling.ProfilerMarker s_updateMarker = new("PrismTimer.Update");

        struct HeapEntry
        {
            public float EndTime;
            public long Seq;      // schedule order: breaks heap ties, and orders what is due (see above)
            public long Stamp;    // the owner's stamp at schedule time
            public int Payload;   // index into the payload table (scheduled actions) or -1
        }

        static bool Before(in HeapEntry a, in HeapEntry b) =>
            a.EndTime < b.EndTime || (a.EndTime == b.EndTime && a.Seq < b.Seq);

        static void HeapPush(List<HeapEntry> heap, HeapEntry e)
        {
            heap.Add(e);
            int i = heap.Count - 1;
            while (i > 0)
            {
                int parent = (i - 1) >> 1;
                if (!Before(e, heap[parent])) break;
                heap[i] = heap[parent];
                i = parent;
            }
            heap[i] = e;
        }

        static HeapEntry HeapPop(List<HeapEntry> heap)
        {
            var top = heap[0];
            int last = heap.Count - 1;
            var moved = heap[last];
            heap.RemoveAt(last);
            if (last == 0) return top;
            int i = 0;
            while (true)
            {
                int l = 2 * i + 1;
                if (l >= last) break;
                int r = l + 1;
                int c = r < last && Before(heap[r], heap[l]) ? r : l;
                if (!Before(heap[c], moved)) break;
                heap[i] = heap[c];
                i = c;
            }
            heap[i] = moved;
            return top;
        }

        static void HeapRebuild(List<HeapEntry> heap)
        {
            for (int start = (heap.Count >> 1) - 1; start >= 0; start--)
            {
                var e = heap[start];
                int i = start;
                int n = heap.Count;
                while (true)
                {
                    int l = 2 * i + 1;
                    if (l >= n) break;
                    int r = l + 1;
                    int c = r < n && Before(heap[r], heap[l]) ? r : l;
                    if (!Before(heap[c], e)) break;
                    heap[i] = heap[c];
                    i = c;
                }
                heap[i] = e;
            }
        }

        /// <summary>
        /// Time.time + delay. A NaN end time becomes +infinity: that timer still never fires, as in the
        /// flat lists. Left as NaN it could reach the heap's root, where every comparison is false and
        /// nothing queued behind it would run.
        /// </summary>
        static float EndTimeAfter(float delay)
        {
            float end = Time.time + delay;
            return float.IsNaN(end) ? float.PositiveInfinity : end;
        }

        long _nextStamp = 1;
        long _nextSeq;

        // ------------------------------------------------------------------
        // Timed shield deactivation: at most one live timer per target (a schedule
        // cancels the previous one, as before).
        // ------------------------------------------------------------------

        private readonly List<HeapEntry> shieldHeap = new(64);
        private readonly List<PrismStateManager> shieldTargets = new(64);   // payload table, parallel to free list
        private readonly Stack<int> shieldFree = new(64);
        private readonly Dictionary<PrismStateManager, long> shieldStamp = new(64);
        private readonly List<PrismStateManager> completionTargets = new(16);
        private readonly List<DueShield> dueShields = new(16);

        struct DueShield
        {
            public PrismStateManager Target;
            public long Seq;
        }

        static readonly Comparison<DueShield> s_newestShieldFirst = (a, b) => b.Seq.CompareTo(a.Seq);

        // ------------------------------------------------------------------
        // Generalized scheduled actions — the clock-material law's touchpoint 3
        // (Docs/PRISM_ANIMATION.md §1: the end-state swap runs at an
        // analytically-known time, never discovered by per-frame progress
        // polling). One delegate per animation EVENT (bounded churn), not per frame.
        // ------------------------------------------------------------------

        struct ActionPayload
        {
            public UnityEngine.Object Owner;
            public Action Callback;
            public Action<UnityEngine.Object, float> ArgCallback;
            public float Arg;
        }

        struct OwnerRecord
        {
            public long Stamp;
            public int Live;
        }

        struct DueAction
        {
            public ActionPayload Payload;
            public long Seq;
            public int Group;     // the owner's place among the owners due this frame
        }

        // A total order (Seq is unique), so an unstable sort still gives one answer.
        static readonly Comparison<DueAction> s_byOwnerThenNewest = (a, b) =>
            a.Group != b.Group ? a.Group.CompareTo(b.Group) : b.Seq.CompareTo(a.Seq);

        private readonly List<HeapEntry> actionHeap = new(256);
        private readonly List<ActionPayload> actionPayloads = new(256);
        private readonly Stack<int> actionFree = new(256);
        private readonly Dictionary<UnityEngine.Object, OwnerRecord> ownerRecords = new(256);
        private readonly List<DueAction> dueActions = new(16);
        private readonly Dictionary<UnityEngine.Object, int> dueGroups = new(16);   // owner -> its group this frame
        int scheduledActionCount;
        int staleActionEntries;
        int staleShieldEntries;

        /// <summary>Scheduled actions neither cancelled nor fired - telemetry and tests. A destroyed
        /// owner's actions still count until they are due.</summary>
        public int ScheduledActionCount => scheduledActionCount;

        /// <summary>Timed shield deactivations neither cancelled nor fired - telemetry and tests. A
        /// destroyed target's timer still counts until it is due or cancelled.</summary>
        public int ShieldTimerCount => shieldStamp.Count;

        /// <summary>
        /// Schedule <paramref name="callback"/> to run once at Time.time + delay —
        /// the settle swap of a clock-material animation (swap to the end-state
        /// material/mesh, clear stamps, fire completion side effects). The owner
        /// keys cancellation and suppresses the callback if destroyed first.
        /// Does NOT deduplicate per owner (an owner may legitimately await several
        /// swaps); pair every schedule with <see cref="CancelScheduledActions"/> in
        /// the owner's OnDisable/pool-return path.
        /// </summary>
        public void ScheduleAction(UnityEngine.Object owner, float delay, Action callback)
        {
            if (owner == null || callback == null) return;
            Enqueue(owner, delay, new ActionPayload { Owner = owner, Callback = callback });
        }

        /// <summary>
        /// The allocation-free form of <see cref="ScheduleAction(UnityEngine.Object, float, Action)"/>
        /// for a hot caller: pass a STATIC (non-capturing) callback, cached once, and the one
        /// float it needs; it is invoked as <c>callback(owner, arg)</c>. Same contract otherwise.
        /// </summary>
        public void ScheduleAction(UnityEngine.Object owner, float delay, Action<UnityEngine.Object, float> callback, float arg)
        {
            if (owner == null || callback == null) return;
            Enqueue(owner, delay, new ActionPayload { Owner = owner, ArgCallback = callback, Arg = arg });
        }

        void Enqueue(UnityEngine.Object owner, float delay, ActionPayload payload)
        {
            if (!ownerRecords.TryGetValue(owner, out var rec))
                rec = new OwnerRecord { Stamp = _nextStamp++ };
            rec.Live++;
            ownerRecords[owner] = rec;

            int slot;
            if (actionFree.Count > 0) { slot = actionFree.Pop(); actionPayloads[slot] = payload; }
            else { slot = actionPayloads.Count; actionPayloads.Add(payload); }

            HeapPush(actionHeap, new HeapEntry
            {
                EndTime = EndTimeAfter(delay),
                Seq = _nextSeq++,
                Stamp = rec.Stamp,
                Payload = slot
            });
            scheduledActionCount++;
        }

        /// <summary>Cancel every scheduled action for this owner (pool return /
        /// destruction / animation re-stamp superseding the old settle). O(1).</summary>
        public void CancelScheduledActions(UnityEngine.Object owner)
        {
            if (owner == null) return;
            if (!ownerRecords.Remove(owner, out var rec)) return;
            scheduledActionCount -= rec.Live;
            staleActionEntries += rec.Live;
            if (staleActionEntries >= 1024)
                CompactIfStale(actionHeap, ref staleActionEntries, _isActionLive ??= IsActionEntryLive, _releaseAction ??= ReleaseActionSlot);
        }

        /// <summary>
        /// Schedule a shield deactivation for the given PrismStateManager after a delay.
        /// Cancels any existing timer for the same target first.
        /// </summary>
        public void ScheduleShieldDeactivation(PrismStateManager target, float delay)
        {
            if (target == null) return;

            // Cancel any existing timer for this target to avoid duplicates
            CancelTimers(target);

            long stamp = _nextStamp++;
            shieldStamp[target] = stamp;
            int slot;
            if (shieldFree.Count > 0) { slot = shieldFree.Pop(); shieldTargets[slot] = target; }
            else { slot = shieldTargets.Count; shieldTargets.Add(target); }
            HeapPush(shieldHeap, new HeapEntry
            {
                EndTime = EndTimeAfter(delay),
                Seq = _nextSeq++,
                Stamp = stamp,
                Payload = slot
            });
        }

        /// <summary>True while <paramref name="target"/> has a shield deactivation pending (a timed shield). O(1).</summary>
        public bool HasShieldTimer(PrismStateManager target) =>
            !ReferenceEquals(target, null) && shieldStamp.ContainsKey(target);

        /// <summary>
        /// Cancel all pending timers for the given PrismStateManager. O(1).
        /// Call this when the prism is destroyed or returned to pool.
        /// </summary>
        public void CancelTimers(PrismStateManager target)
        {
            // Keyed by reference: a destroyed target still hashes by its instance id, so its
            // stale entry is dropped here exactly as the old list scan dropped it.
            if (ReferenceEquals(target, null) || shieldStamp.Count == 0) return;
            if (!shieldStamp.Remove(target)) return;
            staleShieldEntries++;
            if (staleShieldEntries >= 1024)
                CompactIfStale(shieldHeap, ref staleShieldEntries, _isShieldLive ??= IsShieldEntryLive, _releaseShield ??= ReleaseShieldSlot);
        }

        bool IsActionEntryLive(in HeapEntry e)
        {
            var owner = actionPayloads[e.Payload].Owner;
            return !ReferenceEquals(owner, null) && ownerRecords.TryGetValue(owner, out var rec) && rec.Stamp == e.Stamp;
        }

        bool IsShieldEntryLive(in HeapEntry e)
        {
            var target = shieldTargets[e.Payload];
            return !ReferenceEquals(target, null) && shieldStamp.TryGetValue(target, out long s) && s == e.Stamp;
        }

        void ReleaseActionSlot(int slot)
        {
            actionPayloads[slot] = default;
            actionFree.Push(slot);
        }

        void ReleaseShieldSlot(int slot)
        {
            shieldTargets[slot] = null;
            shieldFree.Push(slot);
        }

        delegate bool EntryLive(in HeapEntry e);

        // Lazy cancellation leaves stale entries in the heap until they surface. A long delay
        // re-stamped often (a shield refreshed every frame) would grow it, so once stale entries
        // outnumber live ones (and there are enough to matter) the heap is filtered and rebuilt:
        // O(n), amortised over at least n/2 cancels.
        static void CompactIfStale(List<HeapEntry> heap, ref int stale, EntryLive isLive, Action<int> release)
        {
            if (stale < 1024 || stale * 2 < heap.Count) return;
            int write = 0;
            for (int read = 0; read < heap.Count; read++)
            {
                var e = heap[read];
                if (isLive(e)) heap[write++] = e;
                else release(e.Payload);
            }
            heap.RemoveRange(write, heap.Count - write);
            HeapRebuild(heap);
            stale = 0;
        }

        // Cached once: a method-group conversion allocates a delegate per use.
        EntryLive _isActionLive, _isShieldLive;
        Action<int> _releaseAction, _releaseShield;

        private void Update()
        {
            if (shieldHeap.Count == 0 && actionHeap.Count == 0) return;
            using var _ = s_updateMarker.Auto();

            float currentTime = Time.time;

            // Generalized settle swaps first (the law's touchpoint 3).
            if (actionHeap.Count > 0)
            {
                dueActions.Clear();
                dueGroups.Clear();
                while (actionHeap.Count > 0 && currentTime >= actionHeap[0].EndTime)
                {
                    var e = HeapPop(actionHeap);
                    var payload = actionPayloads[e.Payload];
                    ReleaseActionSlot(e.Payload);

                    var owner = payload.Owner;
                    if (ReferenceEquals(owner, null) || !ownerRecords.TryGetValue(owner, out var rec) || rec.Stamp != e.Stamp)
                    {
                        if (staleActionEntries > 0) staleActionEntries--;
                        continue;   // cancelled
                    }

                    rec.Live--;
                    scheduledActionCount--;
                    if (rec.Live <= 0) ownerRecords.Remove(owner);
                    else ownerRecords[owner] = rec;

                    // A destroyed owner's callbacks never run (as before: its entries were dropped).
                    if (owner == null) continue;
                    if (!dueGroups.TryGetValue(owner, out int group))
                    {
                        group = dueGroups.Count;
                        dueGroups.Add(owner, group);
                    }
                    dueActions.Add(new DueAction { Payload = payload, Seq = e.Seq, Group = group });
                }
                dueGroups.Clear();
                if (dueActions.Count > 1) dueActions.Sort(s_byOwnerThenNewest);

                // Run after the scan — callbacks may schedule/cancel actions.
                for (int i = 0; i < dueActions.Count; i++)
                {
                    var a = dueActions[i].Payload;
                    try
                    {
                        if (a.Callback != null) a.Callback();
                        else a.ArgCallback?.Invoke(a.Owner, a.Arg);
                    }
                    catch (Exception e) { Debug.LogError($"[PrismTimerManager] Scheduled action threw: {e}"); }
                }
                dueActions.Clear();
            }

            if (shieldHeap.Count == 0) return;
            var dueTargets = CollectDueShields(currentTime);

            // Execute completions after iteration to avoid re-entrancy issues
            for (int i = 0; i < dueTargets.Count; i++)
            {
                var target = dueTargets[i];
                if (target != null)
                {
                    target.ExecuteTimerDeactivation();
                }
            }
        }

        /// <summary>
        /// Takes every shield timer due at <paramref name="currentTime"/> off the heap and returns the
        /// live targets in the order to deactivate them: newest schedule first, whatever their end times.
        /// Update runs exactly this; it is internal so a test can read the order without running the
        /// visual deactivation. The list is reused, so read it before the next call.
        /// </summary>
        internal List<PrismStateManager> CollectDueShields(float currentTime)
        {
            completionTargets.Clear();
            dueShields.Clear();

            while (shieldHeap.Count > 0 && currentTime >= shieldHeap[0].EndTime)
            {
                var e = HeapPop(shieldHeap);
                var target = shieldTargets[e.Payload];
                ReleaseShieldSlot(e.Payload);
                if (ReferenceEquals(target, null) || !shieldStamp.TryGetValue(target, out long s) || s != e.Stamp)
                {
                    if (staleShieldEntries > 0) staleShieldEntries--;
                    continue;   // cancelled or superseded
                }
                shieldStamp.Remove(target);
                if (target == null) continue;   // destroyed: dropped, as before
                dueShields.Add(new DueShield { Target = target, Seq = e.Seq });
            }

            if (dueShields.Count > 1) dueShields.Sort(s_newestShieldFirst);
            for (int i = 0; i < dueShields.Count; i++) completionTargets.Add(dueShields[i].Target);
            dueShields.Clear();
            return completionTargets;
        }

        private void OnDestroy()
        {
            // Destroyed because its scene is unloading: hold off auto-create until the unload
            // completes, so the rest of the scene's teardown can't spawn a replacement.
            if (Instance == this && !gameObject.scene.isLoaded) _sceneClosing = true;

            shieldHeap.Clear();
            shieldTargets.Clear();
            shieldFree.Clear();
            shieldStamp.Clear();
            completionTargets.Clear();
            dueShields.Clear();
            actionHeap.Clear();
            actionPayloads.Clear();
            actionFree.Clear();
            ownerRecords.Clear();
            scheduledActionCount = 0;
            staleActionEntries = 0;
            staleShieldEntries = 0;
            dueActions.Clear();
            dueGroups.Clear();
        }
    }
}
