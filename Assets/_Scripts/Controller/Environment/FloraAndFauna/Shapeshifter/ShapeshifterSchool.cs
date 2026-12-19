using System;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How free shapeshifters swim TOGETHER, by their size (Garrett, 2026-12-13: "have groups of them have their own swarm
    /// dynamics so they know their size and follow appropriate swarm dynamics. I was seeing big ones shove into each
    /// other too much").
    ///
    /// <para>A shapeshifter's size is a state (a Mass tadpole is 7.5 times the body one rung up), so each one reads its
    /// size every frame and swims the way a body of that size does:</para>
    /// <list type="bullet">
    /// <item><b>Small</b> bodies school: a tight, quick, polarised school of up to <see cref="Manner.Company"/> like-sized
    /// neighbours, half a body apart, turning fast.</item>
    /// <item><b>Large</b> bodies pod: two or three together, a whole body of water between them, slow to turn, cruising
    /// slower, aligning loosely.</item>
    /// <item><b>Company is by size.</b> A body schools with bodies near its own size (a Gaussian in log size), so a mixed
    /// crowd sorts itself into schools and pods.</item>
    /// <item><b>Room is by size, for everyone.</b> Each pair keeps the larger body's spacing, measured from surface to
    /// surface (the sum of the two reaches), and the smaller body gives way more (by volume). Near contact a body turns
    /// as fast as a small one, so a big body never runs through another.</item>
    /// </list>
    ///
    /// <para>The swimmer's own intent (the flock tick's heading and speed: its goal, its meal, the push from prisms) is
    /// the base; the school bends it every frame (<see cref="Steer"/>). Pure C# on purpose (no Unity type): the harness
    /// compiles this file as it ships and swims a mixed school with it (Tools/Build/shapeshifter_harness, bar B12).</para>
    /// </summary>
    public static class ShapeshifterSchool
    {
        /// <summary>One swimmer: where it is, how it moves, how far its body reaches, and the school it can join (its
        /// cell; swimmers of different schools ignore each other).</summary>
        public struct Swimmer
        {
            public float X, Y, Z, Vx, Vy, Vz, Reach;
            public int School;
        }

        /// <summary>How a body of one size schools.</summary>
        public struct Manner
        {
            /// <summary>Comfortable distance between two bodies, a multiple of the sum of their reaches (1 = touching).</summary>
            public float Spacing;
            /// <summary>Pull to swim the way like-sized neighbours swim, and toward their middle (shares of the intent).</summary>
            public float Alignment, Cohesion;
            /// <summary>How many like-sized neighbours it schools with (the nearest).</summary>
            public int Company;
            /// <summary>How far it looks for company, a multiple of the sum of the two reaches.</summary>
            public float Sight;
            /// <summary>Its cruise as a share of the flock's speed.</summary>
            public float Speed;
            /// <summary>How quickly its velocity follows its wish (1/s).</summary>
            public float Agility;
        }

        /// <summary>The smallest body: a school.</summary>
        public static readonly Manner Small = new()
            { Spacing = 1.4f, Alignment = 0.9f, Cohesion = 1f, Company = 10, Sight = 8f, Speed = 1.2f, Agility = 3f };

        /// <summary>The largest body: a pod.</summary>
        public static readonly Manner Large = new()
            { Spacing = 2.2f, Alignment = 0.35f, Cohesion = 0.25f, Company = 2, Sight = 4f, Speed = 0.7f, Agility = 0.8f };

        /// <summary>The most like-sized neighbours any body schools with (the scratch size).</summary>
        public const int MostCompany = 10;

        /// <summary>Spread of "like-sized", in natural log of the size ratio: 1.65 times larger is still 60% company.</summary>
        public const float LikeSizeSigma = 0.5f;

        /// <summary>Extra room given to a body of a very different size, a share of the spacing.</summary>
        public const float UnlikeRoom = 0.6f;

        /// <summary>How hard a body turns away from one at contact, in shares of its top speed.</summary>
        public const float RoomGain = 2.5f;

        /// <summary>How fast any body turns away from another it is about to touch (1/s): a small body's agility.</summary>
        public const float ContactAgility = 4f;

        /// <summary>Where a body of <paramref name="reach"/> sits between the school's smallest and largest
        /// (0 small, 1 large; log scale).</summary>
        public static float SizeShare(float reach, float small, float large)
        {
            if (!(reach > 0f) || !(small > 0f) || !(large > small)) return 0f;
            float t = MathF.Log(reach / small) / MathF.Log(large / small);
            return t < 0f ? 0f : t > 1f ? 1f : t;
        }

        /// <summary>The manner of a body at <paramref name="share"/> of the way from small to large.</summary>
        public static Manner MannerOf(float share)
        {
            float t = share < 0f ? 0f : share > 1f ? 1f : share;
            float L(float a, float b) => a + (b - a) * t;
            return new Manner
            {
                Spacing = L(Small.Spacing, Large.Spacing),
                Alignment = L(Small.Alignment, Large.Alignment),
                Cohesion = L(Small.Cohesion, Large.Cohesion),
                Company = (int)MathF.Round(L(Small.Company, Large.Company)),
                Sight = L(Small.Sight, Large.Sight),
                Speed = L(Small.Speed, Large.Speed),
                Agility = L(Small.Agility, Large.Agility),
            };
        }

        /// <summary>How much two bodies count as company, by size alone (1 at the same size).</summary>
        public static float Likeness(float reachA, float reachB)
        {
            float l = MathF.Log(reachA / reachB) / LikeSizeSigma;
            return MathF.Exp(-0.5f * l * l);
        }

        /// <summary>
        /// The school's smallest and largest body: the 10th and 90th percentile of every free body's reach in every
        /// element (<see cref="ShapeshifterLibrary.Form.Reach"/> times its element size). A body outside them swims as
        /// the end it is past.
        /// </summary>
        public static void SizeRange(ShapeshifterLibrary lib, out float small, out float large)
        {
            int n = 0;
            foreach (var f in lib.Forms) if (!f.IsPart) n += 4;
            var all = new float[Math.Max(1, n)];
            int k = 0;
            foreach (var f in lib.Forms)
            {
                if (f.IsPart) continue;
                for (int e = 1; e <= 4; e++) all[k++] = f.Reach * f.ElementScale(e);
            }
            if (k == 0) { small = 1f; large = 2f; return; }
            Array.Sort(all, 0, k);
            small = all[(int)(0.1f * (k - 1))];
            large = all[(int)(0.9f * (k - 1))];
            if (!(large > small * 1.01f)) large = small * 2f;
        }

        static readonly int[] s_company = new int[MostCompany];
        static readonly float[] s_score = new float[MostCompany];

        /// <summary>
        /// The velocity swimmer <paramref name="me"/> swims at this frame: its <paramref name="intent"/> (the flock tick's
        /// velocity) bent by its school, followed at its size's agility from its current velocity.
        /// <paramref name="topSpeed"/> is the flock's top speed (the scale for giving room even while it hovers to eat);
        /// <paramref name="leastSpeed"/> its least: a body that means to swim never stalls in a crowd, it turns, so a
        /// school round one goal mills instead of jamming.
        /// </summary>
        public static void Steer(Swimmer[] all, int count, int me, float small, float large,
                                 float ix, float iy, float iz, float topSpeed, float leastSpeed, float dt,
                                 out float vx, out float vy, out float vz)
        {
            var s = all[me];
            var m = MannerOf(SizeShare(s.Reach, small, large));

            // room and company
            float rx = 0f, ry = 0f, rz = 0f, crowd = 0f;
            int have = 0;
            for (int j = 0; j < count; j++)
            {
                if (j == me) continue;
                var o = all[j];
                if (o.School != s.School || !(o.Reach > 0f)) continue;
                float dx = o.X - s.X, dy = o.Y - s.Y, dz = o.Z - s.Z;
                float d2 = dx * dx + dy * dy + dz * dz;
                float touch = s.Reach + o.Reach;
                float big = MathF.Max(s.Reach, o.Reach);
                float spacing = MannerOf(SizeShare(big, small, large)).Spacing;
                float like = Likeness(s.Reach, o.Reach);
                // a body unlike in size is given more room than one of its own kind: schools and pods form by size
                float comfort = spacing * touch * (1f + UnlikeRoom * (1f - like));
                float sight = MathF.Max(m.Sight * touch, comfort);
                if (d2 >= sight * sight) continue;
                float d = MathF.Sqrt(d2);

                if (d < comfort)
                {
                    // 0 at comfort, 1 at touching, more inside; the smaller gives way (by volume)
                    float p = (comfort - d) / (comfort - touch);
                    float a3 = s.Reach * s.Reach * s.Reach, b3 = o.Reach * o.Reach * o.Reach;
                    float yieldShare = 2f * b3 / (a3 + b3);
                    float w = p * p * yieldShare;
                    if (d > 1e-4f) { rx -= dx / d * w; ry -= dy / d * w; rz -= dz / d * w; }
                    else { rx += (me < j ? -1f : 1f) * w; }              // two at one point: part along x
                    crowd = MathF.Max(crowd, p);
                }

                // company: the nearest like-sized, scored by distance over likeness
                if (like < 0.05f) continue;
                float score = d / like;
                int cap = Math.Min(m.Company, MostCompany);
                if (have < cap) { s_company[have] = j; s_score[have] = score; have++; }
                else
                {
                    int worst = 0;
                    for (int c = 1; c < have; c++) if (s_score[c] > s_score[worst]) worst = c;
                    if (score < s_score[worst]) { s_company[worst] = j; s_score[worst] = score; }
                }
            }

            // alignment and cohesion with that company, each weighted by likeness
            float ax = 0f, ay = 0f, az = 0f, cx = 0f, cy = 0f, cz = 0f, wsum = 0f;
            for (int c = 0; c < have; c++)
            {
                var o = all[s_company[c]];
                float like = Likeness(s.Reach, o.Reach);
                float sp = MathF.Sqrt(o.Vx * o.Vx + o.Vy * o.Vy + o.Vz * o.Vz);
                if (sp > 1e-4f) { ax += o.Vx / sp * like; ay += o.Vy / sp * like; az += o.Vz / sp * like; }
                cx += o.X * like; cy += o.Y * like; cz += o.Z * like;
                wsum += like;
            }

            float ispeed = MathF.Sqrt(ix * ix + iy * iy + iz * iz);
            float hx = 0f, hy = 0f, hz = 0f;
            if (ispeed > 1e-4f) { hx = ix / ispeed; hy = iy / ispeed; hz = iz / ispeed; }
            float fx = hx, fy = hy, fz = hz;
            if (wsum > 0f)
            {
                float al = MathF.Sqrt(ax * ax + ay * ay + az * az);
                if (al > 1e-4f) { fx += m.Alignment * ax / al; fy += m.Alignment * ay / al; fz += m.Alignment * az / al; }
                cx = cx / wsum - s.X; cy = cy / wsum - s.Y; cz = cz / wsum - s.Z;
                float cl = MathF.Sqrt(cx * cx + cy * cy + cz * cz);
                // the middle pulls only from beyond a comfortable distance, harder the further it is
                float home = m.Spacing * 2f * s.Reach;
                if (cl > home)
                {
                    float pull = m.Cohesion * MathF.Min(1f, (cl - home) / home);
                    fx += pull * cx / cl; fy += pull * cy / cl; fz += pull * cz / cl;
                }
            }
            float fl = MathF.Sqrt(fx * fx + fy * fy + fz * fz);
            float cruise = ispeed * m.Speed;
            float wx = 0f, wy = 0f, wz = 0f;
            if (fl > 1e-4f) { wx = fx / fl * cruise; wy = fy / fl * cruise; wz = fz / fl * cruise; }

            // room is given at the body's own top speed, whatever the intent (it also parts two that hover to eat)
            float roomSpeed = RoomGain * topSpeed * m.Speed;
            wx += rx * roomSpeed; wy += ry * roomSpeed; wz += rz * roomSpeed;
            float most = topSpeed * m.Speed * 1.6f;
            float wl = MathF.Sqrt(wx * wx + wy * wy + wz * wz);
            if (wl > most) { wx *= most / wl; wy *= most / wl; wz *= most / wl; }
            float least = ispeed > 1e-4f ? MathF.Min(leastSpeed * m.Speed, most) : 0f;
            if (wl < least)
            {
                // too slow to be swimming: keep the wish's way, or the way it already swims, at its least speed
                float ux = wx, uy = wy, uz = wz, ul = wl;
                if (ul < 1e-3f) { ux = s.Vx; uy = s.Vy; uz = s.Vz; ul = MathF.Sqrt(ux * ux + uy * uy + uz * uz); }
                if (ul < 1e-3f) { ux = hx; uy = hy; uz = hz; ul = 1f; }
                wx = ux / ul * least; wy = uy / ul * least; wz = uz / ul * least;
            }

            float agility = MathF.Max(m.Agility, ContactAgility * MathF.Min(1f, crowd));
            float k = 1f - MathF.Exp(-agility * MathF.Max(0f, dt));
            vx = s.Vx + (wx - s.Vx) * k;
            vy = s.Vy + (wy - s.Vy) * k;
            vz = s.Vz + (wz - s.Vz) * k;
        }
    }
}
