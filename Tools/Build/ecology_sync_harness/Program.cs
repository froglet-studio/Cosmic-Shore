// The ecology sync harness's runner. See run.sh for what is compiled and what is stood in for.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using CosmicShore.Gameplay;

namespace EcologySyncHarness
{
    public sealed class CaseFailed : Exception { public CaseFailed(string m) : base(m) { } }

    public static partial class Program
    {
        sealed class Result { public string Group, Name, Detail; public char State; }   // P pass, F fail, S could not run, O open finding
        static readonly List<Result> Results = new();
        static bool Quiet;

        public static void Check(bool ok, string what) { if (!ok) throw new CaseFailed(what); }

        static void Case(string group, string name, Action body)
        {
            var r = new Result { Group = group, Name = name, State = 'P' };
            try { body(); }
            catch (TargetInvocationException e) { r.State = 'F'; r.Detail = e.InnerException?.Message ?? e.Message; }
            catch (Exception e) { r.State = 'F'; r.Detail = $"{(e is CaseFailed || e is NUnit.Framework.AssertionException ? "" : e.GetType().Name + ": ")}{e.Message}"; }
            Results.Add(r);
        }

        static void CouldNotRun(string group, string name, string why) =>
            Results.Add(new Result { Group = group, Name = name, State = 'S', Detail = why });

        /// <summary>A finding the review left OPEN (a design decision): the probe measures it, and never fails the run.
        /// When the probe stops reproducing it, the line says so, so the report gets updated.</summary>
        static void Open(string name, string what, Func<bool> stillThere)
        {
            bool there;
            try { there = stillThere(); } catch (Exception e) { there = true; what += $" [probe threw {e.GetType().Name}: {e.Message}]"; }
            Results.Add(new Result { Group = "open", Name = name, State = 'O', Detail = there ? what : "NO LONGER REPRODUCES: update ECOLOGY_SYNC_RECHECK.md" });
        }

        // The slices' EditMode cases that need what this harness does not have, by "Class.Method".
        static readonly Dictionary<string, string> NeedsUnity = new()
        {
            ["EcologySpeciesCatalogTests.EveryFaunaConfigHasOneIndexThatRoundTrips"] = "loads the catalog asset and every FaunaConfigurationSO through AssetDatabase (author_ecology_species_catalog.py --check holds the same fact headless)",
            ["EcologySpeciesCatalogTests.EveryFloraConfigHasOneIndexThatRoundTrips"] = "loads the catalog asset and every FloraConfigurationSO through AssetDatabase (the same generator check)",
            ["EcologySpeciesCatalogTests.AnUnlistedConfigAndAnOutOfRangeIndexAreQuietMisses"] = "loads the catalog asset through AssetDatabase (the harness's own catalog case holds the same rule on the real class)",
            ["FloraSlotDataTests.ABorromeanStandsInItsServersFace"] = "runs BorromeanFlora.Plant (the real flora class)",
            ["FloraSlotDataTests.AHiveStandsInItsServersAttitude"] = "runs BeeHiveFlora.Plant (the real flora class)",
            ["FloraSlotDataTests.ABreathingCrystalStandsInItsServersPoseEvenAtIdentity"] = "runs BreathingCrystalFlora.Plant (the real flora class)",
            ["FloraSlotDataTests.AReplicatedThreatDaughterIsPaidFromHerColony"] = "reads SnapTrapFlora / PhysarumSclerotium (the real flora classes)",
        };

        static void RunEditModeFiles()
        {
            var testTypes = typeof(Program).Assembly.GetTypes()
                .Where(t => t.Namespace == "CosmicShore.Tests" && t.IsClass && !t.IsAbstract)
                .OrderBy(t => t.Name);
            foreach (var type in testTypes)
            {
                foreach (var m in type.GetMethods(BindingFlags.Instance | BindingFlags.Public).OrderBy(m => m.Name))
                {
                    if (m.GetCustomAttribute<NUnit.Framework.TestAttribute>() == null) continue;
                    string id = $"{type.Name}.{m.Name}";
                    if (NeedsUnity.TryGetValue(id, out var why)) { CouldNotRun("editmode", id, why); continue; }
                    Case("editmode", id, () =>
                    {
                        Unity.Netcode.NetworkManager.Singleton = null;
                        m.Invoke(Activator.CreateInstance(type), null);
                    });
                }
            }
            foreach (var id in NeedsUnity.Keys)
                if (!Results.Any(r => r.Name == id))
                    Results.Add(new Result { Group = "editmode", Name = id, State = 'F', Detail = "the could-not-run list names a test that no longer exists: update Program.NeedsUnity" });
        }

