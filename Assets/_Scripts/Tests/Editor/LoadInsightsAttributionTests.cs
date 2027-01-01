#if UNITY_EDITOR
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using CosmicShore.Utility.PerformanceBenchmark;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Who a moment of a load belongs to when several spans are open at once. The return to the menu (30 Dec 2026) filed a
    /// 2.1 s frame under the 200 ms pre-spawn delay that happened to start inside it, and left 3.6 s under no name.
    /// </summary>
    [TestFixture]
    public class LoadInsightsAttributionTests
    {
        static readonly MethodInfo s_attribute =
            typeof(LoadInsights).GetMethod("ComputeAttribution", BindingFlags.NonPublic | BindingFlags.Static);

        static LoadInsightSpan Span(string label, float start, float end, bool wait = false, bool held = false, bool background = false) =>
            new() { label = label, startMs = start, endMs = end, durationMs = end - start, isWait = wait, holdsFrame = held, background = background };

        static LoadInsightReport Attribute(float total, params LoadInsightSpan[] spans)
        {
            for (int i = 0; i < spans.Length; i++) spans[i].id = i;
            var report = new LoadInsightReport { totalMs = total, spans = spans.ToList() };
            s_attribute.Invoke(null, new object[] { report });
            return report;
        }

        static float Own(LoadInsightReport report, string label) => report.spans.Single(s => s.label == label).exclusiveMs;

        [Test]
        public void ADelayThatStartsInsideABusyFrame_IsChargedOnlyAfterIt()
        {
            var r = Attribute(3000, Span("first frame", 1000, 2900, held: true), Span("delay", 1020, 3000, wait: true));
            Assert.AreEqual(1900, Own(r, "first frame"), 0.01f);
            Assert.AreEqual(100, Own(r, "delay"), 0.01f);
            Assert.AreEqual(100, r.waitMs, 0.01f, "the frame's work no longer counts as waiting");
            Assert.AreEqual(1000, r.unattributedMs, 0.01f);
        }

        [Test]
        public void WorkInsideABusyFrame_KeepsItsOwnTime()
        {
            var r = Attribute(1000, Span("first frame", 0, 1000, held: true), Span("spawn", 200, 500));
            Assert.AreEqual(700, Own(r, "first frame"), 0.01f);
            Assert.AreEqual(300, Own(r, "spawn"), 0.01f);
        }

        [Test]
        public void ABackgroundHold_TakesOnlyWhatNothingElseClaims_WhicheverBeganFirst()
        {
            var r = Attribute(1000, Span("lay", 100, 600), Span("hold", 300, 1000, wait: true, background: true), Span("settle", 700, 900));
            Assert.AreEqual(500, Own(r, "lay"), 0.01f, "the hold began later and still takes nothing from it");
            Assert.AreEqual(200, Own(r, "settle"), 0.01f);
            Assert.AreEqual(200, Own(r, "hold"), 0.01f);
            Assert.AreEqual(100, r.unattributedMs, 0.01f);
        }

        // Negative control: spans with neither flag are attributed exactly as in every older report.
        [Test]
        public void OrdinarySpans_AreStillTheLastBegun()
        {
            var spans = new List<LoadInsightSpan> { Span("work", 0, 10), Span("wait", 1, 10, wait: true) };
            Assert.AreEqual(1, LoadInsights.InnermostOf(spans, new List<int> { 0, 1 }));
            Assert.AreEqual(0, LoadInsights.InnermostOf(spans, new List<int> { 0 }));
            Assert.AreEqual(-1, LoadInsights.InnermostOf(spans, new List<int>()));
        }
    }
}
#endif
