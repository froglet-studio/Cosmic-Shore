using System.Collections.Generic;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Burrow Run's hop-chain course (<c>BurrowRunCourse</c>, BURROWRUN.md section 1) proved against the Jewel Wasp's own
    /// hop rule (<c>JewelWaspRingHop</c>): every chained link is hoppable from the last ring's exit at the chain's reach,
    /// no gap is, every run's first ring can be lined up and hopped cold, the low rungs never ask for a turn inside the
    /// window and the high ones do, and every ring stands in the shell. 200 seeds a rung, in the barren race shell.
    /// </summary>
    public class BurrowRunCourseTests
    {
        const float Inner = 480f, Outer = 1080f;
        const int Rings = 8, Seeds = 200;

        static List<RaceGate> Lap(int intensity, int seed)
        {
            var lap = new List<RaceGate>();
            BurrowRunCourse.Generate(seed, BurrowRunCourse.ForIntensity(intensity), Rings, Inner, Outer, Vector3.up, lap);
            return lap;
        }

        /// <summary>The run each ring belongs to, and its place in the run, as the generator laid them.</summary>
        static void RunOf(List<RaceGate> lap, int intensity, int seed, out int[] chains)
        {
            // the generator may reverse the pattern; the run starts are where a chained ring's axis does NOT point back
            // at its predecessor, so read them from the pattern both ways and keep the one the geometry agrees with
            var s = BurrowRunCourse.ForIntensity(intensity);
            var forward = BurrowRunCourse.ChainsFor(Rings, s.Chains);
            var reversed = (int[])forward.Clone();
            System.Array.Reverse(reversed);
            chains = Agrees(lap, forward) ? forward : reversed;
        }

        static bool Agrees(List<RaceGate> lap, int[] chains)
        {
            for (int i = 0; i < lap.Count; i++)
            {
                if (BurrowRunCourse.StartsAChain(chains, i)) continue;
                var back = (lap[i].Position - lap[(i - 1 + lap.Count) % lap.Count].Position).normalized;
                if (Vector3.Angle(back, lap[i].Axis) > 0.5f) return false;
            }
            return true;
        }

        static Vector3 Exit(RaceGate g) => JewelWaspRingHop.ExitPoint(g.Position, g.Axis, BurrowRunCourse.ExitDistance);

        [Test]
        public void ReachRule_ChainsAndCaps()
        {
            Assert.AreEqual(140f, JewelWaspRingHop.Reach(140f, 0, 0.25f, 2), 1e-4f);
            Assert.AreEqual(175f, JewelWaspRingHop.Reach(140f, 1, 0.25f, 2), 1e-4f);
            Assert.AreEqual(210f, JewelWaspRingHop.Reach(140f, 2, 0.25f, 2), 1e-4f);
            Assert.AreEqual(210f, JewelWaspRingHop.Reach(140f, 9, 0.25f, 2), 1e-4f, "the bonus caps");
        }

        [Test]
        public void HopRule_NeedsReachFrontAndNose()
        {
            var ring = new Vector3(0f, 0f, 100f);
            Assert.IsTrue(JewelWaspRingHop.CanHop(Vector3.zero, Vector3.forward, ring, Vector3.forward, 140f, 50f, 26f));
            Assert.IsFalse(JewelWaspRingHop.CanHop(Vector3.zero, Vector3.forward, ring, Vector3.forward, 90f, 50f, 26f),
                "out of reach");
            Assert.IsFalse(JewelWaspRingHop.CanHop(Vector3.zero, Vector3.forward, ring, Vector3.back, 140f, 50f, 26f),
                "from behind the ring");
            Assert.IsFalse(JewelWaspRingHop.CanHop(Vector3.zero, Vector3.right, ring, Vector3.forward, 140f, 50f, 26f),
                "the nose is off it");
        }

        [Test]
        public void Lap_HasItsRings_Ring0OnThePole_Deterministic()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= 20; seed++)
                {
                    var a = Lap(intensity, seed);
                    var b = Lap(intensity, seed);
                    Assert.AreEqual(Rings, a.Count);
                    Assert.Less(Vector3.Angle(a[0].Position, Vector3.up), 0.05f, $"I{intensity} seed {seed}: ring 0 off the pole");
                    for (int i = 0; i < a.Count; i++)
                        Assert.IsTrue(a[i].Position == b[i].Position && a[i].Axis == b[i].Axis, "not deterministic");
                }
        }

        [Test]
        public void EveryRing_StandsInTheShell_AndApartFromTheOthers()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var lap = Lap(intensity, seed);
                    for (int i = 0; i < lap.Count; i++)
                    {
                        float r = lap[i].Position.magnitude;
                        Assert.GreaterOrEqual(r, Inner + lap[i].Radius + BurrowRunCourse.ShellMargin - 1f, $"I{intensity} seed {seed} ring {i} inside the nucleus shell");
                        Assert.LessOrEqual(r, Outer - lap[i].Radius - BurrowRunCourse.ShellMargin + 1f, $"I{intensity} seed {seed} ring {i} past the membrane");
                        for (int j = i + 2; j < lap.Count; j++)
                        {
                            if (i == 0 && j == lap.Count - 1) continue;
                            Assert.Greater(Vector3.Distance(lap[i].Position, lap[j].Position), 2f * lap[i].Radius + 60f,
                                $"I{intensity} seed {seed}: rings {i} and {j} crowd each other");
                        }
                    }
                }
        }

        [Test]
        public void EveryChainedLink_IsHoppableFromTheLastExit_AtTheChainsReach()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = BurrowRunCourse.ForIntensity(intensity);
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var lap = Lap(intensity, seed);
                    RunOf(lap, intensity, seed, out var chains);
                    int link = 0;
                    for (int i = 0; i < lap.Count; i++)
                    {
                        int next = (i + 1) % lap.Count;
                        if (BurrowRunCourse.StartsAChain(chains, next)) { link = 0; continue; }
                        float reach = JewelWaspRingHop.Reach(s.HopReach, link + 1, BurrowRunCourse.ChainBonus, BurrowRunCourse.ChainMaxLinks);
                        // the nose turned onto it (the aim is the next test's business): reach and the funnel
                        Vector3 from = Exit(lap[i]);
                        Vector3 nose = (lap[next].Position - from).normalized;
                        Assert.IsTrue(JewelWaspRingHop.CanHop(from, nose, lap[next].Position, lap[next].Axis, reach,
                                BurrowRunCourse.FunnelDegrees, BurrowRunCourse.AimDegrees),
                            $"I{intensity} seed {seed}: link {i}->{next} ({Vector3.Distance(from, lap[next].Position):F0} u) not hoppable at {reach:F0} u");
                        link++;
                    }
                }
            }
        }

        [Test]
        public void ChainedTurns_FreeAtI1AndI2_AskedAtI3AndI4()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                int asked = 0, links = 0;
                float worst = 0f;
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var lap = Lap(intensity, seed);
                    RunOf(lap, intensity, seed, out var chains);
                    for (int i = 0; i < lap.Count; i++)
                    {
                        int next = (i + 1) % lap.Count;
                        if (BurrowRunCourse.StartsAChain(chains, next)) continue;
                        float aim = Vector3.Angle(lap[i].Axis, lap[next].Position - Exit(lap[i]));
                        worst = Mathf.Max(worst, aim);
                        links++;
                        if (aim > BurrowRunCourse.AimDegrees) asked++;
                    }
                }
                if (intensity <= 2)
                    Assert.AreEqual(0, asked, $"I{intensity}: {asked} of {links} links ask for a turn (worst {worst:F1} deg)");
                else
                {
                    Assert.Greater(asked, links / 3, $"I{intensity}: only {asked} of {links} links ask for a turn");
                    Assert.Less(worst, BurrowRunCourse.AimDegrees + 30f, $"I{intensity}: a link asks {worst:F1} deg");
                }
            }
        }

        [Test]
        public void NoGap_IsHoppable_AndEveryRunStart_CanBeLinedUpCold()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = BurrowRunCourse.ForIntensity(intensity);
                float longest = BurrowRunCourse.LongestReach(s);
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var lap = Lap(intensity, seed);
                    RunOf(lap, intensity, seed, out var chains);
                    for (int i = 0; i < lap.Count; i++)
                    {
                        if (!BurrowRunCourse.StartsAChain(chains, i)) continue;
                        var prev = lap[(i - 1 + lap.Count) % lap.Count];
                        Assert.Greater(Vector3.Distance(Exit(prev), lap[i].Position), longest,
                            $"I{intensity} seed {seed}: the gap to ring {i} is hoppable");
                        // lined up on its axis inside the cold reach, nose on it: hoppable, and that spot is in the shell
                        Vector3 spot = lap[i].Position - lap[i].Axis * (0.9f * s.HopReach);
                        Assert.IsTrue(JewelWaspRingHop.CanHop(spot, lap[i].Axis, lap[i].Position, lap[i].Axis, s.HopReach,
                            BurrowRunCourse.FunnelDegrees, BurrowRunCourse.AimDegrees), $"I{intensity} seed {seed}: ring {i} cannot be hopped cold");
                        Assert.Greater(spot.magnitude, Inner, $"I{intensity} seed {seed}: ring {i}'s line-up is in the nucleus");
                        Assert.Less(spot.magnitude, Outer, $"I{intensity} seed {seed}: ring {i}'s line-up is past the membrane");
                    }
                }
            }
        }

        [Test]
        public void FromI2_MissingTheWindow_DropsALinkOutOfReach()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = BurrowRunCourse.ForIntensity(intensity);
                for (int seed = 1; seed <= 40; seed++)
                {
                    var lap = Lap(intensity, seed);
                    RunOf(lap, intensity, seed, out var chains);
                    int beyondCold = 0;
                    for (int i = 0; i < lap.Count; i++)
                    {
                        int next = (i + 1) % lap.Count;
                        if (BurrowRunCourse.StartsAChain(chains, next)) continue;
                        if (Vector3.Distance(Exit(lap[i]), lap[next].Position) > s.HopReach) beyondCold++;
                    }
                    if (intensity == 1) Assert.AreEqual(0, beyondCold, $"I1 seed {seed}: a link needs the chain");
                    else Assert.GreaterOrEqual(beyondCold, 3, $"I{intensity} seed {seed}: only {beyondCold} links need the chain");
                }
            }
        }

        [Test]
        public void ChainsFor_KeepsTheRingCount()
        {
            CollectionAssertEqual(new[] { 4, 4 }, BurrowRunCourse.ChainsFor(8, new[] { 4, 4 }));
            CollectionAssertEqual(new[] { 5, 5 }, BurrowRunCourse.ChainsFor(10, new[] { 4, 4 }));
            CollectionAssertEqual(new[] { 4, 2 }, BurrowRunCourse.ChainsFor(6, new[] { 6, 2 }));
        }

        static void CollectionAssertEqual(int[] want, int[] got)
        {
            Assert.AreEqual(want.Length, got.Length);
            for (int i = 0; i < want.Length; i++) Assert.AreEqual(want[i], got[i], $"chain {i}");
        }
    }
}
