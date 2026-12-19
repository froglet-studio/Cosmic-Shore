// Property / fuzz round trips of everything that crosses the wire: random payloads, truncated and oversized buffers,
// out-of-range indices. A reader may refuse (TryRead false) or throw the buffer's own overflow; it may never return
// garbage as a valid value, read past its buffer, allocate from an unchecked length, or loop.
using System;
using System.Collections.Generic;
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
        const int FuzzRounds = 20000;

        static FaunaQuantizedPose RandomPose(Random rng) => new()
        {
            X = (ushort)rng.Next(65536), Y = (ushort)rng.Next(65536), Z = (ushort)rng.Next(65536), Rotation = (uint)rng.NextInt64(1L << 32),
        };

        static FaunaIdentity RandomIdentity(Random rng) => new()
        {
            Species = (ushort)rng.Next(65536), PaletteIndex = (sbyte)rng.Next(-128, 128), Element = (byte)rng.Next(256), Domain = (byte)rng.Next(256),
        };

        static string RandomName(Random rng)
        {
            int n = rng.Next(0, 24);
            var c = new char[n];
            for (int i = 0; i < n; i++) c[i] = (char)rng.Next(1, 0xD7FF);
            return new string(c);
        }

        static void FuzzCases()
        {
            const string G = "fuzz";

            Case(G, $"FaunaBirth / Death / PrismLoss / Extra / pose batch: {FuzzRounds} random round trips each", () =>
            {
                var rng = new Random(101);
                for (int i = 0; i < FuzzRounds; i++)
                {
                    var w = new FastBufferWriter(64, Allocator.Temp, 4096);
                    var birth = new FaunaBirth { NetId = (ushort)rng.Next(65536), Identity = RandomIdentity(rng), Pose = RandomPose(rng), ServerTime = (float)(rng.NextDouble() * 1e5) };
                    var death = new FaunaDeath { NetId = (ushort)rng.Next(65536), Style = (byte)rng.Next(256) };
                    var loss = new FaunaPrismLoss { NetId = (ushort)rng.Next(65536), PrismIndex = (ushort)rng.Next(65536), Killer = rng.Next(4) == 0 ? null : RandomName(rng) };
                    var payload = new byte[rng.Next(0, 256)];
                    rng.NextBytes(payload);
                    var extra = new FaunaExtraState { NetId = (ushort)rng.Next(65536), Channel = (FaunaExtraChannel)rng.Next(256), Payload = payload };
                    var header = new FaunaPoseBatchHeader { ServerTime = (float)rng.NextDouble() * 5000f, Count = (ushort)rng.Next(1, 4) };
                    var records = new FaunaPoseRecord[header.Count];

                    birth.Write(w); death.Write(w);
                    int before = w.Length;
                    loss.Write(w);
                    Check(w.Length - before == loss.SizeOf, $"FaunaPrismLoss.SizeOf says {loss.SizeOf}, Write wrote {w.Length - before}");
                    before = w.Length;
                    extra.Write(w);
                    Check(w.Length - before == extra.SizeOf, $"FaunaExtraState.SizeOf says {extra.SizeOf}, Write wrote {w.Length - before}");
                    header.Write(w);
                    for (int k = 0; k < records.Length; k++) { records[k] = new FaunaPoseRecord { NetId = (ushort)rng.Next(65536), Pose = RandomPose(rng) }; records[k].Write(w); }

                    var r = new FastBufferReader(w, Allocator.Temp);
                    Check(FaunaBirth.Read(r).Equals(birth), "birth");
                    Check(FaunaDeath.Read(r).Equals(death), "death");
                    int at = FaunaBirth.Size + FaunaDeath.Size;
                    Check(FaunaPrismLoss.Read(r).Equals(loss), "prism loss"); at += loss.SizeOf;
                    var gotExtra = FaunaExtraState.Read(r); at += extra.SizeOf;
                    Check(gotExtra.NetId == extra.NetId && gotExtra.Channel == extra.Channel && ((ReadOnlySpan<byte>)gotExtra.Payload).SequenceEqual(payload), "extra");
                    Check(FaunaPoseBatchHeader.Read(r).Equals(header), "pose header"); at += FaunaPoseBatchHeader.Size;
                    for (int k = 0; k < records.Length; k++) { Check(FaunaPoseRecord.Read(r).Equals(records[k]), "pose record"); at += FaunaPoseRecord.Size; }
                    Check(at == w.Length, "the sizes add up to the bytes written");
                }
            });

            Case(G, $"pose quantization: {FuzzRounds} random poses inside the cube stay inside the stated error", () =>
            {
                var rng = new Random(202);
                const float extent = 4096f;
                float worstPos = 0f, worstRot = 0f;
                for (int i = 0; i < FuzzRounds; i++)
                {
                    var p = new Vector3((float)(rng.NextDouble() * 2 - 1) * extent, (float)(rng.NextDouble() * 2 - 1) * extent, (float)(rng.NextDouble() * 2 - 1) * extent);
                    var q = Quaternion.Normalize(new Quaternion((float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1));
                    var packed = FaunaPoseQuantizer.Quantize(p, q, extent);
                    var back = FaunaPoseQuantizer.DequantizePosition(packed, extent);
                    worstPos = MathF.Max(worstPos, MathF.Max(MathF.Abs(back.x - p.x), MathF.Max(MathF.Abs(back.y - p.y), MathF.Abs(back.z - p.z))));
                    worstRot = MathF.Max(worstRot, Quaternion.Angle(q, FaunaPoseQuantizer.UnpackRotation(packed.Rotation)));
                }
                Check(worstPos <= FaunaPoseQuantizer.PositionErrorBound(extent) + 2e-3f, $"worst position error {worstPos} u (stated {FaunaPoseQuantizer.PositionErrorBound(extent)})");
                Check(worstRot < 0.35f, $"worst rotation error {worstRot} degrees");
            });

            Case(G, $"flora slot: {FuzzRounds} random plantings survive packing and NetworkSerialize", () =>
            {
                var rng = new Random(303);
                var domains = (Domains[])Enum.GetValues(typeof(Domains));
                var elements = (Element[])Enum.GetValues(typeof(Element));
                for (int i = 0; i < FuzzRounds; i++)
                {
                    var p = new Vector3((float)(rng.NextDouble() * 2 - 1) * 3000f, (float)(rng.NextDouble() * 2 - 1) * 3000f, (float)(rng.NextDouble() * 2 - 1) * 3000f);
                    var q = Quaternion.Normalize(new Quaternion((float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1));
                    Vector3? up = rng.Next(2) == 0 ? null : new Vector3((float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1, (float)rng.NextDouble() * 2 - 1).normalized;
                    var source = rng.Next(2) == 0 ? FloraNetworkSync.SpeciesSource.Profile : FloraNetworkSync.SpeciesSource.Catalog;
                    int species = rng.Next(65536), palette = rng.Next(-1, 128);
                    var domain = domains[rng.Next(domains.Length)];
                    var element = elements[rng.Next(elements.Length)];
                    var state = (FloraNetworkSync.SlotState)rng.Next(3);
                    bool offspring = rng.Next(2) == 0;
                    var slot = SlotData.Create(p, q, up, source, species, palette, domain, element, state, offspring);

                    var w = new FastBufferWriter(64, Allocator.Temp);
                    w.WriteNetworkSerializable(slot);
                    Check(w.Length == SlotData.WireBytesPerSlot, "the slot's wire size");
                    var r = new FastBufferReader(w, Allocator.Temp);
                    r.ReadNetworkSerializable(out SlotData got);
                    Check(got.Equals(slot), "the slot crossed whole");
                    Check((got.CellRelativePosition - p).magnitude < 0.06f, $"position off by {(got.CellRelativePosition - p).magnitude}");
                    Check(Quaternion.Angle(got.Rotation, q) < 0.05f, $"attitude off by {Quaternion.Angle(got.Rotation, q)} degrees");
                    Check(got.Source == source && got.Species == species && got.PaletteIndex == palette, "the species");
                    Check((int)got.Domain == ((int)domain & 7), $"domain {domain} came back {got.Domain}");
                    Check((int)got.Element == ((int)element & 7), $"element {element} came back {got.Element}");
                    Check(got.State == state && got.Offspring == offspring, "state and offspring");
                    Check(got.TryGetUp(out var gotUp) == up.HasValue, "has-up");
                    if (up.HasValue) Check(Vector3.Angle(gotUp, up.Value) < 1.5f, $"up off by {Vector3.Angle(gotUp, up.Value)} degrees");
                }
            });

            Case(G, "every Domains and Element value fits the slot's 3 bits", () =>
            {
                foreach (Domains d in Enum.GetValues(typeof(Domains))) Check((int)d >= 0 && (int)d <= 7, $"Domains.{d} = {(int)d} does not fit 3 bits");
                foreach (Element e in Enum.GetValues(typeof(Element))) Check((int)e >= 0 && (int)e <= 7, $"Element.{e} = {(int)e} does not fit 3 bits");
                foreach (Domains d in Enum.GetValues(typeof(Domains))) Check((int)d <= 255, "a domain fits the identity's byte");
            });

            Case(G, $"form / kaiju / worm payloads: {FuzzRounds} random round trips, and every truncation is refused", () =>
            {
                var rng = new Random(404);
                for (int i = 0; i < FuzzRounds; i++)
                {
                    var form = new ShapeshifterFormState { Epoch = (ushort)rng.Next(65536), Form = (ushort)rng.Next(65536), Target = (ushort)rng.Next(65536), Prisms = (byte)rng.Next(256), StartTime = (float)rng.NextDouble() * 9000f, Seconds = (float)rng.NextDouble() * 10f };
                    var fb = new byte[ShapeshifterFormState.Size];
                    form.Write(fb);
                    Check(ShapeshifterFormState.TryRead(fb, out var gotForm) && gotForm.Equals(form), "form");

                    var members = new byte[rng.Next(0, KaijuTopologyState.MostMembers + 1)];
                    rng.NextBytes(members);
                    var kaiju = new KaijuTopologyState { Epoch = (ushort)rng.Next(65536), Colony = (ushort)rng.Next(65536), Tilt = 1f, Heading = 2f, Theta = 3f, Radius = 4f, Clock = 5f, Time = 6f, MovedAt = 7f, DeathStyle = (byte)rng.Next(256), Members = members };
                    var left = new byte[rng.Next(0, KaijuTopologyState.MostMembers - members.Length + 1)];
                    rng.NextBytes(left);
                    kaiju.Left = left; kaiju.Flags = (byte)rng.Next(256); kaiju.WantRadius = 8f; kaiju.GrowShown = (float)rng.NextDouble(); kaiju.GrowTo = 0.7f; kaiju.GrowFrom = 0.1f;
                    var kb = new byte[kaiju.SizeOf];
                    Check(kaiju.TryWrite(kb, out int kn) && kn == kb.Length && kn <= FaunaExtraState.MaxPayload, "kaiju written inside one channel");
                    Check(KaijuTopologyState.TryRead(kb, out var gotKaiju) && ((ReadOnlySpan<byte>)gotKaiju.Members).SequenceEqual(members) && ((ReadOnlySpan<byte>)gotKaiju.Left).SequenceEqual(left) && gotKaiju.Flags == kaiju.Flags && gotKaiju.WantRadius == kaiju.WantRadius && gotKaiju.GrowShown == kaiju.GrowShown && gotKaiju.GrowTo == kaiju.GrowTo && gotKaiju.GrowFrom == kaiju.GrowFrom && gotKaiju.Epoch == kaiju.Epoch, "kaiju");
                    int cut = rng.Next(0, kb.Length);
                    Check(!KaijuTopologyState.TryRead(kb.AsSpan(0, cut), out _), $"a kaiju payload cut to {cut} of {kb.Length} bytes was read");

                    int n = rng.Next(0, WormTopologyState.MostSegments + 1);
                    var worm = new WormTopologyState { Epoch = (ushort)rng.Next(65536), DeathStyle = (byte)rng.Next(256), WhipUntil = 9f, Ids = new ushort[n], Roles = new byte[n] };
                    for (int k = 0; k < n; k++) { worm.Ids[k] = (ushort)rng.Next(65536); worm.Roles[k] = (byte)rng.Next(3); }
                    var wb = new byte[worm.SizeOf];
                    Check(worm.TryWrite(wb, out int wn) && wn == wb.Length && wn <= FaunaExtraState.MaxPayload, "worm written inside one channel");
                    Check(WormTopologyState.TryRead(wb, out var gotWorm) && ((ReadOnlySpan<ushort>)gotWorm.Ids).SequenceEqual(worm.Ids), "worm");
                    cut = rng.Next(0, wb.Length);
                    Check(!WormTopologyState.TryRead(wb.AsSpan(0, cut), out _), $"a worm payload cut to {cut} of {wb.Length} bytes was read");
                }
                Check(!new KaijuTopologyState { Members = new byte[KaijuTopologyState.MostMembers + 1] }.TryWrite(new byte[1024], out _), "a colony over one channel is refused at write");
                Check(!new WormTopologyState { Ids = new ushort[WormTopologyState.MostSegments + 1], Roles = new byte[WormTopologyState.MostSegments + 1] }.TryWrite(new byte[1024], out _), "a worm over one channel is refused at write");
            });

            Case(G, $"random bytes into every payload reader: {FuzzRounds} buffers, none read past its end", () =>
            {
                var rng = new Random(505);
                for (int i = 0; i < FuzzRounds; i++)
                {
                    var junk = new byte[rng.Next(0, 300)];
                    rng.NextBytes(junk);
                    if (ShapeshifterFormState.TryRead(junk, out _)) Check(junk.Length >= ShapeshifterFormState.Size && junk[0] == ShapeshifterFormState.Version, "form read junk");
                    if (KaijuTopologyState.TryRead(junk, out var k)) Check(junk[0] == (byte)ColonyTopologyKind.Kaiju && KaijuTopologyState.HeaderSize + k.Members.Length + k.Left.Length <= junk.Length, "kaiju read junk past its end");
                    if (WormTopologyState.TryRead(junk, out var w)) Check(junk[0] == (byte)ColonyTopologyKind.Worm && WormTopologyState.HeaderSize + 3 * w.Count <= junk.Length, "worm read junk past its end");
                }
            });

            Case(G, $"the stream's two handlers against {FuzzRounds / 4} random and truncated messages: a clean refusal or nothing", () =>
            {
                // The real FaunaPopulationSync.OnEvents / OnPoses / OnRequest, fed bytes a peer never wrote.
                var rng = new Random(606);
                var world = new World(3);
                var host = world.NewPeer("host");
                host.Cell.Boot(); host.Cell.FirstCellItem();
                world.StartHost(host);
                var guest = world.NewPeer("guest");
                world.Join(guest);
                guest.Cell.Boot(); guest.Cell.FirstCellItem();
                world.Run(1f);
                host.Enter();
                for (int i = 0; i < 12; i++) CellLifeSpawnerBase.SpawnFauna(host.Cell, world.Fish, new Vector3(i, 0, 0), Domains.Jade, Element.None);
                world.Run(1f);
                int puppets = guest.Fauna.StreamedCount;
                Check(puppets == 12, $"the guest holds {puppets} puppets of 12 before the fuzz");

                int refused = 0, taken = 0;
                foreach (string kind in new[] { "evt", "pose", "req" })
                {
                    string channel = $"CS.FaunaStream.77.{kind}";
                    var target = kind == "req" ? host : guest;
                    target.Enter();
                    var handler = target.Nm.CustomMessagingManager.Handlers[channel];
                    for (int i = 0; i < FuzzRounds / 4; i++)
                    {
                        var junk = new byte[rng.Next(0, 64)];
                        rng.NextBytes(junk);
                        if (junk.Length > 0 && kind == "evt") junk[0] = (byte)rng.Next(0, 8);        // mostly known event kinds
                        if (junk.Length > 0 && kind == "req") junk[0] = (byte)rng.Next(0, 6);        // Subscribe, PrismLoss, VirtualLoss, ToyRelease, unknown
                        try { handler(kind == "req" ? guest.ClientId : 0, new FastBufferReader(junk, Allocator.Temp)); taken++; }
                        catch (OverflowException) { refused++; }      // the buffer's own bounds check: Netcode logs it and carries on
                    }
                }
                Check(refused > 0 && taken > 0, "the fuzz exercised neither path");
                // Whatever the junk did to the books, the stream still works: nothing is left half-applied in a way that
                // breaks the next real message.
                world.Run(0.5f);
                host.Enter();
                CellLifeSpawnerBase.SpawnFauna(host.Cell, world.Shark, new Vector3(5, 5, 5), Domains.Ruby, Element.None);
                world.Run(1f);
                Check(world.Net.HandlerErrors.Count == 0, "a real message threw after the fuzz: " + string.Join("; ", world.Net.HandlerErrors));
            });

            Case(G, "a string length past the end of the message is refused before anything is allocated", () =>
            {
                var w = new FastBufferWriter(32, Allocator.Temp);
                w.WriteValueSafe((ushort)1); w.WriteValueSafe((ushort)0); w.WriteValueSafe(uint.MaxValue);
                bool threw = false;
                try { FaunaPrismLoss.Read(new FastBufferReader(w, Allocator.Temp)); } catch (OverflowException) { threw = true; }
                Check(threw, "a PrismLoss whose killer name claims 4 billion characters was read");
            });
        }

    }
}
