using System.Collections;
using System.Collections.Generic;
using CosmicShore.Utility;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using System.Linq;

namespace CosmicShore.Gameplay
{
    public sealed class IntensityWiseLifeSpawner : CellLifeSpawnerBase
    {
        // Fauna spawn-interval multipliers by CellAggressionLevel (3 levels).
        // Lower = faster cadence under stress so reinforcements arrive when needed.
        static readonly float[] FaunaSpawnIntervalByAggression = { 1f, 0.55f, 0.25f };

        static float ScaleFaunaInterval(Cell host, float baseSeconds)
        {
            if (!host) return baseSeconds;
            int idx = Mathf.Clamp((int)host.AggressionLevel, 0, FaunaSpawnIntervalByAggression.Length - 1);
            return Mathf.Max(0.05f, baseSeconds * FaunaSpawnIntervalByAggression[idx]);
        }

        protected override void OnStart(Cell host, CellConfigDataSO config, CellRuntimeDataSO runtime, GameDataSO gameData)
        {
            Track(host, SpawnInitialFlora(host, config, runtime, gameData));
            Track(host, SpawnInitialFauna(host, config, runtime, gameData));
        }

        // ------------------------------- FLORA -------------------------------

        IEnumerator SpawnInitialFlora(Cell host, CellConfigDataSO config, CellRuntimeDataSO runtime, GameDataSO gameData)
        {
            var spawnProfile = config.SpawnProfile;
            if (!spawnProfile) yield break;
            if (spawnProfile.SupportedFloras is not { Count: > 0 })
                yield break;

            // No excluded-domain roll - the locked no-domain-asymmetry invariant: all three
            // domains seed flora uniformly. Passing null keeps legacy SpawnProfile assets with
            // the old serialized FloraExcludeLocalDomain=true inert (same as RandomLifeSpawner).
            Domains? excluded = null;

            // Seed into a world that EXISTS when that world prepares ground - RandomLifeSpawner's rule, here
            // for the cells that need it (an IntensityWise cell runs THIS spawner, so a planting-site rule
            // living only in the other one is dead code exactly where a mode asked for it). Gated on the
            // environment declaring sites, so every IntensityWise cell whose world sows none plants on the
            // same clock it always did. Bounded, so a build that never lands can't mute the cell's flora.
            if (config.EnvironmentPrefab is CellEnvironmentSpawnableBase { PreparesPlantingSites: true })
            {
                float deadline = Time.time + 25f;
                while (host && host.IsEnvironmentBuildPending && Time.time < deadline)
                    yield return null;
            }

            // Per user spec: flora begin spawning with random domains at count=0. The
            // SpawnProbability is applied as a per-attempt roll inside SpawnFloraTypeLoop
            // (NOT as a once-at-startup gate that previously killed the loop on a single
            // failed roll). All configured flora types get a fair shot every cycle.
            foreach (var floraCfg in spawnProfile.SupportedFloras)
            {
                if (!floraCfg || !floraCfg.FloraPrefab) continue;
                Track(host, SpawnFloraTypeLoop(host, spawnProfile, floraCfg, excluded));
            }
        }

