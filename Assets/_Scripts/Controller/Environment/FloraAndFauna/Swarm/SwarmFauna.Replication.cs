using UnityEngine;

namespace CosmicShore.Gameplay
{
    // SwarmFauna, part: the party (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5; Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8).
    //
    // The swarm's ANCHOR rides the cell's fauna stream as one creature: its pose is the body's centre, so a guest's
    // swarm swims where the host's does. Its members are not streamed one by one (a thousand members at 12 bytes and
    // 4 Hz is ~48 KB/s per swarm per guest): every peer runs its OWN members' motion, as every peer grows its own plant's
    // shape, and the host's DECISIONS travel as the census on extra-state channel 18 (VirtualBodyCensus, 13 bytes,
    // re-sent on change at most twice a second):
    //   - the host decides every birth, death, shed and plan, exactly as before;
    //   - a puppet (a guest's copy) seeds the host's count, swims to the streamed anchor, grazes its own peer's mass
    //     (the sink) without banking it, sheds a member through the ordinary victim path (a proxy's sealed starvation:
    //     its own crystal, its own skeleton) while it holds more than the host, and is funded to lay while it holds
    //     fewer - so the same body, at the same place, with the same census, on every screen;
    //   - a member a guest's weapon kills dies on the guest at once (its proxy is the guest's), the guest's own kill
    //     credit runs there (Fauna.ReportKill is not gated on a local proxy), and the host is told (FaunaVirtualLoss): it
    //     sheds its member nearest the point, of that element, WITHOUT credit, so the kill counts once. Until the
    //     census shows that loss the puppet does not lay to replace it (PendingVirtualLosses);
    //   - only a KILL is reported: a member a puppet sheds to match the census is the host's own decision coming back.
    // Members per swarm are unchanged (Performance never changes the design, LOCKED).
    public partial class SwarmFauna : IReplicatedVirtualBody
    {
        /// <summary>A changed census is re-published at most this often (seconds).</summary>
        const float CensusPublishInterval = 0.5f;

        /// <summary>How long a puppet waits for the census to show a loss it reported before it lays the member back
        /// (seconds): a slow round trip, a publish interval and the host's shed, with room. A confirmed loss never waits this long.</summary>
        const float LossConfirmSeconds = 4f;

        static readonly byte[] s_censusBytes = new byte[VirtualBodyCensus.Size];

        VirtualBodyCensus _publishedCensus;
        float _censusPublishedAt = float.NegativeInfinity;
        bool _censusEverPublished;

        VirtualBodyCensus _hostCensus;
        bool _hasHostCensus;
        readonly PendingVirtualLosses _pendingLosses = new();

        /// <summary>The count a swarm hatches with: a puppet that already holds the host's census hatches that many.</summary>
        int PuppetSeedCount(int authored) => !IsSimAuthority && _hasHostCensus ? _hostCensus.Live : authored;

        /// <summary>Members alive and not already on their way out (masked deaths and pending sheds excluded).</summary>
        int LiveNotDying
        {
            get
            {
                int dying = _goneSlots.Count;
                for (int q = 0; q < _proxySlots.Count; q++)
                    if (_starving[_proxySlots[q]]) dying++;
                return Mathf.Max(0, _job.AliveCount - dying);
            }
        }

        /// <summary>Once per published tick, after the tick's own work (main thread).</summary>
        void ReplicationTick()
        {
            if (_job == null) return;
            if (IsSimAuthority) PublishCensus();
            else if (_hasHostCensus) FollowCensus();
        }

        VirtualBodyCensus TakeCensus()
        {
            var census = new VirtualBodyCensus
            {
                Live = (ushort)Mathf.Clamp(LiveNotDying, 0, ushort.MaxValue),
                Form = (byte)Mathf.Clamp(_job.PlanIx, 0, byte.MaxValue),
            };
            for (int e = 0; e < 4; e++) census.Set(e, _job.HeartCount[e]);
            return census;
        }

        void PublishCensus()
        {
            if (!Stream) return;   // not streamed (solo, offline, an un-opted species): nothing to tell anyone
            var census = TakeCensus();
            bool changed = !_censusEverPublished || !census.Equals(_publishedCensus);
            if (!VirtualCensusRules.ShouldPublish(changed, Time.unscaledTime, _censusPublishedAt, CensusPublishInterval)) return;
            int n = census.Write(s_censusBytes);
            if (n == 0 || !PublishExtraState(FaunaExtraChannel.VirtualBody, new System.ReadOnlySpan<byte>(s_censusBytes, 0, n))) return;
            _publishedCensus = census;
            _censusPublishedAt = Time.unscaledTime;
            _censusEverPublished = true;
        }

