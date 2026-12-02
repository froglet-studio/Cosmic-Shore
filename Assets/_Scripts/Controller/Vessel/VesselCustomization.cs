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

        /// <summary>
        /// Per-geometry slot indices the domain colour is painted into, resolved ONCE from the
        /// authored materials before the first paint. It has to be cached: after that paint the
        /// slot no longer holds any of <see cref="_domainReplacesMaterials"/> (it holds the
        /// domain material), so re-resolving on a later domain change would find nothing and the
        /// ship would simply stop responding to its domain.
        /// </summary>
        int[][] _domainSlots;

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
        /// Every renderer this component paints, and for each the material slots wearing the DOMAIN colour, by the
        /// same rule <see cref="ApplyShipMaterial"/> paints them: the slots resolved from
        /// <see cref="DomainReplacesMaterials"/> when it names any (cached once, so this answers the same before and
        /// after a paint), otherwise <c>ShipHelper.ApplyShipMaterial</c>'s index rule (a skinned mesh's slot 0, a mesh
        /// renderer's <see cref="DomainMaterialSlot"/>, clamped). <see cref="VesselAnimation"/>'s body flare brightens
        /// these slots, so the boost glow lands on the domain stripes and nowhere else. Safe before
        /// <see cref="Initialize"/>: it resolves the model geometries and the domain slots the way the first paint would.
        /// Allocates; call it once and keep the answer.
        /// </summary>
        public void GetDomainSlots(List<Renderer> renderers, List<int[]> slots)
        {
            renderers.Clear();
            slots.Clear();
            if (_shipGeometries == null) return;

            ResolveModelGeometries();
            bool byIdentity = HasDomainMaterialIdentities();
            if (byIdentity && _domainSlots == null) ResolveDomainSlots();

            for (int i = 0; i < _shipGeometries.Count; i++)
            {
                var geometry = _shipGeometries[i];
                var renderer = geometry ? geometry.GetComponent<Renderer>() : null;
                if (!renderer) continue;

                int[] domain;
                if (byIdentity)
                    domain = i < _domainSlots.Length ? _domainSlots[i] : System.Array.Empty<int>();
                else
                {
                    int count = renderer.sharedMaterials.Length;
                    domain = count == 0 ? System.Array.Empty<int>()
                        : new[] { renderer is SkinnedMeshRenderer ? 0 : Mathf.Clamp(_domainMaterialSlot, 0, count - 1) };
                }
                renderers.Add(renderer);
                slots.Add(domain);
            }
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

        bool HasDomainMaterialIdentities()
        {
            if (_domainReplacesMaterials == null) return false;
            for (int i = 0; i < _domainReplacesMaterials.Count; i++)
                if (_domainReplacesMaterials[i]) return true;
            return false;
        }

        bool IsDomainMaterial(Material candidate)
        {
            for (int i = 0; i < _domainReplacesMaterials.Count; i++)
                if (candidate == _domainReplacesMaterials[i]) return true;
            return false;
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

            for (int i = 0; i < _shipGeometries.Count; i++)
            {
                slots.Clear();
                var geometry = _shipGeometries[i];
                var renderer = geometry ? geometry.GetComponent<Renderer>() : null;
                if (renderer)
                {
                    var shared = renderer.sharedMaterials;
                    for (int slot = 0; slot < shared.Length; slot++)
                        if (IsDomainMaterial(shared[slot])) slots.Add(slot);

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
    }
}
