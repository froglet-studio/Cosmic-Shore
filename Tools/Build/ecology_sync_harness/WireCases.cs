// Wire cases: the S4 cases of ShapeshifterTests that are pure (ported: that file needs UnityEditor), the shipped
// shapeshifter library against the topology's limits, and the limits the review asked about.
using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using Random = System.Random;
using SlotData = CosmicShore.Gameplay.FloraNetworkSync.FloraSlotData;

namespace EcologySyncHarness
{
    public static partial class Program
    {
        static void WireCases()
        {
            const string G = "wire";

            // ── ported from ShapeshifterTests (S4), line for line where the case is pure ──
            Case(G, "ShapeshifterTests.AFormEventRoundTrips (ported)", () =>
            {
                var sent = new ShapeshifterFormState { Epoch = 65535, Form = 301, Target = 17, Prisms = 12, StartTime = 1234.5f, Seconds = 2.25f };
                var bytes = new byte[ShapeshifterFormState.Size];
                sent.Write(bytes);
                Check(ShapeshifterFormState.TryRead(bytes, out var got) && sent.Equals(got), "every field of the form event survives the wire");
                Check(ShapeshifterFormState.Size <= FaunaExtraState.MaxPayload, "fits one channel");
                bytes[0] = 99;
                Check(!ShapeshifterFormState.TryRead(bytes, out _), "another version is refused");
                Check(!ShapeshifterFormState.TryRead(new byte[ShapeshifterFormState.Size - 1], out _), "a short payload is refused");
                Check(ShapeshifterFormState.IsNewer(0, 65535), "the epoch wraps");
                Check(MathF.Abs(new ShapeshifterFormState { Form = 1, Target = 2, StartTime = 10f, Seconds = 4f }.ProgressAt(12f) - 0.5f) < 1e-5f, "progress");
            });

            Case(G, "ShapeshifterTests.ACircleThroughAPointIsSentAsALeanAndAHeading (ported, the real ShapeshifterOrbit)", () =>
            {
                // A colony a swarm merged into circles through where the swarm met (Through); the topology carries a
                // circle as Around takes it (tilt, heading, theta). A guest's rebuilt circle must be the host's.
                var rng = new Random(20261213);
                for (int k = 0; k < 40; k++)
                {
                    float F() => (float)(rng.NextDouble() * 2.0 - 1.0);
                    float cx = 300f * F(), cy = 300f * F(), cz = 300f * F();
                    float px = cx + 900f * F(), py = cy + (k == 0 ? 0f : 900f * F()), pz = cz + 900f * F();
                    if (k == 1) { px = cx; pz = cz; }       // straight above the centre
                    var through = ShapeshifterOrbit.Through(cx, cy, cz, px, py, pz);
                    var around = through.AsAround(out float tilt, out float heading, out float theta0);
                    var rebuilt = ShapeshifterOrbit.Around(cx, cy, cz, through.Radius, tilt, heading);
                    Check(around.Radius == rebuilt.Radius, $"case {k}: the radius");
                    for (int j = 0; j < 6; j++)
                    {
                        float a = 1.3f * j, x = 12f * F(), y = 12f * F(), z = 40f * F();
                        through.Place(a, x, y, z, out float ax, out float ay, out float az, out float aqx, out float aqy, out float aqz, out float aqw);
                        rebuilt.Place(theta0 + a, x, y, z, out float bx, out float by, out float bz, out float bqx, out float bqy, out float bqz, out float bqw);
                        float off = MathF.Sqrt((ax - bx) * (ax - bx) + (ay - by) * (ay - by) + (az - bz) * (az - bz));
                        Check(off < 0.05f, $"case {k}: the rebuilt circle is {off:F3} u from the host's at angle {a:F1}");
                        float dot = MathF.Abs(aqx * bqx + aqy * bqy + aqz * bqz + aqw * bqw);
                        Check(dot > 0.9999f, $"case {k}: the rebuilt circle faces another way at angle {a:F1} (dot {dot:F5})");
                    }
                }
            });

            Case(G, "ShapeshifterTests.AKaijuTopologyRoundTripsAndTheLargestColonyFitsOneChannel (ported, shipped library)", () =>
            {
                var members = new byte[100];
                for (int i = 0; i < members.Length; i++) members[i] = (byte)(99 - i);
                members[7] = KaijuTopologyState.NoMember;
                var sent = new KaijuTopologyState
                {
                    Epoch = 7, Colony = 9, Tilt = 0.3f, Heading = 1.1f, Theta = 5f, Radius = 1500f, Clock = 33f,
                    Time = 99f, MovedAt = 97f, DeathStyle = (byte)LifeformDeathStyle.Jousted, Members = members,
                    Flags = (byte)(KaijuTopologyState.FlagInside | KaijuTopologyState.FlagPath), WantRadius = 620f, GrowShown = 0.3f, GrowTo = 0.6f, GrowFrom = 0.14f,
                    Left = new byte[] { 3, 41, 120 },
                };
                var bytes = new byte[sent.SizeOf];
                Check(sent.TryWrite(bytes, out int n) && n == bytes.Length, "written whole");
                Check(KaijuTopologyState.TryRead(bytes, out var got), "read");
                Check(sent.Epoch == got.Epoch && sent.Colony == got.Colony && sent.Tilt == got.Tilt && sent.Heading == got.Heading &&
                      sent.Theta == got.Theta && sent.Radius == got.Radius && sent.Clock == got.Clock && sent.Time == got.Time &&
                      sent.MovedAt == got.MovedAt && sent.DeathStyle == got.DeathStyle && sent.Flags == got.Flags &&
                      sent.WantRadius == got.WantRadius && sent.GrowShown == got.GrowShown && sent.GrowTo == got.GrowTo && sent.GrowFrom == got.GrowFrom, "every header field");
                Check(!got.Grown && new KaijuTopologyState().Grown && new KaijuTopologyState { GrowShown = 1f, GrowTo = 1f }.Grown,
                      "growing reads as growing; an unset or finished growth reads as grown");
                Check(got.Inside && got.SwimsPath && !got.Departing, "the flags read back as what they say");
                Check(((ReadOnlySpan<byte>)sent.Members).SequenceEqual(got.Members), "the members");
                Check(((ReadOnlySpan<byte>)sent.Left).SequenceEqual(got.Left), "the members that left alive");
                Check(!KaijuTopologyState.TryRead(bytes.AsSpan(0, bytes.Length - 1), out _), "a payload cut inside its leavers is refused");
                Check(!new KaijuTopologyState { Members = new byte[KaijuTopologyState.MostMembers], Left = new byte[1] }.TryWrite(new byte[1024], out _),
                      "stations and leavers together never pass one channel");
                Check(!WormTopologyState.TryRead(bytes, out _), "a kaiju payload is never read as a worm's");

                string path = Environment.GetEnvironmentVariable("ECOSYNC_LIBRARY");
                Check(!string.IsNullOrEmpty(path) && File.Exists(path), $"the shipped library is missing at {path}");
                var lib = ShapeshifterLibrary.Parse(File.ReadAllBytes(path));
                Check(lib.Colonies.Length > 0, "the library holds colonies");
                foreach (var colony in lib.Colonies)
                {
                    Check(colony.Hi <= KaijuTopologyState.MostMembers, $"{colony.Name} at {colony.Hi} crystals does not fit one channel");
                    Check(colony.Hi <= ColonyMemberPrism.MostMember + 1, $"{colony.Name}: member ids must fit 7 bits");
                    for (int c = colony.HurtTo; c <= colony.Hi; c++)
                        Check(colony.Layout(c).Length == c, $"{colony.Name}: the layout for {c} crystals names {colony.Layout(c).Length} stations");
                }
            });

#if !ECOSYNC_BASE
            Case(G, "ShapeshifterTests.AKaijuTopologyTellsALateJoinerWhomTheBodyCarries (ported)", () =>
            {
                var sent = new KaijuTopologyState { Epoch = 3, Members = new[] { (byte)0, KaijuTopologyState.Carried(5), KaijuTopologyState.NoMember }, Left = new byte[] { 9 } };
                var bytes = new byte[sent.SizeOf];
                Check(sent.TryWrite(bytes, out _) && KaijuTopologyState.TryRead(bytes, out sent), "round trip");
                Check(sent.FateOf(0) == ColonyMemberFate.Lives && sent.FateOf(5) == ColonyMemberFate.Carried &&
                      sent.FateOf(9) == ColonyMemberFate.Left && sent.FateOf(7) == ColonyMemberFate.Died, "each member's fate");
                Check(sent.AnyoneLives, "one lives");
                sent.Members[0] = KaijuTopologyState.NoMember;
                Check(!sent.AnyoneLives, "a body of carried dead alone is laid down");
                for (int i = 0; i <= KaijuTopologyState.MostMemberId; i++)
                {
                    Check(KaijuTopologyState.TryStation((byte)i, out byte id, out bool carried) && id == i && !carried, $"living {i}");
                    Check(KaijuTopologyState.TryStation(KaijuTopologyState.Carried((byte)i), out id, out carried) && id == i && carried, $"carried {i}");
                }
                Check(!KaijuTopologyState.TryStation(KaijuTopologyState.NoMember, out _, out _), "nobody");
            });
#endif

            Case(G, "ShapeshifterTests.AWormTopologyRoundTripsAndTheLongestWormFitsOneChannel (ported; the config scan needs assets)", () =>
            {
                var sent = new WormTopologyState
                {
                    Epoch = 3, DeathStyle = (byte)LifeformDeathStyle.Consumed, WhipUntil = 12.5f,
                    Ids = new ushort[] { 500, 7, 65000 }, Roles = new byte[] { 0, 1, 2 },
                };
                var bytes = new byte[sent.SizeOf];
                Check(sent.TryWrite(bytes, out int n) && n == bytes.Length, "written whole");
                Check(WormTopologyState.TryRead(bytes, out var got), "read");
                Check(sent.Epoch == got.Epoch && sent.DeathStyle == got.DeathStyle && sent.WhipUntil == got.WhipUntil, "header");
                Check(((ReadOnlySpan<ushort>)sent.Ids).SequenceEqual(got.Ids) && ((ReadOnlySpan<byte>)sent.Roles).SequenceEqual(got.Roles), "the chain");
                Check(!KaijuTopologyState.TryRead(bytes, out _), "a worm payload is never read as a kaiju's");
                Check(WormTopologyState.MostSegments >= 16, "MaxSegmentsPerWorm is 16 in the shipped configs (author_wildlife_liberation_assets.py)");
            });

            Case(G, "ShapeshifterTests.AMemberPrismPacksOnTheColonysStreamId (ported)", () =>
            {
                ColonyMemberPrism.Unpack(ColonyMemberPrism.Pack(99, 17), out int member, out int prism);
                Check(member == 99 && prism == 17, "round trip");
                ColonyMemberPrism.Unpack(ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember, ColonyMemberPrism.MostPrism), out member, out prism);
                Check(member == ColonyMemberPrism.MostMember && prism == ColonyMemberPrism.MostPrism, "the largest");
                Check(ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember, ColonyMemberPrism.MostPrism) <= ushort.MaxValue, "fits a ushort");
                Check(ColonyMemberPrism.Pack(ColonyMemberPrism.MostMember + 1, 0) == -1 && ColonyMemberPrism.Pack(0, ColonyMemberPrism.MostPrism + 1) == -1, "out of range is refused");
            });

