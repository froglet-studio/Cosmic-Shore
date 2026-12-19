using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The fauna stream's two authority branches (Docs/ECOSYSTEM_NETWORK_SYNC.md §2, §3.6): the SERVER streams a
    /// creature (<see cref="FaunaNetworkSync.ComputeShouldStream"/>), and a CLIENT skips seeding that species
    /// (<see cref="FaunaNetworkSync.ComputeClientSkipsSeeding"/>). They must agree on every input: a species the client
    /// skips but the server does not stream is shown NOWHERE on the client, and one the server streams but the client
    /// also seeds is shown TWICE (a second, divergent swarm). The planted defect is each half of that.
    /// </summary>
    public class FaunaStreamAuthorityTests
    {
        [Test]
        public void TheServerStreamsOnlyANetworkedSpeciesInAStreamedSceneCell()
        {
            Assert.IsTrue(FaunaNetworkSync.ComputeShouldStream(speciesNetworked: true, satelliteCell: false, liveServer: true, cellHasStream: true));
            Assert.IsFalse(FaunaNetworkSync.ComputeShouldStream(false, false, true, true), "a species that is not opted in was streamed");
            Assert.IsFalse(FaunaNetworkSync.ComputeShouldStream(true, true, true, true), "a peer-local satellite cell's creature was streamed");
            Assert.IsFalse(FaunaNetworkSync.ComputeShouldStream(true, false, false, true), "a client (or offline) streamed");
            Assert.IsFalse(FaunaNetworkSync.ComputeShouldStream(true, false, true, false), "a cell with no stream streamed");
        }

        [Test]
        public void AClientSkipsSeedingOnlyWhatTheServerStreams()
        {
            Assert.IsTrue(FaunaNetworkSync.ComputeClientSkipsSeeding(speciesNetworked: true, isSimAuthority: false, satelliteCell: false, cellHasStream: true));
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(true, true, false, true), "the authority stopped seeding its own species");
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(false, false, false, true), "a local species stopped seeding on a client");
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(true, false, true, true), "a satellite cell stopped seeding on a client");
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(true, false, false, false),
                "a client of a cell with no stream (the lava lamp before S1) stopped seeding: its cell would be empty");
        }

        [Test]
        public void TheTwoBranchesAgreeOnEveryInput()
        {
            // For a party of one server and one client: the client shows a species iff exactly one of {the server
            // streams it, the client seeds it} holds.
            foreach (bool networked in new[] { false, true })
            foreach (bool satellite in new[] { false, true })
            foreach (bool hasStream in new[] { false, true })
            {
                bool serverStreams = FaunaNetworkSync.ComputeShouldStream(networked, satellite, liveServer: true, hasStream);
                bool clientSkips = FaunaNetworkSync.ComputeClientSkipsSeeding(networked, isSimAuthority: false, satellite, hasStream);
                Assert.AreEqual(serverStreams, clientSkips,
                    $"networked={networked} satellite={satellite} stream={hasStream}: server streams {serverStreams}, client skips {clientSkips}");
            }
        }

        [Test]
        public void OfflineAndTheHostAreTheirOwnAuthority()
        {
            // The rule every decision site is gated on, restated for the stream: a host or an offline peer never
            // skips its own seeding (EcologyNetworkAuthorityTests holds the truth table itself).
            bool offline = FaunaNetworkSync.ComputeIsSimAuthority(networkSessionLive: false, isServer: false);
            bool host = FaunaNetworkSync.ComputeIsSimAuthority(networkSessionLive: true, isServer: true);
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(true, offline, false, true));
            Assert.IsFalse(FaunaNetworkSync.ComputeClientSkipsSeeding(true, host, false, true));
        }

        [Test]
        public void ServerSpawnOfNothingIsSafe()
        {
            Assert.DoesNotThrow(() => FaunaNetworkSync.ServerSpawn(null));
            Assert.IsFalse(FaunaPopulationSync.Streams(null));
            Assert.IsNull(FaunaPopulationSync.ForCell(null));
        }

        [Test]
        public void TheStreamFliesLightFaunaBoidsShapeshiftersAndColoniesButNotTheirMembers()
        {
            // The audit's dead-opt-in rule (Audit Stray Network Objects): an opt-in on a class the stream does not fly
            // yet would make guests skip a species their puppets cannot show.
            var made = new System.Collections.Generic.List<UnityEngine.GameObject>();
            T Make<T>() where T : Fauna
            {
                var go = new UnityEngine.GameObject(typeof(T).Name);
                made.Add(go);
                return go.AddComponent<T>();
            }
            try
            {
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<LightFauna>()));
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<GrownFauna>()));
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<Boid>()));
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<BeeFauna>()));
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<ShapeshifterFauna>()), "the form rides channel 16 (S4)");
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<ShapeshifterColony>()), "the kaiju's topology rides channel 17 (S4)");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<ShapeshifterMember>()), "a member rides its colony's topology, never on its own");
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<WormFauna>()), "the worm's topology rides channel 17 (S4)");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<WormSegmentFauna>()), "a segment rides its colony's topology");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(null));
            }
            finally
            {
                foreach (var go in made) UnityEngine.Object.DestroyImmediate(go);
            }
        }

        /// <summary>The stream spawns AFTER the cell is alive (the boot grows the lava lamp before the Relay host starts,
        /// B36), so it takes the standing population on when it spawns. The planted defect: no adoption, and a guest
        /// who joins is sent only the creatures born after the host's session started.</summary>
        [Test]
        public void TheStreamAdoptsExactlyTheStandingCreaturesABirthWouldHaveStreamed()
        {
            var networked = UnityEngine.ScriptableObject.CreateInstance<CosmicShore.Utility.FaunaConfigurationSO>();
            var local = UnityEngine.ScriptableObject.CreateInstance<CosmicShore.Utility.FaunaConfigurationSO>();
            try
            {
                networked.NetworkSynced = true;
                local.NetworkSynced = false;
                Assert.IsTrue(FaunaPopulationSync.ShouldAdopt(networked, simulatedHere: true, dying: false, alreadyOnStream: false));
                Assert.IsFalse(FaunaPopulationSync.ShouldAdopt(local, true, false, false), "an un-networked species was adopted: its guests seed their own too");
                Assert.IsFalse(FaunaPopulationSync.ShouldAdopt(null, true, false, false), "a creature with no config was adopted");
                Assert.IsFalse(FaunaPopulationSync.ShouldAdopt(networked, simulatedHere: false, false, false), "a puppet was adopted as a record");
                Assert.IsFalse(FaunaPopulationSync.ShouldAdopt(networked, true, dying: true, false), "a dying creature was adopted: its death can no longer be sent");
                Assert.IsFalse(FaunaPopulationSync.ShouldAdopt(networked, true, false, alreadyOnStream: true), "a creature was adopted twice");
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(networked);
                UnityEngine.Object.DestroyImmediate(local);
            }
        }

        /// <summary>A creature that stops is sent ONCE more at rest, then only on the keep-alive. The planted defect: no
        /// at-rest sample, and a puppet extrapolates past the stop and snaps back a second later.</summary>
        [Test]
        public void ACreatureThatStopsIsSentOnceAtRestThenOnlyOnTheKeepAlive()
        {
            Assert.IsTrue(FaunaPopulationSync.NeedsPose(unchanged: false, sentAtRest: false, sinceLastSent: 0f, keepAlive: 1f), "a moved pose was not sent");
            Assert.IsTrue(FaunaPopulationSync.NeedsPose(unchanged: true, sentAtRest: false, 0.25f, 1f), "the at-rest sample was not sent");
            Assert.IsFalse(FaunaPopulationSync.NeedsPose(unchanged: true, sentAtRest: true, 0.5f, 1f), "a creature at rest was resent inside the keep-alive");
            Assert.IsTrue(FaunaPopulationSync.NeedsPose(unchanged: true, sentAtRest: true, 1f, 1f), "the keep-alive was not sent");
        }

        /// <summary>A client's shot report names its killer, and the server sends that name on to every subscriber.</summary>
        [Test]
        public void AReportedKillerNameNoPlayerCanHaveCreditsNobody()
        {
            Assert.AreEqual("Yash", FaunaPopulationSync.SanitizeKillerName("Yash"));
            Assert.AreEqual(string.Empty, FaunaPopulationSync.SanitizeKillerName(null));
            Assert.AreEqual(new string('x', FaunaPopulationSync.MaxKillerNameChars), FaunaPopulationSync.SanitizeKillerName(new string('x', FaunaPopulationSync.MaxKillerNameChars)));
            Assert.AreEqual(string.Empty, FaunaPopulationSync.SanitizeKillerName(new string('x', FaunaPopulationSync.MaxKillerNameChars + 1)),
                "a name longer than any player's was sent on to every guest");
        }

        [Test]
        public void AnUnsetPaletteResolvesToTheConfigsOwnVariant()
        {
            Assert.AreEqual(-1, FaunaPopulationSync.ResolvePaletteIndex(null, null));
        }
    }
}
