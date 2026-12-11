#if UNITY_EDITOR
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEditor;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Mentor's petal tip (MentorPetalTip, Loop Atlas sys.petals hole 0): who is told, that it
    /// is said once, and that the line it posts is authored in the shared toast config.
    /// </summary>
    public class MentorPetalTipTests
    {
        const string SharedConfigPath = "Assets/_SO_Assets/Game Toasts/GameToastConfig_Shared.asset";

        [Test]
        public void OnlyTheLocalPilotIsTold() =>
            Assert.IsFalse(MentorPetalTip.ShouldSay(isLocalPilot: false, petals: 1, alreadySeen: false));

        [Test]
        public void NoPetalNoTip() =>
            Assert.IsFalse(MentorPetalTip.ShouldSay(isLocalPilot: true, petals: 0, alreadySeen: false));

        [Test]
        public void SaidOnceThenNever()
        {
            Assert.IsTrue(MentorPetalTip.ShouldSay(isLocalPilot: true, petals: 2, alreadySeen: false));
            Assert.IsFalse(MentorPetalTip.ShouldSay(isLocalPilot: true, petals: 2, alreadySeen: true));
        }

        [Test]
        public void TheLineIsAuthoredInTheSharedConfig()
        {
            var shared = AssetDatabase.LoadAssetAtPath<GameToastConfigSO>(SharedConfigPath);
            Assert.IsNotNull(shared, SharedConfigPath);
            Assert.IsTrue(shared.TryGetDefinition(GameToastSituation.MentorPetalTip, out var definition),
                "The shared toast config must author the Mentor's petal tip, or the post shows nothing.");
            Assert.IsFalse(definition.IsIdleHint, "The tip is fired by the ejection, never by a timer.");
        }
    }
}
#endif
