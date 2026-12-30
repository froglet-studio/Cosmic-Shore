// The two-peer simulation: a host and a guest run the REAL FaunaPopulationSync, CellNetworkSync, FloraNetworkSync,
// Cell.ConfigReplication and Fauna.Replication over SimNet, through the scenarios of the recheck's step 1, and both
// books must converge. Cell.cs's boot and swap, Fauna.cs's death and damage and the shapeshifter's body are the
// models in Stubs/GameStubs.cs.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEngine;

namespace EcologySyncHarness
{
    public static partial class Program
    {
        sealed class Leash : IFaunaLeash
        {
            public bool TryGetLeashMark(out Domains domain, out float lean, out float glow) { domain = Domains.Ruby; lean = 0.5f; glow = 0.25f; return true; }
        }

        /// <summary>What a cell's spawner seeds when life starts, through the real client gates: 6 fish, 2 sharks, a
        /// shapeshifter, 3 un-networked locals; 4 cacti, 3 gyroids and a toy plant no profile lists.</summary>
        static void Seeder(World world, Cell cell)
        {
            for (int i = 0; i < 6; i++) Spawn(cell, world.Fish, new Vector3(10 + 7 * i, 3, -5), Domains.Jade, Element.Mass);
            for (int i = 0; i < 2; i++) Spawn(cell, world.Shark, new Vector3(-40, 12 * i, 30), Domains.Ruby, Element.Charge);
            Spawn(cell, world.Shifter, new Vector3(0, 60, 0), Domains.Gold, Element.Time);
            for (int i = 0; i < 3; i++) Spawn(cell, world.Local, new Vector3(100 + i, 0, 0), Domains.Jade, Element.None);
            for (int i = 0; i < 4; i++) Plant(cell, world.Cactus, new Vector3(200 + 11 * i, -30, 15), Domains.Jade, Element.Space);
            for (int i = 0; i < 3; i++) Plant(cell, world.Gyroid, new Vector3(-150, 40 + 9 * i, 80), Domains.Ruby, Element.Mass);
            Plant(cell, world.Toy, new Vector3(5, 5, 300), Domains.Gold, Element.Charge);
        }

        static Fauna Spawn(Cell cell, FaunaConfigurationSO cfg, Vector3 at, Domains domain, Element element)
        {
            var f = CellLifeSpawnerBase.SpawnFauna(cell, cfg, cell.transform.position + at, domain, element);
            if (f) f.Velocity = new Vector3(UnityEngine.Random.Range(-6f, 6f), UnityEngine.Random.Range(-6f, 6f), UnityEngine.Random.Range(-6f, 6f));
            return f;
        }

        static Flora Plant(Cell cell, FloraConfigurationSO cfg, Vector3 at, Domains domain, Element element, bool offspring = false) =>
            CellLifeSpawnerBase.SpawnFlora(cell, cfg.FloraPrefab, null, cfg, cell.transform.position + at, null,
                Quaternion.Euler(10f, 20f * at.x, 30f), new LifeformVariantPick<FloraVariantTuning>(element, cfg.Variant),
                f => { if (offspring) f.MarkOffspring(); }, domain);

        static Peer NewHost(World world, bool listenBeforeBoot = false, int bootIndex = -1)
        {
            var host = world.NewPeer("host");
            host.Cell.BootIndex = bootIndex;
            host.Cell.SeedWorld = c => Seeder(world, c);
            if (listenBeforeBoot) world.StartHost(host);
            host.Enter();
            host.Cell.Boot();
            host.Cell.FirstCellItem();
            return host;
        }

        static Peer NewGuest(World world, string name = "guest")
        {
            var guest = world.NewPeer(name);
            guest.Cell.transform.position = new Vector3(0, 0, 0);
            guest.Cell.SeedWorld = c => Seeder(world, c);
            guest.ClockError = -0.02;
            return guest;
        }

        /// <summary>A guest joins the usual way: Netcode reloads Menu_Main, the in-scene objects spawn, then Start runs.</summary>
        static Peer JoinFresh(World world, string name = "guest", bool spawnBeforeStart = true, bool crystalBeforeConfig = false)
        {
            var guest = NewGuest(world, name);
            guest.Enter();
            if (!spawnBeforeStart) { guest.Nm.StartListening(server: false); guest.Cell.Boot(); if (crystalBeforeConfig) guest.Cell.FirstCellItem(); }
            world.Join(guest);
            guest.Enter();
            if (spawnBeforeStart) { if (crystalBeforeConfig) guest.Cell.FirstCellItem(); guest.Cell.Boot(); }
            guest.Cell.FirstCellItem();
            return guest;
        }

        static void Still(Peer host) { foreach (var f in host.FaunaHere()) f.Velocity = Vector3.zero; }

        /// <summary>Every creature stops, and the lossy pose lane is given five keep-alives to say so.</summary>
        static void Settle(World world, Peer host) { Still(host); world.Run(5.5f); }

        static string Key(Flora f, Cell cell)
        {
            var p = f.transform.position - cell.transform.position;
            return $"{f.SourceConfig.name}@{MathF.Round(p.x)},{MathF.Round(p.y)},{MathF.Round(p.z)}:{f.domain}:{f.Element}:{(f.IsOffspring ? "born" : "seeded")}";
        }

