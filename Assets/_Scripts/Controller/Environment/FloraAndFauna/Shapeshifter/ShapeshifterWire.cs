using System;
using System.Buffers.Binary;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A shapeshifter's FORM on the fauna stream (<see cref="FaunaExtraChannel.ShapeshifterForm"/>, channel 16;
    /// Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md §1 decision 5). The host decides every drift, step down, step up and
    /// convert; each decision travels as this, and every peer decodes the same genome from the same library, so no
    /// vertex crosses the wire.
    ///
    /// <para>Pure C# (no Unity type), little-endian, 16 bytes: the version, the epoch (one more each decision), the
    /// form it rests at or is leaving, the form it is going to (the same at rest), the live prisms of its body for this
    /// form, and the change's start (server time) and length. A puppet that joins mid-change reads how far along the
    /// turning line it is from those two.</para>
    /// </summary>
    public struct ShapeshifterFormState : IEquatable<ShapeshifterFormState>
    {
        public const byte Version = 1;
        public const int Size = 1 + 2 + 2 + 2 + 1 + 4 + 4;

        public ushort Epoch;
        public ushort Form;
        public ushort Target;
        public byte Prisms;
        public float StartTime;
        public float Seconds;

        public bool IsChanging => Target != Form;

        /// <summary>The share of the change done at server time <paramref name="now"/> (1 at rest or once it is over).</summary>
        public float ProgressAt(float now) =>
            !IsChanging || Seconds <= 0f ? 1f : Math.Clamp((now - StartTime) / Seconds, 0f, 1f);

        public void Write(Span<byte> to)
        {
            if (to.Length < Size) throw new ArgumentException($"needs {Size} bytes", nameof(to));
            to[0] = Version;
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(1), Epoch);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(3), Form);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(5), Target);
            to[7] = Prisms;
            BinaryPrimitives.WriteInt32LittleEndian(to.Slice(8), BitConverter.SingleToInt32Bits(StartTime));
            BinaryPrimitives.WriteInt32LittleEndian(to.Slice(12), BitConverter.SingleToInt32Bits(Seconds));
        }

        /// <summary>False for a payload this build cannot read (too short, or another version): the puppet keeps what it has.</summary>
        public static bool TryRead(ReadOnlySpan<byte> from, out ShapeshifterFormState state)
        {
            state = default;
            if (from.Length < Size || from[0] != Version) return false;
            state.Epoch = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(1));
            state.Form = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(3));
            state.Target = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(5));
            state.Prisms = from[7];
            state.StartTime = BitConverter.Int32BitsToSingle(BinaryPrimitives.ReadInt32LittleEndian(from.Slice(8)));
            state.Seconds = BitConverter.Int32BitsToSingle(BinaryPrimitives.ReadInt32LittleEndian(from.Slice(12)));
            return true;
        }

        /// <summary>True when <paramref name="next"/> is newer than <paramref name="last"/> (the epoch wraps at 65,536).</summary>
        public static bool IsNewer(ushort next, ushort last) => (short)(next - last) > 0;

        public bool Equals(ShapeshifterFormState o) =>
            Epoch == o.Epoch && Form == o.Form && Target == o.Target && Prisms == o.Prisms &&
            StartTime.Equals(o.StartTime) && Seconds.Equals(o.Seconds);

        public override bool Equals(object obj) => obj is ShapeshifterFormState o && Equals(o);
        public override int GetHashCode() => HashCode.Combine(Epoch, Form, Target, Prisms, StartTime, Seconds);
    }

    /// <summary>
    /// The crystals a free shapeshifter has MINTED by eating and still carries (<see cref="FaunaExtraChannel.ShapeshifterMinted"/>,
    /// channel 19; protocol 59). Each peer frees its own copy of a crystal (Docs/ECOSYSTEM_NETWORK_SYNC.md: "each peer
    /// drops its own crystal"), so a guest must know what a body carries when it dies: the host publishes this each
    /// time the set changes, and a puppet's death frees what it last read as lime, as the host's frees its own.
    /// <para>Pure C#, bytes: the version, the count, then one token (<see cref="ShapeshifterRecipes.Token"/>, 0-15) each.</para>
    /// </summary>
    public static class ShapeshifterMintedWire
    {
        public const byte Version = 1;
        /// <summary>The most tokens a payload carries (a shapeshifter carries at most four).</summary>
        public const int MostTokens = 8;
        public const int MaxSize = 2 + MostTokens;

        /// <summary>Writes <paramref name="tokens"/> (the first <see cref="MostTokens"/>) to <paramref name="to"/>; the bytes written.</summary>
        public static int Write(System.Collections.Generic.IReadOnlyList<int> tokens, Span<byte> to)
        {
            int n = Math.Min(tokens.Count, MostTokens);
            if (to.Length < 2 + n) throw new ArgumentException($"needs {2 + n} bytes", nameof(to));
            to[0] = Version;
            to[1] = (byte)n;
            for (int i = 0; i < n; i++) to[2 + i] = (byte)Math.Clamp(tokens[i], 0, 255);
            return 2 + n;
        }

        /// <summary>False for a payload this build cannot read (short, another version, or a count past its bytes):
        /// the puppet keeps what it had. <paramref name="into"/> is cleared and filled on success.</summary>
        public static bool TryRead(ReadOnlySpan<byte> from, System.Collections.Generic.List<int> into, int tokens)
        {
            if (from.Length < 2 || from[0] != Version || from[1] > MostTokens || from.Length < 2 + from[1]) return false;
            into.Clear();
            for (int i = 0; i < from[1]; i++)
                if (from[2 + i] < tokens) into.Add(from[2 + i]);
            return true;
        }
    }

    /// <summary>Which colony a <see cref="FaunaExtraChannel.ColonyTopology"/> payload describes (its first byte).</summary>
    public enum ColonyTopologyKind : byte
    {
        Kaiju = 1,
        Worm = 2,
    }

    /// <summary>What a kaiju topology says of one member (<see cref="KaijuTopologyState.FateOf"/>).</summary>
    public enum ColonyMemberFate : byte
    {
        /// <summary>It holds a station.</summary>
        Lives = 0,
        /// <summary>Its crystal was jousted out; the colony carries its prisms at its station.</summary>
        Carried = 1,
        /// <summary>It left the body alive.</summary>
        Left = 2,
        /// <summary>It died, and nothing of it is part of the body.</summary>
        Died = 3,
    }

    /// <summary>
    /// A shapeshifter colony's TOPOLOGY (<see cref="FaunaExtraChannel.ColonyTopology"/>, channel 17; plan §1 decision 6):
    /// which colony of the library it is now, which members live and the station each holds (the layout for the
    /// current count), and the anchor's orbit round its cell. Members are not streamed creatures of their own: the
    /// colony names them by a member id (0 to 127: its birth order, then the next free id for a member taken in later),
    /// and a member's prism loss travels on the colony's stream id (<see cref="ColonyMemberPrism"/>).
    ///
    /// <para>The layout for a count is the library's (<c>Colony.Layout(count)</c>), so the payload names, for each of
    /// its stations in order, the member that holds it: one byte a member. A member a puppet holds that the payload no
    /// longer names is gone: it DIED (in <see cref="DeathStyle"/>) unless <see cref="Left"/> lists it, and then it left
    /// the body alive (it went free as a shapeshifter of its own, a budded daughter took it, the body let it go) and
    /// the puppet's copy goes without a death and without a crystal. A member id the puppet does not hold yet is one
    /// the host took in (a colony grows by taking in free shapeshifters): the puppet bears it at its station.</para>
    ///
    /// <para>A station whose member's crystal was JOUSTED out names it too, with <see cref="CarriedBit"/> set (protocol
    /// 61): it is dead, and the colony carries its prisms there until it lays them down. A guest that was here saw it
    /// jousted; one that joined later has only this to tell it that the body has prisms there.</para>
    ///
    /// <para>Header <see cref="HeaderSize"/> bytes, so up to <see cref="MostMembers"/> member bytes (stations and
    /// leavers together) fit one channel; the largest colony the library holds is 100 (the kaiju bracket). No colony
    /// needs a second channel, so none is claimed.</para>
    /// </summary>
    public struct KaijuTopologyState
    {
        /// <summary>The stream's limit for one channel's payload (<c>FaunaExtraState.MaxPayload</c>; kept here so this file stays pure C#).</summary>
        public const int MaxPayload = 255;
        public const int HeaderSize = 1 + 2 + 2 + 1 + 4 * 7 + 1 + 1 + 4 + 1 + 4 * 3;
        /// <summary>The most member bytes one payload holds: its stations and its leavers together.</summary>
        public const int MostMembers = MaxPayload - HeaderSize;
        /// <summary>A station no member holds (a member died during the colony's birth, before it closed ranks).</summary>
        public const byte NoMember = 255;
        /// <summary>The highest member id. 127 is left out: carried, it would read as <see cref="NoMember"/>.</summary>
        public const byte MostMemberId = 126;
        /// <summary>On a station's byte: its member was jousted, and the colony still carries its prisms.</summary>
        public const byte CarriedBit = 128;

        /// <summary><see cref="Flags"/>: it lives INSIDE its cell (a Big or Giant colony a swarm merged into), so its
        /// circle is not held outside the membrane.</summary>
        public const byte FlagInside = 1;
        /// <summary><see cref="Flags"/>: it is leaving its cell (a Kaiju a swarm merged into): its circle widens at the
        /// leaving rate until the host removes it.</summary>
        public const byte FlagDeparting = 2;
        /// <summary><see cref="Flags"/>: it swims a serpent's path (<see cref="ShapeshifterSerpent"/>: it was born a serpent),
        /// so <see cref="Theta"/> is its head's carrier length over the radius.</summary>
        public const byte FlagPath = 4;

        public ushort Epoch;
        /// <summary>The library's index of the colony it is now.</summary>
        public ushort Colony;
        /// <summary>The orbit's lean and heading (radians, as <see cref="ShapeshifterOrbit.Around"/> takes them).</summary>
        public float Tilt, Heading;
        /// <summary>Where it is on the circle (a serpent: its head's carrier length over the radius, which does not wrap),
        /// the circle's radius now, and the colony's wave clock, all at <see cref="Time"/>.</summary>
        public float Theta, Radius, Clock;
        /// <summary>Server time of the orbit sample.</summary>
        public float Time;
        /// <summary>Server time of the last closing of ranks (the members named as moved swim from then).</summary>
        public float MovedAt;
        /// <summary>The death of the members this payload no longer names and <see cref="Left"/> does not list (a <c>LifeformDeathStyle</c>).</summary>
        public byte DeathStyle;
        /// <summary><see cref="FlagInside"/>, <see cref="FlagDeparting"/>, <see cref="FlagPath"/>.</summary>
        public byte Flags;
        /// <summary>The radius the circle is moving to (a body that shrank, a colony inside its cell, a Kaiju leaving).</summary>
        public float WantRadius;
        /// <summary>For each station of the layout in order, the member id holding it.</summary>
        public byte[] Members;
        /// <summary>The member ids that left the body alive since the last payload (never null after a read).</summary>
        public byte[] Left;
        /// <summary>A colony a swarm merged into is born the size its swarm was and grows into its own (Garrett,
        /// 2026-12-18/19; protocol 56). Its size at <see cref="Time"/>, as a share of its own (1: grown).</summary>
        public float GrowShown;
        /// <summary>The share its mass has paid for so far, which <see cref="GrowShown"/> eases to (a Big or Giant pays
        /// for the rest by eating, so this rises as it eats; 1 once paid).</summary>
        public float GrowTo;
        /// <summary>The share it was born at, which sets how fast it eases (<c>|1 - GrowFrom| / growSeconds</c> a second).</summary>
        public float GrowFrom;

        /// <summary>No growth on the wire (a payload that never set these, or a colony that is its own size).</summary>
        public bool Grown => !(GrowShown > 0f) || (GrowShown == 1f && GrowTo == 1f);

        public bool Inside => (Flags & FlagInside) != 0;
        public bool Departing => (Flags & FlagDeparting) != 0;
        public bool SwimsPath => (Flags & FlagPath) != 0;

        /// <summary>The byte of a station that carries jousted member <paramref name="id"/>.</summary>
        public static byte Carried(byte id) => id <= MostMemberId ? (byte)(id | CarriedBit) : NoMember;

        /// <summary>What station byte <paramref name="station"/> says: false when nobody holds it, else the member's id
        /// and whether it is only carried.</summary>
        public static bool TryStation(byte station, out byte id, out bool carried)
        {
            carried = station != NoMember && (station & CarriedBit) != 0;
            id = (byte)(carried ? station & ~CarriedBit : station);
            return station != NoMember;
        }

        /// <summary>What the host's body makes of the member <paramref name="id"/> a puppet holds.</summary>
        public ColonyMemberFate FateOf(byte id)
        {
            for (int k = 0; k < (Members?.Length ?? 0); k++)
                if (TryStation(Members[k], out byte at, out bool carried) && at == id)
                    return carried ? ColonyMemberFate.Carried : ColonyMemberFate.Lives;
            return Left != null && Array.IndexOf(Left, id) >= 0 ? ColonyMemberFate.Left : ColonyMemberFate.Died;
        }

        /// <summary>True while a station names a living member (a body of carried dead alone is about to be laid down).</summary>
        public bool AnyoneLives
        {
            get
            {
                for (int k = 0; k < (Members?.Length ?? 0); k++)
                    if (TryStation(Members[k], out _, out bool carried) && !carried) return true;
                return false;
            }
        }

        public int SizeOf => HeaderSize + (Members?.Length ?? 0) + (Left?.Length ?? 0);

        public bool TryWrite(Span<byte> to, out int written)
        {
            written = 0;
            int n = Members?.Length ?? 0, left = Left?.Length ?? 0;
            if (n + left > MostMembers || to.Length < HeaderSize + n + left) return false;
            to[0] = (byte)ColonyTopologyKind.Kaiju;
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(1), Epoch);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(3), Colony);
            to[5] = (byte)n;
            WireFloat.Write(to.Slice(6), Tilt);
            WireFloat.Write(to.Slice(10), Heading);
            WireFloat.Write(to.Slice(14), Theta);
            WireFloat.Write(to.Slice(18), Radius);
            WireFloat.Write(to.Slice(22), Clock);
            WireFloat.Write(to.Slice(26), Time);
            WireFloat.Write(to.Slice(30), MovedAt);
            to[34] = DeathStyle;
            to[35] = Flags;
            WireFloat.Write(to.Slice(36), WantRadius);
            to[40] = (byte)left;
            WireFloat.Write(to.Slice(41), GrowShown);
            WireFloat.Write(to.Slice(45), GrowTo);
            WireFloat.Write(to.Slice(49), GrowFrom);
            if (n > 0) Members.AsSpan(0, n).CopyTo(to.Slice(HeaderSize));
            if (left > 0) Left.AsSpan(0, left).CopyTo(to.Slice(HeaderSize + n));
            written = HeaderSize + n + left;
            return true;
        }

        public static bool TryRead(ReadOnlySpan<byte> from, out KaijuTopologyState state)
        {
            state = default;
            if (from.Length < HeaderSize || from[0] != (byte)ColonyTopologyKind.Kaiju) return false;
            int n = from[5], left = from[40];
            if (n + left > MostMembers || from.Length < HeaderSize + n + left) return false;
            state.Epoch = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(1));
            state.Colony = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(3));
            state.Tilt = WireFloat.Read(from.Slice(6));
            state.Heading = WireFloat.Read(from.Slice(10));
            state.Theta = WireFloat.Read(from.Slice(14));
            state.Radius = WireFloat.Read(from.Slice(18));
            state.Clock = WireFloat.Read(from.Slice(22));
            state.Time = WireFloat.Read(from.Slice(26));
            state.MovedAt = WireFloat.Read(from.Slice(30));
            state.DeathStyle = from[34];
            state.Flags = from[35];
            state.WantRadius = WireFloat.Read(from.Slice(36));
            state.GrowShown = WireFloat.Read(from.Slice(41));
            state.GrowTo = WireFloat.Read(from.Slice(45));
            state.GrowFrom = WireFloat.Read(from.Slice(49));
            state.Members = from.Slice(HeaderSize, n).ToArray();
            state.Left = from.Slice(HeaderSize + n, left).ToArray();
            return true;
        }
    }

    /// <summary>
    /// The worm colony's TOPOLOGY (<see cref="FaunaExtraChannel.ColonyTopology"/>, channel 17): its chain, head first,
    /// as (segment id, role) pairs, the death of segments it no longer names, and when its tail whip ends (a whip is
    /// motion the tail's danger prisms strike with, so a guest must see it). Segment ids are the server's, unique in a
    /// cell's stream, so a split's rear half is found again by the new colony on every peer. Header 9 bytes, 3 a
    /// segment: <see cref="MostSegments"/> fit one channel; the configs cap a worm at 16 (MaxSegmentsPerWorm).
    /// </summary>
    public struct WormTopologyState
    {
        public const int MaxPayload = KaijuTopologyState.MaxPayload;
        public const int HeaderSize = 1 + 2 + 1 + 1 + 4;
        public const int PerSegment = 3;
        public const int MostSegments = (MaxPayload - HeaderSize) / PerSegment;

        public ushort Epoch;
        public byte DeathStyle;
        /// <summary>Server time the tail whip ends (in the past: not whipping).</summary>
        public float WhipUntil;
        public ushort[] Ids;
        /// <summary>Each segment's <c>WormSegmentRole</c>.</summary>
        public byte[] Roles;

        public int Count => Ids?.Length ?? 0;
        public int SizeOf => HeaderSize + PerSegment * Count;

        public bool TryWrite(Span<byte> to, out int written)
        {
            written = 0;
            int n = Count;
            if (n > MostSegments || (Roles?.Length ?? 0) != n || to.Length < HeaderSize + PerSegment * n) return false;
            to[0] = (byte)ColonyTopologyKind.Worm;
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(1), Epoch);
            to[3] = (byte)n;
            to[4] = DeathStyle;
            WireFloat.Write(to.Slice(5), WhipUntil);
            for (int i = 0; i < n; i++)
            {
                BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(HeaderSize + PerSegment * i), Ids[i]);
                to[HeaderSize + PerSegment * i + 2] = Roles[i];
            }
            written = HeaderSize + PerSegment * n;
            return true;
        }

        public static bool TryRead(ReadOnlySpan<byte> from, out WormTopologyState state)
        {
            state = default;
            if (from.Length < HeaderSize || from[0] != (byte)ColonyTopologyKind.Worm) return false;
            int n = from[3];
            if (from.Length < HeaderSize + PerSegment * n) return false;
            state.Epoch = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(1));
            state.DeathStyle = from[4];
            state.WhipUntil = WireFloat.Read(from.Slice(5));
            state.Ids = new ushort[n];
            state.Roles = new byte[n];
            for (int i = 0; i < n; i++)
            {
                state.Ids[i] = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(HeaderSize + PerSegment * i));
                state.Roles[i] = from[HeaderSize + PerSegment * i + 2];
            }
            return true;
        }
    }

    /// <summary>
    /// A colony member's body prism, named on the COLONY's stream id: the stream names a prism loss by (stream id, a
    /// ushort index), and a member (a kaiju's, a worm's segment) has no stream id of its own. The member key rides the
    /// top 7 bits and the member's body-prism index the low 9.
    /// </summary>
    public static class ColonyMemberPrism
    {
        public const int PrismBits = 9;
        public const int MostMember = (1 << (16 - PrismBits)) - 1;   // 127
        public const int MostPrism = (1 << PrismBits) - 1;           // 511

        /// <summary>The colony's prism index, or -1 when either part is out of range (the loss then stays local).</summary>
        public static int Pack(int member, int prism) =>
            member < 0 || member > MostMember || prism < 0 || prism > MostPrism ? -1 : member << PrismBits | prism;

        public static void Unpack(int packed, out int member, out int prism)
        {
            member = (packed >> PrismBits) & MostMember;
            prism = packed & MostPrism;
        }

        /// <summary>A worm segment's member key: the low 7 bits of its id (the chain's topology carries the whole id).</summary>
        public static int SegmentKey(ushort segmentId) => segmentId & MostMember;

        /// <summary>
        /// The next segment id for a chain that already holds <paramref name="chainIds"/>: the first id after
        /// <paramref name="counter"/> (never 0) whose <see cref="SegmentKey"/> no segment of the chain has. Ids come
        /// from one counter for every worm, so two segments of ONE chain can be 128 ids apart (an old segment, and a
        /// regrowth after other worms took the ids between); they would then share a key, and a prism loss on either
        /// could not be told apart and was dropped, in both directions. A chain is at most 16 long, so a free key is
        /// always within 128 steps.
        /// </summary>
        public static ushort NextSegmentId(ref ushort counter, ReadOnlySpan<ushort> chainIds)
        {
            for (int tries = 0; tries <= MostMember + 1; tries++)
            {
                counter = (ushort)(counter == ushort.MaxValue ? 1 : counter + 1);
                bool taken = false;
                for (int i = 0; i < chainIds.Length && !taken; i++)
                    taken = chainIds[i] != 0 && SegmentKey(chainIds[i]) == SegmentKey(counter);
                if (!taken) return counter;
            }
            return counter;   // a chain of 128 or more: no key is free (no shipped worm is longer than 16)
        }
    }

    /// <summary>What a puppet does with a form event (<see cref="ShapeshifterFormReplica.Receive"/>).</summary>
    public enum ShapeshifterFormAction
    {
        /// <summary>Older than what it has, or unreadable: keep what it has.</summary>
        Ignore = 0,
        /// <summary>Become the event's body at once (its first event, or a body that no longer matches the host's).</summary>
        Reseat = 1,
        /// <summary>A change is still playing here: apply the event when it ends (a change is never interrupted).</summary>
        Queue = 2,
        /// <summary>Start the event's change, through the same code the host ran.</summary>
        Begin = 3,
        /// <summary>The same form at rest (its prism count may have moved): reconcile the prisms.</summary>
        Rest = 4,
    }

    /// <summary>
    /// The form's replication state, without Unity: on the AUTHORITY it numbers each decision (<see cref="Decide"/>);
    /// on a PUPPET it says what an arriving event does (<see cref="Receive"/>) and refuses every local decision
    /// (<see cref="MayDecide"/> false: no timer, no meal and no rest decides a puppet's form). Owned by
    /// <see cref="ShapeshifterFauna"/>; held by ShapeshifterTests.
    /// </summary>
    public sealed class ShapeshifterFormReplica
    {
        ShapeshifterFormState _last;
        ShapeshifterFormState _pending;
        bool _has, _hasPending;

        /// <summary>False on a puppet (set by <see cref="EnterPuppet"/>): the host decides its form.</summary>
        public bool MayDecide { get; private set; } = true;

        public bool HasState => _has;
        public ShapeshifterFormState Last => _last;

        public void EnterPuppet() => MayDecide = false;

        /// <summary>Authority: a decision was taken. Returns the event to publish (the next epoch).</summary>
        public ShapeshifterFormState Decide(int form, int target, int prisms, float startTime, float seconds)
        {
            _last = new ShapeshifterFormState
            {
                Epoch = (ushort)(_has ? _last.Epoch + 1 : 1),
                Form = (ushort)form,
                Target = (ushort)target,
                Prisms = (byte)Math.Clamp(prisms, 0, 255),
                StartTime = startTime,
                Seconds = seconds,
            };
            _has = true;
            return _last;
        }

        /// <summary>Puppet: an event arrived. <paramref name="bodyChanging"/> and <paramref name="bodyForm"/> are the
        /// puppet body's own state now.</summary>
        public ShapeshifterFormAction Receive(in ShapeshifterFormState state, bool bodyChanging, int bodyForm)
        {
            if (MayDecide) return ShapeshifterFormAction.Ignore;              // the authority never takes one
            if (_has && !ShapeshifterFormState.IsNewer(state.Epoch, _last.Epoch)) return ShapeshifterFormAction.Ignore;
            bool first = !_has;
            _last = state;
            _has = true;
            if (first) return ShapeshifterFormAction.Reseat;
            if (bodyChanging)
            {
                _pending = state;
                _hasPending = true;
                return ShapeshifterFormAction.Queue;
            }
            return Settle(state, bodyForm);
        }

        /// <summary>Puppet: the body's change ended. The queued event's action, if one waits.</summary>
        public ShapeshifterFormAction TakePending(int bodyForm, out ShapeshifterFormState state)
        {
            state = _pending;
            if (!_hasPending) return ShapeshifterFormAction.Ignore;
            _hasPending = false;
            return Settle(state, bodyForm);
        }

        static ShapeshifterFormAction Settle(in ShapeshifterFormState state, int bodyForm) =>
            state.Form != bodyForm ? ShapeshifterFormAction.Reseat
            : state.IsChanging ? ShapeshifterFormAction.Begin
            : ShapeshifterFormAction.Rest;

        /// <summary>
        /// A prism-loss index names a prism of the body the last event described (its prisms are re-indexed at every
        /// change): one past that event's count was aimed at an older body, and is dropped (S2's warning). Before the
        /// first event every index is taken (an unstreamed body).
        /// </summary>
        public bool AcceptsPrismLoss(int index) => !_has || (index >= 0 && index < _last.Prisms);
    }

    static class WireFloat
    {
        public static void Write(Span<byte> to, float v) =>
            BinaryPrimitives.WriteInt32LittleEndian(to, BitConverter.SingleToInt32Bits(v));

        public static float Read(ReadOnlySpan<byte> from) =>
            BitConverter.Int32BitsToSingle(BinaryPrimitives.ReadInt32LittleEndian(from));
    }
}
