using System;
using CosmicShore.Engine;
using CosmicShore.Engine.Rendering;

namespace CosmicShore.Player
{
    /// <summary>
    /// <c>--stereo-probe</c>: a scene made to be measured, with no game code in it. One camera at the origin looking along +Z, six flat
    /// coloured cubes at known depths and directions on a black ground, and (with <c>--stereo-probe panini</c>) the Panini projection
    /// on in the camera's volume, so the 3D output's geometry is checked against a closed form with the post stack in the picture.
    /// <see cref="Cubes"/> is the truth the check reads; the cube sizes keep each one a few dozen pixels wide at any depth.
    /// </summary>
    static class StereoProbe
    {
        public static bool Enabled;
        public static bool Panini;
        public const float Plane = 16f, VerticalFov = 60f, PaniniDistance = 0.4f;

        /// <summary>Depth along +Z, horizontal and vertical tangent of the direction from the camera, colour.</summary>
        public static readonly (float z, float tanX, float tanY, Color color)[] Cubes =
        {
            (5f,    -0.70f, -0.12f, new Color(1f, 0f, 0f, 1f)),
            (8f,    -0.42f, -0.06f, new Color(0f, 1f, 0f, 1f)),
            (16f,   -0.14f,  0.00f, new Color(0f, 0f, 1f, 1f)),
            (40f,    0.14f,  0.06f, new Color(1f, 1f, 0f, 1f)),
            (120f,   0.42f,  0.12f, new Color(0f, 1f, 1f, 1f)),
            (1000f,  0.70f, -0.20f, new Color(1f, 0f, 1f, 1f)),
        };

        public static void Build()
        {
            var camGo = new GameObject("ProbeCamera") { tag = "MainCamera" };
            CosmicShore.Engine.Object.DontDestroyOnLoad(camGo);
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = VerticalFov;
            cam.nearClipPlane = 4.8f;
            cam.farClipPlane = 5000f;
            cam.depth = 100;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.black;
            cam.stereoConvergence = Plane;
            camGo.transform.position = Vector3.zero;
            camGo.transform.rotation = Quaternion.identity;
            if (Panini)
            {
                camGo.AddComponent<UniversalAdditionalCameraData>().renderPostProcessing = true;
                var volGo = new GameObject("ProbeVolume");
                CosmicShore.Engine.Object.DontDestroyOnLoad(volGo);
                var volume = volGo.AddComponent<Volume>();
                volume.isGlobal = true;
                var panini = volume.profile.Add<PaniniProjection>(true);
                panini.distance.Override(PaniniDistance);
                panini.cropToFit.Override(1f);
            }
            var shader = Shader.Find("Universal Render Pipeline/Unlit");
            foreach (var (z, tanX, tanY, color) in Cubes)
            {
                var cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
                cube.name = $"ProbeCube{z:0}";
                cube.transform.position = new Vector3(tanX * z, tanY * z, z);
                cube.transform.localScale = Vector3.one * (0.06f * z);
                var mat = new Material(shader);
                mat.SetColor("_BaseColor", color);
                mat.SetColor("_Color", color);
                cube.GetComponent<MeshRenderer>().sharedMaterial = mat;
                if (cube.TryGetComponent<Collider>(out var col)) CosmicShore.Engine.Object.Destroy(col);
            }
            Console.WriteLine($"[probe] {Cubes.Length} cubes, camera at the origin looking +Z, vertical fov {VerticalFov}, plane {Plane}{(Panini ? $", Panini {PaniniDistance}" : "")}");
        }
    }
}
