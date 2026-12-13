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

        [Test]
        public void AnUnsetPaletteResolvesToTheConfigsOwnVariant()
        {
            Assert.AreEqual(-1, FaunaPopulationSync.ResolvePaletteIndex(null, null));
        }
    }
}
