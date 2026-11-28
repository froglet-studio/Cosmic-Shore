using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>
    /// The tester's own marks, removals and last look, kept in EditorPrefs on their machine (keyed by project folder),
    /// never pushed: what one tester marks or removes changes nothing for anyone else.
    /// </summary>
    [Serializable]
    public sealed class TesterWhatsNewState
    {
        [SerializeField] List<string> marked = new();
        [SerializeField] List<string> removed = new();
        [SerializeField] long lastSeen;
        [SerializeField] bool greetOff;

        [NonSerialized] HashSet<string> _marked;
        [NonSerialized] HashSet<string> _removed;

        // The project folder itself, not its GetHashCode: a string hash is not stable across runtimes.
        static string Key => "CosmicShore.TesterWhatsNew." + Application.dataPath;

        public HashSet<string> Marked => _marked ??= new HashSet<string>(marked);
        public HashSet<string> Removed => _removed ??= new HashSet<string>(removed);

        /// <summary>The newest change time the tester has looked at (UTC seconds). 0 on a first run.</summary>
        public long LastSeen { get => lastSeen; set { lastSeen = value; Save(); } }

        /// <summary>True when the tester switched the start-up greeting off.</summary>
        public bool GreetOff { get => greetOff; set { greetOff = value; Save(); } }

        public static TesterWhatsNewState Load()
        {
            var json = EditorPrefs.GetString(Key, "");
            if (string.IsNullOrEmpty(json)) return new TesterWhatsNewState();
            try { return JsonUtility.FromJson<TesterWhatsNewState>(json) ?? new TesterWhatsNewState(); }
            catch (ArgumentException) { return new TesterWhatsNewState(); }
        }

        public void ToggleMark(string sha)
        {
            if (!Marked.Remove(sha)) Marked.Add(sha);
            Save();
        }

        public void SetMarked(IEnumerable<string> shas)
        {
            foreach (var s in shas) Marked.Add(s);
            Save();
        }

        public void Remove(string sha) { Removed.Add(sha); Save(); }
        public void Restore(string sha) { Removed.Remove(sha); Save(); }

        /// <summary>Drops marks and removals of changes that have left the feed's window, so the prefs stay small.</summary>
        public void Prune(ICollection<string> live)
        {
            if (live == null || live.Count == 0) return;
            Marked.IntersectWith(live);
            Removed.IntersectWith(live);
            Save();
        }

        void Save()
        {
            marked = new List<string>(Marked);
            removed = new List<string>(Removed);
            EditorPrefs.SetString(Key, JsonUtility.ToJson(this));
        }
    }
}
