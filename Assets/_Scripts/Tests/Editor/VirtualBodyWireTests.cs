using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using NUnit.Framework;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// S5's wire and decisions (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5, Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8-3.9): every
    /// payload and request round-trips field for field (a field missing from a write or a read reads as zero on every
    /// peer, Docs/claude/ANTI_PATTERNS.md:75), every size is what the writer writes, and each authority branch - who asks
    /// the host, how a puppet follows a census, which classes the stream flies - plants its own defect.
    /// </summary>
    public class VirtualBodyWireTests
    {
        delegate void WriteFn(FastBufferWriter w);

        static FastBufferReader RoundTrip(WriteFn write, out int written)
        {
            var w = new FastBufferWriter(64, Allocator.Temp, 4096);
            write(w);
            written = w.Length;
            var r = new FastBufferReader(w, Allocator.Temp);
            w.Dispose();
            return r;
        }

        // ── Channel 18 payloads ───────────────────────────────────────────────

        [Test]
        public void CensusRoundTripsEveryField()
        {
            var a = new VirtualBodyCensus { Live = 1000, E0 = 1, E1 = 900, E2 = 65535, E3 = 33, Form = 7, Flags = 0 };
            var bytes = new byte[VirtualBodyCensus.Size];
            Assert.AreEqual(VirtualBodyCensus.Size, a.Write(bytes));
            Assert.IsTrue(VirtualBodyCensus.TryRead(bytes, out var b));
            Assert.AreEqual(a, b);
            Assert.AreEqual(a.Live, b.Live);
            for (int e = 0; e < 4; e++) Assert.AreEqual(a[e], b[e], $"element {e}");
            Assert.AreEqual(a.Form, b.Form);
            Assert.LessOrEqual(VirtualBodyCensus.Size, FaunaExtraState.MaxPayload);
        }

        [Test]
        public void CensusSetClampsAndNamesEachElement()
        {
            var c = new VirtualBodyCensus();
            c.Set(0, 5); c.Set(1, -3); c.Set(2, 70000); c.Set(3, 9); c.Set(4, 1);
            Assert.AreEqual(5, c[0]);
            Assert.AreEqual(0, c[1]);
            Assert.AreEqual(ushort.MaxValue, c[2]);
            Assert.AreEqual(9, c[3]);
            Assert.AreEqual(0, c[4], "no fifth element");
        }

        [Test]
        public void ACensusIsNotAScarSetAndViceVersa()
        {
            var census = new byte[VirtualBodyCensus.Size];
            new VirtualBodyCensus { Live = 3 }.Write(census);
            Assert.AreEqual(-1, NcaScarSet.Read(census, new NcaScarWire[NcaScarSet.MaxScars], out _));

            var scars = new byte[NcaScarSet.SizeOf(1)];
            NcaScarSet.Write(new[] { NcaScarWire.From(1, 2, 3, 1) }, 10, scars);
            Assert.IsFalse(VirtualBodyCensus.TryRead(scars, out _));
            Assert.IsFalse(VirtualBodyCensus.TryRead(Array.Empty<byte>(), out _), "a short payload reads as nothing");
        }

        [Test]
        public void ScarSetRoundTripsTheWoundsAndTheAge()
        {
            var a = new[]
            {
                NcaScarWire.From(12.5f, 3.25f, 40.75f, 3.5f),
                NcaScarWire.From(0f, 0f, 0f, 0.0625f),
                NcaScarWire.From(255.99f, 1f, 2f, 15.9f),
            };
            var bytes = new byte[FaunaExtraState.MaxPayload];
            int n = NcaScarSet.Write(a, 4321, bytes);
            Assert.AreEqual(NcaScarSet.SizeOf(a.Length), n);
            var b = new NcaScarWire[NcaScarSet.MaxScars];
            Assert.AreEqual(a.Length, NcaScarSet.Read(new ReadOnlySpan<byte>(bytes, 0, n), b, out int steps));
            Assert.AreEqual(4321, steps);
            for (int i = 0; i < a.Length; i++) Assert.AreEqual(a[i], b[i], $"wound {i}");
        }

        [Test]
        public void AScarIsQuantizedWithinItsSteps()
        {
            var w = NcaScarWire.From(12.3456f, 7.891f, 0.1f, 3.53f);
            Assert.AreEqual(12.3456f, w.Gz, NcaScarWire.PositionStep);
            Assert.AreEqual(7.891f, w.Gy, NcaScarWire.PositionStep);
            Assert.AreEqual(0.1f, w.Gx, NcaScarWire.PositionStep);
            Assert.AreEqual(3.53f, w.Radius, NcaScarWire.RadiusStep);
        }

        [Test]
        public void AScarSetFitsOnePayloadAndKeepsTheOldestWounds()
        {
            Assert.LessOrEqual(NcaScarSet.SizeOf(NcaScarSet.MaxScars), FaunaExtraState.MaxPayload);
            var many = new NcaScarWire[NcaScarSet.MaxScars + 5];
            for (int i = 0; i < many.Length; i++) many[i] = NcaScarWire.From(i, i, i, 1f);
            var bytes = new byte[FaunaExtraState.MaxPayload];
            int n = NcaScarSet.Write(many, 0, bytes);
            Assert.AreEqual(NcaScarSet.SizeOf(NcaScarSet.MaxScars), n);
            var back = new NcaScarWire[NcaScarSet.MaxScars];
            Assert.AreEqual(NcaScarSet.MaxScars, NcaScarSet.Read(new ReadOnlySpan<byte>(bytes, 0, n), back, out _));
            Assert.AreEqual(many[0], back[0], "the oldest wound (paid first) is kept");
        }

        // ── The two requests ──────────────────────────────────────────────────

        [Test]
        public void VirtualLossRoundTripsWithAndWithoutAKiller()
        {
            foreach (var killer in new[] { "", "Pilot Seven", null })
            {
                var a = new FaunaVirtualLoss { NetId = 65001, Part = 3, X = 1, Y = 32768, Z = 65535, Killer = killer };
                var r = RoundTrip(a.Write, out int n);
                using (r)
                {
                    Assert.AreEqual(a.SizeOf, n);
                    var b = FaunaVirtualLoss.Read(r);
                    Assert.AreEqual(a, b);
                    Assert.AreEqual(a.Part, b.Part);
                    Assert.AreEqual(killer ?? string.Empty, b.Killer);
                }
            }
        }

        [Test]
        public void ToyReleaseRoundTripsEveryField()
        {
            var a = new EcologyToyRelease
            {
                Kind = EcologyToyReleaseKind.Flora, Species = 319, Domain = 3,
                Flags = EcologyToyRelease.HasPosition | EcologyToyRelease.Population, X = 7, Y = 8, Z = 65000,
            };
            var r = RoundTrip(a.Write, out int n);
            using (r)
            {
                Assert.AreEqual(EcologyToyRelease.Size, n);
                var b = EcologyToyRelease.Read(r);
                Assert.AreEqual(a, b);
                Assert.AreEqual(a.Kind, b.Kind);
                Assert.AreEqual(a.Flags, b.Flags);
            }
        }

        // ── Authority branches ────────────────────────────────────────────────

        [Test]
        public void AGuestToyAsksTheHostOnlyWhenTheLifeIsReplicatedHere()
        {
            // speciesNetworked, isSimAuthority, satelliteCell, cellReplicates, catalogNames
            Assert.IsTrue(EcologyToyRelay.ComputeGuestAsksHost(true, false, false, true, true), "a guest in a streamed cell asks");
            Assert.IsFalse(EcologyToyRelay.ComputeGuestAsksHost(true, true, false, true, true), "the host (and solo) releases itself");
            Assert.IsFalse(EcologyToyRelay.ComputeGuestAsksHost(false, false, false, true, true), "an un-opted species is every peer's own");
            Assert.IsFalse(EcologyToyRelay.ComputeGuestAsksHost(true, false, true, true, true), "a satellite cell is every peer's own");
            Assert.IsFalse(EcologyToyRelay.ComputeGuestAsksHost(true, false, false, false, true), "a cell with no stream releases locally");
            Assert.IsFalse(EcologyToyRelay.ComputeGuestAsksHost(true, false, false, true, false), "a species the catalog cannot name");
        }

        [Test]
        public void AGuestToyAsksExactlyWhereTheSpawnerWouldStandItDown()
        {
            // The mirror rule: where a guest's spawner declines a species (it would arrive on the stream), its toy must ask
            // the host - otherwise a press does nothing on a guest; where the spawner seeds locally, the toy releases locally.
            foreach (bool networked in new[] { false, true })
            foreach (bool authority in new[] { false, true })
            foreach (bool satellite in new[] { false, true })
            foreach (bool stream in new[] { false, true })
            {
                bool skips = FaunaNetworkSync.ComputeClientSkipsSeeding(networked, authority, satellite, stream);
                bool asks = EcologyToyRelay.ComputeGuestAsksHost(networked, authority, satellite, stream, catalogNames: true);
                Assert.AreEqual(skips, asks, $"networked={networked} authority={authority} satellite={satellite} stream={stream}");
            }
        }

        [Test]
        public void APuppetShedsWhatTheHostNoLongerHolds()
        {
            Assert.AreEqual(0, VirtualCensusRules.Excess(10, 10));
            Assert.AreEqual(0, VirtualCensusRules.Excess(9, 10));
            Assert.AreEqual(3, VirtualCensusRules.Excess(13, 10));
            Assert.AreEqual(5, VirtualCensusRules.Excess(5, 0), "an extinct host swarm: every puppet member goes");
        }

        [Test]
        public void APuppetIsFundedForExactlyTheMembersItLacks()
        {
            Assert.AreEqual(6f, VirtualCensusRules.Funding(5, 2, 2f, 0f), 1e-5f);
            Assert.AreEqual(4f, VirtualCensusRules.Funding(5, 2, 2f, 2f), 1e-5f, "what is banked already counts");
            Assert.AreEqual(0f, VirtualCensusRules.Funding(5, 2, 2f, 10f), "never a negative deposit");
            Assert.AreEqual(0f, VirtualCensusRules.Funding(2, 2, 2f, 0f), "holding enough: nothing");
            Assert.AreEqual(0f, VirtualCensusRules.Funding(1, 4, 2f, 0f), "holding more: nothing (it sheds instead)");
        }

        [Test]
        public void AHostPublishesAChangedCensusAtItsRateAndAnUnchangedOneNever()
        {
            Assert.IsTrue(VirtualCensusRules.ShouldPublish(true, 10f, float.NegativeInfinity, 0.5f), "the first one goes");
            Assert.IsFalse(VirtualCensusRules.ShouldPublish(true, 10.2f, 10f, 0.5f), "too soon");
            Assert.IsTrue(VirtualCensusRules.ShouldPublish(true, 10.5f, 10f, 0.5f));
            Assert.IsFalse(VirtualCensusRules.ShouldPublish(false, 100f, 10f, 0.5f), "unchanged: never");
        }

        [Test]
        public void TheStreamFliesTheSwarmAndTheNcaCreatureButNotBuildersOrSubstrates()
        {
            var made = new List<GameObject>();
            T Make<T>() where T : Fauna
            {
                var go = new GameObject(typeof(T).Name);
                made.Add(go);
                return go.AddComponent<T>();
            }
            try
            {
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<SwarmFauna>()), "its anchor + its census (S5)");
                Assert.IsTrue(FaunaNetworkSync.StreamFlies(Make<NcaCreatureFauna>()), "its pose + its wounds (S5)");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<SwarmTadpoleFauna>()), "a swarm member is its swarm's body, never its own creature");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<BuilderColonyFauna>()), "kept local: its body is the peer's own stolen prisms");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<SubstrateFauna>()), "kept local: one cell-wide core");
                Assert.IsFalse(FaunaNetworkSync.StreamFlies(Make<SubstrateAgentFauna>()));
            }
            finally
            {
                foreach (var go in made) UnityEngine.Object.DestroyImmediate(go);
            }
        }

        [Test]
        public void ASpawnMatrixLineageCloneIsNamedByTheConfigItWasClonedFrom()
        {
            var catalog = ScriptableObject.CreateInstance<EcologySpeciesCatalog>();
            var authored = ScriptableObject.CreateInstance<FaunaConfigurationSO>();
            var stranger = ScriptableObject.CreateInstance<FaunaConfigurationSO>();
            authored.name = "Authored";      // the catalog lists by name
            stranger.name = "Stranger";
            FaunaConfigurationSO clone = null;
            try
            {
                var field = typeof(EcologySpeciesCatalog).GetField("faunas",
                    System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
                Assert.NotNull(field, "the catalog's fauna list moved: update this test");
                field.SetValue(catalog, new List<SpeciesRef> { new(stranger), new(authored) });

                clone = UnityEngine.Object.Instantiate(authored);
                Assert.AreEqual(EcologySpeciesCatalog.None, catalog.IndexOf(clone), "an unregistered clone is unlisted");
                EcologySpeciesCatalog.RegisterLineageClone(clone, authored);
                Assert.AreEqual(1, catalog.IndexOf(clone));
                Assert.AreEqual(1, catalog.IndexOf(authored));
                Assert.AreEqual(0, catalog.IndexOf(stranger));
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(catalog);
                UnityEngine.Object.DestroyImmediate(authored);
                UnityEngine.Object.DestroyImmediate(stranger);
                if (clone) UnityEngine.Object.DestroyImmediate(clone);
            }
        }
    }
}
