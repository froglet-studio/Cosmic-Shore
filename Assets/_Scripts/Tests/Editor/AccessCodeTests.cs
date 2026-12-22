#if UNITY_EDITOR
using CosmicShore.Core;
using CosmicShore.Editor;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The access-code check (Docs/LAUNCH/ACCESS_CODES.md): which builds ask, what counts as a refusal, how long a saved
    /// code works offline, and one spelling per code. A mistake here lets everybody in or locks paying players out.
    /// </summary>
    public class AccessCodeTests
    {
        const long Day = 86400000L;
        const long Now = 1_800_000_000_000L;
        const string Code = "FROG-ABCD-EFGH-JKMN-PQRS";

        static bool Asks(string given = null, bool development = false, BuildTarget target = BuildTarget.StandaloneWindows64,
                         params string[] refs) => AccessCodeRule.Asks(given, development, target, refs);

        // ───────── Which builds ask ─────────

        [TestCase("development")]
        [TestCase("origin/development")]
        [TestCase("refs/remotes/origin/development")]
        [TestCase("build/windows")]
        [TestCase("refs/heads/build/android")]
        [TestCase("testbuild/2026-12-16")]
        public void ReleaseBuild_FromDevelopment_Asks(string sourceRef) => Assert.IsTrue(Asks(refs: sourceRef));

        [TestCase("master")]
        [TestCase("bleeding-edge")]
        [TestCase("v1.0.0")]
        [TestCase("claude/development-notes")]
        public void ReleaseBuild_FromElsewhere_DoesNotAsk(string sourceRef) => Assert.IsFalse(Asks(refs: sourceRef));

        [Test]
        public void ReleaseBuild_ThatCannotTellWhereItCameFrom_Asks() => Assert.IsTrue(Asks());

        [Test]
        public void DetachedCheckout_AsksWhenAnyNameOnTheCommitIsDevelopment() =>
            Assert.IsTrue(Asks(refs: new[] { "refs/tags/internal/2026-12-18", "refs/remotes/origin/development" }));

        [Test]
        public void DevelopmentBuilds_Phones_AndTheToybox_NeverAsk()
        {
            Assert.IsFalse(Asks(given: "on", development: true, refs: "development"));
            foreach (var target in new[] { BuildTarget.WebGL, BuildTarget.iOS, BuildTarget.Android })
            {
                Assert.IsFalse(Asks(target: target, refs: "development"));
                Assert.IsFalse(Asks(given: "on", target: target));
            }
        }

        [Test]
        public void TheExplicitSetting_Decides_AndABadOneFailsTheBuild()
        {
            Assert.IsTrue(Asks(given: "on", refs: "master"));
            Assert.IsFalse(Asks(given: " OFF ", refs: "development"));
            Assert.Throws<BuildFailedException>(() => Asks(given: "yes", refs: "development"));
        }

        [Test]
        public void TheGame_AsksOnlyWhenTheBuildSaysSo_AndTheServerHasAnAddress()
        {
            var stamp = new BuildStampData { accessCode = true };
            Assert.IsTrue(AccessCodes.IsRequiredFor(stamp, canRedeem: true));
            Assert.IsFalse(AccessCodes.IsRequiredFor(stamp, canRedeem: false));
            Assert.IsFalse(AccessCodes.IsRequiredFor(new BuildStampData(), canRedeem: true));
            Assert.IsFalse(AccessCodes.IsRequired, "the Editor never asks");
        }

        // ───────── The server's answer ─────────

        [Test]
        public void AGoodAnswer_CarriesThePurchase()
        {
            var r = AccessResult.Parse(200, "{\"ok\":true,\"kind\":\"buyer\",\"item\":\"12 Episode Tokens\",\"tokens\":12,\"lifetime\":false}");
            Assert.IsTrue(r.Accepted);
            Assert.AreEqual("12 Episode Tokens", r.Item);
            Assert.AreEqual(12, r.Tokens);
            Assert.IsFalse(r.Lifetime);
        }

        [TestCase("unknown", AccessAnswer.Unknown)]
        [TestCase("used", AccessAnswer.Used)]
        [TestCase("off", AccessAnswer.Off)]
        public void ARefusal_NamesItsReason(string reason, AccessAnswer expected) =>
            Assert.AreEqual(expected, AccessResult.Parse(403, $"{{\"ok\":false,\"reason\":\"{reason}\",\"message\":\"m\"}}").Answer);

        [TestCase(0L, "")]
        [TestCase(0L, null)]
        [TestCase(200L, "<html>Sign in to the hotel wifi</html>")]
        [TestCase(200L, "{}")]
        [TestCase(403L, "{}")]
        [TestCase(403L, "<html>Blocked</html>")]
        [TestCase(400L, "{\"message\":\"The game did not say who is playing.\"}")]
        [TestCase(500L, "{}")]
        [TestCase(502L, "{\"ok\":true}")]
        public void AnythingElse_IsUnreachable_NeverARefusalOrAPass(long status, string body)
        {
            var r = AccessResult.Parse(status, body);
            Assert.AreEqual(AccessAnswer.Unreachable, r.Answer);
            Assert.IsFalse(r.Accepted);
            Assert.IsFalse(r.Refused);
        }

        // ───────── The saved code ─────────

        [Test]
        public void OneCode_HasOneSpelling()
        {
            string plain = AccessCodeRecord.Normalize("FROG-0A1B-1C2D-3E4F-5G6H");
            Assert.AreEqual("0A1B1C2D3E4F5G6H", plain);
            Assert.AreEqual(plain, AccessCodeRecord.Normalize(" fr0g oa1b lc2d 3e4f 5g6h "));
            Assert.AreEqual(plain, AccessCodeRecord.Normalize("OAIB-IC2D-3E4F-5G6H"));
        }

        [Test]
        public void ASavedCode_SurvivesARestart_AndIsKeptOnce()
        {
            var record = new AccessCodeRecord { lastGoodUtcMs = Now };
            record.Add(Code, 1, true);
            record.Add(Code.ToLowerInvariant(), 12, false);
            var back = AccessCodeRecord.FromJson(JsonUtility.ToJson(record));
            Assert.AreEqual(1, back.codes.Count);
            Assert.AreEqual(12, back.Tokens, "the newest answer replaces the last one");
            Assert.IsFalse(back.Lifetime);
            Assert.AreEqual(Now, back.lastGoodUtcMs);
            back.Remove(Code);
            Assert.IsFalse(back.HasCode);
        }

        [Test]
        public void WhatTheCodesCarry_AddsUp_AndLeavesWithARefundedCode()
        {
            var record = new AccessCodeRecord();
            record.Add(Code, 12, false);
            record.Add("FROG-0A1B-1C2D-3E4F-5G6H", 1, true);
            Assert.AreEqual(13, record.Tokens);
            Assert.IsTrue(record.Lifetime);
            record.Remove("FROG-0A1B-1C2D-3E4F-5G6H");
            Assert.AreEqual(12, record.Tokens);
            Assert.IsFalse(record.Lifetime);
        }

        [TestCase("")]
        [TestCase(null)]
        [TestCase("not json")]
        public void AnUnreadableRecord_IsAnEmptyOne(string json) => Assert.IsFalse(AccessCodeRecord.FromJson(json).HasCode);

        [Test]
        public void Offline_ASavedCodeWorksForTheGraceDays_AndNoLonger()
        {
            var record = new AccessCodeRecord { lastGoodUtcMs = Now };
            Assert.IsFalse(record.WithinGrace(Now, 14), "no code was ever entered");
            record.Add(Code, 0, false);
            Assert.IsTrue(record.WithinGrace(Now + 14 * Day, 14));
            Assert.IsFalse(record.WithinGrace(Now + 14 * Day + 1, 14));
            Assert.IsFalse(record.WithinGrace(Now - 2 * Day, 14), "the clock was set back");
        }

        // ───────── The shipped settings ─────────

        [Test]
        public void TheShippedConfig_HasItsWords_AndAnyServerAddressIsHttps()
        {
            var config = Resources.Load<AccessCodeConfigSO>(AccessCodeConfigSO.ResourcePath);
            Assert.IsNotNull(config, "Resources/AccessCodeConfig.asset is missing");
            foreach (string word in new[] { config.Title, config.Body, config.SubmitButton, config.UnknownLine, config.UsedLine,
                                            config.OffLine, config.UnreachableLine, config.OfflineTooLongLine, config.TeamTitle })
                Assert.IsNotEmpty(word);
            Assert.IsTrue(config.ServerUrl.Length == 0 || config.ServerUrl.StartsWith("https://"), config.ServerUrl);
            Assert.Greater(config.OfflineGraceDays, 0);
        }
    }
}
#endif
