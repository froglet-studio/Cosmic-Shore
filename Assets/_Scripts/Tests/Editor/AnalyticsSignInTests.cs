#if UNITY_EDITOR
using System.IO;
using System.Linq;
using CosmicShore.Core;
using Newtonsoft.Json.Linq;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// signed_in (2026-12-02, Shombith: which device and identity provider players sign in with, and the share of guest
    /// and username accounts). The classification from UGS's identity list, the browser Toybox's identity, and the
    /// payload against Docs/Analytics/EVENT_SCHEMA.json, whose server refuses any field it does not name.
    /// </summary>
    [TestFixture]
    public class AnalyticsSignInTests
    {
        [Test]
        public void NoIdentityAndNoUsernameIsAnAnonymousGuest()
        {
            Assert.AreEqual((AnalyticsSignIn.ProviderAnonymous, AnalyticsSignIn.AccountGuest),
                AnalyticsSignIn.Classify(null, null));
            Assert.AreEqual((AnalyticsSignIn.ProviderAnonymous, AnalyticsSignIn.AccountGuest),
                AnalyticsSignIn.Classify(new string[0], ""));
        }

        [Test]
        public void AUsernameIsAUsernameAccount()
        {
            Assert.AreEqual((AnalyticsSignIn.ProviderUsername, AnalyticsSignIn.AccountUsername),
                AnalyticsSignIn.Classify(null, "pilot42"));
            Assert.AreEqual((AnalyticsSignIn.ProviderUsername, AnalyticsSignIn.AccountUsername),
                AnalyticsSignIn.Classify(new[] { "username" }, null));
        }

        [Test]
        public void APlatformIdentityWinsOverAUsername()
        {
            Assert.AreEqual((AnalyticsSignIn.ProviderSteam, AnalyticsSignIn.AccountPlatform),
                AnalyticsSignIn.Classify(new[] { "steam" }, "pilot42"));
            Assert.AreEqual((AnalyticsSignIn.ProviderGameCenter, AnalyticsSignIn.AccountPlatform),
                AnalyticsSignIn.Classify(new[] { "apple-game-center" }, null));
            Assert.AreEqual((AnalyticsSignIn.ProviderPlayGames, AnalyticsSignIn.AccountPlatform),
                AnalyticsSignIn.Classify(new[] { null, "google-play-games" }, null));
        }

        [Test]
        public void AnUnknownIdentityIsOtherNotGuest()
        {
            Assert.AreEqual((AnalyticsSignIn.ProviderOther, AnalyticsSignIn.AccountPlatform),
                AnalyticsSignIn.Classify(new[] { "oculus" }, null));
        }

        [Test]
        public void TheBrowserToyboxIsAnonymousByInstallId()
        {
            Assert.AreEqual("web_abc", AnalyticsSignIn.BrowserDistinctId("abc"));
            Assert.AreEqual("", AnalyticsSignIn.BrowserDistinctId(null), "no install id: no identity, nothing sent");
            var p = AnalyticsSignIn.BrowserParameters();
            Assert.AreEqual(AnalyticsSignIn.ProviderNone, p[UGSKeys.ParamProvider]);
            Assert.AreEqual(AnalyticsSignIn.AccountBrowser, p[UGSKeys.ParamAccountType]);
        }

        [Test]
        public void ThePayloadIsExactlyTheSchemasParametersAndFrogletOnly()
        {
            string path = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Docs", "Analytics", "EVENT_SCHEMA.json"));
            var entry = (JObject)JObject.Parse(File.ReadAllText(path))["events"][UGSKeys.EventSignedIn];
            Assert.IsNotNull(entry, "signed_in is in EVENT_SCHEMA.json");
            var declared = ((JObject)entry["parameters"]).Properties().Select(x => x.Name);
            CollectionAssert.AreEquivalent(declared,
                AnalyticsSignIn.BuildParameters("username", "username", AnalyticsSignIn.HowLaunch).Keys);
            Assert.IsTrue(UgsAnalyticsSink.FrogletOnlyFields.Contains(UGSKeys.EventSignedIn), "UGS never receives it");
        }
    }
}
#endif
