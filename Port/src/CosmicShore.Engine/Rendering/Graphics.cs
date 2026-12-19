using System;
using System.Collections.Generic;

namespace CosmicShore.Engine
{
    /// <summary>
    /// Original-contract per-draw parameter block (UnityEngine.RenderParams, subset the
    /// ported call sites author). Data-only headless: a render backend interprets the
    /// values in the presentation phase.
    /// </summary>
    public struct RenderParams
    {
        public Material material;
        public Bounds worldBounds;
        public Rendering.ShadowCastingMode shadowCastingMode;
        public bool receiveShadows;
        public uint renderingLayerMask;
        public int layer;
        /// <summary>Per-draw property overrides (UnityEngine.RenderParams.matProps).</summary>
        public MaterialPropertyBlock matProps;
        /// <summary>Original contract: draw for this camera only (null: every camera). Amoebius's renderer honours it.</summary>
        public Camera camera;

        public RenderParams(Material material)
        {
            this.material = material;
            matProps = null;
            camera = null;
            worldBounds = new Bounds(Vector3.zero, Vector3.zero);
            shadowCastingMode = Rendering.ShadowCastingMode.On;
            receiveShadows = true;
            renderingLayerMask = 1;
            layer = 0;
        }
    }

    /// <summary>
    /// Original-contract immediate-mode draw API (the mesh arc), as a data-only
    /// SUBMISSION RECORDER: calls validate their inputs and record what would have been
    /// drawn instead of touching a GPU. A render backend replays the same submissions in
    /// the presentation phase; tests assert on them via <see cref="InstancedSubmissions"/>
    /// / <see cref="InstancedSubmissionCount"/>.
    ///
    /// Memory contract: only the most recent <see cref="MaxRecordedSubmissions"/>
    /// submissions are retained (ring buffer) so per-frame callers (CapsuleMembrane.Update
    /// submits every frame) never grow memory over headless soaks; the total counter keeps
    /// counting. Matrices are held by reference — callers that reuse a scratch array
    /// (the original engine copies at the GPU boundary) share it here; read
    /// <see cref="InstancedDrawSubmission.instanceCount"/> rather than snapshotting.
    /// </summary>
    public static class Graphics
    {
        /// <summary>
        /// Installed by the GL renderer: performs a GPU copy (optionally through a material).
        /// Headless it bumps the destination's version so a reader sees fresh contents.
        /// </summary>
        public static Action<Texture, RenderTexture, Material, int> BlitHook;

        /// <summary>
        /// The render backend's replay of a <see cref="Rendering.CommandBuffer"/>'s recorded commands.
        /// None is installed yet, so an executed buffer draws nothing (docs/ROADMAP.md lists the gap).
        /// </summary>
        public static Action<Rendering.CommandBuffer> ExecuteCommandBufferHook;

        public static void ExecuteCommandBuffer(Rendering.CommandBuffer buffer) => ExecuteCommandBufferHook?.Invoke(buffer);

        /// <summary>
        /// The render backend's GPU copy for <see cref="CopyTexture(Texture, int, int, Texture, int, int)"/>;
        /// null while no backend provides one, and then <see cref="SystemInfo.copyTextureSupport"/>
        /// reports None so callers take their fallback, as on a device without copy support.
        /// </summary>
        public static Action<Texture, int, int, Texture, int, int> CopyTextureHook;

        /// <summary>Original: Graphics.CopyTexture - one element/mip of a texture into another's (a 2D target into an array slice).</summary>
        public static void CopyTexture(Texture src, int srcElement, int srcMip, Texture dst, int dstElement, int dstMip)
            => CopyTextureHook?.Invoke(src, srcElement, srcMip, dst, dstElement, dstMip);

        public static void CopyTexture(Texture src, Texture dst) => CopyTexture(src, 0, 0, dst, 0, 0);

