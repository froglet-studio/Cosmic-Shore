using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>The world camera behind a solid menu window: which strip it draws, and that the strip does not move.</summary>
    [TestFixture]
    public class HiddenWorldCropTests
    {
        const int W = 1920, H = 1080;

        [Test]
        public void AWindowUnderTheTopBar_LeavesOnlyTheStripBehindTheBar()
        {
            Rect view = HiddenWorldCrop.VisibleStrip(new Rect(0f, 0f, W, H - 84f), W, H);

            Assert.AreEqual(0f, view.xMin);
            Assert.AreEqual(1f, view.width);
            Assert.AreEqual(1f, view.yMax, 1e-5f);
            Assert.AreEqual(84f / H + HiddenWorldCrop.Margin, view.height, 1.5f / H);
            Assert.AreEqual(Mathf.Round(view.yMin * H), view.yMin * H, 1e-2f, "on a whole pixel, or the strip would shimmer");
        }

        [Test]
        public void ACoverThatLeavesASideOrTheBottomOpen_ChangesNothing()
        {
            Assert.AreEqual(1f, HiddenWorldCrop.VisibleStrip(new Rect(2f, 0f, W - 2f, 996f), W, H).height);
            Assert.AreEqual(1f, HiddenWorldCrop.VisibleStrip(new Rect(0f, 0f, W - 2f, 996f), W, H).height);
            Assert.AreEqual(1f, HiddenWorldCrop.VisibleStrip(new Rect(0f, 2f, W, 994f), W, H).height);
            Assert.AreEqual(1f, HiddenWorldCrop.VisibleStrip(new Rect(0f, 0f, W, 996f), 0, 0).height);
        }

        [Test]
        public void ACoverOverTheWholeScreen_StillDrawsAThinStrip()
        {
            Rect view = HiddenWorldCrop.VisibleStrip(new Rect(-10f, -10f, W + 20f, H + 200f), W, H);
            Assert.AreEqual(HiddenWorldCrop.MinHeight, view.height, 1.5f / H, "the camera stays on: Camera.main must hold");
        }

        [Test]
        public void AnAreaIsHidden_OnlyWhenTheCoverHoldsAllOfIt()
        {
            var cover = new Rect(0f, 0f, W, H - 84f);   // the configure window's veil, under the top bar
            Assert.IsTrue(HiddenWorldCrop.Contains(cover, new Rect(100f, 40f, 1750f, 844f)), "the Arcade's card list");
            Assert.IsTrue(HiddenWorldCrop.Contains(cover, new Rect(-0.4f, -0.4f, W + 0.8f, 500f)), "half a pixel of slack");
            Assert.IsFalse(HiddenWorldCrop.Contains(cover, new Rect(0f, 0f, W, H)), "the top bar still shows");
            Assert.IsFalse(HiddenWorldCrop.Contains(cover, new Rect(-2f, 0f, 500f, 500f)));
        }

        [Test]
        public void DrawnAfter_FollowsTheBranchesUnderTheNearestCommonParent()
        {
            var root = new GameObject("root").transform;
            try
            {
                Transform Child(Transform parent, string name)
                {
                    var t = new GameObject(name).transform;
                    t.SetParent(parent, false);
                    return t;
                }

                var arcade = Child(root, "arcade");
                var card = Child(Child(arcade, "body"), "card");
                var configure = Child(root, "configure");
                var veil = Child(configure, "veil");
                var preview = Child(configure, "preview");

                Assert.IsTrue(HiddenWorldCrop.IsDrawnAfter(veil, card));
                Assert.IsFalse(HiddenWorldCrop.IsDrawnAfter(card, veil));
                Assert.IsFalse(HiddenWorldCrop.IsDrawnAfter(veil, preview), "the window's own content is on top of its veil");
                Assert.IsFalse(HiddenWorldCrop.IsDrawnAfter(veil, configure), "a parent is not behind its child");
                Assert.IsFalse(HiddenWorldCrop.IsDrawnAfter(configure, veil));
                Assert.IsFalse(HiddenWorldCrop.IsDrawnAfter(veil, veil));
            }
            finally
            {
                Object.DestroyImmediate(root.gameObject);
            }
        }

        [Test]
        public void TheCroppedView_PutsEveryPointOnThePixelItHad()
        {
            Rect view = HiddenWorldCrop.VisibleStrip(new Rect(0f, 0f, W, H - 84f), W, H);
            Matrix4x4 whole = Matrix4x4.Perspective(90f, (float)W / H, 1f, 1000f);
            Matrix4x4 cropped = WormholeGeometry.Crop(whole, view);

            foreach (var point in new[] { new Vector3(3f, 9.2f, -10f), new Vector3(-60f, 48f, -50f), new Vector3(0f, 700f, -800f) })
            {
                Vector2 before = Viewport(whole, point), after = Viewport(cropped, point);
                Assert.AreEqual(before.x, view.xMin + after.x * view.width, 1e-4f);
                Assert.AreEqual(before.y, view.yMin + after.y * view.height, 1e-4f);
            }
        }

        static Vector2 Viewport(Matrix4x4 projection, Vector3 viewPoint)
        {
            Vector3 ndc = projection.MultiplyPoint(viewPoint);
            return new Vector2(ndc.x * 0.5f + 0.5f, ndc.y * 0.5f + 0.5f);
        }
    }
}