        static void RunAll()
        {
            RunEditModeFiles();
            WireCases();
            FuzzCases();
            ScenarioCases();
            OpenFindings();
        }

        static void OpenFindings()
        {
            Open("a late joiner is not sent the body prisms a creature lost before it joined",
                "a late joiner's puppet is born with its whole body; the host's creature may already have lost prisms (the snapshot carries births and extra state, not past PrismLoss events). The death still replicates.",
                () =>
                {
                    var world = new World(91);
                    var host = NewHost(world);
                    world.StartHost(host);
                    world.Run(1f);
                    var target = host.FaunaHere().First(f => f.SourceConfig == world.Shark);
                    host.Enter(); target.Shoot(0, "P1"); target.Shoot(1, "P1");
                    var late = JoinFresh(world, "late");
                    world.Run(2f);
                    var puppet = late.FaunaHere().First(f => f.StreamId == target.StreamId);
                    Measured["open: late joiner's puppet prisms vs the host's"] = $"{puppet.LiveBodyPrisms} vs {target.LiveBodyPrisms}";
                    return puppet.LiveBodyPrisms != target.LiveBodyPrisms;
                });

            Open("under pose loss a puppet overshoots a stop and pops back at the next keep-alive",
                "FaunaPoseBuffer extrapolates along its newest segment for 0.5 s and then holds there; when the last moving sample or the at-rest sample is lost, a puppet rests past where its creature stopped until a keep-alive (1 s) corrects it with a jump.",
                () =>
                {
                    float worst = 0f;
                    for (int seed = 0; seed < 6; seed++)
                    {
                        var world = new World(100 + seed);
                        world.Net.UnreliableLoss = 0.3f;
                        var host = NewHost(world);
                        world.StartHost(host);
                        var guest = JoinFresh(world);
                        world.Run(2f);
                        var fish = host.FaunaHere().First(f => f.SourceConfig == world.Fish);
                        fish.Velocity = new UnityEngine.Vector3(30f, 0f, 0f);
                        var puppet = guest.FaunaHere().First(f => f.StreamId == fish.StreamId);
                        world.Run(4f + seed * 0.07f);
                        fish.Velocity = UnityEngine.Vector3.zero;
                        float stopX = fish.transform.position.x;
                        for (int i = 0; i < 240; i++) { world.Step(); worst = MathF.Max(worst, puppet.transform.position.x - stopX); }
                    }
                    Measured["open: worst overshoot past a stop at 30 u/s under 30% pose loss (u)"] = worst.ToString("F1");
                    return worst > 1f;
                });

            Open("s5: a guest's Spawn Matrix press is dropped when the host has no Spawn Matrix registered for the cell",
                "EcologyToyRelay.ServerRelease hands a POPULATION release to a toy registered on the host (RegisterPopulationHost, from SpawnMatrixToy.Configure). With none, the guest's request is dropped and the guest is told nothing.",
                () =>
                {
                    var world = new World(97);
                    var host = NewHost(world);
                    world.StartHost(host);
                    var guest = JoinFresh(world);
                    world.Run(2f);
                    int before = host.FaunaHere().Count;
                    guest.Enter();
                    bool asked = EcologyToyRelay.TryAskHost(guest.Cell, world.Shark, CosmicShore.Data.Domains.Gold, null, population: true);
                    world.Run(1f);
                    return asked && host.FaunaHere().Count == before;
                });

            Open("a puppet shapeshifter takes a prism loss against the NEW form's count while its body is still the old form",
                "ShapeshifterFormReplica.Receive records the event before the queued change is applied, so AcceptsPrismLoss bounds an index by the next form's prisms while the body still holds the previous form's. The count is reconciled by the next form event (S4's own watch item).",
                () =>
                {
                    var guest = new ShapeshifterFormReplica();
                    guest.EnterPuppet();
                    guest.Receive(new ShapeshifterFormState { Epoch = 1, Form = 2, Target = 9, Prisms = 8, Seconds = 3f }, false, 2);
                    guest.Receive(new ShapeshifterFormState { Epoch = 2, Form = 9, Target = 4, Prisms = 3, Seconds = 1f }, true, 2);   // queued
                    return !guest.AcceptsPrismLoss(5);   // prism 5 of the 8 the body still has is refused
                });
        }

