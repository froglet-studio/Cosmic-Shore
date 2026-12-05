using System;
using CosmicShore.Engine;
using Object = CosmicShore.Engine.Object;

namespace CosmicShore.Tests;

// The camera's stereo pair (Camera.GetStereoViewMatrix / GetStereoProjectionMatrix, Unity's contract): two parallel cameras, an
// off-axis frustum each, meeting at stereoConvergence. The closed form checked here: a point at depth Z, X to the right of the camera,
// lands at normalised x = m00 * (X / Z + x_e * (1 / C - 1 / Z)) for the eye at x_e (X cancels x_e at Z = C, and a point at infinity is
// m00 * x_e / C), the same row in both eyes, and the mono matrices are untouched.
public class StereoCameraTests : IDisposable
{
    readonly GameLoop _loop = new();
    public void Dispose() => _loop.Dispose();

    static Camera MakeCamera(float separation, float convergence, float aspect = 16f / 9f)
    {
        var cam = new GameObject("stereo").AddComponent<Camera>();
        cam.fieldOfView = 60f;
        cam.aspect = aspect;
        cam.nearClipPlane = 0.5f;
        cam.farClipPlane = 5000f;
        cam.stereoSeparation = separation;
        cam.stereoConvergence = convergence;
        return cam;
    }

    static Vector2 Ndc(Matrix4x4 view, Matrix4x4 proj, Vector3 world)
    {
        var clip = proj * (view * new Vector4(world.x, world.y, world.z, 1f));
        return new Vector2(clip.x / clip.w, clip.y / clip.w);
    }

    [Fact]
    public void ThePlaneIsAtTheScreenInBothEyes_AndNearerPopsFartherSinks()
    {
        var cam = MakeCamera(0.2f, 16f);
        var l = (Camera.StereoscopicEye.Left);
        var r = (Camera.StereoscopicEye.Right);
        foreach (float x in new[] { -6f, 0f, 3.5f })
        {
            var at = new Vector3(x, 1.5f, 16f);
            var nl = Ndc(cam.GetStereoViewMatrix(l), cam.GetStereoProjectionMatrix(l), at);
            var nr = Ndc(cam.GetStereoViewMatrix(r), cam.GetStereoProjectionMatrix(r), at);
            Assert.Equal(nl.x, nr.x, 5);                // zero parallax on the plane
            Assert.Equal(nl.y, nr.y, 6);                // and never any vertical difference
        }
        float Disparity(float z)
        {
            var at = new Vector3(2f, 0.5f, z);
            return Ndc(cam.GetStereoViewMatrix(r), cam.GetStereoProjectionMatrix(r), at).x - Ndc(cam.GetStereoViewMatrix(l), cam.GetStereoProjectionMatrix(l), at).x;
        }
        Assert.True(Disparity(8f) < 0f);                // nearer than the plane: crossed, out of the screen
        Assert.True(Disparity(64f) > 0f);               // farther: uncrossed, into the screen
    }

    [Fact]
    public void TheDisparityIsTheClosedForm_AtDepthsFromNearToInfinity()
    {
        const float sep = 0.3f, c = 25f;
        var cam = MakeCamera(sep, c);
        float m00 = cam.projectionMatrix.m00;
        foreach (float z in new[] { 2f, 5f, 25f, 90f, 700f })
        foreach (float x in new[] { -0.7f * z, 0.1f * z })
        {
            var at = new Vector3(x, 0.2f * z, z);
            var nl = Ndc(cam.GetStereoViewMatrix(Camera.StereoscopicEye.Left), cam.GetStereoProjectionMatrix(Camera.StereoscopicEye.Left), at);
            var nr = Ndc(cam.GetStereoViewMatrix(Camera.StereoscopicEye.Right), cam.GetStereoProjectionMatrix(Camera.StereoscopicEye.Right), at);
            float expected = m00 * sep * (1f / c - 1f / z);
            Assert.Equal(expected, nr.x - nl.x, 5);
            Assert.Equal(m00 * (x / z - 0.5f * sep * (1f / c - 1f / z)), nl.x, 5);   // the left eye alone: x_e = -sep / 2
        }
    }