        void FollowCensus()
        {
            int local = LiveNotDying;
            _pendingLosses.Expire(Time.unscaledTime, LossConfirmSeconds);
            // Too many: shed one a tick through the ordinary victim path (the core picks who, next tick; Starvation()
            // gives it a proxy and starves it once the proxy is ready). No credit: StarvationKiller scores for nobody.
            if (VirtualCensusRules.Excess(local, _hostCensus.Live) > 0)
            {
                _job.WantStarvationVictim = true;
                return;
            }
            // Too few: bank exactly what the core needs to lay the missing members of each element (funded laying, the
            // cores' own rule) - never more, so a puppet never lays past the host. A member this guest killed and the
            // census still counts is not missing: the host is about to shed it too.
            if (local < _hostCensus.Live - _pendingLosses.Live)
            {
                for (int e = 0; e < 4; e++)
                {
                    float cost = SwarmFaunaConfigSO.Of(config.EggVolume, SwarmFaunaConfigSO.ToElement(e));
                    float fund = VirtualCensusRules.Funding(_hostCensus[e] - _pendingLosses.Of(e), _job.HeartCount[e], cost, _job.Stomach[e]);
                    if (fund > 0f) _job.QueueDeposit(e, fund);
                }
            }
            // A scripted swarm wears the form the host's director named (census swarms pick theirs by the same majority).
            if (config.HasScriptedPlans && _hostCensus.Form != _job.PlanIx) _job.RequestPlan(_hostCensus.Form);
        }

        /// <summary>Taken onto a stream (again): the census is published again on the next tick. A swarm standing before
        /// the host's session starts is adopted by the stream when it spawns, and one whose census has not changed since
        /// an earlier session would otherwise never send it: a guest's swarm would hatch its authored count and follow
        /// nothing.</summary>
        protected internal override void OnStreamBound()
        {
            _censusEverPublished = false;
            _censusPublishedAt = float.NegativeInfinity;
            base.OnStreamBound();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel == FaunaExtraChannel.VirtualBody && VirtualBodyCensus.TryRead(payload, out var census))
            {
                if (_hasHostCensus) _pendingLosses.Confirm(_hostCensus, census);
                _hostCensus = census;
                _hasHostCensus = true;
                return;
            }
            base.OnReplicatedExtraState(channel, payload);
        }

        /// <summary>
        /// The swarm itself lets proxy <paramref name="m"/> of slot <paramref name="i"/> go (starvation, the census, a
        /// member the core dropped). The slot stays marked while it dies: HandleMemberDeath reads the mark to tell this
        /// from a kill, and clears it. Cleared before the death (until 2026-12-30), every member a guest shed to match
        /// the host was reported as a kill and cost the host a real one, which the guest then shed and reported in turn.
        /// </summary>
        void ShedProxy(int i, SwarmTadpoleFauna m)
        {
            _starving[i] = true;
            m.Starve();
        }

        /// <summary>A puppet's member died on THIS peer (a guest's weapon, a guest's local predator): tell the host,
        /// which sheds its own member there. No-op on the simulating peer and off the stream.</summary>
        void ReportMemberLoss(SwarmTadpoleFauna member)
        {
            if (IsSimAuthority || !Stream || !member) return;
            int e = SwarmFaunaConfigSO.ToIndex(member.HeartElement);
            if (Stream.ClientReportVirtualLoss(this, (byte)Mathf.Max(0, e), member.transform.position, string.Empty))
                _pendingLosses.Report(Mathf.Max(0, e), Time.unscaledTime);
        }

        /// <summary>
        /// Server: a guest killed a member of this swarm at <paramref name="world"/>. Shed the live member nearest it,
        /// preferring one of the same element (<paramref name="part"/>, the research index 0..3), through the ordinary
        /// shed path: a proxy and a sealed starvation - its crystal, its skeleton, no kill credit (the guest's own kill
        /// already credited the shooter).
        /// </summary>
        void IReplicatedVirtualBody.ApplyReplicatedVirtualLoss(byte part, Vector3 world, string killer)
        {
            if (_job == null || !IsSimAuthority) return;
            var inst = _job.Instances;
            int best = -1;
            float bestScore = float.MaxValue;
            for (int i = 0; i < _cap; i++)
            {
                if (!inst[i].Alive || _gone[i] || _starving[i]) continue;
                float score = (Uni(inst[i].CurPos) - world).sqrMagnitude;
                if (inst[i].HeartFrom != part) score += 1e12f;   // another element only when none of this one is left
                if (score < bestScore) { bestScore = score; best = i; }
            }
            if (best < 0) return;
            if (_proxy[best] || TrySpawnProxy(best, force: true))
            {
                _starving[best] = true;
                _wantedAt[best] = Time.time;
            }
        }
    }
}