        static int Report()
        {
            int pass = Results.Count(r => r.State == 'P'), fail = Results.Count(r => r.State == 'F');
            int skip = Results.Count(r => r.State == 'S'), open = Results.Count(r => r.State == 'O');
            if (!Quiet)
            {
                foreach (var g in Results.GroupBy(r => r.Group))
                {
                    Console.WriteLine($"== {g.Key}: {g.Count(r => r.State == 'P')} passed, {g.Count(r => r.State == 'F')} failed, " +
                                      $"{g.Count(r => r.State == 'S')} could not run, {g.Count(r => r.State == 'O')} open");
                    foreach (var r in g)
                    {
                        string tag = r.State switch { 'P' => "  PASS ", 'F' => "  FAIL ", 'S' => "  SKIP ", _ => "  OPEN " };
                        Console.WriteLine(tag + r.Name + (string.IsNullOrEmpty(r.Detail) ? "" : "\n         " + r.Detail));
                    }
                }
                foreach (var m in Measured) Console.WriteLine($"  measured: {m.Key} = {m.Value}");
                Console.WriteLine($"RESULT: {(fail == 0 ? "PASS" : "FAIL")}  ran {pass + fail}, passed {pass}, failed {fail}, could not run {skip}, open findings {open}");
            }
            return fail;
        }

        public static int Main(string[] args)
        {
            if (args.Contains("--self-test")) return SelfTest();
            RunAll();
            if (args.Contains("--list"))
            {
                foreach (var r in Results) Console.WriteLine($"{r.State} {r.Group}/{r.Name}{(r.State == 'S' ? "  (" + r.Detail + ")" : "")}");
                return 0;
            }
            return Report() == 0 ? 0 : 1;
        }

        // ── --self-test: each planted defect must turn the bar that holds it red ─────────────────────────────────
        public static string Planted = "";

        static int SelfTest()
        {
            var plants = new (string defect, string mustFail)[]
            {
                ("nunit-false-assert", "selftest/the NUnit stand-in reports a false assert"),
                ("no-adoption", "scenario/a: a guest joins a host whose lava lamp grew before its session started"),
                ("corrupt-pose", "scenario/poses: puppets follow the host through loss and reordering, and stop where it stops"),
                ("drop-reliable-event", "scenario/f: a guest's shot kills through the host, once, and every peer withers its own"),
                ("corrupt-slot", "scenario/a: a guest joins a host whose lava lamp grew before its session started"),
                ("guest-seeds-synced", "scenario/c: solo, offline and a cell with no stream keep seeding; a guest of a streamed cell does not"),
            };
            int bad = 0;
            Quiet = true;
            Planted = "";
            Results.Clear();
            RunAll();
            if (Results.Any(r => r.State == 'F'))
            {
                Console.WriteLine("self-test: the harness is not green without a planted defect; run it plain first");
                return 1;
            }
            foreach (var (defect, mustFail) in plants)
            {
                Planted = defect;
                Results.Clear();
                if (defect == "nunit-false-assert")
                    Case("selftest", "the NUnit stand-in reports a false assert", () => NUnit.Framework.Assert.AreEqual(1, 2, "planted"));
                else
                    ScenarioCases();
                var hit = Results.FirstOrDefault(r => r.Group + "/" + r.Name == mustFail);
                bool ok = hit != null && hit.State == 'F';
                Console.WriteLine($"  {(ok ? "PASS" : "FAIL")}  planted '{defect}': {(ok ? "caught by" : "NOT caught by")} {mustFail}" +
                                  (ok ? $"\n         {hit.Detail}" : ""));
                if (!ok) bad++;
            }
            Planted = "";
            Console.WriteLine($"SELF-TEST: {(bad == 0 ? "PASS" : "FAIL")}  {plants.Length - bad} of {plants.Length} planted defects caught");
            return bad == 0 ? 0 : 1;
        }
    }
}
