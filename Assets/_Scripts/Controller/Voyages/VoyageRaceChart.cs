using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's map as the screens draw it: the four cells at their real size, each Ark's lane from her place in
    /// Tollmoor through her routes' hoops to her berth in every stop, the hoops still to sail (the squad's next one marked),
    /// and every Ark where she is. Flat, in race units: <c>x</c> runs from Tollmoor's centre toward Gullbone, <c>y</c> to the
    /// right of that line. The run fills it (<c>VoyageRun.FillRaceChart</c>); the race HUD draws it as a round minimap
    /// centred on the pilot and turned with the camera (Shombith, 2026-12-01: "the map should be inside a circular thing
    /// lets say like GTA"), the pause menu as the whole course across (<c>VoyageRaceChartGraphic</c>). One scale both ways,
    /// so a cell is drawn round. Nothing here is worded except the cell names the run puts in.
    /// </summary>
    public sealed class VoyageRaceChart
    {
        public const int Cells = ArkRaceRoutes.Legs + 1;
        public const int Arks = ArkRaceRoutes.Arks;

        /// <summary>One hoop still to sail: where, whose, and whether it is the squad's next one.</summary>
        public struct Hoop
        {
            public Vector2 At;
            public int Ark;
            public bool Next;
        }

        public readonly Vector2[] CellAt = new Vector2[Cells];
        public readonly string[] CellName = new string[Cells];
        /// <summary>Each cell's membrane radius, race units.</summary>
        public readonly float[] CellRadius = new float[Cells];

        /// <summary>Each Ark's lane: from her place in Tollmoor through every hoop of her three routes to Gullbone.</summary>
        public readonly List<Vector2>[] Lanes = { new(), new(), new() };
        public readonly List<Hoop> Hoops = new();

        public readonly Vector2[] ArkAt = new Vector2[Arks];
        /// <summary>Each Ark's heading on the chart (unit).</summary>
        public readonly Vector2[] ArkHeading = new Vector2[Arks];
        public readonly Color[] ArkColor = new Color[Arks];
        public readonly bool[] ArkYou = new bool[Arks];
        public readonly bool[] ArkOut = new bool[Arks];
        /// <summary>Each Ark's place in the standings, from 1 (0: out).</summary>
        public readonly int[] ArkPlace = new int[Arks];
        /// <summary>Each Ark's pass pulse, 1 as she passes another and falling to 0 (Shombith, 2026-12-03: "announce the
        /// passing etc in the toast and in the map").</summary>
        public readonly float[] ArkPulse = new float[Arks];
        /// <summary>Every crew vessel the run knows of (the squad's wingmates, the other Arks' crews): where, and whose.</summary>
        public readonly List<Crew> Crews = new();

        /// <summary>One vessel of an Ark's crew on the chart.</summary>
        public struct Crew
        {
            public Vector2 At;
            public int Ark;
        }

        /// <summary>The cell the squad's Ark makes for next (its stop), 0-3.</summary>
        public int NextCell;

        /// <summary>The world frame the chart was projected in (Tollmoor's centre, the unit toward Gullbone and the unit to
        /// its right), so a screen can place what moves every frame (the camera) on it between refills.</summary>
        public Vector3 Origin, Along = Vector3.forward, Side = Vector3.right;

        /// <summary>Changes whenever the run refills it, so a drawing knows when to draw again.</summary>
        public int Version;

        public float AlongMin => CellAt[0].x - CellRadius[0];
        public float AlongMax => CellAt[Cells - 1].x + CellRadius[Cells - 1];

        /// <summary>The farthest anything lies to a side (a cell's radius at least).</summary>
        public float SideReach
        {
            get
            {
                float reach = 1f;
                for (int k = 0; k < Cells; k++) reach = Mathf.Max(reach, Mathf.Abs(CellAt[k].y) + CellRadius[k]);
                foreach (var lane in Lanes)
                    foreach (var p in lane)
                        reach = Mathf.Max(reach, Mathf.Abs(p.y));
                for (int i = 0; i < Arks; i++) reach = Mathf.Max(reach, Mathf.Abs(ArkAt[i].y));
                return reach;
            }
        }

        /// <summary>How far Ark <paramref name="ark"/> is from Tollmoor's centre to Gullbone's, 0-1 (the race strip).</summary>
        public float Share(int ark) =>
            Mathf.Clamp01(Mathf.InverseLerp(CellAt[0].x, CellAt[Cells - 1].x, ArkAt[ark].x));

        /// <summary>Empty it for a refill.</summary>
        public void Clear()
        {
            foreach (var lane in Lanes) lane.Clear();
            Hoops.Clear();
            Crews.Clear();
        }

        /// <summary>
        /// A point of the world on the chart: <paramref name="origin"/> is Tollmoor's centre, <paramref name="along"/> the unit
        /// toward Gullbone and <paramref name="side"/> the unit to its right.
        /// </summary>
        public static Vector2 Project(Vector3 world, Vector3 origin, Vector3 along, Vector3 side)
        {
            var d = world - origin;
            return new Vector2(Vector3.Dot(d, along), Vector3.Dot(d, side));
        }

        /// <summary>A point of the world on this chart, in the frame it was last filled in.</summary>
        public Vector2 Project(Vector3 world) => Project(world, Origin, Along, Side);

        /// <summary>A direction of the world on this chart (unit; ahead when it has none on the chart's plane).</summary>
        public Vector2 Heading(Vector3 forward)
        {
            var h = new Vector2(Vector3.Dot(forward, Along), Vector3.Dot(forward, Side));
            return h.sqrMagnitude > 1e-6f ? h.normalized : Vector2.right;
        }

        // ── The whole course across (the pause menu) ─────────────────────────

        /// <summary>Drawing units per race unit for the whole course in a drawing <paramref name="size"/> big, one scale
        /// both ways.</summary>
        public float FitScale(Vector2 size) =>
            Mathf.Min(size.x / Mathf.Max(1f, AlongMax - AlongMin), size.y / Mathf.Max(1f, 2f * SideReach));

        /// <summary>A chart point in a drawing <paramref name="size"/> big (its lower left at 0, 0, y up): Tollmoor at the
        /// left, the right of the course down, the whole course centred.</summary>
        public Vector2 ToFit(Vector2 p, Vector2 size)
        {
            float s = FitScale(size);
            float mid = (AlongMin + AlongMax) * 0.5f;
            return new Vector2(size.x * 0.5f + (p.x - mid) * s, size.y * 0.5f - p.y * s);
        }

        // ── The round minimap (the race HUD) ─────────────────────────────────

        /// <summary>A chart point on the minimap before it is turned: Gullbone up, the right of the course right, Tollmoor's
        /// centre at 0, 0, <paramref name="pixelsPerUnit"/> drawing units a race unit.</summary>
        public static Vector2 ToRadar(Vector2 p, float pixelsPerUnit) => new(p.y * pixelsPerUnit, p.x * pixelsPerUnit);

        /// <summary>Degrees (anticlockwise) the minimap turns so <paramref name="heading"/> (on the chart) points up.</summary>
        public static float RadarTurn(Vector2 heading) => Mathf.Atan2(heading.y, heading.x) * Mathf.Rad2Deg;

        /// <summary>A heading on the chart in a drawing (unit): across (<paramref name="radar"/> false), or on the minimap
        /// before it is turned.</summary>
        public static Vector2 HeadingInDrawing(Vector2 heading, bool radar)
        {
            var h = radar ? new Vector2(heading.y, heading.x) : new Vector2(heading.x, -heading.y);
            return h.sqrMagnitude > 1e-6f ? h.normalized : (radar ? Vector2.up : Vector2.right);
        }
    }
}