            Case(G, "ShapeshifterTests.APuppetAppliesAFormEventAndRefusesALocalDrift (ported)", () =>
            {
                var host = new ShapeshifterFormReplica();
                Check(host.MayDecide, "the host decides");
                var first = host.Decide(form: 3, target: 3, prisms: 5, startTime: 0f, seconds: 0f);
                var drift = host.Decide(form: 3, target: 8, prisms: 5, startTime: 1f, seconds: 2f);
                Check(ShapeshifterFormState.IsNewer(drift.Epoch, first.Epoch), "epochs count up");
                Check(host.Receive(drift, false, 3) == ShapeshifterFormAction.Ignore, "the host never takes an event");
                var guest = new ShapeshifterFormReplica();
                guest.EnterPuppet();
                Check(!guest.MayDecide, "a puppet refuses every local drift");
                Check(guest.Receive(first, false, 40) == ShapeshifterFormAction.Reseat, "first event reseats");
                Check(guest.Receive(first, false, 3) == ShapeshifterFormAction.Ignore, "a repeated event changes nothing");
                Check(guest.Receive(drift, false, 3) == ShapeshifterFormAction.Begin, "the host's drift begins here");
                var stepDown = host.Decide(form: 8, target: 2, prisms: 4, startTime: 3f, seconds: 1f);
                Check(guest.Receive(stepDown, true, 3) == ShapeshifterFormAction.Queue, "a change is never interrupted");
                Check(guest.TakePending(8, out var pending) == ShapeshifterFormAction.Begin && pending.Equals(stepDown), "the queued event begins when the change ends");
                Check(guest.TakePending(2, out _) == ShapeshifterFormAction.Ignore, "nothing queued twice");
                Check(guest.Receive(drift, false, 2) == ShapeshifterFormAction.Ignore, "an older event is ignored");
                var mismatch = host.Decide(form: 11, target: 11, prisms: 4, startTime: 5f, seconds: 0f);
                Check(guest.Receive(mismatch, false, 2) == ShapeshifterFormAction.Reseat, "a body that no longer matches is reseated");
            });

