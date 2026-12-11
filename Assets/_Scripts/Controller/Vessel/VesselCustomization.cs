using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Utility component for applying vessel specific customisation such as
    /// materials and cosmetic settings.
    /// </summary>
    public class VesselCustomization : MonoBehaviour
    {
        [SerializeField]
        List<GameObject> _shipGeometries;

        [Tooltip("Which material slot on a MESH renderer wears the DOMAIN colour. The platform " +
                 "contract is 1 (submesh 0 = shared body material, submesh 1 = the domain part), " +
                 "and every vessel authored to it leaves this alone. Ignored entirely when " +
                 "Domain Replaces Material is set.")]
        [SerializeField] int _domainMaterialSlot = 1;

        [Tooltip("OPTIONAL, and the robust way: name the authored material(s) the domain colour " +
                 "REPLACES, and every slot wearing one is repainted - whatever index it sits at " +
                 "on each renderer. The fleet convention (spelled out by the Squirrel FBX's " +
                 "externalObjects map) is THREE material roles: 'Body' = BlueBaseVesselMaterial, " +
                 "the dark glassy hull that never changes; 'Domain' = GreenAccentVesselMaterial, " +
                 "the accent the runtime REPLACES with the domain ship material (authored jade " +
                 "only because jade is the menu default - it is a placeholder, not a colour " +
                 "choice); 'Window' = ScreenVesselMaterial, fixed. So this list normally names " +
                 "exactly GreenAccentVesselMaterial. Never list the Body material - painting it " +
                 "turns the whole hull one uniform material and erases the two-tone read. " +
                 "Leave empty to use the slot index above.")]
        [SerializeField] List<Material> _domainReplacesMaterials = new();

        [Tooltip("The authored material(s) of the ENGINE parts - normally exactly " +
                 "EngineVesselMaterial. The boost flare (VesselAnimation.FlareEngine) brightens " +
                 "every slot wearing one, whatever index it sits at on each renderer; the " +
                 "velocity flare (FlareBody) brightens the domain slots above. Unity orders a " +
                 "model's submeshes by the order its polygons first use each material, so a " +
                 "fixed slot number lands on a different part on almost every hull. Leave empty " +
                 "only on a hull with no engine parts: the boost flare then falls back to the " +
                 "old slot 3 of the animation's skinned mesh.")]
        [SerializeField] List<Material> _engineMaterials = new();

        /// <summary>
        /// Per-geometry slot indices the domain colour is painted into, resolved ONCE from the
        /// authored materials before the first paint. It has to be cached: after that paint the
        /// slot no longer holds any of <see cref="_domainReplacesMaterials"/> (it holds the
        /// domain material), so re-resolving on a later domain change would find nothing and the
        /// ship would simply stop responding to its domain.
        /// </summary>
        int[][] _domainSlots;

        /// <summary>
        /// The slots the two flares brighten, resolved once in <see cref="Initialize"/> BEFORE the first paint (the
        /// legacy paint path writes <c>materials</c>, whose clones would hide every authored identity). Null until
        /// then, and <see cref="_engineSlotRefs"/> stays null on a hull that authors no engine material.
        /// </summary>
        MaterialSlot[] _engineSlotRefs, _domainSlotRefs;

        IVesselStatus vesselStatus;

        /// <summary>
        /// The authored materials the domain colour REPLACES, read-only. Exposed so a DISPLAY-ONLY
        /// mini hull (the toybox's vessel matrices, built straight from the prefab asset) can be
        /// painted the same way the live ship is, instead of guessing at which slot is the domain
        /// one. Empty means this vessel uses <see cref="DomainMaterialSlot"/> instead.
        /// </summary>
        public IReadOnlyList<Material> DomainReplacesMaterials => _domainReplacesMaterials;

        /// <summary>The slot index the domain colour lands on when no material identities are authored.</summary>
        public int DomainMaterialSlot => _domainMaterialSlot;

        /// <summary>
        /// Every drawn slot wearing an engine material, for the boost flare. Null before <see cref="Initialize"/> and
        /// on a hull that authors no engine material; the caller then keeps its own fallback.
        /// </summary>
        public IReadOnlyList<MaterialSlot> EngineSlots => _engineSlotRefs;

        /// <summary>
        /// Every drawn slot that wears the domain colour (the racing stripes), for the velocity flare. Null before
        /// <see cref="Initialize"/>.
        /// </summary>
        public IReadOnlyList<MaterialSlot> DomainSlots => _domainSlotRefs;

        public void Initialize(IVesselStatus vesselStatus)
        {
            if (!TryPassNullChecks(vesselStatus))
                return;

            this.vesselStatus = vesselStatus;
            ResolveModelGeometries();

            if (this.vesselStatus.ShipGeometries == null || this.vesselStatus.ShipGeometries.Count == 0)
                this.vesselStatus.ShipGeometries = _shipGeometries;
            else
                this.vesselStatus.ShipGeometries.AddRange(_shipGeometries);

            ResolveFlareSlots();
            ApplyShipMaterial(this.vesselStatus.ShipMaterial);
        }

        /// <summary>
        /// Re-applies the current <see cref="IVesselStatus.ShipMaterial"/> to the
        /// ship geometry mesh renderers. Needed when the vessel's domain (and thus
        /// material reference) changes AFTER <see cref="Initialize"/> has already
        /// painted the mesh - the one-shot paint does not follow reference swaps.
        /// Called by <see cref="ShipHelper.SetShipProperties"/> on already-painted
        /// vessels; prefer that entry point over calling this directly, so the
        /// references and the mesh can never go out of sync.
        /// No-op before <see cref="Initialize"/> (vesselStatus is still null).
        /// </summary>
        public void RefreshShipMaterial()
        {
            if (vesselStatus == null) return;
            ApplyShipMaterial(vesselStatus.ShipMaterial);
        }

        void ApplyShipMaterial(Material material)
        {
            if (!HasDomainMaterialIdentities())
            {
                ShipHelper.ApplyShipMaterial(material, _shipGeometries, _domainMaterialSlot);
                return;
            }

            if (_domainSlots == null) ResolveDomainSlots();
            ShipHelper.ApplyShipMaterialToSlots(material, _shipGeometries, _domainSlots);
        }

        /// <summary>
        /// A ship geometry with no Renderer of its own stands for the model nested under it: the
        /// Butterfly's <c>Hull</c> holds Butterfly.fbx, whose SkinnedMeshRenderer cannot be wired
        /// by fileID before Unity imports the model (asset-surgery: FBX sub-object ids are not
        /// derivable offline). Every geometry that carries a renderer is left exactly as authored.
        /// </summary>
        void ResolveModelGeometries()
        {
            if (_shipGeometries == null) return;
            for (int i = 0; i < _shipGeometries.Count; i++)
            {
                var geometry = _shipGeometries[i];
                if (!geometry || geometry.GetComponent<Renderer>()) continue;
                var model = geometry.GetComponentInChildren<SkinnedMeshRenderer>(true);
                if (model) _shipGeometries[i] = model.gameObject;
            }
        }

        bool HasDomainMaterialIdentities() => HasAny(_domainReplacesMaterials);

        static bool HasAny(List<Material> identities)
        {
            if (identities == null) return false;
            for (int i = 0; i < identities.Count; i++)
                if (identities[i]) return true;
            return false;
        }

        /// <summary>
        /// Adds to <paramref name="into"/> the index of every slot in <paramref name="shared"/> whose material is one of
        /// <paramref name="identities"/>. The one identity rule both the domain paint and the flares use: a slot is
        /// found by the material it wears, never by its position.
        /// </summary>
        public static void FindSlots(IReadOnlyList<Material> shared, IReadOnlyList<Material> identities, List<int> into)
        {
            if (shared == null || identities == null) return;
            for (int slot = 0; slot < shared.Count; slot++)
            {
                var material = shared[slot];
                if (!material) continue;
                for (int i = 0; i < identities.Count; i++)
                    if (material == identities[i]) { into.Add(slot); break; }
            }
        }

        /// <summary>
        /// Resolve the flare slots from the AUTHORED materials, before anything paints them. The engine slots are found by
        /// <see cref="_engineMaterials"/>; the domain slots by <see cref="_domainReplacesMaterials"/>, or, on a hull that
        /// names none, by the same slot rule the legacy paint uses (a skinned mesh's slot 0, a mesh renderer's
        /// <see cref="_domainMaterialSlot"/>).
        /// </summary>
        void ResolveFlareSlots()
        {
            if (_domainSlots == null && HasDomainMaterialIdentities()) ResolveDomainSlots();

            var engine = HasAny(_engineMaterials) ? new List<MaterialSlot>() : null;
            var domain = new List<MaterialSlot>();
            var slots = new List<int>();
            var shared = new List<Material>();

            for (int i = 0; i < _shipGeometries.Count; i++)
            {
                var geometry = _shipGeometries[i];
                var renderer = geometry ? geometry.GetComponent<Renderer>() : null;
                if (!renderer) continue;
                renderer.GetSharedMaterials(shared);

                if (engine != null)
                {
                    slots.Clear();
                    FindSlots(shared, _engineMaterials, slots);
                    foreach (var slot in slots) engine.Add(new MaterialSlot(renderer, slot));
                }

                if (_domainSlots != null)
                {
                    if (i < _domainSlots.Length)
                        foreach (var slot in _domainSlots[i]) domain.Add(new MaterialSlot(renderer, slot));
                }
                else if (shared.Count > 0)
                {
                    int slot = renderer is SkinnedMeshRenderer ? 0 : Mathf.Clamp(_domainMaterialSlot, 0, shared.Count - 1);
                    domain.Add(new MaterialSlot(renderer, slot));
                }
            }

            _engineSlotRefs = engine?.ToArray();
            _domainSlotRefs = domain.ToArray();
        }

        /// <summary>
        /// Find, per geometry, every slot whose AUTHORED material is one of
        /// <see cref="_domainReplacesMaterials"/>. Reads <c>sharedMaterials</c> deliberately -
        /// <c>materials</c> would instantiate a clone per slot and the identity comparison
        /// would then never match the asset.
        /// </summary>
        void ResolveDomainSlots()
        {
            _domainSlots = new int[_shipGeometries.Count][];
            var slots = new List<int>();
            var shared = new List<Material>();

            for (int i = 0; i < _shipGeometries.Count; i++)
            {
                slots.Clear();
                var geometry = _shipGeometries[i];
                var renderer = geometry ? geometry.GetComponent<Renderer>() : null;
                if (renderer)
                {
                    renderer.GetSharedMaterials(shared);
                    FindSlots(shared, _domainReplacesMaterials, slots);

                    if (slots.Count == 0)
                        CSDebug.LogWarning(
                            $"[VesselCustomization] '{geometry.name}' wears none of the " +
                            "vessel's domain materials, so it will never take the domain " +
                            "colour. Check the prefab's material assignments.");
                }
                _domainSlots[i] = slots.ToArray();
            }
        }

        bool TryPassNullChecks(IVesselStatus vesselStatus)
        {
            if (vesselStatus == null)
            {
                CSDebug.LogError("VesselStatus is null. Cannot initialize VesselCustomization.");
                return false;
            }
            if (_shipGeometries == null || _shipGeometries.Count == 0)
            {
                CSDebug.LogError("Vessel geometries are not set. Cannot apply vessel material.");
                return false;
            }
            return true;
        }

        /// <summary>One material slot of one renderer: where a flare (a per-slot property block) is written.</summary>
        public readonly struct MaterialSlot
        {
            public readonly Renderer Renderer;
            public readonly int Index;

            public MaterialSlot(Renderer renderer, int index)
            {
                Renderer = renderer;
                Index = index;
            }
        }
    }
}
