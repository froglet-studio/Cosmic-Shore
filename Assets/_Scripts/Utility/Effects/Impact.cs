using System;
using System.Collections;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// Drifts a spent-crystal husk along the collector's course while fading it
    /// out, then returns it to its pool (or destroys it when spawned unpooled).
    /// Shader state is animated per-renderer via MaterialPropertyBlock over the
    /// SHARED material — callers pass the crystal's exploding material as-is and
    /// must never clone it (this replaces the legacy new-Material-per-impact
    /// pattern that allocated and destroyed a material every pickup).
    ///
    /// A husk prefab that carries a <see cref="CrystalShardBurst"/> (the element crystals' bursts
    /// since world-look round R1, 2026-12-09) hands the whole look to it: the shards play on the
    /// clock and the husk goes back to its pool when they finish. The drift below is kept for the
    /// husks that have no burst (the mine's and the maze crystal's dummy).
    /// </summary>
    public class Impact : MonoBehaviour
    {
        static readonly int PlayerID = Shader.PropertyToID("_player");
        static readonly int RedID = Shader.PropertyToID("_red");
        static readonly int VelocityID = Shader.PropertyToID("_velocity");
        static readonly int OpacityID = Shader.PropertyToID("_Opacity");

        [SerializeField] float positionScale;
        public float PositionScale => positionScale;
        [SerializeField] float maxDistance = 3f;
        public float MaxDistance => maxDistance;

        /// <summary>Raised when the drift completes; the owning pool subscribes on checkout.</summary>
        public event Action<Impact> OnReturnToPool;

        Renderer _renderer;
        MaterialPropertyBlock _mpb;
        CrystalShardBurst _burst;

        void Awake()
        {
            _renderer = GetComponent<Renderer>();
            _mpb = new MaterialPropertyBlock();
            if (TryGetComponent(out _burst))
                _burst.Finished += Finish;
        }

        void OnDestroy()
        {
            if (_burst) _burst.Finished -= Finish;
        }

        public void HandleImpact(Vector3 velocity, Material material, string ID)
        {
            if (_burst)
            {
                WriteTeamFlags(ID);
                _burst.Play(velocity, material, _mpb);
                return;
            }

            _renderer.sharedMaterial = material;
            WriteTeamFlags(ID);
            _renderer.SetPropertyBlock(_mpb);

            StartCoroutine(ImpactCoroutine(velocity));
        }

        void WriteTeamFlags(string ID)
        {
            // Mirror the legacy per-clone flag writes exactly: unset properties
            // fall back to the shared material's authored values.
            _mpb.Clear();
            if (ID == "Player")
                _mpb.SetFloat(PlayerID, 1);
            else if (ID == "red")
            {
                _mpb.SetFloat(PlayerID, 0);
                _mpb.SetFloat(RedID, 1);
            }
            else
            {
                _mpb.SetFloat(PlayerID, 0);
                _mpb.SetFloat(RedID, 0);
            }
        }

        IEnumerator ImpactCoroutine(Vector3 velocity)
        {
            var velocityScale = .07f / positionScale;
            Vector3 distance = Vector3.zero;

            velocity = velocity.sqrMagnitude < 2f ? Vector3.one * 2 : velocity;
            float maxDistanceSqr = maxDistance * maxDistance;
            while (distance.sqrMagnitude <= maxDistanceSqr)
            {
                yield return null;
                distance += velocityScale * Time.deltaTime * velocity;
                _mpb.SetVector(VelocityID, distance);
                _mpb.SetFloat(OpacityID, Mathf.Clamp(1 - (distance.magnitude / maxDistance), 0, 1));
                _renderer.SetPropertyBlock(_mpb);
                transform.position += positionScale * distance;
            }

            Finish();
        }

        void Finish()
        {
            // Pooled instances hand themselves back (the pool deactivates the
            // GameObject, which also stops this coroutine); unpooled fallbacks
            // keep the legacy self-destroy.
            if (OnReturnToPool != null)
                OnReturnToPool.Invoke(this);
            else
                Destroy(gameObject);
        }
    }
}
