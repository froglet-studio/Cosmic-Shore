using CosmicShore.Gameplay;
using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Utility;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using DG.Tweening;
namespace CosmicShore.Gameplay
{
    public abstract class VesselAnimation : MonoBehaviour
    {
        [SerializeField] public SkinnedMeshRenderer SkinnedMeshRenderer;

        [Tooltip("The ENGINE material (EngineVesselMaterial). FlareEngine (the boost glow) brightens every slot " +
                 "wearing it, on every renderer VesselCustomization paints and on the Skinned Mesh Renderer above, " +
                 "whatever index Unity gave it. Empty: the boost lights nothing. Written into every hull by " +
                 "Tools/Build/author_engine_flare_assets.py.")]
        [SerializeField] Material _engineMaterial;
        [SerializeField] bool SaveNewPositions; // TODO: remove after all models have shape keys support
        [SerializeField] protected float brakeThreshold = .65f;
        [SerializeField] protected float lerpAmount = 2f;
        [SerializeField] protected float smallLerpAmount = .7f;

        protected List<Transform> Transforms = new(); // TODO: use this to populate the vessel geometries on vessel.cs
        protected List<Quaternion> InitialRotations = new(); // TODO: use this to populate the vessel geometries on vessel.cs

        protected IVesselStatus VesselStatus;
        IInputStatus InputStatus => VesselStatus.InputStatus;


        bool _isInitialized;

        /// <summary>True once <see cref="Initialize"/> has bound the vessel. Until then <see cref="VesselStatus"/> is
        /// null, so a hull's own <see cref="Update"/> work that reads it waits on this, as the base's does.</summary>
        protected bool IsInitialized => _isInitialized;

        protected virtual void Update()
        {
            if (!_isInitialized)
                return;

            if (InputStatus.Idle) Idle();
            else if (VesselStatus.IsSingleStickControls) PerformShipPuppetry(InputStatus.EasedLeftJoystickPosition.y, InputStatus.EasedLeftJoystickPosition.x, 0, 0);
            else PerformShipPuppetry(InputStatus.YSum, InputStatus.XSum, InputStatus.YDiff, InputStatus.XDiff);
        }

        public virtual void Initialize(IVesselStatus vesselStatus)
        {
            VesselStatus = vesselStatus;
            InitializeElementMorphs();

            ResolveParts();
            AssignTransforms();
            if (!_flareTargetsResolved) ResolveFlareTargets(vesselStatus?.Customization);

            _isInitialized = true;

            // Build, off the main thread, where a collected crystal's faces will land on this hull,
            // so the first pickup does not pay for it (CRYSTAL_HULL_FUSION.md). A no-op for a vessel
            // the fusion config does not list.
            CrystalHullFusion.Prewarm(vesselStatus, transform);
        }

        protected virtual void OnDestroy()
        {
            if (VesselStatus?.ResourceSystem != null)
                VesselStatus.ResourceSystem.OnElementLevelChange -= UpdateShapeKey;
        }

        protected abstract void AssignTransforms();

        // --- Part resolution ---------------------------------------------------------------
        // A vessel's animated parts are found the same way its element morphs are: BY NAME.
        // An authored inspector reference always wins, so every already-wired vessel keeps its
        // exact behaviour; a part left empty is looked up among the model's descendants using
        // the candidate names the subclass declares. That is what lets a vessel's art be swapped
        // for a rigged model (the shape-key rigs whose bones ARE the parts - 'wing.l', 'jetT.r',
        // 'jaw.u') without re-wiring a dozen inspector fields by hand: the stale references come
        // back null and the bones resolve themselves.

        Dictionary<string, Transform> _partsByName;
        readonly List<string> _unresolvedParts = new();

        /// <summary>
        /// Hook for subclasses to resolve their part fields via <see cref="ResolvePart"/> before
        /// <see cref="AssignTransforms"/> runs. Base implementation does nothing, so vessels that
        /// rely purely on authored references are unaffected.
        /// </summary>
        protected virtual void ResolveParts() { }

