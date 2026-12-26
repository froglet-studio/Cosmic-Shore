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
