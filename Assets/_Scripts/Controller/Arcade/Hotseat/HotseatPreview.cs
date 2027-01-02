using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat on its card (HOTSEAT.md). Untouched, the card plays the game in small: the nucleus travels its loop past the
    /// obstacles, three ships weave in and out of it, and it turns the colour of whichever is inside and closest to the white
    /// Cacti. Tapped, the player flies the real nucleus and obstacles and scores a point a second inside.
    /// </summary>
    public sealed class HotseatPreview : MonoBehaviour, IModePreviewStage
    {
        static readonly Domains[] Colours = { Domains.Jade, Domains.Ruby, Domains.Gold };
        const int TrailPoints = 28;

        [SerializeField] HotseatSettingsSO settings;
        [SerializeField] GameDataSO gameData;
        [SerializeField] VesselPrefabContainer vessels;
        [SerializeField] GameObject nucleusPrefab;
        [SerializeField] Material trailMaterial;

        [Header("The model (the card before it is tapped)")]
        [Tooltip("How much of the card the nucleus fills (1: to its edges).")]
        [SerializeField, Range(0.1f, 1f)] float nucleusShare = 0.85f;
        [Tooltip("How much brighter than in the game the nucleus glows, so its thin lines read at a card's size.")]
        [SerializeField, Min(0.1f)] float cardGlow = 2f;
        [Tooltip("Which loop it shows. The match rolls a new one every time.")]
        [SerializeField] int seed = 7;
        [Tooltip("The three ships, in Jade, Ruby and Gold.")]
        [SerializeField] VesselClassType[] ships = { VesselClassType.Sparrow, VesselClassType.Scarab, VesselClassType.Grizzly };
        [Tooltip("Seconds the nucleus takes round the loop.")]
        [SerializeField, Min(1f)] float lapSeconds = 30f;
        [Tooltip("Seconds between a ship's dives to the centre. The three take turns.")]
        [SerializeField, Min(1f)] float diveSeconds = 9f;
        [Tooltip("How big a ship is drawn, as a share of the nucleus's radius. Far bigger than in the game, so it reads on a card.")]
        [SerializeField, Range(0.02f, 1f)] float shipSize = 0.24f;
        [Tooltip("How many times its size in the game the Cacti is drawn.")]
        [SerializeField, Min(0.1f)] float cactusSize = 4f;
        [SerializeField, Range(0, 60)] int obstacles = 60;
        [SerializeField, Min(0.05f)] float trailSeconds = 1.6f;

        HotseatScenery _scenery;
        HotseatCourse _course;

        // The model.
        Transform _model, _modelNucleus;
        Renderer[] _nucleusLook;
        MaterialPropertyBlock _block;
        readonly Transform[] _ships = new Transform[3];
        readonly LineRenderer[] _trails = new LineRenderer[3];
        readonly Vector3[] _trail = new Vector3[TrailPoints];
        Color _shown = Color.white;
        float _clock;

        // The flight.
        Cell _cell;
        Domains _holder = Domains.Blue;
        float _travelled, _untilLook, _held;

        public int Score { get; private set; }

        SO_ColorSet WornColours => gameData && gameData.ThemeManagerData ? gameData.ThemeManagerData.ColorSet : null;

        // ── The model ─────────────────────────────────────────────────────

        public void ShowModel(float radius)
        {
            _course = new HotseatCourse(seed, settings.pathReach, obstacles, settings.obstacleScatter, settings.obstacleScatter, 0f);

            // The card follows the nucleus: it stays in the middle and the walls go by.
            float size = radius * nucleusShare / settings.nucleusRadius;
            _model = new GameObject("HotseatModel").transform;
            _model.SetParent(transform, false);
            _model.localScale = Vector3.one * size;

            var theme = gameData ? gameData.ThemeManagerData : null;
            var sets = theme ? theme.TeamMaterialSets : null;
            if (sets != null && sets.TryGetValue(Domains.Blue, out var neutral) && neutral)
            {
                var look = settings.obstacleKind == PrismKind.Danger ? neutral.DangerousBlockMaterial : neutral.BlockMaterial;
                foreach (var block in _course.Blocks)
                    if (ClearOfTheNucleus(block.Centre)) HotseatScenery.AddPart(_model, new SpawnPoint(block.Position, block.Rotation, block.Scale), settings.cactusBlock, look);
            }

            _modelNucleus = Instantiate(nucleusPrefab, _model).transform;
            _modelNucleus.localPosition = Vector3.zero;
            _nucleusLook = _modelNucleus.GetComponentsInChildren<Renderer>();
            var extents = _nucleusLook[0].bounds.extents;
            _modelNucleus.localScale *= settings.nucleusRadius * size / Mathf.Max(extents.x, Mathf.Max(extents.y, extents.z));
            _block = new MaterialPropertyBlock();

            _scenery = new HotseatScenery(settings);
            _scenery.PlantCactus(_model);
            if (_scenery.Cactus) _scenery.Cactus.localScale *= cactusSize;

            for (int i = 0; i < Colours.Length; i++)
            {
                Material paint = sets != null && sets.TryGetValue(Colours[i], out var set) && set ? set.ShipMaterial : null;
                var colour = Signal(Colours[i]);
                var ship = new GameObject(ships[i].ToString()).transform;
                ship.SetParent(_model, false);
                if (vessels.TryGetShipPrefab(ships[i], out var prefab, reportMissing: false) &&
                    VesselModelBuilder.TryBuildLive(prefab, settings.nucleusRadius * shipSize, paint, out var hull))
                {
                    hull.transform.SetParent(ship, false);
                    VesselVisionShading.StampDisplayModel(hull.transform, colour);
                }
                _ships[i] = ship;

                var line = new GameObject("Trail").AddComponent<LineRenderer>();
                line.transform.SetParent(_model, false);
                line.sharedMaterial = trailMaterial;
                line.positionCount = TrailPoints;
                line.startWidth = settings.nucleusRadius * shipSize * 0.7f * size;   // world units: a line ignores its parent's size
                line.endWidth = 0f;
                line.startColor = Color.white;                                     // the trail shader reads alpha as the place along it
                line.endColor = new Color(1f, 1f, 1f, 0f);
                line.textureMode = LineTextureMode.Stretch;
                line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var tint = new MaterialPropertyBlock();
                tint.SetColor("_Color", colour);
                line.SetPropertyBlock(tint);
                _trails[i] = line;
            }
            TickModel(0f);
        }

        void TickModel(float dt)
        {
            _clock += dt;
            _modelNucleus.localPosition = NucleusAt(_clock);
            _model.localPosition = -_modelNucleus.localPosition * _model.localScale.x;
            if (_scenery.Cactus) _scenery.Cactus.localPosition = _modelNucleus.localPosition;

            int first = -1;
            float nearest = settings.nucleusRadius;
            for (int i = 0; i < _ships.Length; i++)
            {
                var at = ShipAt(i, _clock);
                _ships[i].localPosition = at;
                var heading = at - ShipAt(i, _clock - 0.05f);
                if (heading.sqrMagnitude > 1e-4f) _ships[i].localRotation = Quaternion.LookRotation(heading, Vector3.up);
                for (int k = 0; k < TrailPoints; k++)
                    _trail[k] = _model.TransformPoint(ShipAt(i, _clock - trailSeconds * k / (TrailPoints - 1)));
                _trails[i].SetPositions(_trail);

                float away = Vector3.Distance(at, _modelNucleus.localPosition);
                if (away >= nearest) continue;
                nearest = away;
                first = i;
            }

            _shown = Color.Lerp(_shown, first < 0 ? Color.white : Signal(Colours[first]), 1f - Mathf.Exp(-dt / settings.colourEaseSeconds));
            foreach (var look in _nucleusLook)
            {
                NucleusControlTint.Wear(look, _block, _shown, cardGlow * (first < 0 ? settings.freeGlow : settings.heldGlow));
                NucleusControlTint.TellCentre(look, _block, _modelNucleus.position);
            }
        }

        /// <summary>False for an obstacle the nucleus would pass over, which would hide what goes on inside it.</summary>
        bool ClearOfTheNucleus(Vector3 obstacle)
        {
            float clear = settings.nucleusRadius * 1.4f;
            for (int i = 0; i < 64; i++)
                if ((_course.PointAt(_course.Length * i / 64f) - obstacle).sqrMagnitude < clear * clear) return false;
            return true;
        }

        Vector3 NucleusAt(float clock) => _course.PointAt(_course.Length * clock / lapSeconds);

        /// <summary>A ship circles the nucleus and dives to its centre and out again, a third of a dive after the one before,
        /// so there is always one of them closest and it is never the same one for long.</summary>
        Vector3 ShipAt(int i, float clock)
        {
            float dive = 0.95f + 0.75f * Mathf.Cos(2f * Mathf.PI * (clock / diveSeconds + i / 3f));
            var turn = Quaternion.AngleAxis(120f * i + 70f * clock, Quaternion.Euler(25f * i, 0f, 20f * (i - 1)) * Vector3.up);
            return NucleusAt(clock) + turn * Vector3.forward * (settings.nucleusRadius * dive);
        }

        Color Signal(Domains domain)
        {
            var colours = WornColours;
            return colours ? colours.GetDomainSignalColor(domain) : Color.white;
        }

        // ── The flight ────────────────────────────────────────────────────

        public void Fly(Cell cell)
        {
            _cell = cell;
            _cell.SetNucleusWorldRadius(settings.nucleusRadius);
            _cell.ShowControl(true, settings.colourEaseSeconds);
            _cell.ShowControlAsGoal(settings.freeGlow, settings.heldGlow);
            _cell.SetModeControlOverride(Domains.Blue);
            _course = new HotseatCourse(seed, settings.pathReach, settings.obstacleCount, settings.obstacleNearPath,
                settings.obstacleScatter, settings.startClearRadius);
            _scenery = new HotseatScenery(settings);
            _scenery.PlantCactus();
            _scenery.LayObstacles(_course, _cell.transform.position);
        }

        void TickFlight(float dt)
        {
            _travelled += HotseatRules.SpeedAfter(_travelled, settings.startSpeed, settings.topSpeed, settings.secondsToTopSpeed) * dt;
            _cell.MoveNucleus(_cell.transform.position + _course.PointAt(_travelled));
            if (_scenery.Cactus) _scenery.Cactus.position = _cell.NucleusCentre;

            _untilLook -= dt;
            if (_untilLook > 0f) return;
            _untilLook += settings.lookSeconds;

            IPlayer first = null;
            float nearest = float.MaxValue;
            foreach (var player in gameData.Players)
            {
                var hull = player?.Vessel?.Transform;
                if (!hull || !_cell.IsInsideNucleus(hull.position)) continue;
                float away = Vector3.Distance(hull.position, _cell.NucleusCentre);
                if (away >= nearest) continue;
                nearest = away;
                first = player;
            }

            var holder = first?.Domain ?? Domains.Blue;
            if (holder != _holder)
            {
                _holder = holder;
                _cell.SetModeControlOverride(holder);
                if (holder != Domains.Blue) _cell.FlareNucleus(settings.flareSeconds, settings.flareGain, holder);
            }
            if (first != null && first == gameData.LocalPlayer)
                Score += HotseatRules.Bank(ref _held, settings.lookSeconds, settings.secondsPerPoint);
        }

        void Update()
        {
            if (_model) TickModel(Time.unscaledDeltaTime);   // the menu may have the game's clock stopped
            else if (_cell) TickFlight(Time.deltaTime);
        }

        public void Strike()
        {
            _cell = null;
            _scenery?.Clear();
            _scenery = null;
            if (_model) Destroy(_model.gameObject);
            _model = null;
        }
    }
}
