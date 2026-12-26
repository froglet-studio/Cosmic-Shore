using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Utility.PerformanceBenchmark;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>The phone bench's graphics variants change the one thing they name and never the saved settings.</summary>
    public class GraphicsBenchSwitchTests
    {
        static GraphicsSettingsData Shipped() => new()
        {
            QualityPreset = QualityPresetSetting.High,
            BasePreset = QualityPresetSetting.High,
            AntiAliasing = AntiAliasingSetting.MSAA2x,
            RenderScalePercent = 93,
            Upscaling = UpscalingSetting.FSR,
        };

        [Test]
        public void Scale70_ChangesOnlyRenderScale()
        {
            var shipped = Shipped();
            var d = GraphicsBenchSwitch.Variant(shipped, "scale70");
            Assert.AreEqual(70, d.RenderScalePercent);
            Assert.AreEqual(AntiAliasingSetting.MSAA2x, d.AntiAliasing);
            Assert.AreEqual(QualityPresetSetting.High, d.EffectivePreset);
            Assert.AreEqual(93, shipped.RenderScalePercent, "the saved settings were written");
        }

        [Test]
        public void MsaaOff_ChangesOnlyAntiAliasing()
        {
            var d = GraphicsBenchSwitch.Variant(Shipped(), "msaa-off");
            Assert.AreEqual(AntiAliasingSetting.Off, d.AntiAliasing);
            Assert.AreEqual(93, d.RenderScalePercent);
            Assert.AreEqual(QualityPresetSetting.High, d.EffectivePreset);
        }

        [Test]
        public void Medium_IsThePickedPreset()
        {
            var shipped = Shipped();
            var d = GraphicsBenchSwitch.Variant(shipped, "medium");
            Assert.AreEqual(QualityPresetSetting.Medium, d.QualityPreset);
            Assert.AreEqual(QualityPresetSetting.High, shipped.QualityPreset, "the saved settings were written");
        }

        [Test]
        public void UnknownName_IsRefused() => Assert.IsNull(GraphicsBenchSwitch.Variant(Shipped(), "nope"));
    }
}
