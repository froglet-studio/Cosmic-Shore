#if UNITY_EDITOR
using System.IO;
using CosmicShore.Editor;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="FmodMobileBankRouting"/> - the phone bank routing. A phone build must never copy an empty bank
    /// folder (it would ship silent), and FMOD ignores an inactive platform's own values, so routing to Mobile has
    /// to activate the platform, and clearing it has to fall back to the inherited Desktop folder.
    /// </summary>
    public class FmodMobileBankRoutingTests
    {
        string _dir;

        [SetUp]
        public void SetUp()
        {
            _dir = Path.Combine(Path.GetTempPath(), "fmod-routing-" + System.Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(_dir);
        }

        [TearDown]
        public void TearDown()
        {
            if (Directory.Exists(_dir))
                Directory.Delete(_dir, true);
        }

        [Test]
        public void HasBanks_NeedsEveryMasterAndItsStrings()
        {
            var masters = new[] { "Master" };
            Assert.IsFalse(FmodMobileBankRouting.HasBanks(Path.Combine(_dir, "Missing"), masters), "no folder");
            Assert.IsFalse(FmodMobileBankRouting.HasBanks(_dir, masters), "empty folder");
            File.WriteAllText(Path.Combine(_dir, "Master.bank"), "");
            Assert.IsFalse(FmodMobileBankRouting.HasBanks(_dir, masters), "strings bank missing");
            File.WriteAllText(Path.Combine(_dir, "Master.strings.bank"), "");
            Assert.IsTrue(FmodMobileBankRouting.HasBanks(_dir, masters));
        }

        [Test]
        public void SetBuildDirectory_RoutesAndFallsBack()
        {
            var platform = ScriptableObject.CreateInstance<FMODUnity.PlatformAndroid>();
            try
            {
                Assert.AreEqual("Desktop", platform.BuildDirectory, "an unset platform inherits Desktop");

                Assert.IsTrue(FmodMobileBankRouting.SetBuildDirectory(platform, FmodMobileBankRouting.MobileFolder));
                Assert.AreEqual(FmodMobileBankRouting.MobileFolder, platform.BuildDirectory,
                    "routing must activate the platform, or FMOD ignores its value");
                Assert.IsFalse(FmodMobileBankRouting.SetBuildDirectory(platform, FmodMobileBankRouting.MobileFolder),
                    "routing again changes nothing");

                Assert.IsTrue(FmodMobileBankRouting.SetBuildDirectory(platform, null));
                Assert.AreEqual("Desktop", platform.BuildDirectory, "clearing falls back to the Desktop banks");
                Assert.IsFalse(FmodMobileBankRouting.SetBuildDirectory(platform, null));
            }
            finally
            {
                Object.DestroyImmediate(platform);
            }
        }
    }
}
#endif
