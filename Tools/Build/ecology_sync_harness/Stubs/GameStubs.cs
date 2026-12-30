// Stand-ins for the game types the real replication sources reach into. Each is the smallest thing that keeps the
// CALL ORDER and the STATE the real class has at the lines named beside it; none of it is the shipped code, and the
// report (Docs/Multiplayer/ECOLOGY_SYNC_RECHECK.md) says so. The shipped code is the REAL list in run.sh.
using System;
using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Utility
{
    public enum CSLogChannel { Ecology, ToyBox, NetworkFlow, Boot }

    public static class CSDebug
    {
        public static readonly List<string> Lines = new();
        public static bool IsVerbose(CSLogChannel c) => true;
        public static void LogVerbose(CSLogChannel c, string m) => Lines.Add("V " + m);
        public static void LogWarning(string m) => Lines.Add("W " + m);
        public static void LogError(string m) => Lines.Add("E " + m);
    }

    public class FaunaVariantTuning { }
    public class FloraVariantTuning { }

    public readonly struct LifeformVariantPick<TTuning> where TTuning : class
    {
        public readonly Element Element;
        public readonly TTuning Tuning;
        public LifeformVariantPick(Element element, TTuning tuning) { Element = element; Tuning = tuning; }
    }

    public class FaunaConfigurationSO : ScriptableObject
    {
        public bool NetworkSynced;
        public CosmicShore.Gameplay.Fauna FaunaPrefab;
        public List<FaunaConfigurationSO> ElementPalette;
        public FaunaVariantTuning Variant = new();
    }

    public class FloraConfigurationSO : ScriptableObject
    {
        public bool NetworkSynced = true;
        public CosmicShore.Gameplay.Flora FloraPrefab;
        public List<FloraConfigurationSO> ElementPalette;
        public FloraVariantTuning Variant = new();
    }

    public class SpawnProfileSO : ScriptableObject
    {
        public List<FloraConfigurationSO> SupportedFloras = new();
    }

    public class CellConfigDataSO : ScriptableObject
    {
        public SpawnProfileSO SpawnProfile;
        public string CellName => name;
        public GameObject EnvironmentPrefab;
    }
}

namespace CosmicShore.Gameplay
{
    public interface ISpeciesDataOverride { void BindSpeciesData(FaunaConfigurationSO config); }

    public interface IFaunaLeash { bool TryGetLeashMark(out Domains domain, out float lean, out float glow); }

    public static class Spindle
    {
        public const float GlowQuantum = 1f / 32f;                                    // Spindle.cs:424
        public static byte QuantizeGlow(float glow) => (byte)Mathf.Clamp(Mathf.RoundToInt(glow / GlowQuantum), 0, 255);   // Spindle.cs:482
    }

    public static class NetworkSceneObjectGuard
    {
        public static int Neutralized;
        public static void NeutralizeStray(GameObject go, string why, bool deferred = false) => Neutralized++;
    }

    /// <summary>A body prism: destroyed by Damage(devastate), which tells its creature, as HealthPrism.Explode does.</summary>
    public class HealthPrism : MonoBehaviour
    {
        public bool destroyed;
        public Fauna Owner;
        public void Damage(Vector3 impact, Domains domain, string killerName, bool devastate = false)
        {
            if (destroyed) return;
            destroyed = true;
            if (Owner) Owner.OnBodyPrismExploded(this, killerName);
        }
    }

    // ── Fauna: the half Fauna.Replication.cs (real) is partial with ──────────────────────────────────────────────
    public abstract partial class Fauna : MonoBehaviour, IPrefabCopy
    {
        protected Cell cell, hostCell;
        protected FaunaConfigurationSO sourceConfig;
        public Domains domain;
        protected HealthPrism[] _bodyPrisms;
        bool _diedThisLife, _diedFromBodyLoss;
        LifeformDeathStyle _deathStyle = LifeformDeathStyle.Withered;
        LifeformVariantPick<FaunaVariantTuning>? _pick;
        Element _element = Element.None;

        // What a scenario reads back.
        public int Deaths, HeartsReleased, KillsReported, IdentityApplied, ShieldsApplied;
        public uint LeashMarkSeen;
        public string LastKiller = "";
        public LifeformDeathStyle DiedIn;
        public Vector3 Velocity;
        public float HuskUntil = float.PositiveInfinity;
        public int BodyPrismCount = 3;

