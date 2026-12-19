using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEditor;
using UnityEditor.Recorder;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Records a real MP4 of each match while you play it in the editor (Replay Uploader setting "Record video while I
    /// play"): Unity Recorder starts when the match starts recording its replay (<see cref="ReplayService.RecordingStarted"/>)
    /// and stops with it. When the replay is saved, the video is renamed to sit beside it
    /// (<c>Recordings/Videos/&lt;replay&gt;.mp4</c>), so the queue picks it up after Play and uploads it with the replay;
    /// a replay recorded this way needs no render. Variable frame rate: the game runs at its own speed.
    /// Writes only into the Theater's Recordings folder (git-ignored).
    /// </summary>
    [InitializeOnLoad]
    public static class ReplayLiveRecorder
    {
        const double ThumbnailAfterSeconds = 20.0;
        const double RenameGiveUpSeconds = 60.0;

        static RecorderController _recorder;
        static string _video, _finishedVideo;
        static double _thumbnailAt;
        static bool _thumbnailTaken;
        static readonly List<(string from, string to, double since)> Renames = new();

        static ReplayLiveRecorder()
        {
            ReplayService.RecordingStarted += OnRecordingStarted;
            ReplayService.RecordingStopped += StopCapture;
            ReplayService.ReplaySaved += OnReplaySaved;
            EditorApplication.update += Tick;
            EditorApplication.playModeStateChanged += change =>
            {
                if (change == PlayModeStateChange.ExitingPlayMode) StopCapture();
            };
        }

        /// <summary>True while a match is being recorded to video.</summary>
        public static bool IsRecording => _recorder != null;

        static void OnRecordingStarted()
        {
            if (!EditorApplication.isPlaying || !ReplayUploaderSettings.instance.RecordVideoWhilePlaying) return;
            if (ReplayVideoRenderer.IsBusy || ReplayMatch.IsActive) return;
            StopCapture();
            string folder = Path.Combine(TheaterConfigSO.Resolve().ResolveOutputFolder(), "Videos");
            _video = Path.Combine(folder, $"_live_{DateTime.UtcNow.Ticks}.mp4");
            try
            {
                _recorder = ReplayMp4Capture.Start(_video, constantRate: false);
            }
            catch (Exception e)
            {
                _recorder = null;
                ReplayUploadPump.Report($"live video did not start: {e.Message}", error: true);
                return;
            }
            _thumbnailAt = EditorApplication.timeSinceStartup + ThumbnailAfterSeconds;
            _thumbnailTaken = false;
        }

        static void StopCapture()
        {
            if (_recorder == null) return;
            ReplayMp4Capture.Stop(ref _recorder);
            _finishedVideo = _video;
        }

        static void OnReplaySaved(string recordingPath)
        {
            StopCapture();
            if (string.IsNullOrEmpty(_finishedVideo)) return;
            double now = EditorApplication.timeSinceStartup;
            Renames.Add((_finishedVideo, ReplayVideoRenderer.VideoPathFor(recordingPath), now));
            Renames.Add((Path.ChangeExtension(_finishedVideo, ".jpg"), ReplayVideoRenderer.ThumbnailPathFor(recordingPath), now));
            _finishedVideo = null;
        }

        static void Tick()
        {
            if (_recorder != null)
            {
                if (!_recorder.IsRecording())
                {
                    // The recorder stopped by itself (it logs why): this match gets no live video.
                    ReplayMp4Capture.Stop(ref _recorder);
                    _video = null;
                }
                else
                {
                    ReplayMp4Capture.TagViewCamera();
                    if (!_thumbnailTaken && EditorApplication.timeSinceStartup >= _thumbnailAt)
                    {
                        _thumbnailTaken = true;
                        ReplayMp4Capture.TakeThumbnail(Path.ChangeExtension(_video, ".jpg"));
                    }
                }
            }

            // The encoder finishes the file a moment after it stops: move it once it can be moved.
            for (int i = Renames.Count - 1; i >= 0; i--)
            {
                var (from, to, since) = Renames[i];
                bool expired = EditorApplication.timeSinceStartup - since > RenameGiveUpSeconds;
                if (!File.Exists(from) || File.Exists(to))
                {
                    if (expired || File.Exists(to)) Renames.RemoveAt(i);
                    continue;
                }
                try
                {
                    File.Move(from, to);
                    Renames.RemoveAt(i);
                }
                catch (IOException)
                {
                    if (expired) Renames.RemoveAt(i);
                }
            }
        }
    }
}
