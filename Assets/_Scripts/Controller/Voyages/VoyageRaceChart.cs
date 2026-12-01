using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's map as the screens draw it (Shombith, 2026-12-01, the plan page's race chart: "this in the game should be
    /// vertical ... showing the whole map ... showing where we are"): the four cells in a row, each Ark's lane through its
    /// route's hoops, the routes each lane sails, the hoops still to sail (the squad's next one marked), and every Ark where she
    /// is. Flat, in race units: <c>x</c> runs from Tollmoor's centre toward Gullbone, <c>y</c> to the right of that line. The
    /// run fills it (<c>VoyageRun.FillRaceChart</c>); the race HUD draws it on its side and the pause menu across
    /// (<c>VoyageRaceChartGraphic</c>). Nothing here is worded except the cell and route names the run puts in.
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

        /// <summary>The water a lane crosses on a leg: where (its middle) and which route.</summary>
        public struct Zone
        {
            public Vector2 At;
            public float Length;
            public ArkRaceRoute Route;
            public int Ark;
        }

        public readonly Vector2[] CellAt = new Vector2[Cells];
        public readonly string[] CellName = new string[Cells];
        /// <summary>A cell's membrane radius, race units.</summary>
        public float CellRadius = 3000f;

        /// <summary>Each Ark's lane: from her place in Tollmoor through every hoop of her three routes to Gullbone.</summary>
        public readonly List<Vector2>[] Lanes = { new(), new(), new() };
        public readonly List<Hoop> Hoops = new();
        public readonly List<Zone> Zones = new();
        public readonly string[] RouteNames = new string[ArkRaceRoutes.Routes];

        public readonly Vector2[] ArkAt = new Vector2[Arks];
        /// <summary>Each Ark's heading on the chart (unit).</summary>
        public readonly Vector2[] ArkHeading = new Vector2[Arks];
        public readonly Color[] ArkColor = new Color[Arks];
        public readonly bool[] ArkYou = new bool[Arks];
        public readonly bool[] ArkOut = new bool[Arks];
        /// <summary>Each Ark's place in the standings, from 1 (0: out).</summary>
        public readonly int[] ArkPlace = new int[Arks];

        /// <summary>Changes whenever the run refills it, so a drawing knows when to draw again.</summary>
        public int Version;

        /// <summary>The chart's frame: the far edges of Tollmoor and Gullbone along, and the farthest anything lies to a side
        /// (the cells' radius at least).</summary>
        public float AlongMin => CellAt[0].x - CellRadius;
        public float AlongMax => CellAt[Cells - 1].x + CellRadius;

        public float SideReach
        {
            get
            {
                float reach = CellRadius;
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
            Zones.Clear();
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

        /// <summary>
        /// A chart point in a drawing <paramref name="size"/> big (its lower left at 0, 0, y up): on its side
        /// (<paramref name="vertical"/>), Tollmoor at the bottom and Gullbone at the top, the right of the course to the right;
        /// across, Tollmoor at the left and the right of the course down. Along and across are scaled apart, so the whole
        /// course fills the drawing whichever way up; <see cref="Scale"/> gives the along scale the cells are drawn at.
        /// </summary>
        public Vector2 ToDrawing(Vector2 p, Vector2 size, bool vertical)
        {
            float along = Mathf.InverseLerp(AlongMin, AlongMax, p.x);
            float reach = Mathf.Max(1f, SideReach);
            float side = Mathf.Clamp(p.y / reach, -1f, 1f);
            return vertical
                ? new Vector2(size.x * 0.5f + side * size.x * 0.5f, along * size.y)
                : new Vector2(along * size.x, size.y * 0.5f - side * size.y * 0.5f);
        }

        /// <summary>Drawing units per race unit along the course (the cells' radius is drawn at it, so they stay round).</summary>
        public float Scale(Vector2 size, bool vertical) =>
            (vertical ? size.y : size.x) / Mathf.Max(1f, AlongMax - AlongMin);

        /// <summary>A heading on the chart turned into the drawing (unit).</summary>
        public static Vector2 HeadingInDrawing(Vector2 heading, bool vertical)
        {
            var h = vertical ? new Vector2(heading.y, heading.x) : new Vector2(heading.x, -heading.y);
            return h.sqrMagnitude > 1e-6f ? h.normalized : (vertical ? Vector2.up : Vector2.right);
        }
    }
}
