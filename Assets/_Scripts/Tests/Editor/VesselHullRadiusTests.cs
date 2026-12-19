using NUnit.Framework;
using UnityEngine;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// <see cref="PrismOcclusionCorridor.MeasureCircumscribedRadius"/> measures the hull only. Bug Ledger
    /// E-b9faca746a: the Starling's free-flying swarm members, parented under the vessel, were counted as hull
    /// and the vessel measured 1,710 world units.
    /// </summary>
    public class VesselHullRadiusTests
    {
        GameObject _vessel;
        Mesh _cube;

        [SetUp]
        public void SetUp()
        {
            _vessel = new GameObject("TestVessel");
            var primitive = GameObject.CreatePrimitive(PrimitiveType.Cube);
            _cube = primitive.GetComponent<MeshFilter>().sharedMesh;
            Object.DestroyImmediate(primitive);
        }

        [TearDown]
        public void TearDown() => Object.DestroyImmediate(_vessel);

        GameObject AddMesh(Transform parent, Vector3 localPosition, string name)
        {
            var go = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
            go.GetComponent<MeshFilter>().sharedMesh = _cube;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPosition;
            return go;
        }

        // A unit cube at the origin: its farthest corner is at 0.5 * sqrt(3).
        static readonly float HullRadius = 0.5f * Mathf.Sqrt(3f);

        [Test]
        public void FarChildUnderNotVesselHull_IsNotMeasured()
        {
            AddMesh(_vessel.transform, Vector3.zero, "Hull");
            var swarm = new GameObject("Swarm", typeof(NotVesselHull));
            swarm.transform.SetParent(_vessel.transform, false);
            AddMesh(swarm.transform, new Vector3(1700f, 0f, 0f), "Member");

            Assert.AreEqual(HullRadius, PrismOcclusionCorridor.MeasureCircumscribedRadius(_vessel.transform), 1e-3f);
        }

        [Test]
        public void FarChildWithoutMarker_IsStillMeasured()
        {
            // The negative control: without the marker the far mesh is hull, so a stray oversized mesh is still caught.
            AddMesh(_vessel.transform, Vector3.zero, "Hull");
            AddMesh(_vessel.transform, new Vector3(1700f, 0f, 0f), "Stray");

            Assert.Greater(PrismOcclusionCorridor.MeasureCircumscribedRadius(_vessel.transform), 1699f);
        }

        [Test]
        public void HiddenHull_IsMeasuredOnlyWhenAsked()
        {
            var hull = AddMesh(_vessel.transform, Vector3.zero, "Hull");
            hull.SetActive(false);
            var swarm = new GameObject("Swarm", typeof(NotVesselHull));
            swarm.transform.SetParent(_vessel.transform, false);
            AddMesh(swarm.transform, new Vector3(1700f, 0f, 0f), "Member");
            AddMesh(swarm.transform, new Vector3(900f, 0f, 0f), "RetiredMember").SetActive(false);

            Assert.AreEqual(0f, PrismOcclusionCorridor.MeasureCircumscribedRadius(_vessel.transform));
            Assert.AreEqual(HullRadius,
                PrismOcclusionCorridor.MeasureCircumscribedRadius(_vessel.transform, includeHidden: true), 1e-3f);
        }
    }
}
