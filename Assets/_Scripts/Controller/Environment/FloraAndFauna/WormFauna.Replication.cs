using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // The worm colony, part: network replication (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4). The root rides the fauna
    // stream; its TOPOLOGY (the chain as segment ids and roles, the death of the ones it drops, the tail whip) rides
    // channel 17 (WormTopologyState). Split out of WormFauna.cs so the colony's own file does not grow.
    public partial class WormFauna
    {
        // The topology on the stream (S4). Segment ids are the host's, unique in its session.
        static ushort s_nextSegmentId;
        ushort _epoch;
        bool _published, _hasTopology;
        byte _lastDeathStyle;

        /// <summary>A guest's colony on the same cadence: the head grazes (BiteMass keeps a puppet off shielded mass),
        /// and nothing else is decided here.</summary>
        IEnumerator PuppetGrazeCoroutine()
        {
            while (true)
            {
                yield return CosmicShore.Utility.WaitCache.Seconds(
                    Mathf.Max(0.1f, config ? config.BehaviorTickSeconds : 1.5f)
                    * AggressionMultiplier(config ? config.CadenceByAggression : null));
                if (config && segments.Count > 0 && segments[0]) TickFeeding();
            }
        }

        // -------------------------------------------------------------------
        //  The topology on the stream (ECOLOGY_SYNC_PLAN S4, channel 17)
        // -------------------------------------------------------------------

        /// <summary>The host's chain now. Sends nothing when the root is not streamed.</summary>
        void PublishTopology()
        {
            if (!IsSimAuthority || !Stream) return;
            int n = segments.Count;
            if (n > WormTopologyState.MostSegments) return;   // MaxSegmentsPerWorm caps a worm at 16
            var state = new WormTopologyState
            {
                Epoch = ++_epoch,
                DeathStyle = _lastDeathStyle,
                WhipUntil = ShapeshifterNetClock.Now + Mathf.Max(0f, _whipUntil - Time.time),
                Ids = new ushort[n],
                Roles = new byte[n],
            };
            for (int i = 0; i < n; i++)
            {
                var seg = segments[i];
                state.Ids[i] = seg ? seg.NetSegmentId : (ushort)0;
                state.Roles[i] = seg ? (byte)seg.Role : (byte)0;
            }
            var bytes = new byte[state.SizeOf];
            if (state.TryWrite(bytes, out _) && PublishExtraState(FaunaExtraChannel.ColonyTopology, bytes))
                _published = true;
        }

        /// <summary>Taken onto a stream (again): the topology is published again on the next tick.</summary>
        protected internal override void OnStreamBound()
        {
            _published = false;
            base.OnStreamBound();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel != FaunaExtraChannel.ColonyTopology)
            {
                base.OnReplicatedExtraState(channel, payload);
                return;
            }
            if (!config || !headPrefab || !bodyPrefab || !tailPrefab) return;
            if (!WormTopologyState.TryRead(payload, out var state)) return;
            if (_hasTopology && !ShapeshifterFormState.IsNewer(state.Epoch, _epoch)) return;
            bool first = !_hasTopology;
            _hasTopology = true;
            _epoch = state.Epoch;
            ApplyTopology(state, first);
        }

        /// <summary>
        /// A guest's colony takes the host's chain: the members it no longer names die in the host's style, a member
        /// another colony holds (a split's rear half) is adopted, a member it has never seen is grown where the host
        /// grew it (its first word: the whole chain at full size, laid back from the head; later: blooming from zero,
        /// as a growth does), and the chain takes the host's order.
        /// </summary>
        void ApplyTopology(in WormTopologyState state, bool first)
        {
            for (int i = segments.Count - 1; i >= 0; i--)
            {
                var seg = segments[i];
                if (!seg) { segments.RemoveAt(i); continue; }
                if (System.Array.IndexOf(state.Ids, seg.NetSegmentId) >= 0) continue;
                segments.RemoveAt(i);
                if (!seg.IsDead) seg.ApplyReplicatedDeath((LifeformDeathStyle)state.DeathStyle);
            }

            var next = new List<WormSegmentFauna>(state.Count);
            for (int k = 0; k < state.Count; k++)
            {
                ushort id = state.Ids[k];
                var role = (WormSegmentRole)state.Roles[k];
                var seg = segments.Find(x => x && x.NetSegmentId == id);
                if (!seg)
                {
                    var other = WormSegmentFauna.PuppetById(id);
                    if (other && !other.IsDead)
                    {
                        if (other.Colony && other.Colony != this) other.Colony.ReleaseSegment(other);
                        other.Colony = this;
                        seg = other;
                    }
                }
                if (!seg) seg = MakePuppetSegment(role, id, k, next, first);
                if (seg) next.Add(seg);
            }
            segments.Clear();
            segments.AddRange(next);
            if (first && segments.Count > 0) _leaderBaseRotation = segments[0].transform.rotation;
            _whipUntil = Time.time + Mathf.Max(0f, state.WhipUntil - ShapeshifterNetClock.Now);
        }

        WormSegmentFauna MakePuppetSegment(WormSegmentRole role, ushort id, int index, List<WormSegmentFauna> before, bool first)
        {
            var prefab = role == WormSegmentRole.Head ? headPrefab : role == WormSegmentRole.Tail ? tailPrefab : bodyPrefab;
            Vector3 pos;
            Quaternion rot;
            if (index == 0 || before.Count == 0)
            {
                pos = transform.position;     // the streamed head
                rot = transform.rotation;
            }
            else
            {
                var prev = before[before.Count - 1];
                pos = prev.transform.position - prev.transform.forward * LinkSpacing(index, prev.Role, role);
                rot = prev.transform.rotation;
            }
            var scale = first ? Vector3.one * SegmentTargetScale(index) : Vector3.zero;
            return MakeSegment(prefab, pos, rot, scale, id);
        }

        /// <summary>A guest's segment moves to the colony a split made of it (that colony's topology adopts it).</summary>
        void ReleaseSegment(WormSegmentFauna segment) => segments.Remove(segment);

        /// <summary>A guest's head follows the streamed root (the host's head position and steered heading); the slither
        /// is layered on here, as the host layers it, and the speed a jouster must beat is read off the motion.</summary>
        void FollowStreamedHead(float dt)
        {
            Transform leader = segments[0].transform;
            float sway = Mathf.Sin(Time.time * config.UndulationFrequency) * config.UndulationYawDegrees;
            Vector3 was = leader.position;
            leader.SetPositionAndRotation(transform.position, transform.rotation * Quaternion.Euler(0f, sway, 0f));
            if (dt > 0f)
                _currentSpeed = Mathf.Lerp(_currentSpeed, (leader.position - was).magnitude / dt, 1f - Mathf.Exp(-3f * dt));
        }

        // ── A segment's prism, on the colony's stream id (ColonyMemberPrism) ──────────────────────────────────

        static int SegmentKey(WormSegmentFauna segment) => ColonyMemberPrism.SegmentKey(segment.NetSegmentId);

        /// <summary>The host lost a segment's prism (its own shot, or a guest's report it applied): every guest drops it.</summary>
        internal void SegmentPrismLost(WormSegmentFauna segment, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(SegmentKey(segment), prism);
            if (stream && IsSimAuthority && packed >= 0) stream.ServerPrismLost(this, packed, killerName);
        }

        /// <summary>A guest shot a puppet segment's prism: the host decides what the shot did.</summary>
        internal void ReportSegmentPrismLoss(WormSegmentFauna segment, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(SegmentKey(segment), prism);
            if (stream && !IsSimAuthority && packed >= 0) stream.ClientReportPrismLoss(StreamId, packed, killerName);
        }

        /// <summary>The index names a segment (the low 7 bits of its id) and its prism; the root has no prism. Two
        /// segments of one chain with the same key cannot be told apart, and the loss is dropped.</summary>
        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            ColonyMemberPrism.Unpack(prismIndex, out int key, out int prism);
            WormSegmentFauna hit = null;
            for (int i = 0; i < segments.Count; i++)
            {
                var seg = segments[i];
                if (!seg || SegmentKey(seg) != key) continue;
                if (hit) return;
                hit = seg;
            }
            if (hit) hit.ApplyColonyPrismLoss(prism, killerName);
        }

        protected override void OnDestroy()
        {
            // A guest's segments cannot outlive their colony: nothing else would ever decide what becomes of them.
            if (!IsSimAuthority)
                for (int i = 0; i < segments.Count; i++)
                    if (segments[i]) Destroy(segments[i].gameObject);
            base.OnDestroy();
        }
    }
}
