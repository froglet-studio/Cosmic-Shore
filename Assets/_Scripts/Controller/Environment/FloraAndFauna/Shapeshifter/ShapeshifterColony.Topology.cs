using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // ShapeshifterColony, part: the topology on the stream (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4, channel 17). What the
    // host publishes, what a guest's copy makes of it, and a member's prism losses on the colony's stream id. Moved out of
    // ShapeshifterColony.cs unchanged on 2026-12-30, when that file passed the size limit (check_agent_first.py).
    public partial class ShapeshifterColony
    {
        /// <summary>The host's topology now. Sends nothing when the colony is not streamed.</summary>
        void PublishTopology()
        {
            if (!IsSimAuthority || _colony < 0 || _lib == null) return;
            var layout = _lib.Colonies[_colony].Layout(_layoutCount);
            if (layout.Length > KaijuTopologyState.MostMembers) return;   // no library colony is this big (100 at most)
            if (!Stream) { _left.Clear(); return; }                        // not streamed: no puppet holds a member to let go
            var members = new byte[layout.Length];
            if (!_born)
            {
                // still being born: station i is member i, unless it already died
                for (int k = 0; k < members.Length; k++)
                    members[k] = _goneUnborn.Contains((byte)k) ? KaijuTopologyState.NoMember : (byte)Mathf.Min(k, KaijuTopologyState.MostMemberId);
            }
            else
            {
                for (int k = 0; k < members.Length; k++) members[k] = KaijuTopologyState.NoMember;
                for (int i = 0; i < _slots.Count; i++)
                {
                    int k = System.Array.IndexOf(layout, _slots[i].Record);
                    if (k >= 0) members[k] = _slots[i].Id;
                }
                // the jousted members the body carries, for a guest that was not here to see it
                for (int i = 0; i < _dead.Count; i++)
                {
                    int k = _dead[i].Member ? System.Array.IndexOf(layout, _dead[i].Record) : -1;
                    if (k >= 0) members[k] = KaijuTopologyState.Carried(_dead[i].Id);
                }
            }

            // who left alive since the last word (went free, a daughter's): told once, to the puppets that hold them. A
            // colony that is not streamed has no puppet to tell, and a late joiner bears only the members named.
            var left = _left.Count > 0 && _left.Count + members.Length <= KaijuTopologyState.MostMembers ? _left.ToArray() : System.Array.Empty<byte>();
            _left.Clear();

            var state = new KaijuTopologyState
            {
                Epoch = ++_epoch,
                Colony = (ushort)_colony,
                Tilt = _tilt,
                Heading = _heading,
                // a serpent's place is its head's carrier length along its path (it does not wrap); the others' their angle
                Theta = _path != null ? _sigma / Mathf.Max(1f, _orbit.Radius) : _theta,
                Radius = _orbit.Radius,
                Clock = _clock,
                Time = ShapeshifterNetClock.Now,
                MovedAt = _lastMovedAt,
                DeathStyle = _lastDeathStyle,
                Flags = (byte)((_inside ? KaijuTopologyState.FlagInside : 0) | (_departing ? KaijuTopologyState.FlagDeparting : 0) |
                               (_path != null ? KaijuTopologyState.FlagPath : 0)),
                WantRadius = _wantRadius,
                Members = members,
                Left = left,
                // a merged colony growing into its size: the size it shows now, the size its mass has paid for, and the
                // share it was born at (its easing rate); all 1 once it is its own size
                GrowShown = _shown,
                GrowTo = _growTo,
                GrowFrom = _growFrom,
            };
            _growToSent = _growTo;
            var bytes = new byte[state.SizeOf];
            if (!state.TryWrite(bytes, out _)) return;
            if (PublishExtraState(FaunaExtraChannel.ColonyTopology, bytes))
            {
                _published = true;
                _nextOrbitPublish = Time.unscaledTime + orbitResyncSeconds;
            }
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
            if (_lib == null || !KaijuTopologyState.TryRead(payload, out var state)) return;
            if (_hasTopology && !ShapeshifterFormState.IsNewer(state.Epoch, _epoch)) return;
            if (state.Colony >= _lib.Colonies.Length) return;
            var colony = _lib.Colonies[state.Colony];
            var layout = colony.Layout(state.Members.Length);
            if (layout.Length != state.Members.Length) return;      // another library: nothing here can be placed
            _epoch = state.Epoch;

            if (!_hasTopology)
            {
                // the first word: the host's colony, its orbit and its members, born here as the host bore them
                _hasTopology = true;
                _colony = state.Colony;
                _layoutCount = state.Members.Length;
                _tilt = state.Tilt;
                _heading = state.Heading;
                _inside = state.Inside;
                _departing = state.Departing;
                float elapsed = ShapeshifterNetClock.Since(state.Time);
                Vector3 centre = HostCell ? HostCell.transform.position : transform.position;
                transform.position = centre;
                _orbit = ShapeshifterOrbit.Around(centre.x, centre.y, centre.z, Mathf.Max(1f, state.Radius), _tilt, _heading);
                _theta = state.Theta + swimSpeed / Mathf.Max(1f, state.Radius) * elapsed;
                _clock = state.Clock + elapsed;
                _wantRadius = state.WantRadius;
                TakeGrowth(state);
                // a colony born a serpent swims its path from the host's place on it (BeginPath reads _theta as the head's
                // carrier angle); one that has since become a colony that is not a serpent swims the plain circle, as
                // the host's path does by then
                if (state.SwimsPath && colony.IsSerpent) BeginPath(colony, _layoutCount);
                if (isActiveAndEnabled) StartCoroutine(Bear(layout, state.Members));
                return;
            }
            if (!_born)
            {
                // still bearing what the host named: the newest is applied once every member exists, with everyone who
                // left meanwhile (a topology lists its leavers once)
                if (_hasPendingTopology && _pendingTopology.Left is { Length: > 0 } earlier)
                {
                    var all = new byte[earlier.Length + state.Left.Length];
                    earlier.CopyTo(all, 0);
                    state.Left.CopyTo(all, earlier.Length);
                    state.Left = all;
                }
                _pendingTopology = state;
                _hasPendingTopology = true;
                return;
            }
            ApplyTopology(state);
        }

        /// <summary>
        /// A puppet takes the host's topology. The members it no longer names are gone: one it lists as having LEFT goes
        /// without a death (it went free, or a daughter took it: the host's new creature arrives on the stream as
        /// itself), any other dies the host's death, in its style. One it names as CARRIED was jousted: it dies that death
        /// here if it still lives, and the body carries it. A member id this puppet does not hold is one the
        /// host took in: it is born at its station. The rest take the stations it names (the host's closing of ranks),
        /// and the swim follows its orbit.
        /// </summary>
        void ApplyTopology(in KaijuTopologyState state)
        {
            var colony = _lib.Colonies[state.Colony];
            var layout = colony.Layout(state.Members.Length);
            if (layout.Length != state.Members.Length) return;

            for (int i = _slots.Count - 1; i >= 0; i--)
            {
                var slot = _slots[i];
                var fate = state.FateOf(slot.Id);
                if (fate is ColonyMemberFate.Lives or ColonyMemberFate.Carried) continue;     // its station, below
                if (slot.Member && !slot.Member.IsDead)
                {
                    if (fate == ColonyMemberFate.Left) slot.Member.Depart();
                    else slot.Member.ApplyReplicatedDeath((LifeformDeathStyle)state.DeathStyle);   // HandleMemberDeath takes its slot
                }
                _slots.Remove(slot);
            }

            bool reshaped = state.Colony != _colony || state.Members.Length != _layoutCount;
            // the host's body took another shape: it laid its dead down; and it has let go of whoever it no longer names
            if (reshaped) LayDownTheDead();
            else LayDownTheUnnamed(state);
            // before a member is born or moved: its crystal is its station's in THIS colony (BearMember reads _colony)
            _colony = state.Colony;
            _layoutCount = state.Members.Length;

            float movedAt = Time.time - ShapeshifterNetClock.Since(state.MovedAt);
            bool anyoneLives = state.AnyoneLives;
            for (int k = 0; k < layout.Length; k++)
            {
                if (!KaijuTopologyState.TryStation(state.Members[k], out byte id, out bool carried)) continue;
                var slot = _slots.Find(s => s.Id == id);
                if (slot != null && slot.Member && slot.Record != layout[k]) MoveSlot(slot, layout[k], movedAt, colony);
                if (!carried)
                {
                    if (slot == null) BearAt(colony, layout[k], id, false);     // the host took a free shapeshifter in
                }
                else if (slot != null)
                {
                    // jousted since the last word: it dies that death here, and the body carries it (HandleMemberDeath)
                    if (slot.Member && !slot.Member.IsDead) slot.Member.ApplyReplicatedDeath(LifeformDeathStyle.Jousted);
                    _slots.Remove(slot);
                }
                // (one this puppet does not hold it has already lost here, every prism of it shot: it is not born again.
                // One jousted before this puppet joined is in its first word, which Bear bears.)
            }
            // the host's colony came apart (every member went free) or its last member died: its dead are laid down and its
            // heart is freed here too
            if (!anyoneLives)
            {
                LayDownTheDead();
                FreeColonyHeart();
            }

            _inside = state.Inside;
            _departing = state.Departing;
            _wantRadius = state.WantRadius;
            TakeGrowth(state);
            if (reshaped) RetargetPath(colony, _layoutCount);

            // the swim: where the host is on the circle now, eased into; the wave clock and the radius are taken as sent
            float elapsed = ShapeshifterNetClock.Since(state.Time);
            float radius = Mathf.Max(1f, state.Radius);
            float predicted = state.Theta + swimSpeed / radius * elapsed;
            if (_path != null)
            {
                // a serpent's path is not a closed circle: its place is the carrier length itself, and the path keeps
                // its angles when the circle's radius changes (as SwimThePath widens it)
                if (!Mathf.Approximately(radius, _orbit.Radius))
                {
                    float g = radius / Mathf.Max(1f, _orbit.Radius);
                    _sigma *= g;
                    _path.Rescale(g);
                    _orbit.Radius = radius;
                    _path.Orbit = _orbit;
                }
                _thetaCorrection = predicted - _sigma / radius;
            }
            else
            {
                _orbit.Radius = radius;
                _thetaCorrection = Mathf.DeltaAngle(_theta * Mathf.Rad2Deg, predicted * Mathf.Rad2Deg) * Mathf.Deg2Rad;
            }
            _clock = state.Clock + elapsed;
        }

        /// <summary>
        /// A puppet takes the host's growth into its size (ShapeshifterColony.Growth): the size the host shows, moved on
        /// by the time since it was sent at the host's own rate, and the size its mass has paid for. GrowIntoSize then
        /// eases it there as the host's does; a puppet never weighs or grazes (it holds no <c>_brought</c>), so its target
        /// is the host's alone. Without it a guest drew the colony full size at once while the host's was a fraction of
        /// it, with every member, and every prism a vessel can hit, elsewhere.
        /// </summary>
        void TakeGrowth(in KaijuTopologyState state)
        {
            if (state.Grown)
            {
                _shown = _growTo = _growFrom = 1f;
                return;
            }
            _growFrom = Mathf.Clamp(state.GrowFrom > 0f ? state.GrowFrom : state.GrowShown, ShapeshifterGrowth.MinSize, 4f);
            _growTo = Mathf.Clamp(state.GrowTo > 0f ? state.GrowTo : 1f, ShapeshifterGrowth.MinSize, 4f);
            // moved on by the time since it was sent, by the host's own step (ShapeshifterGrowth, the same arithmetic)
            _shown = ShapeshifterGrowth.Step(Mathf.Clamp(state.GrowShown, ShapeshifterGrowth.MinSize, 4f), _growTo, _growFrom,
                                             growSeconds, ShapeshifterNetClock.Since(state.Time));
        }

        // ── A member's prism, on the colony's stream id (ColonyMemberPrism) ─────────────────────────────────────

        /// <summary>The host lost a member's prism (its own shot, or a guest's report it applied): every guest drops it.</summary>
        internal void MemberPrismLost(ShapeshifterMember member, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(member.ColonyId, prism);
            if (stream && IsSimAuthority && packed >= 0) stream.ServerPrismLost(this, packed, killerName);
        }

        /// <summary>A guest shot a puppet member's prism: the host decides what the shot did.</summary>
        internal void ReportMemberPrismLoss(ShapeshifterMember member, int prism, string killerName)
        {
            var stream = Stream;
            int packed = ColonyMemberPrism.Pack(member.ColonyId, prism);
            if (stream && !IsSimAuthority && packed >= 0) stream.ClientReportPrismLoss(StreamId, packed, killerName);
        }

        /// <summary>The index names a member and its prism (<see cref="ColonyMemberPrism"/>); the anchor has no prism.</summary>
        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            ColonyMemberPrism.Unpack(prismIndex, out int id, out int prism);
            var slot = _slots.Find(s => s.Id == id) ?? _dead.Find(s => s.Id == id);
            if (slot != null && slot.Member) slot.Member.ApplyColonyPrismLoss(prism, killerName);
        }
    }
}
