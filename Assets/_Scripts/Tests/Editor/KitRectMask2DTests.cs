#if UNITY_EDITOR
using NUnit.Framework;
using TMPro;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.UI;
using UnityEngine.UI;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Guards for <see cref="KitRectMask2D"/> parking the text under it while it sleeps (#1485): a text
    /// under a mask nobody can see stops TMP's per-frame InternalUpdate, and exactly the texts the mask
    /// parked are given back when it wakes.
    /// </summary>
    [TestFixture]
    public class KitRectMask2DTests
    {
        GameObject _root;

        Image _cover;

        [TearDown]
        public void TearDown()
        {
            if (_cover) HiddenWorldCrop.RemoveCover(_cover);
            if (_root) Object.DestroyImmediate(_root);
        }

        static T Child<T>(Transform parent, string name) where T : Component
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(100f, 100f);
            return go.AddComponent<T>();
        }

        CanvasGroup Window(out KitRectMask2D mask)
        {
            _root = new GameObject("canvas", typeof(RectTransform), typeof(Canvas));
            ((RectTransform)_root.transform).sizeDelta = new Vector2(1000f, 1000f);
            var group = Child<CanvasGroup>(_root.transform, "window");
            mask = group.gameObject.AddComponent<KitRectMask2D>();
            return group;
        }

        // A second window after the first, its solid backing registered the way an open window registers it.
        Image CoverWindow(float size)
        {
            var window = Child<CanvasGroup>(_root.transform, "window on top");
            _cover = Child<Image>(window.transform, "veil");
            _cover.rectTransform.sizeDelta = new Vector2(size, size);
            _cover.color = Color.black;
            HiddenWorldCrop.AddCover(_cover);
            return _cover;
        }

        [Test]
        public void MaskBehindASolidWindow_Sleeps_AndWakesWhenTheWindowCloses()
        {
            var window = Window(out var viewport);
            var card = Child<KitRectMask2D>(viewport.transform, "card");
            viewport.PerformClipping();
            card.PerformClipping();
            Assert.IsFalse(viewport.Asleep);
            Assert.IsFalse(card.Asleep);

            var cover = CoverWindow(400f);
            Object.DestroyImmediate(window);   // the group on the mask's own object would keep it awake (next test)
            viewport.PerformClipping();
            card.PerformClipping();
            Assert.IsTrue(viewport.Covered);
            Assert.IsTrue(viewport.Asleep);
            Assert.IsTrue(card.Asleep, "a mask below a covered one sleeps with it");

            var late = Child<CanvasGroup>(viewport.transform, "card switched on meanwhile");
            Assert.AreEqual(0f, viewport.GetComponent<CanvasGroup>().alpha, "what appears under it is invisible, not unclipped");
            Assert.AreEqual(1f, late.alpha);

            HiddenWorldCrop.RemoveCover(cover);
            viewport.PerformClipping();
            card.PerformClipping();
            Assert.IsFalse(viewport.Covered);
            Assert.IsFalse(viewport.Asleep);
            Assert.IsFalse(card.Asleep);
            Assert.AreEqual(1f, viewport.GetComponent<CanvasGroup>().alpha);
        }

        [Test]
        public void MaskWithAnAuthoredGroup_StaysAwakeBehindASolidWindow()
        {
            var group = Window(out var mask);
            group.alpha = 0.8f;
            CoverWindow(400f);

            mask.PerformClipping();
            Assert.IsFalse(mask.Asleep);
            Assert.AreEqual(0.8f, group.alpha, "the group is its author's, not the mask's");
        }

        [Test]
        public void OnlyASolidWindowOverAllOfTheMask_PutsItToSleep()
        {
            Object.DestroyImmediate(Window(out var mask));
            var cover = CoverWindow(400f);

            cover.color = new Color(0f, 0f, 0f, 0.95f);
            mask.PerformClipping();
            Assert.IsFalse(mask.Asleep, "a 95% veil still shows what is behind it");

            cover.color = Color.black;
            cover.rectTransform.sizeDelta = new Vector2(400f, 60f);
            mask.PerformClipping();
            Assert.IsFalse(mask.Asleep, "part of the mask still shows");

            cover.rectTransform.sizeDelta = new Vector2(400f, 400f);
            cover.transform.parent.SetAsFirstSibling();
            mask.PerformClipping();
            Assert.IsFalse(mask.Asleep, "the solid window is underneath");

            cover.transform.parent.SetAsLastSibling();
            mask.PerformClipping();
            Assert.IsTrue(mask.Asleep);
        }

        [Test]
        public void TheSolidWindowsOwnMasks_StayAwake()
        {
            Window(out _);
            var cover = CoverWindow(400f);
            var own = Child<KitRectMask2D>(cover.transform.parent, "preview");
            var onTheVeil = Child<KitRectMask2D>(cover.transform, "on the veil");

            own.PerformClipping();
            onTheVeil.PerformClipping();
            Assert.IsFalse(own.Asleep);
            Assert.IsFalse(onTheVeil.Asleep);
        }

        [Test]
        public void DisablingACoveredMask_ShowsItsContentAgain()
        {
            Object.DestroyImmediate(Window(out var mask));
            CoverWindow(400f);
            mask.PerformClipping();
            Assert.IsTrue(mask.Covered);

            mask.enabled = false;
            Assert.IsFalse(mask.Covered);
            Assert.AreEqual(1f, mask.GetComponent<CanvasGroup>().alpha);
        }

        [Test]
        public void HiddenMask_ParksItsText_AndGivesItBackOnWake()
        {
            var group = Window(out var mask);
            var text = Child<TextMeshProUGUI>(mask.transform, "label");

            group.alpha = 0f;
            mask.PerformClipping();
            Assert.IsTrue(mask.Asleep);
            Assert.IsTrue(text.isTextObjectScaleStatic, "a text nobody can see is parked");
            Assert.AreEqual(1, mask.ParkedTextCount);

            group.alpha = 1f;
            mask.PerformClipping();
            Assert.IsFalse(mask.Asleep);
            Assert.IsFalse(text.isTextObjectScaleStatic, "the text is given back the frame the window opens");
            Assert.AreEqual(0, mask.ParkedTextCount);
        }

        [Test]
        public void AuthoredStaticText_IsLeftStatic()
        {
            var group = Window(out var mask);
            var text = Child<TextMeshProUGUI>(mask.transform, "label");
            text.isTextObjectScaleStatic = true;

            group.alpha = 0f;
            mask.PerformClipping();
            Assert.AreEqual(0, mask.ParkedTextCount, "a text already static is not the mask's to give back");

            group.alpha = 1f;
            mask.PerformClipping();
            Assert.IsTrue(text.isTextObjectScaleStatic);
        }

        [Test]
        public void DisablingASleepingMask_GivesTheTextBack()
        {
            var group = Window(out var mask);
            var text = Child<TextMeshProUGUI>(mask.transform, "label");

            group.alpha = 0f;
            mask.PerformClipping();
            Assert.IsTrue(text.isTextObjectScaleStatic);

            mask.enabled = false;
            Assert.IsFalse(text.isTextObjectScaleStatic);
            Assert.AreEqual(0, mask.ParkedTextCount);
        }

        [Test]
        public void OuterMaskWaking_LeavesAStillHiddenInnerMasksTextParked()
        {
            var outerGroup = Window(out var outer);
            var outerText = Child<TextMeshProUGUI>(outer.transform, "outer label");
            var innerGroup = Child<CanvasGroup>(outer.transform, "inner");
            var inner = innerGroup.gameObject.AddComponent<KitRectMask2D>();
            var innerText = Child<TextMeshProUGUI>(inner.transform, "inner label");

            // Freestyle: the whole strip goes dark, then the strip comes back with one screen still hidden.
            outerGroup.alpha = 0f;
            innerGroup.alpha = 0f;
            outer.PerformClipping();
            inner.PerformClipping();
            Assert.IsTrue(outerText.isTextObjectScaleStatic);
            Assert.IsTrue(innerText.isTextObjectScaleStatic);

            outerGroup.alpha = 1f;
            outer.PerformClipping();
            Assert.IsFalse(outerText.isTextObjectScaleStatic);
            Assert.IsTrue(innerText.isTextObjectScaleStatic, "the inner mask is still asleep and keeps its text parked");
            Assert.AreEqual(1, inner.ParkedTextCount);

            innerGroup.alpha = 1f;
            inner.PerformClipping();
            Assert.IsFalse(innerText.isTextObjectScaleStatic);
        }
    }
}
#endif
