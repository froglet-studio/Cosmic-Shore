using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Profile's Colour sets page, drawn with the game's own things instead of icons (Shombith, 2026-11-29: "put
    /// actual vessel ark and prisms including danger and other stuff important so the user can see exactly what changes
    /// not 2D icons"). Four pictures, each rendered from a small diorama on a private stage parked far outside every
    /// gameplay camera (the <see cref="HangarVesselStage"/> pattern):
    /// <list type="bullet">
    /// <item><b>The world</b> behind the page: the Ark with its prism hull, three vessels laying prism trails, and loose
    /// prisms of every kind and domain in depth.</item>
    /// <item><b>Prisms</b>: each domain's plain, shielded, super-shielded and danger prism, side by side.</item>
    /// <item><b>Vessels and trails</b>: a hull per domain at the head of its trail.</item>
    /// <item><b>The Ark</b>: the Ark close up on a slow turn, its hull's prisms in every kind.</item>
    /// </list>
    ///
    /// <para><b>Nothing here is painted by hand.</b> Every prism wears its domain's real prism material and every hull its
    /// domain's real ship material (<see cref="ThemeManagerDataContainerSO.TeamMaterialSets"/>), the very materials
    /// <see cref="ThemeManager.PreviewColorSet"/> repaints in place, so the pictures change with the set being browsed
    /// the way the cell does. The Ark's trim is the one colour set through a block; <see cref="Refresh"/> repaints it.</para>
    ///
    /// <para><b>Cost.</b> Built once, the first time the page shows, and parked (inactive) while it does not; one
    /// disabled camera renders the pictures at <see cref="renderRate"/> only while the page shows and is on screen.</para>
    /// </summary>
    public sealed class ColorSetPreviewStage : MonoBehaviour
    {
        [Header("Where each picture goes (each starts switched off: a RawImage with no texture draws white)")]
        [SerializeField] private RawImage worldView;
        [SerializeField] private RawImage prismsView;
        [SerializeField] private RawImage vesselsView;
        [SerializeField] private RawImage arkView;

        [Header("What the pictures show")]
        [Tooltip("Class -> prefab table the hulls are harvested from (Assets/_SO_Assets/Vessel Prefab Container.asset).")]
        [SerializeField] private VesselPrefabContainer prefabs;
        [Tooltip("One hull per domain, in the order Jade, Ruby, Gold, Blue.")]
        [SerializeField] private VesselClassType[] fleet =
            { VesselClassType.Squirrel, VesselClassType.Sparrow, VesselClassType.Dolphin, VesselClassType.Manta };
        [Tooltip("The Ark's model (Assets/_SO_Assets/Toys/ArkRoundModel.asset): the model and its rig table's sockets.")]
        [SerializeField] private ArkModelDefinitionSO arkModel;
        [Tooltip("The domain the Ark's hull is laid in.")]
        [SerializeField] private Domains arkDomain = Domains.Blue;
        [Tooltip("The game's prism mesh (Assets/_Models/Testing/Prism.asset, the trail prisms' mesh).")]
        [SerializeField] private Mesh prismMesh;
        [Tooltip("A loose or racked prism's size: x across, y thick, z long (the Ark's plain hull prism, ArkRound.rig.json).")]
        [SerializeField] private Vector3 prismSize = new(2.1f, 0.8f, 4.7f);
        [Tooltip("A trail prism's size, against a hull of radius 2: x across the trail, y thick, z along it.")]
        [SerializeField] private Vector3 trailPrismSize = new(3f, 0.45f, 1.1f);
        [SerializeField, Min(1)] private int trailLength = 5;
        [Tooltip("Loose prisms in the world, every kind in every domain.")]
        [SerializeField, Min(0)] private int fieldPrisms = 40;
        [SerializeField] private int fieldSeed = 112;

        [Header("Motion")]
        [Tooltip("Degrees per second the Ark turns.")]
        [SerializeField] private float turnDegreesPerSecond = 12f;
        [Tooltip("How far a racked or loose prism rocks about its long axis, in degrees.")]
        [SerializeField] private float rockDegrees = 22f;

        [Header("Cost")]
        [SerializeField, Min(1)] private int renderRate = 20;
        [Tooltip("The longer side of the world picture, in pixels.")]
        [SerializeField, Min(64)] private int worldResolution = 1280;
        [Tooltip("The longer side of a tile's picture, in pixels.")]
        [SerializeField, Min(64)] private int tileResolution = 512;

        static readonly Domains[] DomainOrder = { Domains.Jade, Domains.Ruby, Domains.Gold, Domains.Blue };
        static readonly PrismKind[] KindOrder = { PrismKind.Plain, PrismKind.Shielded, PrismKind.SuperShielded, PrismKind.Danger };
        static readonly Vector3 StageOrigin = new(0f, -140000f, -30000f);
        const float ShotSpacing = 5000f;
        const float FieldOfView = 30f;

        // The world's three lanes, as the board drew them (Rev 112 D): Ruby top left, Gold right, Jade the hero, in
        // diorama units (x right, y up, z away), each from its trail's tail to its hull.
        static readonly (int domain, Vector3 tail, Vector3 head)[] WorldLanes =
        {
            (1, new Vector3(-36f, 13f, 6f), new Vector3(-20f, 16f, 4f)),
            (2, new Vector3(38f, -4f, 2f), new Vector3(26f, 2f, -2f)),
            (0, new Vector3(-34f, -14f, -2f), new Vector3(-6f, 4f, -6f)),
        };

        sealed class Shot
        {
            public RawImage View;
            public RenderTexture Target;
            public Transform Holder;
            public Vector2 HalfExtents;   // what the camera must keep in view, in diorama units
            public float Pitch;
            public int Resolution;
            public bool Turns;
        }

        struct Rocker
        {
            public Transform Prism;
            public Quaternion Rest;
            public float Phase;
        }

        readonly List<Shot> _shots = new();
        readonly List<Rocker> _rockers = new();
        readonly List<Transform> _arks = new();
        readonly List<Mesh> _meshes = new();
        Transform _stage;
        Camera _camera;
        bool _built;
        bool _showing;
        float _nextRender;
        float _turn;

        /// <summary>True while the Colour sets page shows: builds the stage the first time, parks it otherwise.</summary>
        public bool Showing
        {
            get => _showing;
            set
            {
                if (_showing == value) return;
                _showing = value;
                if (value && !_built) Build();
                if (_stage) _stage.gameObject.SetActive(value);
                if (!value) ReleaseTargets();
                _nextRender = 0f;
            }
        }

        /// <summary>The set shown changed (the materials are repainted already): repaint the Ark's trim and draw now.</summary>
        public void Refresh()
        {
            var colours = ThemeManager.LiveOr(null);
            if (colours && colours.TryGetColorSetByDomain(arkDomain, out var set))
                foreach (var ark in _arks)
                    if (ark) ArkModel.PaintHullTrim(ark, colours, set);
            _nextRender = 0f;
        }

        // The screen going away releases the pictures; they are drawn again when it comes back.
        void OnDisable() => ReleaseTargets();

        void OnEnable() => _nextRender = 0f;

        void OnDestroy() => Release();

        void LateUpdate()
        {
            if (!_showing || !_built || !_camera) return;
            float dt = Time.unscaledDeltaTime;
            float t = Time.unscaledTime;
            _turn += turnDegreesPerSecond * dt;
            foreach (var shot in _shots)
                if (shot.Turns && shot.Holder) shot.Holder.localRotation = Quaternion.Euler(0f, 200f + _turn, 0f);
            foreach (var r in _rockers)
                if (r.Prism) r.Prism.localRotation = Quaternion.AngleAxis(rockDegrees * Mathf.Sin(t * 0.7f + r.Phase), Vector3.right) * r.Rest;

            if (t < _nextRender) return;
            _nextRender = t + 1f / Mathf.Max(1, renderRate);
            foreach (var shot in _shots)
                if (shot.View && shot.View.gameObject.activeInHierarchy) Render(shot);
        }

        // ---------------------------------------------------------------------------------------------- building

        void Build()
        {
            var theme = ThemeManager.Data;
            if (!theme || theme.TeamMaterialSets == null || !prismMesh) return;   // no materials yet: the page keeps its sea
            _built = true;
            _stage = new GameObject("ColorSetPreviewStage") { hideFlags = HideFlags.DontSave }.transform;
            _stage.position = StageOrigin;

            int at = 0;
            if (worldView) BuildWorld(NewShot(worldView, at++, worldResolution, pitch: 8f, turns: false), theme);
            if (prismsView) BuildRack(NewShot(prismsView, at++, tileResolution, pitch: 0f, turns: false), theme);
            if (vesselsView) BuildFleet(NewShot(vesselsView, at++, tileResolution, pitch: 6f, turns: false), theme);
            if (arkView)
            {
                var shot = NewShot(arkView, at, tileResolution, pitch: 20f, turns: true);
                var ark = BuildArk(shot.Holder, theme, 10f);
                shot.HalfExtents = new Vector2(10f, 10f);
                if (!ark) shot.View = null;
            }

            var go = new GameObject("ColorSetPreviewCamera") { hideFlags = HideFlags.DontSave };
            go.transform.SetParent(_stage, false);
            _camera = go.AddComponent<Camera>();
            _camera.enabled = false;
            _camera.clearFlags = CameraClearFlags.SolidColor;
            _camera.backgroundColor = new Color(0f, 0f, 0f, 0f);   // the page's sea and glow show through
            _camera.cullingMask = ~LayerMask.GetMask("UI");
            _camera.useOcclusionCulling = false;
            _camera.fieldOfView = FieldOfView;
            // No post-processing: URP's post pass writes alpha = 1 over the whole target (HangarVesselStage, 2026-10-17).
            OffscreenCameraSetup.AdoptGameCameraImage(_camera, postProcessing: false, antiAliasing: false, shadows: false);
            _camera.allowMSAA = false;
            var data = _camera.GetUniversalAdditionalCameraData();
            if (data)
            {
                data.requiresColorOption = CameraOverrideOption.Off;
                data.requiresDepthOption = CameraOverrideOption.Off;
            }
            Refresh();
        }

        Shot NewShot(RawImage view, int index, int resolution, float pitch, bool turns)
        {
            var holder = new GameObject($"Shot{index}").transform;
            holder.SetParent(_stage, false);
            holder.localPosition = new Vector3(index * ShotSpacing, 0f, 0f);
            var shot = new Shot { View = view, Holder = holder, Pitch = pitch, Resolution = resolution, Turns = turns };
            _shots.Add(shot);
            return shot;
        }

        // Prisms: a row per domain (Jade at the top), a column per kind: plain, shielded, super-shielded, danger. Each
        // lies along the row, its face to the camera, and rocks about its long axis so its facets catch the light.
        void BuildRack(Shot shot, ThemeManagerDataContainerSO theme)
        {
            float col = prismSize.z * 1.45f, row = prismSize.x * 1.55f;
            for (int d = 0; d < DomainOrder.Length; d++)
            {
                if (!theme.TeamMaterialSets.TryGetValue(DomainOrder[d], out var set) || !set) continue;
                for (int k = 0; k < KindOrder.Length; k++)
                {
                    var pos = new Vector3((k - 1.5f) * col, (1.5f - d) * row, 0f);
                    var rest = Quaternion.Euler(-60f, 0f, 0f) * Quaternion.Euler(0f, 90f, 0f);
                    var prism = NewPrism(shot.Holder, KindMaterial(set, KindOrder[k]), pos, rest, prismSize);
                    _rockers.Add(new Rocker { Prism = prism, Rest = rest, Phase = d * 0.9f + k * 1.7f });
                }
            }
            shot.HalfExtents = new Vector2(2f * col, 2f * row);
        }

        // Vessels and trails: a cell per domain, its hull at the head of a line of plain prisms, flying up and right.
        void BuildFleet(Shot shot, ThemeManagerDataContainerSO theme)
        {
            const float hullRadius = 2f;
            var dir = new Vector3(Mathf.Cos(18f * Mathf.Deg2Rad), Mathf.Sin(18f * Mathf.Deg2Rad), -0.3f).normalized;
            float step = trailPrismSize.z * 1.5f;
            float span = hullRadius * 2f + step * trailLength;
            float cellW = span * 1.1f, cellH = cellW * 0.5f;
            for (int d = 0; d < DomainOrder.Length; d++)
            {
                var centre = new Vector3(((d % 2) - 0.5f) * cellW, (0.5f - d / 2) * cellH, 0f);
                var head = centre + dir * (span * 0.5f - hullRadius);
                BuildLane(shot.Holder, theme, d, head, dir, hullRadius, trailLength, step);
            }
            shot.HalfExtents = new Vector2(cellW, cellH);
        }

        // The world: the Ark, three vessels laying trails along the board's lanes, and loose prisms in depth.
        void BuildWorld(Shot shot, ThemeManagerDataContainerSO theme)
        {
            var arkHolder = new GameObject("Ark").transform;
            arkHolder.SetParent(shot.Holder, false);
            arkHolder.localPosition = new Vector3(18f, 6f, 14f);
            arkHolder.localRotation = Quaternion.Euler(-6f, 235f, 4f);
            BuildArk(arkHolder, theme, 15f);

            foreach (var (domain, tail, head) in WorldLanes)
            {
                var dir = (head - tail).normalized;
                float step = trailPrismSize.z * 1.5f;
                int count = Mathf.Max(1, Mathf.RoundToInt((head - tail).magnitude / step));
                BuildLane(shot.Holder, theme, domain, head, dir, 2.4f, count, step);
            }

            var rng = new System.Random(fieldSeed);
            for (int i = 0; i < fieldPrisms; i++)
            {
                var domain = DomainOrder[i % DomainOrder.Length];
                var kind = KindOrder[(i / DomainOrder.Length) % KindOrder.Length];
                if (!theme.TeamMaterialSets.TryGetValue(domain, out var set) || !set) continue;
                var pos = new Vector3(Lerp(rng, -44f, 44f), Lerp(rng, -20f, 22f), Lerp(rng, -12f, 30f));
                var rest = Quaternion.Euler(Lerp(rng, -80f, 80f), Lerp(rng, 0f, 360f), Lerp(rng, -40f, 40f));
                float size = Lerp(rng, 0.7f, 1.3f);
                var prism = NewPrism(shot.Holder, KindMaterial(set, kind), pos, rest, prismSize * size);
                _rockers.Add(new Rocker { Prism = prism, Rest = rest, Phase = i * 0.61f });
            }
            shot.HalfExtents = new Vector2(40f, 20.7f);
        }

        static float Lerp(System.Random rng, float a, float b) => a + (float)rng.NextDouble() * (b - a);

        // A hull of `domains[d]`'s fleet class at `head`, nose along `dir`, with `count` trail prisms behind it.
        void BuildLane(Transform parent, ThemeManagerDataContainerSO theme, int d, Vector3 head, Vector3 dir,
            float hullRadius, int count, float step)
        {
            if (!theme.TeamMaterialSets.TryGetValue(DomainOrder[d], out var set) || !set) return;
            var heading = Quaternion.LookRotation(dir, Vector3.up);
            var cls = d < fleet.Length ? fleet[d] : VesselClassType.Any;
            if (prefabs && prefabs.TryGetShipPrefab(cls, out Transform prefab, reportMissing: false)
                && VesselModelBuilder.TryBuildLive(prefab, hullRadius, set.ShipMaterial, out var hull))
            {
                hull.transform.SetParent(parent, false);
                hull.transform.localPosition = head;
                hull.transform.localRotation = heading;
            }
            float scale = hullRadius / 2f;
            for (int j = 0; j < count; j++)
            {
                var pos = head - dir * (hullRadius * 1.2f + step * scale * j);
                NewPrism(parent, set.BlockMaterial, pos, heading, trailPrismSize * scale);
            }
        }

        // The Ark: its model, its Domain slot in the domain's ship material, and one prism per socket of its rig table
        // in the socket's kind - combined into one mesh per kind - fitted to `radius` and centred on `parent`.
        Transform BuildArk(Transform parent, ThemeManagerDataContainerSO theme, float radius)
        {
            if (!arkModel || !arkModel.Model || !theme.TeamMaterialSets.TryGetValue(arkDomain, out var set) || !set)
                return null;
            var content = new GameObject("ArkContent").transform;
            content.SetParent(parent, false);
            var model = Instantiate(arkModel.Model, content, false);
            model.name = "ArkModel";
            model.transform.localPosition = Vector3.zero;
            model.transform.localScale *= arkModel.Scale;
            foreach (var renderer in model.GetComponentsInChildren<Renderer>(true))
            {
                theme.PaintDomainPlaceholders(renderer, arkDomain);
                renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                renderer.receiveShadows = false;
            }
            foreach (var animator in model.GetComponentsInChildren<Animator>(true)) animator.enabled = false;

            var lays = ArkModel.SocketLays(arkModel, arkDomain);
            if (lays != null)
            {
                var byKind = new Dictionary<PrismKind, List<CombineInstance>>();
                foreach (var lay in lays)
                {
                    if (!byKind.TryGetValue(lay.Kind, out var list)) byKind[lay.Kind] = list = new List<CombineInstance>();
                    list.Add(new CombineInstance
                    {
                        mesh = prismMesh,
                        transform = Matrix4x4.TRS(lay.Point.Position, lay.Point.Rotation, lay.Point.Scale),
                    });
                }
                foreach (var pair in byKind)
                {
                    var mesh = new Mesh { name = $"ArkHull{pair.Key}", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
                    mesh.CombineMeshes(pair.Value.ToArray(), true, true);
                    _meshes.Add(mesh);
                    var go = new GameObject($"Hull{pair.Key}");
                    go.transform.SetParent(content, false);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    Dress(go.AddComponent<MeshRenderer>(), KindMaterial(set, pair.Key));
                }
            }

            Fit(parent, content, radius);
            _arks.Add(content);
            return content;
        }

        // Centres `content` on `holder` and scales the holder so the content's bounds fit `radius`.
        static void Fit(Transform holder, Transform content, float radius)
        {
            var renderers = content.GetComponentsInChildren<Renderer>(true);
            if (renderers.Length == 0) return;
            var bounds = renderers[0].bounds;
            for (int i = 1; i < renderers.Length; i++) bounds.Encapsulate(renderers[i].bounds);
            float extent = bounds.extents.magnitude;
            if (extent < 1e-4f) return;
            content.localPosition -= holder.InverseTransformPoint(bounds.center);
            holder.localScale *= radius / extent;
        }

        Transform NewPrism(Transform parent, Material material, Vector3 position, Quaternion rotation, Vector3 size)
        {
            var go = new GameObject("Prism");
            go.transform.SetParent(parent, false);
            go.transform.SetLocalPositionAndRotation(position, rotation);
            go.transform.localScale = size;
            go.AddComponent<MeshFilter>().sharedMesh = prismMesh;
            Dress(go.AddComponent<MeshRenderer>(), material);
            return go.transform;
        }

        static void Dress(MeshRenderer renderer, Material material)
        {
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
        }

        /// <summary>The domain material a prism of <paramref name="kind"/> wears, as its state manager sets it.</summary>
        public static Material KindMaterial(SO_MaterialSet set, PrismKind kind) => kind switch
        {
            PrismKind.Danger => set.DangerousBlockMaterial,
            PrismKind.Shielded => set.ShieldedBlockMaterial,
            PrismKind.SuperShielded => set.SuperShieldedBlockMaterial,
            _ => set.BlockMaterial,
        };

        // ---------------------------------------------------------------------------------------------- rendering

        void Render(Shot shot)
        {
            if (!shot.View || !shot.Holder || !OnScreen(shot.View.rectTransform)) return;
            var size = TargetSize(shot.View.rectTransform, shot.Resolution);
            if (shot.Target && (shot.Target.width != size.x || shot.Target.height != size.y)) ReleaseTarget(shot);
            if (!shot.Target)
            {
                shot.Target = new RenderTexture(size.x, size.y, 16) { name = "ColorSetPreview", antiAliasing = 1 };
                shot.Target.Create();
                shot.View.texture = shot.Target;
            }
            float aspect = (float)size.x / size.y;
            float tan = Mathf.Tan(FieldOfView * 0.5f * Mathf.Deg2Rad);
            float distance = Mathf.Max(shot.HalfExtents.y / tan, shot.HalfExtents.x / (tan * aspect)) * 1.08f;
            var centre = shot.Holder.position;
            var view = Quaternion.Euler(shot.Pitch, 0f, 0f);
            _camera.transform.SetPositionAndRotation(centre - view * Vector3.forward * distance, view);
            _camera.nearClipPlane = Mathf.Max(0.05f, distance * 0.05f);
            _camera.farClipPlane = distance * 3f;
            _camera.aspect = aspect;
            _camera.targetTexture = shot.Target;
            _camera.Render();
            _camera.targetTexture = null;
            if (!shot.View.enabled) shot.View.enabled = true;
        }

        static Vector2Int TargetSize(RectTransform rt, int resolution)
        {
            var r = rt.rect;
            float w = r.width > 1f ? r.width : 1f, h = r.height > 1f ? r.height : 1f;
            float k = resolution / Mathf.Max(w, h);
            return new Vector2Int(Mathf.Max(64, Mathf.RoundToInt(w * k)), Mathf.Max(64, Mathf.RoundToInt(h * k)));
        }

        static readonly Vector3[] s_corners = new Vector3[4];

        // The menu's screens stay active beside each other in the strip: no render for a page slid off the screen.
        static bool OnScreen(RectTransform rt)
        {
            var canvas = rt.GetComponentInParent<Canvas>();
            var cam = canvas && canvas.renderMode != RenderMode.ScreenSpaceOverlay ? canvas.worldCamera : null;
            rt.GetWorldCorners(s_corners);
            var min = RectTransformUtility.WorldToScreenPoint(cam, s_corners[0]);
            var max = RectTransformUtility.WorldToScreenPoint(cam, s_corners[2]);
            return max.x > 0f && min.x < Screen.width && max.y > 0f && min.y < Screen.height;
        }

        void ReleaseTargets()
        {
            foreach (var shot in _shots) ReleaseTarget(shot);
        }

        static void ReleaseTarget(Shot shot)
        {
            if (shot.View)
            {
                shot.View.texture = null;
                shot.View.enabled = false;
            }
            if (!shot.Target) return;
            shot.Target.Release();
            Destroy(shot.Target);
            shot.Target = null;
        }

        void Release()
        {
            ReleaseTargets();
            _shots.Clear();
            _rockers.Clear();
            _arks.Clear();
            foreach (var mesh in _meshes) if (mesh) Destroy(mesh);
            _meshes.Clear();
            if (_stage) Destroy(_stage.gameObject);
            _stage = null;
            _camera = null;
            _built = false;
        }
    }
}