        /// <summary>
        /// Returns <paramref name="authored"/> when it is wired; otherwise the first descendant
        /// whose name matches one of <paramref name="candidateNames"/> (case-insensitive, in
        /// priority order - put the current rig's bone name first and legacy part names after).
        /// Unresolved parts are collected and reported once, loudly, at the end of resolution.
        /// </summary>
        protected Transform ResolvePart(Transform authored, params string[] candidateNames)
        {
            if (authored) return authored;

            if (_partsByName == null)
            {
                _partsByName = new Dictionary<string, Transform>(System.StringComparer.OrdinalIgnoreCase);
                foreach (var t in GetComponentsInChildren<Transform>(true))
                    if (!_partsByName.ContainsKey(t.name)) // first occurrence wins
                        _partsByName[t.name] = t;
            }

            for (int i = 0; i < candidateNames.Length; i++)
                if (_partsByName.TryGetValue(candidateNames[i], out var found))
                    return found;

            if (candidateNames.Length > 0)
                _unresolvedParts.Add(candidateNames[0]);
            return null;
        }

        /// <summary>
        /// Call at the end of a subclass's <see cref="ResolveParts"/>: reports every part that
        /// neither an authored reference nor the model could supply. A silently unbound part is
        /// a limb that stops animating, so this must not fail quietly.
        /// </summary>
        protected void ReportUnresolvedParts()
        {
            if (_unresolvedParts.Count == 0) return;
            CSDebug.LogWarning($"[{GetType().Name}] '{name}' could not resolve animated part(s): " +
                               $"{string.Join(", ", _unresolvedParts)}. They will not animate - wire them " +
                               "in the inspector, or check that the model's bone names match.");
            _unresolvedParts.Clear();
        }

        /// <summary>Local rotation of a part, or identity when it is unbound (keeps index alignment).</summary>
        protected static Quaternion LocalRotationOf(Transform part) =>
            part ? part.localRotation : Quaternion.identity;

        // --- Rest poses --------------------------------------------------------------------
        // Puppetry drives a part TOWARD an absolute local rotation, which silently assumes the
        // part rests at identity. That holds for a part-per-mesh model whose pieces are placed by
        // translation alone, but NOT for a rigged model: a bone's rest pose is what fans the
        // engines out and sweeps the wings back (the rhino rig's 'wing1.l' rests at ~42 degrees,
        // 'jet.l' at ~115). Driving those toward a bare Euler tears the ship out of its rest pose
        // the moment it animates. Parts registered here are driven RELATIVE to the pose they were
        // authored in, so identity-rest art behaves exactly as before and rigged art holds shape.

        readonly Dictionary<Transform, Quaternion> _restRotations = new();

        // The rest pose in the VESSEL's frame, captured ONCE at the authored pose. Deriving it
        // live through the part's parent looked equivalent and was not: on art whose parts are
        // children of an ANIMATED transform (the legacy Dolphin's parts were chassis children),
        // a live read folds the parent's current puppetry deflection into the anchor, so a turn
        // composed with the chassis term applies that term TWICE. Captured at rest it is a
        // constant of the ART - exact on a rig (whose bone parents never animate) and on legacy
        // art alike, and one quaternion multiply cheaper per part per frame.
        readonly Dictionary<Transform, Quaternion> _restInVessel = new();

        /// <summary>Records each part's authored local rotation as its rest pose, AND that pose
        /// expressed in the VESSEL's frame. Call from ResolveParts, at the authored pose, before
        /// anything animates.</summary>
        protected void CaptureRestRotations(params Transform[] parts)
        {
            var inverse = Quaternion.Inverse(transform.rotation);
            foreach (var part in parts)
            {
                if (!part) continue;
                _restRotations[part] = part.localRotation;
                _restInVessel[part] = inverse * part.rotation;
            }
        }

        /// <summary>The captured rest pose of a part, or identity when it has none.</summary>
        protected Quaternion RestRotationOf(Transform part) =>
            part && _restRotations.TryGetValue(part, out var rest) ? rest : Quaternion.identity;

        /// <summary>The part's captured rest ORIENTATION in the vessel's frame, or identity.</summary>
        protected Quaternion RestOrientationInVessel(Transform part) =>
            part && _restInVessel.TryGetValue(part, out var rest) ? rest : Quaternion.identity;

        /// <summary>The part's captured rest POSITION in the vessel's frame (world units), or zero.
        /// Captured by <see cref="CaptureRestPositions"/>.</summary>
        protected bool TryGetRestPositionInVessel(Transform part, out Vector3 restInVessel)
        {
            restInVessel = default;
            return part && _restPositionInVessel.TryGetValue(part, out restInVessel);
        }

