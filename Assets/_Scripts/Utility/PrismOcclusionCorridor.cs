using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The CPU half of the camera↔vessel prism occlusion corridor: prisms sitting between
    /// the player's camera and the player's vessel dissolve so the ship is never hidden
    /// (Docs/PRISM_ANIMATION.md §4.7).
    ///
    /// The corridor is a BARE FRUSTUM, and it is SHIP-SIZED: a circle at the lens (so mass
    /// right in front of the camera never blacks out the screen — a pure cone is thinnest
    /// exactly there), widening linearly to the circle that circumscribes the bound vessel's
    /// hull, ending flat at the vessel's plane with no cap at either end. Every radius is a
    /// multiple of the vessel's own measured hull radius, so nothing about the size is
    /// authored per vessel.
    ///
    /// It publishes exactly THREE global shader uniforms once per frame (target, params,
    /// near radius) and does nothing else. There is no per-prism work of any kind — no trigger volumes, no material
    /// swaps, no per-instance overrides, no tracking dictionary. The corridor test runs
    /// per fragment in <c>PrismOcclusionCorridor.hlsl</c>, wired into BlockGraph.
    ///
    /// This is the sibling of <see cref="PrismClock"/> and it earns its per-frame write
    /// the same way: occlusion is camera-relative LIVE data (PRISM_ANIMATION.md §1,
    /// "animation vs. live gameplay data"), so it can never be a per-prism stamp — but a
    /// single O(1) global uniform write is explicitly the law's allowed shape, because it
    /// is not per-prism.
    ///
    /// History: the retired <c>ClearPrisms</c> component did the opposite of all of this.
    /// It grew a physics capsule per vessel, swapped each entered prism's sharedMaterial
    /// to the team transparent material on OnTriggerEnter, and wrote a MaterialPropertyBlock
    /// per tracked prism per physics tick. It also could not work: prisms draw through
    /// companion entities (instanced rendering is ON), so a GameObject MaterialPropertyBlock
    /// never reaches the batch — and its capsule sat on layer TrailBlockOcclusion while
    /// prisms sit on Default, which the collision matrix does not pair, so the triggers
    /// never fired either.
    ///
    /// Only ONE target is ever published — the local player's vessel. The camera end of
    /// the corridor is read on the GPU (<c>_WorldSpaceCameraPos</c>), so it is always
    /// exactly the camera that is rendering and never needs to be resolved or published.
    ///
    /// PLATFORM LAW (see Docs/PRISM_ANIMATION.md §4.7). The corridor is not a feature a
    /// vessel or a game mode may choose. It is bound in <c>VesselController.Initialize</c> —
    /// the one method every vessel must call to become a player's vessel, on every spawn
    /// path (single-player, multiplayer, menu autopilot, runtime swap) — so there is
    /// nothing per-vessel and nothing per-scene to wire, and therefore nothing to forget.
    /// The shader half is in the prism graphs themselves, so a new prism, a new vessel or a
    /// new minigame inherits it by construction. The only sanctioned hold is
    /// <see cref="SetSuppressed"/>, used by exactly one caller.
    /// </summary>
    public static class PrismOcclusionCorridor
    {
        static readonly int TargetId = Shader.PropertyToID("_PrismOcclusionTarget");
        static readonly int ParamsId = Shader.PropertyToID("_PrismOcclusionParams");
        static readonly int NearRadiusId = Shader.PropertyToID("_PrismOcclusionNearRadius");

        const string ConfigResourcePath = "PrismOcclusionConfig";

        static Transform _target;
        static Vector3 _viewShift;
        static float _targetRadius;
        static float _targetBoundAt;
        static float _nextRemeasureAt;
        static bool _suppressed;

        /// <summary>How often a hull that measured to nothing is measured again, in seconds.</summary>
        const float RemeasureEverySeconds = 0.25f;

        /// <summary>How long a bound hull may stay unmeasurable before it is reported. A vessel is bound in
        /// <c>VesselController.Initialize</c>, which can run while its model is still switched off (a spawn that
        /// reveals the hull later, a seat taken on a hidden hull); that is a hull not shown YET, not a vessel
        /// without one.</summary>
        const float UnmeasurableGraceSeconds = 3f;
        static PrismOcclusionConfigSO _config;
        static bool _configResolved;
        static bool _publishedActive;

        /// <summary>The vessel the corridor currently opens onto, or null when it is off.</summary>
        public static Transform Target => _target;

        /// <summary>
        /// Where the corridor opens onto for the VIEW being drawn: the vessel, seen through any
        /// portal the gameplay camera has not reached yet.
        ///
        /// <para>A wormhole (the pair a Butterfly fold leaves) moves the ship the instant it
        /// enters, while the chase camera trails it through the mouth a moment later
        /// (<c>CustomCameraController.CarryThroughSphere</c>). For that moment the camera and the
        /// ship are on opposite sides of the world, and a corridor drawn between them would
        /// dissolve a tube of prisms across the whole arena. The camera is framing the ship at its
        /// position mapped BACK through the pair, so that is where the corridor must open too — it
        /// is still exactly the camera→ship segment the pilot is looking down, just measured in the
        /// frame the camera is in.</para>
        /// </summary>
        public static Vector3 ViewTargetPosition =>
            _target ? _target.position - _viewShift : Vector3.zero;

        /// <summary>
        /// Set how far the gameplay camera still has to travel through a portal (zero when it is
        /// not carrying one). Identity-guarded: only a subject that IS the bound vessel, or one of
        /// its children (the camera follows the vessel's follow-target child), may set it, so a
        /// death or replay camera following somebody else cannot move this corridor.
        /// </summary>
        public static void SetViewShift(Transform subject, Vector3 shift)
        {
            if (!subject || !_target) return;
            if (subject != _target && !subject.IsChildOf(_target)) return;
            _viewShift = shift;
        }

        /// <summary>
        /// Re-point the published corridor at a world position for ONE render and nothing else —
        /// the fold gate's window renders the far side from the far side, and there the corridor
        /// opens onto the ship at its position through THAT portal. A no-op while the corridor is
        /// off, so it can never switch one on. Pair every call with <see cref="RepublishTarget"/>
        /// before the gameplay camera draws.
        /// </summary>
        public static void PublishTargetPosition(Vector3 worldPosition)
        {
            if (!_publishedActive) return;
            Shader.SetGlobalVector(TargetId, new Vector4(worldPosition.x, worldPosition.y, worldPosition.z, 0f));
        }

        /// <summary>Restore the corridor's own target after <see cref="PublishTargetPosition"/>.</summary>
        public static void RepublishTarget()
        {
            if (!_publishedActive || !_target) return;
            PublishTargetPosition(ViewTargetPosition);
        }

        /// <summary>True while the corridor is publishing a live cone.</summary>
        public static bool IsActive => _publishedActive;

        static bool _viewOverride;
        static Vector4 _savedTarget, _savedParams;
        static float _savedNearRadius;

        /// <summary>
        /// Re-shape the corridor for ONE camera's render: a second view of the bound vessel's own play that looks
        /// down a different line. The Kite's navigator board is the one caller (Controller/Vessel/Crew/
        /// KiteNavigatorView.cs, PRISM_ANIMATION.md §4.7): a top-down orthographic camera over the hull's plane,
        /// where the prisms between the lens and the plane hide the board the navigator flies on, so its corridor is
        /// a cone from that lens down to the plane, sized to the board, and the mass above the plane dithers.
        ///
        /// <para>Identity-guarded like <see cref="SetViewShift"/>: only the bound vessel (or a child) may re-shape
        /// it, so no mode gains a way to point the corridor somewhere else. Honours <see cref="SetSuppressed"/>.
        /// Saves what was published and <see cref="EndViewOverride"/> restores it, so the cameras that render
        /// after it (the pilot's, the Scene view) draw the corridor they always did. Call from
        /// <c>RenderPipelineManager.beginCameraRendering</c> for that camera only, and pair it with the end
        /// callback.</para>
        /// </summary>
        public static bool BeginViewOverride(Transform subject, Vector3 target, float outerRadius, float innerRadius,
                                             float coreAlpha, float nearRadius)
        {
            if (_viewOverride || _suppressed || !subject || !_target) return false;
            if (subject != _target && !subject.IsChildOf(_target)) return false;
            _savedTarget = Shader.GetGlobalVector(TargetId);
            _savedParams = Shader.GetGlobalVector(ParamsId);
            _savedNearRadius = Shader.GetGlobalFloat(NearRadiusId);
            _viewOverride = true;
            Shader.SetGlobalVector(TargetId, new Vector4(target.x, target.y, target.z, 0f));
            Shader.SetGlobalVector(ParamsId, new Vector4(outerRadius, Mathf.Min(innerRadius, outerRadius), Mathf.Clamp01(coreAlpha), 0f));
            Shader.SetGlobalFloat(NearRadiusId, Mathf.Clamp(nearRadius, 0f, outerRadius));
            return true;
        }

        /// <summary>Restore the corridor <see cref="BeginViewOverride"/> replaced. A no-op without one.</summary>
        public static void EndViewOverride()
        {
            if (!_viewOverride) return;
            _viewOverride = false;
            Shader.SetGlobalVector(TargetId, _savedTarget);
            Shader.SetGlobalVector(ParamsId, _savedParams);
            Shader.SetGlobalFloat(NearRadiusId, _savedNearRadius);
        }

        /// <summary>
        /// The bound vessel's circumscribing radius in world units — the sphere that encloses
        /// its hull, measured once at bind. This is the corridor's radius AT THE VESSEL
        /// (times the config's outer scale); it tapers toward the config's near circle at the
        /// camera, so the corridor is ship-sized rather than world-sized.
        /// </summary>
        public static float TargetRadius => _targetRadius;

        /// <summary>
        /// Tuning (radius / feather / core alpha). Falls back to the SO's own defaults when
        /// no <c>Resources/PrismOcclusionConfig</c> asset exists, so the feature works with
        /// no authoring.
        /// </summary>
        public static PrismOcclusionConfigSO Config
        {
            get
            {
                if (!_configResolved)
                {
                    _config = Resources.Load<PrismOcclusionConfigSO>(ConfigResourcePath);
                    if (_config == null)
                        _config = ScriptableObject.CreateInstance<PrismOcclusionConfigSO>();
                    _configResolved = true;
                }
                return _config;
            }
        }

        /// <summary>
        /// Point the corridor at the local pilot's vessel. The ONLY caller is
        /// <c>VesselController.Initialize</c> under <c>IPlayer.IsLocalPilot</c> — deliberately
        /// the universal vessel entry point rather than any camera, mode, or per-vessel
        /// component, so the corridor cannot be omitted by authoring. Do not add call sites
        /// that give a mode a way to point it somewhere else.
        /// </summary>
        public static void SetTarget(Transform target)
        {
            _target = target;
            _viewShift = Vector3.zero;
            _targetRadius = target != null ? MeasureCircumscribedRadius(target) : 0f;
            _targetBoundAt = Time.unscaledTime;
            _nextRemeasureAt = _targetBoundAt + RemeasureEverySeconds;
        }

        /// <summary>
        /// The radius of the sphere that circumscribes a vessel's HULL, in world units,
        /// measured about the vessel's own origin.
        ///
        /// Rotation-invariant by construction: a rigid rotation about the vessel origin
        /// preserves every corner's distance from that origin, so this returns the same
        /// number whatever attitude the ship happens to be in when it spawns. (Taking
        /// <c>Renderer.bounds</c> — a world AABB — instead would swing by tens of percent
        /// with attitude and make the corridor a different size on every spawn.)
        ///
        /// Hull only, and that exclusion is load-bearing:
        /// - MeshFilter + SkinnedMeshRenderer only, so particle/trail/UI renderers (which are
        ///   <c>Renderer</c>s but carry no mesh here) cannot inflate it.
        /// - DISABLED renderers are skipped: an invisible mesh is not hull, and vessels carry
        ///   hidden placeholder geometry (rig-swap leftovers, dummy volumes) that would
        ///   silently size the corridor to something the player cannot see.
        /// - Anything under a <see cref="Skimmer"/> is skipped, INCLUDING INACTIVE ONES.
        ///   A skimmer is a FIELD volume, deliberately far larger than the ship — the shared
        ///   Skimmer prefab is scaled 15× around a 0.5 sphere, and its child
        ///   <c>ForcefieldCrackleOverlay</c> therefore reaches 12.99 units (0.5·√3·15) — so
        ///   counting it would peg a vessel's corridor to the skimmer instead of the hull.
        ///   The <c>includeInactive: true</c> argument is load-bearing and easy to lose:
        ///   <c>GetComponentInParent&lt;T&gt;()</c> defaults to skipping components on
        ///   inactive GameObjects, and a PREFAB ASSET reports <c>activeInHierarchy == false</c>
        ///   for every object in it (it is in no scene) — so the default overload finds
        ///   nothing at all when this runs over assets, and the skimmer silently becomes the
        ///   "hull" for most of the fleet. It also matters in play: a vessel whose skimmer
        ///   object is deactivated would otherwise have its field volume measured as hull.
        /// - Anything under a <see cref="NotVesselHull"/> marker is skipped the same way. A vessel
        ///   may parent to itself things it does not carry rigidly (the Starling's swarm members
        ///   are skinned copies of its model under the vessel, each flying free in world space),
        ///   and such a child is as far from the vessel's origin as it has flown: the Starling
        ///   measured 1,710 world units (Bug Ledger E-b9faca746a). Whatever spawns a subtree like
        ///   that puts the marker on its root.
        /// - A SKINNED mesh measures its <c>localBounds</c> in ROOT-BONE space — the culling
        ///   bounds the renderer actually draws with — never <c>sharedMesh.bounds</c>. The
        ///   bind-pose mesh bounds live in MESH space, and on a rig whose scale is carried by
        ///   the ARMATURE (the Sparrow's armature scales 0.2, with vertex data authored 5×
        ///   larger to match) transforming them by the renderer node alone overstates the
        ///   hull by the full armature factor — a ~5× oversized corridor that made the
        ///   Sparrow's dither read as wrong while the (compact-mesh) Squirrel looked right.
        ///   localBounds + rootBone matches what renders BY CONSTRUCTION: if culling is
        ///   right on screen, this number is right.
        ///
        /// <paramref name="includeHidden"/> also counts the enabled renderers of INACTIVE objects.
        /// It is for a vessel that keeps its hull switched off while it flies (the Starling's
        /// carrier): the hidden hull is still the ship's authored size. The corridor asks for it
        /// only once the hull has stayed hidden past its grace; every other caller leaves it off.
        /// </summary>
        public static float MeasureCircumscribedRadius(Transform vessel, bool includeHidden = false)
        {
            if (vessel == null) return 0f;

            Vector3 origin = vessel.position;
            float maxSqr = 0f;

            foreach (var filter in vessel.GetComponentsInChildren<MeshFilter>(includeHidden))
            {
                if (filter.sharedMesh == null) continue;
                if (!filter.TryGetComponent<MeshRenderer>(out var renderer)) continue; // collider-only mesh
                if (!renderer.enabled) continue;
                if (filter.GetComponentInParent<Skimmer>(true) != null) continue;
                if (filter.GetComponentInParent<NotVesselHull>(true) != null) continue;
                Accumulate(filter.sharedMesh.bounds, filter.transform, origin, ref maxSqr);
            }

            foreach (var skinned in vessel.GetComponentsInChildren<SkinnedMeshRenderer>(includeHidden))
            {
                if (skinned.sharedMesh == null) continue;
                if (!skinned.enabled) continue;
                if (skinned.GetComponentInParent<Skimmer>(true) != null) continue;
                if (skinned.GetComponentInParent<NotVesselHull>(true) != null) continue;
                var space = skinned.rootBone != null ? skinned.rootBone : skinned.transform;
                Accumulate(skinned.localBounds, space, origin, ref maxSqr);
            }

            return Mathf.Sqrt(maxSqr);
        }

        /// <summary>Farthest of a local AABB's 8 corners from <paramref name="origin"/>, in world space.</summary>
        static void Accumulate(Bounds localBounds, Transform space, Vector3 origin, ref float maxSqr)
        {
            Vector3 c = localBounds.center, e = localBounds.extents;
            for (int i = 0; i < 8; i++)
            {
                var corner = new Vector3(
                    c.x + ((i & 1) == 0 ? -e.x : e.x),
                    c.y + ((i & 2) == 0 ? -e.y : e.y),
                    c.z + ((i & 4) == 0 ? -e.z : e.z));
                float sqr = (space.TransformPoint(corner) - origin).sqrMagnitude;
                if (sqr > maxSqr) maxSqr = sqr;
            }
        }

        /// <summary>
        /// Temporarily hold the corridor closed WITHOUT unbinding the vessel. The one
        /// sanctioned caller is <c>CameraManager</c>'s manual replay camera: a broadcast
        /// vantage is not looking at the local ship, so a camera→ship capsule would cut a
        /// hole through unrelated mass. Symmetric — <c>RestoreGameplayCamera</c> lifts it —
        /// and it is a HOLD, not an opt-out: the vessel binding survives it, so nothing has
        /// to remember to re-point the corridor afterwards.
        /// </summary>
        public static void SetSuppressed(bool suppressed) => _suppressed = suppressed;

        /// <summary>True while <see cref="SetSuppressed"/> is holding the corridor closed.</summary>
        public static bool IsSuppressed => _suppressed;

        /// <summary>
        /// Turn the corridor off, but only if <paramref name="target"/> is still the one in
        /// force — so a late teardown from an old vessel cannot cancel a newer one.
        /// </summary>
        public static void ClearTarget(Transform target)
        {
            if (_target == target)
            {
                _target = null;
                _viewShift = Vector3.zero;
                _targetRadius = 0f;
            }
        }

        /// <summary>Unconditional off (scene teardown, returning to a vessel-less camera).</summary>
        public static void ClearTarget()
        {
            _target = null;
            _viewShift = Vector3.zero;
            _targetRadius = 0f;
        }

        /// <summary>Drop the cached config so the next frame re-reads the asset (editor tooling).</summary>
        public static void InvalidateConfig()
        {
            _config = null;
            _configResolved = false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void InstallPublisher()
        {
            _target = null;
            _viewShift = Vector3.zero;
            _targetRadius = 0f;
            _suppressed = false;
            // Shader globals survive play-mode exit in the editor, so a stale corridor from
            // the previous session would fade prisms around a vessel that no longer exists.
            // Publish the off state before anything renders.
            PublishOff();

            // HideInHierarchy (NOT HideAndDontSave — that exempts the object from play-mode-exit
            // cleanup), the same pattern PrismClock's publisher uses.
            var go = new GameObject("[PrismOcclusionCorridor]") { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Publisher>();
        }

        static void PublishOff()
        {
            _viewOverride = false;
            Shader.SetGlobalVector(TargetId, Vector4.zero);
            Shader.SetGlobalVector(ParamsId, Vector4.zero); // x <= 0 is the shader's "off" sentinel
            Shader.SetGlobalFloat(NearRadiusId, 0f);
            _publishedActive = false;
        }

        static void Publish()
        {
            var config = Config;
            if (_suppressed || _target == null || !_target.gameObject.activeInHierarchy || !config.Enabled)
            {
                if (_publishedActive)
                    PublishOff();
                return;
            }

            // The corridor is sized ENTIRELY by the hull measurement now, so a bad measurement
            // is not cosmetic: too small and the ship stays hidden, too large and the world
            // dissolves in front of the player. Both degrade to a sane corridor and scream —
            // never to a silently-absent one, which is the platform law failing quietly.
            // The measurement is taken once, when the vessel is bound, and only enabled renderers on active
            // objects count. A hull still hidden at that moment measured to nothing and the corridor stayed on
            // the fallback guess for the whole flight (the Serpent and the Jacks, both of which have a hull).
            // So an unmeasured hull is measured again until it shows, and only one that stays unmeasurable is
            // reported. A hull that is still hidden when the grace runs out is hidden on purpose (the Starling's
            // carrier is switched off while its swarm flies), so from then on its hidden meshes are measured:
            // the corridor is sized from the ship's authored hull, and the error is kept for a vessel with no
            // hull mesh at all.
            float radius = _targetRadius;
            if (radius <= 0f && Time.unscaledTime >= _nextRemeasureAt)
            {
                _nextRemeasureAt = Time.unscaledTime + RemeasureEverySeconds;
                bool graceOver = Time.unscaledTime - _targetBoundAt >= UnmeasurableGraceSeconds;
                _targetRadius = radius = MeasureCircumscribedRadius(_target, includeHidden: graceOver);
            }
            if (radius <= 0f)
            {
                radius = config.FallbackVesselRadius;
                if (Time.unscaledTime - _targetBoundAt >= UnmeasurableGraceSeconds)
                    PrismOcclusionDiagnostics.WarnUnmeasurableVessel(_target, radius);
            }
            else
            {
                float clamped = Mathf.Clamp(radius, config.MinVesselRadius, config.MaxVesselRadius);
                if (clamped != radius)
                {
                    PrismOcclusionDiagnostics.WarnImplausibleVesselRadius(_target, radius, clamped);
                    radius = clamped;
                }
            }

            var packed = config.PackParams(radius);
            if (packed.x <= 0f)
            {
                if (_publishedActive)
                    PublishOff();
                return;
            }

            Vector3 p = ViewTargetPosition;
            Shader.SetGlobalVector(TargetId, new Vector4(p.x, p.y, p.z, 0f));
            Shader.SetGlobalVector(ParamsId, packed);
            Shader.SetGlobalFloat(NearRadiusId, config.NearRadius(radius));
            _publishedActive = true;
        }

        /// <summary>
        /// LateUpdate so the corridor is published after the vessel has moved and after
        /// Cinemachine has posed the camera for this frame. Ordered LATE for the same reason: the
        /// gameplay camera's portal carry (and so <see cref="ViewTargetPosition"/>) is settled in
        /// that camera's own LateUpdate, and publishing ahead of it would lag a carry by a frame
        /// at each end — one frame of a corridor drawn across the whole arena.
        /// </summary>
        [DefaultExecutionOrder(10000)]
        sealed class Publisher : MonoBehaviour
        {
            static readonly Unity.Profiling.ProfilerMarker s_lateUpdateMarker = new("PrismOcclusionCorridor.LateUpdate");

            void LateUpdate()
            {
                using var stallScope = s_lateUpdateMarker.Auto();
                Publish();
            }
            void OnDisable() => PublishOff();
        }
    }
}
