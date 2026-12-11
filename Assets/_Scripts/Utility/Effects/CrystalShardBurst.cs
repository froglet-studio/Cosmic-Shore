using System;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// A burst of prism-cut shards: the crystal's own facets spent into the wake (the crystal
    /// capture, world-look round R1, 2026-12-09) or flicked off the skin as a hull fusion mates.
    /// Each child renderer is one shard (a chamfered plate from <c>Assets/_Models/LookKit/</c>, the
    /// element's own plate shape); the motion is <see cref="CrystalShardBurstConfigSO.Pose"/> on the
    /// clock, eased in and dissolved out, never longer than <see cref="CrystalShardBurstConfigSO.LifeSeconds"/>.
    ///
    /// Shards draw the caller's SHARED material with a MaterialPropertyBlock per shard - no material
    /// is created per burst. The root carries the owner's scale; <see cref="Play"/> turns it so the
    /// burst's -Z points against <c>course</c>. The burst prefabs are written by
    /// <c>Tools/Build/look_kit/wire_crystal_capture.py</c>; do not edit them by hand.
    /// </summary>
    public class CrystalShardBurst : MonoBehaviour
    {
        static readonly int OpacityLowerId = Shader.PropertyToID("_opacity");
        static readonly int OpacityUpperId = Shader.PropertyToID("_Opacity");

        [Tooltip("The look: life, bloom, dissolve and every shard's path. One asset per look.")]
        [SerializeField] CrystalShardBurstConfigSO config;

        [Tooltip("One renderer per shard, in the config's shard order.")]
        [SerializeField] MeshRenderer[] shards;

        [Tooltip("Destroy the burst when it finishes. On for a burst spawned unpooled (the fusion's " +
                 "mate spark); off for a husk whose Impact hands it back to its pool.")]
        [SerializeField] bool destroyWhenFinished;

        /// <summary>Raised once when the last shard has dissolved.</summary>
        public event Action Finished;

        public CrystalShardBurstConfigSO Config => config;
        public int RendererCount => shards?.Length ?? 0;

        MaterialPropertyBlock _block;
        Transform[] _transforms;
        float _startTime;
        bool _playing;
        bool _fadeByScale;

        void Awake()
        {
            _block = new MaterialPropertyBlock();
            _transforms = new Transform[shards.Length];
            for (int i = 0; i < shards.Length; i++) _transforms[i] = shards[i].transform;
        }

        /// <summary>
        /// Starts the burst. <paramref name="course"/> is the way the collector is going (the shards
        /// go the other way, into its wake); <paramref name="seed"/> carries per-collector shader state
        /// (team flags, colour pair) and may be null.
        /// </summary>
        public void Play(Vector3 course, Material material, MaterialPropertyBlock seed)
        {
            Vector3 forward = course.sqrMagnitude > 1e-6f ? course.normalized : transform.forward;
            Vector3 up = Mathf.Abs(forward.y) < 0.95f ? Vector3.up : Vector3.right;
            transform.rotation = Quaternion.LookRotation(forward, up);

            _fadeByScale = material && !material.HasProperty(OpacityLowerId) && !material.HasProperty(OpacityUpperId);
            for (int i = 0; i < shards.Length; i++)
            {
                shards[i].sharedMaterial = material;
                shards[i].enabled = true;
            }

            if (seed != null) CopyInto(seed);
            else _block.Clear();

            _startTime = Time.time;
            _playing = true;
            Pose(0f);
        }

        void CopyInto(MaterialPropertyBlock seed)
        {
            // MaterialPropertyBlock has no copy; the burst's own block takes the seed's values once
            // per burst through the renderer that owns them (no allocation).
            shards[0].SetPropertyBlock(seed);
            shards[0].GetPropertyBlock(_block);
        }

        void Update()
        {
            if (!_playing) return;
            float u = (Time.time - _startTime) / Mathf.Max(1e-4f, config.LifeSeconds);
            if (u >= 1f)
            {
                _playing = false;
                for (int i = 0; i < shards.Length; i++) shards[i].enabled = false;
                Finished?.Invoke();
                if (destroyWhenFinished) Destroy(gameObject);
                return;
            }
            Pose(u);
        }

        void Pose(float u)
        {
            int n = Mathf.Min(shards.Length, config.ShardCount);
            for (int i = 0; i < n; i++)
            {
                config.Pose(i, u, out var offset, out var rotation, out float scale, out float opacity);
                if (_fadeByScale) scale *= opacity;
                _transforms[i].localPosition = offset;
                _transforms[i].localRotation = rotation;
                _transforms[i].localScale = Vector3.one * scale;
                _block.SetFloat(OpacityLowerId, opacity);
                _block.SetFloat(OpacityUpperId, opacity);
                shards[i].SetPropertyBlock(_block);
            }
        }
    }
}
