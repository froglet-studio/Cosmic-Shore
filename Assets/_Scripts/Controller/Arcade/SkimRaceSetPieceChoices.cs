using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The set pieces of Skim Race that ask a QUESTION (SKIMRACE.md §5e; Bidipta, 2026-12-29: "Environmental objects
    /// should be placed in such a way that it needs brain and thinking to take the best advantage to win the race").
    ///
    /// <para><b>One language on every rung: live prisms mark the line that pays.</b> From I2 every Squirrel starts with
    /// Live Wire, so a live (danger) prism skimmed pays ten times a plain one, and one touched stops the hull and costs
    /// petals. What changes from rung to rung is the question:</para>
    /// <list type="bullet">
    /// <item><b>I2, read the track.</b> A live roof hangs over the face the NEXT RING stands on, a fence hugs the
    /// inside of the bend, and stepping stones cut the bends that are shorter straight. The other line is always
    /// open.</item>
    /// <item><b>I3, think two moves ahead.</b> The live roof hangs over the face the next ring is NOT on, and the fence
    /// changes side halfway: the pay is real, and so is getting back in time for the ring.</item>
    /// <item><b>I4, the boss.</b> Roofs on both faces, live jaws, live slaloms, live stones, and a last stretch of the
    /// lap with nothing else.</item>
    /// </list>
    /// </summary>
    public static partial class SkimRaceSetPieces
    {
        /// <summary>Which face of the track a live roof hangs over.</summary>
        public enum RoofFace
        {
            Drawn = 0,
            NextRing = 1,
            AwayFromNextRing = 2,
            Both = 3,
        }

        /// <summary>Ribbon blocks a roof away from the next ring's face leaves open behind it, inside its own slot, to
        /// change face in. The ring's own water (<see cref="ZoneBlocks"/>) comes on top.</summary>
        public const int CrossBlocks = 5;

        /// <summary>No stepping stone nearer the ribbon's centre line than this (u): the stones begin where the cut has
        /// parted from the track.</summary>
        public const float StoneLane = 14f;

        /// <summary>A line of posts along ONE edge of the plate, live ones among them: hug it and it pays, keep to the
        /// other edge and it is not there. On a rung that swaps, the second half stands on the other edge.</summary>
        static float LayFence(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            const float Height = 34f, Gem = 3.4f;
            const int SwapGap = 3;   // blocks with no post where the fence changes side
            build.Lane = rung.SlalomSide - 2.5f;
            int blocks = Mathf.Min(12, slot.Count - 2);
            int first = slot.First + (slot.Count - blocks) / 2;
            float inside = course.InsideOfBend(first + blocks / 2);
            if (inside == 0f) inside = H(seed, 35, k, 0) < 0.5f ? 1f : -1f;
            int post = 0;
            for (int j = 0; j < blocks; j += 2)
            {
                bool second = rung.FenceSwaps && j >= (blocks + SwapGap) / 2;
                if (rung.FenceSwaps && !second && j > (blocks - SwapGap) / 2) continue;
                int i = course.Wrap(first + j);
                Vector3 up = course.Up[i], along = course.T[i];
                // A fence that swaps ends on the inside of the bend: the short way round is earned.
                float side = rung.FenceSwaps && !second ? -inside : inside;
                Vector3 foot = course.P[i] + course.Side[i] * (rung.SlalomSide * side);
                build.Add(foot, up, along, new Vector3(2.6f, 2.6f, Height), kind: Live(post, rung.LiveSpireEvery));
                for (int s = -1; s <= 1; s += 2)
                    build.Add(foot + up * (s * (0.5f * Height + 0.5f * Gem + 0.9f)), along, up, new Vector3(Gem, Gem, Gem), accent: true);
                post++;
            }
            return Mathf.Sqrt(rung.SlalomSide * rung.SlalomSide + 22f * 22f) + 3f;
        }

        /// <summary>The boss's throat: ribs round the ribbon, each with a live tooth reaching in over both faces, on the
        /// left and then the right. The straight middle threads them; the pilot who sways with them is paid.</summary>
        static float LayJaws(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            const int Beams = 8;
            const float ToothAngle = 28f * Mathf.Deg2Rad;
            float tip = rung.ToothReach;
            build.Lane = tip - 1.6f;
            int blocks = Mathf.Min(14, slot.Count - 2);
            int first = slot.First + (slot.Count - blocks) / 2;
            int ribs = Mathf.Max(2, (blocks + 1) / 2);
            float lead = H(seed, 36, k, 0) < 0.5f ? 1f : -1f;
            for (int r = 0; r < ribs; r++)
            {
                int i = course.Wrap(first + r * 2);
                Vector3 up = course.Up[i], side = course.Side[i], along = course.T[i];
                float radius = Mathf.Lerp(rung.RibHead, rung.RibTail, r / (float)(ribs - 1));
                float thick = 2.2f + radius * 0.04f;
                float chord = 2f * radius * Mathf.Sin(Mathf.PI / Beams);
                for (int b = 0; b < Beams; b++)
                {
                    float a = (b + 0.5f) * Tau / Beams;
                    Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                    Vector3 tangent = side * Mathf.Cos(a) - up * Mathf.Sin(a);
                    build.Add(course.P[i] + radial * radius, tangent, radial, new Vector3(thick, thick * 0.7f, chord * 0.88f));
                }
                float length = radius - 0.5f * thick - 0.8f - tip;
                float across = (r & 1) == 0 ? lead : -lead;
                for (int face = -1; face <= 1; face += 2)
                {
                    Vector3 radial = up * (face * Mathf.Cos(ToothAngle)) + side * (across * Mathf.Sin(ToothAngle));
                    build.Add(course.P[i] + radial * (tip + 0.5f * length), radial, along, new Vector3(1.8f, 1.8f, length),
                              accent: true, kind: PrismKind.Danger);
                }
            }
            return rung.RibHead + 4f;
        }

        /// <summary>Stepping stones straight from one ring to the next: a second, shorter track of small plates, thinner
        /// than the real one, with live stones in it. A pilot rides it as the track is ridden, over either face. Boost
        /// decays between stones, so the cut wins time for a pilot who arrives fast and takes the live ones, and loses it
        /// for one who arrives slow or shies away.</summary>
        static void LayCutoff(Course course, in Rung rung, in Leg leg, Builder build)
        {
            build.Lane = StoneLane;
            Vector3 from = course.P[leg.From], to = course.P[leg.To], way = to - from;
            float length = way.magnitude;
            way /= length;
            Vector3 up = Vector3.ProjectOnPlane(course.Up[leg.From] + course.Up[leg.To], way);
            if (up.sqrMagnitude < 1e-4f) up = Square(way);
            int stones = Mathf.FloorToInt(length / rung.StoneSpacing);
            float lead = 0.5f * (length - (stones - 1) * rung.StoneSpacing);
            for (int s = 0; s < stones; s++)
            {
                Vector3 at = from + way * (lead + s * rung.StoneSpacing);
                if (!course.OffGardens(at, StoneClear)) continue;   // a plant grows here: one stone short
                bool live = Live(s, rung.LiveStoneEvery) == PrismKind.Danger;
                build.Add(at, way, up, new Vector3(7f, 1.2f, 5f), accent: live,
                          kind: live ? PrismKind.Danger : PrismKind.Plain);
            }
        }

        /// <summary>Every <paramref name="every"/>-th prism is live, starting inside the row; 0 = none.</summary>
        static PrismKind Live(int index, int every) =>
            every > 0 && index % every == every / 2 ? PrismKind.Danger : PrismKind.Plain;

        /// <summary>The track from one ring to the next.</summary>
        readonly struct Leg
        {
            public readonly int From, To;

            /// <summary>Share of the leg's length the straight line saves (0..1).</summary>
            public readonly float Saving;

            public Leg(int from, int to, float saving)
            {
                From = from;
                To = to;
                Saving = saving;
            }
        }

        /// <summary>The legs worth cutting on this rung, in lap order.</summary>
        static List<Leg> Cutoffs(Course course, in Rung rung)
        {
            var legs = new List<Leg>();
            if (rung.CutoffSaving <= 0f) return legs;
            for (int r = 0; r < course.Rings.Count; r++)
            {
                var leg = course.LegFrom(r);
                if (leg.Saving >= rung.CutoffSaving) legs.Add(leg);
            }
            return legs;
        }
    }
}