        public IFaunaLeash Leash { get; set; }
        public Cell HostCell => hostCell;
        public Cell HomeCell => cell;
        public FaunaConfigurationSO SourceConfig => sourceConfig;
        public FaunaVariantTuning VariantTuningForReplication => _pick?.Tuning;
        public Element Element => _element;
        public Domains Domain => domain;
        public bool IsDying => _diedThisLife;                                         // Fauna.cs:733
        public bool IsDead => _diedThisLife;
        public LifeformDeathStyle DeathStyle { get => _deathStyle; set => _deathStyle = value; }
        public bool HasLiveBodyPrisms { get { if (_bodyPrisms != null) foreach (var p in _bodyPrisms) if (p && !p.destroyed) return true; return false; } }
        public int LiveBodyPrisms { get { int n = 0; if (_bodyPrisms != null) foreach (var p in _bodyPrisms) if (p && !p.destroyed) n++; return n; } }
        public HealthPrism BodyPrismAt(int i) => _bodyPrisms[i];

        public virtual void CopyFromPrefab(UnityEngine.Object prefab) { if (prefab is Fauna f) BodyPrismCount = f.BodyPrismCount; }

        public void SetTeam(Domains d) => domain = d;

        public virtual void Initialize(Cell host)
        {
            cell = host;
            crystal = new GameObject(name + " heart").transform;
            BuildBody(BodyPrismCount);
        }

        protected void BuildBody(int prisms)
        {
            _bodyPrisms = new HealthPrism[prisms];
            for (int i = 0; i < prisms; i++) _bodyPrisms[i] = gameObject.AddComponent<HealthPrism>();
            foreach (var p in _bodyPrisms) p.Owner = this;
        }

        // Fauna.AssignLineage: binds the species and registers in the cell's live book (lineageRegistered).
        public void AssignLineage(Cell host, FaunaConfigurationSO config) =>
            AssignLineage(host, config, new LifeformVariantPick<FaunaVariantTuning>(RolledElement, config.Variant));
        public Element RolledElement = Element.None;
        public void AssignLineage(Cell host, FaunaConfigurationSO config, LifeformVariantPick<FaunaVariantTuning> pick)
        {
            hostCell = host; sourceConfig = config; _pick = pick; _element = pick.Element;
            IdentityApplied++;
            host.RegisterLiveFauna(this);
        }
        protected void ProvisionHeart(Element element) => _element = element;

        // The heart Fauna.Replication.cs's PassHeartOn puts away (LifeForm.crystal in the game): made at Initialize.
        protected Component crystal;
        public bool HeartShown => crystal && crystal.gameObject.activeInHierarchy;

        void ShowLeashMark()                                                          // Fauna.cs:212
        {
            Domains markDomain = default;
            float lean = 0f, glow = 0f;
            if (Leash == null || !Leash.TryGetLeashMark(out markDomain, out lean, out glow)) lean = glow = 0f;
            ApplyLeashMark(markDomain, lean, glow);
            uint packed = FaunaNetworkSync.PackLeashMark(markDomain, lean, glow);
            Span<byte> payload = stackalloc byte[4];
            System.Buffers.Binary.BinaryPrimitives.WriteUInt32LittleEndian(payload, packed);
            PublishExtraState(FaunaExtraChannel.LeashMark, payload);
        }
        public void SetLeash(IFaunaLeash holder) { Leash = holder; ShowLeashMark(); }
        void ApplyLeashMark(Domains d, float lean, float glow) => LeashMarkSeen = FaunaNetworkSync.PackLeashMark(d, lean, glow);
        internal void ApplyStolenDomain(Domains thief) => SetTeam(thief);
        internal bool ApplyShieldBody() { ShieldsApplied++; return true; }
        public bool StealInto(Domains thief)                                          // Fauna.cs:2012
        {
            if (!IsSimAuthority || _diedThisLife || domain == thief) return false;
            ApplyStolenDomain(thief);
            Span<byte> payload = stackalloc byte[1];
            payload[0] = (byte)thief;
            PublishExtraState(FaunaExtraChannel.StolenDomain, payload);
            return true;
        }

        public virtual void OnBodyPrismExploded(HealthPrism prism, string killerName)   // Fauna.cs:1576-1604
        {
            var stream = _stream;
            if (stream)
            {
                int index = IndexOfBodyPrism(prism);
                if (IsSimAuthority)
                {
                    if (index >= 0) stream.ServerPrismLost(this, index, killerName);
                }
                else
                {
                    if (index >= 0 && !_applyingReplicatedLoss) stream.ClientReportPrismLoss(_streamId, index, killerName);
                    return;
                }
            }
            else if (!IsSimAuthority) return;

            if (_diedFromBodyLoss || HasLiveBodyPrisms) return;
            _diedFromBodyLoss = true;
            Die(killerName);
        }

        /// <summary>A local shot at body prism <paramref name="index"/> (a projectile is a pooled LOCAL object).</summary>
        public void Shoot(int index, string killerName)
        {
            if (_bodyPrisms == null || index < 0 || index >= _bodyPrisms.Length) return;
            _bodyPrisms[index].Damage(Vector3.zero, domain, killerName, devastate: true);
        }

