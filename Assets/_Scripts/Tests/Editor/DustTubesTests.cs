using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Tiger Moth's dust tubes, one test per placement rule (TAPESTRY.md "The Loom", SIROCCO.md "The flues").
    /// Pure: <see cref="DustTubes"/>, <see cref="TapestryArena"/> and <see cref="SiroccoArena"/> touch no scene.
    /// </summary>
    [TestFixture]
    public class DustTubesTests
    {
        static IEnumerable<(string name, DustTubeSpec spec)> EveryRung()
        {
            for (int rung = 1; rung <= 4; rung++)
            {
                yield return ($"Tapestry I{rung}", TapestryArena.ForIntensity(rung));
                yield return ($"Sirocco I{rung}", SiroccoArena.ForIntensity(rung));
            }
        }

        static void Lay(in DustTubeSpec spec, out List<DustTubePart> parts, out List<DustTubeRun> runs)
        {
            parts = new List<DustTubePart>();
            runs = new List<DustTubeRun>();
            DustTubes.Lay(spec, parts, runs);
        }

        static float ShieldedShare(List<DustTubePart> parts)
        {
            int n = 0;
            for (int i = 0; i < parts.Count; i++) if (parts[i].Kind == PrismKind.Shielded) n++;
            return parts.Count == 0 ? 0f : n / (float)parts.Count;
        }

        [Test]
        public void EveryPeerLaysTheSameTubes()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out var a, out _);
                Lay(spec, out var b, out _);
                Assert.Greater(a.Count, 0, name);
                Assert.AreEqual(a.Count, b.Count, name);
                for (int i = 0; i < a.Count; i++)
                {
                    Assert.AreEqual(a[i].Position, b[i].Position, name);
                    Assert.AreEqual(a[i].Scale, b[i].Scale, name);
                    Assert.AreEqual(a[i].Kind, b[i].Kind, name);
                }
            }
        }

        [Test]
        public void TheBoreIsClearAndNoSlabIsThin()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out var parts, out var runs);
                for (int i = 0; i < parts.Count; i++)
                {
                    var p = parts[i];
                    float inner = DustTubes.DistanceToAxis(p.Position, runs[p.Tube]) - p.Scale.y * 0.5f;
                    Assert.GreaterOrEqual(inner, spec.InnerRadius - 0.01f, $"{name}: a slab stands in the bore");
                    Assert.GreaterOrEqual(Mathf.Min(p.Scale.x, Mathf.Min(p.Scale.y, p.Scale.z)),
                        DustTubes.MinThickness - 0.01f, $"{name}: a slab is thinner than the lit prism allows");
                }
            }
        }

        [Test]
        public void NoTubeStandsInAnother()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out var parts, out var runs);
                float outer = DustTubes.OuterRadius(spec);
                for (int i = 0; i < parts.Count; i++)
                    for (int t = 0; t < runs.Count; t++)
                    {
                        if (t == parts[i].Tube) continue;
                        Assert.Greater(DustTubes.DistanceToAxis(parts[i].Position, runs[t]), outer,
                            $"{name}: tube {parts[i].Tube}'s slab is inside tube {t}");
                    }
            }
        }

        [Test]
        public void TheRestingDustReachesTheFirstShell()
        {
            foreach (var (name, spec) in EveryRung())
                Assert.GreaterOrEqual(DustTubes.ShellsReached(spec, 0), 1,
                    $"{name}: a hull at rest on the axis touches nothing");
        }

        [Test]
        public void SpaceIsHowDeepASiroccoRunBites()
        {
            // I2 starts every hull at Space 5 (the standard ladder): both shells are in reach at GO.
            Assert.AreEqual(2, DustTubes.ShellsReached(SiroccoArena.ForIntensity(2), 5));
            // I3 and I4 stand a third shell that Space 5 does not reach and Space 6 does.
            for (int rung = 3; rung <= 4; rung++)
            {
                var spec = SiroccoArena.ForIntensity(rung);
                Assert.AreEqual(3, spec.Shells, $"I{rung}");
                Assert.AreEqual(2, DustTubes.ShellsReached(spec, 5), $"I{rung}");
                Assert.AreEqual(3, DustTubes.ShellsReached(spec, 6), $"I{rung}");
            }
        }

        [Test]
        public void SiroccoFluesStandInTheForestsClearing()
        {
            for (int rung = 1; rung <= 4; rung++)
            {
                var spec = SiroccoArena.ForIntensity(rung);
                Lay(spec, out var parts, out _);
                float clearing = SiroccoArena.ClearingRadius[rung - 1];
                for (int i = 0; i < parts.Count; i++)
                    Assert.LessOrEqual(parts[i].Position.magnitude + parts[i].Scale.magnitude * 0.5f, clearing,
                        $"I{rung}: a slab stands in the forest's planting band");
            }
        }

        [Test]
        public void TapestrySpoolsStandInTheCrystalField()
        {
            for (int rung = 1; rung <= 4; rung++)
            {
                Lay(TapestryArena.ForIntensity(rung), out var parts, out var runs);
                for (int i = 0; i < parts.Count; i++)
                    Assert.LessOrEqual(parts[i].Position.magnitude + parts[i].Scale.magnitude * 0.5f,
                        TapestryArena.FieldRadius, $"I{rung}");
                for (int t = 0; t < runs.Count; t++)
                {
                    Assert.LessOrEqual(runs[t].StageA.magnitude, TapestryArena.FieldRadius, $"I{rung}");
                    Assert.LessOrEqual(runs[t].StageB.magnitude, TapestryArena.FieldRadius, $"I{rung}");
                }
            }
        }

        [Test]
        public void EachRungAsksMoreThanTheOneBelow()
        {
            for (int rung = 2; rung <= 4; rung++)
            {
                Lay(TapestryArena.ForIntensity(rung - 1), out var tapBelow, out var tapRunsBelow);
                Lay(TapestryArena.ForIntensity(rung), out var tap, out var tapRuns);
                // Tapestry's ladder is contest: never more spools, every slab worth more, never less of it shielded.
                Assert.LessOrEqual(tapRuns.Count, tapRunsBelow.Count, $"Tapestry I{rung}: more spools than the rung below");
                Assert.Greater(TapestryArena.SlabVolume(TapestryArena.ForIntensity(rung)),
                    TapestryArena.SlabVolume(TapestryArena.ForIntensity(rung - 1)), $"Tapestry I{rung}: no richer cloth");
                Assert.GreaterOrEqual(ShieldedShare(tap), ShieldedShare(tapBelow), $"Tapestry I{rung}: less shielded cloth");

                Lay(SiroccoArena.ForIntensity(rung - 1), out var sirBelow, out var sirRunsBelow);
                Lay(SiroccoArena.ForIntensity(rung), out var sir, out var sirRuns);
                Assert.Less(sirRuns.Count, sirRunsBelow.Count, $"Sirocco I{rung}: as many flues as the rung below");
                Assert.Greater(ShieldedShare(sir), ShieldedShare(sirBelow), $"Sirocco I{rung}: no more shielded slabs");
            }
        }

        [Test]
        public void DangerStandsOnlyAtAMouth()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out var parts, out _);
                int rings = DustTubes.RingsOf(spec);
                int danger = 0;
                for (int i = 0; i < parts.Count; i++)
                {
                    if (parts[i].Kind != PrismKind.Danger) continue;
                    danger++;
                    Assert.AreEqual(0, parts[i].Shell, name);
                    Assert.IsTrue(parts[i].Ring == 0 || parts[i].Ring == rings - 1, name);
                }
                Assert.AreEqual(spec.DangerMouths, danger > 0, name);
            }
            Assert.IsFalse(TapestryArena.ForIntensity(1).DangerMouths, "Tapestry I1 costs nothing");
            Assert.IsFalse(SiroccoArena.ForIntensity(1).DangerMouths, "Sirocco I1 costs nothing");
        }

        [Test]
        public void AFieldIsAFewHundredPrismsNotThousands()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out var parts, out _);
                Assert.LessOrEqual(parts.Count, 1200, name);
            }
        }

        [Test]
        public void AnAILinesUpOnTheAxisOutsideEachMouth()
        {
            foreach (var (name, spec) in EveryRung())
            {
                Lay(spec, out _, out var runs);
                for (int t = 0; t < runs.Count; t++)
                {
                    var run = runs[t];
                    Assert.AreEqual(0f, DustTubes.DistanceToAxis(run.MouthA, run), 0.01f, name);
                    Assert.AreEqual(spec.Length + 2f * DustTubes.StageOut,
                        Vector3.Distance(run.StageA, run.StageB), 0.01f, name);
                    Assert.AreEqual(1f, Vector3.Dot((run.StageB - run.StageA).normalized, run.Axis), 0.001f, name);
                    // The line-up is longer than the hull's turning circle is wide (about 170 u at full speed).
                    Assert.Greater(DustTubes.StageOut, 170f, name);
                }
            }
        }

        [Test]
        public void TheSiroccoTargetGrowsWithTheLargestTeam()
        {
            Assert.AreEqual(60, SiroccoArena.TargetFor(60, 1, 0.75f));
            Assert.AreEqual(105, SiroccoArena.TargetFor(60, 2, 0.75f));
            Assert.AreEqual(150, SiroccoArena.TargetFor(60, 3, 0.75f));
            Assert.AreEqual(60, SiroccoArena.TargetFor(60, 3, 0f), "a share of 0 is one target for every lobby");
            Assert.AreEqual(60, SiroccoArena.TargetFor(60, 0, 0.75f), "never under the base");
        }

        [Test]
        public void ATapestrySlabIsWorthStealing()
        {
            // The wake model (author_tapestry_assets.py): one Mass-mode key at Mass 0 is 265 volume.
            for (int rung = 1; rung <= 4; rung++)
                Assert.Greater(TapestryArena.SlabVolume(TapestryArena.ForIntensity(rung)), 20f * 265f, $"I{rung}");
        }
    }
}
