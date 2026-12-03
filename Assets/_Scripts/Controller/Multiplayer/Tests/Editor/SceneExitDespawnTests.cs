#if UNITY_EDITOR
using System.IO;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// B53: at every scene change the host despawned a guest's vessel while the guest was still writing to it, and
    /// each write that landed after the despawn was parked by Netcode and dropped 10 s later with a
    /// <c>[Deferred OnSpawn]</c> warning (16 in <c>belac+yskha-20261201_224501</c>). These hold the fix: a guest-owned
    /// vessel is taken back before it is despawned, and the despawn waits out the writes already on the wire.
    /// </summary>
    [TestFixture]
    public class SceneExitDespawnTests
    {
        const ulong Server = 0, Guest = 1, Guest2 = 2;

        [Test]
        public void GuestOwnedObject_IsTakenBackBeforeItsDespawn()
        {
            Assert.IsTrue(SceneExitDespawn.NeedsReclaim(Guest, Server, Server), "a guest's vessel on the host");
            Assert.IsTrue(SceneExitDespawn.NeedsReclaim(Guest2, Server, Server), "a second guest's vessel on the host");
        }

        [Test]
        public void ObjectWithNoRemoteWriter_IsDespawnedAtOnce()
        {
            Assert.IsFalse(SceneExitDespawn.NeedsReclaim(Server, Server, Server), "the host's own vessel, or an AI's");
        }

        /// <summary>
        /// A write the guest sent just before it read the hand-over lands one round trip after the hand-over left,
        /// plus a network tick (30 Hz) and a frame on each side (20 fps assumed); a reliable resend adds another
        /// round trip. The wait must cover that for every round trip the game sees (US to India measured ~0.3 s).
        /// </summary>
        [TestCase(0f), TestCase(0.02f), TestCase(0.15f), TestCase(0.3f), TestCase(0.6f), TestCase(0.85f)]
        public void Grace_CoversTheLastWriteInFlight(float rtt)
        {
            const float tick = 1f / 30f, frame = 1f / 20f;
            float lastWriteLands = rtt + tick + 2f * frame + rtt; // one trip, tick, two frames, one resend
            Assert.GreaterOrEqual(SceneExitDespawn.GraceSeconds(rtt), lastWriteLands);
        }

        [Test]
        public void Grace_StaysWithinItsBounds()
        {
            Assert.AreEqual(SceneExitDespawn.MinGraceSeconds, SceneExitDespawn.GraceSeconds(0f), 1e-6f);
            Assert.AreEqual(SceneExitDespawn.MinGraceSeconds, SceneExitDespawn.GraceSeconds(-1f), 1e-6f);
            Assert.AreEqual(SceneExitDespawn.MinGraceSeconds, SceneExitDespawn.GraceSeconds(float.NaN), 1e-6f);
            Assert.AreEqual(SceneExitDespawn.MaxGraceSeconds, SceneExitDespawn.GraceSeconds(30f), 1e-6f);
        }

        /// <summary>
        /// The defect was a direct <c>Despawn</c> of every vessel at the scene exit. Both scene-exit despawns (the
        /// launch / return in SceneLoader, the Play Again reload) must go through <see cref="SceneExitDespawn"/>;
        /// a direct vessel despawn coming back to either one fails here.
        /// </summary>
        [TestCase("Assets/_Scripts/System/SceneLoader.cs", "UniTask ClearPlayerVesselReferences()")]
        [TestCase("Assets/_Scripts/Controller/Arcade/MultiplayerMiniGameControllerBase.cs", "async UniTaskVoid ExecuteSceneReloadReplay()")]
        public void SceneExit_DespawnsVesselsOnlyThroughSceneExitDespawn(string path, string signature)
        {
            Assert.IsTrue(File.Exists(path), $"{path} moved; update this test.");
            string source = File.ReadAllText(path);
            int start = source.IndexOf(signature, System.StringComparison.Ordinal);
            Assert.GreaterOrEqual(start, 0, $"'{signature}' not found in {path}; update this test.");

            string body = MethodBody(source, start);
            StringAssert.Contains("SceneExitDespawn.DespawnAsync", body,
                $"{signature} no longer despawns the vessels through SceneExitDespawn (B53).");
            Assert.IsFalse(Regex.IsMatch(body, @"\bvc\.NetworkObject\.Despawn\("),
                $"{signature} despawns a vessel directly again: a guest's writes to it will land after it is gone (B53).");
        }

        static string MethodBody(string source, int from)
        {
            int open = source.IndexOf('{', from);
            int depth = 0;
            for (int i = open; i < source.Length; i++)
            {
                if (source[i] == '{') depth++;
                else if (source[i] == '}' && --depth == 0) return source.Substring(open, i - open + 1);
            }
            return source.Substring(open);
        }
    }
}
#endif