            Case(G, "ShapeshifterTests.APrismLossPastTheCurrentFormsPrismsIsDropped (ported)", () =>
            {
                var guest = new ShapeshifterFormReplica();
                guest.EnterPuppet();
                Check(guest.AcceptsPrismLoss(30), "before any event every index is taken");
                guest.Receive(new ShapeshifterFormState { Epoch = 1, Form = 2, Target = 2, Prisms = 4 }, false, 2);
                Check(guest.AcceptsPrismLoss(0) && guest.AcceptsPrismLoss(3) && !guest.AcceptsPrismLoss(4) && !guest.AcceptsPrismLoss(-1), "the form's prism count bounds the index");
            });

            // ── the limits the review asked about ──
            Case(G, "every stream event fits one non-fragmented message (the largest: an Extra at 255 bytes)", () =>
            {
                var extra = new FaunaExtraState { NetId = 1, Channel = FaunaExtraChannel.ColonyTopology, Payload = new byte[FaunaExtraState.MaxPayload] };
                Check(1 + extra.SizeOf <= 256 + 4, $"an Extra event is {1 + extra.SizeOf} bytes");
                Check(1 + FaunaBirth.Size == 22, $"a Birth event is {1 + FaunaBirth.Size} bytes (the snapshot's price per creature)");
                Check(FaunaPoseRecord.Size == 12 && FaunaPoseBatchHeader.Size == 6, "12 bytes a pose, 6 a batch header");
                Check((1100 - FaunaPoseBatchHeader.Size) / FaunaPoseRecord.Size == 91, "91 poses to a message at the shipped 1,100");
            });

