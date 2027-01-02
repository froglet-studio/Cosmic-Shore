using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Utility
{
    /// <summary>
    /// A list of assets named by KEY, each loaded the first time it is asked for (<see cref="OnDemandAssets"/>).
    /// Serialized as two lists of strings (<c>keys</c>, <c>names</c>), so the object holding it references none of
    /// the assets and loads none of them. An index means what it meant in the list of references this replaces.
    ///
    /// <para><see cref="IndexOf"/> answers for an asset something else already loaded (a cell's spawn profile, a
    /// toy): the asset's NAME finds the candidate slots without loading anything, and a candidate is then loaded
    /// (the same instance, already in memory) and compared by reference. So two assets that share a name stay two
    /// species, and an asset the list does not hold is never mistaken for one it does.</para>
    ///
    /// <para>A slot with no NAME is retired (its asset was deleted): it keeps its index, and its key for the record,
    /// and reads as null without a load being tried.</para>
    /// </summary>
    [Serializable]
    public sealed class OnDemandList
    {
        [Tooltip("The guid of each listed asset, at its stable index.")]
        [SerializeField] List<string> keys = new();

        [Tooltip("The file name of each listed asset (no extension), slot for slot with the keys. " +
                 "Empty for a retired slot, whose asset was deleted.")]
        [SerializeField] List<string> names = new();

        // Tables of what was loaded, rebuilt whenever OnDemandAssets lets go of what it loaded. NonSerialized: the
        // editor's script reload would otherwise carry the arrays over a reload and drop the dictionaries.
        [NonSerialized] Object[] _loaded;
        [NonSerialized] Dictionary<Object, int> _indexOf;
        [NonSerialized] int _generation = -1;

        // Slots by name: the first slot holding a name, and from each slot the next that shares it (-1 = last).
        [NonSerialized] Dictionary<string, int> _firstNamed;
        [NonSerialized] int[] _nextNamed;

        public int Count => keys.Count;

        /// <summary>The key at <paramref name="index"/>, or "" (out of range, or a retired slot).</summary>
        public string KeyAt(int index) => index >= 0 && index < keys.Count ? keys[index] ?? "" : "";

        /// <summary>The asset name at <paramref name="index"/>, or "". Loads nothing.</summary>
        public string NameAt(int index) => index >= 0 && index < names.Count ? names[index] ?? "" : "";

        /// <summary>True when <paramref name="index"/> names an asset that can be loaded: in range, and not retired.</summary>
        public bool Lists(int index) => !string.IsNullOrEmpty(KeyAt(index)) && !string.IsNullOrEmpty(NameAt(index));

        /// <summary>True when the asset at <paramref name="index"/> is already in memory through this list.</summary>
        public bool IsLoaded(int index)
        {
            Sync();
            return index >= 0 && index < _loaded.Length && _loaded[index];
        }

        /// <summary>
        /// The asset at <paramref name="index"/>, loaded now if it was not already. Null when the index is out of
        /// range, the slot is retired, or its asset is of another type.
        /// </summary>
        public T At<T>(int index) where T : Object
        {
            Sync();
            if (index < 0 || index >= _loaded.Length) return null;

            var held = _loaded[index];
            if (held) return held as T;

            if (!Lists(index)) return null;   // retired, or a slot a run-time list left empty

            var asset = OnDemandAssets.Load<Object>(keys[index]);
            if (!asset) return null;
            _loaded[index] = asset;
            _indexOf[asset] = index;
            return asset as T;
        }

        /// <summary>
        /// The index of <paramref name="asset"/>, or -1 when the list does not hold it. Quiet: a miss is a fact the
        /// caller branches on. The answer is remembered, so only the first ask for an asset reads its name.
        /// </summary>
        public int IndexOf(Object asset)
        {
            if (!asset) return -1;
            Sync();
            if (_indexOf.TryGetValue(asset, out int known)) return known;

            int found = -1;
            for (int slot = FirstNamed(asset.name); slot >= 0; slot = _nextNamed[slot])
            {
                if (At<Object>(slot) != asset) continue;
                found = slot;
                break;
            }

            _indexOf[asset] = found;
            return found;
        }

        /// <summary>The first index whose asset is named <paramref name="name"/>, or -1. Loads nothing.</summary>
        public int IndexOfName(string name) => string.IsNullOrEmpty(name) ? -1 : FirstNamed(name);

        /// <summary>
        /// Replace the list with assets that are already in memory, named by themselves and by no key. For a list
        /// built at run time (a test's catalog): nothing here can be loaded on demand, because nothing has a handle.
        /// </summary>
        public void SetLoaded(IReadOnlyList<Object> assets)
        {
            keys.Clear();
            names.Clear();
            int count = assets?.Count ?? 0;
            for (int i = 0; i < count; i++)
            {
                keys.Add("");
                names.Add(assets[i] ? assets[i].name : "");
            }

            Invalidate();
            Sync();
            for (int i = 0; i < count; i++)
            {
                if (!assets[i]) continue;
                _loaded[i] = assets[i];
                if (!_indexOf.ContainsKey(assets[i])) _indexOf.Add(assets[i], i);
            }
        }

        /// <summary>Forget every table. Call when the serialized lists change (OnValidate).</summary>
        public void Invalidate()
        {
            _loaded = null;
            _indexOf = null;
            _firstNamed = null;
            _nextNamed = null;
            _generation = -1;
        }

        void Sync()
        {
            if (_loaded != null && _indexOf != null && _loaded.Length == keys.Count &&
                _generation == OnDemandAssets.Generation) return;

            // Assets a SetLoaded list was handed have no key to load them again by: carry them over.
            var carried = _loaded != null && _loaded.Length == keys.Count ? _loaded : null;
            _loaded = new Object[keys.Count];
            _indexOf = new Dictionary<Object, int>();
            if (carried != null)
                for (int i = 0; i < carried.Length; i++)
                {
                    if (!carried[i] || !string.IsNullOrEmpty(keys[i])) continue;
                    _loaded[i] = carried[i];
                    if (!_indexOf.ContainsKey(carried[i])) _indexOf.Add(carried[i], i);
                }
            _generation = OnDemandAssets.Generation;
        }

        int FirstNamed(string name)
        {
            if (_firstNamed == null || _nextNamed == null || _nextNamed.Length != names.Count) BuildNames();
            return _firstNamed.TryGetValue(name, out int slot) ? slot : -1;
        }

        void BuildNames()
        {
            int count = names.Count;
            _firstNamed = new Dictionary<string, int>(count);
            _nextNamed = new int[count];
            var last = new Dictionary<string, int>(count);
            for (int i = 0; i < count; i++)
            {
                _nextNamed[i] = -1;
                string name = names[i];
                if (string.IsNullOrEmpty(name)) continue;
                if (last.TryGetValue(name, out int previous)) _nextNamed[previous] = i;
                else _firstNamed.Add(name, i);
                last[name] = i;
            }
        }
    }
}
