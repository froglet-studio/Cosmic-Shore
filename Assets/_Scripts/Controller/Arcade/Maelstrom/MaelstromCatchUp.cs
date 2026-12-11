using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hands a pilot who joins a Maelstrom between rounds the tournament as it stands: the rounds played, the
    /// per-domain standings, the round history, the race-to target and the intensity ceiling.
    ///
    /// <para><b>Why it is needed.</b> Every peer folds the standings itself from each round's synced results
    /// (<see cref="MaelstromDataSO.RecordResults"/>), which needs no networking only while every peer saw every
    /// round. A pilot who LEFT and came back (Shombith, 2026-12-08: "if someone accidentally leaves they should still
    /// have the option to rejoin the game") loads the hub as a fresh start: empty standings, round 1, and a summary
    /// decision of its own that would disagree with the host's. So the host sends its copy once, when the returning
    /// pilot's scene synchronization completes, and the pilot's copy becomes the host's.</para>
    ///
    /// <para>A Netcode named message, like <see cref="VoyageCourseLink"/>: no networked object is added to the hub.
    /// The snapshot is <see cref="JsonUtility"/> of the same serializable records the tournament already keeps.</para>
    /// </summary>
    public static class MaelstromCatchUp
    {
        const string Message = "cosmicshore.maelstrom.catchup";

        /// <summary>The tournament as the host holds it. Every list is a copy, never the host's own.</summary>
        [Serializable]
        public class Snapshot
        {
            public int GamesPlayed;
            public int IntensityCeiling;
            public int FieldSize;
            public int WinTarget;
            public int GameSet;
            public List<MaelstromDomainStanding> Standings = new();
            public List<MaelstromRoundRecord> History = new();
        }

        static CustomMessagingManager s_registeredOn;
        static NetworkManager s_hostOn;
        static MaelstromDataSO s_data;
        static GameDataSO s_gameData;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_registeredOn = null;
            s_hostOn = null;
            s_data = null;
            s_gameData = null;
        }

        // ── The record (pure, tested) ─────────────────────────────────────────

        /// <summary>The host's tournament as a snapshot.</summary>
        public static Snapshot Capture(MaelstromDataSO data)
        {
            var s = new Snapshot();
            if (data == null) return s;
            s.GamesPlayed = data.GamesPlayed;
            s.IntensityCeiling = data.IntensityCeiling;
            s.FieldSize = data.FieldSize;
            s.WinTarget = data.EffectiveWinTarget;
            s.GameSet = (int)data.GameSet;
            // Through JSON, not by reference: the snapshot must not alias the host's live records.
            s.Standings = JsonUtility.FromJson<Snapshot>(JsonUtility.ToJson(new Snapshot { Standings = data.Standings })).Standings;
            s.History = JsonUtility.FromJson<Snapshot>(JsonUtility.ToJson(new Snapshot { History = data.History })).History;
            return s;
        }

        /// <summary>
        /// Make <paramref name="data"/> the host's tournament. Raises <see cref="MaelstromDataSO.OnStandingsChanged"/>
        /// so the hub redraws. A snapshot with no rounds changes nothing: this peer's fresh start already agrees.
        /// </summary>
        public static bool Apply(MaelstromDataSO data, Snapshot snapshot)
        {
            if (data == null || snapshot == null || snapshot.GamesPlayed <= 0) return false;

            data.IsActive = true;
            data.GamesPlayed = snapshot.GamesPlayed;
            if (snapshot.IntensityCeiling > 0) data.IntensityCeiling = snapshot.IntensityCeiling;
            if (snapshot.FieldSize > 0) data.FieldSize = snapshot.FieldSize;
            if (snapshot.WinTarget > 0) data.ResolveWinTarget(snapshot.WinTarget);
            data.GameSet = (MaelstromGameSet)snapshot.GameSet;

            data.Standings.Clear();
            if (snapshot.Standings != null) data.Standings.AddRange(snapshot.Standings);
            data.History.Clear();
            if (snapshot.History != null) data.History.AddRange(snapshot.History);

            data.OnStandingsChanged.Raise();
            return true;
        }

        public static string ToJson(Snapshot snapshot) => JsonUtility.ToJson(snapshot);
        public static Snapshot FromJson(string json) =>
            string.IsNullOrEmpty(json) ? null : JsonUtility.FromJson<Snapshot>(json);

        // ── The wire ──────────────────────────────────────────────────────────

        /// <summary>
        /// Called by the hub on every peer while it is up (a session can stop and start again, so it re-checks the
        /// live messaging manager). A guest listens for the host's snapshot; the host sends one to each pilot whose
        /// synchronization completes while a tournament with rounds played is running.
        /// </summary>
        public static void Attach(MaelstromDataSO data, GameDataSO gameData)
        {
            s_data = data;
            s_gameData = gameData;
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsListening) return;

            if (nm.IsServer)
            {
                if (ReferenceEquals(s_hostOn, nm) || nm.SceneManager == null) return;
                nm.SceneManager.OnSynchronizeComplete += OnPeerSynchronized;
                s_hostOn = nm;
                return;
            }

            var messaging = nm.CustomMessagingManager;
            if (messaging == null || ReferenceEquals(s_registeredOn, messaging)) return;
            messaging.RegisterNamedMessageHandler(Message, OnSnapshot);
            s_registeredOn = messaging;
        }

        /// <summary>The hub is going away: stop sending. A guest's handler stays with its session, and does nothing
        /// without a tournament to write into.</summary>
        public static void Detach()
        {
            if (s_hostOn != null && s_hostOn.SceneManager != null)
                s_hostOn.SceneManager.OnSynchronizeComplete -= OnPeerSynchronized;
            s_hostOn = null;
            s_data = null;
            s_gameData = null;
        }

        static void OnPeerSynchronized(ulong clientId)
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsServer || clientId == NetworkManager.ServerClientId) return;
            if (s_data == null || !s_data.IsActive || s_data.GamesPlayed <= 0) return;
            if (nm.CustomMessagingManager == null) return;

            string json = ToJson(Capture(s_data));
            var writer = new FastBufferWriter(json.Length * 2 + 64, Allocator.Temp, int.MaxValue);
            try
            {
                writer.WriteValueSafe(json);
                nm.CustomMessagingManager.SendNamedMessage(Message, clientId, writer, NetworkDelivery.ReliableFragmentedSequenced);
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow,
                    $"[MaelstromCatchUp] Sent the tournament ({s_data.GamesPlayed} rounds) to client {clientId}.");
            }
            finally
            {
                writer.Dispose();
            }
        }

        static void OnSnapshot(ulong sender, FastBufferReader reader)
        {
            if (sender != NetworkManager.ServerClientId || s_data == null) return;
            reader.ReadValueSafe(out string json);
            if (!Apply(s_data, FromJson(json))) return;

            // Back in the tournament: a crash or another Leave before the next round's sync can still come back.
            string sessionId = s_gameData != null ? s_gameData.ActiveSession?.Id : null;
            if (!string.IsNullOrEmpty(sessionId)) MatchRejoin.Remember(sessionId, GameModes.Maelstrom);
        }
    }
}
