using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where Bloomrush's AI Mantas fly, and nothing else: the autopilot keeps its own speed and abilities. While their
    /// team does not hold the nucleus they cross it, laying trail to claim it; while it does they go for the nearest
    /// omni crystal, which sets their bombs off, and come back when the claim is lost. Server only, like the autopilots.
    /// </summary>
    public sealed class BloomrushPilots
    {
        sealed class Seat
        {
            public IPlayer Player;
            public Transform Hull;
            public AIPilot Autopilot;
            public System.Random Rng;
            public Vector3 LayPoint;
            public float RepickAt;
        }

        readonly List<Seat> _seats = new();
        Cell _cell;
        float _radiusFraction, _arriveDistance, _repickSeconds;

        public void Arm(GameDataSO gameData, Cell cell, float radiusFraction, float arriveDistance, float repickSeconds)
        {
            Disarm();
            if (!cell || gameData.Players == null) return;
            _cell = cell;
            _radiusFraction = radiusFraction;
            _arriveDistance = arriveDistance;
            _repickSeconds = repickSeconds;

            for (int i = 0; i < gameData.Players.Count; i++)
            {
                var p = gameData.Players[i];
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null || !status.Transform) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                if (status is not Component c || !c || !c.TryGetComponent(out AIPilot autopilot)) continue;

                var seat = new Seat
                {
                    Player = p,
                    Hull = status.Transform,
                    Autopilot = autopilot,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + (int)GameModes.Bloomrush)),
                };
                _seats.Add(seat);
                autopilot.SetExternalTargetProvider(() => Steer(seat));
            }
        }

        /// <summary>Hands every autopilot back. Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _seats.Count; i++)
                if (_seats[i].Autopilot) _seats[i].Autopilot.ClearExternalTargetProvider();
            _seats.Clear();
        }

        Vector3 Steer(Seat seat)
        {
            if (!_cell || !seat.Hull) return seat.LayPoint;
            var from = seat.Hull.position;
            if (_cell.TryGetNucleusClaim(out var holder) && holder == seat.Player.Domain &&
                TryNearestOmni(from, seat.Player.Domain, out var crystal))
                return crystal;

            if (Time.time >= seat.RepickAt || (from - seat.LayPoint).sqrMagnitude < _arriveDistance * _arriveDistance)
            {
                seat.LayPoint = _cell.transform.position +
                                PointInBall(seat.Rng, _cell.NucleusWorldRadius * _radiusFraction);
                seat.RepickAt = Time.time + _repickSeconds;
            }
            return seat.LayPoint;
        }

        /// <summary>A point spread evenly through a ball of <paramref name="radius"/> round the origin.</summary>
        public static Vector3 PointInBall(System.Random rng, float radius)
        {
            float y = (float)(rng.NextDouble() * 2.0 - 1.0);
            float angle = (float)(rng.NextDouble() * 2.0 * Mathf.PI);
            float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
            float r = radius * Mathf.Pow((float)rng.NextDouble(), 1f / 3f);
            return new Vector3(ring * Mathf.Cos(angle), y, ring * Mathf.Sin(angle)) * r;
        }

        // Manager-spawned crystals only, as RampageObjectiveProvider: never a creature's heart or a team crystal.
        static bool TryNearestOmni(Vector3 from, Domains domain, out Vector3 position)
        {
            position = default;
            float best = float.MaxValue;
            var crystals = Crystal.Active;
            for (int i = 0; i < crystals.Count; i++)
            {
                var c = crystals[i];
                if (!c || c.CrystalManager == null || !c.CanBeCollected(domain)) continue;
                float sqr = (c.transform.position - from).sqrMagnitude;
                if (sqr >= best) continue;
                best = sqr;
                position = c.transform.position;
            }
            return best < float.MaxValue;
        }
    }
}
