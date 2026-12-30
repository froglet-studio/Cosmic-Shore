using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// How a cell's scenery is painted (<see cref="CosmicShore.Data.PrismLook.Scenery"/>): every colour is a blend of
    /// two colours of the worn colour set, the Blue domain's and the owner domain's, so it follows whichever set the
    /// player wears and no colour is authored here (the colour-set rule). A cell config names one
    /// (<c>CellConfigDataSO.SceneryLook</c>); a cell that names none keeps plain domain colours. Made for the vessel
    /// Time games (Skim Race first, 2026-12-29), where scenery in full Jade, Ruby and Gold hid the rings a pilot has
    /// to thread. Ownership is untouched: only the paint changes.
    /// </summary>
    [CreateAssetMenu(fileName = "SceneryLook", menuName = "ScriptableObjects/Cells/Scenery Look")]
    public class SceneryLookSO : ScriptableObject
    {
        [Header("Paint")]
        [Tooltip("How much of the owner domain's colour shows in its scenery. 0 = the Blue domain's colour exactly, " +
                 "1 = the owner's own colour (no change). A slight tint keeps Jade, Ruby and Gold scenery apart " +
                 "without reading as a domain.")]
        [Range(0f, 1f)]
        [SerializeField] float domainTint = 0.22f;

        [Tooltip("Brightness of scenery against the Blue domain's own prisms (the track). Below 1 the scenery sits " +
                 "back, so the track, the rings and the pilots' trails are the brightest things in the cell.")]
        [Range(0.25f, 1.5f)]
        [SerializeField] float brightness = 0.8f;

        public float DomainTint => domainTint;
        public float Brightness => brightness;

        /// <summary>The scenery colour for a prism whose owner's colour is <paramref name="owner"/>, given the Blue
        /// domain's colour for the same part of the same prism tier. Alpha is the owner's.</summary>
        public Color Paint(Color blue, Color owner)
        {
            var c = Color.LerpUnclamped(blue, owner, domainTint) * brightness;
            c.a = owner.a;
            return c;
        }
    }
}
