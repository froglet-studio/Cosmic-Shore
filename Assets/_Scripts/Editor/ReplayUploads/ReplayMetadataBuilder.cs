using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// The metadata.json the Replay Uploader sends beside each replay (schema <see cref="SchemaId"/>, documented in
    /// Tools/ReplayUploads/README.md). Everything in it is read from the replay's own files or this editor: nothing the
    /// game does not record is filled in. Safe to run off the main thread (no Unity object is touched).
    /// </summary>
    public static class ReplayMetadataBuilder
    {
        public const string SchemaId = "cosmic-shore.replay-metadata/1";
        const int MaxAbilityEvents = 20000;

        [Serializable] public sealed class Pilot { public string name; public string vessel; public string domain; public bool isAI; public bool isLocal; }
        [Serializable] public sealed class Result { public int rank; public string name; public string domain; public float score; public string scoreText; }
        [Serializable] public sealed class MatchResult { public bool hasResults; public string winner; public string endedBecause; public List<Result> results = new(); }
        [Serializable] public sealed class AbilityEvent { public float t; public int pilot; public string ability; public bool down; }
        [Serializable] public sealed class PrismEvents { public bool recorded; public int born; public int gone; public int restored; }
        [Serializable] public sealed class FileRef { public bool available; public string key; public long sizeBytes; public string sha256; }
        [Serializable] public sealed class Video { public bool available; public string key; public long sizeBytes; public string sha256; public string resolution; public int frameRate; public string camera; public bool hud; public string thumbnailKey; }

        [Serializable]
        public sealed class Metadata
        {
            public string schema = SchemaId;
            public string replayId;
            public string source = "unity-editor";
            public string recordedAt;
            public string uploadedAt;
            public string developerId;
            public string gameVersion;
            public string unityVersion;
            public string gitCommit;
            public string gitBranch;
            public string gameMode;
            public int gameModeId;
            public string sceneName;
            public string cellConfig;
            public int intensity;
            public int courseSeed;
            public float durationSeconds;
            public int playerCount;
            public List<Pilot> pilots = new();
            public MatchResult matchResult = new();
            public List<string> abilitiesUsed = new();
            public List<AbilityEvent> abilityEvents = new();
            public bool abilityEventsTruncated;
            public PrismEvents prismEvents = new();
            public FileRef rawReplay = new();
            public FileRef summary = new();
            public Video video = new();
            public string contentHash;
            public string uploadStatus;
            public string analysisStatus = "pending";
        }

        /// <summary>Builds the metadata for <paramref name="item"/> once its files are uploaded.</summary>
        public static string Build(ReplayUploadItem item, string developerId)
        {
            var m = new Metadata
            {
                replayId = item.ReplayId,
                uploadedAt = DateTime.UtcNow.ToString("o", CultureInfo.InvariantCulture),
                developerId = developerId ?? string.Empty,
                gameVersion = item.GameVersion,
                unityVersion = item.UnityVersion,
                gitCommit = item.GitCommit,
                gitBranch = item.GitBranch,
                uploadStatus = "uploaded",
            };

            FileRef Ref(string localPath)
            {
                var f = item.Files.Find(x => x.LocalPath == localPath);
                return f == null ? new FileRef() : new FileRef { available = f.Done, key = f.Key, sizeBytes = f.Size, sha256 = f.Sha256 };
            }

            var videoFile = item.Files.Find(x => x.LocalPath == item.VideoPath && !string.IsNullOrEmpty(item.VideoPath));
            if (videoFile != null)
            {
                bool rendered = !item.IsVideoOnly;
                m.video = new Video
                {
                    available = videoFile.Done,
                    key = videoFile.Key,
                    sizeBytes = videoFile.Size,
                    sha256 = videoFile.Sha256,
                    // A video added by hand says nothing about how it was made, so none of this is guessed for it.
                    resolution = rendered ? $"{item.VideoWidth}x{item.VideoHeight}" : string.Empty,
                    frameRate = rendered ? item.VideoFrameRate : 0,
                    camera = rendered ? "chase" : string.Empty,
                    hud = rendered && item.VideoHud,
                };
            }
            var thumb = item.Files.Find(x => x.LocalPath == item.ThumbnailPath && !string.IsNullOrEmpty(item.ThumbnailPath));
            if (thumb != null && thumb.Done) m.video.thumbnailKey = thumb.Key;

            if (item.IsVideoOnly)
            {
                m.source = "video-file";
                m.recordedAt = File.Exists(item.VideoPath)
                    ? File.GetLastWriteTimeUtc(item.VideoPath).ToString("o", CultureInfo.InvariantCulture) : string.Empty;
                m.contentHash = videoFile?.Sha256 ?? string.Empty;
                return JsonUtility.ToJson(m, prettyPrint: true);
            }

            m.rawReplay = Ref(item.RecordingPath);
            m.summary = Ref(item.SummaryPath);
            m.contentHash = m.rawReplay.sha256;

            if (File.Exists(item.SummaryPath) && ReplaySummary.TryParse(File.ReadAllText(item.SummaryPath), out var s, out _))
                FillFromSummary(m, s);

            if (File.Exists(item.RecordingPath))
            {
                using var stream = File.OpenRead(item.RecordingPath);
                if (TheaterRecording.TryRead(stream, out var recording, out _)) FillFromRecording(m, recording);
            }
            return JsonUtility.ToJson(m, prettyPrint: true);
        }

        static void FillFromSummary(Metadata m, ReplaySummary s)
        {
            m.recordedAt = new DateTime(s.RecordedAtUtcTicks, DateTimeKind.Utc).ToString("o", CultureInfo.InvariantCulture);
            m.gameMode = s.GameModeName;
            m.gameModeId = s.GameMode;
            m.sceneName = s.SceneName;
            m.intensity = s.Intensity;
            m.courseSeed = s.CourseSeed;
            m.durationSeconds = s.DurationSeconds;
            m.playerCount = s.Pilots.Count;
            foreach (var p in s.Pilots)
                m.pilots.Add(new Pilot { name = p.Name, vessel = VesselName(p.VesselType), domain = DomainName(p.Domain), isAI = p.IsAI, isLocal = p.IsLocal });
            m.matchResult.hasResults = s.HasResults;
            m.matchResult.winner = s.HasResults ? s.WinnerName : string.Empty;
            m.matchResult.endedBecause = s.EndedBecause;
            foreach (var r in s.Results)
                m.matchResult.results.Add(new Result { rank = r.Rank, name = r.Name, domain = DomainName(r.Domain), score = r.Score, scoreText = r.ScoreText });
        }

        static void FillFromRecording(Metadata m, TheaterRecording recording)
        {
            m.cellConfig = recording.CellConfigName;
            float start = recording.StartTime;
            var used = new HashSet<string>();
            foreach (var a in recording.Actions)
            {
                string ability = a.Kind == TheaterActionEvent.KindDirect ? a.Action : ((InputEvents)a.Input).ToString();
                if (string.IsNullOrEmpty(ability)) continue;
                if (a.Down) used.Add(ability);
                if (m.abilityEvents.Count >= MaxAbilityEvents) { m.abilityEventsTruncated = true; continue; }
                m.abilityEvents.Add(new AbilityEvent { t = (float)Math.Round(a.Time - start, 3), pilot = a.Track, ability = ability, down = a.Down });
            }
            m.abilitiesUsed.AddRange(used);
            m.abilitiesUsed.Sort(StringComparer.Ordinal);

            if (recording.World == null) return;
            m.prismEvents.recorded = true;
            foreach (var e in recording.World.Events)
            {
                if (e.Kind == TheaterWorldEventKind.Born) m.prismEvents.born++;
                else if (e.Kind == TheaterWorldEventKind.Gone) m.prismEvents.gone++;
                else if (e.Kind == TheaterWorldEventKind.Restored) m.prismEvents.restored++;
            }
        }

        static string VesselName(int value) =>
            Enum.IsDefined(typeof(VesselClassType), value) ? ((VesselClassType)value).ToString() : value.ToString(CultureInfo.InvariantCulture);

        static string DomainName(int value) =>
            Enum.IsDefined(typeof(Domains), value) ? ((Domains)value).ToString() : value.ToString(CultureInfo.InvariantCulture);
    }
}
