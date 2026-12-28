using System.Collections.Generic;
using System.Threading;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using CosmicShore.Soap;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Runtime executor for <see cref="SquirrelTubeActionSO"/> - the Squirrel's "Oak Trunk" tube.
    /// See <c>SQUIRREL_TUBE.md</c>.
    ///
    /// Pressing the ability trigger lays a long wall of thick danger prisms straight out in front of
    /// the vessel (along the nose / flight direction), so a Squirrel flying straight rockets through
    /// the hollow centre while it obstructs everyone else. No preview - it just places.
    ///
    /// Every ring is laid through the shared <see cref="BoostRingBuilder"/> - the same primitive
    /// behind the omnicrystal ring and the joust ring - so the prisms are POOLED
    /// (<see cref="PrismType.Boost"/>: fast bloom, waitTime 0) and carry a FULL-SIZE collider from
    /// frame 0 (transform final at stamp under the clock law): the skimmer collides with the wall
    /// deterministically at any speed, while a vessel flying the centre usually never touches it.
    /// Rings are laid a few per frame and the prisms returned to the pool on teardown - never
    /// Instantiate/Destroy. Each blooms in, registers with the spatial index, and is removed only by
    /// an active force. A long cooldown gates re-use (surfaced to the HUD via
    /// <see cref="CooldownRemaining01"/>); TIME shortens it and MASS adds prisms to each ring
    /// (2026-12-11, canon finding:tempo-leaks).
    /// </summary>
    public sealed class SquirrelTubeActionExecutor : ShipActionExecutorBase
    {
        [Header("Scene Refs")]
        [Tooltip("Pooled-prism spawn channel (EventOnSpawnPrismAndReturn) - same asset the vessel " +
                 "trail uses. BoostRingBuilder routes the rings to the dedicated Boost pool " +
                 "(fast bloom, full-size collider from frame 0). Never Instantiated.")]
        [SerializeField] private PrismEventChannelWithReturnSO prismSpawnChannel;

        [Header("Events")]
        [SerializeField] private ScriptableEventNoParam OnMiniGameTurnEnd;

        float _cooldownEndTime;
        float _activeCooldown;

        CancellationTokenSource _spawnCts;

        // Pooled prisms laid by this executor, tracked so they can be returned to the pool on
        // teardown. ReturnToPool self-unsubscribes, so it is safe on an already-returned prism.
        readonly List<Prism> _tubePrisms = new();

        // The owner-id prefixes this executor has laid tubes under ("{pilot}::Tube::"). A tube
        // prism that went back to the pool by another path (a cell swap's retire, a toy's own
        // return) can be handed out again to someone else's lay site; Cleanup must not pull it
        // out from under its new owner. Same job as UrchinTrack's trail-identity test.
        readonly HashSet<string> _tubeOwnerPrefixes = new();

        /// <summary>
        /// Cooldown remaining as a 0-1 fraction: 1 right after a deploy (full cooldown left),
        /// 0 when ready again. Read by the Squirrel HUD to drive the tube cooldown icon fill.
        /// </summary>
        public float CooldownRemaining01 =>
            _activeCooldown <= 0f ? 0f : Mathf.Clamp01((_cooldownEndTime - Time.time) / _activeCooldown);

        /// <summary>True when the tube can be deployed again (off cooldown).</summary>
        public bool TubeReady => Time.time >= _cooldownEndTime;

        void OnEnable()
        {
            OnMiniGameTurnEnd.OnRaised += OnTurnEndOfMiniGame;
        }

        void OnDisable()
        {
            OnMiniGameTurnEnd.OnRaised -= OnTurnEndOfMiniGame;
            Cleanup();
        }

        void OnTurnEndOfMiniGame() => Cleanup();

        // Stateless: vessel context is passed into Begin/Commit each call (matches ShipActionSO).

        // ---------------- API ----------------

        /// <summary>Press: lay the tube straight out in front of the vessel.</summary>
        public void Begin(SquirrelTubeActionSO so, IVesselStatus status)
        {
            if (!so || status?.Vessel?.Transform == null) return;
            if (Time.time < _cooldownEndTime)   // on cooldown → no-op
            {
                ReportDiagnostic(status, $"cooldown {_cooldownEndTime - Time.time:F1}s");
                return;
            }

            var vessel = status.Vessel.Transform;
            // Lead the placement by the vessel's speed so the tube mouth appears ~LeadSeconds of
            // travel ahead (fast Squirrels get more room to line up), floored at ForwardOffset so it
            // never forms on top of the vessel when slow/stopped. Axis is the nose / flight
            // direction, so flying straight carries the vessel through the hollow centre.
            float offset = Mathf.Max(so.ForwardOffset, status.Speed * so.LeadSeconds);
            Vector3 origin = vessel.position + vessel.forward * offset;
            SpawnTube(so, status, new Pose(origin, vessel.rotation));
            ReportDiagnostic(status, $"laid {offset:F0}u ahead");

            // TIME -> cooldown: the boost-ring recharge shortens as the vessel's live Time level
            // rises (atFull authored on the SO). Moved off Mass 2026-12-11 (canon
            // finding:tempo-leaks): how OFTEN is Time's verb; Mass owns how MUCH each ring lays
            // (RingSegments).
            // Read at the REPLICATED level (2026-12-27), as RingSegments is: a press is replicated
            // by re-execution, so every peer runs this gate for itself, and element levels never
            // replicate. With the live level a replica that sat at a lower Time level kept a longer
            // cooldown and refused a ring its owner had laid (Skim Race starts I2-I4 at Time 5: the
            // owner's 15 s against a replica's 20 s), leaving danger prisms on one machine only.
            // The cost is ReplicatedMultiplier's: whole levels, and a Time deficit reads as rest.
            float cooldown = so.Cooldown * ElementalScaling.ReplicatedMultiplier(
                status, Element.Time, so.CooldownMultiplierAtFullTime, so.MinCooldownMultiplier);
            _activeCooldown = cooldown;
            _cooldownEndTime = Time.time + cooldown;
        }

        /// <summary>The ring's row on the on-screen DiagnosticsHUD, local pilot only - on a device a
        /// press on cooldown and a press that never arrived look the same. Compiled out (arguments
        /// included) outside the editor and development builds.</summary>
        [System.Diagnostics.Conditional("UNITY_EDITOR"), System.Diagnostics.Conditional("DEVELOPMENT_BUILD")]
        static void ReportDiagnostic(IVesselStatus status, string value)
        {
            if (status?.Player == null || (status.Player is UnityEngine.Object o && o == null) || !status.IsLocalUser) return;
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat("Abilities", "boost ring", value);
        }

        /// <summary>Release: nothing - the tube is placed on press (no preview).</summary>
        public void Commit(SquirrelTubeActionSO so, IVesselStatus status) { }

        // ---------------- Tube spawn (pooled, via the shared boost-ring builder) ----------------

        void SpawnTube(SquirrelTubeActionSO so, IVesselStatus status, Pose pose)
        {
            if (!prismSpawnChannel)
            {
                CSDebug.LogWarning("[SquirrelTube] prismSpawnChannel not wired - cannot spawn tube.");
                return;
            }

            _spawnCts?.Cancel();
            _spawnCts?.Dispose();
            _spawnCts = CancellationTokenSource.CreateLinkedTokenSource(this.GetCancellationTokenOnDestroy());

            // Freestyle has no turn end, so without pruning the list grew with every tube ever
            // laid. Dead entries are dropped at each new lay.
            _tubePrisms.RemoveAll(p => !p || p.destroyed);

            SpawnTubeAsync(so, status, pose, _spawnCts.Token).Forget();
        }

        /// <summary>
        /// Lays the tube ring-by-ring through <see cref="BoostRingBuilder"/> - the same primitive
        /// the omnicrystal and joust rings use, so every ring is a wall of pooled Boost prisms with
        /// full-size colliders from frame 0 (the skim is deterministic at any speed). Batched a few
        /// rings per frame to spread the spawn cost.
        /// </summary>
        async UniTaskVoid SpawnTubeAsync(SquirrelTubeActionSO so, IVesselStatus status, Pose pose, CancellationToken ct)
        {
            var spec = new BoostRingSpec(RingSegments(so, status), so.Radius, Vector3.one * so.PrismScale,
                so.Danger ? PrismKind.Danger : PrismKind.Plain);
            string playerName = status.PlayerName;
            Domains domain = status.Domain;
            _tubeOwnerPrefixes.Add($"{playerName}::Tube::");
            int ringsPerFrame = Mathf.Max(1, so.SpawnPerFrame / spec.Segments);

            // MASS level-5 'Twin Rings': the deploy gains extra rings while the Mass upgrade is
            // active (per-deploy snapshot - an in-flight tube keeps the rings it was laid with).
            int rings = so.Rings;
            if (status.ElementalAbilityHandler?.IsUpgradeActive(Element.Mass) == true)
                rings += so.UpgradeExtraRings;

            for (int z = 0; z < rings; z++)
            {
                if (ct.IsCancellationRequested) return;

                Vector3 ringCenter = pose.position + pose.rotation * (Vector3.forward * (z * so.RingSpacing));
                BoostRingBuilder.LayRing(prismSpawnChannel, new Pose(ringCenter, pose.rotation), spec,
                    domain, playerName, $"{playerName}::Tube::{z}", trail: null, collected: _tubePrisms);

                if ((z + 1) % ringsPerFrame == 0)
                    await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
        }

        /// <summary>
        /// MASS -> prisms per ring (canon finding:tempo-leaks, 2026-12-11): the ring is the
        /// Squirrel's mass-CREATION ability, so a heavier Squirrel lays more danger mass in each
        /// ring - <see cref="SquirrelTubeActionSO.Segments"/> at rest, x
        /// <see cref="SquirrelTubeActionSO.SegmentsMultiplierAtFullMass"/> at level 10, rounded,
        /// never fewer than the resting count. Read at the REPLICATED level (a per-deploy snapshot)
        /// because every peer lays the ring for itself and all of them must lay the same prisms.
        /// </summary>
        static int RingSegments(SquirrelTubeActionSO so, IVesselStatus status)
        {
            float mult = ElementalScaling.ReplicatedMultiplier(status, Element.Mass,
                so.SegmentsMultiplierAtFullMass, 1f);
            return Mathf.Max(so.Segments, Mathf.RoundToInt(so.Segments * mult));
        }

        // ---------------- Cleanup ----------------

        bool IsStillOurTubePrism(Prism p)
        {
            var id = p.ownerID;
            if (string.IsNullOrEmpty(id)) return false;
            foreach (var prefix in _tubeOwnerPrefixes)
                if (id.StartsWith(prefix, System.StringComparison.Ordinal)) return true;
            return false;
        }

        void Cleanup()
        {
            _spawnCts?.Cancel();
            _spawnCts?.Dispose();
            _spawnCts = null;

            // Return pooled prisms rather than destroying them. Clear the danger state first so a
            // recycled prism can't carry its danger flag into a plain trail block the shared pool
            // later hands out. ReturnToPool self-unsubscribes, so an already-returned prism is a
            // safe no-op; only live tube prisms are recycled here.
            for (int i = 0; i < _tubePrisms.Count; i++)
            {
                var p = _tubePrisms[i];
                if (!p || p.destroyed) continue;
                if (!IsStillOurTubePrism(p)) continue;
                PrismKinds.Clear(p);
                p.ReturnToPool();
            }
            _tubePrisms.Clear();
            _tubeOwnerPrefixes.Clear();
        }
    }
}