        public void Kill(LifeformDeathStyle style, string killerName = "") { if (_diedThisLife) return; _deathStyle = style; Die(killerName); }

        protected void Die(string killerName = "")                                    // Fauna.cs:1777-1802
        {
            _diedThisLife = true;
            if (_stream && IsSimAuthority) _stream.ServerDied(this, _deathStyle);
            HeartsReleased++;                 // every peer drops its own crystal (mass conserved per peer)
            Deaths++;
            DiedIn = _deathStyle;
            LastKiller = killerName;
            if (IsSimAuthority && !string.IsNullOrEmpty(killerName)) KillsReported++;   // ReportKill is authority-gated (Fauna.cs:1890)
            HuskUntil = Time.time + 1.5f;     // each peer removes its own husk after its own wither
        }

        protected virtual void OnDestroy()                                            // Fauna.cs:693-702
        {
            if (_stream) _stream.Forget(this);
            _stream = null;
            if (hostCell) hostCell.UnregisterLiveFauna(this);
        }

        /// <summary>One frame of this creature: the authority swims, every peer removes its own husk when its wither is over.</summary>
        public virtual void Tick(float dt)
        {
            if (_diedThisLife)
            {
                if (Time.time >= HuskUntil) Destroy(gameObject);
                return;
            }
            if (IsSimAuthority) transform.position += Velocity * dt;
        }
    }

    // The class tree FaunaNetworkSync.StreamFlies tests against (the shipped inheritance: LightFauna.cs, GrownFauna.cs,
    // ShapeshifterFauna.cs, Boid.cs, BeeFauna.cs, ShapeshifterColony.cs, ShapeshifterMember.cs, WormFauna.cs,
    // WormSegmentFauna.cs). run.sh checks the declarations still read this way (check_class_tree in Program.cs).
    public class LightFauna : Fauna { }
    public class GrownFauna : LightFauna { }
    public class Boid : Fauna { }
    public class BeeFauna : Boid { }
    public class ShapeshifterColony : Fauna { }
    public class ShapeshifterMember : Fauna { }
    public class WormFauna : Fauna { }
    public class WormSegmentFauna : Fauna { }
    public class SwarmTadpoleFauna : Fauna { }
    public class BuilderColonyFauna : Fauna { }
    public class SubstrateFauna : Fauna { }
    public class SubstrateAgentFauna : Fauna { }

    /// <summary>
    /// The swarm's networked half, modelled on SwarmFauna.Replication.cs (ReplicationTick / PublishCensus / FollowCensus
    /// / OnStreamBound / OnReplicatedExtraState / ReportMemberLoss / ApplyReplicatedVirtualLoss) over the REAL
    /// VirtualBodyCensus and VirtualCensusRules. The body is four member counts, one an element.
    /// </summary>
    public class SwarmFauna : Fauna, IReplicatedVirtualBody
    {
        const float CensusPublishInterval = 0.5f;
        static readonly byte[] s_censusBytes = new byte[VirtualBodyCensus.Size];
        VirtualBodyCensus _publishedCensus, _hostCensus;
        float _censusPublishedAt = float.NegativeInfinity;
        bool _censusEverPublished, _hasHostCensus;
        public readonly int[] Members = { 10, 10, 10, 10 };
        public int Form, HostSheds, Publishes, Laid, Shed;
#if !ECOSYNC_BASE
        const float LossConfirmSeconds = 4f;
        readonly PendingVirtualLosses _pendingLosses = new();
        int PendingLive => _pendingLosses.Live;
        int PendingOf(int e) => _pendingLosses.Of(e);
#else
        int PendingLive => 0;
        int PendingOf(int e) => 0;
#endif
        public int Live => Members[0] + Members[1] + Members[2] + Members[3];
        public bool HasHostCensus => _hasHostCensus;

        public override void Initialize(Cell host) { cell = host; BuildBody(0); }

