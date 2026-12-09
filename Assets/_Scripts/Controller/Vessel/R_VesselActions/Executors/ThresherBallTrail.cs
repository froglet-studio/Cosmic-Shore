using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where and how the Thresher's Mass Mode ball trail lays its tiles (<see cref="ThresherExecutor"/>'s ball lay). Its
    /// own file so the executor does not grow (<c>check_agent_first.py</c>). Unity-free maths, so it is testable.
    ///
    /// <para><b>Placement.</b> One tile every <c>spacing</c> of the ball's travel, at that exact distance along its path,
    /// across every segment the ball moves in (the chain step AND the boost's carry of the rig: two segments a frame
    /// in a slingshot boost).</para>
    ///
    /// <para><b>Facing (Caleb's fly test, 2026-12-09).</b> Each tile's long axis points from the tile before it, so
    /// the tiles stay lined up along the ribbon they form. Facing used to be each segment's own direction, and a boosted
    /// frame has two segments at different angles (the ball's swing, then the carry along the launch), so neighbouring
    /// tiles came out at unrelated yaws. The first tile, or one after a break, faces its segment.</para>
    ///
    /// <para><b>Up.</b> The last tile's up, turned by the hull's own rotation since then (a deliberate roll twists the
    /// ribbon) and carried onto this tile's facing (parallel transport), so the ball's swing does not spin the tiles
    /// (Caleb's fly test, 2026-11-18).</para>
    /// </summary>
    public sealed class ThresherBallTrail
    {
        float _owed;              // travel since the last tile
        Vector3 _lastTile;        // where the last tile was laid
        Vector3 _lastTo;          // where the last segment ended
        bool _hasLast;            // the path is unbroken since _lastTile
        Vector3 _up;              // the carried up; zero = seed afresh
        Quaternion _shipRot = Quaternion.identity;   // the hull's rotation at the last tile

        /// <summary>Start a new ribbon (Mass Mode toggled, a re-init): the next tile seeds its own facing and up.</summary>
        public void Reset()
        {
            _owed = 0f;
            _hasLast = false;
            _up = Vector3.zero;
        }

        /// <summary>
        /// The tiles owed for the ball moving <paramref name="from"/> → <paramref name="to"/>, appended to
        /// <paramref name="tiles"/> (position, facing, up), at most <paramref name="maxTiles"/>; the excess is dropped
        /// (a hitch never dumps a burst). A segment that does not start where the last one ended (the pen was up: both
        /// triggers held, a pivot, a carry with no lay) breaks the ribbon.
        /// </summary>
        public void Plan(Vector3 from, Vector3 to, float spacing, int maxTiles, Quaternion shipRot, Vector3 shipPosition,
                         List<(Vector3 pos, Vector3 facing, Vector3 up)> tiles)
        {
            if (spacing <= 1e-4f) return;
            if (_hasLast && (from - _lastTo).sqrMagnitude > spacing * spacing) Reset();
            _lastTo = to;

            Vector3 path = to - from;
            float length = path.magnitude;
            if (length < 1e-4f) return;
            Vector3 dir = path / length;

            // The hull's own turn since the last tile rides along on the carried up.
            Quaternion shipTurn = shipRot * Quaternion.Inverse(_shipRot);

            float next = spacing - _owed;   // distance into this segment of the next tile
            int laid = 0;
            while (next <= length && laid < maxTiles)
            {
                Vector3 pos = from + dir * next;
                Vector3 facing = dir;
                if (_hasLast)
                {
                    Vector3 chord = pos - _lastTile;
                    if (chord.sqrMagnitude > 1e-6f) facing = chord.normalized;
                }
                _up = Up(shipTurn * _up, facing, shipPosition - pos);
                shipTurn = Quaternion.identity;   // the turn is spent on the first tile
                _shipRot = shipRot;
                tiles.Add((pos, facing, _up));
                _lastTile = pos;
                _hasLast = true;
                laid++;
                next += spacing;
            }
            // Travel past the last tile is owed to the next one; capped tiles are dropped, not owed.
            _owed = Mathf.Min(length - (next - spacing), spacing);
        }

        /// <summary>
        /// The ball trail's up: <paramref name="previousUp"/> carried onto <paramref name="dir"/> (parallel transport).
        /// The first lay, or one whose path runs along the old up, seeds from the direction to the ship.
        /// </summary>
        public static Vector3 Up(Vector3 previousUp, Vector3 dir, Vector3 towardShip)
        {
            Vector3 up = Vector3.ProjectOnPlane(previousUp, dir);
            if (up.sqrMagnitude > 0.04f) return up.normalized;
            up = Vector3.ProjectOnPlane(towardShip, dir);
            if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.up, dir);
            if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.forward, dir);
            return up.normalized;
        }

        /// <summary>
        /// The fleet's own-fresh-trail rule across a planted spin (Caleb's fly test, 2026-12-09): mass this hull laid
        /// within <paramref name="grace"/> BEFORE the plant stays fresh to its chain and ball while the spin lasts, and
        /// for <paramref name="grace"/> after it ends. A quick plant puts the ball on the end of the trail it just laid,
        /// and the spin outlasts the 1 s grace, so the chain used to armour those few tiles at the sling point.
        /// <paramref name="plantTime"/> below zero means no plant.
        /// </summary>
        public static bool FreshAtPlant(float timeCreated, float plantTime, float freshUntil, float grace, float now) =>
            plantTime >= 0f && now < freshUntil && timeCreated >= plantTime - grace && timeCreated <= plantTime;
    }
}
