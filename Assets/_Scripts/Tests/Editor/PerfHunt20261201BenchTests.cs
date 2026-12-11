using System.Collections.Generic;
using System.Diagnostics;
using System.Reflection;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Before/after timings for the 2026-12-01 perf hunt (Docs/PERFORMANCE_OPTIMIZATION.md §2).
    /// Uses only API that existed BEFORE the change, so the same file runs on the base commit
    /// and on the fixed one; each test logs "[PerfBench] name: X ms" for the comparison and
    /// asserts nothing about speed (EditMode timings are machine-dependent), so a pass says
    /// nothing about performance. Explicit: each one builds thousands of objects, so it runs
    /// only when someone picks it on purpose, never as part of a normal run.
    /// </summary>
    [Explicit("Perf bench: run by name")]
    [Category("PerfBench")]
    public class PerfHunt20261201BenchTests
    {
        readonly List<Object> _spawned = new();

        [TearDown]
        public void TearDown()
        {
            foreach (var o in _spawned) if (o) Object.DestroyImmediate(o);
            _spawned.Clear();
        }

        T Spawn<T>(string name) where T : Component
        {
            var go = new GameObject(name);
            _spawned.Add(go);
            return go.AddComponent<T>();
        }

        static readonly MethodInfo s_update =
            typeof(PrismTimerManager).GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic);

        static void Log(string name, Stopwatch sw, int reps) =>
            Debug.Log($"[PerfBench] {name}: {sw.Elapsed.TotalMilliseconds:F2} ms total, " +
                      $"{sw.Elapsed.TotalMilliseconds * 1000.0 / reps:F2} us per op ({reps} ops)");

        /// <summary>Finding 1: frames with many PENDING settles (a long trail mid-animation).</summary>
        [Test]
        public void Bench_PrismTimer_UpdateWith20kPendingActions()
        {
            var mgr = Spawn<PrismTimerManager>("PTM");
            var owners = new List<Object>();
            for (int i = 0; i < 2000; i++)
            {
                var go = new GameObject("o" + i);
                _spawned.Add(go);
                owners.Add(go);
            }
            System.Action noop = () => { };
            for (int i = 0; i < 20000; i++) mgr.ScheduleAction(owners[i % owners.Count], 1e6f, noop);

            s_update.Invoke(mgr, null);
            const int frames = 300;
            var sw = Stopwatch.StartNew();
            for (int f = 0; f < frames; f++) s_update.Invoke(mgr, null);
            sw.Stop();
            Log("PrismTimer.Update, 20k pending actions / 2k owners", sw, frames);
        }

        /// <summary>Finding 2: a mass pool return cancelling every live shield timer.</summary>
        [Test]
        public void Bench_PrismTimer_Cancel5kShieldTimers()
        {
            var mgr = Spawn<PrismTimerManager>("PTM");
            var targets = new List<PrismStateManager>();
            for (int i = 0; i < 5000; i++) targets.Add(Spawn<PrismStateManager>("s" + i));
            foreach (var t in targets) mgr.ScheduleShieldDeactivation(t, 1e6f);

            var sw = Stopwatch.StartNew();
            foreach (var t in targets) mgr.CancelTimers(t);
            sw.Stop();
            Log("PrismTimer.CancelTimers x5k (5k live)", sw, targets.Count);
        }

        Trail BuildTrail(int n, List<Prism> prisms)
        {
            var trail = new Trail();
            for (int i = 0; i < n; i++)
            {
                var p = Spawn<Prism>("p" + i);
                prisms.Add(p);
                trail.Add(p);
            }
            return trail;
        }

        /// <summary>Finding 3: recycling a few dead prisms near the head of a long ribbon. This is the new
        /// code's best case; how often real play looks like it is not measured.</summary>
        [Test]
        public void Bench_Trail_RemoveMembersNearHead()
        {
            var prisms = new List<Prism>();
            var trail = BuildTrail(20000, prisms);
            var set = new HashSet<Prism>();
            const int batches = 200;
            var sw = new Stopwatch();
            for (int b = 0; b < batches; b++)
            {
                set.Clear();
                int n = trail.TrailList.Count;
                for (int k = 1; k <= 4; k++) set.Add(trail.TrailList[n - 1 - k * 3]);
                sw.Start();
                trail.RemoveMembers(set);
                sw.Stop();
            }
            Assert.AreEqual(20000 - batches * 4, trail.TrailList.Count);
            Log("Trail.RemoveMembers (4 near head, 20k ribbon)", sw, batches);
        }

        /// <summary>Finding 4: rolling 64 prisms off the tail one call at a time vs one batched cut. Both
        /// Trail methods existed before the change: this compares them, not the old and new callers.</summary>
        [Test]
        public void Bench_Trail_RollOldest64()
        {
            var prisms = new List<Prism>();
            var trail = BuildTrail(20000, prisms);
            const int rolls = 50;
            var sw = Stopwatch.StartNew();
            for (int r = 0; r < rolls; r++)
                for (int i = 0; i < 64; i++) trail.RemoveOldest();
            sw.Stop();
            Log("Trail.RemoveOldest() x64 per roll (20k ribbon)", sw, rolls);

            sw.Restart();
            for (int r = 0; r < rolls; r++) trail.RemoveOldest(64);
            sw.Stop();
            Log("Trail.RemoveOldest(64) per roll (20k ribbon)", sw, rolls);
            Assert.AreEqual(20000 - 2 * rolls * 64, trail.TrailList.Count);
        }
    }
}