        /// <summary>
        /// Rest-relative <see cref="RotatePart"/>: drives the part toward its captured rest pose
        /// composed with the requested rotation. Identical to <see cref="RotatePart"/> for parts
        /// resting at identity, so legacy art is unaffected.
        /// </summary>
        protected void RotatePartFromRest(Transform part, float pitch, float yaw, float roll)
        {
            if (!part) return;
            var targetRotation = Quaternion.Euler(pitch, yaw, roll) * RestRotationOf(part);

            part.localRotation = Quaternion.Lerp(
                                        part.localRotation,
                                        targetRotation,
                                        lerpAmount * Time.deltaTime);
        }

        /// <summary>
        /// <see cref="RotatePartFromRest"/> driven by a composed rotation, in an explicit
        /// REFERENCE FRAME.
        ///
        /// <para><b>Why the plain version is not enough on a rig.</b> `Quaternion.Euler(...)`
        /// assigned to <c>localRotation</c> turns about the PARENT's axes. On part-per-mesh art
        /// every animated part hangs off the model root, so those are the ship's axes and pitch
        /// means pitch. A bone's parent is another BONE, pointing wherever the skeleton points -
        /// so the same call rolls when it meant to pitch. The fix is to conjugate: express the
        /// rotation in the frame the animation MEANT, then carry it into the part's actual parent
        /// space.</para>
        ///
        /// <para><b>Why the turn is a QUATERNION, not three floats.</b> A rig can break a
        /// parent/child relationship the old art gave for free - the Dolphin's wings used to be
        /// children of its chassis and inherited the chassis's turn, and on the rig they are a
        /// sibling branch. Reproducing that means COMPOSING two rotations, and composing them is
        /// not adding their Euler angles: at this puppetry's amplitudes (up to 75 degrees) the two
        /// are visibly different. Take the composition already done.</para>
        ///
        /// <para><b>Why the frame is a QUATERNION, not a Transform.</b> A frame that must hold
        /// still cannot be a Transform parented under the thing that moves. A drift handle hung
        /// off the vessel is re-oriented by the hull every frame before this reads it, so a frame
        /// "held" that way accumulates exactly the twist it was introduced to remove - which is
        /// what a part holding its up vector against the camera looks like. A quaternion captured
        /// once is still by construction.</para>
        ///
        /// <para><b>And the rest anchor is a capture-time CONSTANT, not a live read.</b> The
        /// part's rest orientation in the vessel's frame is recorded once at the authored pose
        /// (see <see cref="CaptureRestRotations"/>); resolving it through the live parent chain
        /// re-imported whatever that chain is currently doing, which on chassis-child art meant
        /// the chassis term twice. <see cref="MovePartFromRest"/> anchors position the same
        /// way.</para>
        ///
        /// <para>Deliberately a SEPARATE method rather than a change to
        /// <see cref="RotatePartFromRest"/>: that one is shared with vessels whose animation was
        /// authored and play-tested against its current behaviour, and silently re-framing them is
        /// a regression with no evidence behind it.</para>
        /// </summary>
        protected void RotatePartFromRestInFrame(Transform part, Quaternion turn, Quaternion frame)
        {
            if (!part || !_restInVessel.TryGetValue(part, out var restInVessel)) return;

            // The captured rest pose CARRIED ONTO the reference frame. That is what lets a part
            // signal something other than where the hull is pointing: hand it the Course-aligned
            // frame and the part reads as flying straight down Course while the hull aims away
            // underneath it. Hand it the vessel's own rotation - the ordinary case - and this
            // reduces exactly to "turn about the ship's axes, from where the part rests".
            Quaternion targetWorld = frame * turn * restInVessel;

            Quaternion targetLocal = part.parent
                ? Quaternion.Inverse(part.parent.rotation) * targetWorld
                : targetWorld;

            part.localRotation = Quaternion.Lerp(part.localRotation, targetLocal,
                                                 lerpAmount * Time.deltaTime);
        }