            Case(G, "an Extra payload over 255 bytes is refused at Write, never truncated", () =>
            {
                var w = new FastBufferWriter(1024, Allocator.Temp);
                bool threw = false;
                try { new FaunaExtraState { NetId = 1, Channel = FaunaExtraChannel.VirtualBody, Payload = new byte[256] }.Write(w); }
                catch (ArgumentOutOfRangeException) { threw = true; }
                Check(threw && w.Length == 0, "an oversized payload wrote bytes or did not throw");
            });

            Case(G, "pose quantization clamps outside the cube and never wraps", () =>
            {
                const float extent = 4096f;
                foreach (float v in new[] { -1e9f, -4097f, -4096f, 0f, 4096f, 4097f, 1e9f, float.PositiveInfinity, float.NegativeInfinity })
                {
                    float back = FaunaPoseQuantizer.DequantizeAxis(FaunaPoseQuantizer.QuantizeAxis(v, extent), extent);
                    float want = Mathf.Clamp(v, -extent, extent);
                    Check(MathF.Abs(back - want) <= FaunaPoseQuantizer.PositionErrorBound(extent) + 1e-3f, $"{v} came back as {back}");
                }
                ushort nan = FaunaPoseQuantizer.QuantizeAxis(float.NaN, extent);
                float nanBack = FaunaPoseQuantizer.DequantizeAxis(nan, extent);
                Check(!float.IsNaN(nanBack) && MathF.Abs(nanBack) <= extent, $"a NaN position came back as {nanBack}");
                var q = FaunaPoseQuantizer.UnpackRotation(FaunaPoseQuantizer.PackRotation(new Quaternion(float.NaN, 0, 0, 1)));
                Check(!float.IsNaN(q.x + q.y + q.z + q.w), "a NaN rotation came back as NaN");
                q = FaunaPoseQuantizer.UnpackRotation(FaunaPoseQuantizer.PackRotation(new Quaternion(0, 0, 0, 0)));
                Check(MathF.Abs(Quaternion.Dot(q, q) - 1f) < 1e-3f, "a zero rotation came back un-normalized");
            });

