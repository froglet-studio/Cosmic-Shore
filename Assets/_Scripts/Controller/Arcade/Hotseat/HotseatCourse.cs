using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat's course, pure (HOTSEAT.md): the closed, irregular loop the nucleus travels and the obstacles round it, all
    /// from one seed, so every peer builds the same course. The loop starts at the origin, where the match starts; each
    /// obstacle is a handful of big blocks.
    /// </summary>
    public sealed class HotseatCourse
    {
        /// <summary>One block of an obstacle, relative to the course's origin.</summary>
        public readonly struct Block
        {
            public readonly Vector3 Position, Scale;
            public readonly Quaternion Rotation;
            /// <summary>The middle of the whole obstacle: what to fly round.</summary>
            public readonly Vector3 Centre;
            public Block(Vector3 position, Quaternion rotation, Vector3 scale, Vector3 centre) =>
                (Position, Rotation, Scale, Centre) = (position, rotation, scale, centre);
        }

        const int Samples = 256;
        const int PlacementTries = 40;
        const float ObstacleGap = 60f;         // clear space between two obstacles' bounding spheres
        const float ObstacleReach = 210f;      // the biggest obstacle's bounding radius
        const float NearPathShare = 0.55f;     // the rest are scattered wide, to fill the middle of the loop

        readonly Vector3[] _points = new Vector3[Samples + 1];
        readonly float[] _along = new float[Samples + 1];

        public readonly List<Block> Blocks = new();
        public int ObstaclesPlaced { get; private set; }
        public float Length => _along[Samples];

        public HotseatCourse(int seed, float reach, int obstacles, float nearPath, float scatter, float startClear)
        {
            var random = new System.Random(seed);
            BuildPath(random, reach);
            PlaceObstacles(random, obstacles, nearPath, scatter, startClear);
        }

        /// <summary>The nucleus's place after travelling <paramref name="distance"/> along the loop, round and round.</summary>
        public Vector3 PointAt(float distance)
        {
            distance = Mathf.Repeat(distance, Length);
            int i = Array.BinarySearch(_along, distance);
            if (i < 0) i = ~i - 1;
            i = Mathf.Clamp(i, 0, Samples - 1);
            return Vector3.Lerp(_points[i], _points[i + 1], (distance - _along[i]) / (_along[i + 1] - _along[i]));
        }

        /// <summary>A ring whose radius and height swell and dip at a few unrelated rates: closed, and never a circle.
        /// Sized so its farthest point is <paramref name="reach"/> from the start.</summary>
        void BuildPath(System.Random random, float reach)
        {
            float Phase() => (float)random.NextDouble() * 2f * Mathf.PI;
            float a = Phase(), b = Phase(), c = Phase(), d = Phase(), e = Phase(), f = Phase();
            Vector3 Raw(float t)
            {
                float r = 1f + 0.28f * Mathf.Cos(2f * t + a) + 0.24f * Mathf.Cos(3f * t + b) + 0.1f * Mathf.Cos(5f * t + c);
                float y = 0.3f * Mathf.Sin(t + d) + 0.28f * Mathf.Sin(2f * t + e) + 0.14f * Mathf.Sin(3f * t + f);
                return new Vector3(r * Mathf.Cos(t), y, r * Mathf.Sin(t));
            }

            var start = Raw(0f);
            float farthest = 0f;
            for (int i = 0; i < Samples; i++)
            {
                _points[i] = Raw(2f * Mathf.PI * i / Samples) - start;
                farthest = Mathf.Max(farthest, _points[i].magnitude);
            }
            _points[Samples] = _points[0];
            for (int i = 0; i <= Samples; i++)
            {
                _points[i] *= reach / farthest;
                if (i > 0) _along[i] = _along[i - 1] + Vector3.Distance(_points[i - 1], _points[i]);
            }
        }

        void PlaceObstacles(System.Random random, int count, float nearPath, float scatter, float startClear)
        {
            float Next() => (float)random.NextDouble();
            Vector3 Direction()
            {
                float z = 2f * Next() - 1f, turn = 2f * Mathf.PI * Next(), ring = Mathf.Sqrt(1f - z * z);
                return new Vector3(ring * Mathf.Cos(turn), ring * Mathf.Sin(turn), z);
            }

            var centres = new List<Vector3>(count);
            float apart = 2f * ObstacleReach + ObstacleGap;
            for (int k = 0; k < count; k++)
            {
                float spread = k < count * NearPathShare ? nearPath : scatter;
                for (int attempt = 0; attempt < PlacementTries; attempt++)
                {
                    var centre = PointAt(Next() * Length) + Direction() * (spread * Next());
                    bool clear = centre.magnitude >= startClear + ObstacleReach;
                    for (int j = 0; j < centres.Count && clear; j++)
                        clear = (centres[j] - centre).sqrMagnitude >= apart * apart;
                    if (!clear) continue;
                    centres.Add(centre);
                    AddShape(k % 4, centre, Quaternion.AngleAxis(360f * Next(), Direction()));
                    break;
                }
            }
            ObstaclesPlaced = centres.Count;
        }

        void AddShape(int shape, Vector3 centre, Quaternion turn)
        {
            void Add(Vector3 at, Quaternion local, Vector3 scale) =>
                Blocks.Add(new Block(centre + turn * at, turn * local, scale, centre));

            switch (shape)
            {
                case 0:   // a wall, 4 x 3 blocks
                    for (int x = 0; x < 4; x++)
                    for (int y = 0; y < 3; y++)
                        Add(new Vector3((x - 1.5f) * 70f, (y - 1f) * 70f, 0f), Quaternion.identity, new Vector3(68f, 68f, 18f));
                    break;
                case 1:   // a pillar
                    for (int y = 0; y < 5; y++)
                        Add(new Vector3(0f, (y - 2f) * 80f, 0f), Quaternion.identity, new Vector3(60f, 78f, 60f));
                    break;
                case 2:   // a triangle, open in the middle
                    for (int side = 0; side < 3; side++)
                    {
                        var spin = Quaternion.AngleAxis(120f * side, Vector3.forward);
                        for (int x = 0; x < 3; x++)
                            Add(spin * new Vector3((x - 1f) * 80f, -90f, 0f), spin, new Vector3(78f, 30f, 30f));
                    }
                    break;
                default:  // three rocks
                    for (int rock = 0; rock < 3; rock++)
                    {
                        var spin = Quaternion.AngleAxis(120f * rock, Vector3.forward);
                        Add(spin * new Vector3(0f, 110f, 0f), Quaternion.Euler(35f + 40f * rock, 20f, 50f * rock),
                            Vector3.one * (65f + 15f * rock));
                    }
                    break;
            }
        }
    }
}