        // ---- rest POSITIONS -------------------------------------------------------------
        //
        // The rotation half above was added when the first rig landed; the POSITION half was not,
        // and that omission is what broke the Dolphin's puppetry on its rig. An absolute
        // `localPosition` write assumes a part is a direct child of the model root, so its local
        // position is a place in MODEL space. That holds for part-per-mesh art placed by
        // translation. On a rig it is false twice over: a bone's local position is relative to its
        // PARENT BONE, and in Blender's convention it is (0, boneLength, 0) - so writing a bare
        // (0, .15, -1.7) detaches every bone from its parent and flings it along that parent's own
        // rotated axes, each of the six a different way.
        //
        // A part is therefore anchored to its rest position IN THE VESSEL'S FRAME, captured once
        // at the authored pose, and the whole anchor is carried by an explicit reference frame -
        // the exact conjugation the rotation half performs, for the same two reasons:
        //
        //   * ordinarily the frame is the vessel's own rotation, and the anchor reduces exactly
        //     to "the part's authored place on the hull";
        //   * during a drift the frame is the Course-aligned one, so the parts' POSITIONS hold
        //     the course cage the way their orientations do. The legacy art did this by
        //     re-parenting onto a course-aimed DriftHandle at the vessel origin - position and
        //     orientation together. An intermediate version of this code held only ORIENTATION
        //     in the course frame while positions rode the aiming hull, and that mixed read is a
        //     wing translating sideways while claiming to fly straight.

        readonly Dictionary<Transform, Vector3> _restPositionInVessel = new();

        /// <summary>Records each part's rest position in the VESSEL's frame (world units).
        /// Call from ResolveParts, at the authored pose, before anything animates.</summary>
        protected void CaptureRestPositions(params Transform[] parts)
        {
            var inverse = Quaternion.Inverse(transform.rotation);
            foreach (var part in parts)
                if (part) _restPositionInVessel[part] = inverse * (part.position - transform.position);
        }

        /// <summary>
        /// Rest-relative move: drives the part toward its rest position displaced by
        /// <paramref name="offset"/>, BOTH expressed in <paramref name="frame"/> - the vessel's
        /// rotation ordinarily, the Course-aligned frame during a drift. A zero offset in the
        /// vessel's own frame holds the part exactly at its authored place on the hull. A part
        /// with no captured rest is left alone - silently, because it is a part this animation
        /// simply does not position.
        /// </summary>
        protected void MovePartFromRest(Transform part, Vector3 offset, Quaternion frame)
        {
            if (!part || !_restPositionInVessel.TryGetValue(part, out var restInVessel)) return;
            MovePartInFrame(part, restInVessel + offset, frame);
        }

        /// <summary>
        /// Drives the part toward an arbitrary point <paramref name="pointInVessel"/> (vessel
        /// frame, world units) carried by <paramref name="frame"/> - the general form of
        /// <see cref="MovePartFromRest"/>, for a caller that computes the whole target itself
        /// (the Dolphin's chassis chain orbits its parts about the chassis pivot, so its target
        /// is a rotation of the rest, not a displacement of it). Same world-space round trip:
        /// the target is built in world space and localized through the part's LIVE parent, so
        /// it is exact through any bone-chain scale; then lerped at lerpAmount, exactly as the
        /// legacy AnimatePart lerped a localPosition.
        /// </summary>
        protected void MovePartInFrame(Transform part, Vector3 pointInVessel, Quaternion frame)
        {
            if (!part) return;

            Vector3 targetWorld = transform.position + frame * pointInVessel;

            Vector3 targetLocal = part.parent ? part.parent.InverseTransformPoint(targetWorld)
                                              : targetWorld;

            part.localPosition = Vector3.Lerp(part.localPosition, targetLocal,
                                              lerpAmount * Time.deltaTime);
        }

        // Vessel animations TODO: figure out how to leverage a single definition for pitch, etc. that captures the gyro in the animations.
        protected abstract void PerformShipPuppetry(float Pitch, float Yaw, float Roll, float Throttle);
        protected virtual void Idle()
        {
            if (SaveNewPositions)
            {
                for (var i = 0; i < Transforms.Count; i++)
                {
                    // CSDebug.LogWarningFormat("{0} - {1} - index: {2}", "VesselAnimation" , nameof(Idle), i.ToString());
                    // CSDebug.LogWarningFormat("{0} - {1} - transform value: {2}", "VesselAnimation" , nameof(Idle), Transforms[i]);
                    // CSDebug.LogWarningFormat("{0} - {1} - transform value: {2}", "VesselAnimation" , nameof(Idle), InitialRotations[i].ToString());
                    // CSDebug.LogWarningFormat("{0} - {1} - initial rotations max index: {2}", "VesselAnimation" , nameof(Idle), InitialRotations.Count.ToString());
                    if (i < InitialRotations.Count)
                    {
                        ResetAnimation(Transforms[i], InitialRotations[i]);
                    }
                    else
                    {
                        ResetAnimation(Transforms[i]);
                    }
                }

            }
            else
            {
                foreach (Transform transform in Transforms)
                    ResetAnimation(transform);
            }
        }