        public static void Blit(Texture source, RenderTexture dest) => Blit(source, dest, null, -1);
        public static void Blit(Texture source, RenderTexture dest, Material mat, int pass = -1)
        {
            if (BlitHook != null) BlitHook(source, dest, mat, pass);
            dest?.MarkModified();
        }
        public static void Blit(Texture source, Material mat, int pass = -1) => Blit(source, null, mat, pass);

        public const int MaxRecordedSubmissions = 16;

        /// <summary>One recorded RenderMeshInstanced call.</summary>
        public readonly struct InstancedDrawSubmission
        {
            public readonly RenderParams renderParams;
            public readonly Mesh mesh;
            public readonly int submeshIndex;
            public readonly CosmicShore.Engine.Matrix4x4[] instanceData;
            public readonly int instanceCount;

            internal InstancedDrawSubmission(in RenderParams rparams, Mesh mesh, int submeshIndex,
                CosmicShore.Engine.Matrix4x4[] instanceData, int instanceCount)
            {
                renderParams = rparams;
                this.mesh = mesh;
                this.submeshIndex = submeshIndex;
                this.instanceData = instanceData;
                this.instanceCount = instanceCount;
            }
        }

        static readonly List<InstancedDrawSubmission> _recent = new();
        static readonly object _gate = new(); // xunit runs test classes in parallel; guard the recorder
        static long _totalInstancedSubmissions;

        /// <summary>Snapshot of the most recent submissions, oldest first (bounded — see class doc).</summary>
        public static InstancedDrawSubmission[] InstancedSubmissions
        {
            get { lock (_gate) return _recent.ToArray(); }
        }

        /// <summary>Total RenderMeshInstanced calls recorded since process start / last <see cref="ClearRecordedSubmissions"/>.</summary>
        public static long InstancedSubmissionCount
        {
            get { lock (_gate) return _totalInstancedSubmissions; }
        }

        /// <summary>Test/harness hook: drop the recorded submissions and reset the counter.</summary>
        public static void ClearRecordedSubmissions()
        {
            lock (_gate)
            {
                _recent.Clear();
                _totalInstancedSubmissions = 0;
            }
        }

        /// <summary>
        /// Original signature: draw <paramref name="instanceData"/>.Length (or
        /// <paramref name="instanceCount"/>, when non-negative) instances of one submesh.
        /// Headless: records the submission.
        /// </summary>
        static bool s_primitivesWarned;

        /// <summary>
        /// Procedural instancing: the shader builds each instance from GPU buffers (SV_InstanceID).
        /// Amoebius's renderer has no vertex-stage storage buffers
        /// (<see cref="SystemInfo.maxComputeBufferInputsVertex"/> is 0), so nothing is drawn and the
        /// first call says so. Code that checks the capability first never gets here.
        /// </summary>
        public static void RenderMeshPrimitives(in RenderParams rparams, Mesh mesh, int submeshIndex, int instanceCount = 1, int startInstance = 0)
        {
            if (s_primitivesWarned || mesh is null || instanceCount <= 0) return;
            s_primitivesWarned = true;
            Debug.LogWarning($"[port] Graphics.RenderMeshPrimitives ('{mesh.name}', material '{rparams.material?.name}') is not drawn: procedural instancing from GPU buffers has no Amoebius backend yet.");
        }

        /// <summary>Original signature: one mesh at one pose. Recorded as a single-instance submission.</summary>
        public static void RenderMesh(in RenderParams rparams, Mesh mesh, int submeshIndex,
            CosmicShore.Engine.Matrix4x4 objectToWorld, CosmicShore.Engine.Matrix4x4? prevObjectToWorld = null)
            => RenderMeshInstanced(rparams, mesh, submeshIndex, new[] { objectToWorld }, 1);