        IEnumerator SpawnFloraTypeLoop(
            Cell host,
            SpawnProfileSO spawnProfile,
            FloraConfigurationSO floraCfg,
            Domains? excluded)
        {
            // Cell density scalar: the SpawnProfile is the per-intensity asset, so scaling the
            // seed batch is how one cell config makes a bigger or smaller forest out of the same
            // species assets. Through the CELL, never the profile: every flora producer must resolve its
            // population numbers at one accessor or the density scalar ends up live in one
            // producer and dead in the next (Cell.ResolveFloraPopulation, Docs/ECOSYSTEM.md §32).
            // This used to be an inline copy of the scaling, duplicated verbatim in both spawners.
            int initialCount = host.ResolveFloraPopulation(Mathf.Max(0, floraCfg.InitialSpawnCount));
            float initialInterval = Mathf.Max(0f, spawnProfile.FloraSpawnIntervalSeconds);

            // Initial batch - gated on FloraPlantingEnabled and per-attempt probability. Planted through
            // PlantFlora, the shared seam that roots a plant on its environment's prepared ground when there
            // is any and otherwise makes exactly the old SpawnFlora call (the planting-site path used to be
            // RandomLifeSpawner-only, so a site-sowing world in an IntensityWise cell dispersed its plants).
            for (int i = 0; i < initialCount; i++)
            {
                if (host && host.FloraPlantingEnabled && !host.IsFloraAtCap(floraCfg)
                    && AllowSpawn(floraCfg.SpawnProbability))
                    PlantFlora(host, floraCfg, excluded);

                // Spread instantiation across frames. WaitForSeconds when an interval
                // is configured; otherwise yield a single frame so a large InitialSpawnCount
                // doesn't instantiate every (prism-bodied) life form in one frame - that
                // showed up as a ~48% frame spike in Cell.SpawnFaunaTypeLoop_Random.
                if (i < initialCount - 1)
                {
                    if (initialInterval > 0f) yield return new WaitForSeconds(initialInterval);
                    else yield return null;
                }
            }

            // Continuous spawn - the loop keeps ticking so spawning resumes if the
            // cell falls back across the planting hysteresis floor.
            while (true)
            {
                float waitPeriod = floraCfg.OverrideDefaultPlantPeriod
                    ? Mathf.Max(0f, (float)floraCfg.NewPlantPeriod)
                    : floraCfg.FloraPrefab.PlantPeriod;

                if (waitPeriod > 0f)
                    yield return CosmicShore.Utility.WaitCache.About(waitPeriod);
                else
                    yield return null;

                if (!host) yield break;
                if (!host.FloraPlantingEnabled) continue;
                if (!AllowSpawn(floraCfg.SpawnProbability)) continue;

                // SEEDER, not population driver - the same rule RandomLifeSpawner follows, and
                // it lives on the shared base precisely so it cannot be live in one spawner and
                // dead in the other (CellLifeSpawnerBase.FloraSeedDeficit, Docs/ECOSYSTEM.md §32).
                int toPlant = FloraSeedDeficit(host, floraCfg);
                for (int i = 0; i < toPlant; i++)
                {
                    if (!host || !host.FloraPlantingEnabled) break;
                    PlantFlora(host, floraCfg, excluded);
                    if (i + 1 < toPlant) yield return null;
                }
            }
        }

        // ------------------------------- FAUNA -------------------------------

        IEnumerator SpawnInitialFauna(Cell host, CellConfigDataSO config, CellRuntimeDataSO runtime, GameDataSO gameData)
        {
            var spawnProfile = config.SpawnProfile;
            if (!spawnProfile) yield break;
            if (spawnProfile.UseScoredWaveClock)
            {
                StartScoredWaveClock(host, config, runtime, spawnProfile);
                yield break;   // ON replaces the loops below, refused or not; it never falls back to them
            }
            var roster = host.FaunaRoster;   // the profile's species, or the element ladder's at I4 (Cell.FaunaRoster)
            if (roster is not { Count: > 0 })
            {
                // Fail loud: empty SupportedFaunas is almost always a data-wiring mistake.
                // Without this warning fauna silently never spawn (as happened in Menu_Main
                // with the Blob Cell SpawnProfile).
                CSDebug.LogWarning($"[IntensityWiseLifeSpawner] '{config.name}' SpawnProfile has no SupportedFaunas wired; cell-spawned fauna will never appear in this biome (LightFaunaManager populations are unaffected).");
                yield break;
            }

            foreach (var faunaCfg in roster)
            {
                if (!faunaCfg)
                {
                    CSDebug.LogWarning($"[IntensityWiseLifeSpawner] '{config.name}' has a null FaunaConfigurationSO entry in SupportedFaunas.");
                    continue;
                }
                if (!faunaCfg.FaunaPrefab)
                {
                    CSDebug.LogWarning($"[IntensityWiseLifeSpawner] FaunaConfiguration '{faunaCfg.name}' has no FaunaPrefab; skipping.");
                    continue;
                }
                if (faunaCfg.SpawnProbability <= 0f)
                {
                    CSDebug.LogWarning($"[IntensityWiseLifeSpawner] FaunaConfiguration '{faunaCfg.name}' has SpawnProbability <= 0; fauna of this type will never roll true. Set to 1 to always spawn.");
                    continue;
                }
                Track(host, SpawnFaunaTypeLoop(host, runtime, spawnProfile, faunaCfg));
            }
        }