        /// <summary>Both books agree: every creature the host simulates of a networked species is on its stream and has
        /// exactly one puppet on the guest (same species, element, domain, body, place and form); the guest holds no
        /// creature of a networked species that is not such a puppet; every standing plant of the host stands on the
        /// guest in the same place; and each peer keeps its own un-networked life.</summary>
        static void AssertConverged(World world, Peer host, Peer guest, string when, float positionTolerance = 0.6f, bool comparePrisms = true)
        {
            Check(world.Net.HandlerErrors.Count == 0, $"{when}: a handler threw: {string.Join("; ", world.Net.HandlerErrors.Take(3))}");
            var hostFauna = host.FaunaHere().Where(f => !f.IsDying).ToList();
            var guestFauna = guest.FaunaHere().Where(f => !f.IsDying).ToList();

            var unstreamed = hostFauna.Where(f => f.SourceConfig && f.SourceConfig.NetworkSynced && f.Stream != host.Fauna).ToList();
            Check(unstreamed.Count == 0, $"{when}: {unstreamed.Count} of the host's networked creatures are on no stream (first: {unstreamed.FirstOrDefault()?.name}): no guest will ever see them");

            var records = hostFauna.Where(f => f.Stream == host.Fauna).ToDictionary(f => f.StreamId);
            var puppets = guestFauna.Where(f => f.Stream == guest.Fauna).ToList();
            var strays = guestFauna.Where(f => f.SourceConfig && f.SourceConfig.NetworkSynced && f.Stream != guest.Fauna).ToList();
            Check(strays.Count == 0, $"{when}: the guest holds {strays.Count} creature(s) of a networked species that are not the host's puppets " +
                                     $"(first: {strays.FirstOrDefault()?.name}, {(strays.FirstOrDefault()?.IsSimAuthority == true ? "seeded locally" : "a puppet no stream holds")})");
            Check(puppets.Count == records.Count, $"{when}: the host streams {records.Count} creatures, the guest shows {puppets.Count}");
            Check(host.Fauna.StreamedCount == records.Count && guest.Fauna.StreamedCount == puppets.Count,
                $"{when}: the books ({host.Fauna.StreamedCount} records, {guest.Fauna.StreamedCount} puppets) do not match the creatures ({records.Count}, {puppets.Count})");
            foreach (var puppet in puppets)
            {
                Check(records.TryGetValue(puppet.StreamId, out var real), $"{when}: the guest's puppet {puppet.StreamId} names no creature of the host");
                Check(!puppet.IsSimAuthority, $"{when}: puppet {puppet.StreamId} simulates itself");
                Check(puppet.SourceConfig == real.SourceConfig, $"{when}: puppet {puppet.StreamId} is a {puppet.SourceConfig?.name}, the host's is a {real.SourceConfig.name}");
                Check(puppet.Element == real.Element && puppet.Domain == real.Domain,
                    $"{when}: puppet {puppet.StreamId} is {puppet.Element}/{puppet.Domain}, the host's is {real.Element}/{real.Domain}");
                float off = ((puppet.transform.position - guest.Cell.transform.position) - (real.transform.position - host.Cell.transform.position)).magnitude;
                Check(off <= positionTolerance, $"{when}: puppet {puppet.StreamId} ({real.SourceConfig.name}) is {off:F2} u from where the host's is");
                if (comparePrisms)
                    Check(puppet.LiveBodyPrisms == real.LiveBodyPrisms, $"{when}: puppet {puppet.StreamId} has {puppet.LiveBodyPrisms} body prisms, the host's has {real.LiveBodyPrisms}");
                Check(puppet.LeashMarkSeen == real.LeashMarkSeen, $"{when}: puppet {puppet.StreamId} wears leash mark {puppet.LeashMarkSeen:X}, the host's wears {real.LeashMarkSeen:X}");
                Check(puppet.HeartShown == real.HeartShown, $"{when}: puppet {puppet.StreamId} {(puppet.HeartShown ? "still shows" : "has put away")} its heart, the host's {(real.HeartShown ? "shows" : "passed")} it");
                if (real is SwarmFauna hw && puppet is SwarmFauna gw)
                    Check(gw.HasHostCensus && gw.Live == hw.Live && gw.Members.SequenceEqual(hw.Members) && gw.Form == hw.Form,
                        $"{when}: the puppet swarm holds {gw.Live} members [{string.Join(",", gw.Members)}]{(gw.HasHostCensus ? "" : " and never took a census")}, the host's {hw.Live} [{string.Join(",", hw.Members)}]");
                if (real is NcaCreatureFauna hn && puppet is NcaCreatureFauna gn)
                    Check(gn.Scars.Count == hn.Scars.Count && gn.Steps >= hn.Steps - 30,
                        $"{when}: the puppet NCA creature has {gn.Scars.Count} wounds at age {gn.Steps}, the host's {hn.Scars.Count} at {hn.Steps}");
                if (real is ShapeshifterFauna hs && puppet is ShapeshifterFauna gs)
                    Check(gs.Form == hs.Form && gs.Changing == hs.Changing && (!hs.Changing || gs.Target == hs.Target),
                        $"{when}: the puppet shapeshifter is form {gs.Form}{(gs.Changing ? "->" + gs.Target : "")}, the host's is {hs.Form}{(hs.Changing ? "->" + hs.Target : "")}");
            }

            // Un-networked species: every peer grows its own.
            int hostLocal = hostFauna.Count(f => f.SourceConfig == world.Local), guestLocal = guestFauna.Count(f => f.SourceConfig == world.Local);
            if (hostLocal > 0 && guest.Cell.IsPostInitialized) Check(guestLocal > 0, $"{when}: the guest seeded none of the un-networked species the host has {hostLocal} of");

            var hostFlora = host.FloraHere().Where(f => !f.IsDying && f.SourceConfig.NetworkSynced).Select(f => Key(f, host.Cell)).OrderBy(k => k).ToList();
            var guestFloraAll = guest.FloraHere().Where(f => !f.IsDying && f.SourceConfig.NetworkSynced).ToList();
            int seededLocally = guestFloraAll.Count(f => !f.FromReplication);
            Check(seededLocally == 0, $"{when}: the guest planted {seededLocally} plant(s) of a replicated species itself");
            var guestFlora = guestFloraAll.Select(f => Key(f, guest.Cell)).OrderBy(k => k).ToList();
            var missing = hostFlora.Except(guestFlora).ToList();
            var extra = guestFlora.Except(hostFlora).ToList();
            Check(missing.Count == 0 && extra.Count == 0 && hostFlora.Count == guestFlora.Count,
                $"{when}: the forests differ: host {hostFlora.Count}, guest {guestFlora.Count}; missing on the guest: [{string.Join(" | ", missing.Take(3))}]; only on the guest: [{string.Join(" | ", extra.Take(3))}]");
        }

        static void InvokeRpc(Peer host, Peer from, int configIndex, bool clear)
        {
            // A ServerRpc is rewritten by Netcode's code generation into a send; here its body runs on the host directly.
            host.Enter();
            var rpc = typeof(CellNetworkSync).GetMethod("RequestConfigSwap_ServerRpc", BindingFlags.Instance | BindingFlags.NonPublic);
            rpc.Invoke(host.CellSync, new object[] { configIndex, clear, new Unity.Netcode.ServerRpcParams { Receive = { SenderClientId = from.ClientId } } });
        }

