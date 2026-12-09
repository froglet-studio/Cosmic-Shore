using System.Collections.Generic;
using CosmicShore.Utility;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// <b>Breakwater</b> — the Sparrow-only station race. A polar START GATE plus a closed circuit
    /// of danger-woven dishes, flown in order, twice; the first DOMAIN whose LEAD RUNNER is home
    /// wins. Arriving at a station you choose how to open it: fire a skyburst and vaporise a door,
    /// flip to turret stance and saw the weave, or thread the eye and take nothing but nerve.
    ///
    /// <para><b>It is a <see cref="GateRaceController"/>, and almost all of it is.</b> The ordered
    /// course, the geometry broadcast, the rings, the crossing detection, the
    /// owner-detects/server-records round trip, the AI steering, the lead-runner fold and the final
    /// scores all live in the platform, shared with Switchback and Headlong. What is left here is
    /// the three things that are actually this mode: which course to generate, that the course has
    /// a lead-in gate, and the STATIONS the rings are the mouths of.</para>
    ///
    /// <para><b>The lead-in gate is the one thing Breakwater asked the platform for.</b>
    /// <see cref="LeadInGates"/> is 1: crossing 0 is the start gate and every crossing after it
    /// wraps over the circuit alone, so the gate is threaded once and never re-offered. The
    /// alternative — folding it into the circuit — is the "sent me backward through the rings I
    /// came" defect this mode's own play-test produced, and the reason the gate sits off the
    /// circuit at all is a structural fairness result recorded in BREAKWATER.md.</para>
    ///
    /// <para><b>This class was 1,255 lines and hand-rolled every one of those platform jobs.</b>
    /// It was written before <c>GateRaceController</c> existed and argued, in the doc, that the
    /// shared seam would be too thin to be worth it. Headlong disproved that; the retraction is in
    /// BREAKWATER.md under "What is NOT shared".</para>
    /// </summary>
    public partial class BreakwaterController : GateRaceController
    {
        [Header("AI nose lead")]
        [Tooltip("Each AI's nose lead by hull (AIPilot.NoseLeadGain) and nose follow rate (0 = the fleet lag), set as it is " +
                 "armed. A hull with no row flies with the lead off. Sparrow: nose 13.9/s, trained in this race with its drive " +
                 "(time_ai_search.py, Sparrow run4, 2026-11-17; run3 flew 7.9). The rate is Legendary's: the lower levels set " +
                 "their own below. The lead stays 1.29: at 7.9/s and faster any lead up to 2.6 judges from the command alone " +
                 "(AIPilot.EffectiveNoseLeadGain floors at 1), and run4's 2.08 would have changed Easy and Medium. At the fleet " +
                 "lag a lead of 2 circled stations for minutes (BREAKWATER.md, AI: the nose lead) and at 1 every I4 race timed out.")]
        [SerializeField] AINoseLeadRow[] aiNoseLead = { new AINoseLeadRow(VesselClassType.Sparrow, 1.29f, noseFollow: 13.9f) };

        protected override AINoseLeadRow[] AINoseLeadTable => aiNoseLead;

        [Tooltip("The AI nose's follow rate per second by the lobby's AI difficulty (Easy / Medium / Hard / Legendary), set as " +
                 "each AI is armed, over the row above; a negative entry keeps the row's rate. Before 2026-11-17 every level " +
                 "flew the trained 7.9/s, and from I2 up (the Time level-5 start) Medium raced as fast as Legendary (89 / 78 / " +
                 "83 s against 82 / 82 / 81 at I2-I4, the real game). Measured in the real game on course seeds 1-3, the AI " +
                 "alone (Tools/Build/time_ladder_judge.py): Easy 1.8 about 126-133 s at every rung, Medium 2.0 about 110-120, " +
                 "Hard 3.5 about 84-109, Legendary 7.9 about 80-99 (elemental loop step 2, BREAKWATER.md \"AI: pace by difficulty\").")]
        [SerializeField] SwitchbackNoseFollow aiNoseFollowByDifficulty = new(1.8f, 2f, 3.5f, -1f);

        protected override void OnRacerArmed(IPlayer pilot)
        {
            var transformer = pilot?.Vessel?.VesselStatus?.VesselTransformer;
            if (transformer == null) return;
            float rate = aiNoseFollowByDifficulty.For((int)gameData.AIDifficultyFor(pilot));
            if (rate >= 0f) transformer.AINoseFollowPerSecond = rate;
        }

        [Header("Breakwater")]
        [Tooltip("The station geometry — dishes, collars, danger plugs and the shoals strung " +
                 "along the legs. INSTANTIATED rather than spawned off the asset, because this " +
                 "one is handed the match's course and writing per-match state onto a prefab " +
                 "asset is an edit to that asset in the Editor.")]
        [SerializeField] SpawnableBreakwater arenaPrefab;

        [Tooltip("Laps of the CIRCUIT. The start gate is not part of a lap, so a race is " +
                 "1 + (stations - 1) x laps crossings. Authored in the end-condition overrides; " +
                 "this is only the fallback for a missing asset.")]
        [SerializeField, Min(1)] int lapsFallback = BreakwaterCourseSettings.DefaultLaps;

        protected override string ModeName => "Breakwater";

        /// <summary>
        /// Breakwater flies Regatta's gate steering (<see cref="GateRaceController.AICommitFromApproachPoint"/>), as
        /// Switchback does since 2026-10-26: Breakwater is the Sparrow's training minigame
        /// (Docs/AI_SYSTEM/MINIGAME_TRAINING_PLAN.md). With the shipped steering the 280 u approach point sat outside the
        /// 240 u commit radius on any leg over 700 u, and the AI Sparrows circled it: about 1 station a minute, circling
        /// 56% of the race in Yash's five recorded races (2026-10-20), stuck at station 1 for 71-106 s at I4. Offline on
        /// those five courses (<c>Tools/Build/switchback_dolphin_sim.py</c>, SPARROW_BREAKWATER): stuck on three of
        /// five and through the danger weave at 12-13 of 15 stations on the other two; with it, every station threaded
        /// through the 18 u eye. The approach point now lies inside the commit radius (ApproachLeadFor) and the line is
        /// through the station's centre, which is the eye.
        /// </summary>
        protected override bool AICommitFromApproachPoint => true;

        /// <summary>The course: a start gate (the platform's one lead-in) plus a closed circuit.
        /// See the class summary - the single lead-in is the whole of what this mode needed the
        /// shared platform to learn.</summary>
        protected override RaceCourseSource CreateCourseSource() =>
            new BreakwaterCourseSource { LapsFallback = lapsFallback };

        /// <summary>
        /// Breakwater keeps its spawn pads (<see cref="BreakwaterCourse.SpawnPadRing"/>): the course, its barriers and
        /// its ruins are all generated clear of them, so moving the seats would stand pilots where nothing was kept
        /// clear. Only the facing changes: each pilot on its equatorial pad is turned to look through the start gate on
        /// the pole, at its own point inside the mouth (<see cref="RaceStartGrid.AimThrough"/>), instead of at the cell's
        /// centre with the start gate far above its nose.
        /// </summary>
        public override bool TryBuildSpawnPoses(int count, out Pose[] poses)
        {
            poses = null;
            if (!TryStartCourse(out var course, out _)) return false;
            var pads = CellSpawnFormation.Build(count, ResolveCellCentre(), BreakwaterCourseSettings.DefaultSpawnRingRadius,
                                                CellSpawnFormation.Formation.EquatorialRing);
            poses = RaceStartGrid.AimThrough(pads, course[0], course[0].Radius * RaceStartGrid.MouthAimFraction);
            return poses != null && poses.Length > 0;
        }

        /// <summary>
        /// The rings stand; hang the stations they are the mouths of. Called by the platform while
        /// the connecting panel still covers the screen, and BEFORE it releases — which is what
        /// the hand-off depends on: <c>Spawn</c> reaches
        /// <c>SpawnableBreakwater.LaySegmentsAsync</c>, which opens its OWN arena-build bracket
        /// before its first await, so the gate is already held by the lay itself by the time this
        /// returns and the panel never sees a moment with nothing pending.
        ///
        /// <para>The prism CONTAINER is left where <c>Spawn</c> puts it — the scene root, at world
        /// identity. The course is already in world coordinates, and a prism's emitted position is
        /// local to that container, so container-local IS world; re-parenting it under a
        /// controller that is not itself at the origin would slide the whole arena off the course
        /// it was built for.</para>
        /// </summary>
        protected override void OnCourseRaised()
        {
            if (arenaPrefab == null)
            {
                CSDebug.LogError("[Breakwater] No arena prefab assigned — the course has rings but " +
                                 "no stations, so every port is an open hoop and the mode's whole " +
                                 "fire/saw/thread choice is missing. Assign SpawnableBreakwater on " +
                                 "the controller.");
                return;
            }

            var arena = Instantiate(arenaPrefab, transform);
            arena.name = "BreakwaterArena";

            // Before Spawn, never after: Spawn runs the generation that reads it. The course source
            // does the posing so the arcade card's preview hangs the identical stations. The pads
            // are in the COURSE'S frame - the course was offset onto the cell before it was
            // broadcast, so these must be too.
            CourseSource.PoseCourseStructure(arena, _course, ResolveCellCentre());

            var container = arena.Spawn(Intensity);
            if (container) container.name = "BreakwaterArena (prisms)";

            LayRuins();
            LayBarriers();
        }

        // GateRaceController.Update runs the race and a subclass must not declare Update; LateUpdate is free. Declared
        // once, here, for every partial.
        void LateUpdate()
        {
            TickRuins();
            TickBarriers();
            TickHeat();
        }

        // The ruins are not cleared on despawn: like the arena they stand under a scene object and go with the scene
        // (a replay reloads it), and LayRuins clears the last course's before it lays. The barriers likewise.
    }
}