            Case(G, "a flora slot clamps outside its range and says so through InRange", () =>
            {
                Check(!SlotData.InRange(new Vector3(40000f, 0f, 0f)) && SlotData.InRange(new Vector3(1200f, -1200f, 1200f)), "InRange");
                var far = SlotData.Create(new Vector3(1e9f, -1e9f, 0f), Quaternion.identity, null, FloraNetworkSync.SpeciesSource.Catalog, 70000, 300,
                    Domains.Jade, Element.None, FloraNetworkSync.SlotState.Alive, false);
                Check(MathF.Abs(far.CellRelativePosition.x) <= SlotData.PositionRange + 1f && MathF.Abs(far.CellRelativePosition.y) <= SlotData.PositionRange + 1f,
                    "a far root wrapped instead of clamping");
                Check(far.Species == ushort.MaxValue && far.PaletteIndex == sbyte.MaxValue, "an oversized index is clamped, not wrapped");
            });

            Case(G, "the catalog's None names nothing, on a birth and on a slot", () =>
            {
                var world = new World();
                Check(world.Catalog.FaunaAt(CosmicShore.Utility.EcologySpeciesCatalog.None) == null, "FaunaAt(None)");
                Check(world.Catalog.FloraAt(CosmicShore.Utility.EcologySpeciesCatalog.None) == null, "FloraAt(None)");
                Check(world.Catalog.IndexOf((CosmicShore.Utility.FaunaConfigurationSO)null) == CosmicShore.Utility.EcologySpeciesCatalog.None, "IndexOf(null)");
                var stray = new CosmicShore.Utility.FaunaConfigurationSO { name = "stray" };
                Check(world.Catalog.IndexOf(stray) == CosmicShore.Utility.EcologySpeciesCatalog.None, "a config newer than the catalog is None");
                Check(world.Catalog.IndexOf(world.Shark) == 1 && world.Catalog.FaunaAt(1) == world.Shark, "a listed species keeps its index");
            });

