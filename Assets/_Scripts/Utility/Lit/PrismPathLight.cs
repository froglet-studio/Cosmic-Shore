using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// <b>The path light</b> (Urchin, 2026-12-14; <c>Docs/LIT.md</c>, "Path light"). The faces of the prismscape
    /// your controls, held as they are, will carry you over light up ahead of you: up to 100 prisms, or until the
    /// ride would leave the prismscape. Round a rail it is a helix when the held stick carves you round it; across
    /// a half-pipe it is the contour the swing will trace; in a volume, the struts the network is guiding you
    /// along. Change the stick and the lit faces change the same frame.
    ///
    /// <para><b>Its own channel, not a <see cref="PrismLit"/> slot.</b> The skim field was cut for being an
    /// always-on light addressed to its own pilot that filled the shared slots. The path light is both of those by
    /// design (it is on whenever you ride, and only you see it), so it takes none of the shared slots: one point
    /// list and one strength that nothing else reads. Only the LOCAL pilot publishes; a rival's path is never
    /// drawn.</para>
    ///
    /// <para><b>Same shape as every other prism light:</b> a handful of shader globals written once a frame, read by
    /// every prism on the GPU (<c>Docs/PRISM_ANIMATION.md</c> §4.7). Nothing here walks, tests or stamps a prism.
    /// The ride prediction that feeds it lives with the ride (<c>GunVesselTransformer</c>, PathLight).</para>
    /// </summary>
    public static class PrismPathLight
    {
        static readonly int PointsId = Shader.PropertyToID("_PrismPathPoints");
        static readonly int ChunksId = Shader.PropertyToID("_PrismPathChunks");
        static readonly int ParamsId = Shader.PropertyToID("_PrismPathParams");

        static readonly Vector4[] s_points = new Vector4[PrismPathLightMath.Points];
        static readonly Vector4[] s_chunks = new Vector4[PrismPathLightMath.Chunks];
        static bool s_on;

        /// <summary>
        /// Publish the predicted ride <paramref name="path"/>[0..count).
        /// </summary>
        /// <param name="above">A face lights when the path runs within this height above it (u).</param>
        /// <param name="margin">Soft edge past a face's rim (u), so the light slides from face to face.</param>
        /// <param name="strength">0-1: the light's fade in and out.</param>
        /// <param name="fade">How much dimmer the far end is than the near end (0 = even).</param>
        public static void Publish(Vector3[] path, int count, float above, float margin, float strength, float fade)
        {
            int n = strength > 0f ? PrismPathLightMath.Resample(path, count, fade, s_points) : 0;
            if (n < 2)
            {
                PublishOff();
                return;
            }
            PrismPathLightMath.BuildChunks(s_points, n, s_chunks);
            Shader.SetGlobalVectorArray(PointsId, s_points);
            Shader.SetGlobalVectorArray(ChunksId, s_chunks);
            Shader.SetGlobalVector(ParamsId, new Vector4(n, above, margin, Mathf.Clamp01(strength)));
            s_on = true;
        }

        /// <summary>Nothing lit. Cheap to call every frame: it writes only when the light was on.</summary>
        public static void PublishOff()
        {
            if (!s_on) return;
            Shader.SetGlobalVector(ParamsId, Vector4.zero);
            s_on = false;
        }

        /// <summary>
        /// Shader globals survive play-mode exit in the editor: publish the off state before anything renders, and
        /// size the arrays (Unity fixes a global array's length at its first write).
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            System.Array.Clear(s_points, 0, s_points.Length);
            System.Array.Clear(s_chunks, 0, s_chunks.Length);
            Shader.SetGlobalVectorArray(PointsId, s_points);
            Shader.SetGlobalVectorArray(ChunksId, s_chunks);
            s_on = true;
            PublishOff();
        }
    }
}
