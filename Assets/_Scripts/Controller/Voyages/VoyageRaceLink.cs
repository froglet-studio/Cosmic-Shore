using System;
using CosmicShore.Data;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's lines between squads (Shombith, 2026-12-08: "3 squads can play this ark racing voyage, so 3 squads
    /// controlling separate arks"; Frogma Rev 181, the networking plan's step 1), Netcode named messages beside
    /// <see cref="VoyageCourseLink"/>'s, so no networked object is added:
    /// <list type="bullet">
    /// <item><b>The three Arks</b> (host to every friend, unreliable, a few times a second): where each Ark is, how she moves,
    /// and the race's phase. The host sails all three; every friend's machine keeps its three Arks on the host's, whichever
    /// squad it races for (<c>VoyageRun.ArkRace.Squads.cs</c>), and starts its countdown when the host's starts.</item>
    /// <item><b>Ready</b> (a friend to the host, reliable): the friend pressed Ready. The host counts every person in the
    /// session, and the race goes when the last one has.</item>
    /// </list>
    /// </summary>
    public static class VoyageRaceLink
    {
        const string ArksMessage = "cosmicshore.race.arks";
        const string ReadyMessage = "cosmicshore.race.ready";

        static CustomMessagingManager s_registeredOn;

        /// <summary>A friend heard the host's three Arks.</summary>
        public static event Action<VoyageRaceArks> ArksReceived;

        /// <summary>The host heard a friend press Ready (the friend's client id).</summary>
        public static event Action<ulong> ReadyReceived;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_registeredOn = null;
            ArksReceived = null;
            ReadyReceived = null;
        }

        /// <summary>Register the handlers on the live session if they are not (call every so often: a session that stops
        /// and starts again has a new messaging manager).</summary>
        public static void EnsureListening()
        {
            var nm = NetworkManager.Singleton;
            var messaging = nm != null && nm.IsListening ? nm.CustomMessagingManager : null;
            if (messaging == null)
            {
                s_registeredOn = null;
                return;
            }
            if (ReferenceEquals(s_registeredOn, messaging)) return;
            messaging.RegisterNamedMessageHandler(ArksMessage, OnArks);
            messaging.RegisterNamedMessageHandler(ReadyMessage, OnReady);
            s_registeredOn = messaging;
        }

        /// <summary>The host sends its three Arks (unreliable: the next one replaces a lost one). Does nothing solo.</summary>
        public static void SendArks(in VoyageRaceArks arks)
        {
            var nm = NetworkManager.Singleton;
            if (!VoyageCourseLink.HostWithParty || nm.CustomMessagingManager == null) return;
            var writer = new FastBufferWriter(VoyageRaceArks.Bytes, Allocator.Temp);
            try
            {
                arks.Write(writer);
                nm.CustomMessagingManager.SendNamedMessageToAll(ArksMessage, writer, NetworkDelivery.UnreliableSequenced);
            }
            finally
            {
                writer.Dispose();
            }
        }

        /// <summary>A friend tells the host it is ready. Does nothing on the host or solo.</summary>
        public static void SendReady()
        {
            var nm = NetworkManager.Singleton;
            if (!VoyageCourseLink.IsFollower || nm.CustomMessagingManager == null) return;
            var writer = new FastBufferWriter(sizeof(byte), Allocator.Temp);
            try
            {
                writer.WriteValueSafe((byte)1);
                nm.CustomMessagingManager.SendNamedMessage(ReadyMessage, NetworkManager.ServerClientId, writer,
                    NetworkDelivery.ReliableSequenced);
            }
            finally
            {
                writer.Dispose();
            }
        }

        static void OnArks(ulong sender, FastBufferReader reader)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || nm.IsServer || sender != NetworkManager.ServerClientId) return;
            if (VoyageRaceArks.TryRead(reader, out var arks)) ArksReceived?.Invoke(arks);
        }

        static void OnReady(ulong sender, FastBufferReader reader)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsServer || sender == nm.LocalClientId) return;
            ReadyReceived?.Invoke(sender);
        }
    }

    /// <summary>The host's three race Arks at one moment, on the network's clock (<see cref="VoyageRaceLink"/>), in race
    /// order (<see cref="ArkRaceRoutes.Order"/>: Jade, Ruby, Gold).</summary>
    public struct VoyageRaceArks
    {
        public const int Bytes = sizeof(double) + sizeof(byte) + ArkRaceRoutes.Arks * (sizeof(byte) + sizeof(float) * 10) + 16;

        /// <summary>The network's server time when the poses were taken.</summary>
        public double ServerTime;
        /// <summary>The host's race phase (<see cref="VoyageArkRace.Phase"/> as a byte).</summary>
        public byte Phase;
        public bool[] Has;
        public Vector3[] Position;
        public Quaternion[] Rotation;
        public Vector3[] Velocity;

        public static VoyageRaceArks Make() => new()
        {
            Has = new bool[ArkRaceRoutes.Arks],
            Position = new Vector3[ArkRaceRoutes.Arks],
            Rotation = new Quaternion[ArkRaceRoutes.Arks],
            Velocity = new Vector3[ArkRaceRoutes.Arks],
        };

        public void Write(FastBufferWriter writer)
        {
            writer.WriteValueSafe(ServerTime);
            writer.WriteValueSafe(Phase);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                writer.WriteValueSafe((byte)(Has[i] ? 1 : 0));
                writer.WriteValueSafe(Position[i]);
                writer.WriteValueSafe(Rotation[i]);
                writer.WriteValueSafe(Velocity[i]);
            }
        }

        public static bool TryRead(FastBufferReader reader, out VoyageRaceArks arks)
        {
            arks = Make();
            try
            {
                reader.ReadValueSafe(out arks.ServerTime);
                reader.ReadValueSafe(out arks.Phase);
                for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                {
                    reader.ReadValueSafe(out byte has);
                    arks.Has[i] = has != 0;
                    reader.ReadValueSafe(out arks.Position[i]);
                    reader.ReadValueSafe(out arks.Rotation[i]);
                    reader.ReadValueSafe(out arks.Velocity[i]);
                }
                return true;
            }
            catch (OverflowException)
            {
                return false;
            }
        }
    }
}
