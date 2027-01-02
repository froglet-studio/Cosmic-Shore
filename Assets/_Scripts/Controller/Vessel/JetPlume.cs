using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One engine's trail (<c>CosmicShore/JetPlume</c>): one clean beam in the style of the fleet's long tails, opening as
    /// it goes back, with streaks flying down it. <b>Its length is the distance just flown</b>, as every jet's is (a
    /// <see cref="VesselJet"/> is a trail that lives half a second): it shoots out as the vessel accelerates and reels
    /// back in as it slows. It leans through a turn. Sits at the nozzle, local +Z the way the vessel flies. Its colours come from <see cref="VesselTailAndJets"/>,
    /// like every tail and jet.
    ///
    /// <para><b>The pilot's own view tilts it down.</b> A camera dead behind the engine looks straight along the plume and
    /// would see a dot; every other player sees it straight.</para>
    /// </summary>
    [DisallowMultipleComponent, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public sealed class JetPlume : MonoBehaviour
    {
        const int Segments = 24, Streaks = 26, StreakSegments = 12;

        [Tooltip("The speed at which the tail is its authored width. Every other setting is a slider on the material (JetPlumeMaterial), live in Play mode and kept after it.")]
        [SerializeField, Min(0.1f)] float cruiseSpeed = 45f;

        static readonly int FlowId = Shader.PropertyToID("_Flow"), ShapeId = Shader.PropertyToID("_Shape"),
                            BendId = Shader.PropertyToID("_Bend"), HeadId = Shader.PropertyToID("_HeadColor"),
                            TailId = Shader.PropertyToID("_TailColor"),
                            TrailSecondsId = Shader.PropertyToID("_TrailSeconds"), MaxLengthId = Shader.PropertyToID("_MaxLength"),
                            IdleLengthId = Shader.PropertyToID("_IdleLength"), CatchUpId = Shader.PropertyToID("_CatchUpSeconds"),
                            NozzleId = Shader.PropertyToID("_NozzleRadius"), EndRadiusId = Shader.PropertyToID("_EndRadius"),
                            BendSecondsId = Shader.PropertyToID("_BendSeconds"), TiltId = Shader.PropertyToID("_OwnPilotTilt"),
                            StreakSpeedId = Shader.PropertyToID("_StreakSpeed"), BoostSwingId = Shader.PropertyToID("_BoostSwing");
        static Mesh s_mesh;

        MeshRenderer _renderer;
        MaterialPropertyBlock _props;
        IVesselStatus _status;
        Transform _root;
        Vector3 _pastForward;
        float _flow, _length;

        /// <summary>How long the plume is right now (world units).</summary>
        public float Length => _length;

        void Awake()
        {
            var owner = GetComponentInParent<VesselTailAndJets>();
            if (owner) _status = owner.GetComponent<IVesselStatus>();
        }

        void LateUpdate() =>
            Pose(_status?.Speed ?? cruiseSpeed, Time.deltaTime, VesselTailAndJets.IsOwnPilot(_status));

        public void SetColors(Color head, Color tail)
        {
            Prepare();
            _props.SetColor(HeadId, head);
            _props.SetColor(TailId, tail);
            _renderer.SetPropertyBlock(_props);
        }

        /// <summary>Advance the plume by <paramref name="dt"/> at this speed.</summary>
        public void Pose(float speed, float dt, bool ownPilot)
        {
            Prepare();
            Material look = _renderer.sharedMaterial;
            float trailSeconds = look.GetFloat(TrailSecondsId), idleLength = look.GetFloat(IdleLengthId), nozzleRadius = look.GetFloat(NozzleId);
            transform.localRotation = Quaternion.Euler(ownPilot ? -look.GetFloat(TiltId) : 0f, 0f, 0f);

            // What a trail does: new length is laid at the ship's speed, and the oldest runs out behind it.
            speed = Mathf.Max(0f, speed);
            _length += (Mathf.Min(speed * trailSeconds, look.GetFloat(MaxLengthId)) - _length) * (1f - Mathf.Exp(-dt / look.GetFloat(CatchUpId)));
            float now = Mathf.Max(idleLength, _length);
            // 0 at cruise, 1 at three times its length and beyond.
            float boost = Mathf.InverseLerp(1f, 3f, now / (cruiseSpeed * trailSeconds));
            // The streaks hang still in the world while the ship leaves them behind; at rest they idle.
            _flow = Mathf.Repeat(_flow + dt * look.GetFloat(StreakSpeedId) * Mathf.Max(speed, idleLength) / now, 1f);

            // The plume lies where the ship was: behind the way it USED to point.
            Vector3 forward = _root.forward;
            _pastForward = Vector3.Lerp(_pastForward, forward, 1f - Mathf.Exp(-dt / look.GetFloat(BendSecondsId)));
            Vector3 bend = transform.InverseTransformDirection(forward - _pastForward) * (now * Mathf.Lerp(1f, look.GetFloat(BoostSwingId), boost));

            float tail = Mathf.Max(nozzleRadius, look.GetFloat(EndRadiusId) * Mathf.Sqrt(now / (cruiseSpeed * trailSeconds)));
            // The shader moves every vertex, so the mesh's own bounds say nothing about where it is drawn.
            _renderer.localBounds = new Bounds(new Vector3(0f, 0f, -now * 0.5f), new Vector3(now * 2f + tail * 2f, now * 2f + tail * 2f, now + tail * 2f));
            _props.SetFloat(FlowId, _flow);
            _props.SetVector(ShapeId, new Vector4(now, nozzleRadius, tail, boost));
            _props.SetVector(BendId, bend);
            _renderer.SetPropertyBlock(_props);
        }

        void Prepare()
        {
            if (_props != null) return;
            _props = new MaterialPropertyBlock();
            _renderer = GetComponent<MeshRenderer>();
            _root = transform.parent ? transform.parent : transform;
            _pastForward = _root.forward;
            if (!s_mesh) s_mesh = Build();
            GetComponent<MeshFilter>().sharedMesh = s_mesh;
        }

        /// <summary>One mesh for every plume; the vertex layout is described in JetPlumeShader.shader.</summary>
        public static Mesh Build()
        {
            var points = new List<Vector3>();
            var seeds = new List<Vector4>();
            var tris = new List<int>();

            for (int s = 0; s <= Segments; s++)
            {
                float down = (float)s / Segments;
                points.Add(new Vector3(-1f, down)); points.Add(new Vector3(1f, down));
                seeds.Add(Vector4.zero); seeds.Add(Vector4.zero);
                if (s < Segments) AddQuad(tris, s * 2);
            }

            var random = new System.Random(5);
            for (int w = 0; w < Streaks; w++)
            {
                // Golden-angle spacing: even all round, no two neighbours in step.
                var seed = new Vector4((w + 0.5f) / Streaks, Mathf.Repeat(w * 0.618034f, 1f),
                                       0.85f * Mathf.Sqrt((float)random.NextDouble()), 0.7f + 0.5f * (float)random.NextDouble());
                // Many short pieces, so a streak curves with the beam when the ship turns.
                for (int s = 0; s <= StreakSegments; s++)
                {
                    if (s < StreakSegments) AddQuad(tris, points.Count);
                    float along = 2f * s / StreakSegments - 1f;
                    points.Add(new Vector3(along, -1f)); points.Add(new Vector3(along, 1f));
                    seeds.Add(seed); seeds.Add(seed);
                }
            }

            var mesh = new Mesh { name = "JetPlume", hideFlags = HideFlags.DontSave };
            mesh.SetVertices(points);
            mesh.SetUVs(0, seeds);
            mesh.SetTriangles(tris, 0);
            mesh.UploadMeshData(false);
            return mesh;
        }

        static void AddQuad(List<int> tris, int first) =>
            tris.AddRange(new[] { first, first + 1, first + 2, first + 1, first + 3, first + 2 });
    }
}
