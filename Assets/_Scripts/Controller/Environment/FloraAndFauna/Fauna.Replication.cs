using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // Fauna, part: network replication (Docs/ECOSYSTEM_NETWORK_SYNC.md). Who decides (IsSimAuthority), the puppet
    // contract, the replicated identity, death and damage, and the per-creature extra state the stream carries
    // (FaunaPopulationSync). Split out of Fauna.cs, which is over its size budget (check_agent_first.py).
    public abstract partial class Fauna
    {
        // ===================================================================
        //  Network replication - authority, puppets, replicated decisions
        //  (Docs/ECOSYSTEM_NETWORK_SYNC.md; the transport is the cell's ONE
        //   batched stream, FaunaPopulationSync - no creature carries a
        //   NetworkObject, and this file imports nothing from Unity.Netcode)
        // ===================================================================

        FaunaPopulationSync _stream;
        ushort _streamId;
        bool _applyingReplicatedLoss;

        /// <summary>The stream this creature is on (the server's record, or a client's puppet), or null.</summary>
        public FaunaPopulationSync Stream => _stream;

        /// <summary>This creature's id on its cell's stream (0 when it is not streamed).</summary>
        public ushort StreamId => _stream ? _streamId : (ushort)0;

        /// <summary>Called by <see cref="FaunaPopulationSync"/> when it takes this creature onto its stream.</summary>
        internal void BindStream(FaunaPopulationSync stream, ushort id)
        {
            _stream = stream;
            _streamId = id;
        }

        /// <summary>
        /// Called by <see cref="FaunaPopulationSync"/> on the SERVER, right after this creature's birth was written to
        /// the stream: everything it publishes from here reaches a puppet that already exists. A creature can be taken
        /// onto a stream long after it was born (the host's lava lamp grows before its Relay session starts, B36, and
        /// the stream adopts the standing population when it spawns), and onto a second stream after the first went
        /// away, so whatever state it published "once" is published again here: the base re-sends the leash mark, and a
        /// subclass with its own channel clears its "already published" latch and calls the base.
        /// </summary>
        protected internal virtual void OnStreamBound()
        {
            if (IsSimAuthority && Leash != null && !_diedThisLife) ShowLeashMark();
        }

        /// <summary>Called by <see cref="FaunaPopulationSync"/> when the stream itself goes away (a despawn).</summary>
        internal void UnbindStream(FaunaPopulationSync stream)
        {
            if (_stream != stream) return;
            _stream = null;
            _streamId = 0;
        }

        /// <summary>
        /// Publish this creature's extra state on <paramref name="channel"/> (up to
        /// <see cref="FaunaExtraState.MaxPayload"/> bytes) to every peer: kept per creature for late joiners and delivered
        /// to each puppet's <see cref="OnReplicatedExtraState"/>. The API S4 (a shapeshifter's form) and S5 (colonies,
        /// virtual bodies) build on. Call it on the SIMULATING peer, after the state is applied locally. False (and
        /// nothing sent) when this creature is not streamed or this peer is not its authority - so a caller never
        /// needs its own network check.
        /// </summary>
        protected internal bool PublishExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload) =>
            IsSimAuthority && _stream && _stream.ServerPublishExtra(this, channel, payload);

        /// <summary>
        /// This creature's heart passes on with it (into the colony it merges into, the body that takes it in, the species
        /// it becomes): the heart is put out, so the death that follows frees no crystal (a death frees only a heart
        /// that is still active). Call it on the SIMULATING peer, right before that death: every puppet's heart is put
        /// out too (<see cref="FaunaExtraChannel.HeartPassedOn"/>, sent ahead of the death on the same ordered stream),
        /// so no guest is left a crystal the host never dropped.
        /// </summary>
        protected internal void PassHeartOn()
        {
            if (crystal) crystal.gameObject.SetActive(false);
            PublishExtraState(FaunaExtraChannel.HeartPassedOn, System.ReadOnlySpan<byte>.Empty);
        }

        /// <summary>The stream delivered extra state to this puppet. Routed through <see cref="OnReplicatedExtraState"/>.</summary>
        internal void ReceiveExtraState(FaunaExtraChannel channel, byte[] payload) =>
            OnReplicatedExtraState(channel, payload ?? System.Array.Empty<byte>());

        /// <summary>
        /// A PUPPET received extra state on <paramref name="channel"/> (late joiners get the latest of each, right after
        /// the birth). The base handles the leash mark, a steal and a shielded body; a subclass that publishes its own
        /// channel overrides this, handles it, and calls the base for the rest. An unknown channel is ignored, so an old
        /// build reads a newer one's state as nothing.
        /// </summary>
        protected virtual void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            switch (channel)
            {
                case FaunaExtraChannel.LeashMark when payload.Length >= 4:
                    FaunaNetworkSync.UnpackLeashMark(System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(payload),
                        out var markDomain, out float lean, out float glow);
                    ApplyLeashMark(markDomain, lean, glow);
                    break;
                case FaunaExtraChannel.StolenDomain when payload.Length >= 1:
                    if (payload[0] != 0) ApplyStolenDomain((Domains)payload[0]);
                    break;
                case FaunaExtraChannel.ShieldBody:
                    ApplyShieldBody();
                    break;
                case FaunaExtraChannel.HeartPassedOn:
                    if (crystal) crystal.gameObject.SetActive(false);
                    break;
            }
        }

        /// <summary>
        /// True when THIS peer decides what this creature does - goals, feeding, starvation,
        /// predation, reproduction, death. False only on a party CLIENT's replicated puppet.
        ///
        /// Every DECISION is gated on this; nothing else is. A puppet still moves (its
        /// stream moves it), still keeps the movers contract, and still GRAZES its own
        /// peer's prisms - because fauna consumption is the only legal down-force on mass and a
        /// client whose creatures ate nothing would accumulate prisms without a sink.
        /// </summary>
        public bool IsSimAuthority { get; private set; } = true;

        /// <summary>
        /// Turn this creature into a replicated puppet. Called by <see cref="FaunaPopulationSync"/>
        /// BEFORE the client's visual init, so the sim halves never start in the first place
        /// rather than being started and then stopped.
        /// </summary>
        public void EnterPuppetMode()
        {
            IsSimAuthority = false;
            OnEnteredPuppetMode();
        }

        /// <summary>Subclass hook for anything that must stop when this creature becomes a
        /// puppet (a manager registration, a steering coroutine started outside Start).</summary>
        protected virtual void OnEnteredPuppetMode() { }

        /// <summary>
        /// Rebuild this puppet as the SAME individual the server spawned, from the replicated
        /// identity. This is not cosmetic: a lifeform is its species and its element and nothing
        /// else (Docs/ECOSYSTEM.md §40), and the element states the body scale, the variant
        /// tuning and the HEART SIZE - and a heart's world scale IS the collect reward and the
        /// collect reward. A client that re-rolled its own element would pay a different
        /// price for the same kill.
        ///
        /// Routed through the ordinary <see cref="AssignLineage"/> inherit path, so the puppet
        /// takes exactly the code a server-side offspring takes; nothing is re-rolled.
        /// </summary>
        public void ApplyReplicatedIdentity(Cell host, FaunaConfigurationSO config,
                                            FaunaConfigurationSO paletteSibling, Element element)
        {
            if (config)
            {
                var tuning = paletteSibling ? paletteSibling.Variant : config.Variant;
                AssignLineage(host, config, new LifeformVariantPick<FaunaVariantTuning>(element, tuning));
                return;
            }

            // Unlisted species (spawned outside the host cell's profile - a toy release, the
            // freestyle conveyor). Still honour the element so the heart matches; there is no
            // config to bind a lineage to.
            if (element != Element.None) ProvisionHeart(element);
        }

        /// <summary>
        /// The server decided this creature died. Run the SAME sealed death locally so each peer
        /// drops its own crystal and withers its own body: mass is conserved on every peer and
        /// nothing pops out of existence (the continuity law). The style travels with the
        /// decision because the style IS the animation - a jousted creature unravels outward
        /// from the heart, a starved one inward from its extremities, a devoured one suctions
        /// into a mouth (Docs/ECOSYSTEM.md §26).
        /// </summary>
        public void ApplyReplicatedDeath(LifeformDeathStyle style)
        {
            if (_diedThisLife) return;
            _deathStyle = style;
            // Attribution is a DECISION and belongs to the server: ReportKill is authority-gated,
            // so this local death scores for nobody and cannot double-credit the shooter.
            Die();
        }

        /// <summary>
        /// Apply the loss of the body prism at <paramref name="prismIndex"/> that another peer
        /// resolved. The index is a position in <see cref="BodyPrisms"/> -
        /// <c>GetComponentsInChildren</c> order over an identical prefab hierarchy, so it names
        /// the same prism on every peer with nothing extra to keep in sync. Idempotent: a prism
        /// already gone is a no-op, which is what makes the shooter's own echo harmless.
        /// <para>Virtual for the bodies that are not one prefab hierarchy (S4): a shapeshifter drops an index past its
        /// current form's prisms (a loss aimed at the body it had before a change), and a colony whose members carry
        /// the prisms unpacks the member from the index (<see cref="ColonyMemberPrism"/>).</para>
        /// </summary>
        public virtual void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            var prisms = _bodyPrisms;
            if (prisms == null || prismIndex < 0 || prismIndex >= prisms.Length) return;
            var hp = prisms[prismIndex];
            if (!hp || hp.destroyed) return;

            // Devastate so the prism actually dies rather than shedding a shield: the peer that
            // fired already resolved that this hit was lethal to the prism, and re-running the
            // shield ladder here would leave the two peers' bodies different. The flag stops a
            // puppet reporting a loss it was just told about back to the server.
            _applyingReplicatedLoss = true;
            try { hp.Damage(Vector3.zero, domain, killerName, devastate: true); }
            finally { _applyingReplicatedLoss = false; }
        }

        /// <summary>Index of a body prism for replication, or -1 if it is not one of ours.</summary>
        protected int IndexOfBodyPrism(HealthPrism prism)
        {
            var prisms = _bodyPrisms;
            if (prisms == null || !prism) return -1;
            for (int i = 0; i < prisms.Length; i++)
                if (ReferenceEquals(prisms[i], prism)) return i;
            return -1;
        }

        /// <summary>
        /// Removal routing for a spent husk: false, always - every peer removes its own husk once
        /// its own wither is done. A streamed creature has no NetworkObject (the stream replaced the
        /// per-creature rig), so there is nothing for a server to despawn and no grace to wait for:
        /// the death event left the stream at the moment the server decided it, and each peer's
        /// <see cref="Die"/> runs its own wither from there. Kept so the husk-removal points read
        /// the same in every species (the virtual-body fauna call it too).
        /// </summary>
        protected bool DespawnOrDestroy() => false;
    }
}