        IEnumerator SpawnFaunaTypeLoop(
            Cell host,
            CellRuntimeDataSO runtime,
            SpawnProfileSO spawnProfile,
            FaunaConfigurationSO faunaCfg)
        {
            // Cell density scalar, the fauna twin of the flora one above: the SpawnProfile is the
            // per-intensity asset, so scaling the seed batch here is how one cell config carries
            // more wildlife than another out of the same species assets. Asked of the CELL, which
            // owns the profile - see Cell.ResolveFaunaPopulation for why every producer must.
            int initialCount = Mathf.Max(0, host.ResolveFaunaFloor(faunaCfg, faunaCfg.InitialSpawnCount));
            float initialInterval = Mathf.Max(0f, spawnProfile.FaunaSpawnIntervalSeconds);

            // Initial batch - gated on FaunaSpawningEnabled (cell holds mass) +
            // per-attempt probability.
            for (int i = 0; i < initialCount; i++)
            {
                if (host && host.FaunaSpawningEnabled && AllowSpawn(faunaCfg.SpawnProbability))
                    TrySpawnFauna(host, runtime, faunaCfg);

                // Spread instantiation across frames. WaitForSeconds when an interval
                // is configured; otherwise yield a single frame so a large InitialSpawnCount
                // doesn't instantiate every (prism-bodied) life form in one frame - that
                // showed up as a ~48% frame spike in Cell.SpawnFaunaTypeLoop_Random.
                if (i < initialCount - 1)
                {
                    if (initialInterval > 0f) yield return new WaitForSeconds(initialInterval);
                    else yield return null;
                }
            }

            // Continuous spawn - interval scales with aggression so reinforcements
            // arrive faster when the cell is under stress. Seed the spawn-cycle
            // telemetry before the first wait so the indicator ring starts at 0%
            // instead of stuck-at-100% (the "never spawned" sentinel value).
            host.RecordFaunaSpawn();
            while (true)
            {
                // The cell resolves the period (a mode's rule set may author its own interval).
                float wait = host.ResolveFaunaSpawnPeriod(spawnProfile);
                wait = ScaleFaunaInterval(host, wait);
                yield return CosmicShore.Utility.WaitCache.About(wait);

                if (!host) yield break;
                if (!host.FaunaSpawningEnabled) continue;
                if (!AllowSpawn(faunaCfg.SpawnProbability)) continue;

                // One creature a tick, or - under a mode's rule set - as many as keep the spawn rate across its
                // interval, released over its window (TrySpawnFauna still honours the cap on each one).
                int amount = host.ResolveFaunaWaveAmount(spawnProfile, 1);
                float window = host.FaunaWaveReleaseSeconds;
                float start = Time.time;
                host.RecordFaunaSpawn();   // the ring restarts as the wave begins, not when its last creature lands
                for (int i = 0; i < amount; i++)
                {
                    while (i > 0 && i >= CellRuleSetSO.DueBy(amount, Time.time - start, window))
                    {
                        yield return null;
                        if (!host) yield break;
                    }
                    TrySpawnFauna(host, runtime, faunaCfg);
                    if (i + 1 < amount && window <= 0f) yield return null;   // one a frame without a window
                }
            }
        }

