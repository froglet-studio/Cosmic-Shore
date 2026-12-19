using System;
using System.Collections.Generic;
using System.Threading;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The host's despawn of the vessels at a scene change, done so a guest's last writes are never left
    /// addressed to an object the host has already destroyed (B53, <c>Docs/PartySystem/BUGS.md</c>).
    ///
    /// <para>Why: a guest OWNS its vessel. Its owner-written variables (<c>VesselController.n_Speed</c>,
    /// <c>n_Course</c>, <c>InputStatus</c>, the action handler's) and its owner-authoritative
    /// <c>ClientNetworkTransform</c> stream to the host every network tick. When the host despawned that vessel at
    /// once, the guest went on writing until the despawn reached it, so the writes it sent in the last round trip
    /// reached a host that no longer had the object. Netcode cannot tell "despawned" from "not spawned yet", so it
    /// parks them as early messages and, 10 s later (<c>NetworkConfig.SpawnTimeout</c>), drops them with
    /// <c>[Deferred OnSpawn] Messages were received ... but the NetworkObject was not received</c>: once per scene
    /// change in every two-machine test (16 in <c>belac+yskha-20261201_224501</c>). Netcode's own source names the
    /// race in <c>NetworkVariableDeltaMessage.Handle</c>.</para>
    ///
    /// <para>The fix takes the write away before the object: the host first takes each guest-owned object back
    /// (<c>ChangeOwnership</c> to the server, the hand-over the leaver-to-AI path already uses), and despawns it only
    /// after the writes already on the wire have landed (<see cref="GraceSeconds"/>). A write that lands in that
    /// window finds the object still spawned and owned by the server, and Netcode drops it there, silently: a
    /// variable write without permission is only logged at <c>LogLevel.Developer</c>, and a transform update from
    /// a former owner is ignored ("Ownership must have changed"). Objects the host already owns (its own vessel,
    /// the AI's) have no remote writer and go at once, as before.</para>
    /// </summary>
    public static class SceneExitDespawn
    {
        /// <summary>Added to twice the round trip: one network tick (30 Hz), the guest's frame before it reads
        /// the hand-over, and the host's frame before it reads the last write.</summary>
        public const float MarginSeconds = 0.2f;

        /// <summary>Shortest wait: what a LAN or an unknown round trip gets.</summary>
        public const float MinGraceSeconds = 0.3f;

        /// <summary>Longest wait, so a measured round trip that is wild never holds a scene change for long.</summary>
        public const float MaxGraceSeconds = 2f;

        /// <summary>
        /// True when the object has a writer on another machine: its owner is neither the server nor this machine.
        /// Only such an object needs taking back before it is despawned.
        /// </summary>
        public static bool NeedsReclaim(ulong ownerClientId, ulong serverClientId, ulong localClientId) =>
            ownerClientId != serverClientId && ownerClientId != localClientId;

        /// <summary>
        /// How long after the hand-over the despawn waits, for a worst round trip of <paramref name="rttSeconds"/>.
        /// A write the guest sent before it read the hand-over arrives at most one round trip after the hand-over
        /// left (half a trip out, half back), plus a tick and a frame on each side; a lost reliable packet's resend
        /// can add about another round trip. So twice the round trip, plus the margin, within the bounds.
        /// </summary>
        public static float GraceSeconds(float rttSeconds)
        {
            if (float.IsNaN(rttSeconds) || rttSeconds < 0f) rttSeconds = 0f;
            return Mathf.Clamp(2f * rttSeconds + MarginSeconds, MinGraceSeconds, MaxGraceSeconds);
        }

        /// <summary>
        /// Host only. Despawns (and destroys) every spawned object in <paramref name="objects"/>: objects with a
        /// remote owner are taken back for the server now and despawned after <see cref="GraceSeconds"/>; the rest
        /// are despawned now. The returned task completes once every despawn has happened; await it before the
        /// scene load, which would otherwise destroy the objects still waiting (and race the writes again).
        /// Off the server it does nothing.
        /// </summary>
        public static UniTask DespawnAsync(IReadOnlyList<NetworkObject> objects, CancellationToken ct = default)
        {
            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer || objects == null || objects.Count == 0) return UniTask.CompletedTask;

            List<NetworkObject> reclaimed = null;
            float worstRtt = 0f;
            foreach (var no in objects)
            {
                if (!no || !no.IsSpawned) continue;
                if (!NeedsReclaim(no.OwnerClientId, NetworkManager.ServerClientId, nm.LocalClientId))
                {
                    no.Despawn(true);
                    continue;
                }

                worstRtt = Mathf.Max(worstRtt, RttSeconds(nm, no.OwnerClientId));
                no.ChangeOwnership(NetworkManager.ServerClientId);
                (reclaimed ??= new List<NetworkObject>()).Add(no);
            }

            return reclaimed == null ? UniTask.CompletedTask : DespawnAfterGraceAsync(reclaimed, GraceSeconds(worstRtt), ct);
        }

        static async UniTask DespawnAfterGraceAsync(List<NetworkObject> reclaimed, float grace, CancellationToken ct)
        {
            // Unscaled: a return from the pause menu runs at timeScale 0 until it is restored, and a scaled wait
            // there never ends.
            if (await UniTask.Delay(TimeSpan.FromSeconds(grace), DelayType.UnscaledDeltaTime, cancellationToken: ct)
                    .SuppressCancellationThrow())
                return;

            var nm = NetworkManager.Singleton;
            if (!nm || !nm.IsServer) return;
            foreach (var no in reclaimed)
                if (no && no.IsSpawned)
                    no.Despawn(true);
        }

        static float RttSeconds(NetworkManager nm, ulong clientId)
        {
            try
            {
                var transport = nm.NetworkConfig?.NetworkTransport;
                return transport ? transport.GetCurrentRtt(clientId) / 1000f : 0f;
            }
            catch (Exception e)
            {
                // A client that left between the owner read and this call: the bounds cover it.
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[SceneExitDespawn] No round trip for client {clientId}: {e.Message}");
                return 0f;
            }
        }
    }
}
