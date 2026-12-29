using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // NcaCreatureFauna, part: the party (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5; Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8).
    //
    // The creature rides the cell's fauna stream as one creature: its pose is the stream's, so a guest's creature swims
    // where the host's does (Steer, sensing, feeding and death are already the simulating peer's only). Its body - the
    // trained network - is not on the wire: every peer runs the same rule growing the same animal (a few thousand voxels
    // of state per step would be kilobytes a step). What changes the body is a DECISION, and that travels on extra-state
    // channel 18 as the host's open wounds (NcaScarSet, 4 + 7 bytes a wound, on change): a puppet cuts each wound it
    // does not hold yet and holds exactly the host's set open, so it heals when the host's creature has eaten the wound's
    // volume, not before. A late joiner pre-grows its network to the host's age (capped at the grown animal) first.
    //
    // A guest's weapon bites its own copy at once (the wound reads instantly) and tells the host (FaunaVirtualLoss, the
    // segment and the killer); the host takes the same bite in the one simulation, so the creature dies of its wounds on
    // the host and its death - credited there to whoever bit it last - replicates.
    public partial class NcaCreatureFauna : IReplicatedVirtualBody
    {
        /// <summary>A changed wound set is re-published at most this often (seconds).</summary>
        const float ScarPublishInterval = 0.25f;

        /// <summary>A puppet pre-grows only when it is this many steps younger than the host (a fresh birth is not).</summary>
        const int PreGrowThreshold = 8;

        static readonly byte[] s_scarBytes = new byte[FaunaExtraState.MaxPayload];
        static readonly NcaScarWire[] s_scarScratch = new NcaScarWire[NcaScarSet.MaxScars];

        // host
        readonly List<NcaScarWire> _publishedScars = new();
        int _publishedSteps = -1;
        float _scarsPublishedAt = float.NegativeInfinity;

        // puppet
        readonly NcaScarWire[] _hostScars = new NcaScarWire[NcaScarSet.MaxScars];
        int _hostScarCount;
        int _hostSteps;
        bool _hostScarsPending;
        bool _preGrown;
        readonly List<NcaScarWire> _heldScars = new();
        readonly List<NcaScar> _scarScratch = new();

        void ReplicationTick()
        {
            if (!IsSimAuthority || !Stream || _ticker == null) return;
            var scars = _ticker.Scars;
            int n = Mathf.Min(scars.Count, NcaScarSet.MaxScars);
            for (int k = 0; k < n; k++)
                s_scarScratch[k] = NcaScarWire.From(scars[k].Z, scars[k].Y, scars[k].X, scars[k].R);

            bool changed = n != _publishedScars.Count;
            for (int k = 0; !changed && k < n; k++) changed = !s_scarScratch[k].Equals(_publishedScars[k]);
            // While it is still growing, the age matters too: a late joiner pre-grows to it.
            int steps = _ticker.Core.Steps;
            if (!changed && _publishedSteps < _weights.GrowSteps && steps != _publishedSteps) changed = true;
            if (!VirtualCensusRules.ShouldPublish(changed, Time.unscaledTime, _scarsPublishedAt, ScarPublishInterval)) return;

            int bytes = NcaScarSet.Write(new System.ReadOnlySpan<NcaScarWire>(s_scarScratch, 0, n), steps, s_scarBytes);
            if (bytes == 0 || !PublishExtraState(FaunaExtraChannel.VirtualBody, new System.ReadOnlySpan<byte>(s_scarBytes, 0, bytes))) return;
            _publishedScars.Clear();
            for (int k = 0; k < n; k++) _publishedScars.Add(s_scarScratch[k]);
            _publishedSteps = steps;
            _scarsPublishedAt = Time.unscaledTime;
        }

        /// <summary>Taken onto a stream (again): the wounds and the age are published again on the next tick. A grown,
        /// unwounded creature adopted by the stream (it stood before the host's session started) would otherwise never
        /// publish, and a guest's copy would stay a newborn body.</summary>
        protected internal override void OnStreamBound()
        {
            _publishedScars.Clear();
            _publishedSteps = -1;
            _scarsPublishedAt = float.NegativeInfinity;
            base.OnStreamBound();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel == FaunaExtraChannel.VirtualBody)
            {
                int n = NcaScarSet.Read(payload, _hostScars, out int steps);
                if (n >= 0)
                {
                    _hostScarCount = n;
                    _hostSteps = steps;
                    _hostScarsPending = true;   // applied between steps (ApplyPending)
                    return;
                }
            }
            base.OnReplicatedExtraState(channel, payload);
        }

        /// <summary>A puppet takes the host's wounds. Main thread, only while no step is in flight.</summary>
        void ApplyHostScars()
        {
            if (IsSimAuthority || !_hostScarsPending || _ticker == null || _ticker.Busy) return;
            _hostScarsPending = false;

            if (!_preGrown)
            {
                _preGrown = true;
                int target = Mathf.Min(_hostSteps, _weights.GrowSteps);
                int behind = target - _ticker.Core.Steps;
                if (behind > PreGrowThreshold) _ticker.Grow(behind);   // a late joiner: the host's creature is grown
            }

            _scarScratch.Clear();
            for (int k = 0; k < _hostScarCount; k++)
            {
                var w = _hostScars[k];
                if (!_heldScars.Contains(w)) _ticker.Hit(w.Gz, w.Gy, w.Gx, w.Radius);   // a wound new to this peer opens now
                // The debt is the host's to pay down; a puppet never pays (it does not feed), so any positive value holds it.
                _scarScratch.Add(new NcaScar { Z = w.Gz, Y = w.Gy, X = w.Gx, R = w.Radius, Debt = 1f });
            }
            _ticker.ReplaceScars(_scarScratch);
            _heldScars.Clear();
            for (int k = 0; k < _hostScarCount; k++) _heldScars.Add(_hostScars[k]);
            UpdateEntryShapes();
        }

        /// <summary>A puppet's segment was bitten here (a guest's weapon): the host takes the same bite.</summary>
        void ReportBite(int slot, string killer)
        {
            if (IsSimAuthority || !Stream || slot < 0 || slot > byte.MaxValue) return;
            Stream.ClientReportVirtualLoss(this, (byte)slot, transform.position, killer);
        }

        /// <summary>Server: a guest bit segment <paramref name="part"/>. The same bite, in the one simulation, credited
        /// to <paramref name="killer"/> (the creature's death names whoever bit it last).</summary>
        void IReplicatedVirtualBody.ApplyReplicatedVirtualLoss(byte part, Vector3 world, string killer)
        {
            if (!IsSimAuthority || _dying || _ticker == null || part >= config.Segments) return;
            Bite(SegmentBody(part), config.BiteRadiusVoxels, killer);
        }
    }
}