        void TrySpawnFauna(Cell host, CellRuntimeDataSO runtime, FaunaConfigurationSO faunaCfg)
        {
            // Staged release, same rule the RandomLifeSpawner enforces: a species seeds only
            // while its ReleaseTier is at or below the cell's. Gated HERE, at the single spawn
            // funnel this class has, so both the initial batch and the continuous loop obey it.
            // The gate belongs to the CELL, so which spawner a biome happens to use must never
            // decide whether a mode's seal holds. Defaults (config tier 0, cell int.MaxValue via
            // SpawnProfileSO.InitialFaunaReleaseTier) leave every shipped biome unchanged.
            if (faunaCfg.ReleaseTier > host.FaunaReleaseTier) return;

            // Honour the performance backstop. This loop spawns ONE creature per tick forever,
            // so without a cap a long match walks a species past MaxLivePopulation - the number
            // the collider budget was sized against - even though reproduction
            // (Fauna.TryReproduce) respects it. The other spawner has always capped here
            // (FaunaReproductionRules.SeedSpawnCount); 0 still means uncapped. The CELL resolves
            // it so the cap moves with the profile's FaunaPopulationScale (Cell.IsFaunaAtCap).
            if (host.IsFaunaAtCap(faunaCfg)) return;

            // Prefer the crystal as the initial goal, but fall back to the cell's own
            // position. The previous implementation silently skipped spawning when no
            // crystal existed, which contributed to fauna never appearing in cells
            // whose crystal hadn't spawned yet.
            //
            // NOTE both of those fallbacks are AT OR NEAR THE CELL CENTRE, and this call used
            // to pass no spawn POSITION at all - so SpawnFaunaWithDomain defaulted to the cell
            // centre too. Every creature in the biome was therefore born at the centre and
            // immediately swam to the crystal, which is fine for an ordinary cell and disastrous
            // for a mode whose whole arena is concentric rooms. SpawnFaunaBanded gives a banded
            // species its own point in its own room instead; an unbanded species still gets
            // exactly this goal and the legacy centre spawn.
            Vector3 goal = TryGetCrystalGoal(runtime, out var crystalGoal)
                ? crystalGoal
                : host.transform.position;

            // Per user spec: fauna spawn in the cell's controlling color, not random.
            Domains color = host.ControllingDomain;

            // Lineage-bind (inside SpawnFaunaBanded) so the species counts toward the cell's
            // live population and can reproduce if its config authors FeedsPerOffspring > 0.
            SpawnFaunaBanded(host, faunaCfg, color, goal);
        }

        // ------------------------- SCORED WAVE CLOCK -------------------------
        // Opt-in (SpawnProfileSO.UseScoredWaveClock, OFF by default; Docs/ECOSYSTEM.md §13). One wave of every
        // species and ONE wave event per period, for modes that score on the event.

        // Must match RandomLifeSpawner.FaunaSpawnBatchPerFrame and FaunaSpawnJitter (a deliberate private copy:
        // sharing them would change every Random cell).
        internal const int ScoredWaveAttemptsPerFrame = 6;
        internal const float ScoredWaveSpawnJitter = 150f;

        [System.Flags]
        internal enum ScoredWaveRefusals
        {
            None = 0,
            FullWavesOff = 1,
            SpawnRing = 2,
            Flora = 4,
            Satellite = 8,
            NoSpecies = 16,
        }

        /// <summary>Every reason this profile and cell can't run the scored wave clock.</summary>
        internal static ScoredWaveRefusals FindScoredWaveRefusals(
            SpawnProfileSO profile, bool isSatellite, bool hasSpecies)
        {
            var refusals = ScoredWaveRefusals.None;

            if (!profile.SeedFullWaveEveryTick) refusals |= ScoredWaveRefusals.FullWavesOff;

            // The same tests RandomLifeSpawner.SpawnFaunaPopulation uses to decide that a ring is active.
            bool herbivoreRing = profile.HerbivoreSpawnPointCount > 1 && profile.HerbivoreSpawnRadius > 0f;
            bool predatorRing = profile.PredatorSpawnPointCount > 0 && profile.PredatorSpawnRadius > 0f;
            if (herbivoreRing || predatorRing) refusals |= ScoredWaveRefusals.SpawnRing;

            if (profile.SupportedFloras is { Count: > 0 }) refusals |= ScoredWaveRefusals.Flora;
            if (isSatellite) refusals |= ScoredWaveRefusals.Satellite;
            if (!hasSpecies) refusals |= ScoredWaveRefusals.NoSpecies;

            return refusals;
        }