            Case(G, "the authority, stream, seeding, swap-route, boot-wait and adoption truth tables agree on every input", () =>
            {
                foreach (bool live in new[] { false, true })
                foreach (bool server in new[] { false, true })
                {
                    bool authority = FaunaNetworkSync.ComputeIsSimAuthority(live, server);
                    Check(authority == (!live || server), "the authority rule");
                    foreach (bool hostDecides in new[] { false, true })
                    foreach (bool spawned in new[] { false, true })
                    {
                        var route = Cell.ComputeSwapRoute(authority, hostDecides, spawned);
                        if (authority) Check(route == Cell.SwapRoute.Local, "an authority (offline, solo, the host) always swaps locally");
                        if (!hostDecides) Check(route == Cell.SwapRoute.Local, "a cell whose config is not the host's swaps locally on every peer");
                        if (!authority && hostDecides) Check(route != Cell.SwapRoute.Local, "a guest of a host-decided cell swapped locally");
                        foreach (bool pin in new[] { false, true })
                        foreach (bool expired in new[] { false, true })
                        {
                            bool waits = Cell.ComputeWaitsForHostConfig(authority, hostDecides, pin, expired);
                            if (authority || !hostDecides) Check(!waits, "offline, solo, the host or an ordinary cell waited for a host config");
                            if (expired || pin) Check(!waits, "a cell waited past its pin or its deadline");
                        }
                    }
                    foreach (bool networked in new[] { false, true })
                    foreach (bool satellite in new[] { false, true })
                    foreach (bool stream in new[] { false, true })
                    {
                        bool skips = FaunaNetworkSync.ComputeClientSkipsSeeding(networked, authority, satellite, stream);
                        bool streams = FaunaNetworkSync.ComputeShouldStream(networked, satellite, live && server, stream);
                        if (authority) Check(!skips, "an authority stood its own seeding down");
                        if (!stream) Check(!skips && !streams, "a cell with no stream skipped seeding or streamed");
                        if (live && !server) Check(skips == FaunaNetworkSync.ComputeShouldStream(networked, satellite, true, stream),
                            "a guest skips exactly what its host streams");
                    }
                }
#if !ECOSYNC_BASE
                var cfg = new CosmicShore.Utility.FaunaConfigurationSO { NetworkSynced = true };
                var off = new CosmicShore.Utility.FaunaConfigurationSO { NetworkSynced = false };
                Check(FaunaPopulationSync.ShouldAdopt(cfg, true, false, false), "a standing networked creature is adopted");
                Check(!FaunaPopulationSync.ShouldAdopt(off, true, false, false) && !FaunaPopulationSync.ShouldAdopt(null, true, false, false), "an un-networked one is not");
                Check(!FaunaPopulationSync.ShouldAdopt(cfg, false, false, false), "a puppet is never adopted as a record");
                Check(!FaunaPopulationSync.ShouldAdopt(cfg, true, true, false), "a dying creature is not adopted (its death could never be sent)");
                Check(!FaunaPopulationSync.ShouldAdopt(cfg, true, false, true), "a creature already on the stream is not adopted twice");
                var plant = new CosmicShore.Utility.FloraConfigurationSO { NetworkSynced = true };
                Check(FloraNetworkSync.ShouldAdopt(plant, false) && !FloraNetworkSync.ShouldAdopt(plant, true) && !FloraNetworkSync.ShouldAdopt(null, false), "the flora adoption rule");
                Check(FloraNetworkSync.UseProfileIndex(false) && !FloraNetworkSync.UseProfileIndex(true), "a profile index is never taken mid-swap");
                Check(Cell.ComputeWorldIsTheHosts(true, true, false) && Cell.ComputeWorldIsTheHosts(false, false, false) && Cell.ComputeWorldIsTheHosts(false, true, true),
                    "an authority, an ordinary cell or a guest on the host's config was refused replicated life");
                Check(!Cell.ComputeWorldIsTheHosts(simAuthority: false, hostDecidesConfig: true, configFromHost: false),
                    "a guest still standing on its own config took replicated life into the world it is about to retire");
                Check(!FaunaPopulationSync.NeedsPose(unchanged: true, sentAtRest: true, 0.5f, 1f), "a creature at rest is not resent inside the keep-alive");
                Check(FaunaPopulationSync.NeedsPose(true, false, 0.25f, 1f), "a creature that just stopped is sent once at rest");
                Check(FaunaPopulationSync.NeedsPose(true, true, 1f, 1f) && FaunaPopulationSync.NeedsPose(false, true, 0f, 1f), "the keep-alive and a moved pose are sent");
#endif
            });

            Case(G, "the guest's config rule over every state (epoch wrap, a reset, a join over its own world)", () =>
            {
                var none = CellNetworkSync.CellConfigChoice.None;
                Check(CellNetworkSync.DecideGuestConfigAction(none, 2, false, false, -1) == CellNetworkSync.GuestConfigAction.None, "no host choice: nothing");
                var host = new CellNetworkSync.CellConfigChoice { Index = 1, Epoch = 65535 };
                Check(CellNetworkSync.DecideGuestConfigAction(host, -1, false, false, -1) == CellNetworkSync.GuestConfigAction.Pin, "no local config: pin");
                Check(CellNetworkSync.DecideGuestConfigAction(host, 1, false, false, -1) == CellNetworkSync.GuestConfigAction.Swap, "the same config grown locally before the join is still retired");
                Check(CellNetworkSync.DecideGuestConfigAction(host, 1, true, false, -1) == CellNetworkSync.GuestConfigAction.Adopt, "the boot took the pin: adopt");
                Check(CellNetworkSync.DecideGuestConfigAction(host, 1, true, false, 65535) == CellNetworkSync.GuestConfigAction.None, "already there");
                var wrapped = new CellNetworkSync.CellConfigChoice { Index = 1, Epoch = 0 };
                Check(CellNetworkSync.DecideGuestConfigAction(wrapped, 1, true, false, 65535) == CellNetworkSync.GuestConfigAction.Swap, "a reset after the epoch wrapped is still a swap");
                Check(CellNetworkSync.DecideGuestConfigAction(wrapped, 0, true, true, 65535) == CellNetworkSync.GuestConfigAction.Wait, "mid-swap: wait");
            });