        VirtualBodyCensus TakeCensus()
        {
            var census = new VirtualBodyCensus { Live = (ushort)Live, Form = (byte)Form };
            for (int e = 0; e < 4; e++) census.Set(e, Members[e]);
            return census;
        }
        void PublishCensus()
        {
            if (!Stream) return;
            var census = TakeCensus();
            bool changed = !_censusEverPublished || !census.Equals(_publishedCensus);
            if (!VirtualCensusRules.ShouldPublish(changed, Time.unscaledTime, _censusPublishedAt, CensusPublishInterval)) return;
            int n = census.Write(s_censusBytes);
            if (n == 0 || !PublishExtraState(FaunaExtraChannel.VirtualBody, new ReadOnlySpan<byte>(s_censusBytes, 0, n))) return;
            _publishedCensus = census; _censusPublishedAt = Time.unscaledTime; _censusEverPublished = true; Publishes++;
        }
        void FollowCensus()
        {
#if !ECOSYNC_BASE
            _pendingLosses.Expire(Time.unscaledTime, LossConfirmSeconds);
#endif
            if (VirtualCensusRules.Excess(Live, _hostCensus.Live) > 0)
            {
                for (int e = 0; e < 4; e++) if (Members[e] > _hostCensus[e]) { Members[e]--; Shed++; return; }   // one a tick
                for (int e = 0; e < 4; e++) if (Members[e] > 0) { Members[e]--; Shed++; return; }
            }
            if (Live < _hostCensus.Live - PendingLive)
                for (int e = 0; e < 4; e++)
                    if (VirtualCensusRules.Funding(_hostCensus[e] - PendingOf(e), Members[e], 1f, 0f) > 0f) { Members[e]++; Laid++; return; }
            Form = _hostCensus.Form;
        }
#if !ECOSYNC_BASE
        protected internal override void OnStreamBound()
        {
            _censusEverPublished = false; _censusPublishedAt = float.NegativeInfinity;
            base.OnStreamBound();
        }
#endif
        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)
        {
            if (channel == FaunaExtraChannel.VirtualBody && VirtualBodyCensus.TryRead(payload, out var census))
            {
#if !ECOSYNC_BASE
                if (_hasHostCensus) _pendingLosses.Confirm(_hostCensus, census);
#endif
                _hostCensus = census; _hasHostCensus = true; return;
            }
            base.OnReplicatedExtraState(channel, payload);
        }
        /// <summary>A member dies HERE (a guest's weapon kills its own proxy at once and tells the host).</summary>
        public void KillMember(int element, Vector3 at)
        {
            if (Members[element] <= 0) return;
            Members[element]--;
            if (IsSimAuthority || !Stream) return;
            bool sent = Stream.ClientReportVirtualLoss(this, (byte)element, at, string.Empty);
#if !ECOSYNC_BASE
            if (sent) _pendingLosses.Report(element, Time.unscaledTime);
#endif
        }
        void IReplicatedVirtualBody.ApplyReplicatedVirtualLoss(byte part, Vector3 world, string killer)
        {
            if (!IsSimAuthority) return;
            int e = part < 4 && Members[part] > 0 ? part : Array.FindIndex(Members, m => m > 0);
            if (e < 0) return;
            Members[e]--; HostSheds++;
        }
        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (IsDying) return;
            if (IsSimAuthority) PublishCensus(); else if (_hasHostCensus) FollowCensus();
        }
    }

    /// <summary>The NCA creature's networked half, modelled on NcaCreatureFauna.Replication.cs over the REAL NcaScarSet
    /// and NcaScarWire: its age in steps and its open wounds, published on change.</summary>
    public class NcaCreatureFauna : Fauna, IReplicatedVirtualBody
    {
        const int GrowSteps = 64;
        static readonly byte[] s_scarBytes = new byte[FaunaExtraState.MaxPayload];
        readonly List<NcaScarWire> _publishedScars = new();
        int _publishedSteps = -1;
        float _scarsPublishedAt = float.NegativeInfinity;
        readonly NcaScarWire[] _hostScars = new NcaScarWire[NcaScarSet.MaxScars];
        public readonly List<NcaScarWire> Scars = new();
        public int Steps, Bites;
        public string LastBiter = "";

        public override void Initialize(Cell host) { cell = host; BuildBody(0); }
#if !ECOSYNC_BASE
        protected internal override void OnStreamBound()
        {
            _publishedScars.Clear(); _publishedSteps = -1; _scarsPublishedAt = float.NegativeInfinity;
            base.OnStreamBound();
        }
#endif
        void ReplicationTick()
        {
            if (!IsSimAuthority || !Stream) return;
            int n = Mathf.Min(Scars.Count, NcaScarSet.MaxScars);
            bool changed = n != _publishedScars.Count;
            for (int k = 0; !changed && k < n; k++) changed = !Scars[k].Equals(_publishedScars[k]);
            if (!changed && _publishedSteps < GrowSteps && Steps != _publishedSteps) changed = true;
            if (!VirtualCensusRules.ShouldPublish(changed, Time.unscaledTime, _scarsPublishedAt, 0.25f)) return;
            int bytes = NcaScarSet.Write(Scars.GetRange(0, n).ToArray(), Steps, s_scarBytes);
            if (bytes == 0 || !PublishExtraState(FaunaExtraChannel.VirtualBody, new ReadOnlySpan<byte>(s_scarBytes, 0, bytes))) return;
            _publishedScars.Clear(); _publishedScars.AddRange(Scars.GetRange(0, n));
            _publishedSteps = Steps; _scarsPublishedAt = Time.unscaledTime;
        }
        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)
        {
            if (channel == FaunaExtraChannel.VirtualBody)
            {
                int n = NcaScarSet.Read(payload, _hostScars, out int steps);
                if (n >= 0) { Scars.Clear(); for (int k = 0; k < n; k++) Scars.Add(_hostScars[k]); Steps = Mathf.Max(Steps, steps); return; }
            }
            base.OnReplicatedExtraState(channel, payload);
        }
        public void Bite(int segment, string killer)
        {
            if (!IsSimAuthority) { if (Stream) Stream.ClientReportVirtualLoss(this, (byte)segment, transform.position, killer); return; }
            Scars.Add(NcaScarWire.From(segment, 1, 2, 3f)); Bites++; LastBiter = killer;
        }
        void IReplicatedVirtualBody.ApplyReplicatedVirtualLoss(byte part, Vector3 world, string killer) { if (IsSimAuthority) Bite(part, killer); }
        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (IsDying) return;
            if (IsSimAuthority) { if (Steps < GrowSteps) Steps++; ReplicationTick(); }
        }
    }

    /// <summary>
    /// The shapeshifter's networked half, modelled on ShapeshifterFauna.cs (Change / ApplyChange / Publish /
    /// PublishCurrent / OnStreamBound / OnReplicatedExtraState / Settle / TickBehaviour), over the REAL
    /// ShapeshifterFormReplica and ShapeshifterFormState. The body is a form index, a target and a prism count.
    /// </summary>
    public class ShapeshifterFauna : LightFauna
    {
        readonly ShapeshifterFormReplica _replica = new();
        readonly byte[] _formBytes = new byte[ShapeshifterFormState.Size];
        bool _published;
        float _changeSeconds, _changeT;
        public int Form = 3, Target = -1, Prisms = 5, Reseats, Begins, Rests, Queued, DroppedLosses;
        public bool Changing => Target >= 0;
        public ShapeshifterFormReplica Replica => _replica;

        public override void Initialize(Cell host) { cell = host; BuildBody(20); for (int i = Prisms; i < 20; i++) _bodyPrisms[i].destroyed = true; }

        public bool Change(int to, float seconds)                                     // ShapeshifterFauna.Change
        {
            if (!_replica.MayDecide || Changing) return false;
            int from = Form;
            ApplyChange(to, seconds);
            _changeSeconds = seconds;
            Publish(from, to, ShapeshifterNetClock.Now, seconds);
            return true;
        }
        void ApplyChange(int to, float seconds) { Target = to; _changeSeconds = seconds; _changeT = 0f; }
        void Publish(int from, int to, float start, float seconds)
        {
            if (!_replica.MayDecide) return;
            var state = _replica.Decide(from, to, LivePrisms, start, seconds);
            state.Write(_formBytes);
            _published |= PublishExtraState(FaunaExtraChannel.ShapeshifterForm, _formBytes);
        }
        void PublishCurrent()
        {
            if (Changing) Publish(Form, Target, ShapeshifterNetClock.Now - _changeT, _changeSeconds);
            else Publish(Form, Form, ShapeshifterNetClock.Now, 0f);
        }
        public int LivePrisms => LiveBodyPrisms;

#if !ECOSYNC_BASE
        protected internal override void OnStreamBound() { _published = false; base.OnStreamBound(); }
#endif
        protected override void OnEnteredPuppetMode() { base.OnEnteredPuppetMode(); _replica.EnterPuppet(); }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)
        {
            if (channel != FaunaExtraChannel.ShapeshifterForm) { base.OnReplicatedExtraState(channel, payload); return; }
            if (!ShapeshifterFormState.TryRead(payload, out var state)) return;
            Settle(_replica.Receive(state, Changing, Form), state);
        }
        void Settle(ShapeshifterFormAction action, in ShapeshifterFormState state)
        {
            switch (action)
            {
                case ShapeshifterFormAction.Reseat:
                    Reseats++; Form = state.Form; Target = -1; MatchPrisms(state.Prisms, shed: true);
                    if (state.IsChanging) Join(state);
                    break;
                case ShapeshifterFormAction.Rest: Rests++; MatchPrisms(state.Prisms, shed: false); break;
                case ShapeshifterFormAction.Begin: Begins++; MatchPrisms(state.Prisms, shed: false); Join(state); break;
                case ShapeshifterFormAction.Queue: Queued++; break;
            }
        }
        void Join(in ShapeshifterFormState state)
        {
            ApplyChange(state.Target, state.Seconds);
            _changeT = state.ProgressAt(ShapeshifterNetClock.Now) * state.Seconds;
        }
        void MatchPrisms(int want, bool shed)
        {
            for (int i = 0; i < 20 && LiveBodyPrisms < want; i++) if (_bodyPrisms[i].destroyed) _bodyPrisms[i].destroyed = false;
            if (shed) for (int i = 19; i >= 0 && LiveBodyPrisms > want; i--) if (!_bodyPrisms[i].destroyed) _bodyPrisms[i].destroyed = true;
        }
        public void Grow() { for (int i = 0; i < 20; i++) if (_bodyPrisms[i].destroyed) { _bodyPrisms[i].destroyed = false; return; } }

        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            if (!_replica.AcceptsPrismLoss(prismIndex)) { DroppedLosses++; return; }
            base.ApplyReplicatedBodyPrismLoss(prismIndex, killerName);
        }

        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (IsDying) return;
            if (_replica.MayDecide && !_published && Stream) PublishCurrent();        // ShapeshifterFauna.TickBehaviour
            if (!Changing) return;
            _changeT += dt;
            if (_changeT < _changeSeconds) return;
            Form = Target; Target = -1;
            if (_replica.MayDecide) return;
            var action = _replica.TakePending(Form, out var pending);
            if (action != ShapeshifterFormAction.Ignore) Settle(action, pending);
        }
    }

    // ── Flora ─────────────────────────────────────────────────────────────────────────────────────────────────────
    public class Flora : MonoBehaviour
    {
        public Domains domain;
        public Element Element = Element.None;
        public FloraConfigurationSO SourceConfig;
        public bool IsDying, FromReplication;
        public bool IsOffspring { get; private set; }
        public Quaternion? PinnedRotation;
        public Vector3 PlantUp;
        public Cell Host;
        public LifeformVariantPick<FloraVariantTuning>? Pick;
        public FloraVariantTuning VariantTuningForReplication => Pick?.Tuning;
        public bool TryGetPlantUpOverride(out Vector3 up) { up = PlantUp; return PlantUp.sqrMagnitude > 0.0001f; }
        public void SetPlantPositionOverride(Vector3 position, Vector3 up = default) { transform.position = position; PlantUp = up; }
        public void MarkOffspring() => IsOffspring = true;
        public void ApplyReplicatedPlanting(Quaternion rotation, bool offspring)       // Flora.cs:164
        {
            PinnedRotation = rotation;
            if (!offspring) return;
            IsOffspring = true;
        }
        public void Plant() { }
        public void KillReplicated() => DieOnce();                                    // Flora.cs:754
        public void DieOnce()                                                          // Flora.cs:763
        {
            if (IsDying) return;
            IsDying = true;
            if (Host) FloraNetworkSync.ServerOnDied(Host, this);
            if (Host) Host.UnregisterSpawnedObject(gameObject);
            Destroy(gameObject);
        }
    }
    // Named by FloraSlotDataTests' per-class cases, which need the real classes and cannot run here (the runner says so).
    public class BorromeanFlora : Flora { }
    public class BeeHiveFlora : Flora { }
    public class BreathingCrystalFlora : Flora { }
    public class SnapTrapFlora : Flora { bool _budded; }
    public class PhysarumSclerotium : Flora { bool _budded; }

    public static class CellLifeSpawnerBase
    {
        // CellLifeSpawnerBase.SpawnFlora (158-256): the client gate, the instantiate, lineage, preInitialize, Initialize,
        // RegisterSpawned, and the replication seam, in that order.
        public static Flora SpawnFlora(Cell host, Flora floraPrefab, Domains? excludedDomain,
            FloraConfigurationSO config = null, Vector3? spawnPosition = null, Vector3? spawnUp = null,
            Quaternion? spawnRotation = null, LifeformVariantPick<FloraVariantTuning>? inherit = null,
            Action<Flora> preInitialize = null, Domains? domainOverride = null, bool fromReplication = false)
        {
            if (!host || !floraPrefab) return null;
            if (config && FloraNetworkSync.CanReplicate(host, config) && !fromReplication &&
                !FloraNetworkSync.IsSimAuthority && !host.IsSatellite)
                return null;

            var flora = UnityEngine.Object.Instantiate(floraPrefab, spawnPosition ?? Vector3.zero, spawnRotation ?? Quaternion.identity);
            flora.Host = host;
            flora.SourceConfig = config;
            flora.domain = domainOverride ?? Domains.Jade;
            flora.Pick = inherit ?? new LifeformVariantPick<FloraVariantTuning>(Element.None, config ? config.Variant : null);
            flora.Element = flora.Pick.Value.Element;
            flora.PlantUp = spawnUp ?? Vector3.zero;
            flora.FromReplication = fromReplication;
            preInitialize?.Invoke(flora);
            host.RegisterSpawnedObject(flora.gameObject);
            if (!fromReplication) FloraNetworkSync.ServerOnPlanted(host, config, flora);
            return flora;
        }

        // CellLifeSpawnerBase.SpawnFaunaWithDomain (322-370): the instantiate, the lineage bind, then the replication seam.
        // No client gate of its own: each caller asks (the executors, the crystal effect, EcologyToyRelay's host side).
        public static Fauna SpawnFaunaWithDomain(Cell host, Fauna faunaPrefab, Vector3 goal, Domains domain,
                                                 Vector3? spawnPosition = null, FaunaConfigurationSO cfg = null)
        {
            if (!host || !faunaPrefab) return null;
            var pop = UnityEngine.Object.Instantiate(faunaPrefab, spawnPosition ?? goal, Quaternion.identity);
            pop.SetTeam(domain);
            pop.Initialize(host);
            host.RegisterSpawnedObject(pop.gameObject);
            if (cfg) pop.AssignLineage(host, cfg);
            FaunaNetworkSync.ServerSpawn(pop);
            return pop;
        }

        // CellLifeSpawnerBase.SpawnFaunaBanded's gate (523) and seam (363-365).
        public static Fauna SpawnFauna(Cell host, FaunaConfigurationSO cfg, Vector3 position, Domains domain, Element element)
        {
            if (!host || !cfg || !cfg.FaunaPrefab) return null;
            if (FaunaNetworkSync.ComputeClientSkipsSeeding(cfg.NetworkSynced, FaunaNetworkSync.IsSimAuthority,
                    host.IsSatellite, FaunaPopulationSync.Streams(host))) return null;
            var pop = UnityEngine.Object.Instantiate(cfg.FaunaPrefab, position, Quaternion.identity);
            pop.SetTeam(domain);
            pop.Initialize(host);
            host.RegisterSpawnedObject(pop.gameObject);
            pop.RolledElement = element;
            pop.AssignLineage(host, cfg);
            FaunaNetworkSync.ServerSpawn(pop);
            return pop;
        }
    }

    // ── Cell: the half Cell.ConfigReplication.cs (real) is partial with ─────────────────────────────────────────
    /// <summary>
    /// The boot and the swap of Cell.cs, as a model: AssignConfig (2262-2315), Initialize / InitilizePostFirstCellItem
    /// (2141-2245), RequestCellSwap / BeginLocalSwap / SwapCellConfigRoutine (3218-3353), in the same order, with the
    /// world reduced to the registered lifeforms and a few frames of suction and lay.
    /// </summary>
    public partial class Cell : MonoBehaviour
    {
        public int ID;
        // What CellNetworkSync mirrors and pins (phase, dominant domain, starting controller).
        public int LiveBlockCount;
        public CellPhase Phase;
        public Domains DominantDomain = Domains.Jade, StartingController = Domains.Jade;
        public Domains? ReplicatedDominant, ReplicatedStarting;
        public void SetReplicatedDominantDomain(Domains? d) => ReplicatedDominant = d;
        public void SetReplicatedStartingController(Domains? d) => ReplicatedStarting = d;
        public void ApplyAuthoritativePhaseAndDomain(CellPhase phase, Domains d) { Phase = phase; DominantDomain = d; }
        public List<CellConfigDataSO> CellConfigs = new();
        // Cell.ConfigList.cs: the config id on the wire is the index in the cell's list (here, a plain list).
        public int ConfigIndexOf(CellConfigDataSO config) => config && CellConfigs != null ? CellConfigs.IndexOf(config) : -1;
        public CellConfigDataSO ConfigAt(int index) => CellConfigs != null && index >= 0 && index < CellConfigs.Count ? CellConfigs[index] : null;
        public bool IsSatellite { get; set; }
        public int SuctionFrames = 6, LayFrames = 4;
        public int BootIndex = -1;                           // CellTypeChoiceOptions.EnvironmentFree's BootIndex(); -1 = Random
        public Action<Cell> SeedWorld;                       // StartSpawnerForMode: the scenario seeds the new world here
        public int Boots, SwapsStarted, SwapsCompleted, SpawnerStarts;

        CellConfigDataSO cellConfigData;                     // runtime.Config
        bool postInitilized, postInitDeferred, _swapping, _firstItemSeen;
        readonly List<GameObject> spawnedLifeForms = new();
        readonly List<Fauna> liveFauna = new();

        public CellConfigDataSO Config => cellConfigData;
        public bool IsSwappingConfig => _swapping;           // Cell.cs:2788
        public bool IsPostInitialized => postInitilized;
        /// <summary>The self-test's planted defect "no-adoption": the stream is shown no standing population when it spawns.</summary>
        public bool HideStandingForSelfTest;
        static readonly List<GameObject> NoObjects = new();
        static readonly List<Fauna> NoFauna = new();
        public IReadOnlyList<GameObject> SpawnedLifeForms => HideStandingForSelfTest ? NoObjects : spawnedLifeForms;
        public IReadOnlyList<Fauna> LiveFauna => HideStandingForSelfTest ? NoFauna : liveFauna;
        public int FaunaCap = 1000, FloraCap = 1000;
        public bool IsFaunaAtCap(FaunaConfigurationSO cfg) { int n = 0; foreach (var f in liveFauna) if (f && f.SourceConfig == cfg) n++; return n >= FaunaCap; }
        public bool IsFloraAtCap(FloraConfigurationSO cfg) { int n = 0; foreach (var go in spawnedLifeForms) if (go && go.TryGetComponent(out Flora fl) && fl.SourceConfig == cfg) n++; return n >= FloraCap; }
        public Domains ControllingDomain = Domains.Jade;
        public void RegisterSpawnedObject(GameObject obj) { if (obj) spawnedLifeForms.Add(obj); }
        public void UnregisterSpawnedObject(GameObject obj) => spawnedLifeForms.Remove(obj);
        public void RegisterLiveFauna(Fauna f) { if (f && f.SourceConfig) liveFauna.Add(f); }
        public void UnregisterLiveFauna(Fauna f) => liveFauna.Remove(f);

        /// <summary>Cell.Start: the first Initialize pass.</summary>
        public void Boot() { Boots++; Initialize(); }

        /// <summary>The first crystal lands (runtime.OnCellItemsUpdated): life may start.</summary>
        public void FirstCellItem() { _firstItemSeen = true; if (!postInitilized) InitilizePostFirstCellItem(); }

        void Initialize()
        {
            if (postInitilized) return;
            AssignConfig();
            if (!cellConfigData) { postInitDeferred = _firstItemSeen || postInitDeferred; return; }
            if (postInitDeferred) InitilizePostFirstCellItem();
        }

        void InitilizePostFirstCellItem()
        {
            if (!cellConfigData)
            {
                Initialize();
                if (!cellConfigData) { postInitDeferred = true; return; }
                if (postInitilized) return;
            }
            postInitilized = true;
            postInitDeferred = false;
            StartSpawnerForMode();
            RaisePopulationReady();
        }

        void AssignConfig()
        {
            if (cellConfigData) return;
            if (CellConfigs == null || CellConfigs.Count == 0) return;
            if (HoldBootForHostConfig()) return;
            int hostIndex = TakeHostConfigIndex();
            int index = hostIndex >= 0 ? hostIndex : BootIndex >= 0 ? BootIndex : UnityEngine.Random.Range(0, CellConfigs.Count);
            cellConfigData = CellConfigs[index];
            RaiseConfigChosen(cellConfigData, isSwap: false, clearLooseTrailMass: false);
        }

        void StartSpawnerForMode() { SpawnerStarts++; SeedWorld?.Invoke(this); }

        public bool RequestCellSwap(CellConfigDataSO config, bool clearLooseTrailMass = true)
        {
            if (!config) return false;
            switch (CurrentSwapRoute)
            {
                case SwapRoute.AskHost:
                    return TryGetComponent(out CellNetworkSync sync) && sync.AskHostToSwap(config, clearLooseTrailMass);
                case SwapRoute.Refuse:
                    return false;
            }
            return BeginLocalSwap(config, clearLooseTrailMass);
        }

        bool BeginLocalSwap(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            if (!config) return false;
            if (_swapping) return false;
            _configFromHost = false;
            RaiseConfigChosen(config, isSwap: true, clearLooseTrailMass);
            StartCoroutine(SwapCellConfigRoutine(config, clearLooseTrailMass));
            return true;
        }

        IEnumerator SwapCellConfigRoutine(CellConfigDataSO config, bool clearLooseTrailMass)
        {
            _swapping = true;
            SwapsStarted++;
            // RetireWorldIntoSuctionRoot: every registered lifeform moves under the retiring root, and the book is emptied.
            var retiring = new List<GameObject>(spawnedLifeForms);
            spawnedLifeForms.Clear();
            for (int i = 0; i < SuctionFrames; i++) yield return null;          // SuctionRetiringWorld
            foreach (var go in retiring) if (go) Destroy(go);                   // ReleaseRetiredWorld
            liveFauna.RemoveAll(f => !f);
            cellConfigData = config;                                            // runtime.Config = config
            for (int i = 0; i < LayFrames; i++) yield return null;              // the lay drains before life returns
            StartSpawnerForMode();
            _swapping = false;
            SwapsCompleted++;
            RaisePopulationReady();
        }

        public void StepFrame() => StepCoroutines();
    }
}
