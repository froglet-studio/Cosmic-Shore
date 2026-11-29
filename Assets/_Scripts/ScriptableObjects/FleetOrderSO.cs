using System;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The ONE order the fleet is shown in: the Hangar's vessel list (SO_Classlist_Classes). The Hangar reads that list
    /// directly, the Arcade's vessel dropdown is generated from it (Tools/Build/author_menu_arcade.py vessel_choices), and
    /// every place that lists a card's own hulls (the configure window's carousel and hull strip, an arena card's hull
    /// chips) sorts them by it through <see cref="Sort{T}"/>, so the same vessels lead everywhere (Shombith, 2026-11-29:
    /// Sparrow, Squirrel, Dolphin, Tiger Moth, Swordfish, Thresher first). Reorder the list asset to change it; nothing
    /// else holds an order.
    /// </summary>
    [CreateAssetMenu(fileName = "FleetOrder", menuName = "CosmicShore/Vessel/Fleet Order")]
    public class FleetOrderSO : ScriptableObject
    {
        public const string ResourcePath = "FleetOrder";

        [Tooltip("The Hangar's vessel list. Its order is the fleet's order wherever a set of hulls is shown.")]
        [SerializeField] SO_VesselList order;

        static FleetOrderSO _loaded;
        static bool _tried;

        /// <summary>The asset under Resources, or null when this build has none (then nothing is reordered).</summary>
        public static FleetOrderSO Load()
        {
            if (!_tried)
            {
                _tried = true;
                _loaded = Resources.Load<FleetOrderSO>(ResourcePath);
            }
            return _loaded;
        }

        /// <summary>The classes in fleet order (empty when the list is unset).</summary>
        public List<VesselClassType> Classes()
        {
            var classes = new List<VesselClassType>();
            if (order && order.VesselList != null)
                foreach (var v in order.VesselList)
                    if (v && !classes.Contains(v.Class)) classes.Add(v.Class);
            return classes;
        }

        /// <summary>
        /// <paramref name="items"/> in fleet order (the shipped asset's, or as given when there is none). A stable sort:
        /// items whose class the order does not name keep their own order, after the named ones.
        /// </summary>
        public static List<T> Sort<T>(IEnumerable<T> items, Func<T, VesselClassType> classOf)
        {
            var fleet = Load();
            return Sort(items, classOf, fleet ? fleet.Classes() : null);
        }

        /// <summary>The pure rule behind <see cref="Sort{T}(IEnumerable{T}, Func{T, VesselClassType})"/>.</summary>
        public static List<T> Sort<T>(IEnumerable<T> items, Func<T, VesselClassType> classOf, IReadOnlyList<VesselClassType> order)
        {
            var list = new List<T>(items);
            if (order == null || order.Count == 0) return list;
            var keyed = new List<(int rank, int index, T item)>(list.Count);
            for (int i = 0; i < list.Count; i++)
            {
                int rank = -1;
                for (int r = 0; r < order.Count; r++)
                    if (order[r] == classOf(list[i])) { rank = r; break; }
                keyed.Add((rank < 0 ? int.MaxValue : rank, i, list[i]));
            }
            keyed.Sort((a, b) => a.rank != b.rank ? a.rank.CompareTo(b.rank) : a.index.CompareTo(b.index));
            for (int i = 0; i < keyed.Count; i++) list[i] = keyed[i].item;
            return list;
        }
    }
}
