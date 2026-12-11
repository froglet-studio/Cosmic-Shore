using System;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// One shard-burst LOOK: how long it lives, how it blooms in and dissolves out, and where each
    /// shard goes. Written by <c>Tools/Build/look_kit/wire_crystal_capture.py</c> from a look-kit
    /// spec (<c>Tools/Build/look_kit/specs/*.json</c>, gated by <c>verify.py</c>) - edit the spec
    /// and re-run the writer, never the asset: the spec, the gate, the look sheet and the game read
    /// one table.
    ///
    /// Two assets use it (Assets/_SO_Assets/LookKit/): the crystal capture's burst, which replaced
    /// the flat "dandruff" husk on 2026-12-09 (world-look round R1, Garrett approved the side by
    /// side), and the small spark a hull fusion throws as its first face mates with the skin. Every
    /// burst prefab of a look reads the same asset (LESSONS 2: one look lives in one config).
    ///
    /// Every distance is in OWNER radii (the burst's root carries the crystal's scale) and every
    /// time is a share of <see cref="LifeSeconds"/>, so a grown flora heart and a tiny fauna drop
    /// burst identically (LOOK_LANGUAGE rule 3).
    /// </summary>
    [CreateAssetMenu(fileName = "CrystalShardBurstConfig", menuName = "ScriptableObjects/" + nameof(CrystalShardBurstConfigSO))]
    public class CrystalShardBurstConfigSO : ScriptableObject
    {
        [Serializable]
        public struct Shard
        {
            [Tooltip("Direction in the burst's frame, where -Z is the wake (against the course).")]
            public Vector3 direction;
            [Tooltip("How far it travels, in owner radii.")]
            public float reach;
            [Tooltip("When it leaves, as a share of the life: the shards leave as a string, not a pop.")]
            [Range(0f, 0.9f)] public float delay;
            public Vector3 spinAxis;
            [Tooltip("Turns it tumbles through over its travel; the sign is the direction.")]
            public float revolutions;
            public Vector3 startAxis;
            public float startAngleDegrees;
        }

        [Tooltip("The whole burst, in seconds. Never longer than the beat it decorates (rule 13).")]
        [SerializeField, Range(0.05f, 1f)] float lifeSeconds = 0.36f;

        [Tooltip("Share of the life over which the shards bloom in from nothing (eased, never a pop).")]
        [SerializeField, Range(0.01f, 0.5f)] float inShare = 0.15f;

        [Tooltip("Share of the life after which the shards dissolve out through the dither coverage.")]
        [SerializeField, Range(0.1f, 0.95f)] float outFrom = 0.55f;

        [SerializeField] Shard[] shards = Array.Empty<Shard>();

        public float LifeSeconds => lifeSeconds;
        public int ShardCount => shards.Length;
        public Shard this[int i] => shards[i];

        /// <summary>
        /// One shard at life share <paramref name="u"/> in [0, 1]: its offset in the burst's frame
        /// (owner radii), its rotation, its scale (0..1) and its opacity (0..1). The same curve as
        /// <c>effect.py shard_state</c>, line for line, so the sheet and the game agree.
        /// </summary>
        public void Pose(int index, float u, out Vector3 offset, out Quaternion rotation, out float scale, out float opacity)
        {
            var s = shards[index];
            float span = Mathf.Max(1e-6f, 1f - s.delay);
            float local = Mathf.Clamp01((u - s.delay) / span);
            float travel = 1f - (1f - local) * (1f - local) * (1f - local);   // ease-out cubic
            offset = s.direction * (s.reach * travel);
            rotation = Quaternion.AngleAxis(360f * s.revolutions * travel, s.spinAxis)
                       * Quaternion.AngleAxis(s.startAngleDegrees, s.startAxis);
            scale = SmoothStep(0f, inShare, u);
            opacity = 1f - SmoothStep(outFrom, 1f, u);
        }

        static float SmoothStep(float a, float b, float x)
        {
            float t = b > a ? Mathf.Clamp01((x - a) / (b - a)) : (x >= b ? 1f : 0f);
            return t * t * (3f - 2f * t);
        }
    }
}
