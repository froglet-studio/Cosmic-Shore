using System.Collections.Generic;
using System.IO;
using CosmicShore.Gameplay;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Encoder;
using UnityEditor.Recorder.Input;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Records an MP4 of what the player sees with Unity Recorder, for the Replay Uploader: the replay renderer
    /// (<see cref="ReplayVideoRenderer"/>, constant frame rate: game time follows the capture) and the live recorder
    /// (<see cref="ReplayLiveRecorder"/>, variable frame rate: the game runs at its own speed while you play).
    ///
    /// <para>The camera is <see cref="CameraManager.ViewCamera"/>. Unity Recorder finds its camera by the MainCamera
    /// tag every frame, and in a match the gameplay rig carries no tag (Camera.main is null), so while a capture runs
    /// that camera is tagged MainCamera and every other tagged camera untagged; <see cref="Stop"/> puts every tag back.</para>
    /// </summary>
    public static class ReplayMp4Capture
    {
        const string MainCameraTag = "MainCamera";
        static readonly Dictionary<Camera, string> Retagged = new();

        /// <summary>Starts recording to <paramref name="videoPath"/> (.mp4) at the uploader's resolution and frame rate.</summary>
        public static RecorderController Start(string videoPath, bool constantRate)
        {
            var settings = ReplayUploaderSettings.instance;
            Directory.CreateDirectory(Path.GetDirectoryName(videoPath) ?? ".");

            var controllerSettings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
            var movie = ScriptableObject.CreateInstance<MovieRecorderSettings>();
            movie.name = "Replay Uploader";
            movie.Enabled = true;
            movie.EncoderSettings = new CoreEncoderSettings
            {
                Codec = CoreEncoderSettings.OutputCodec.MP4,
                EncodingQuality = CoreEncoderSettings.VideoEncodingQuality.High,
            };
            movie.CaptureAudio = false;
            movie.ImageInputSettings = new CameraInputSettings
            {
                Source = ImageSource.MainCamera,
                OutputWidth = settings.VideoWidth,
                OutputHeight = settings.VideoHeight,
                CaptureUI = !settings.HideHud,
            };
            movie.OutputFile = Path.ChangeExtension(videoPath, null);
            controllerSettings.AddRecorderSettings(movie);
            controllerSettings.SetRecordModeToManual();
            controllerSettings.FrameRatePlayback = constantRate ? FrameRatePlayback.Constant : FrameRatePlayback.Variable;
            controllerSettings.FrameRate = settings.FrameRate;
            controllerSettings.CapFrameRate = constantRate;

            TagViewCamera();
            var recorder = new RecorderController(controllerSettings);
            recorder.PrepareRecording();
            recorder.StartRecording();
            return recorder;
        }

        /// <summary>Stops and forgets <paramref name="recorder"/>, and puts the camera tags back.</summary>
        public static void Stop(ref RecorderController recorder)
        {
            if (recorder != null && recorder.IsRecording()) recorder.StopRecording();
            recorder = null;
            RestoreCameraTags();
        }

        /// <summary>Keeps the camera the player looks through tagged MainCamera (call every frame while recording).</summary>
        public static void TagViewCamera()
        {
            var view = CameraManager.ViewCamera;
            if (!view) return;
            if (!view.CompareTag(MainCameraTag)) Retag(view, MainCameraTag);
            foreach (var camera in Camera.allCameras)
                if (camera != view && camera.CompareTag(MainCameraTag)) Retag(camera, "Untagged");
        }

        static void Retag(Camera camera, string tag)
        {
            if (!Retagged.ContainsKey(camera)) Retagged[camera] = camera.tag;
            camera.tag = tag;
        }

        static void RestoreCameraTags()
        {
            foreach (var pair in Retagged)
                if (pair.Key) pair.Key.tag = pair.Value;
            Retagged.Clear();
        }

        /// <summary>Writes a 1280x720 JPG of what the player sees now.</summary>
        public static void TakeThumbnail(string path)
        {
            var camera = CameraManager.ViewCamera;
            if (!camera || string.IsNullOrEmpty(path)) return;
            Directory.CreateDirectory(Path.GetDirectoryName(path) ?? ".");
            const int width = 1280, height = 720;
            var rt = RenderTexture.GetTemporary(width, height, 24);
            var previous = camera.targetTexture;
            var active = RenderTexture.active;
            var image = new Texture2D(width, height, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = rt;
                camera.Render();
                RenderTexture.active = rt;
                image.ReadPixels(new Rect(0, 0, width, height), 0, 0);
                image.Apply();
                File.WriteAllBytes(path, image.EncodeToJPG(90));
            }
            finally
            {
                camera.targetTexture = previous;
                RenderTexture.active = active;
                RenderTexture.ReleaseTemporary(rt);
                Object.DestroyImmediate(image);
            }
        }
    }
}