        static void ScenarioCases()
        {
            const string G = "scenario";

            Case(G, "a: a guest joins a host whose lava lamp grew before its session started", () =>
            {
                var world = new World(11);
                var host = NewHost(world);                        // B36's order: the menu loads and grows first
                world.Run(3f);
                host.Enter();
                Check(host.FaunaHere().Count == 12 && host.FloraHere().Count == 8, "the host's cell did not seed");
                Check(host.FaunaHere().All(f => f.IsSimAuthority && !f.Stream), "offline, nothing is streamed and every creature is simulated here");
                // Life the session never heard of: a leash, a shifter mid-change, a dead plant, a death.
                var leashed = host.FaunaHere().First(f => f.SourceConfig == world.Fish);
                leashed.SetLeash(new Leash());
                var shifter = (ShapeshifterFauna)host.FaunaHere().First(f => f is ShapeshifterFauna);
                host.FloraHere().First(f => f.SourceConfig == world.Cactus).DieOnce();
                host.FaunaHere().Last(f => f.SourceConfig == world.Fish).Kill(LifeformDeathStyle.Withered);
                world.Run(2f);

                host.Enter();
                if (Planted == "no-adoption") host.Cell.HideStandingForSelfTest = true;
                world.StartHost(host);                            // the Relay host starts over the standing world
                host.Cell.HideStandingForSelfTest = false;
                world.Run(60f);                                   // "has run for minutes": in-session births and deaths too
                host.Enter();
                Spawn(host.Cell, world.Fish, new Vector3(-9, -9, -9), Domains.Ruby, Element.Space);
                Plant(host.Cell, world.Gyroid, new Vector3(77, 77, 77), Domains.Gold, Element.Time, offspring: true);
                host.FloraHere().First(f => f.SourceConfig == world.Gyroid).DieOnce();
                Plant(host.Cell, world.Cactus, new Vector3(-300, 0, 0), Domains.Jade, Element.None);    // takes the spent slot
                shifter.Change(9, 4f);
                world.Run(1f);

                if (Planted == "corrupt-slot") FloraFullStateCorruption = true;
                var guest = JoinFresh(world);
                FloraFullStateCorruption = false;
                world.Run(2f);
                Check(guest.Cell.Config == host.Cell.Config, $"the guest became '{guest.Cell.Config?.name}', the host is '{host.Cell.Config.name}'");
                Check(guest.Cell.ConfigCameFromHost && guest.Cell.Boots == 1 && guest.Cell.SwapsStarted == 0, "the guest tore a world down on an ordinary join");
                var puppetShifter = (ShapeshifterFauna)guest.FaunaHere().FirstOrDefault(f => f is ShapeshifterFauna);
                Check(puppetShifter != null && puppetShifter.Changing && puppetShifter.Target == 9, "a late joiner does not see the change the host's shapeshifter is in the middle of");
                world.Run(4f);
                Settle(world, host);
                AssertConverged(world, host, guest, "after the join");
                Check(world.Net.LargestByChannel.Values.All(v => v <= 1100), $"a stream message was {world.Net.LargestByChannel.Values.Max()} bytes (over maxMessageBytes)");
            });

            foreach (var (spawnFirst, crystalFirst) in new[] { (true, true), (false, false), (false, true) })
                Case(G, $"a: the guest's boot order (objects spawn {(spawnFirst ? "before" : "after")} Start, the first crystal {(crystalFirst ? "before" : "after")} the host's config)", () =>
                {
                    var world = new World(12);
                    var host = NewHost(world);
                    world.StartHost(host);
                    world.Run(2f);
                    var guest = JoinFresh(world, "guest", spawnFirst, crystalFirst);
                    world.Run(3f);
                    Check(guest.Cell.Config == host.Cell.Config && guest.Cell.IsPostInitialized, "the guest's cell never started life with the host's config");
                    Check(guest.Cell.SwapsStarted == 0, "the guest swapped on a clean join");
                    Settle(world, host);
                    AssertConverged(world, host, guest, "after the join");
                });

            Case(G, "a: the 10 s fallback fires, then the host's config arrives: the guest retires what it grew and becomes the host's", () =>
            {
                var world = new World(13);
                var host = world.NewPeer("host");
                host.Cell.SeedWorld = c => Seeder(world, c);
                world.StartHost(host);                            // listening, but its cell has not chosen yet
                var guest = JoinFresh(world);
                world.Run(9.5f);
                Check(guest.Cell.Config == null && guest.Cell.IsAwaitingHostConfig, "the guest did not hold its boot for the host");
                world.Run(1f);
                Check(guest.Cell.Config != null && !guest.Cell.ConfigCameFromHost && guest.Cell.IsPostInitialized, "the fallback did not choose locally after 10 s");
                int grownAlone = guest.FaunaHere().Count;
                Check(grownAlone > 0, "the fallback world is empty: nothing at all was seeded");
                Check(guest.FaunaHere().All(f => f.SourceConfig == world.Local), "a guest of a streamed cell seeded a networked species in the fallback");
                host.Enter();
                host.Cell.Boot(); host.Cell.FirstCellItem();      // now the host chooses, and its config reaches the guest
                world.Run(1f);
                Check(guest.Cell.SwapsStarted == 1, "the host's late config did not make the guest swap");
                world.Run(3f);
                Check(guest.Cell.Config == host.Cell.Config && guest.Cell.ConfigCameFromHost, "the guest did not become the host's config");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the late config");
            });

            Case(G, "a: a guest that joins over a world it grew itself (no scene reload) retires it first", () =>
            {
                var world = new World(14);
                var host = NewHost(world);
                world.StartHost(host);
                world.Run(2f);
                var guest = NewGuest(world);
                guest.Enter();
                guest.Cell.Boot(); guest.Cell.FirstCellItem();    // solo: it is its own authority and seeds everything
                world.Run(1f);
                Check(guest.FaunaHere().Count == 12 && guest.FloraHere().Count == 8, "the solo cell did not seed");
                world.Join(guest);
                Check(guest.Cell.SwapsStarted == 0, "the guest started its swap from inside OnNetworkSpawn, before its population syncs had spawned");
                Check(guest.FloraHere().All(f => !f.FromReplication), "the host's forest was planted into the world the guest is about to retire");
                world.Run(0.05f);
                Check(guest.Cell.SwapsStarted == 1, "the guest kept the world it grew alone");
                world.Run(4f);
                Settle(world, host);
                AssertConverged(world, host, guest, "after the join over its own world");
            });

            Case(G, "a: a guest whose cell never gets its network objects grows its own world after the fallback", () =>
            {
                var world = new World(15);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = NewGuest(world);
                guest.Nm.StartListening(server: false);           // connected, but the cell's NetworkObject never spawns here
                guest.Enter();
                Check(!FaunaNetworkSync.IsSimAuthority, "the scenario's guest is not a client");
                guest.Cell.Boot(); guest.Cell.FirstCellItem();
                world.Run(10.5f);
                Check(guest.Cell.Config != null && guest.Cell.IsPostInitialized, "the fallback never chose");
                Check(guest.FloraHere().Count == 8, $"the fallback world holds {guest.FloraHere().Count} plants of 8");
                Check(guest.FaunaHere().Count == 12, $"the fallback world holds {guest.FaunaHere().Count} creatures of 12: the networked species were stood down for a stream that never spawned");
            });

            Case(G, "a: the host's session starts while its cell is mid-swap: guests become the world it ends on", () =>
            {
                var world = new World(16);
                var host = NewHost(world, bootIndex: 0);
                host.Enter();
                host.Cell.SuctionFrames = 120;
                Check(host.Cell.RequestCellSwap(world.CellConfigs[1], true) && host.Cell.IsSwappingConfig, "the offline swap did not start");
                world.Run(0.5f);
                world.StartHost(host);                             // the Relay host comes up mid-suction (B36's order)
                var guest = JoinFresh(world);
                world.Run(8f);
                Check(host.Cell.Config == world.CellConfigs[1], "the host did not finish its swap");
                Check(guest.Cell.Config == host.Cell.Config, $"the guest stands on '{guest.Cell.Config?.name}', the host on '{host.Cell.Config.name}'");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the host's swap ended");
            });

            Case(G, "f: a replay that destroys the forest without a death does not leave its slots standing", () =>
            {
                var world = new World(63);
                var host = NewHost(world);
                world.StartHost(host);
                world.Run(1f);
                for (int round = 0; round < 3; round++)
                {
                    host.Enter();
                    foreach (var f in host.FloraHere()) UnityEngine.Object.Destroy(f.gameObject);    // Cell.ResetCell: Destroy, no Die
                    world.Run(0.2f);
                    host.Enter();
                    for (int i = 0; i < 8; i++) Plant(host.Cell, world.Cactus, new Vector3(50 + 9 * i, round, 0), Domains.Jade, Element.None);
                    world.Run(0.5f);
                }
                var guest = JoinFresh(world);
                world.Run(2f);
                Settle(world, host);
                AssertConverged(world, host, guest, "a guest that joins in round 3");
                var slots = (Unity.Netcode.NetworkList<FloraNetworkSync.FloraSlotData>)host.Flora.NetVars()[0];
                Check(slots.Count <= 9, $"the slot list holds {slots.Count} slots for a forest of 8: it grows by a forest a round");
            });

            Case(G, "b: the host swaps with a guest in; a guest's Cell Selector asks the host; a second ask mid-swap is refused", () =>
            {
                var world = new World(21);
                var host = NewHost(world, bootIndex: 0);          // Garland: its profile lists the cactus at 0, Lattice's lists it at 1
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                var other = world.CellConfigs.First(c => c != host.Cell.Config && c.name != "Bare");
                int otherIndex = world.CellConfigs.IndexOf(other);

                guest.Enter();
                Check(guest.Cell.SwapIsDecidedByHost, "a guest's swap is not routed to the host");
                Check(Cell.ComputeSwapRoute(FaunaNetworkSync.IsSimAuthority, true, guest.CellSync.IsSpawned) == Cell.SwapRoute.AskHost, "the guest's route is not AskHost");
                Check(guest.Cell.SwapsStarted == 0, "the guest swapped locally");
                InvokeRpc(host, guest, otherIndex, true);
                Check(host.Cell.SwapsStarted == 1 && host.Cell.IsSwappingConfig, "the host did not start the swap a guest asked for");
                Check(host.Fauna.StreamedCount == 0, "the host's book still names the retiring world's creatures");
                // Births already on the wire and a plant that buds during the suction (it names its species by the OLD profile).
                host.Enter();
                Check(host.Cell.Config.name == "Garland" && other.name == "Lattice", "the scenario's two worlds are not the ones whose profiles disagree");
                Plant(host.Cell, world.Cactus, new Vector3(1, 2, 3), Domains.Gold, Element.Mass);
                InvokeRpc(host, guest, 2, true);                  // a second ask before the first finishes
                Check(host.Cell.SwapsStarted == 1, "a second swap started while the first was in flight");
                world.Run(0.2f);
                Check(guest.Cell.SwapsStarted == 1, "the guest did not start the host's swap");
                world.Run(4f);
                Check(host.Cell.Config == other && guest.Cell.Config == other && guest.Cell.ConfigCameFromHost, "both peers are not the new config");
                Check(host.Cell.SwapsCompleted == 1 && guest.Cell.SwapsCompleted == 1, "a swap did not finish, or ran twice");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the swap");

                // The freestyle reset: the same config again (the epoch alone tells the guest).
                host.Enter();
                Check(host.Cell.RequestCellSwap(other, true), "the host's own reset was refused");
                world.Run(5f);
                Check(guest.Cell.SwapsCompleted == 2, "a reset to the same config did not reach the guest");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the reset");
            });

            Case(G, "b: the host swaps again while the guest is still in the first swap (a slow guest)", () =>
            {
                var world = new World(22);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                guest.Cell.SuctionFrames = 240; guest.Cell.LayFrames = 60;      // five seconds a swap on the guest
                var first = world.CellConfigs.First(c => c != host.Cell.Config && c.name != "Bare");
                host.Enter();
                host.Cell.RequestCellSwap(first, true);
                world.Run(1f);                                    // the host is done; the guest is mid-suction
                Check(!host.Cell.IsSwappingConfig && guest.Cell.IsSwappingConfig, "the timing of the scenario is off");
                var second = world.CellConfigs.First(c => c != first && c.name != "Bare");
                host.Enter();
                Check(host.Cell.RequestCellSwap(second, false), "the host's second swap was refused");
                world.Run(14f);
                Check(guest.Cell.Config == second && host.Cell.Config == second, $"the guest ended on '{guest.Cell.Config?.name}', the host on '{host.Cell.Config.name}'");
                Check(guest.Cell.SwapsCompleted == 2, $"the guest ran {guest.Cell.SwapsCompleted} swaps for the host's two");
                Settle(world, host);
                AssertConverged(world, host, guest, "after two swaps");
            });

            Case(G, "c: solo, offline and a cell with no stream keep seeding; a guest of a streamed cell does not", () =>
            {
                // Offline (no NetworkManager listening).
                var world = new World(31);
                var offline = NewHost(world);
                Check(FaunaNetworkSync.IsSimAuthority, "offline is not its own authority");
                Check(offline.FaunaHere().Count == 12 && offline.FloraHere().Count == 8, "the offline cell stood its ecology down");
                Check(offline.Cell.RequestCellSwap(world.CellConfigs[2], true), "an offline swap was routed away");

                // Solo host: listening, the server, nobody subscribed.
                world = new World(32);
                var solo = NewHost(world, listenBeforeBoot: true);
                Check(FaunaNetworkSync.IsSimAuthority, "a solo host is not its own authority");
                Check(solo.FaunaHere().Count == 12 && solo.FloraHere().Count == 8, "the solo host's cell stood its ecology down");
                Check(solo.FaunaHere().All(f => f.IsSimAuthority), "a solo host holds a puppet");
                world.Run(5f);
                Check(world.Net.NamedSent == 0, $"a solo host sent {world.Net.NamedSent} stream messages to nobody");
                Check(solo.Cell.RequestCellSwap(world.CellConfigs.First(c => c != solo.Cell.Config), true) && solo.Cell.SwapsStarted == 1, "a solo host's swap was routed away");
                world.Run(3f);
                Check(solo.FaunaHere().Count(f => !f.IsDying) == 12, "a solo host's world did not come back after a swap");

                // A cell with no network components at all (a tool scene), while this peer is a party CLIENT.
                world = new World(33);
                var host = NewHost(world, listenBeforeBoot: true);
                var tool = world.NewPeer("guest-tool-scene", networkedCell: false);
                tool.Cell.SeedWorld = c => Seeder(world, c);
                tool.Nm.StartListening(server: false);
                tool.Enter();
                Check(!FaunaNetworkSync.IsSimAuthority, "the scenario's guest is not a client");
                tool.Cell.Boot(); tool.Cell.FirstCellItem();
                Check(tool.Cell.Config != null, "a guest's un-networked cell waited for a host config that can never come");
                Check(tool.FaunaHere().Count == 12 && tool.FloraHere().Count == 8,
                    $"a guest's cell with no stream is left with {tool.FaunaHere().Count} creatures and {tool.FloraHere().Count} plants of 12 and 8");
                Check(tool.Cell.RequestCellSwap(world.CellConfigs[2], true), "a guest's un-networked cell could not swap locally");

                // A guest of a streamed cell seeds only the un-networked species.
                var guest = JoinFresh(world);
                world.Run(3f);
                if (Planted == "guest-seeds-synced")
                {
                    var rogue = UnityEngine.Object.Instantiate(world.Fish.FaunaPrefab, Vector3.zero, Quaternion.identity);
                    rogue.Initialize(guest.Cell); rogue.AssignLineage(guest.Cell, world.Fish);
                }
                Settle(world, host);
                AssertConverged(world, host, guest, "a guest of a streamed cell");
            });

            Case(G, "d: a guest leaves and rejoins; the host stops and starts again in place; nothing is left behind", () =>
            {
                var world = new World(41);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                Check(host.Fauna.SubscriberCount == 1, "the guest never subscribed");
                var leashed = host.FaunaHere().First(f => f.SourceConfig == world.Shark);
                host.Enter(); leashed.SetLeash(new Leash());
                var shifter = (ShapeshifterFauna)host.FaunaHere().First(f => f is ShapeshifterFauna);
                shifter.Change(7, 0.5f);
                world.Run(2f);

                world.Leave(guest);
                Check(host.Fauna.SubscriberCount == 0, "the host still sends to a guest that left");
                Check(guest.Nm.CustomMessagingManager == null, "the guest's NetworkManager is still up");
                world.Unload(guest);                               // the guest reloads Menu_Main on the way out
                world.Run(5f);
                Check(world.Net.HandlerErrors.Count == 0, string.Join("; ", world.Net.HandlerErrors));
                guest = JoinFresh(world, "guest again");
                world.Run(3f);
                Settle(world, host);
                AssertConverged(world, host, guest, "after the rejoin");

                // The host's session ends and a new one starts over the same standing world (a leave-party, a bounce).
                host.Enter();
                foreach (var f in host.FaunaHere()) f.Velocity = new Vector3(1, 0, 0);
                world.StopHost(host);
                Check(host.FaunaHere().All(f => f.IsSimAuthority && !f.Stream), "the host's creatures did not come off the stream with their authority intact");
                host.Enter();
                var born = Spawn(host.Cell, world.Fish, new Vector3(3, 3, 3), Domains.Jade, Element.None);    // while nothing is listening
                host.FloraHere().First(f => f.SourceConfig == world.Gyroid).DieOnce();                        // a slot the old list still names
                Check(born && !born.Stream, "a creature born with no session was put on a stream");
                world.Unload(guest);
                world.Run(2f);
                world.StartHost(host);
                world.Run(2f);
                guest = JoinFresh(world, "guest of the second session");
                world.Run(3f);
                Settle(world, host);
                AssertConverged(world, host, guest, "after the host restarted in place");
            });

            Case(G, "d: the host leaves: the guest's stream lets go cleanly (handlers gone, nothing thrown)", () =>
            {
                var world = new World(42);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                int before = guest.FaunaHere().Count(f => f.Stream == guest.Fauna);
                Check(before == 9, $"the guest holds {before} puppets of 9");
                world.StopHost(host);
                world.Run(1f);
                Check(world.Net.HandlerErrors.Count == 0, string.Join("; ", world.Net.HandlerErrors));
                Check(guest.Fauna.StreamedCount == 0, "the guest's book still names puppets after the despawn");
                guest.Enter();
                host.Enter();
                Spawn(host.Cell, world.Fish, Vector3.zero, Domains.Jade, Element.None);       // a birth after the writer was disposed
                host.FaunaHere().First().Kill(LifeformDeathStyle.Jousted, "P1");
                world.Run(1f);
            });

            Case(G, "e: a form change races a guest's shot, and a late joiner arrives mid-change", () =>
            {
                var world = new World(51);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                var shifter = (ShapeshifterFauna)host.FaunaHere().First(f => f is ShapeshifterFauna);
                var puppet = (ShapeshifterFauna)guest.FaunaHere().First(f => f is ShapeshifterFauna);
                Check(puppet.Reseats == 1 && puppet.Form == shifter.Form, "the puppet's first form event did not reseat it");
                Check(!puppet.Replica.MayDecide && !puppet.Change(4, 1f), "a puppet decided its own form");

                // The guest shoots prism 4 (of 5) at the moment the host steps to a 3-prism form: the report lands after the change.
                host.Enter();
                shifter.Shoot(3, "P1"); shifter.Shoot(4, "P1");    // the host's own shots: 3 prisms left
                shifter.Change(12, 2f);
                guest.Enter();
                puppet.Shoot(4, "P2");                             // locally already... or not: the echo decides
                world.Run(0.5f);
                Check(puppet.Changing && puppet.Target == 12, "the host's change did not start on the puppet");
                host.Enter();
                shifter.Change(13, 1f);                            // refused: a change is never interrupted
                var late = JoinFresh(world, "late");
                world.Run(0.5f);
                var latePuppet = (ShapeshifterFauna)late.FaunaHere().FirstOrDefault(f => f is ShapeshifterFauna);
                Check(latePuppet != null && latePuppet.Changing && latePuppet.Target == 12 && latePuppet.Form == 3, "the late joiner did not join the change mid-line");
                world.Run(3f);
                host.Enter();
                shifter.Grow(); shifter.Change(20, 0.5f);          // a step up
                world.Run(0.2f);
                shifter.Change(21, 0.5f);                          // refused mid-change on the host
                world.Run(3f);
                Check(shifter.Form == 20 && puppet.Form == 20 && latePuppet.Form == 20, $"forms: host {shifter.Form}, guest {puppet.Form}, late {latePuppet.Form}");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the changes", comparePrisms: false);
                AssertConverged(world, host, late, "the late joiner after the changes", comparePrisms: false);
                Check(shifter.LivePrisms == puppet.LivePrisms, $"the puppet has {puppet.LivePrisms} prisms after the last form event, the host {shifter.LivePrisms}");
            });

            Case(G, "e: a heart passed into another body is put away on every peer, and for a late joiner", () =>
            {
                var world = new World(57);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                host.Enter();
                var giver = host.FaunaHere().First(f => !f.IsDying && f.Stream == host.Fauna);
                var puppet = guest.FaunaHere().First(f => f.Stream == guest.Fauna && f.StreamId == giver.StreamId);
                Check(giver.HeartShown && puppet.HeartShown, "a creature starts with its heart showing");
                guest.Enter();
                puppet.PassHeartOn();                              // a puppet publishes nothing: only its own copy changes
                world.Run(0.5f);
                Check(giver.HeartShown, "a puppet's heart passing reached the host");
                host.Enter();
                giver.PassHeartOn();
                world.Run(0.5f);
                Check(!giver.HeartShown && !puppet.HeartShown, $"after the host passed the heart on: host {(giver.HeartShown ? "shows" : "hides")}, guest {(puppet.HeartShown ? "shows" : "hides")}");
                var late = JoinFresh(world, "late");
                world.Run(3f);
                var latePuppet = late.FaunaHere().First(f => f.Stream == late.Fauna && f.StreamId == giver.StreamId);
                Check(!latePuppet.HeartShown, "a late joiner sees a heart that was passed on before it joined");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the heart passed on");
                AssertConverged(world, host, late, "the late joiner after the heart passed on");
            });

            Case(G, "f: a guest's shot kills through the host, once, and every peer withers its own", () =>
            {
                var world = new World(61);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                var third = JoinFresh(world, "third");
                world.Run(3f);
                var target = host.FaunaHere().First(f => f.SourceConfig == world.Fish);
                ushort id = target.StreamId;
                var mine = guest.FaunaHere().First(f => f.StreamId == id);
                var theirs = third.FaunaHere().First(f => f.StreamId == id);
                if (Planted == "drop-reliable-event") { double t = world.Net.Now; world.Net.DropReliableNamed = kind => kind == "evt" && world.Net.Now > t + 0.05; }

                guest.Enter();
                mine.Shoot(0, "P2");
                Check(mine.LiveBodyPrisms == 2 && target.LiveBodyPrisms == 3, "the shot did not read at once on the shooter, or reached the host with no wire");
                world.Run(0.5f);
                Check(target.LiveBodyPrisms == 2 && theirs.LiveBodyPrisms == 2 && mine.LiveBodyPrisms == 2, "one shot did not cost one prism on every peer");
                guest.Enter(); mine.Shoot(1, "P2");
                third.Enter(); theirs.Shoot(2, "P3");             // two guests land the last two prisms in the same frame
                world.Run(0.5f);
                Check(target.IsDying && target.Deaths == 1 && target.DiedIn == LifeformDeathStyle.Withered, "the host's creature did not die of its last prism");
                Check(mine.Deaths == 1 && theirs.Deaths == 1, $"the death ran {mine.Deaths} and {theirs.Deaths} times on the guests");
                Check(target.KillsReported == 1 && mine.KillsReported == 0 && theirs.KillsReported == 0, "the kill was not credited exactly once, on the host");
                Check(target.HeartsReleased == 1 && mine.HeartsReleased == 1 && theirs.HeartsReleased == 1, "each peer drops exactly one crystal");
                Check(mine.DiedIn == target.DiedIn && theirs.DiedIn == target.DiedIn, "the death style did not replicate");
                Check(mine && theirs && target, "a husk popped out before its wither");

                // A late joiner while the husks are still withering: it is sent nothing of the dead creature.
                var late = JoinFresh(world, "late");
                world.Run(0.3f);
                Check(late.FaunaHere().All(f => f.StreamId != id), "a late joiner was sent a creature that is already dead");
                guest.Enter(); mine.Shoot(2, "P2");                // shooting the husk reports nothing
                // The host's own kill, with a style.
                var shark = host.FaunaHere().First(f => f.SourceConfig == world.Shark);
                ushort sharkId = shark.StreamId;
                host.Enter(); shark.Kill(LifeformDeathStyle.Jousted, "P1");
                world.Run(3f);
                Check(!mine && !theirs && !target, "a husk was never removed");
                Check(world.Net.HandlerErrors.Count == 0, string.Join("; ", world.Net.HandlerErrors));
                Settle(world, host);
                AssertConverged(world, host, guest, "after the deaths");
                AssertConverged(world, host, late, "the late joiner");
            });

            Case(G, "f: a teardown that is not a death removes the puppets without a wither", () =>
            {
                var world = new World(62);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                var gone = host.FaunaHere().First(f => f.SourceConfig == world.Shark);
                var puppet = guest.FaunaHere().First(f => f.StreamId == gone.StreamId);
                host.Enter();
                UnityEngine.Object.Destroy(gone.gameObject);
                world.Run(0.5f);
                Check(!puppet, "the puppet of a creature the host tore down is still there");
                Check(puppet.Deaths == 0 && puppet.HeartsReleased == 0, "a teardown dropped a crystal on the guest");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the teardown");
            });

            Case(G, "g: a killer name the size of a message is not sent on, and the shot still counts", () =>
            {
                var world = new World(71);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                var target = host.FaunaHere().First(f => f.SourceConfig == world.Shark);
                var mine = guest.FaunaHere().First(f => f.StreamId == target.StreamId);
                guest.Enter();
                mine.Shoot(0, new string('x', 620));               // 1,240 bytes of name in the guest's report
                world.Run(1f);
                Check(target.LiveBodyPrisms == 4, "the shot with the oversized name was not applied (it should count)");
                Check(world.Net.LargestByChannel["evt"] <= 1100, $"the host sent the name on to every guest in an event message of {world.Net.LargestByChannel["evt"]} bytes (the stream promises 1,100)");
                for (int i = 1; i < 5; i++) { guest.Enter(); mine.Shoot(i, new string('x', 620)); }
                world.Run(1f);
                Check(target.IsDying && target.KillsReported == 0, "a kill reported under a name no player can have was credited");
                host.Enter();
                Spawn(host.Cell, world.Fish, new Vector3(1, 1, 1), Domains.Jade, Element.None);
                world.Run(3f);
                Settle(world, host);
                AssertConverged(world, host, guest, "after the oversized name");
            });

            Case(G, "s5: a swarm and an NCA creature that stood before the session, a second session, a late joiner", () =>
            {
                var world = new World(92);
                var host = NewHost(world);
                host.Enter();
                var swarm = (SwarmFauna)Spawn(host.Cell, world.Swarm, new Vector3(0, -80, 0), Domains.Jade, Element.Mass);
                var nca = (NcaCreatureFauna)Spawn(host.Cell, world.Nca, new Vector3(0, 80, 0), Domains.Ruby, Element.Time);
                swarm.Members[2] = 25; swarm.Form = 3;
                world.Run(2f);                                    // the NCA creature grows; nothing is listening
                host.Enter(); nca.Bite(4, "P1");
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                var puppetSwarm = (SwarmFauna)guest.FaunaHere().First(f => f is SwarmFauna);
                Check(puppetSwarm.HasHostCensus, "a swarm that stood before the session never sent its census");
                Settle(world, host);
                AssertConverged(world, host, guest, "the first session");

                // The session ends and another starts over the same swarm, whose census has not changed since.
                world.Unload(guest);
                world.StopHost(host);
                world.Run(1f);
                world.StartHost(host);
                world.Run(2f);
                guest = JoinFresh(world, "guest of the second session");
                world.Run(3f);
                Settle(world, host);
                AssertConverged(world, host, guest, "the second session (nothing about the swarm or the creature changed in between)");
            });

            Case(G, "s5: a guest kills a swarm member and bites an NCA creature: the host decides, once", () =>
            {
                var world = new World(93);
                var host = NewHost(world);
                world.StartHost(host);
                host.Enter();
                var swarm = (SwarmFauna)Spawn(host.Cell, world.Swarm, new Vector3(0, -80, 0), Domains.Jade, Element.Mass);
                var nca = (NcaCreatureFauna)Spawn(host.Cell, world.Nca, new Vector3(0, 80, 0), Domains.Ruby, Element.Time);
                var guest = JoinFresh(world);
                world.Run(3f);
                var mine = (SwarmFauna)guest.FaunaHere().First(f => f is SwarmFauna);
                var myNca = (NcaCreatureFauna)guest.FaunaHere().First(f => f is NcaCreatureFauna);
                guest.Enter();
                mine.KillMember(1, mine.transform.position);
                Check(mine.Live == 39 && swarm.Live == 40, "the guest's kill did not read at once, or reached the host with no wire");
                myNca.Bite(2, "P2");
                myNca.Bite(3, new string('x', 400));
                world.Run(3f);
                Check(swarm.Live == 39 && swarm.HostSheds == 1 && swarm.Members[1] == 9, $"the host shed {swarm.HostSheds} member(s) for the guest's one kill (live {swarm.Live})");
                Check(mine.Live == 39 && mine.Laid == 0 && mine.Shed == 0, $"the guest laid {mine.Laid} phantom member(s) and shed {mine.Shed} while the host's census caught up");
                Check(nca.Bites == 2 && nca.Scars.Count == 2, $"the host took {nca.Bites} bites for the guest's two");
                Check(nca.LastBiter == "", $"a bite reported under a name no player can have was credited to '{nca.LastBiter.Substring(0, Math.Min(8, nca.LastBiter.Length))}...'");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the guest's losses");
            });

            Case(G, "s5: a guest's toy asks the host; solo, offline and an un-networked species release locally", () =>
            {
                var world = new World(94);
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(3f);
                int before = host.FaunaHere().Count(f => f.SourceConfig == world.Shark);
                guest.Enter();
                Check(EcologyToyRelay.TryAskHost(guest.Cell, world.Shark, Domains.Gold, guest.Cell.transform.position + new Vector3(40, 40, 40), population: false),
                    "a guest's toy did not ask the host for a networked creature");
                Check(!EcologyToyRelay.TryAskHost(guest.Cell, world.Local, Domains.Gold, null, false), "a guest's toy asked the host for a species nobody replicates");
                Check(EcologyToyRelay.TryAskHost(guest.Cell, world.Toy, Domains.Gold, null, population: false), "a guest's toy did not ask the host for a replicated plant");
                host.Enter();
                Check(!EcologyToyRelay.TryAskHost(host.Cell, world.Shark, Domains.Gold, null, false), "the host asked itself");
                world.Run(1f);
                var born = host.FaunaHere().Where(f => f.SourceConfig == world.Shark).ToList();
                Check(born.Count == before + 1, $"the host released {born.Count - before} creatures for the guest's one ask");
                Check(born.Any(f => f.Domain == Domains.Gold && (f.transform.position - host.Cell.transform.position - new Vector3(40, 40, 40)).magnitude < 0.5f),
                    "the host's release is not at the guest's point in the guest's colour");
                Check(host.FloraHere().Count(f => f.SourceConfig == world.Toy) == 2, "the host planted nothing for the guest's ask");

                // At the cap the host refuses (its count is the true one); a species the catalog cannot name is never asked for.
                host.Cell.FaunaCap = born.Count;
                guest.Enter();
                EcologyToyRelay.TryAskHost(guest.Cell, world.Shark, Domains.Gold, null, false);
                Check(!EcologyToyRelay.TryAskHost(guest.Cell, new FaunaConfigurationSO { name = "stray", NetworkSynced = true }, Domains.Gold, null, false),
                    "a guest asked the host for a species the catalog cannot name");
                world.Run(1f);
                Check(host.FaunaHere().Count(f => f.SourceConfig == world.Shark) == born.Count, "the host released past the species' cap");
                Settle(world, host);
                AssertConverged(world, host, guest, "after the toy releases");

                // Offline and solo: the toy releases locally (TryAskHost says no).
                var alone = new World(95);
                var solo = NewHost(alone, listenBeforeBoot: true);
                Check(!EcologyToyRelay.TryAskHost(solo.Cell, alone.Shark, Domains.Gold, null, false) && !EcologyToyRelay.TryAskHost(solo.Cell, alone.Toy, Domains.Gold, null, true),
                    "a solo host's toy asked a host");
                var off = new World(96);
                var offline = NewHost(off);
                Check(!EcologyToyRelay.TryAskHost(offline.Cell, off.Shark, Domains.Gold, null, false), "an offline toy asked a host");
            });

            Case(G, "poses: puppets follow the host through loss and reordering, and stop where it stops", () =>
            {
                // Part 1, a clean pose lane: a creature that stops is never overshot (the at-rest sample).
                var world = new World(81);
                world.Net.UnreliableLoss = 0f;
                world.Net.UnreliableDelayMax = 0.08f;             // jitter the shipped 0.35 s interpolation delay covers (0.25 + 0.08)
                if (Planted == "corrupt-pose") world.Net.CorruptNamed = (kind, data) => { if (kind == "pose" && data.Length > 12) data[9] ^= 0x40; return data; };
                var host = NewHost(world);
                world.StartHost(host);
                var guest = JoinFresh(world);
                world.Run(2f);
                host.Enter();
                var fish = host.FaunaHere().First(f => f.SourceConfig == world.Fish);
                fish.Velocity = new Vector3(30f, 0f, 0f);
                var puppet = guest.FaunaHere().First(f => f.StreamId == fish.StreamId);
                world.Run(6f);
                float lag = (fish.transform.position - puppet.transform.position).magnitude;
                Check(lag < 30f * 0.9f && lag > 30f * 0.2f, $"a moving puppet trails its creature by {lag:F1} u at 30 u/s (the interpolation delay is 0.35 s, the link up to 0.25 s)");
                fish.Velocity = Vector3.zero;
                float stopX = fish.transform.position.x, worstOvershoot = 0f;
                for (int i = 0; i < 240; i++)
                {
                    world.Step();
                    worstOvershoot = MathF.Max(worstOvershoot, puppet.transform.position.x - stopX);
                }
                Check(worstOvershoot < 0.2f, $"the puppet swam {worstOvershoot:F2} u past where its creature stopped, then came back");
                Settle(world, host);
                AssertConverged(world, host, guest, "at rest on a clean pose lane", positionTolerance: 0.25f);

                // Part 2, 30% loss and reordering: every puppet still ends where its creature is.
                world = new World(83);
                world.Net.UnreliableLoss = 0.3f;
                host = NewHost(world);
                world.StartHost(host);
                guest = JoinFresh(world);
                world.Run(8f);
                Check(world.Net.UnreliableLost > 3, "the lossy lane lost nothing: the scenario proved nothing");
                Still(host); world.Run(9f);
                AssertConverged(world, host, guest, "at rest under 30% pose loss", positionTolerance: 0.25f);
            });

            Case(G, "poses: 1,198 creatures (Wildlife Liberation's cap) join, stream and stay inside the message limit", () =>
            {
                var world = new World(82);
                var host = world.NewPeer("host");
                host.Cell.SeedWorld = c => { for (int i = 0; i < 1198; i++) Spawn(c, world.Fish, new Vector3(i % 40 * 20 - 400, i / 40 * 20 - 300, 100), Domains.Jade, Element.None); };
                world.StartHost(host);
                host.Enter(); host.Cell.Boot(); host.Cell.FirstCellItem();
                var guest = world.NewPeer("guest");
                world.Join(guest); guest.Enter(); guest.Cell.Boot(); guest.Cell.FirstCellItem();
                long before = world.Net.BytesSent;
                world.Run(1f);
                long snapshot = world.Net.BytesSent - before;
                Check(guest.Fauna.StreamedCount == 1198, $"the guest holds {guest.Fauna.StreamedCount} of 1,198 after the snapshot");
                before = world.Net.BytesSent;
                world.Run(10f);
                double perCreatureSecond = (world.Net.BytesSent - before) / 10.0 / 1198.0;
                Check(world.Net.LargestByChannel.Values.Max() <= 1100, $"the largest stream message was {world.Net.LargestByChannel.Values.Max()} bytes");
                Check(perCreatureSecond < 56.0, $"{perCreatureSecond:F1} B per creature per second while every creature swims (the plan states about 51)");
                Measured["bytes per creature per second, 1,198 swimming"] = perCreatureSecond.ToString("F1");
                Measured["late-join snapshot, 1,198 creatures (bytes)"] = snapshot.ToString();
                Settle(world, host);
                before = world.Net.BytesSent;
                world.Run(10f);
                Measured["bytes per creature per second, 1,198 at rest"] = ((world.Net.BytesSent - before) / 10.0 / 1198.0).ToString("F1");
                AssertConverged(world, host, guest, "1,198 at rest");
            });
        }

        public static readonly Dictionary<string, string> Measured = new();
        public static bool FloraFullStateCorruption;
    }
}