        protected virtual float Brake(float throttle)
        {
            return (throttle < brakeThreshold) ? throttle - brakeThreshold : 0;
        }

        // The part guards below keep an unbound limb from taking the whole vessel's animation
        // down with a NullReferenceException every frame: an art swap that renames one bone
        // costs that limb's motion (reported by ReportUnresolvedParts), not the ship.
        // Settles toward the part's REST pose, which is identity unless CaptureRestRotations
        // recorded otherwise - so idling a rigged vessel relaxes its bones to the pose the rig
        // was authored in instead of flattening them.
        protected virtual void ResetAnimation(Transform part)
        {
            if (!part) return;
            part.localRotation = Quaternion.Lerp(part.localRotation, RestRotationOf(part), smallLerpAmount * Time.deltaTime);
        }

        protected virtual void ResetAnimation(Transform part, Quaternion resetQuaternion)
        {
            if (!part) return;
            part.localRotation = Quaternion.Lerp(part.localRotation, resetQuaternion, smallLerpAmount * Time.deltaTime);
        }

        protected virtual void RotatePart(Transform part, float pitch, float yaw, float roll)
        {
            if (!part) return;
            var targetRotation = Quaternion.Euler(pitch, yaw, roll);

            part.localRotation = Quaternion.Lerp(
                                        part.localRotation,
                                        targetRotation,
                                        lerpAmount * Time.deltaTime);
        }

        protected virtual void RotatePart(Transform part, float pitch, float yaw, float roll, Quaternion initialRotation)
        {
            if (!part) return;
            var targetRotation = Quaternion.Euler(pitch, roll, yaw) * initialRotation;

            part.localRotation = Quaternion.Lerp(
                                        part.localRotation,
                                        targetRotation,
                                        lerpAmount * Time.deltaTime);
        }

        // --- Elemental hull morphs ---------------------------------------------------------
        // The vessel MODEL is an element display: its skinned meshes carry blend shapes labeled
        // by element name (charge / mass / space / time - authored into the FBX), and each one
        // glides between its extremes as the vessel's effective element level moves through the
        // [0,10] progression band (the deficit band [-5,0) holds the level-0 silhouette, the
        // overcharge band (10,15] holds the level-10 extreme). Discovery is by NAME, so a vessel
        // opts in simply by shipping labeled shape keys - no per-prefab wiring - and models
        // without them (or with unrelated art shapes) are untouched. Feel lives in the shared
        // VesselElementalMorphConfigSO; fleet report: FrogletTools > Vessels > Audit Vessel
        // Elemental Morphs.

        /// <summary>One element-labeled blend shape on one of the vessel model's skinned meshes.</summary>
        public struct ElementShapeTarget
        {
            public Element Element;
            public SkinnedMeshRenderer Renderer;
            public int ShapeIndex;
            public string ShapeName;
            public float FullWeight; // the shape's authored extreme (its last frame weight)
        }

        readonly List<ElementShapeTarget> _elementShapes = new();
        Tween[] _elementMorphTweens = System.Array.Empty<Tween>();
        float[] _elementShapeWeights = System.Array.Empty<float>();
        VesselElementalMorphConfigSO _morphConfig;

        void InitializeElementMorphs()
        {
            _elementShapes.Clear();
            CollectElementShapes(transform, _elementShapes);
            _elementMorphTweens = _elementShapes.Count > 0
                ? new Tween[_elementShapes.Count]
                : System.Array.Empty<Tween>();
            _elementShapeWeights = _elementShapes.Count > 0
                ? new float[_elementShapes.Count]
                : System.Array.Empty<float>();
            for (int i = 0; i < _elementShapes.Count; i++)
                _elementShapeWeights[i] = _elementShapes[i].Renderer.GetBlendShapeWeight(_elementShapes[i].ShapeIndex);
            if (_elementShapes.Count == 0) return; // model ships no element shapes - nothing to drive

            _morphConfig = VesselElementalMorphConfigSO.LoadDefault();

            var resources = VesselStatus.ResourceSystem;
            resources.OnElementLevelChange -= UpdateShapeKey; // re-init safe: never double-subscribe
            resources.OnElementLevelChange += UpdateShapeKey;

            // Seed the spawn silhouette from the live levels - the event only covers CHANGES,
            // and a vessel can spawn (or swap in) mid-session with levels already earned.
            foreach (var element in VesselElementalMorphConfigSO.MorphElements)
                MorphToLevel(element, resources.GetLevel(element), instant: true);
        }

