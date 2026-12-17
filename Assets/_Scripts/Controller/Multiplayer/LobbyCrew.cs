using System;
using System.Collections.Generic;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The seat a person picked in the lobby (the configure window's crew stage, Docs/MENU_REDESIGN_B.md Rev 170 B): on
    /// the hull a friend flies (<see cref="Helm"/> is that friend's client id) or on their own hull's gunner seat
    /// (<see cref="Helm"/> is their own). The default - not <see cref="Aboard"/> - is "my own hull, at its helm". Held per
    /// person on <see cref="Player.NetCrewPick"/>, server-written; applied once a match has spawned the hulls
    /// (<see cref="Player"/>'s server tick seats a rider, <see cref="LocalCrewStation"/> an own-hull seat).
    /// </summary>
    public struct CrewPick : INetworkSerializable, IEquatable<CrewPick>
    {
        /// <summary>True once a seat other than the own helm is picked.</summary>
        public bool Aboard;
        /// <summary>The client id of the person whose hull the seat is on.</summary>
        public ulong Helm;
        /// <summary>The seat on that hull (1 and up; the helm is never picked on someone else's hull).</summary>
        public int Seat;

        public CrewPick(ulong helm, int seat)
        {
            Aboard = true;
            Helm = helm;
            Seat = seat;
        }

        /// <summary>True when the seat is on someone else's hull.</summary>
        public bool RidesWith(ulong self) => Aboard && Helm != self;

        public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
        {
            serializer.SerializeValue(ref Aboard);
            serializer.SerializeValue(ref Helm);
            serializer.SerializeValue(ref Seat);
        }

        public bool Equals(CrewPick other) => Aboard == other.Aboard && (!Aboard || (Helm == other.Helm && Seat == other.Seat));
        public override bool Equals(object obj) => obj is CrewPick other && Equals(other);
        public override int GetHashCode() => Aboard ? Helm.GetHashCode() * 31 + Seat : 0;
        public override string ToString() => Aboard ? $"seat {Seat} of client {Helm}'s hull" : "own helm";
    }

    /// <summary>
    /// The lobby's crew rules, over plain data so a test can hold them (<c>LobbyCrewTests</c>). The server checks every
    /// pick with <see cref="CanSit"/>; the configure window draws who sits where with <see cref="Occupant"/>.
    /// </summary>
    public static class LobbyCrew
    {
        /// <summary>No hull seats more people than this (the Orca's four).</summary>
        public const int MaxSeats = 8;

        /// <summary>One person in the lobby: their client id and their pick.</summary>
        public readonly struct Member
        {
            public readonly ulong Client;
            public readonly CrewPick Pick;

            public Member(ulong client, CrewPick pick)
            {
                Client = client;
                Pick = pick;
            }
        }

        /// <summary>
        /// Whether <paramref name="self"/> may sit at <paramref name="seat"/> of <paramref name="helm"/>'s hull, a hull of
        /// <paramref name="seatCount"/> seats. The helm (seat 0) is the hull's own person's: a seat on someone else's hull
        /// is 1 and up, and their own helm is taken back by <see cref="CrewPick"/>'s default, never through here. A hull
        /// whose person rides elsewhere takes no crew (no chains), a person others ride with cannot leave their hull, and a
        /// seat someone else holds is theirs.
        /// </summary>
        public static bool CanSit(ulong self, ulong helm, int seat, int seatCount, IReadOnlyList<Member> members)
        {
            if (seatCount < 2 || seatCount > MaxSeats || seat < 1 || seat >= seatCount || members == null) return false;
            bool helmHere = false;
            for (int i = 0; i < members.Count; i++)
            {
                var m = members[i];
                if (m.Client == helm)
                {
                    helmHere = true;
                    if (m.Pick.RidesWith(helm)) return false;
                }
                if (m.Client == self) continue;
                if (m.Pick.Aboard && m.Pick.Helm == helm && m.Pick.Seat == seat) return false;
                if (helm != self && m.Pick.Aboard && m.Pick.Helm == self && m.Client != self) return false;
            }
            return helmHere;
        }

        /// <summary>
        /// Who sits at <paramref name="seat"/> of <paramref name="helm"/>'s hull: a member's index, or -1 for the hull's AI.
        /// The helm is the hull's own person unless they picked a gunner seat of their own hull.
        /// </summary>
        public static int Occupant(ulong helm, int seat, IReadOnlyList<Member> members)
        {
            if (members == null) return -1;
            for (int i = 0; i < members.Count; i++)
            {
                var m = members[i];
                if (m.Client == helm)
                {
                    if (seat == 0 && !m.Pick.Aboard) return i;
                    if (m.Pick.Aboard && m.Pick.Helm == helm && m.Pick.Seat == seat) return i;
                    continue;
                }
                if (m.Pick.Aboard && m.Pick.Helm == helm && m.Pick.Seat == seat) return i;
            }
            return -1;
        }

        /// <summary>How many people of <paramref name="members"/> sit on <paramref name="helm"/>'s hull, its own person included.</summary>
        public static int Aboard(ulong helm, IReadOnlyList<Member> members)
        {
            int n = 0;
            if (members == null) return 0;
            for (int i = 0; i < members.Count; i++)
            {
                var m = members[i];
                if (m.Client == helm ? !m.Pick.RidesWith(helm) : m.Pick.Aboard && m.Pick.Helm == helm) n++;
            }
            return n;
        }
    }
}
