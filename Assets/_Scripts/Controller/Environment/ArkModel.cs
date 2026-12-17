using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark's MODEL (<see cref="ArkModelDefinitionSO"/>): the mothership drawn as a model instead of a spindle of
    /// plates, with its hull prisms seated in the model's own sockets and its jets and wings flying the turn.
    ///
    ///   • <b>The hull</b> is still the Ark's: ordinary conserved prism mass in the Ark's domain, laid through the
    ///     canonical path by <see cref="Ark.LayHullAsync"/>. The model only says WHERE each prism goes and WHAT it is:
    ///     one lay per socket of the rig table (<see cref="ArkRigTable"/>), its kind the socket's shield tier
    ///     (super-shielded stellations, shielded octahedra, plain gills, danger blades), its size the one the socket
    ///     was cut for. Sockets on the hull ride the Ark's root; a jaw's blades ride the jaw, the way a creature's body
    ///     prisms ride its bones (the mover contract: they are told when the jaw moves them).
    ///   • <b>The domain</b> the hull is laid in also paints the model: the Domain slot's placeholder material is
    ///     replaced with the domain's ship material, the identity swap every vessel makes.
    ///   • <b>The puppetry</b> plays the model's own takes, blended by how the Ark is actually turning: its yaw rate
    ///     plays the yaw take (the gimbal rings swing) and, banked, the roll take (the jaws as canards, the outer
    ///     plates as spoilers); its pitch rate the pitch take; its acceleration the speed takes. A take is a rotation
    ///     about the bone's own pivot in model space, conjugated into the bone's frame each frame, so a jet pitches
    ///     about its ring's yawed axis like a real gimbal. Nothing is played past full: a bone two inputs move (a jet
    ///     pitches AND banks about its own x axis) shares one take's worth between them (<see cref="ArkRigTable.Budget"/>),
    ///     the envelope the model's clearance gate proved over every blend the Ark can fly.
    ///   • <b>The actions</b> are the model's other takes, played on events: the hangar's clam-jaw doors open while a
    ///     squadmate is in the hold's grab reach (the hold is open to you: a world fact shown in the world), and the
    ///     lance slides out of its cradles when the hold hands a payload over (<see cref="ArkHold.ParcelGranted"/>).
    ///   • <b>The reactor</b> (<see cref="Ark.UseReactor"/>): the omni crystal in the well is always one size; its collar
    ///     turns, faster while the hull regrows, and the regrowth spreads out from it (<see cref="ReactorPivot"/>).
    /// </summary>
    public sealed class ArkModel : MonoBehaviour
    {
        /// <summary>One batch of hull lays and the transform they ride.</summary>
        public readonly struct LayBatch
        {
            public readonly Transform Parent;
            public readonly List<PrismLay> Lays;
            public readonly bool RidesBone;

            public LayBatch(Transform parent, List<PrismLay> lays, bool ridesBone)
            {
                Parent = parent;
                Lays = lays;
                RidesBone = ridesBone;
            }
        }

        struct Puppet
        {
            public Transform Bone;
            public Quaternion RestLocal, RestInArk;
            public Vector3 RestLocalPosition;
            public Quaternion PitchUp, PitchDown, YawRight, YawLeft, RollRight, RollLeft, SpeedUp, SpeedDown;
            public Vector4 Moves;                          // 1 per input (pitch, yaw, roll, speed) that has a take on this bone
            public Quaternion Release, HangarOpen;         // the action takes (identity = the action leaves the bone)
            public Vector3 ReleaseOffset;                  // the release take's slide, in the bone's parent's space
        }

        const float FrameMismatchTolerance = 0.5f;        // model units: a bone further than this from its table pivot
        const float RiderNotifyInput = 0.005f;            // a jaw move below this much input (~0.035 deg) is not worth a re-file
        const float HangarScanSeconds = 0.25f;            // how often the hangar looks for a squadmate in reach
        const string ReactorBone = "omni";                // the omni crystal in the reactor well
        const string ReactorCollarBone = "omni.ring";     // its collar

        ArkModelDefinitionSO _def;
        Ark _ark;
        ArkRigTable _table;
        Transform _root;
        float _scale = 1f;
        readonly Dictionary<string, Transform> _bones = new();
        readonly List<Puppet> _puppets = new();
        readonly List<Prism> _riders = new();
        readonly List<SpinPart> _spins = new();
        ArkEngineTrails _trails;

        /// <summary>A part that turns on its own (<see cref="ArkRigTable.Spin"/>): the round Ark's decks, pods and gates.</summary>
        sealed class SpinPart
        {
            public string Name;
            public Transform Bone;
            public Quaternion RestLocal, RestInArk;
            public Vector3 Axis;
            public float DegreesPerSecond, Angle;
            public Quaternion Delta = Quaternion.identity;
        }

        Quaternion _lastRotation;
        float _lastSpeed;
        bool _hasLast;
        Vector4 _input;                                    // smoothed: pitch, yaw, roll, speed in [-1, 1]
        Vector4 _riderInputAtNotify;

        // Actions: 0 = rest, 1 = the take in full.
        float _release, _hangar;
        float _releaseUntil = float.NegativeInfinity;
        bool _hangarWanted;
        float _nextHangarScanAt;
        ArkHold _hold;

        // Reactor: the omni crystal (always one size) sits in its collar, and the collar turns.
        Transform _reactor, _collar;
        Vector3 _reactorAxis = Vector3.up;               // model space: the well's axis (ArkReverse), the nose (the round Ark)
        MeshRenderer _crystal;                           // the game's own omni crystal, when the model draws none
        Quaternion _collarRestLocal, _collarRestInArk;
        float _collarAngle;
        bool _regrowing, _reactorDriven;              // an Ark without a reactor leaves the collar as built

        /// <summary>The sockets the hull wears - its full-health count.</summary>
        public int SocketCount => _table?.sockets.Length ?? 0;

        /// <summary>The drawn hull's length, nose to jets, in the Ark's local units (the model's own length times its
        /// definition's scale): what the voyage frames, spaces and sheds crystals around.</summary>
        public float Length => (_table?.noseToJets ?? 0f) * _scale;

        /// <summary>The live input blend (pitch, yaw, roll, speed), for the HUD or a test.</summary>
        public Vector4 Input => _input;

        /// <summary>Where the omni crystal sits in the reactor well (the regrowth spreads out from here); the Ark's root
        /// when the model has no reactor bone.</summary>
        public Transform ReactorPivot => _reactor ? _reactor : (_ark ? _ark.transform : transform);

        /// <summary>The game's omni crystal this model draws in its reactor well (<see cref="AttachCrystal"/>), or null when
        /// the model draws its own or none. A Heist lifts it out as the rival Ark's heart (VoyageRun.Heist).</summary>
        public Transform ReactorCrystal => _crystal ? _crystal.transform : null;

        /// <summary>The action takes now, 0..1: the lance out, the hangar open.</summary>
        public float ReleaseAmount => _release;
        public float HangarAmount => _hangar;

        /// <summary>While true the hangar's doors stand open whoever is in reach: the squad is launching from it
        /// (<c>ArkSortie</c>, the voyage's opening).</summary>
        public bool HoldHangarOpen { get; set; }

        /// <summary>One of the model's bones by name (the hangar's pads <c>hangar.slot.0..2</c>, its doors
        /// <c>hangar.door.T/B</c>, ...); false when the model has none of that name.</summary>
        public bool TryGetBone(string boneName, out Transform bone) =>
            _bones.TryGetValue(boneName ?? string.Empty, out bone) && bone;

        /// <summary>
        /// Instantiate <paramref name="def"/>'s model under <paramref name="ark"/> and bind its rig table. Null (with a
        /// warning naming what is missing) when the definition cannot draw an Ark - the caller keeps the spindle hull.
        /// </summary>
        public static ArkModel Attach(Ark ark, ArkModelDefinitionSO def)
        {
            if (!ark || !def) return null;
            if (!def.Model || !def.RigTable)
            {
                CSDebug.LogWarning($"[Ark] The Ark model '{def.name}' has no {(def.Model ? "rig table" : "model")} - " +
                                   "the Ark keeps its spindle hull.", def);
                return null;
            }
            var table = ArkRigTable.Parse(def.RigTable.text, out string error);
            if (table == null)
            {
                CSDebug.LogWarning($"[Ark] The Ark model '{def.name}': {error} - the Ark keeps its spindle hull.", def);
                return null;
            }

            var host = ark.gameObject.AddComponent<ArkModel>();
            host.Bind(ark, def, table);
            return host;
        }

        void Bind(Ark ark, ArkModelDefinitionSO def, ArkRigTable table)
        {
            _ark = ark;
            _def = def;
            _table = table;
            _scale = def.Scale;

            // The model keeps its own imported root pose (the FBX's frame conversion lives there) and sits at the Ark's
            // origin, so the table's model space IS the Ark's local space, scaled.
            var go = Instantiate(def.Model, ark.transform, false);
            go.name = "ArkModel";
            _root = go.transform;
            _root.localPosition = Vector3.zero;
            _root.localScale *= _scale;

            IndexBones(_root);
            MakeDoubleSided();
            BindPuppets();
            BindReactor();
            BindSpins();
            AttachCrystal();
            _trails = ArkEngineTrails.Attach(ark, def, table, _bones, _scale);
            AttachSolid();

            _hold = ark.Hold;
            if (_hold) _hold.ParcelGranted += OnParcelGranted;
        }

        void OnDestroy()
        {
            foreach (var copy in _doubleSided.Values) if (copy) Destroy(copy);
            _doubleSided.Clear();
            if (_hold) _hold.ParcelGranted -= OnParcelGranted;
        }

        void OnParcelGranted(PayloadCarrier carrier) => _releaseUntil = Time.time + _def.ReleaseSeconds;

        void BindReactor()
        {
            _reactorAxis = _table.ReactorAxis;
            _bones.TryGetValue(ReactorBone, out _reactor);
            if (_bones.TryGetValue(ReactorCollarBone, out _collar))
            {
                _collarRestLocal = _collar.localRotation;
                _collarRestInArk = Quaternion.Inverse(_ark.transform.rotation) * _collar.rotation;
            }
        }

        /// <summary>The reactor's state, from the Ark: whether the hull is regrowing.</summary>
        public void SetReactor(bool regrowing)
        {
            _regrowing = regrowing;
            _reactorDriven = true;
        }

        void BindSpins()
        {
            var arkRotationInverse = Quaternion.Inverse(_ark.transform.rotation);
            foreach (var spin in _table.spins)
            {
                if (spin == null || string.IsNullOrEmpty(spin.bone)) continue;
                if (!_bones.TryGetValue(spin.bone, out var bone))
                {
                    CSDebug.LogWarning($"[Ark] The Ark model has no bone '{spin.bone}' that its rig table turns - " +
                                       "rebuild the model and its table together.", _def);
                    continue;
                }
                var axis = spin.Axis;
                if (axis.sqrMagnitude < 1e-8f) continue;
                _spins.Add(new SpinPart
                {
                    Name = spin.bone, Bone = bone, RestLocal = bone.localRotation, RestInArk = arkRotationInverse * bone.rotation,
                    Axis = axis.normalized, DegreesPerSecond = spin.degreesPerSecond,
                });
            }
        }

        /// <summary>How far a turning part (<see cref="ArkRigTable.Spin"/>) has turned from its rest, as a rotation in the
        /// model's frame about its pivot; false when the model has no such turning part.</summary>
        public bool TryGetSpinDelta(string boneName, out Quaternion delta)
        {
            for (int i = 0; i < _spins.Count; i++)
            {
                if (_spins[i].Name != boneName) continue;
                delta = _spins[i].Delta;
                return true;
            }
            delta = Quaternion.identity;
            return false;
        }

        void PoseSpins(float dt)
        {
            for (int i = 0; i < _spins.Count; i++)
            {
                var s = _spins[i];
                if (!s.Bone) continue;
                s.Angle = Mathf.Repeat(s.Angle + s.DegreesPerSecond * dt, 360f);
                s.Delta = Quaternion.AngleAxis(s.Angle, s.Axis);
                s.Bone.localRotation = ArkRigTable.PoseLocal(s.RestLocal, s.RestInArk, s.Delta);
            }
        }

        /// <summary>
        /// The game's own omni crystal on the reactor bone, when the model draws none (its rig table names the crystal's
        /// radius): the same mesh and material as every omni crystal in the HyperSea, sized to the model's well, tinted
        /// in <see cref="ApplyDomain"/> with the colour set's neutral lime.
        /// </summary>
        void AttachCrystal()
        {
            if (_table.reactorRadius <= 0f || !_reactor || !_def.ReactorCrystalMesh || !_def.ReactorCrystalMaterial) return;
            var mesh = _def.ReactorCrystalMesh;
            var ext = mesh.bounds.extents;
            float meshRadius = Mathf.Max(1e-4f, Mathf.Max(ext.x, Mathf.Max(ext.y, ext.z)));
            float worldRadius = _table.reactorRadius * _scale * Mathf.Max(1e-4f, _ark.transform.lossyScale.x);
            float s = worldRadius / meshRadius / Mathf.Max(1e-4f, _reactor.lossyScale.x);
            var go = new GameObject("OmniCrystal");
            go.transform.SetParent(_reactor, false);
            go.transform.localScale = Vector3.one * s;
            go.transform.localPosition = -mesh.bounds.center * s;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            _crystal = go.AddComponent<MeshRenderer>();
            _crystal.sharedMaterial = _def.ReactorCrystalMaterial;
            _crystal.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        static readonly int BrightCrystalColorId = Shader.PropertyToID("_BrightCrystalColor");
        static readonly int DullCrystalColorId = Shader.PropertyToID("_DullCrystalColor");
        static MaterialPropertyBlock s_crystalBlock;

        /// <summary>The crystal and the engines' streams take their colours from the worn colour set: the crystal the
        /// call-to-action pair (a free omni crystal is neutral, never a team colour), the streams the domain's trail pair.</summary>
        void ApplyColourSet(Domains domain, ThemeManagerDataContainerSO theme)
        {
            var colours = theme ? theme.ColorSet : null;
            if (colours == null) return;
            if (_crystal && colours.EnvironmentColors != null)
            {
                s_crystalBlock ??= new MaterialPropertyBlock();
                _crystal.GetPropertyBlock(s_crystalBlock);
                s_crystalBlock.SetColor(BrightCrystalColorId, colours.EnvironmentColors.BrightCTA);
                s_crystalBlock.SetColor(DullCrystalColorId, colours.EnvironmentColors.DarkCTA);
                _crystal.SetPropertyBlock(s_crystalBlock);
            }
            if (colours.TryGetColorSetByDomain(domain, out var set) && set != null)
            {
                if (_trails) _trails.ApplyColours(set.TrailCoreColor, set.TrailHighlightColor);
                PaintHullTrim(colours, set);
            }
        }

        static readonly int TrimFaceId = Shader.PropertyToID("_TrimFace");
        static readonly int TrimRimId = Shader.PropertyToID("_TrimRim");
        static MaterialPropertyBlock s_trimBlock;

        /// <summary>The round Ark's hull shader (<c>CosmicShore/Ark Round Hull</c>) draws its trim in the domain's plain
        /// prism colours, the way the concept artifact does: face = the outside block, rim = the inside block
        /// (<see cref="SO_ColorSet.GetPrismKindColors"/>). Set as vectors, so the palette's linear values reach the shader
        /// unconverted; the body stays black in every domain.</summary>
        void PaintHullTrim(SO_ColorSet colours, DomainColorSet set)
        {
            if (_root) PaintHullTrim(_root, colours, set, _crystal);
        }

        /// <summary>The same trim on any copy of the model under <paramref name="root"/> (the Profile's colour-set
        /// preview draws a display Ark with no <see cref="Ark"/> behind it). <paramref name="skip"/> keeps its colours.</summary>
        public static void PaintHullTrim(Transform root, SO_ColorSet colours, DomainColorSet set, Renderer skip = null)
        {
            if (!root || !colours || set == null) return;
            colours.GetPrismKindColors(set, PrismKind.Plain, out var bright, out var dark);
            s_trimBlock ??= new MaterialPropertyBlock();
            foreach (var renderer in root.GetComponentsInChildren<Renderer>(true))
            {
                if (renderer is TrailRenderer || renderer == skip || !WearsTrim(renderer)) continue;
                renderer.GetPropertyBlock(s_trimBlock);
                s_trimBlock.SetVector(TrimFaceId, (Vector4)dark);
                s_trimBlock.SetVector(TrimRimId, (Vector4)bright);
                renderer.SetPropertyBlock(s_trimBlock);
            }
        }

        static bool WearsTrim(Renderer renderer)
        {
            foreach (var m in renderer.sharedMaterials)
                if (m && m.HasProperty(TrimFaceId)) return true;
            return false;
        }

        void IndexBones(Transform t)
        {
            if (!_bones.ContainsKey(t.name)) _bones[t.name] = t;
            for (int i = 0; i < t.childCount; i++) IndexBones(t.GetChild(i));
        }

        void BindPuppets()
        {
            var arkRotationInverse = Quaternion.Inverse(_ark.transform.rotation);
            string mismatch = null;
            foreach (var entry in _table.bones)
            {
                if (entry == null || string.IsNullOrEmpty(entry.bone)) continue;
                if (!_bones.TryGetValue(entry.bone, out var bone))
                {
                    CSDebug.LogWarning($"[Ark] The Ark model has no bone '{entry.bone}' that its rig table puppets - " +
                                       "rebuild the model and its table together.", _def);
                    continue;
                }
                var puppet = new Puppet
                {
                    Bone = bone,
                    RestLocal = bone.localRotation,
                    RestInArk = arkRotationInverse * bone.rotation,
                    RestLocalPosition = bone.localPosition,
                    PitchUp = ArkRigTable.Q(entry.pitchUp), PitchDown = ArkRigTable.Q(entry.pitchDown),
                    YawRight = ArkRigTable.Q(entry.yawRight), YawLeft = ArkRigTable.Q(entry.yawLeft),
                    RollRight = ArkRigTable.Q(entry.rollRight), RollLeft = ArkRigTable.Q(entry.rollLeft),
                    SpeedUp = ArkRigTable.Q(entry.speedUp), SpeedDown = ArkRigTable.Q(entry.speedDown),
                    Release = ArkRigTable.Q(entry.release), HangarOpen = ArkRigTable.Q(entry.hangarOpen),
                };
                // The release take's slide is a model-space vector (the Ark's space, scaled); the bone moves in its
                // parent's space, so it is carried there once, at rest.
                var slide = entry.ReleaseMove * _scale;
                if (slide.sqrMagnitude > 1e-8f)
                {
                    var world = _ark.transform.TransformVector(slide);
                    puppet.ReleaseOffset = bone.parent ? bone.parent.InverseTransformVector(world) : world;
                }
                puppet.Moves = new Vector4(Moves(puppet.PitchUp, puppet.PitchDown), Moves(puppet.YawRight, puppet.YawLeft),
                                           Moves(puppet.RollRight, puppet.RollLeft), Moves(puppet.SpeedUp, puppet.SpeedDown));
                _puppets.Add(puppet);
                // The table's pivots are where the build put the bones: a model imported in another frame (scale,
                // axis conversion) shows up here, once, instead of as jets swinging about the wrong points.
                var inArk = _ark.transform.InverseTransformPoint(bone.position);
                if (mismatch == null && (inArk - entry.Head * _scale).magnitude > FrameMismatchTolerance * _scale)
                    mismatch = $"'{entry.bone}' at {inArk} where the table puts it at {entry.Head * _scale}";
            }
            if (mismatch != null)
                CSDebug.LogWarning($"[Ark] The Ark model's frame does not match its rig table ({mismatch}): check the FBX's " +
                                   "import (globalScale 1, useFileUnits, no axis bake) against ArkReverse.fbx.meta.", _def);
        }

        static float Moves(Quaternion positive, Quaternion negative) =>
            Quaternion.Angle(Quaternion.identity, positive) > 0.01f || Quaternion.Angle(Quaternion.identity, negative) > 0.01f ? 1f : 0f;

        // ── Hull ─────────────────────────────────────────────────────────────

        /// <summary>
        /// The hull's lays, one per socket, in <paramref name="domain"/>, grouped by the transform each rides: the Ark's
        /// root for the hull's sockets, the jaw for a jaw's blades. Read at REST (before the first frame of
        /// puppetry), which is the pose the sockets were cut in.
        /// </summary>
        public List<LayBatch> BuildLays(Domains domain)
        {
            var batches = new List<LayBatch>();
            var byParent = new Dictionary<Transform, List<PrismLay>>();
            var arkT = _ark.transform;
            // the sockets were cut at rest: a turning part is read at its rest pose (and left where it was turning)
            var turned = new Quaternion[_spins.Count];
            for (int i = 0; i < _spins.Count; i++)
            {
                if (!_spins[i].Bone) continue;
                turned[i] = _spins[i].Bone.localRotation;
                _spins[i].Bone.localRotation = _spins[i].RestLocal;
            }
            foreach (var socket in _table.sockets)
            {
                if (socket == null) continue;
                var parent = arkT;
                if (!socket.RidesHull && !_bones.TryGetValue(socket.bone, out parent))
                {
                    CSDebug.LogWarning($"[Ark] Socket '{socket.name}' rides bone '{socket.bone}', which the model lacks - " +
                                       "it rides the hull instead.", _def);
                    parent = arkT;
                }
                var worldPos = arkT.TransformPoint(socket.Position * _scale);
                var worldRot = arkT.rotation * socket.Rotation;
                float parentScale = Mathf.Max(1e-4f, parent.lossyScale.x);
                var lay = new PrismLay(new SpawnPoint(parent.InverseTransformPoint(worldPos),
                                                      Quaternion.Inverse(parent.rotation) * worldRot,
                                                      socket.Size * (_scale * arkT.lossyScale.x / parentScale)),
                                       domain, socket.Kind);
                if (!byParent.TryGetValue(parent, out var lays))
                {
                    lays = new List<PrismLay>();
                    byParent[parent] = lays;
                    batches.Add(new LayBatch(parent, lays, parent != arkT));
                }
                lays.Add(lay);
            }
            for (int i = 0; i < _spins.Count; i++)
                if (_spins[i].Bone) _spins[i].Bone.localRotation = turned[i];
            return batches;
        }

        /// <summary>
        /// The hull as <paramref name="def"/>'s model wears it, one lay per socket in the model's own space (scaled), in
        /// <paramref name="domain"/>: the Ark's shape without an Ark, for a miniature (the Wander toy's emblem). Null
        /// when the definition has no readable rig table.
        /// </summary>
        public static List<PrismLay> SocketLays(ArkModelDefinitionSO def, Domains domain)
        {
            if (!def || !def.RigTable) return null;
            var table = ArkRigTable.Parse(def.RigTable.text, out _);
            if (table == null) return null;
            var lays = new List<PrismLay>(table.sockets.Length);
            foreach (var socket in table.sockets)
            {
                if (socket == null) continue;
                lays.Add(new PrismLay(new SpawnPoint(socket.Position * def.Scale, socket.Rotation, socket.Size * def.Scale),
                                      domain, socket.Kind));
            }
            return lays;
        }

        /// <summary>Prisms laid on a bone: the puppetry tells them when it moves them.</summary>
        public void AddRiders(List<Prism> prisms)
        {
            if (prisms != null) _riders.AddRange(prisms);
        }

        /// <summary>One prism regrown on a bone (<see cref="Ark"/>'s reactor).</summary>
        public void AddRider(Prism prism)
        {
            if (prism) _riders.Add(prism);
        }

        /// <summary>
        /// Paint the model's Domain slot in <paramref name="domain"/>: every renderer slot that wears one of the
        /// definition's placeholder materials takes the domain's ship material (the identity swap vessels make). With
        /// no theme (or no set for the domain) the placeholder stays.
        /// </summary>
        public void ApplyDomain(Domains domain, ThemeManagerDataContainerSO theme)
        {
            ApplyColourSet(domain, theme);
            if (!_root || _def.DomainReplacesMaterials.Count == 0) return;
            Material ship = theme?.TeamMaterialSets != null && theme.TeamMaterialSets.TryGetValue(domain, out var set) && set
                ? set.ShipMaterial
                : null;
            if (!ship) return;
            foreach (var renderer in _root.GetComponentsInChildren<Renderer>(true))
            {
                if (renderer is TrailRenderer || renderer == _crystal) continue;
                var materials = renderer.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < materials.Length; i++)
                {
                    if (!materials[i]) continue;
                    for (int j = 0; j < _def.DomainReplacesMaterials.Count; j++)
                    {
                        var placeholder = _def.DomainReplacesMaterials[j];
                        // The placeholder may already wear its double-sided copy (MakeDoubleSided runs at attach).
                        bool isPlaceholder = materials[i] == placeholder
                            || placeholder && _doubleSided.TryGetValue(placeholder, out var c) && c == materials[i];
                        if (!isPlaceholder) continue;
                        materials[i] = ship;
                        _shipMaterial = ship;
                        changed = true;
                        break;
                    }
                }
                if (changed) renderer.sharedMaterials = materials;
            }
            MakeDoubleSided();
        }

        /// <summary>The hull made solid to vessels, and the bulkhead that closes the stern gape (<see cref="ArkHullSolid"/>),
        /// in the model's own (dressed) Body and Window materials.</summary>
        void AttachSolid()
        {
            Material body = null, window = null;
            foreach (var kv in _doubleSided)
            {
                var slot = SlotOf(kv.Key);
                if (slot == SlotBody && !body) body = kv.Value;
                if (slot == SlotWindow && !window) window = kv.Value;
            }
            Solid = ArkHullSolid.Attach(_ark, _root, _scale, body, window, _def.HullShape, this);
        }

        /// <summary>The hull's solid body (vessels slide along it; the tunnel is the one way through).</summary>
        public ArkHullSolid Solid { get; private set; }

        // The model's material slots (ArkReverse.fbx: 0 Domain, 1 Body, 2 Window, 3 Engine).
        const int SlotDomain = 0, SlotBody = 1, SlotWindow = 2, SlotEngine = 3;

        /// <summary>Which slot a (source) material is: the import's submesh order is not the build's slot order, so
        /// a material is known by what it is - the Domain placeholder or the domain's ship material, the Engine and
        /// Window (Screen) vessel materials, else the Body.</summary>
        int SlotOf(Material source)
        {
            if (!source) return SlotBody;
            if (source == _shipMaterial) return SlotDomain;
            for (int j = 0; j < _def.DomainReplacesMaterials.Count; j++)
                if (_def.DomainReplacesMaterials[j] == source) return SlotDomain;
            string n = source.name;
            if (n.Contains("Engine")) return SlotEngine;
            if (n.Contains("Screen") || n.Contains("Window")) return SlotWindow;
            return SlotBody;
        }

        Material _shipMaterial;
        static readonly int ColorMultiplierId = Shader.PropertyToID("_ColorMultiplier");

        // ── Render both faces ────────────────────────────────────────────────
        // The owner, 2026-10-31: "the Ark has inverted materials: the inside of the hull renders but not the outside".
        // The model's parts are built as closed and open shells whose winding is not consistent across parts (the
        // mantle cavity is meant to be seen from inside), and the domain's ship material (and the Body material) cull
        // back faces, so a part wound inward vanishes from outside. The Ark draws every material double-sided on its own
        // per-Ark copies; the shared vessel materials are untouched.

        readonly Dictionary<Material, Material> _doubleSided = new();

        void MakeDoubleSided()
        {
            if (!_root) return;
            foreach (var renderer in _root.GetComponentsInChildren<Renderer>(true))
            {
                // the crystal and the streams keep their own materials (a crystal's, an additive trail's)
                if (renderer is TrailRenderer || renderer == _crystal) continue;
                var materials = renderer.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < materials.Length; i++)
                {
                    var m = materials[i];
                    if (!m || _doubleSided.ContainsValue(m)) continue;
                    if (!_doubleSided.TryGetValue(m, out var copy))
                    {
                        copy = new Material(m) { name = m.name + " (Ark, both faces)", doubleSidedGI = true };
                        if (copy.HasProperty("_Cull")) copy.SetFloat("_Cull", 0f);          // ShaderGraph / URP: Off
                        if (copy.HasProperty("_CullMode")) copy.SetFloat("_CullMode", 0f);
                        if (copy.HasProperty("_RenderFace")) copy.SetFloat("_RenderFace", 0f); // URP Lit: Both
                        MakeOpaque(copy);
                        if (copy.HasProperty(ColorMultiplierId))
                            copy.SetFloat(ColorMultiplierId, copy.GetFloat(ColorMultiplierId) * SlotBrightness(SlotOf(m)));
                        _doubleSided[m] = copy;
                    }
                    materials[i] = copy;
                    changed = true;
                }
                if (changed) renderer.sharedMaterials = materials;
            }
        }

        /// <summary>
        /// The vessel materials the model wears are TRANSPARENT (Body and every domain's ship material: _Surface 1, no
        /// depth write), which suits a small vessel and not a 196-unit ship: with no depth, the cavity's glow, the brood
        /// and the far side's neon drew through the hull, so the Ark read as a lit lantern you could see across (the
        /// owner, 2026-11-01: "the ark is far too bright ... not visibility ... through the whole ark"). The Ark's copies
        /// are opaque and write depth; their colours are the same.
        /// </summary>
        static void MakeOpaque(Material m)
        {
            if (!m.HasProperty("_Surface")) return;
            m.SetFloat("_Surface", 0f);
            if (m.HasProperty("_ZWrite")) m.SetFloat("_ZWrite", 1f);
            if (m.HasProperty("_SrcBlend")) m.SetFloat("_SrcBlend", 1f);
            if (m.HasProperty("_DstBlend")) m.SetFloat("_DstBlend", 0f);
            if (m.HasProperty("_SrcBlendAlpha")) m.SetFloat("_SrcBlendAlpha", 1f);
            if (m.HasProperty("_DstBlendAlpha")) m.SetFloat("_DstBlendAlpha", 0f);
            m.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.SetOverrideTag("RenderType", "Opaque");
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Geometry;
        }

        /// <summary>How bright a slot's copy is drawn (<see cref="ArkModelDefinitionSO"/>'s look): the glow slots are
        /// toned down so the Ark reads as a hull, not a lamp, while its domain still reads.</summary>
        float SlotBrightness(int slot) => slot switch
        {
            SlotDomain => _def.DomainBrightness,
            SlotBody => _def.BodyBrightness,
            SlotWindow => _def.WindowBrightness,
            SlotEngine => _def.EngineBrightness,
            _ => 1f,
        };

        // ── Puppetry ─────────────────────────────────────────────────────────

        void LateUpdate()
        {
            if (!_ark) return;
            float dt = Time.deltaTime;
            if (dt <= 1e-5f) return;
            PoseSpins(dt);
            if (_puppets.Count == 0)
            {
                PoseReactor(dt);
                return;
            }

            var rotation = _ark.transform.rotation;
            float speed = _ark.Speed;
            var target = Vector4.zero;
            if (_hasLast && !_ark.IsHullLost)
            {
                // The turn this frame, about the Ark's own axes: y is yaw (+ to the right), x is pitch (+ tips the
                // nose DOWN in Unity, so a rising nose is -x).
                (Quaternion.Inverse(_lastRotation) * rotation).ToAngleAxis(out float degrees, out Vector3 axis);
                if (degrees > 180f) degrees -= 360f;
                var rate = float.IsNaN(axis.x) || float.IsInfinity(axis.x) ? Vector3.zero : axis * (degrees / dt);
                float yaw = Mathf.Clamp(rate.y / _def.YawRateFull, -1f, 1f);
                target = new Vector4(
                    Mathf.Clamp(-rate.x / _def.PitchRateFull, -1f, 1f),
                    yaw,
                    yaw * _def.BankFromYaw,
                    Mathf.Clamp((speed - _lastSpeed) / dt / _def.AccelFull, -1f, 1f));
            }
            _lastRotation = rotation;
            _lastSpeed = speed;
            _hasLast = true;

            float follow = 1f - Mathf.Exp(-dt / _def.Response);
            _input += (target - _input) * follow;

            TickActions(dt);
            Pose(_input * _def.Amplitude);
            PoseReactor(dt);
        }

        /// <summary>
        /// A struck hull flinches: the puppetry jolts by <paramref name="kick"/> (pitch, yaw, roll, speed, each in
        /// [-1, 1]) at once and eases back at the model's own response, so the jets and wings shudder with the blow.
        /// </summary>
        public void Flinch(Vector4 kick)
        {
            _input += kick;
            _input = new Vector4(Mathf.Clamp(_input.x, -1f, 1f), Mathf.Clamp(_input.y, -1f, 1f),
                Mathf.Clamp(_input.z, -1f, 1f), Mathf.Clamp(_input.w, -1f, 1f));
        }

        /// <summary>
        /// The actions ease toward what the world says: the lance out for a while after the hold hands a payload over,
        /// the hangar open while a squadmate is in the hold's grab reach (and never on a fallen Ark).
        /// </summary>
        void TickActions(float dt)
        {
            float now = Time.time;
            if (now >= _nextHangarScanAt)
            {
                _nextHangarScanAt = now + HangarScanSeconds;
                _hangarWanted = !_ark.IsHullLost && (HoldHangarOpen || SquadmateInReach());
            }
            float follow = 1f - Mathf.Exp(-dt / _def.ActionResponse);
            _release += ((now < _releaseUntil && !_ark.IsHullLost ? 1f : 0f) - _release) * follow;
            _hangar += ((_hangarWanted ? 1f : 0f) - _hangar) * follow;
        }

        /// <summary>A live vessel of the Ark's domain within the hold's grab reach: the one who could take a payload.</summary>
        bool SquadmateInReach()
        {
            float reach = _def.HangarReach > 0f ? _def.HangarReach : ArkHold.Config.GrabReach;
            float reachSqr = reach * reach;
            var centre = _ark.Position;
            var live = VesselStatus.Live;
            for (int i = 0; i < live.Count; i++)
            {
                var vessel = live[i];
                if (!vessel) continue;
                IVesselStatus status = vessel;
                // A vessel with no player yet has no side to ask (its Domain getter would log one).
                if (status.Player == null || status.Domain != _ark.Domain) continue;
                if ((vessel.transform.position - centre).sqrMagnitude <= reachSqr) return true;
            }
            return false;
        }

        void Pose(Vector4 a)
        {
            for (int i = 0; i < _puppets.Count; i++)
            {
                var p = _puppets[i];
                var b = ArkRigTable.Budget(a, p.Moves);
                var delta = ArkRigTable.Blend(p.PitchUp, p.PitchDown, b.x)
                            * ArkRigTable.Blend(p.YawRight, p.YawLeft, b.y)
                            * ArkRigTable.Blend(p.RollRight, p.RollLeft, b.z)
                            * ArkRigTable.Blend(p.SpeedUp, p.SpeedDown, b.w)
                            * ArkRigTable.Blend(p.Release, Quaternion.identity, _release)
                            * ArkRigTable.Blend(p.HangarOpen, Quaternion.identity, _hangar);
                p.Bone.localRotation = ArkRigTable.PoseLocal(p.RestLocal, p.RestInArk, delta);
                if (p.ReleaseOffset != Vector3.zero)
                    p.Bone.localPosition = p.RestLocalPosition + p.ReleaseOffset * Mathf.Clamp01(_release);
            }

            // The jaws' blades ride the jaws: re-file them (spatial index, shell, render entity) when the jaws moved.
            if (_riders.Count == 0) return;
            float moved = Mathf.Max(Mathf.Abs(a.x - _riderInputAtNotify.x), Mathf.Abs(a.z - _riderInputAtNotify.z));
            if (moved < RiderNotifyInput) return;
            _riderInputAtNotify = a;
            for (int i = _riders.Count - 1; i >= 0; i--)
            {
                var prism = _riders[i];
                // A blade the hold handed to a payload carrier (Ark.TakeHullPrisms) is the carrier's to move now.
                if (!prism || !prism.transform.IsChildOf(_root))
                {
                    _riders.RemoveAt(i);
                    continue;
                }
                if (!prism.destroyed && prism.gameObject.activeInHierarchy)
                    prism.NotifyPositionChanged();
            }
        }

        /// <summary>
        /// The omni crystal's collar turns about the well's axis, faster while the hull regrows, carrying the crystal
        /// with it. The crystal is always one size: nothing here scales it. Model bones, moved like the jets - never a
        /// prism.
        /// </summary>
        void PoseReactor(float dt)
        {
            if (!_reactorDriven) return;
            if (_collar)
            {
                float spin = _regrowing ? _def.CollarSpinRegrowing : _def.CollarSpinIdle;
                _collarAngle = Mathf.Repeat(_collarAngle + spin * dt, 360f);
                _collar.localRotation = ArkRigTable.PoseLocal(_collarRestLocal, _collarRestInArk,
                    Quaternion.AngleAxis(_collarAngle, _reactorAxis));
            }
        }
    }
}