        public virtual void UpdateShapeKey(Element element, int level) =>
            MorphToLevel(element, level, instant: false);

        // Tweens drive the CACHED weight; LateUpdate is the single writer to the renderers.
        // Unity's Animator writes bound curves every frame during the animation update - after
        // Update, where tweens run - so an export carrying even constant-zero blend-shape curves
        // (a common Blender residue) would stomp script-set weights every frame. Writing in
        // LateUpdate makes the element level authoritative over any such stray animation curve,
        // on every vessel. The current fleet's takes are clean; the defense is deliberate.
        void MorphToLevel(Element element, int level, bool instant)
        {
            float normalized = VesselElementalMorphConfigSO.NormalizedMorphWeight(level);
            for (int i = 0; i < _elementShapes.Count; i++)
            {
                var shape = _elementShapes[i];
                if (shape.Element != element) continue;

                float target = normalized * shape.FullWeight;
                _elementMorphTweens[i]?.Kill();

                if (instant || _morphConfig.MorphDuration <= 0f)
                {
                    _elementShapeWeights[i] = target;
                    shape.Renderer.SetBlendShapeWeight(shape.ShapeIndex, target);
                    continue;
                }

                int index = i;
                _elementMorphTweens[i] = DOTween
                    .To(() => _elementShapeWeights[index],
                        weight => _elementShapeWeights[index] = weight,
                        target, _morphConfig.MorphDuration)
                    .SetEase(_morphConfig.MorphEase)
                    .SetLink(shape.Renderer.gameObject);
            }
        }

        protected virtual void LateUpdate()
        {
            for (int i = 0; i < _elementShapes.Count; i++)
            {
                var shape = _elementShapes[i];
                if (shape.Renderer)
                    shape.Renderer.SetBlendShapeWeight(shape.ShapeIndex, _elementShapeWeights[i]);
            }
        }

        /// <summary>
        /// Finds every element-labeled blend shape on the skinned meshes under <paramref name="root"/>
        /// (labeling contract: <see cref="VesselElementalMorphConfigSO.TryResolveElement"/>). Shared
        /// with the editor auditor so the report and the runtime discover identically.
        /// </summary>
        public static void CollectElementShapes(Transform root, List<ElementShapeTarget> results)
        {
            foreach (var renderer in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var mesh = renderer.sharedMesh;
                if (!mesh) continue;

                for (int i = 0; i < mesh.blendShapeCount; i++)
                {
                    string shapeName = mesh.GetBlendShapeName(i);
                    if (!VesselElementalMorphConfigSO.TryResolveElement(shapeName, out var element)) continue;

                    int lastFrame = mesh.GetBlendShapeFrameCount(i) - 1;
                    float fullWeight = lastFrame >= 0 ? mesh.GetBlendShapeFrameWeight(i, lastFrame) : 100f;
                    if (fullWeight <= 0f) fullWeight = 100f;

                    results.Add(new ElementShapeTarget
                    {
                        Element = element,
                        Renderer = renderer,
                        ShapeIndex = i,
                        ShapeName = shapeName,
                        FullWeight = fullWeight,
                    });
                }
            }
        }

        // Engine / body flares go through per-material-index property blocks, never renderer.materials: that
        // getter clones every material and allocates an array per call, the clones are never destroyed, and
        // VesselTransformer calls FlareBody every frame while a velocity modifier decays. Get-modify-set on the
        // slot composes with the renderer's other per-index writers (VesselVisionShading's band, Echo Sight);
        // never SetPropertyBlock(null), which erases them. A hull with its own flare (Scarab) overrides these.
        //
        // The slots are found by MATERIAL IDENTITY, never by index: Unity orders an FBX's submeshes by the order
        // its polygons first use each material, not by the FBX's material list (Docs/VesselModels/COLOR.md), so a
        // fixed "3 is the engine, 0 is the domain" lit the glass or the domain on ten hulls and the whole body on
        // most. The engine flare goes to every slot wearing _engineMaterial; the body flare to the domain slots
        // VesselCustomization paints (VesselCustomization.GetDomainSlots), on every renderer it paints.
        static readonly int ColorMultiplierId = Shader.PropertyToID("_ColorMultiplier");
        MaterialPropertyBlock _flareBlock;
        readonly List<FlareTarget> _flareTargets = new();
        bool _flareTargetsResolved;
        float _engineFlare = 1f, _bodyFlare = 1f;

