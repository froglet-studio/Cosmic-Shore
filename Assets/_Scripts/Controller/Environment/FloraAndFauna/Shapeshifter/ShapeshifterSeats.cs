using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// SEATS: where up to six living giants circle INSIDE a cell without ever meeting. Three great circles, each at a
    /// right angle to the other two, two seats across from each other on each, all moving in one phase: with the circles
    /// started this way round, two seats are never nearer than 60 degrees apart as seen from the cell's centre (so never
    /// nearer than the circle's own radius). No circle is the level one, as nothing in the HyperSea is, and the eight
    /// directions between the circles (the corners of a cube) are never crossed: a cell can stand its own world there
    /// (Tools/Build/cell_kit/cells/volvox.py).
    ///
    /// <para>Pure C#: the harness compiles this file as it ships (Tools/Build/shapeshifter_harness, bar B29).</para>
    /// </summary>
    public static class ShapeshifterSeats
    {
        public const int Count = 6;

        /// <summary>The teams in the order the seats are given to them: Jade, Ruby, Gold (their domain numbers).</summary>
        static readonly int[] s_teams = { 1, 2, 4 };

        /// <summary>The circle a seat swims, of <paramref name="radius"/> round a centre.</summary>
        public static ShapeshifterOrbit Circle(int seat, float cx, float cy, float cz, float radius)
        {
            var o = new ShapeshifterOrbit { Cx = cx, Cy = cy, Cz = cz, Radius = radius };
            // the next circle is the last one with its axes handed on (x to y, y to z, z to x)
            switch (seat / 2 % 3)
            {
                case 0: o.Ux = 1f; o.Vy = 1f; o.Nz = 1f; break;
                case 1: o.Uy = 1f; o.Vz = 1f; o.Nx = 1f; break;
                default: o.Uz = 1f; o.Vx = 1f; o.Ny = 1f; break;
            }
            return o;
        }

        /// <summary>How far round its circle a seat is from the dance's common angle: the odd seat is across from the even one.</summary>
        public static float Phase(int seat) => (seat & 1) == 0 ? 0f : MathF.PI;

        /// <summary>The team (domain number) a seat wears, so the six seats are always two of each.</summary>
        public static int TeamOf(int seat) => s_teams[seat % s_teams.Length];

        /// <summary>
        /// A recipe's domain as a body worn by <paramref name="team"/> shows it: the three teams turned round so that
        /// <paramref name="lead"/> becomes <paramref name="team"/>. Blue, and any domain that is no team, stays itself.
        /// </summary>
        public static int Worn(int domain, int lead, int team)
        {
            int d = Array.IndexOf(s_teams, domain), l = Array.IndexOf(s_teams, lead), t = Array.IndexOf(s_teams, team);
            return d < 0 || l < 0 || t < 0 ? domain : s_teams[(d - l + t + s_teams.Length) % s_teams.Length];
        }
    }
}
