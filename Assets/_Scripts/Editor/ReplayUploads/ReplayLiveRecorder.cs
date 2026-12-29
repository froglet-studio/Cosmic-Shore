using System;
using System.Collections.Generic;
using System.IO;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEditor;
using UnityEditor.Recorder;
using UnityEngine;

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
        static readonly List<(string path, double since)> Discards = new();
        static readonly LiveVideoFrameFloor FrameFloor = new();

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

        /// <summary>
        /// Whether a match is filmed while it is played. Only on a machine with a server and a key, the rule
        /// <see cref="ReplayUploadPump.AutoRenderAfterPlay"/> already follows: an editor that was never set up cannot
        /// upload the video, and was paying a second 1080p picture, its read-back and an encode on every frame for it
        /// (1.8 ms of main thread alone, bugledger/bidipta Skim Race, 2026-12-24). A GPU built into the CPU has no
        /// room for it either, so there the replay is rendered after Play instead. Pure, so the tests drive it.
        /// </summary>
        public static bool RecordsLive(bool recordWhilePlaying, bool configured, bool renderAfterPlay, bool integratedGpu) =>
            recordWhilePlaying && configured && !(integratedGpu && renderAfterPlay);

        static void OnRecordingStarted()
        {
            if (!EditorApplication.isPlaying) return;
            var settings = ReplayUploaderSettings.instance;
            if (!RecordsLive(settings.RecordVideoWhilePlaying, settings.IsConfigured, settings.RenderVideoAfterPlay,
                    SettingsAutoDetector.IsIntegratedGpu(SystemInfo.graphicsDeviceName))) return;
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
            FrameFloor.Begin(EditorApplication.timeSinceStartup);
            FrameStallWatch.VideoCaptureRunning = true;
        }

        static void StopCapture()
        {
            if (_recorder == null) return;
            ReplayMp4Capture.Stop(ref _recorder);
            FrameStallWatch.VideoCaptureRunning = false;
            _finishedVideo = _video;
        }

        /// <summary>
        /// The game cannot afford the film (<see cref="LiveVideoFrameFloor"/>): stop it and throw the part away, so
        /// the replay has no video and is rendered after Play like any replay that was not filmed.
        /// </summary>
        static void StandDown(double fps, float floor)
        {
            string partial = _video;
            ReplayMp4Capture.Stop(ref _recorder);
            FrameStallWatch.VideoCaptureRunning = false;
            _video = null;
            _finishedVideo = null;
            if (!string.IsNullOrEmpty(partial))
            {
                double now = EditorApplication.timeSinceStartup;
                Discards.Add((partial, now));
                Discards.Add((Path.ChangeExtension(partial, ".jpg"), now));
            }
            ReplayUploadPump.Report(
                $"live video stopped: the match ran at {fps:0} fps while filmed, under the {floor:0} fps floor " +
                "(Replay Uploader > Stop live video under). It is rendered after Play instead.", error: true);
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
                    FrameStallWatch.VideoCaptureRunning = false;
                    _video = null;
                }
                else if (EditorApplication.isPaused)
                {
                    // A paused editor draws no frames; that is not a slow match.
                    FrameFloor.Begin(EditorApplication.timeSinceStartup);
                }
                else if (FrameFloor.Observe(EditorApplication.timeSinceStartup, Time.frameCount,
                             ReplayUploaderSettings.instance.LiveVideoMinFps))
                {
                    StandDown(FrameFloor.LastFps, ReplayUploaderSettings.instance.LiveVideoMinFps);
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

            // A stood-down film's part: the encoder lets go of the file a moment after it stops.
            for (int i = Discards.Count - 1; i >= 0; i--)
            {
                var (path, since) = Discards[i];
                bool expired = EditorApplication.timeSinceStartup - since > RenameGiveUpSeconds;
                try
                {
                    if (File.Exists(path)) File.Delete(path);
                    if (!File.Exists(path) && (expired || EditorApplication.timeSinceStartup - since > 5.0)) Discards.RemoveAt(i);
                }
                catch (IOException) { if (expired) Discards.RemoveAt(i); }
                catch (System.UnauthorizedAccessException) { if (expired) Discards.RemoveAt(i); }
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