        struct FlareTarget
        {
            public Renderer Renderer;
            public int[] EngineSlots;
            public int[] DomainSlots;
        }

        /// <summary>The engine material this hull's flare looks for. Internal for the tests and the prefab audit.</summary>
        internal Material EngineMaterial
        {
            get => _engineMaterial;
            set => _engineMaterial = value;
        }

        public virtual void FlareEngine() => ApplyFlare(engine: true, 5f, ref _engineFlare);
        public virtual void StopFlareEngine() => ApplyFlare(engine: true, 1f, ref _engineFlare);
        public virtual void FlareBody() => ApplyFlare(engine: false, 5f, ref _bodyFlare);
        public virtual void FlareBody(float amount) => ApplyFlare(engine: false, 1f + amount * 4f, ref _bodyFlare);
        public virtual void StopFlareBody() => ApplyFlare(engine: false, 1f, ref _bodyFlare);

        /// <summary>
        /// Resolves, once, which slots each flare writes: every renderer <paramref name="customization"/> paints (its
        /// domain slots and the slots wearing the engine material), plus <see cref="SkinnedMeshRenderer"/> for its
        /// engine slots when the customization does not paint it. Runs in <see cref="Initialize"/>, before
        /// VesselCustomization's first paint: a hull on the slot-index paint (no domain identities named) gets its
        /// materials cloned by <c>renderer.materials</c>, after which no slot is the engine asset any more. Never
        /// re-run, for the same reason: a vessel swap re-runs Initialize on an already painted hull.
        /// </summary>
        internal void ResolveFlareTargets(VesselCustomization customization)
        {
            _flareTargetsResolved = true;
            _flareTargets.Clear();

            var renderers = new List<Renderer>();
            var domainSlots = new List<int[]>();
            if (customization) customization.GetDomainSlots(renderers, domainSlots);

            for (int i = 0; i < renderers.Count; i++)
                _flareTargets.Add(new FlareTarget
                {
                    Renderer = renderers[i],
                    EngineSlots = EngineSlotsOf(renderers[i]),
                    DomainSlots = domainSlots[i],
                });

            if (SkinnedMeshRenderer && !renderers.Contains(SkinnedMeshRenderer))
                _flareTargets.Add(new FlareTarget
                {
                    Renderer = SkinnedMeshRenderer,
                    EngineSlots = EngineSlotsOf(SkinnedMeshRenderer),
                    DomainSlots = System.Array.Empty<int>(),
                });
        }

        int[] EngineSlotsOf(Renderer renderer)
        {
            if (!_engineMaterial) return System.Array.Empty<int>();
            var shared = renderer.sharedMaterials;
            var slots = new List<int>();
            for (int slot = 0; slot < shared.Length; slot++)
                if (shared[slot] == _engineMaterial) slots.Add(slot);
            return slots.ToArray();
        }

        void ApplyFlare(bool engine, float multiplier, ref float applied)
        {
            // Quantized, and written only on a change: FlareBody arrives every frame with a decaying amount,
            // and 1/64 on a 1..5 multiplier is invisible.
            multiplier = Mathf.Round(multiplier * 64f) / 64f;
            if (Mathf.Approximately(multiplier, applied)) return;
            if (!_flareTargetsResolved) return; // nothing bound yet: Initialize resolves the targets
            applied = multiplier;
            _flareBlock ??= new MaterialPropertyBlock();

            for (int t = 0; t < _flareTargets.Count; t++)
            {
                var target = _flareTargets[t];
                if (!target.Renderer) continue;
                var slots = engine ? target.EngineSlots : target.DomainSlots;
                for (int i = 0; i < slots.Length; i++)
                {
                    target.Renderer.GetPropertyBlock(_flareBlock, slots[i]);
                    _flareBlock.SetFloat(ColorMultiplierId, multiplier);
                    target.Renderer.SetPropertyBlock(_flareBlock, slots[i]);
                }
            }
        }


    }
}