#if UNITY_EDITOR
using System.IO;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A recycled prism starts its next life fresh (Caleb's Dolphin fly test, 2026-12-04; Docs/Manta/POLISH.md). Since
    /// <c>PrismRecycler</c> returns DEAD prisms to their pool, two leftovers of the dead life reached the next one:
    /// its size (the spawner states the new size before <c>Initialize</c>, and <see cref="PrismScaleAnimator.SetTargetScale"/>
    /// is a no-op on the animator <c>SetupDestruction</c> switched off, so a Dolphin flying straight laid 55 u drift bars)
    /// and its creation time (stamped once in Awake, so the self-trail grace read a fresh lay as 83 s old and the hull
    /// rammed it). A full kill-recycle-relay needs a live prism's Awake and SOAP channels, which edit mode does not give,
    /// so these hold the animator method and that Prism calls it and stamps the time.
    /// </summary>
    public class PrismPoolReuseTests
    {
        GameObject _go;

        [TearDown]
        public void TearDown()
        {
            if (_go) Object.DestroyImmediate(_go);
        }

        PrismScaleAnimator DeadAnimatorAt(Vector3 size)
        {
            _go = new GameObject("recycled prism");
            var animator = _go.AddComponent<PrismScaleAnimator>();
            animator.SetTargetScale(size);
            animator.enabled = false;
            return animator;
        }

        [Test]
        public void ADeadAnimatorDropsTheNextSize_TheDefectThisFixes()
        {
            // Inside the animator's default scale window (0.5-10 per axis), so neither size is clamped: the old
            // numbers (48 then 8) clamped the dead size to 10 and could never read 48.
            var animator = DeadAnimatorAt(new Vector3(1f, 1.5f, 9f));
            animator.SetTargetScale(new Vector3(1f, 1.5f, 3f));
            Assert.AreEqual(9f, animator.TargetScale.z, 1e-4f, "switched off, the next life's size is dropped");
        }

        [Test]
        public void ReArmedForPoolReuse_TheNextSizeIsTaken()
        {
            var animator = DeadAnimatorAt(new Vector3(1f, 1.5f, 9f));
            _go.transform.localScale = new Vector3(1f, 1.5f, 9f);
            animator.RearmForPoolReuse();
            Assert.IsTrue(animator.enabled, "re-armed");
            Assert.AreEqual(Vector3.zero, _go.transform.localScale, "the next life blooms from zero");
            animator.SetTargetScale(new Vector3(1f, 1.5f, 3f));
            Assert.AreEqual(3f, animator.TargetScale.z, 1e-4f, "the spawner's size is taken");
        }

        [Test]
        public void ReArmingALiveAnimatorChangesNothing()
        {
            _go = new GameObject("live prism");
            var animator = _go.AddComponent<PrismScaleAnimator>();
            animator.SetTargetScale(new Vector3(1f, 1f, 8f));
            _go.transform.localScale = new Vector3(1f, 1f, 8f);
            animator.RearmForPoolReuse();
            Assert.AreEqual(8f, _go.transform.localScale.z, 1e-4f, "a live prism keeps its scale");
        }

        static string Body(string source, string from, string to)
        {
            int start = source.IndexOf(from, System.StringComparison.Ordinal);
            Assert.GreaterOrEqual(start, 0, from + " exists");
            int end = source.IndexOf(to, start, System.StringComparison.Ordinal);
            Assert.Greater(end, start, to + " follows " + from);
            return source.Substring(start, end - start);
        }

        [Test]
        public void ADeadPrismLeavingForItsPoolIsReArmed()
        {
            string body = Body(File.ReadAllText("Assets/_Scripts/Controller/Vessel/Prism.cs"),
                "private void OnDisable()", "private void OnDestroy()");
            StringAssert.Contains("RearmForPoolReuse()", body, "OnDisable re-arms a dead prism's scale animator");
            StringAssert.Contains("IsCreationComplete = false", body, "and sends its creation back to incomplete");
        }

        [Test]
        public void ARestoredParkedPrismBloomsBack_NotAtScaleZero()
        {
            string body = Body(File.ReadAllText("Assets/_Scripts/Controller/Vessel/Prism.cs"),
                "public void Restore()", "public void NotifyPositionChanged()");
            StringAssert.Contains("_parkedDead", body, "Restore handles a dead prism OnDisable re-armed");
            StringAssert.Contains("BeginGrowthAnimation(resetToZero: true)", body, "and blooms it back to the size it died at");
        }

        [Test]
        public void EveryTrailPoolClearsThePriorLifesShieldAndDanger()
        {
            string source = File.ReadAllText("Assets/_Scripts/Controller/Prisms/PrismFactory.cs");
            foreach (var pool in new[] { "interactivePrismPool", "dolphinPrismPool", "serpentPrismPool", "sparrowPrismPool",
                                         "mantaPrismPool", "squirrelPrismPool", "rhinoPrismPool", "boostPrismPool" })
            {
                string get = pool + ".Get(";
                int at = source.IndexOf(get, System.StringComparison.Ordinal);
                Assert.GreaterOrEqual(at, 0, get + " exists");
                int ret = source.IndexOf("return prism", at, System.StringComparison.Ordinal);
                StringAssert.Contains("ClearPriorLifeKind(prism)", source.Substring(at, ret - at),
                    pool + " clears the previous life's shield and danger before handing the prism out");
            }
        }

        [Test]
        public void EveryLifeStampsItsOwnCreationTime()
        {
            string body = Body(File.ReadAllText("Assets/_Scripts/Controller/Vessel/Prism.cs"),
                "public virtual void Initialize(", "private void ResetState()");
            StringAssert.Contains("TimeCreated = Time.time", body, "Initialize stamps this life's creation time");
        }
    }
}
#endif
