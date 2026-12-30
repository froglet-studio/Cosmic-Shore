#if UNITY_EDITOR
using System.Reflection;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.UI;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B67 (2026-12-28): after a flight in the menu, the friends drawer was on screen and a Join press on it did
    /// nothing and left nothing in the log. The drawer sits under a menu canvas group that
    /// <see cref="MenuCrystalClickHandler"/> fades for the flight; these hold the two rules that keep it pressable:
    /// a group that is drawn takes input, and a group found drawn-but-dead with the menu settled is put right.
    /// The last test holds the other silent half: a party refusal goes to the toast the menu really has.
    /// </summary>
    [TestFixture]
    public class MenuGroupRestoreTests
    {
        GameObject _root;

        [TearDown]
        public void TearDown()
        {
            if (_root) Object.DestroyImmediate(_root);
        }

        CanvasGroup Group(string name, float alpha, bool interactable, bool blocksRaycasts)
        {
            if (!_root) _root = new GameObject("root", typeof(RectTransform));
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasGroup));
            go.transform.SetParent(_root.transform, false);
            var cg = go.GetComponent<CanvasGroup>();
            cg.alpha = alpha;
            cg.interactable = interactable;
            cg.blocksRaycasts = blocksRaycasts;
            return cg;
        }

        [TestCase(1f, true, true, false, TestName = "Drawn and pressable is fine")]
        [TestCase(0f, false, false, false, TestName = "Hidden and dead is fine (the flight)")]
        [TestCase(0.005f, false, false, false, TestName = "At the hidden threshold is still hidden")]
        [TestCase(0.6f, false, false, true, TestName = "Drawn and dead is the defect (a blend cut short)")]
        [TestCase(1f, false, true, true, TestName = "Drawn, hit by the pointer, not interactable is the defect")]
        [TestCase(1f, true, false, true, TestName = "Drawn, interactable, not hit by the pointer is the defect")]
        public void DrawnButUnusable_NamesOnlyAGroupThePlayerSeesAndCannotPress(
            float alpha, bool interactable, bool blocksRaycasts, bool expected)
        {
            Assert.AreEqual(expected, MenuCrystalClickHandler.DrawnButUnusable(alpha, interactable, blocksRaycasts));
        }

        [Test]
        public void Heal_GivesInputBackToADrawnDeadGroup_AndLeavesTheOthers()
        {
            // The planted defect: an exit blend that stopped part-way. Alpha was lerped, input never came back.
            var dead = Group("FriendsDrawerHost", 0.6f, false, false);
            var hidden = Group("HiddenPanel", 0f, false, false);
            var fine = Group("Fine", 1f, true, true);

            int healed = MenuCrystalClickHandler.HealUnusableGroups(new[] { null, dead, hidden, fine });

            Assert.AreEqual(1, healed);
            Assert.IsTrue(dead.interactable && dead.blocksRaycasts, "the drawn group must take input again");
            Assert.AreEqual(0.6f, dead.alpha, 1e-4f, "healing gives input back; it never changes what is drawn");
            Assert.IsFalse(hidden.interactable || hidden.blocksRaycasts, "a hidden panel must stay out of the way");
            Assert.IsTrue(fine.interactable && fine.blocksRaycasts);
        }

        [Test]
        public void Heal_IsQuietOnASettledMenu_AndOnNoGroups()
        {
            var fine = Group("Fine", 1f, true, true);
            Assert.AreEqual(0, MenuCrystalClickHandler.HealUnusableGroups(new[] { fine }));
            Assert.AreEqual(0, MenuCrystalClickHandler.HealUnusableGroups(null));
            Assert.AreEqual(0, MenuCrystalClickHandler.HealUnusableGroups(new CanvasGroup[] { null, null }));
        }

        [Test]
        public void ApplyStates_EndOfTheExitBlend_ADrawnGroupTakesInput_AHiddenOneDoesNot()
        {
            // Mid-blend state on both: this is what the blend's end (now also reached when it is cut short) must fix.
            var drawer = Group("FriendsDrawerHost", 0.4f, false, false);
            var arcade = Group("ArcadeScreen", 0.4f, false, false);

            MenuCrystalClickHandler.ApplyCanvasGroupStates(new[] { drawer, arcade }, new[] { 1f, 0f });

            Assert.AreEqual(1f, drawer.alpha);
            Assert.IsTrue(drawer.interactable && drawer.blocksRaycasts);
            Assert.AreEqual(0f, arcade.alpha);
            Assert.IsFalse(arcade.interactable || arcade.blocksRaycasts);
            Assert.AreEqual(0, MenuCrystalClickHandler.HealUnusableGroups(new[] { drawer, arcade }),
                "a blend that reached its end state leaves nothing to heal");
        }

        [Test]
        public void PartyRefusals_DoNotGoThroughAToastChannelNoMenuSceneListensTo()
        {
            // The refusal and bounce notices went to a ToastChannel field that was never assigned on PartyServices,
            // and whose only listener (ToastHolder) sits on five vessel prefabs, never in Menu_Main: every refusal
            // was silent. They now use ToastNotificationAPI, which the friends panel's own toasts already use.
            const BindingFlags all = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
            foreach (var field in typeof(PartyInviteController).GetFields(all))
                Assert.AreNotEqual(typeof(ToastChannel), field.FieldType,
                    $"PartyInviteController.{field.Name} is a ToastChannel: nothing in the menu shows its toasts.");
        }
    }
}
#endif