        /// <summary>Unity's <c>List&lt;Matrix4x4&gt;</c> overload (GobyPistolDuo's heat map draws its pieces this way).
        /// Recorded as the array form; the copy is the port's, not the game's.</summary>
        public static void RenderMeshInstanced(in RenderParams rparams, Mesh mesh, int submeshIndex,
            System.Collections.Generic.List<CosmicShore.Engine.Matrix4x4> instanceData, int instanceCount = -1,
            int startInstance = 0)
        {
            if (instanceData is null) return;
            RenderMeshInstanced(rparams, mesh, submeshIndex, instanceData.ToArray(), instanceCount, startInstance);
        }

        /// <summary>Unity's <c>NativeArray&lt;Matrix4x4&gt;</c> overload, reached through the compat NativeArray's implicit
        /// span (CrystalHeartDraw's hearts, Docs/ECOSYSTEM.md §65.7). The slice drawn is copied into the array form.</summary>
        public static void RenderMeshInstanced(in RenderParams rparams, Mesh mesh, int submeshIndex,
            ReadOnlySpan<CosmicShore.Engine.Matrix4x4> instanceData, int instanceCount = -1, int startInstance = 0)
        {
            int start = Math.Max(0, startInstance);
            int available = Math.Max(0, instanceData.Length - start);
            int count = instanceCount < 0 ? available : Math.Min(instanceCount, available);
            if (count <= 0) return;
            RenderMeshInstanced(rparams, mesh, submeshIndex, instanceData.Slice(start, count).ToArray(), count);
        }

        public static void RenderMeshInstanced(in RenderParams rparams, Mesh mesh, int submeshIndex,
            CosmicShore.Engine.Matrix4x4[] instanceData, int instanceCount = -1, int startInstance = 0)
        {
            if (mesh is null || instanceData is null) return;
            int start = Math.Max(0, startInstance);
            int available = Math.Max(0, instanceData.Length - start);
            int count = instanceCount < 0 ? available : Math.Min(instanceCount, available);
            if (start > 0 && count > 0)
            {
                // startInstance names the first matrix drawn; record the drawn slice, not the array's head.
                var slice = new CosmicShore.Engine.Matrix4x4[count];
                Array.Copy(instanceData, start, slice, 0, count);
                instanceData = slice;
            }
            if (CaptureImmediateDraws && count > 0) Capture(rparams, mesh, submeshIndex, instanceData, count);

            lock (_gate)
            {
                _recent.Add(new InstancedDrawSubmission(rparams, mesh, submeshIndex, instanceData, count));
                if (_recent.Count > MaxRecordedSubmissions)
                    _recent.RemoveAt(0);
                _totalInstancedSubmissions++;
            }
        }
    
        /// <summary>
        /// One immediate draw captured for the renderer this frame: the matrices drawn (copied, so a reused scratch
        /// array cannot change them) and the property block as it was at the call (a block reused between calls,
        /// as PilotSightMarks does per chunk, keeps each call's values).
        /// </summary>
        public sealed class ImmediateDraw
        {
            public RenderParams Params;
            public Mesh Mesh;
            public int Submesh;
            public CosmicShore.Engine.Matrix4x4[] Matrices = new CosmicShore.Engine.Matrix4x4[16];
            public int Count;
            /// <summary>The call's matProps as they were, or null when it had none.</summary>
            public MaterialPropertyBlock Props;
            internal readonly MaterialPropertyBlock PropsStore = new();
        }

        /// <summary>
        /// Set by a render backend that draws immediate submissions (Amoebius's GL renderer). Off headless, so tests
        /// and soaks keep only the bounded recorder above.
        /// </summary>
        public static bool CaptureImmediateDraws;

        /// <summary>
        /// The shaders (by name) whose translation reads URP's opaque copy or depth copy (_CameraOpaqueTexture,
        /// _CameraDepthTexture). A render backend takes the copies only in a frame that draws one of them.
        /// </summary>
        public static readonly HashSet<string> SceneCopyShaders = new(StringComparer.Ordinal);

        static readonly List<ImmediateDraw> _frameDraws = new();
        static int _frameDrawsUsed, _frameDrawsFrame = -1;

