using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Bends' AI aim as pure numbers (<see cref="BendsSettingsSO"/>): the lead matches the blast's own growth curve,
    /// and a silenced or human rival is preferred by exactly its focus.
    /// </summary>
    public class BendsSettingsTests
    {
        BendsSettingsSO _s;

        [SetUp] public void SetUp() => _s = ScriptableObject.CreateInstance<BendsSettingsSO>();
        [TearDown] public void TearDown() => Object.DestroyImmediate(_s);

        [TestCase(0f)]
        [TestCase(600f)]
        [TestCase(1500f)]
        [TestCase(2400f)]
        public void TheLeadIsWhenTheBlastArrives(float distance)
        {
            float t = _s.LeadSeconds(distance) - _s.aiInterceptLeadSeconds;
            float front = _s.blastReach * Mathf.Sin(t / _s.blastDuration * Mathf.PI * 0.5f);
            Assert.AreEqual(distance, front, 1f, "the wavefront stands at the rival's distance when the lead runs out");
        }

        [Test]
        public void PastTheReachTheLeadIsTheWholeBlast() =>
            Assert.AreEqual(_s.blastDuration + _s.aiInterceptLeadSeconds, _s.LeadSeconds(_s.blastReach * 3f), 1e-3f);

        [Test]
        public void ASilencedRivalReadsItsFocusCloser()
        {
            float near = 100f * 100f;
            float justInside = Mathf.Pow(100f * _s.aiSilencedFocus * 0.99f, 2f);
            float justOutside = Mathf.Pow(100f * _s.aiSilencedFocus * 1.01f, 2f);
            Assert.Less(_s.AimScore(justInside, false, true), _s.AimScore(near, false, false));
            Assert.Greater(_s.AimScore(justOutside, false, true), _s.AimScore(near, false, false));
        }

        [Test]
        public void HumanAndSilencedMultiply()
        {
            float both = _s.aiHumanFocus * _s.aiSilencedFocus;
            Assert.AreEqual(1f, _s.AimScore(both * both, true, true), 1e-3f);
        }
    }
}
