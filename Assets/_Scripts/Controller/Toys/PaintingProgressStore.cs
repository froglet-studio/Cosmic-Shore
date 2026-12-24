using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Local persistence for fly-by-numbers painting progress, so a many-hour painting survives
    /// app restarts. Follows the FavoriteSystem pattern: a small JSON file via
    /// <see cref="DataAccessor"/> in persistentDataPath, loaded lazily, saved on every change.
    ///
    /// Progress is stroke-granular and strictly ordered (strokes are flown in author order), so an
    /// entry is just "how many strokes are done" plus the stroke count it was saved against - if a
    /// painting's stroke list changes across builds, its progress resets rather than mis-mapping.
    /// Note the painted prisms themselves live only as long as the scene; after a restart the
    /// completed strokes render as "done" ghost lines and the credit is kept.
    ///
    /// <para>The counters also roam with the account (PAINTING_PROGRESS, <see cref="AttachCloud"/>, Backend Codex
    /// step 11) on <see cref="RoamingRule"/>; the prisms do not.</para>
    /// </summary>
    public static class PaintingProgressStore
    {
        [Serializable]
        public class Entry
        {
            public int strokesCompleted;
            public int totalStrokes;
            public int timesCompleted;
        }

        [Serializable]
        class SaveData
        {
            public Dictionary<string, Entry> paintings = new();
        }

        const string SaveFileName = "painting_progress.data";

        static SaveData _data;

        static SaveData Data
        {
            get
            {
                if (_data == null)
                {
                    _data = DataAccessor.Load<SaveData>(SaveFileName) ?? new SaveData();
                    _data.paintings ??= new Dictionary<string, Entry>();
                }
                return _data;
            }
        }

        /// <summary>Completed stroke count for a painting; 0 when unknown or the stroke list changed.</summary>
        public static int GetStrokesCompleted(string paintingId, int totalStrokes)
        {
            if (string.IsNullOrEmpty(paintingId)) return 0;
            if (!Data.paintings.TryGetValue(paintingId, out var e) || e == null) return 0;
            if (e.totalStrokes != totalStrokes) return 0; // painting changed across builds - start over
            return Math.Clamp(e.strokesCompleted, 0, totalStrokes);
        }

        /// <summary>
        /// True when the stored progress is a finished canvas (the stroke count it was recorded
        /// against is not checked: a changed painting reads 0 on <see cref="GetStrokesCompleted"/>).
        /// </summary>
        public static bool IsFinished(string paintingId)
        {
            if (string.IsNullOrEmpty(paintingId)) return false;
            return Data.paintings.TryGetValue(paintingId, out var e) && e != null
                   && e.totalStrokes > 0 && e.strokesCompleted >= e.totalStrokes;
        }

        public static int GetTimesCompleted(string paintingId)
        {
            if (string.IsNullOrEmpty(paintingId)) return 0;
            return Data.paintings.TryGetValue(paintingId, out var e) && e != null ? e.timesCompleted : 0;
        }

        public static void SetStrokesCompleted(string paintingId, int strokesCompleted, int totalStrokes)
        {
            if (string.IsNullOrEmpty(paintingId)) return;
            var e = GetOrCreate(paintingId);
            e.strokesCompleted = Math.Clamp(strokesCompleted, 0, totalStrokes);
            e.totalStrokes = totalStrokes;
            Save();
        }

        /// <summary>Record a finished masterpiece (keeps the 100% display until the player repaints).</summary>
        public static void MarkCompleted(string paintingId, int totalStrokes)
        {
            if (string.IsNullOrEmpty(paintingId)) return;
            var e = GetOrCreate(paintingId);
            e.strokesCompleted = totalStrokes;
            e.totalStrokes = totalStrokes;
            e.timesCompleted++;
            Save();
        }

        /// <summary>Reset a painting to unpainted (used when the player chooses to repaint).</summary>
        public static void ResetProgress(string paintingId)
        {
            if (string.IsNullOrEmpty(paintingId)) return;
            if (!Data.paintings.TryGetValue(paintingId, out var e) || e == null) return;
            e.strokesCompleted = 0;
            Save();
        }

        static Entry GetOrCreate(string paintingId)
        {
            if (!Data.paintings.TryGetValue(paintingId, out var e) || e == null)
            {
                e = new Entry();
                Data.paintings[paintingId] = e;
            }
            return e;
        }

        static void Save()
        {
            DataAccessor.Save(SaveFileName, Data);
            if (RoamingRule.AwaitsFirstMeeting(RoamingRule.ReadTicks(TicksKey), CloudAnswered)) return;
            PushToCloud(RoamingRule.Stamp(TicksKey));
        }

        // ── Roaming (PAINTING_PROGRESS) ──

        const string TicksKey = "CosmicShore.Paintings.ModifiedUtcTicks";
        static PaintingProgressRepository s_repo;

        /// <summary>The cloud has said what the signed-in account holds.</summary>
        static bool CloudAnswered => s_repo is { CloudAnswerPending: false };

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _data = null;
            s_repo = null;
        }

        /// <summary>
        /// Starts roaming the counters with <paramref name="repo"/> (loaded). The newer side wins; at a first meeting
        /// both devices' paintings are kept, each at its further point (<see cref="Merge"/>).
        /// </summary>
        public static void AttachCloud(PaintingProgressRepository repo)
        {
            if (repo == null) return;
            s_repo = repo;
            var cloud = repo.Data;
            long localTicks = RoamingRule.ReadTicks(TicksKey);
            if (RoamingRule.AwaitsFirstMeeting(localTicks, CloudAnswered)) return;

            switch (RoamingRule.Decide(cloud.ModifiedUtcTicks, localTicks, Data.paintings.Count > 0))
            {
                case RoamingRule.Direction.TakeCloud:
                    _data = new SaveData { paintings = Copy(cloud.Paintings) };
                    DataAccessor.Save(SaveFileName, _data);
                    RoamingRule.WriteTicks(TicksKey, cloud.ModifiedUtcTicks);
                    break;
                case RoamingRule.Direction.FirstMeeting:
                    Merge(Data.paintings, cloud.Paintings);
                    DataAccessor.Save(SaveFileName, Data);
                    PushToCloud(RoamingRule.Stamp(TicksKey));
                    break;
                case RoamingRule.Direction.PushLocal:
                    PushToCloud(localTicks == 0 ? RoamingRule.Stamp(TicksKey) : localTicks);
                    break;
            }
        }

        /// <summary>
        /// Folds <paramref name="other"/> into <paramref name="into"/>: each painting at its further point (more
        /// finishes, then more strokes against the same stroke list; a changed stroke list keeps the newer build's).
        /// </summary>
        public static void Merge(Dictionary<string, Entry> into, Dictionary<string, Entry> other)
        {
            if (into == null || other == null) return;
            foreach (var pair in other)
            {
                if (pair.Value == null) continue;
                if (!into.TryGetValue(pair.Key, out var mine) || mine == null)
                {
                    into[pair.Key] = Copy(pair.Value);
                    continue;
                }
                mine.timesCompleted = Math.Max(mine.timesCompleted, pair.Value.timesCompleted);
                if (mine.totalStrokes == pair.Value.totalStrokes)
                    mine.strokesCompleted = Math.Max(mine.strokesCompleted, pair.Value.strokesCompleted);
            }
        }

        /// <summary>Drops this device's counters without telling the cloud: they belong to another player
        /// (<see cref="DeviceDataOwner"/>). The next <see cref="AttachCloud"/> takes the signed-in player's copy.</summary>
        public static void ForgetDevice()
        {
            s_repo = null;
            _data = new SaveData();
            DataAccessor.Save(SaveFileName, _data);
            UnityEngine.PlayerPrefs.DeleteKey(TicksKey);
            UnityEngine.PlayerPrefs.Save();
        }

        static void PushToCloud(long ticks)
        {
            if (s_repo == null) return;
            var cloud = s_repo.Data;
            cloud.Paintings = Copy(Data.paintings);
            cloud.ModifiedUtcTicks = ticks;
            s_repo.MarkDirty();
        }

        static Entry Copy(Entry e) =>
            new() { strokesCompleted = e.strokesCompleted, totalStrokes = e.totalStrokes, timesCompleted = e.timesCompleted };

        static Dictionary<string, Entry> Copy(Dictionary<string, Entry> source)
        {
            var copy = new Dictionary<string, Entry>();
            if (source == null) return copy;
            foreach (var pair in source)
                if (pair.Value != null) copy[pair.Key] = Copy(pair.Value);
            return copy;
        }
    }
}