        /// <summary>The reasons as one log line.</summary>
        internal static string DescribeScoredWaveRefusals(ScoredWaveRefusals refusals)
        {
            var reasons = new List<string>();
            if ((refusals & ScoredWaveRefusals.FullWavesOff) != 0) reasons.Add("SeedFullWaveEveryTick is off");
            if ((refusals & ScoredWaveRefusals.SpawnRing) != 0) reasons.Add("a fauna spawn ring is active");
            if ((refusals & ScoredWaveRefusals.Flora) != 0)
                reasons.Add("the profile has flora (this refusal does NOT stop the flora: it may already be " +
                            "planting, and a GO restart repeats its first batch)");
            if ((refusals & ScoredWaveRefusals.Satellite) != 0) reasons.Add("the cell is a satellite");
            if ((refusals & ScoredWaveRefusals.NoSpecies) != 0)
                reasons.Add("no species has a config, a prefab and a SpawnProbability above 0");
            return string.Join("; ", reasons);
        }

        internal static bool CanHatchInScoredWave(FaunaConfigurationSO faunaCfg) =>
            faunaCfg && faunaCfg.FaunaPrefab && faunaCfg.SpawnProbability > 0f;

        /// <summary>
        /// Whether a species rolls for a place in the clock. Deliberately NOT RandomLifeSpawner's rule, which always
        /// rolls: Random.value can be exactly 1, so even a chance of 1 could leave a match with no clock.
        /// </summary>
        internal static bool NeedsScoredWaveStartRoll(float spawnProbability) => spawnProbability < 1f;

        /// <summary>One wave's running totals. One tally spans every species, so they share one frame budget.</summary>
        internal struct ScoredWaveTally
        {
            public int AttemptsThisFrame { get; private set; }
            public int Born { get; private set; }

            /// <summary>
            /// Whether attempt <paramref name="index"/> of a species' <paramref name="count"/> must wait a frame. Asked
            /// only BEFORE an attempt, so nothing waits after a wave's last one. Must match the batch and release
            /// window rules in RandomLifeSpawner.SpawnFaunaPopulation.
            /// </summary>
            public bool MustWait(int index, int count, float elapsed, float window) =>
                AttemptsThisFrame >= ScoredWaveAttemptsPerFrame ||
                (window > 0f && index >= CellRuleSetSO.DueBy(count, elapsed, window));

            public void StartFrame() => AttemptsThisFrame = 0;

            /// <summary>A failed spawn still uses its place in the frame; only a real birth is counted.</summary>
            public void RecordAttempt(bool born)
            {
                AttemptsThisFrame++;
                if (born) Born++;
            }
        }

        void StartScoredWaveClock(
            Cell host, CellConfigDataSO config, CellRuntimeDataSO runtime, SpawnProfileSO spawnProfile)
        {
            var roster = host.FaunaRoster;
            bool hasSpecies = roster != null && roster.Any(CanHatchInScoredWave);
            var refusals = FindScoredWaveRefusals(spawnProfile, host.IsSatellite, hasSpecies);
            if (refusals != ScoredWaveRefusals.None)
            {
                CSDebug.LogError($"[IntensityWiseLifeSpawner] Cell {host.ID} '{config.name}': the scored wave clock on '{spawnProfile.name}' did not start, so this spawner hatches no fauna: {DescribeScoredWaveRefusals(refusals)}.");
                return;
            }

            // One roll per species per start, like RandomLifeSpawner; a species that loses it sits out until a restart.
            var species = new List<FaunaConfigurationSO>(roster.Count);
            foreach (var faunaCfg in roster)
            {
                if (!CanHatchInScoredWave(faunaCfg))
                {
                    CSDebug.LogWarning($"[IntensityWiseLifeSpawner] Cell {host.ID} '{config.name}': the scored wave clock skips '{(faunaCfg ? faunaCfg.name : "a null species")}', which needs a prefab and a SpawnProbability above 0.");
                    continue;
                }
                if (NeedsScoredWaveStartRoll(faunaCfg.SpawnProbability) && !AllowSpawn(faunaCfg.SpawnProbability))
                    continue;
                species.Add(faunaCfg);
            }

            if (species.Count == 0)
            {
                CSDebug.LogWarning($"[IntensityWiseLifeSpawner] Cell {host.ID} '{config.name}': every species lost its start roll, so the scored wave clock on '{spawnProfile.name}' is off until the spawner restarts.");
                return;
            }

            Track(host, RunScoredWaveClock(host, runtime, spawnProfile, species));
        }