            Case(G, "a cell that lost its host no longer reads as holding a host's config (the next host's is not 'adopted')", () =>
            {
                var world = new World(5);
                var host = world.NewPeer("host");
                host.Cell.BootIndex = 1;
                world.StartHost(host);
                host.Enter(); host.Cell.Boot(); host.Cell.FirstCellItem();
                var guest = world.NewPeer("guest");
                world.Join(guest);
                guest.Enter(); guest.Cell.Boot(); guest.Cell.FirstCellItem();
                world.Run(0.5f);
                Check(guest.Cell.ConfigCameFromHost && guest.Cell.Config == host.Cell.Config, "the guest did not take the host's config");
                world.Leave(guest);                                   // the host is gone; this guest's scene is NOT reloaded
                Check(!guest.Cell.ConfigCameFromHost, "the latch outlived the host: a later host on the same config would be 'adopted' over this world");
                Check(CellNetworkSync.DecideGuestConfigAction(new CellNetworkSync.CellConfigChoice { Index = 1, Epoch = 0 },
                          guest.Cell.ConfigIndexOf(guest.Cell.Config), guest.Cell.ConfigCameFromHost, false, -1) == CellNetworkSync.GuestConfigAction.Swap,
                    "a second host on the same config does not make this guest retire the first host's world");
            });

            Case(G, "no two segments of one worm chain share a member key, however far apart their ids are", () =>
            {
                Check(ColonyMemberPrism.SegmentKey(5) == ColonyMemberPrism.SegmentKey(133), "the scenario's two ids do not collide");
                ushort counter = 132;                                   // other worms took the ids up to here
                var chain = new ushort[] { 5, 6, 7 };                   // this worm's old segments
                ushort next = ColonyMemberPrism.NextSegmentId(ref counter, chain);
                Check(next != 133 && next == 136, $"a regrown segment took id {next}: its key {ColonyMemberPrism.SegmentKey(next)} is another segment's of the same chain");
                var rng = new Random(9);
                for (int round = 0; round < 2000; round++)
                {
                    counter = (ushort)rng.Next(65536);
                    var ids = new List<ushort>();
                    for (int i = 0; i < 16; i++) { ids.Add(ColonyMemberPrism.NextSegmentId(ref counter, ids.ToArray())); counter = (ushort)(counter + rng.Next(0, 400)); }
                    var keys = new HashSet<int>();
                    foreach (var id in ids) Check(id != 0 && keys.Add(ColonyMemberPrism.SegmentKey(id)), $"round {round}: two segments of one chain share key {ColonyMemberPrism.SegmentKey(id)}");
                }
            });

            Case(G, "the stand-in fauna class tree matches the shipped declarations", () =>
            {
                string root = Environment.GetEnvironmentVariable("ECOSYNC_SCRIPTS");
                Check(!string.IsNullOrEmpty(root) && Directory.Exists(root), "ECOSYNC_SCRIPTS is not set by run.sh");
                var want = new Dictionary<string, string>
                {
                    ["LightFauna"] = "Fauna", ["GrownFauna"] = "LightFauna", ["ShapeshifterFauna"] = "LightFauna", ["Boid"] = "Fauna",
                    ["BeeFauna"] = "Boid", ["ShapeshifterColony"] = "Fauna", ["ShapeshifterMember"] = "Fauna", ["WormFauna"] = "Fauna",
                    ["WormSegmentFauna"] = "Fauna", ["SwarmFauna"] = "Fauna", ["NcaCreatureFauna"] = "Fauna", ["SwarmTadpoleFauna"] = "Fauna",
                    ["BuilderColonyFauna"] = "Fauna", ["SubstrateFauna"] = "Fauna", ["SubstrateAgentFauna"] = "Fauna",
                };
                foreach (var pair in want)
                {
                    string found = null;
                    foreach (var file in Directory.GetFiles(root, pair.Key + ".cs", SearchOption.AllDirectories))
                    {
                        var m = System.Text.RegularExpressions.Regex.Match(File.ReadAllText(file),
                            @"class\s+" + pair.Key + @"\s*:\s*([A-Za-z_]+)");
                        if (m.Success) found = m.Groups[1].Value;
                    }
                    Check(found == pair.Value, $"{pair.Key} derives from {found ?? "nothing found"} in the shipped source, and from {pair.Value} in Stubs/GameStubs.cs");
                    var t = typeof(Fauna).Assembly.GetType("CosmicShore.Gameplay." + pair.Key);
                    Check(t != null && t.BaseType.Name == pair.Value, $"the stand-in {pair.Key} does not derive from {pair.Value}");
                }
            });
        }
    }
}