        static void Capture(in RenderParams rparams, Mesh mesh, int submesh, CosmicShore.Engine.Matrix4x4[] matrices, int count)
        {
            lock (_gate)
            {
                // Unity draws an immediate submission in the frame it was made, then forgets it.
                if (_frameDrawsFrame != Time.frameCount) { _frameDrawsFrame = Time.frameCount; _frameDrawsUsed = 0; }
                if (_frameDrawsUsed == _frameDraws.Count) _frameDraws.Add(new ImmediateDraw());
                var d = _frameDraws[_frameDrawsUsed++];
                d.Params = rparams;
                d.Mesh = mesh;
                d.Submesh = submesh;
                if (d.Matrices.Length < count) d.Matrices = new CosmicShore.Engine.Matrix4x4[Math.Max(count, d.Matrices.Length * 2)];
                Array.Copy(matrices, 0, d.Matrices, 0, count);
                d.Count = count;
                if (rparams.matProps != null && !rparams.matProps.isEmpty)
                {
                    d.PropsStore.CopyFrom(rparams.matProps);
                    d.Props = d.PropsStore;
                }
                else d.Props = null;
            }
        }

        /// <summary>
        /// The renderer's read of this frame's immediate draws (<see cref="RenderMesh"/>, <see cref="RenderMeshInstanced(in RenderParams, Mesh, int, CosmicShore.Engine.Matrix4x4[], int, int)"/>).
        /// Appends them to <paramref name="into"/>; nothing from an earlier frame is returned.
        /// </summary>
        // Draws handed over while a frame was being rendered (a render pass's DrawMesh): kept for the next
        // frame's scene, then forgotten. Two lists swap so the one the renderer reads is not written meanwhile.
        static List<ImmediateDraw> _carry = new(), _carryDrawn = new();
        static readonly List<ImmediateDraw> _carryPool = new();
        static int _carryFrame = -1;

        /// <summary>
        /// One mesh for the NEXT frame's scene draw. For a draw recorded after this frame's scene was drawn
        /// (a script render pass's DrawMesh), which <see cref="RenderMesh"/> would forget at the frame's end.
        /// </summary>
        public static void RenderMeshNextFrame(in RenderParams rparams, Mesh mesh, int submeshIndex, CosmicShore.Engine.Matrix4x4 objectToWorld)
        {
            if (mesh is null || rparams.material == null) return;
            lock (_gate)
            {
                ImmediateDraw d;
                if (_carryPool.Count > 0) { d = _carryPool[^1]; _carryPool.RemoveAt(_carryPool.Count - 1); }
                else d = new ImmediateDraw();
                d.Params = rparams;
                d.Mesh = mesh;
                d.Submesh = submeshIndex;
                if (d.Matrices.Length < 1) d.Matrices = new CosmicShore.Engine.Matrix4x4[1];
                d.Matrices[0] = objectToWorld;
                d.Count = 1;
                if (rparams.matProps != null && !rparams.matProps.isEmpty)
                {
                    d.PropsStore.CopyFrom(rparams.matProps);
                    d.Props = d.PropsStore;
                }
                else d.Props = null;
                _carry.Add(d);
            }
        }

        public static void CollectImmediateDraws(List<ImmediateDraw> into)
        {
            lock (_gate)
            {
                // Last collect's carried draws are done with; this frame's are whatever was handed over since.
                // Once a frame (every camera of the frame is offered the same carried draws).
                if (_carryFrame != Time.frameCount)
                {
                    _carryFrame = Time.frameCount;
                    _carryPool.AddRange(_carryDrawn);
                    _carryDrawn.Clear();
                    (_carry, _carryDrawn) = (_carryDrawn, _carry);
                }
                into.AddRange(_carryDrawn);
                if (_frameDrawsFrame != Time.frameCount) return;
                for (int i = 0; i < _frameDrawsUsed; i++) into.Add(_frameDraws[i]);
            }
        }
}
}
