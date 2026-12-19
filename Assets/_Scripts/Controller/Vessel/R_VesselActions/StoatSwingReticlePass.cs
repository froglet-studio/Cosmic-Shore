using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Draws the Stoat's swing reticle (<see cref="StoatSwingReticle"/>) AFTER the black-hole lens. The lens copies the
    /// camera's colour after the transparents and bends that copy round every hole (<see cref="BlackHoleLensPass"/>), so a
    /// mark drawn in the world beside a hole as an ordinary transparent would be bent and doubled by the hole it points at;
    /// that is why the old pathfinder's dots were a screen overlay. This pass draws the reticle's world-space mesh one event
    /// later (<see cref="RenderPassEvent.AfterRenderingTransparents"/> + 1), depth-tested against the scene, so it stays a 3D
    /// thing in the world and the lens never sees it.
    ///
    /// <para>Injected the way the lens is: from script on every base game camera in
    /// <see cref="RenderPipelineManager.beginCameraRendering"/>, only while a reticle is showing, so nothing is added to any
    /// renderer asset and a frame with no reticle pays nothing. A reticle is only ever built for the pilot flying the hull on
    /// this machine.</para>
    /// </summary>
    public sealed class StoatSwingReticlePass : ScriptableRenderPass
    {
        const int MaxShown = 4;

        static readonly List<StoatSwingReticle> s_shown = new(MaxShown);
        static StoatSwingReticlePass s_pass;

        class DrawData
        {
            public readonly Mesh[] meshes = new Mesh[MaxShown];
            public readonly Material[] materials = new Material[MaxShown];
            public readonly MaterialPropertyBlock[] blocks = new MaterialPropertyBlock[MaxShown];
            public int count;
        }

        StoatSwingReticlePass()
        {
            renderPassEvent = RenderPassEvent.AfterRenderingTransparents + 1;
            profilingSampler = new ProfilingSampler("StoatSwingReticle");
        }

        /// <summary>The reticle has a mesh to draw this frame.</summary>
        internal static void Show(StoatSwingReticle reticle)
        {
            if (reticle == null || s_shown.Contains(reticle) || s_shown.Count >= MaxShown) return;
            s_shown.Add(reticle);
        }

        /// <summary>The reticle draws nothing (hidden, faded out, or its pilot is not flying here).</summary>
        internal static void Hide(StoatSwingReticle reticle) => s_shown.Remove(reticle);

        /// <summary>How many reticles are showing (tests and diagnostics).</summary>
        public static int ShownCount => s_shown.Count;

        static void OnBeginCameraRendering(ScriptableRenderContext context, Camera cam)
        {
            if (s_shown.Count == 0 || cam == null || cam.cameraType != CameraType.Game) return;
            var data = cam.GetUniversalAdditionalCameraData();
            if (data == null || data.renderType != CameraRenderType.Base) return;
            var renderer = data.scriptableRenderer;
            if (renderer == null) return;
            s_pass ??= new StoatSwingReticlePass();
            renderer.EnqueuePass(s_pass);
        }

        public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
        {
            if (s_shown.Count == 0) return;
            var resources = frameData.Get<UniversalResourceData>();
            var colour = resources.activeColorTexture;
            if (!colour.IsValid()) return;
            using var builder = renderGraph.AddRasterRenderPass<DrawData>("Stoat swing reticle", out var data, profilingSampler);
            data.count = 0;
            foreach (var reticle in s_shown)
            {
                if (data.count >= MaxShown) break;
                if (reticle?.Mesh == null || reticle.Material == null) continue;
                data.meshes[data.count] = reticle.Mesh;
                data.materials[data.count] = reticle.Material;
                data.blocks[data.count] = reticle.Block;
                data.count++;
            }
            builder.SetRenderAttachment(colour, 0, AccessFlags.Write);
            var depth = resources.activeDepthTexture;
            if (depth.IsValid()) builder.SetRenderAttachmentDepth(depth, AccessFlags.Read);
            builder.AllowPassCulling(false);
            builder.SetRenderFunc((DrawData d, RasterGraphContext ctx) =>
            {
                for (int i = 0; i < d.count; i++)
                    ctx.cmd.DrawMesh(d.meshes[i], Matrix4x4.identity, d.materials[i], 0, 0, d.blocks[i]);
            });
        }

        /// <summary>Play-mode (re)entry: nothing is showing; subscribe once.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            s_shown.Clear();
            RenderPipelineManager.beginCameraRendering -= OnBeginCameraRendering;
            RenderPipelineManager.beginCameraRendering += OnBeginCameraRendering;
        }
    }
}
