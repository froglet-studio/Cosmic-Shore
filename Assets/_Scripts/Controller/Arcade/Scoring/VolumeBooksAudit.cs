using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The volume books' scripted test scene (Garrett, 2026-12-09: "know what you expect to get from the test, and then
    /// measure the same result"). Run inside a live Brood Rush match whose pilots are held still: it lays prisms of a
    /// known size for three real pilots (two team-mates and an opponent) INSIDE and OUTSIDE the nucleus, then shields,
    /// destroys and steals them, and after every step compares what each pilot's books, the team's books, the nucleus
    /// control tally and the scoreboard's pilot score moved by against what the step should move them by, written down
    /// before the step runs.
    ///
    /// <para>The expectations are the scoring rule as Garrett set it: a pilot scores VC + VD; VC is the volume they
    /// increased in their own domain (laid, restored, grown, a shield's shell, stolen), VD the volume they took off an
    /// opposing domain (destroyed or stolen; a steal counts as both); and in Brood Rush only what happens INSIDE the
    /// nucleus counts. A steal from a team-mate moves volume inside the team, so the team's score does not move.
    /// Nucleus control (<see cref="Cell.GetNucleusDomainVolume"/>) counts boxes, not shells; a team's super-shielded prism counts its box.</para>
    ///
    /// <para>Server only, never in a shipped flow: the Amoebius judge runs it headless (<c>"audit": "volume-books"</c>,
    /// Port/src/CosmicShore.Player/BroodJudge.cs). It yields seconds to wait (a float) or null for one frame.</para>
    /// </summary>
    public static class VolumeBooksAudit
    {
        /// <summary>One measured quantity of one step: what it should have moved by, and what it did.</summary>
        public struct Check
        {
            public string Step;
            public string What;
            public float Expected;
            public float Measured;
            public bool Pass => Mathf.Abs(Expected - Measured) <= Mathf.Max(0.05f, 0.002f * Mathf.Abs(Expected));
        }

        /// <summary>The edge of every audit prism: a cube of <see cref="Edge"/>, volume <see cref="Box"/>.</summary>
        public const float Edge = 4f;
        public const float Box = Edge * Edge * Edge;

        const float Settle = 0.75f;   // the cell's volume tally recomputes every 0.25 s and harvests a frame later

        struct Snapshot
        {
            public VolumeLedger.Line A, A2, B;
            public float ScoreA, ScoreA2, ScoreB, NucleusA, NucleusB;
            public float ReplicatedA, ReplicatedB;
        }

        public static IEnumerator Run(GameDataSO gameData, Cell cell, IPlayer a, IPlayer a2, IPlayer b, List<Check> into)
        {
            var books = gameData.VolumeLedger;
            var spawn = a.Vessel.VesselStatus.VesselPrismController.PrismSpawnChannel;
            Vector3 centre = cell.transform.position;
            float r = cell.NucleusWorldRadius;
            int slot = 0;
            Vector3 Inside() => centre + Direction(slot++) * (0.45f * r);
            Vector3 Outside() => centre + Direction(slot++) * (r + Mathf.Max(80f, 0.35f * r));

            Snapshot Take() => new()
            {
                A = books.Get(a.Name), A2 = books.Get(a2.Name), B = books.Get(b.Name),
                ScoreA = BroodRushScoringRuleSO.PilotScore(gameData, a.Name),
                ScoreA2 = BroodRushScoringRuleSO.PilotScore(gameData, a2.Name),
                ScoreB = BroodRushScoringRuleSO.PilotScore(gameData, b.Name),
                NucleusA = cell.GetNucleusDomainVolume(a.Domain), NucleusB = cell.GetNucleusDomainVolume(b.Domain),
                ReplicatedA = Replicated(a.Name), ReplicatedB = Replicated(b.Name),
            };

            // The books' replicated copy (IRoundStats.BooksTotal), which the Mass-Space build games score on
            // (ScoringMetric.VolumeBooks, MassSpaceBooks): it must always equal the server's line.
            float Replicated(string pilot) => gameData.TryGetRoundStats(pilot, out var s) ? s.BooksTotal : float.NaN;

            // Expected moves of one step: every quantity not named moves by 0.
            void Compare(string step, Snapshot before, Snapshot after, float aVC = 0, float aVD = 0, float aLost = 0,
                float a2VC = 0, float bVC = 0, float bVD = 0, float bLost = 0, int bSuper = 0, float nucA = 0, float nucB = 0)
            {
                void Add(string what, float expected, float measured) =>
                    into.Add(new Check { Step = step, What = what, Expected = expected, Measured = measured });
                Add($"{a.Name} VC", aVC, after.A.Created - before.A.Created);
                Add($"{a.Name} VD", aVD, after.A.Reduced - before.A.Reduced);
                Add($"{a.Name} lost", aLost, after.A.Lost - before.A.Lost);
                Add($"{a2.Name} VC", a2VC, after.A2.Created - before.A2.Created);
                Add($"{b.Name} VC", bVC, after.B.Created - before.B.Created);
                Add($"{b.Name} VD", bVD, after.B.Reduced - before.B.Reduced);
                Add($"{b.Name} lost", bLost, after.B.Lost - before.B.Lost);
                Add($"{b.Name} super-shields broken", bSuper, after.B.SuperShieldsBroken - before.B.SuperShieldsBroken);
                Add($"{a.Name} scoreboard", aVC + aVD, after.ScoreA - before.ScoreA);
                Add($"{a.Domain} team score", aVC + aVD + a2VC, after.ScoreA + after.ScoreA2 - before.ScoreA - before.ScoreA2);
                Add($"{b.Domain} team score", bVC + bVD, after.ScoreB - before.ScoreB);
                Add($"{a.Domain} nucleus control", nucA, after.NucleusA - before.NucleusA);
                Add($"{b.Domain} nucleus control", nucB, after.NucleusB - before.NucleusB);
                Add($"{a.Name} replicated books", after.A.Total, after.ReplicatedA);
                Add($"{b.Name} replicated books", after.B.Total, after.ReplicatedB);
            }

            // A fact about the scene itself (the prism is where the step needs it): a failure here means the step did not
            // happen as scripted, so the books' checks of that step say nothing.
            void State(string step, string what, float expected, float measured) =>
                into.Add(new Check { Step = step, What = what, Expected = expected, Measured = measured });

            float shell = VolumeLedger.ShieldExtra(Box, true, false);
            float superShell = VolumeLedger.ShieldExtra(Box, false, true);
            var laid = new List<Prism>();

            Prism Lay(IPlayer owner, Vector3 at)
            {
                var ret = spawn.RaiseEvent(new PrismEventData
                {
                    ownDomain = owner.Domain, Rotation = Quaternion.identity, SpawnPosition = at,
                    Scale = Vector3.one * Edge, PrismType = PrismType.Interactive,
                });
                if (!ret.SpawnedObject || !ret.SpawnedObject.TryGetComponent(out Prism prism)) return null;
                prism.TargetScale = Vector3.one * Edge;
                prism.ownerID = owner.Name;
                prism.ChangeTeam(owner.Domain);
                prism.waitTime = 0f;
                var trail = new Trail();
                trail.Add(prism);
                prism.Initialize(owner.Name);
                prism.AdmitTargetScale(Vector3.one * Edge);
                prism.TargetScale = Vector3.one * Edge;
                laid.Add(prism);
                return prism;
            }

            IEnumerator Settled(Prism p)
            {
                for (int i = 0; i < 120 && p && !p.IsCreationComplete; i++)
                {
                    p.CompleteCreationImmediately();
                    yield return null;
                }
                if (p) p.CompleteGrowthImmediately();
                yield return Settle;
            }

            void Destroy(Prism p, IPlayer by) =>
                p.Damage(Vector3.forward, by?.Domain ?? Domains.Blue, by?.Name, devastate: true);

            yield return Settle;

            // 1. Laid inside the nucleus: the layer's VC and the nucleus both gain the box.
            var s0 = Take();
            var pIn = Lay(a, Inside());
            yield return Settled(pIn);
            var s1 = Take();
            Compare("1 lay inside", s0, s1, aVC: Box, nucA: Box);

            // 2. Laid outside: nothing counts.
            var pOut = Lay(a, Outside());
            yield return Settled(pOut);
            var s2 = Take();
            Compare("2 lay outside", s1, s2);

            // 3. Shield inside: the shell is VC; nucleus control counts boxes only.
            pIn.ActivateShield();
            yield return Settle;
            var s3 = Take();
            Compare("3 shield inside", s2, s3, aVC: shell);
            State("3 shield inside", "prism shielded", 1, pIn.prismProperties.IsShielded ? 1 : 0);

            // 4. Shield outside: nothing.
            pOut.ActivateShield();
            yield return Settle;
            var s4 = Take();
            Compare("4 shield outside", s3, s4);

            // 5. An opponent's hit pops the shield inside: the shell is taken off the layer's domain by the opponent.
            pIn.Damage(Vector3.forward, b.Domain, b.Name);
            yield return Settle;
            var s5 = Take();
            Compare("5 opponent pops shield inside", s4, s5, aLost: shell, bVD: shell);
            State("5 opponent pops shield inside", "prism standing, unshielded", 1,
                !pIn.destroyed && !pIn.prismProperties.IsShielded ? 1 : 0);

            // 6. The opponent destroys it inside: the layer loses the box, the opponent takes it as VD.
            Destroy(pIn, b);
            yield return Settle;
            var s6 = Take();
            Compare("6 opponent destroys inside", s5, s6, aLost: Box, bVD: Box, nucA: -Box);

            // 7. The opponent destroys the shielded prism outside: nothing.
            pOut.DeactivateShields();
            yield return null;
            Destroy(pOut, b);
            yield return Settle;
            var s7 = Take();
            Compare("7 opponent destroys outside", s6, s7);

            // 8. The opponent steals inside: VC and VD for the thief, a loss for the layer, the nucleus changes hands.
            var pSteal = Lay(a, Inside());
            yield return Settled(pSteal);
            var s8a = Take();
            pSteal.Steal(b.Name, b.Domain);
            yield return Settle;
            var s8 = Take();
            Compare("8 opponent steals inside", s8a, s8, aLost: Box, bVC: Box, bVD: Box, nucA: -Box, nucB: Box);

            // 9. The opponent steals outside: nothing (the lay outside counted nothing either).
            var pStealOut = Lay(a, Outside());
            yield return Settled(pStealOut);
            var s9a = Take();
            pStealOut.Steal(b.Name, b.Domain);
            yield return Settle;
            var s9 = Take();
            Compare("9 opponent steals outside", s9a, s9);

            // 10. A team-mate "steals" inside: a prism already wears their colour, so nothing changes hands (the game refuses
            //     a steal into the prism's own domain) and nothing moves.
            var pMate = Lay(a, Inside());
            yield return Settled(pMate);
            var s10a = Take();
            pMate.Steal(a2.Name, a2.Domain);
            yield return Settle;
            var s10 = Take();
            Compare("10 team-mate steals inside", s10a, s10);

            // 11. Super-shielded inside, cracked by the opponent (SuperShieldCrack: the way every weapon that breaks one
            //     does it) and then destroyed: the layer loses box and shell, the opponent takes both as VD and one
            //     super-shield broken. A team's super-shielded prism holds the nucleus like any other (Garrett, 2026-12-09).
            var pSuper = Lay(a, Inside());
            yield return Settled(pSuper);
            var s11a = Take();
            pSuper.ActivateSuperShield();
            yield return Settle;
            var s11b = Take();
            Compare("11a super-shield inside", s11a, s11b, aVC: superShell);
            SuperShieldCrack.TryCrack(pSuper, b.Name, b.Domain, alsoShielded: false, leaveRegularShield: false);
            yield return null;
            Destroy(pSuper, b);
            yield return Settle;
            var s11 = Take();
            Compare("11b opponent breaks super-shield inside", s11b, s11, aLost: Box + superShell, bVD: Box + superShell,
                bSuper: 1, nucA: -Box);

            // 12. Destroyed inside by no pilot (a creature, the arena): the layer loses it, nobody scores.
            var pWild = Lay(a, Inside());
            yield return Settled(pWild);
            var s12a = Take();
            Destroy(pWild, null);
            yield return Settle;
            var s12 = Take();
            Compare("12 no-pilot destroys inside", s12a, s12, aLost: Box, nucA: -Box);

            // 13. The end count: what each pilot's books say they hold is what the field holds (within the zone).
            var roster = new List<string> { a.Name, a2.Name, b.Name };
            var before = new Dictionary<string, VolumeLedger.Line>();
            foreach (var n in roster) before[n] = books.Get(n);
            books.CountLive(PrismSpatialIndex.Instance, roster);
            foreach (var n in roster)
            {
                var line = books.Get(n);
                into.Add(new Check { Step = "13 end count", What = $"{n} books left vs field", Expected = line.Remaining, Measured = line.Counted });
            }

            foreach (var p in laid)
                if (p && !p.destroyed) Destroy(p, null);
        }

        static Vector3 Direction(int i)
        {
            // Spread the sites over the sphere so no two audit prisms touch.
            float y = 1f - 2f * ((i * 0.618034f) % 1f);
            float t = i * 2.399963f;
            float s = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
            return new Vector3(Mathf.Cos(t) * s, y, Mathf.Sin(t) * s);
        }
    }
}