    [Fact]
    public void TheEyesAreParallel_AndMonoIsUntouched()
    {
        var cam = MakeCamera(0.4f, 10f);
        cam.transform.position = new Vector3(3f, 2f, -7f);
        cam.transform.rotation = Quaternion.Euler(10f, 35f, 0f);
        var mono = cam.worldToCameraMatrix;
        var monoProj = cam.projectionMatrix;
        var vl = cam.GetStereoViewMatrix(Camera.StereoscopicEye.Left);
        var vr = cam.GetStereoViewMatrix(Camera.StereoscopicEye.Right);
        // The rotation block is the camera's own in both eyes: parallel axes, never toe-in; only the translation moves, along the right axis.
        for (int row = 0; row < 3; row++)
        for (int col = 0; col < 3; col++)
        {
            Assert.Equal(mono[row, col], vl[row, col], 6);
            Assert.Equal(mono[row, col], vr[row, col], 6);
        }
        var between = cam.GetStereoEyePosition(Camera.StereoscopicEye.Right) - cam.GetStereoEyePosition(Camera.StereoscopicEye.Left);
        Assert.Equal(0.4f, between.magnitude, 5);
        Assert.Equal(0f, Vector3.Dot(between.normalized, cam.transform.forward), 5);
        Assert.Equal(1f, Vector3.Dot(between.normalized, cam.transform.right), 5);
        // Drawing for an eye answers with that eye's matrices and then gives the mono ones back.
        cam.RenderEye(Camera.StereoscopicEye.Right, () =>
        {
            Assert.Equal(vr.m03, cam.worldToCameraMatrix.m03, 6);
            Assert.Equal(cam.GetStereoProjectionMatrix(Camera.StereoscopicEye.Right).m02, cam.projectionMatrix.m02, 6);
            Assert.Equal(Camera.MonoOrStereoscopicEye.Right, cam.RenderingEye);
        });
        Assert.Equal(mono.m03, cam.worldToCameraMatrix.m03, 6);
        Assert.Equal(monoProj.m02, cam.projectionMatrix.m02, 6);
        Assert.Equal(Camera.MonoOrStereoscopicEye.Mono, cam.RenderingEye);
    }

    [Fact]
    public void ZeroSeparation_GivesTheMonoPictureInBothEyes()
    {
        var cam = MakeCamera(0f, 16f);
        foreach (var eye in new[] { Camera.StereoscopicEye.Left, Camera.StereoscopicEye.Right })
        {
            var v = cam.GetStereoViewMatrix(eye);
            var p = cam.GetStereoProjectionMatrix(eye);
            for (int i = 0; i < 4; i++)
            for (int j = 0; j < 4; j++)
            {
                Assert.Equal(cam.worldToCameraMatrix[i, j], v[i, j], 7);
                Assert.Equal(cam.projectionMatrix[i, j], p[i, j], 7);
            }
        }
    }

    [Fact]
    public void AnOrthographicCamera_KeepsItsProjection_AndAScreenRenderTextureCameraIsNotStereo()
    {
        var cam = MakeCamera(0.3f, 10f);
        cam.orthographic = true;
        Assert.Equal(cam.projectionMatrix.m02, cam.GetStereoProjectionMatrix(Camera.StereoscopicEye.Left).m02, 7);
        var persp = MakeCamera(0.3f, 10f);
        Camera.StereoOutput = true;
        try
        {
            Assert.True(persp.stereoEnabled);
            persp.stereoTargetEye = Camera.StereoTargetEyeMask.None;
            Assert.False(persp.stereoEnabled);
        }
        finally { Camera.StereoOutput = false; }
        Assert.False(MakeCamera(0.3f, 10f).stereoEnabled);
    }
}

public class StereoPostTests
{
    [Fact]
    public void PaniniMagnifiesAHorizontalShift_AtLeastByItsCrop_AndNotAtAllWhenOff()
    {
        var off = new CosmicShore.Render.PostSettings { TanHalfFovX = 1.0264f, TanHalfFovY = 0.5774f };
        Assert.Equal(1f, CosmicShore.Render.PostPass.PaniniParallaxScale(off));
        float last = 1f;
        foreach (float d in new[] { 0.1f, 0.4f, 0.8f, 1f })
        {
            var on = off;
            on.Panini = true; on.PaniniDistance = d; on.PaniniCropToFit = 1f;
            float scale = CosmicShore.Render.PostPass.PaniniParallaxScale(on);
            Assert.True(scale >= 1f / CosmicShore.Render.PostPass.PaniniCropScale(on) - 1e-3f);   // at least the middle's magnification
            Assert.True(scale >= last);                                                           // a stronger projection widens it more
            last = scale;
        }
    }
}