        // One flat coroutine on purpose: stopping it (GO restart, scene exit) ends the whole wave, so a wave cut short
        // keeps its births and sends no event. Exact waits, not WaitCache.About, which rounds. Each wait starts after
        // the last event, so a late wave is never made up with a burst. The period is read again after every event,
        // unlike RandomLifeSpawner's: the amounts are re-read every wave, and an old period beside new amounts would
        // change the spawn rate. A wait already running isn't shortened, so one wave can still mix the two.
        IEnumerator RunScoredWaveClock(
            Cell host,
            CellRuntimeDataSO runtime,
            SpawnProfileSO spawnProfile,
            List<FaunaConfigurationSO> species)
        {
            if (spawnProfile.InitialFaunaSpawnWaitTime > 0f)
                yield return new WaitForSeconds(spawnProfile.InitialFaunaSpawnWaitTime);

            while (true)
            {
                if (!host) yield break;

                // One snapshot for the whole wave, taken before any hatch. A scored wave's colour and claim come from
                // the same successful read, so they can't disagree. The second read only picks the colour of an
                // UNSCORED wave: if a claim lands between the two reads, the wave may hatch in that colour but still
                // doesn't score, like any claim made after the snapshot. RandomLifeSpawner reads the claim AFTER its hatch.
                bool claimed = host.TryGetNucleusClaim(out Domains color);
                if (!claimed) color = host.ControllingDomain;

                var tally = new ScoredWaveTally();
                foreach (var faunaCfg in species)
                {
                    int count = ResolveScoredWaveCount(host, spawnProfile, faunaCfg, color);
                    if (count <= 0) continue;

                    Vector3 goal = host.GetDensestRegionAnyDomain();
                    bool banded = IsBanded(faunaCfg);
                    float window = host.FaunaWaveReleaseSeconds;
                    float start = Time.time;
                    for (int i = 0; i < count; i++)
                    {
                        while (tally.MustWait(i, count, Time.time - start, window))
                        {
                            yield return null;
                            if (!host) yield break;
                            tally.StartFrame();
                        }
                        if (!host) yield break;

                        var fauna = SpawnFaunaBanded(host, faunaCfg, color, goal,
                            banded ? null : goal + UnityEngine.Random.insideUnitSphere * ScoredWaveSpawnJitter);
                        tally.RecordAttempt(fauna);
                    }
                }

                // Once per wave, whether or not anything hatched: an empty wave still turns the ring and sends its event.
                host.RecordFaunaSpawn();
                runtime.OnFaunaWaveSpawned.Raise(new FaunaWaveData(host.ID, color, tally.Born, claimed));

                yield return new WaitForSeconds(host.ResolveFaunaSpawnPeriod(spawnProfile));
            }
        }

        /// <summary>
        /// How many of one species this wave attempts: RandomLifeSpawner's full-wave rules, read when the species'
        /// turn starts, so an earlier species' births can count as its prey. 0 when a gate is closed.
        /// </summary>
        static int ResolveScoredWaveCount(
            Cell host, SpawnProfileSO spawnProfile, FaunaConfigurationSO faunaCfg, Domains color)
        {
            int floor = Mathf.Max(1, host.ResolveFaunaWaveAmount(spawnProfile,
                host.ResolveFaunaFloor(faunaCfg, faunaCfg.PopulationSize)));
            int count = FaunaReproductionRules.WaveSpawnCount(
                host.GetLiveFaunaCount(faunaCfg), floor, host.ResolveFaunaCap(faunaCfg));

            bool isPredator = faunaCfg.FaunaPrefab.Diet == FaunaDiet.Predator;
            bool preyAvailable = FaunaReproductionRules.PreyAvailable(
                isPredator, host.GetLiveHerbivoreCount(), host.OpposingVolume(color), spawnProfile.FaunaFoodFloor);
            bool released = faunaCfg.ReleaseTier <= host.FaunaReleaseTier;

            return preyAvailable && released && !Cell.DiagnosticProductionHold ? count : 0;
        }
    }
}
