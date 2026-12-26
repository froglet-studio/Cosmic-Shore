using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The LENS LITE look of horizon holes (Docs/BLACK_HOLE.md §5.5, <see cref="HoleLook.LensLite"/>, Yash 2026-12-13): the
    /// Vessel Studio's lens (a black shadow at <see cref="BlackHoleConfigSO.ShadowSize"/> horizons, a thin photon ring, the
    /// scene behind bent into an Einstein ring; a white hole's white-hot core) at close to the Mobile look's price, and the
    /// view itself bending while the camera flies through a hole's reach.
    /// <list type="bullet">
    /// <item>One camera-facing quad per hole (<c>BlackHoleLensLite.shader</c>), sized in its vertex stage to the lens's reach
    /// on screen, drawn with <see cref="Graphics.RenderMesh"/> for each game camera that sees it; full screen only while the
    /// camera is inside the reach.</item>
    /// <item>The scene it bends is URP's half-resolution opaque copy, switched on (<see cref="ColorSupport"/>) only for the
    /// cameras a hole's reach is in, and off again when none is. No depth texture: the quad sits at the hole's depth, so
    /// what is in front of the hole is not bent.</item>
    /// <item>The holes go to the shader as a world-space bank (the nearest <see cref="MaxHoles"/> to the view camera), so
    /// every camera works its own angles out and overlapping lenses agree.</item>
    /// </list>
    /// Smooth wells (the Thresher's, the Angler's) keep <see cref="BlackHoleGlow"/>; so do the waves. Photons only: nothing
    /// here is read by physics. Driven once a frame by <see cref="BlackHoleRegistry"/>.
    /// </summary>
    public static class BlackHoleLensLite
    {
        /// <summary><c>Resources/BlackHoleLensLite.mat</c> (shader <c>CosmicShore/BlackHoleLensLite</c>).</summary>
        public const string MaterialResourcePath = "BlackHoleLensLite";

        /// <summary>Holes in the bank, the nearest first. Mirrors <c>BH_LITE_MAX_HOLES</c> in the shader.</summary>
        public const int MaxHoles = 4;

        /// <summary>The studio's cap on the Einstein angle (rad): <see cref="BlackHoleLens.ScreenWell"/>'s 1.2.</summary>
        public const float EinsteinCap = 1.2f;

        static readonly int HoleId = Shader.PropertyToID("_BHLiteHole");
        static readonly int KindId = Shader.PropertyToID("_BHLiteKind");
        static readonly int TintId = Shader.PropertyToID("_BHLiteTint");
        static readonly int LookId = Shader.PropertyToID("_BHLiteLook");
        static readonly int Look2Id = Shader.PropertyToID("_BHLiteLook2");
        static readonly int Look3Id = Shader.PropertyToID("_BHLiteLook3");
        static readonly int RingColourId = Shader.PropertyToID("_BHLiteRingColour");
        static readonly int CoreColourId = Shader.PropertyToID("_BHLiteCoreColour");
        static readonly int IndexId = Shader.PropertyToID("_BHLiteIndex");
        static readonly int SoloId = Shader.PropertyToID("_BHLiteSolo");

        static readonly ProfilerMarker s_publishMarker = new("BlackHole.LensLite");

        static readonly Vector4[] s_hole = new Vector4[MaxHoles];
        static readonly Vector4[] s_kind = new Vector4[MaxHoles];
        static readonly Vector4[] s_tint = new Vector4[MaxHoles];
        static readonly Bounds[] s_bounds = new Bounds[MaxHoles];
        static readonly MaterialPropertyBlock[] s_blocks = new MaterialPropertyBlock[MaxHoles];

        static readonly BlackHoleLens.Well[] s_wells = new BlackHoleLens.Well[32];
        static readonly float[] s_distance = new float[32];
        static readonly int[] s_order = new int[32];

        static Material s_material;
        static bool s_resolved;
        static Mesh s_quad;

        /// <summary>
        /// The shared material, or null (one warning) when it is missing or its shader cannot run here — horizon holes then
        /// draw with the Mobile glow, never invisible and never magenta.
        /// </summary>
        public static Material SharedMaterial
        {
            get
            {
                if (s_resolved) return s_material;
                s_resolved = true;
                var material = Resources.Load<Material>(MaterialResourcePath);
                string reason = material == null ? $"Resources/{MaterialResourcePath}.mat is missing"
                    : material.shader == null || !material.shader.isSupported ? "its shader is not supported on this device" : null;
                if (reason != null)
                    CSDebug.LogWarning($"[BlackHole] The lens lite cannot draw: {reason}. Holes draw with the mobile glow.");
                else s_material = material;
                WorldColorTrace.Paint(s_material);   // loaded after the scene's repaint: born in the worn colour set
                return s_material;
            }
        }

        /// <summary>True when horizon holes draw with this (the LensLite look, the drawn look on, the material usable).</summary>
        public static bool Active(BlackHoleConfigSO config) =>
            config != null && config.Look == HoleLook.LensLite && config.LensEnabled && SharedMaterial != null;

        /// <summary>A unit quad, corners (±1, ±1, 0): the vertex stage places it. Built once.</summary>
        public static Mesh Quad()
        {
            if (s_quad != null) return s_quad;
            s_quad = new Mesh
            {
                name = "BlackHoleLensLiteQuad",
                vertices = new[] { new Vector3(-1f, -1f, 0f), new Vector3(1f, -1f, 0f), new Vector3(1f, 1f, 0f), new Vector3(-1f, 1f, 0f) },
                triangles = new[] { 0, 1, 2, 0, 2, 3 },
                hideFlags = HideFlags.DontSave,
            };
            s_quad.bounds = new Bounds(Vector3.zero, Vector3.one * 2f);
            return s_quad;
        }

        /// <summary>
        /// The lens's world reach round a hole of eased horizon <paramref name="radius"/>: <see cref="BlackHoleConfigSO.LensRadiusMultiplier"/>
        /// horizons (the studio's bhLensReach). Inside it the camera's view bends (the quad goes full screen).
        /// </summary>
        public static float ReachRadius(float radius, BlackHoleConfigSO config) => config.LensRadiusMultiplier * radius;

        /// <summary>
        /// The angular reach R = 2·atan(½·reach / D) (rad): reach / D far away, so it matches the studio's
        /// atan(reach·r_s / D) there, and π as the camera reaches the centre, so the whole view is bent.
        /// The shader's <c>LensCosReach</c> is its cosine.
        /// </summary>
        public static float AngularReach(float reachRadius, float distance) =>
            2f * Mathf.Atan(0.5f * reachRadius / Mathf.Max(distance, 1e-4f));

        /// <summary>
        /// How far (rad) a ray passing at angle <paramref name="theta"/> from a hole is turned toward it: θ_E² / max(θ, shadow) × the
        /// fade, θ_E = min(<see cref="EinsteinCap"/>, √(2 r_s / D)). The shader's step, for the tests; the largest bend is
        /// at the shadow's edge: ≈ 2 / <see cref="BlackHoleConfigSO.ShadowSize"/> rad far away and under a radian with the
        /// camera inside the hole, so the view bends hard but never folds.
        /// </summary>
        public static float Bend(float theta, float horizon, float distance, float lensStrength, float shadowSize,
            float reachMultiplier, float fadeStart)
        {
            float d = Mathf.Max(distance, 1e-4f);
            float shadow = Mathf.Asin(Mathf.Min(0.999f, shadowSize * horizon / d));
            float reach = AngularReach(reachMultiplier * horizon, d);
            if (theta >= reach) return 0f;
            float fade = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(fadeStart * reach, reach, theta));
            float einstein = Mathf.Min(EinsteinCap, Mathf.Sqrt(2f * horizon / d));
            return einstein * einstein * Mathf.Max(0f, lensStrength) / Mathf.Max(theta, shadow) * fade;
        }

        /// <summary>
        /// The near fade: how much of the shadow, ring and white core show at camera distance <paramref name="distance"/>
        /// from a hole whose shadow (core) is <paramref name="shadowRadius"/> world units. 1 far away; 0 once the camera is
        /// within <see cref="BlackHoleConfigSO.LiteNearFade"/>.x shadow radii, so flying through never blacks the screen out.
        /// </summary>
        public static float NearVisibility(float distance, float shadowRadius, Vector2 nearFade)
        {
            float t = Mathf.InverseLerp(nearFade.x, Mathf.Max(nearFade.x + 0.01f, nearFade.y), distance / Mathf.Max(shadowRadius, 1e-4f));
            return t * t * (3f - 2f * t);
        }

        // ---------------- The registry's per-frame draw ----------------

        /// <summary>
        /// Publishes the bank and draws every horizon hole's quad in each game camera that sees its reach. Returns false
        /// (drawing nothing, the copy released) when the look is off or no hole is live, so the caller draws the glow.
        /// </summary>
        public static bool DrawHoles(IReadOnlyList<BlackHole> holes, BlackHoleConfigSO config)
        {
            using var marker = s_publishMarker.Auto();
            if (!Active(config))
            {
                ColorSupport.ReleaseAll();
                return false;
            }

            var view = BlackHoleLens.ViewCamera();
            var eye = view != null ? view.transform.position : Vector3.zero;
            int candidates = 0;
            for (int i = 0; i < holes.Count && candidates < s_wells.Length; i++)
            {
                var h = holes[i];
                if (h == null || !h.isActiveAndEnabled || h.IsSmooth) continue;
                if (!BlackHoleLens.FromHole(h, config, out var well)) continue;
                s_wells[candidates] = well;
                s_distance[candidates] = (well.Position - eye).sqrMagnitude;
                s_order[candidates] = candidates;
                candidates++;
            }
            // nearest first (insertion sort: a handful of holes)
            for (int i = 1; i < candidates; i++)
            {
                int k = s_order[i], j = i - 1;
                while (j >= 0 && s_distance[s_order[j]] > s_distance[k]) { s_order[j + 1] = s_order[j]; j--; }
                s_order[j + 1] = k;
            }

            int count = Mathf.Min(candidates, MaxHoles);
            for (int i = 0; i < MaxHoles; i++)
            {
                if (i >= count) { s_hole[i] = s_kind[i] = s_tint[i] = Vector4.zero; continue; }
                ref var w = ref s_wells[s_order[i]];
                s_hole[i] = new Vector4(w.Position.x, w.Position.y, w.Position.z, w.Radius);
                s_kind[i] = new Vector4(w.Kind, w.LensStrength, 0f, 1f);
                s_tint[i] = new Vector4(w.Tint.r, w.Tint.g, w.Tint.b, Mathf.Clamp01(w.TintAmount));
                // the reach sphere, a little wider: the camera may still move after this LateUpdate
                s_bounds[i] = new Bounds(w.Position, Vector3.one * (2.5f * ReachRadius(w.Radius, config)));
            }

            if (count == 0)
            {
                ColorSupport.ReleaseAll();
                return true;
            }

            Shader.SetGlobalVectorArray(HoleId, s_hole);
            Shader.SetGlobalVectorArray(KindId, s_kind);
            Shader.SetGlobalVectorArray(TintId, s_tint);
            // the Studio lens's shape numbers, with this look's own ring glow (faint: the hole is black, but findable in empty space)
            var look = BlackHoleLens.Look(config);
            look.z = config.LiteRingGlow;
            Shader.SetGlobalVector(LookId, look);
            Shader.SetGlobalVector(Look2Id, new Vector4(Mathf.Min(0.99f, config.LensFadeStart), config.WhiteCoreBrightness,
                config.WhiteCoreSkyMix, config.LensRadiusMultiplier));
            var nearFade = config.LiteNearFade;
            Shader.SetGlobalVector(Look3Id, new Vector4(nearFade.x, nearFade.y, EinsteinCap, count));
            // the worn colour set's ring and core, as the glow takes them (every colour comes from the colour set)
            Shader.SetGlobalColor(RingColourId, ColorTrace.Retrace(ColorTrace.World, BlackHoleGlow.RingColour));
            Shader.SetGlobalColor(CoreColourId, ColorTrace.Retrace(ColorTrace.World, BlackHoleGlow.WhiteCoreColour));

            ColorSupport.BeginFrame();
            var material = SharedMaterial;
            var quad = Quad();
            int cameraCount = ColorSupport.GameCameras(out var cameras);
            for (int c = 0; c < cameraCount; c++)
            {
                var cam = cameras[c];
                if (!ColorSupport.SeesAny(cam, s_bounds, count)) continue;
                ColorSupport.Need(cam);
                // Inside a hole's reach its quad covers the whole screen and every pixel sums every hole in the bank, so that
                // one quad is the whole lens: the others would only redraw the same pixels.
                int only = InsideReach(cam.transform.position, count, config);
                for (int i = 0; i < count; i++)
                {
                    if (only >= 0 ? i != only : !ColorSupport.Sees(i)) continue;
                    var block = s_blocks[i] ??= new MaterialPropertyBlock();
                    block.SetFloat(IndexId, i);
                    // outside every reach each visible hole has a quad, and each pixel is drawn by one of them only (the
                    // shader's owner rule); inside a reach this quad is the only one, so it draws every pixel
                    block.SetFloat(SoloId, only >= 0 ? 1f : 0f);
                    var rp = new RenderParams(material)
                    {
                        camera = cam,
                        matProps = block,
                        worldBounds = s_bounds[i],
                        shadowCastingMode = ShadowCastingMode.Off,
                        receiveShadows = false,
                        layer = 0,
                    };
                    Graphics.RenderMesh(rp, quad, 0, Matrix4x4.identity);
                }
            }
            ColorSupport.EndFrame();
            return true;
        }

        /// <summary>The nearest bank hole whose reach holds <paramref name="eye"/> (the bank is nearest first), else -1.</summary>
        static int InsideReach(Vector3 eye, int count, BlackHoleConfigSO config)
        {
            for (int i = 0; i < count; i++)
            {
                var h = s_hole[i];
                float reach = ReachRadius(h.w, config);
                if ((new Vector3(h.x, h.y, h.z) - eye).sqrMagnitude < reach * reach) return i;
            }
            return -1;
        }

        /// <summary>
        /// Keeps URP's opaque copy and depth texture on for the game cameras a hole's reach is in this frame, and restores each camera's own
        /// setting the frame it no longer is. Owner-restores-only: it never clears a value it did not set. Base cameras that
        /// draw to the screen only (a preview camera rendering to a texture keeps its own setting and draws no lens).
        /// </summary>
        internal static class ColorSupport
        {
            // each patched camera's own opaque-copy setting; its depth texture is a BlackHoleLens.DepthClaims claim,
            // shared with the full lens's CameraSupport so neither restores depth under the other
            static readonly Dictionary<Camera, CameraOverrideOption> s_patched = new();
            static readonly HashSet<Camera> s_needed = new();
            static readonly List<Camera> s_release = new();
            static readonly Plane[] s_planes = new Plane[6];
            static readonly bool[] s_sees = new bool[MaxHoles];
            static Camera[] s_buffer = new Camera[8];

            internal static int GameCameras(out Camera[] cameras)
            {
                if (s_buffer.Length < Camera.allCamerasCount) s_buffer = new Camera[Mathf.NextPowerOfTwo(Camera.allCamerasCount)];
                int n = Camera.GetAllCameras(s_buffer);
                int kept = 0;
                for (int i = 0; i < n; i++)
                {
                    var cam = s_buffer[i];
                    s_buffer[i] = null;
                    if (cam == null || cam.cameraType != CameraType.Game || cam.targetTexture != null) continue;
                    var data = cam.GetUniversalAdditionalCameraData();
                    if (data == null || data.renderType != CameraRenderType.Base) continue;
                    s_buffer[kept++] = cam;
                }
                cameras = s_buffer;
                return kept;
            }

            /// <summary>Which of the first <paramref name="count"/> reach spheres <paramref name="cam"/>'s frustum holds (read by <see cref="Sees"/>).</summary>
            internal static bool SeesAny(Camera cam, Bounds[] bounds, int count)
            {
                GeometryUtility.CalculateFrustumPlanes(cam, s_planes);
                bool any = false;
                for (int i = 0; i < count; i++)
                {
                    // the camera inside the reach: the whole view bends, whatever the frustum test says
                    s_sees[i] = bounds[i].Contains(cam.transform.position) || GeometryUtility.TestPlanesAABB(s_planes, bounds[i]);
                    any |= s_sees[i];
                }
                return any;
            }

            internal static bool Sees(int index) => s_sees[index];

            internal static void BeginFrame() => s_needed.Clear();

            internal static void Need(Camera cam)
            {
                s_needed.Add(cam);
                if (s_patched.ContainsKey(cam)) return;
                var data = cam.GetUniversalAdditionalCameraData();
                if (data == null) return;
                s_patched[cam] = data.requiresColorOption;
                data.requiresColorOption = CameraOverrideOption.On;
                // the depth texture: what is in front of a hole is never bent, and a bent ray never picks it up
                BlackHoleLens.DepthClaims.Claim(cam, data);
            }

            internal static void EndFrame()
            {
                foreach (var kv in s_patched)
                    if (kv.Key == null || !s_needed.Contains(kv.Key)) s_release.Add(kv.Key);
                foreach (var cam in s_release) Restore(cam);
                s_release.Clear();
            }

            internal static void ReleaseAll()
            {
                if (s_patched.Count == 0) return;
                foreach (var kv in s_patched) s_release.Add(kv.Key);
                foreach (var cam in s_release) Restore(cam);
                s_release.Clear();
            }

            static void Restore(Camera cam)
            {
                if (!s_patched.TryGetValue(cam, out var colour)) return;
                if (cam != null && cam.TryGetComponent<UniversalAdditionalCameraData>(out var data))
                    data.requiresColorOption = colour;
                BlackHoleLens.DepthClaims.Release(cam);
                s_patched.Remove(cam);
            }

            /// <summary>Play-mode (re)entry: forget the previous session's cameras (they are gone).</summary>
            internal static void ResetOnLoad()
            {
                s_patched.Clear();
                s_needed.Clear();
                s_release.Clear();
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            ColorSupport.ResetOnLoad();
            s_resolved = false;
            s_material = null;
        }
    }
}
