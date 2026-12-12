using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Builds the player's unlocked freestyle <see cref="Toy"/>s in Menu_Main: the live objects
    /// behind the app shell's Toy Box. A toy has no world body - nothing is flown into to pick it
    /// (2026-11-01) - but each is still anchored near the cell membrane, where its play (a
    /// painting's monument, a release) is laid. Toys have no score and no end condition.
    ///
    /// Runs entirely at runtime and self-wires: drop this on any menu GameObject and it
    /// resolves a <see cref="ToyboxSO"/> (serialized → <c>Resources/Toybox</c> → a synthesised
    /// default toybox of the built-in toys), finds the active <see cref="Cell"/> for placement
    /// (or a configured fallback when the menu has no membrane), and hands each toy the shared
    /// dependencies it needs through a <see cref="ToyContext"/> (since runtime-built toys don't
    /// receive Reflex injection).
    /// </summary>
    public class ToyboxController : MonoBehaviour
    {
        [Header("Toybox")]
        [SerializeField, Tooltip("Toybox config. If empty: loads 'Resources/Toybox', else synthesises a " +
                                 "default toybox of the built-in toys (painting, vessel changer, domain changer).")]
        ToyboxSO toybox;

        [Header("Placement - membrane")]
        [SerializeField, Tooltip("Fraction of the membrane radius at which toys sit (just inside the boundary, " +
                                 "where the vessel flies). Used when a Cell/membrane exists in the scene.")]
        float membraneFraction = 0.82f;

        [Header("Placement - fallback (no membrane)")]
        [SerializeField, Tooltip("Centre used when no Cell/membrane exists in the scene (the current Menu_Main).")]
        Vector3 fallbackCenter = Vector3.zero;

        [SerializeField, Tooltip("Ring radius used when no Cell/membrane exists in the scene.")]
        float fallbackRadius = 300f;

        [Header("Toy size")]
        [SerializeField, Tooltip("Reference size for each toy, world units: what its Toy Box previews " +
                                 "and its play (a painting's monument spacing) are scaled from. Nothing is drawn at it.")]
        float toyBodyRadius = 22f;

        [Inject] GameDataSO _gameData;
        [Inject] MenuFreestyleEventsContainerSO _freestyleEvents;
        [Inject] Reflex.Core.Container _container;

        Transform _root;
        bool _placed;
        bool _freestyleActive;
        bool _subscribed;

        // Subscribe in Start (not OnEnable): [Inject] fields are populated after Awake but
        // before Start, so OnEnable would see null _gameData/_freestyleEvents on first enable.
        void Start()
        {
            Subscribe();

            // The Vessel Changer's crossing: a picked hull, flown a while, is offered its Time game when the flight ends.
            CosmicShore.UI.ToyCrossingOffer.Ensure(gameObject, _gameData, _freestyleEvents);

            // If the menu vessel is already up (controller added/enabled after OnClientReady
            // already fired), place immediately. The _placed guard makes this idempotent.
            if (_gameData?.LocalPlayer?.Vessel != null)
                HandleClientReady();
        }

        void OnDestroy()
        {
            Unsubscribe();
            ClearToys();
        }

        void Subscribe()
        {
            if (_subscribed) return;
            _subscribed = true;

            if (_gameData?.OnClientReady != null)
                _gameData.OnClientReady.OnRaised += HandleClientReady;

            // Fail loud on a missing freestyle-events container (matches MainMenuController).
            _freestyleEvents.OnGameStateTransitionStart.OnRaised += MarkFreestyleActive;
            _freestyleEvents.OnMenuStateTransitionStart.OnRaised += MarkFreestyleInactive;
        }

        void Unsubscribe()
        {
            if (!_subscribed) return;
            _subscribed = false;

            if (_gameData?.OnClientReady != null)
                _gameData.OnClientReady.OnRaised -= HandleClientReady;

            _freestyleEvents.OnGameStateTransitionStart.OnRaised -= MarkFreestyleActive;
            _freestyleEvents.OnMenuStateTransitionStart.OnRaised -= MarkFreestyleInactive;
        }

        void MarkFreestyleActive() => _freestyleActive = true;
        void MarkFreestyleInactive() => _freestyleActive = false;

        void HandleClientReady()
        {
            if (_placed) return;
            _placed = true;
            PlaceToys();
        }

        void PlaceToys()
        {
            var box = ResolveToybox();
            if (!box)
            {
                CSDebug.LogWarning("[ToyboxController] No toybox available - nothing to place.");
                return;
            }

            var unlocked = new List<ToyDefinitionSO>();
            foreach (var t in box.UnlockedToys())
                unlocked.Add(t);
            if (unlocked.Count == 0) return;

            if (!_root)
            {
                _root = new GameObject("FreestyleToybox").transform;
                _root.SetParent(transform, false);
            }

            var initializer = FindFirstObjectByType<MenuServerPlayerVesselInitializer>();
            var context = new ToyContext
            {
                GameData = _gameData,
                VesselInitializer = initializer,
                VesselPrefabContainer = initializer ? initializer.VesselPrefabContainer : null,
                Container = _container,
                IsFreestyleActive = () => _freestyleActive,
            };

            GetPlacementFrame(out Vector3 center, out float radius);

            int autoCount = CountAutoPlaced(unlocked);
            int autoIndex = 0;
            for (int i = 0; i < unlocked.Count; i++)
            {
                var def = unlocked[i];

                float angleDeg = def.PlacementAngleDegrees;
                if (angleDeg < 0f)
                {
                    angleDeg = autoCount > 0 ? 360f * autoIndex / autoCount : 0f;
                    autoIndex++;
                }

                float rad = angleDeg * Mathf.Deg2Rad;
                var dir = new Vector3(Mathf.Sin(rad), 0f, Mathf.Cos(rad));
                var placement = new ToyPlacement(center + dir * radius, center, toyBodyRadius, 0f);

                def.Spawn(_root, placement, context);
            }
        }

        static int CountAutoPlaced(List<ToyDefinitionSO> defs)
        {
            int n = 0;
            foreach (var d in defs)
                if (d.PlacementAngleDegrees < 0f) n++;
            return n;
        }

        void GetPlacementFrame(out Vector3 center, out float radius)
        {
            var cell = Cell.FindNearestActiveCell(Vector3.zero);
            if (cell && cell.MembraneRadius > 1f)
            {
                center = cell.transform.position;
                radius = cell.MembraneRadius * membraneFraction;
                return;
            }

            // No membrane in the menu - ring the configured fallback centre.
            center = fallbackCenter;
            radius = fallbackRadius;
        }

        ToyboxSO ResolveToybox()
        {
            if (toybox) return toybox;
            toybox = Resources.Load<ToyboxSO>("Toybox");
            if (toybox) return toybox;

            toybox = BuildDefaultToybox();
            return toybox;
        }

        /// <summary>
        /// Code-built fallback so the toybox works the moment this controller is in the scene,
        /// before any ToyboxSO/ToyDefinitionSO assets are authored (the editor setup tool, or a
        /// designer, can later author real assets that replace this).
        /// </summary>
        static ToyboxSO BuildDefaultToybox()
        {
            var box = ScriptableObject.CreateInstance<ToyboxSO>();

            // The painting toy needs no shape wiring - with no paintings authored it resolves its
            // built-in default gallery (Star → Rainbow → Saturn → Taj Mahal).
            box.AddToy(MakeDefault<PaintingToyDefinitionSO>(
                "painting", "Fly by Numbers", "Paint monuments with your trail.", new Color(0.20f, 0.90f, 1.00f)));

            box.AddToy(MakeDefault<VesselChangerToyDefinitionSO>(
                "vessel_changer", "Vessel Changer", "Swap your ship.", new Color(1.00f, 0.85f, 0.20f)));
            box.AddToy(MakeDefault<DomainChangerToyDefinitionSO>(
                "domain_changer", "Domain Changer", "Change your team colour.", new Color(0.85f, 0.30f, 0.90f)));
            // Needs no content wiring: its four crystals are read off the ElementalCrystalSet.
            box.AddToy(MakeDefault<ElementChargerToyDefinitionSO>(
                "element_charger", "Element Charger", "Charge your vessel's elements.",
                new Color(0.90f, 0.95f, 1.00f)));
            // Wander: one toy, two choices - with an Ark (the Arkway voyage) or without one (the
            // Wanderway belt). Both need a prism prefab the code-built fallback can't supply: the
            // belt's scenes degrade to crystals + lifeforms and the Ark refuses to sail (with a
            // warning) until the authored asset (FrogletTools > Scenes > Setup Freestyle
            // Toybox) wires the settings.
            box.AddToy(MakeDefault<WanderToyDefinitionSO>(
                "wander", "Wander", "Leave the cell and go wandering - with an Ark, or without one.",
                new Color(0.35f, 1.00f, 0.55f)));
            // Needs no content wiring: with no cells authored it reads the containing Cell's
            // own CellConfigs rotation.
            box.AddToy(MakeDefault<CellSelectorToyDefinitionSO>(
                "cell_selector", "Cell Selector", "Pick the world you fly in - or reset it.",
                new Color(0.55f, 0.75f, 1.00f)));
            return box;
        }

        static T MakeDefault<T>(string id, string displayName, string description, Color accent)
            where T : ToyDefinitionSO
        {
            var def = ScriptableObject.CreateInstance<T>();
            def.SetRuntimeMetadata(id, displayName, description, accent);
            return def;
        }

        void ClearToys()
        {
            // Every toy / coordinator lives under _root, so one destroy tears the whole set down.
            if (_root) Destroy(_root.gameObject);
            _root = null;
            _placed = false;
        }
    }
}
