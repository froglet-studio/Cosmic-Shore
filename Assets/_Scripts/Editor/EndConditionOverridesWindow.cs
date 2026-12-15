using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using UnityEditor;
using UnityEngine;
using CosmicShore.Editor.Froglet;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Tools &gt; Cosmic Shore &gt; End Game Conditions - the ONE place to set how each mode ends:
    /// SkimRace crystal count, Joust count, and Crystal Capture crystal count. Edits the single
    /// <see cref="EndConditionOverridesSO"/> asset at Assets/Resources/EndConditionOverrides.asset
    /// (auto-created on first open); the turn monitors read it at runtime. There are no per-scene
    /// inspector fields for these anymore. See the <c>/EndGameConditions</c> skill.
    ///
    /// The Live fields are what the game uses at runtime - lower one to end a mode quickly while
    /// testing. "Set Build Values" snapshots the current Live counts as the Build baseline (shown
    /// above the button). With "Auto-restore build values before build" on, a build first restores
    /// the Live counts to that baseline (<see cref="EndConditionBuildRestore"/>), so a test config is
    /// never shipped.
    /// </summary>
    public class EndConditionOverridesWindow : EditorWindow
    {
        const string AssetPath = "Assets/Resources/" + EndConditionOverridesSO.ResourcePath + ".asset";

        /// <summary>Cleave's four intensities are four unrelated ARENAS rather than four sizes of
        /// one, so its per-rung rows are labelled with the place they size. Order is the ladder's:
        /// SliceArenaGeometry's intensity 1..4.</summary>
        static readonly string[] CleaveArenaNames = { "Panes", "Swell", "Cage", "Twistbands" };

        /// <summary>Flatline's four rungs, labelled with the structures each one scatters (SpawnableFlatline).</summary>
        static readonly string[] FlatlineArenaNames = { "Scattered Panes", "Tunnels", "Cages", "Maze" };

        /// <summary>Shatterplane's four rungs, labelled with the plates each one hangs (SpawnableShatterplane).</summary>
        static readonly string[] ShatterplaneArenaNames = { "Billboards", "Gallery", "Shelves", "Reliquary" };

        EndConditionOverridesSO _config;

        [MenuItem("FrogletTools/Game Modes/End Game Conditions", false, 160)]
        [FrogletTool(FrogletToolCategory.GameModes, Importance = 5,
            Description = "The one place win conditions are authored for the domain modes.")]
        static void Open()
        {
            var w = GetWindow<EndConditionOverridesWindow>("End Game Conditions");
            w.minSize = new Vector2(380, 360);
            w.Show();
        }

        void OnEnable() => _config = LoadOrCreate();

        static EndConditionOverridesSO LoadOrCreate()
        {
            var cfg = AssetDatabase.LoadAssetAtPath<EndConditionOverridesSO>(AssetPath);
            if (cfg != null) return cfg;

            if (!AssetDatabase.IsValidFolder("Assets/Resources"))
                AssetDatabase.CreateFolder("Assets", "Resources");

            cfg = CreateInstance<EndConditionOverridesSO>();
            AssetDatabase.CreateAsset(cfg, AssetPath);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"[EndConditionOverrides] Created config at {AssetPath}");
            return cfg;
        }

        void OnGUI()
        {
            if (_config == null)
            {
                EditorGUILayout.HelpBox("Config asset not found.", MessageType.Warning);
                if (GUILayout.Button("Create EndConditionOverrides asset"))
                    _config = LoadOrCreate();
                return;
            }

            EditorGUILayout.Space();
            EditorGUILayout.LabelField("End Game Conditions", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox(
                "The single source of truth for how each mode ends. Applies wherever the mode runs " +
                "(tournament or standalone).\n\n0 = auto/default:\n" +
                "  • SkimRace / Crystal Capture: auto-calc from track waypoints.\n" +
                "  • Joust: default " + EndConditionOverridesSO.DefaultJoustCount + ".\n" +
                "  • Maelstrom: placement points to win the shuffle (race to N), default " +
                EndConditionOverridesSO.DefaultMaelstromWinTarget + ".\n" +
                "  • Brood Rush: claimed fauna waves to win (race to N), default " +
                EndConditionOverridesSO.DefaultBroodRushWaveTarget + ".\n" +
                "  • Rampage: hostile prisms destroyed to win (race to N), PER INTENSITY - the " +
                "forest shrinks about five-fold from intensity 1 to 4. A rung left at 0 falls back " +
                "to the mode scalar (default " + EndConditionOverridesSO.DefaultRampagePrismTarget + ").\n" +
                "  • Cleave: hostile prisms destroyed to win (race to N), PER INTENSITY - its " +
                "four rungs are four unrelated arenas, and 1 and 2 are open 2,160-radius places " +
                "holding about a third of the mass of 3 and 4. A rung left at 0 falls back to " +
                "the mode scalar (default " + EndConditionOverridesSO.DefaultCleavePrismTarget +
                "). The 25%/50% fauna-release rungs are fractions of whichever applies.\n" +
                "  • Wildlife Liberation: creatures a domain must kill to win (race to N), " +
                "default " + EndConditionOverridesSO.DefaultWildlifeKillTarget + ".\n" +
                "  • Dog Fight: gunnery points a DOMAIN needs to win - a bullet hit scores 1 and " +
                "a rocket its best tier (shockwave 10, blast 20, direct 30), default " +
                EndConditionOverridesSO.DefaultDogFightPointTarget + ".\n" +
                "  • Grizzly Charge: points a DOMAIN needs on Dog Fight's price list - a Grizzly " +
                "blast landed on a rival is 20, a round 1 - default " +
                EndConditionOverridesSO.DefaultGrizzlyChargePointTarget + ".\n" +
                "  • The Bends: BENDS a DOMAIN needs to win - one opposing pilot caught in your " +
                "Dolphin crystal blast scores 1, so the default " +
                EndConditionOverridesSO.DefaultBendsPointTarget +
                " is three clean hits (a race to 3, like Joust).\n" +
                "  • Wrecking Ball: hostile prisms a DOMAIN must destroy with the ball or the " +
                "cavitation plate (race to N), default " + EndConditionOverridesSO.DefaultWreckingBallPrismTarget + ".\n" +
                "  • Undertow: points a DOMAIN needs - a bend (a rival caught in your plate) is 3, " +
                "a creature the plate kills is 1, default " + EndConditionOverridesSO.DefaultUndertowPointTarget + ".\n" +
                "  • Dustup: dustings a DOMAIN needs - one opposing Butterfly passing through your " +
                "Scale Dust is 1, default " + EndConditionOverridesSO.DefaultDustupPointTarget + ".\n" +
                "  • Hood (Serpent): snipes a DOMAIN needs - one Sniper Shot that strips a rival " +
                "pilot is 1, default " + EndConditionOverridesSO.DefaultSerpentHoodSnipeTarget + ".\n" +
                "  • Jackstraw: strikes a DOMAIN needs - one Thresher ball or chain reaching a " +
                "rival hull is 1, default " + EndConditionOverridesSO.DefaultJackstrawStrikeTarget + ".\n" +
                "  • Riposte: strikes a DOMAIN needs - one Swordfish sword hit on a rival hull is 1, default " +
                EndConditionOverridesSO.DefaultRiposteStrikeTarget + ".\n" +
                "  • Spearline: RINGS a DOMAIN's lead runner threads to finish the Swordfish's sealed circuit " +
                "(3 laps x 8), default " + EndConditionOverridesSO.DefaultSpearlineGateTarget + ".\n" +
                "  • Palisade: round length in SECONDS (timed - most Swordfish mass STANDING at the whistle " +
                "wins), default " + EndConditionOverridesSO.DefaultPalisadeRoundSeconds + ".\n" +
                "  • Bullrush: gores a DOMAIN needs - one Rhino ramming a rival faster than it and above the " +
                "gore speed is 1, default " + EndConditionOverridesSO.DefaultBullrushGoreTarget + ".\n" +
                "  • Windrow: round length in SECONDS (timed - most Rhino trail STANDING at the whistle " +
                "wins), default " + EndConditionOverridesSO.DefaultWindrowRoundSeconds + ".\n" +
                "  • Landslide: hostile prisms a DOMAIN's plough strikes must destroy in Cleave's arenas, " +
                "default " + EndConditionOverridesSO.DefaultLandslidePrismTarget + ".\n" +
                "  • Flatline: points a DOMAIN needs, PER INTENSITY - a Brittle Star round on a rival " +
                "hull is 1, a cord or thrown-saber Strike 8, the ring blast 0. A rung left at 0 falls back " +
                "to the mode scalar (default " + EndConditionOverridesSO.DefaultFlatlinePointTarget + ").\n" +
                "  • Kelpwood: bites a DOMAIN needs - one creature an Angler locked on a rival biting its " +
                "hull is 1, default " + EndConditionOverridesSO.DefaultKelpwoodBiteTarget + ".\n" +
                "  • Corona: bloom hits a DOMAIN needs - a rival pilot caught in a bloom of a bomb a Manta " +
                "planted is 1, default " + EndConditionOverridesSO.DefaultCoronaBloomTarget + ".\n" +
                "  • Shockfront: ripple hits a DOMAIN needs - a rival pilot stripped by the front of a Stoat's " +
                "annihilation ripple is 1, default " + EndConditionOverridesSO.DefaultShockfrontRippleTarget + ".\n" +
                "  • Fulmen: hostile prisms a DOMAIN must destroy, mostly with the Stoat's omni-crystal bolts " +
                "(race to N), default " + EndConditionOverridesSO.DefaultFulmenPrismTarget + ".\n" +
                "  • Railrush: spike hits a DOMAIN needs - an Urchin's chain spike reaching a rival hull " +
                "is 1, default " + EndConditionOverridesSO.DefaultRailrushHitTarget + ".\n" +
                "  • Standoff: blast hits a DOMAIN needs - a rival pilot caught in a Grizzly's blast (a " +
                "trigger bomb or the charged cannon) is 1, default " + EndConditionOverridesSO.DefaultStandoffBlastTarget + ".\n" +
                "  • Harvest: hostile prisms a DOMAIN must destroy with the Thresher's chain, ball or " +
                "blast (race to N), default " + EndConditionOverridesSO.DefaultHarvestPrismTarget + ".\n" +
                "  • Shatterplane: hostile prisms a DOMAIN must break, PER INTENSITY - every neutral plate tile a " +
                "Brittle Star breaks with a round, a cord or a ring. A rung left at 0 falls back to the mode scalar " +
                "(default " + EndConditionOverridesSO.DefaultShatterplanePrismTarget + ").\n" +
                "  • Stingherd: stings a DOMAIN needs - a danger creature of a Jacks' herd touching a rival " +
                "hull is 1, default " + EndConditionOverridesSO.DefaultStingherdStingTarget + ".\n" +
                "  • Trawl: hostile prisms a DOMAIN must destroy - a prism the Jacks' net drags into another " +
                "destroys both (race to N), default " + EndConditionOverridesSO.DefaultTrawlPrismTarget + ".\n" +
                "  • Tapestry: round length in SECONDS (timed - most mass STANDING at the whistle " +
                "wins), default " + EndConditionOverridesSO.DefaultTapestryRoundSeconds + ".\n" +
                "  • Glasshouse: round length in SECONDS (timed - most trail and garden STANDING in a " +
                "domain's colour at the whistle wins), default " + EndConditionOverridesSO.DefaultGlasshouseRoundSeconds + ".\n" +
                "  • Chum: round length in SECONDS (timed - most prisms taken off the board, the schools' meals " +
                "off the reef plus the hulls', wins), default " + EndConditionOverridesSO.DefaultChumRoundSeconds + ".\n" +
                "  • Starweave: round length in SECONDS (timed - most volume STANDING in a domain's colour at the " +
                "whistle wins), default " + EndConditionOverridesSO.DefaultStarweaveRoundSeconds + ".\n" +
                "  • Haul: round length in SECONDS (timed - most volume STANDING in a domain's colour, stolen bales " +
                "and rival mass included, wins), default " + EndConditionOverridesSO.DefaultHaulRoundSeconds + ".\n" +
                "  • Hedgerow: round length in SECONDS (timed - most volume STANDING in a domain's colour, walled hedges " +
                "and rival mass included, wins), default " + EndConditionOverridesSO.DefaultHedgerowRoundSeconds + ".\n" +
                "  • Longshot: round length in SECONDS (timed - most hostile prisms BROKEN by a domain, lance prisms " +
                "and rival mass included, wins), default " + EndConditionOverridesSO.DefaultLongshotRoundSeconds + ".\n" +
                "  • Marionette: strikes a DOMAIN needs - a ridden creature's attack on a rival hull is 1, and so is " +
                "each hull a Charge 5 burst catches, default " + EndConditionOverridesSO.DefaultMarionetteStrikeTarget + ".\n" +
                "  • Gorge: round length in SECONDS (timed - most prisms taken off the board, sucked in by ridden " +
                "creatures or broken by hulls, wins), default " + EndConditionOverridesSO.DefaultGorgeRoundSeconds + ".\n" +
                "  • Treeline: round length in SECONDS (timed - most volume built and taken on the volume books " +
                "wins), default " + EndConditionOverridesSO.DefaultTreelineRoundSeconds + ".\n" +
                "  • Undermine: round length in SECONDS (timed - most volume built and taken on the volume books " +
                "wins), default " + EndConditionOverridesSO.DefaultUndermineRoundSeconds + ".\n" +
                "  • Pod Hunt: blasts a DOMAIN needs - a crew's flown missile or bomb bursting on a rival " +
                "hull is 1, default " + EndConditionOverridesSO.DefaultPodHuntBlastTarget + ".\n" +
                "  • Ice Shelf: round length in SECONDS (timed - most mass STANDING in a domain's colour at " +
                "the whistle, as the server counts it, wins), default " + EndConditionOverridesSO.DefaultIceShelfRoundSeconds + ".\n" +
                "  • Depth Charge: hostile prisms a DOMAIN must destroy in Rampage's forest (race to N), " +
                "default " + EndConditionOverridesSO.DefaultDepthChargePrismTarget + ".\n" +
                "  • Larder: missile hits a DOMAIN needs - a missile from a Shrike's plants reaching a rival hull is 1, " +
                "default " + EndConditionOverridesSO.DefaultLarderMissileTarget + ".\n" +
                "  • Thornbush: round length in SECONDS (timed - most nests and trail STANDING in a domain's colour at " +
                "the whistle wins), default " + EndConditionOverridesSO.DefaultThornbushRoundSeconds + ".\n" +
                "  • Friction: crystals a DOMAIN must collect to win (race to N), and the SECONDS the " +
                "clock allows before the run ends with no winner. 0 on either keeps the scene monitors' " +
                "per-intensity tables (10/20/30/50 crystals, 120/150/180/210 seconds).\n" +
                "  • Lancefall: hostile prisms a DOMAIN must break with the Void Lance (race to N), default " +
                EndConditionOverridesSO.DefaultLancefallPrismTarget + ".\n" +
                "  • Flitstrike: strikes a DOMAIN needs - one Honeyguide Flit reaching a rival hull is 1 (race to N), " +
                "default " + EndConditionOverridesSO.DefaultFlitstrikeStrikeTarget + ".\n" +
                "  • Honeycomb: round length in SECONDS (timed - most trail and hive comb STANDING in a domain's " +
                "colour at the whistle wins), default " + EndConditionOverridesSO.DefaultHoneycombRoundSeconds + ".\n" +
                "  • Woodpecker: hostile prisms a DOMAIN must break with the Honeyguide's pecks (race to N), " +
                "default " + EndConditionOverridesSO.DefaultWoodpeckerPrismTarget + ".\n" +
                "  • Sentry: zaps a DOMAIN needs - a Meerkat's sentinel striking a rival hull in its guard is 1, " +
                "default " + EndConditionOverridesSO.DefaultSentryZapTarget + ".\n" +
                "  • Warren: round length in SECONDS (timed - most trail and exit portals STANDING in a domain's " +
                "colour at the whistle wins), default " + EndConditionOverridesSO.DefaultWarrenRoundSeconds + ".\n" +
                "  • Cave-in: hostile prisms a DOMAIN must break (race to N) - a swallowed prism fired into another " +
                "breaks both, default " + EndConditionOverridesSO.DefaultCaveInPrismTarget + ".\n" +
                "  • Cleaner Ram: rams a DOMAIN needs - one charged Wrasse kite reaching a rival hull is 1, " +
                "default " + EndConditionOverridesSO.DefaultCleanerRamStrikeTarget + ".\n" +
                "  • Reefbuild: round length in SECONDS (timed - most Wrasse reef STANDING at the whistle wins), " +
                "default " + EndConditionOverridesSO.DefaultReefbuildRoundSeconds + ".\n" +
                "  • Blastline: hostile prisms a DOMAIN must destroy with the Wrasse's Space blasts and kite pops " +
                "(race to N), default " + EndConditionOverridesSO.DefaultBlastlinePrismTarget + ".\n" +
                "  • Snap: ring hits a DOMAIN needs - a Goby & Pistol vortex ring reaching a rival hull is 1, " +
                "default " + EndConditionOverridesSO.DefaultSnapHitTarget + ".\n" +
                "  • Den Builder: round length in SECONDS (timed - most dens, perches and trail STANDING in a " +
                "domain's colour at the whistle wins), default " + EndConditionOverridesSO.DefaultDenBuilderRoundSeconds + ".\n" +
                "  • Riptide: hostile prisms a DOMAIN must break with the Goby & Pistol's rings and body (race to N), " +
                "default " + EndConditionOverridesSO.DefaultRiptidePrismTarget + ".\n" +
                "  • Sirocco: hostile prisms a DOMAIN must destroy with the Scale Dust (race to N), " +
                "default " + EndConditionOverridesSO.DefaultSiroccoPrismTarget + ".\n" +
                "  • Broadside: points a DOMAIN needs in the mixed-fleet brawl - a hit is priced by " +
                "its VERB (round 1, contact strike 8, area debuff 12, rocket 10/20/30), default " +
                EndConditionOverridesSO.DefaultBroadsidePointsPerPilot + " PER PILOT (the race target scales with team size: x1 / x1.6 / x2.2 / x2.8).\n" +
                "  • Tandava: the PERCENT of the swarm's form below which its body shatters (the pilots win; they also " +
                "win by breaking the halo, wiping it out or starving it; there is no clock, and they lose if the Antlion " +
                "eats its last feast), default " + EndConditionOverridesSO.DefaultTandavaBreakPercent + "%; and the HALO RINGS " +
                "(12 round the Lord of the Dance) the pilots must break before its drum stops to break the dance, default " +
                EndConditionOverridesSO.DefaultTandavaHaloRingsToBreak + ".\n" +
                "  • Scarab Scramble: goals a DOMAIN needs to win (race to N) - a forged ball " +
                "through any hoop, default " + EndConditionOverridesSO.DefaultScarabScrambleGoalTarget + ".\n" +
                "  • Astro League: goals a DOMAIN needs to end the match EARLY (mercy rule) - " +
                "the match is otherwise timed with golden-goal overtime, default " +
                EndConditionOverridesSO.DefaultAstroLeagueGoalLimit + ".\n" +
                "  • Salvo: hostile prisms destroyed to win (race to N), default " +
                EndConditionOverridesSO.DefaultSalvoPrismTarget + ".\n" +
                "  • Switchback: gates in the course - both the length a pilot must thread " +
                "and the number of rings laid, measured against a domain's LEAD RUNNER, default " +
                EndConditionOverridesSO.DefaultSwitchbackGateTarget + ".\n" +
                "  • Waystation: CLUSTERS in the race; a Drop Tower stands in every gap but the last, and " +
                "the finish line is every ring the course lays, measured against a domain's LEAD RUNNER. Default " +
                EndConditionOverridesSO.DefaultWaystationClusterTarget + ".\n" +
                "  • Breakwater: stations in the course - both the length a pilot must thread " +
                "and the number of breakwaters laid, measured against a domain's LEAD RUNNER. " +
                "Also sizes the arena, so raising it adds mass as well as distance. Default " +
                EndConditionOverridesSO.DefaultBreakwaterStationTarget + ".\n" +
                "  • Breakwater laps: how many times the circuit is flown. The start gate is " +
                "threaded once and the rest every lap, so the race is 1 + (stations - 1) x laps " +
                "CROSSINGS (shown under Effective now) and laps cost no arena mass. Default " +
                EndConditionOverridesSO.DefaultBreakwaterLaps + ".\n" +
                "  • Skein: rings in the Urchin cable course - both how many a pilot must thread " +
                "and how many the arena and the controller lay, measured against a domain's LEAD " +
                "RUNNER. The rings must close on the finish collar after a whole number of cable " +
                "laps, so this also sets the ring SPACING; Tools/Build/skein_budget.py proves the " +
                "spacing and the intensity-1 next-ring-on-screen promise at the default only. " +
                "Default " + EndConditionOverridesSO.DefaultSkeinRingTarget + ".\n" +
                "  • Headlong: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Rhino circuit; the controller lays target/laps rings (laps is the " +
                "scene's HeadlongController.laps, 5), rounded UP to a whole lap, so this is also " +
                "the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultHeadlongGateTarget + ".\n" +
                "  • Hijack: prisms a DOMAIN must STEAL to win (race to N) - ownership flips, " +
                "not destruction, so the same prism can pay both sides all match. Default " +
                EndConditionOverridesSO.DefaultHijackStealTarget + ".\n" +
                "  • Tollway: TOLLS a DOMAIN needs to win (race to N) - a toll is any ball " +
                "threading a ring one of your pilots planted, whoever's ball it was, default " +
                EndConditionOverridesSO.DefaultTollwayTollTarget + ".\n" +
                "  • Redline: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Manta circuit; the controller lays target/laps rings, so this is " +
                "also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultRedlineGateTarget + ".\n" +
                "  • Grizzly Time: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Grizzly bomb-jump circuit; the controller lays target/laps rings, so " +
                "this is also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultGrizzlyTimeGateTarget + ".\n" +
                "  • Slingshot: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Stoat wormhole-sling circuit; the controller lays target/laps rings, so " +
                "this is also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultSlingshotGateTarget + ".\n" +
                "  • Warpline: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Stoat warp circuit; the controller lays target/laps rings, so " +
                "this is also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultWarplineGateTarget + ".\n" +
                "  • Thresher Time: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Thresher sling circuit; the controller lays target/laps rings, so " +
                "this is also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultThresherTimeGateTarget + ".\n" +
                "  • Wrasse Run: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Wrasse and Grouper circuit; a ring counts only when the Wrasse's kite " +
                "threads it, and the controller lays target/laps rings, so this is also the size of " +
                "the circuit. Default " +
                EndConditionOverridesSO.DefaultWrasseRunGateTarget + ".\n" +
                "  • Burrow Run: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Meerkat wormhole circuit; the controller lays target/laps rings, so " +
                "this is also the size of the circuit. Default " +
                EndConditionOverridesSO.DefaultBurrowRunGateTarget + ".\n" +
                "  • Scarab Rally: gate THREADINGS (rings, an open chain) a DOMAIN's lead runner needs to " +
                "finish the Scarab's ring race; the controller lays this many rings. Default " +
                EndConditionOverridesSO.DefaultScarabRallyGateTarget + ".\n" +
                "  • Serpent Time: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Serpent's pellet circuit; the controller lays target/laps rings. Default " +
                EndConditionOverridesSO.DefaultSerpentTimeGateTarget + ".\n" +
                "  • Brittle Star Time: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Brittle Star's Speed Mode circuit; the controller lays target/laps rings. Default " +
                EndConditionOverridesSO.DefaultBrittleStarTimeGateTarget + ".\n" +
                "  • Lantern Run: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the Angler's paint-and-dash circuit; the controller lays target/laps rings. Default " +
                EndConditionOverridesSO.DefaultLanternRunGateTarget + ".\n" +
                "  • Thornline: RINGS a DOMAIN's lead runner needs to thread to finish the Shrike's sling race - " +
                "an open chain of thorns, one ring a leg, flown once. The course is proven at this count. Default " +
                EndConditionOverridesSO.DefaultThornlineGateTarget + ".\n" +
                "  • Decoy Run: RINGS a DOMAIN's lead runner needs to thread to finish the Jacks' Time race - " +
                "a cycle is the take-off jump plus a fast travel to each decoy, so the rings come in groups (1 / 2 / 2 / 3). Default " +
                EndConditionOverridesSO.DefaultDecoyRunGateTarget + ".\n" +
                "  • Breach: RINGS a DOMAIN's lead runner needs to thread to finish the Orca's Time race - " +
                "the helm burns its tank down the straights and coasts the hard turns and the danger walls that stand before some rings. Default " +
                EndConditionOverridesSO.DefaultBreachGateTarget + ".\n" +
                "  • Slip Line: RINGS a DOMAIN's lead runner needs to thread to finish the Honeyguide's Time race - " +
                "the rings run along prism rails in the slip colours, and a slip down a rail the battery holds a charge for crosses a leg at the zip's speed. Default " +
                EndConditionOverridesSO.DefaultSlipLineGateTarget + ".\n" +
                "  • Perch Run: RINGS a DOMAIN's lead runner needs to thread to finish the Goby's Time race - " +
                "dart through rings, judging each dart's length round hairpins and its line round coral. Default " +
                EndConditionOverridesSO.DefaultPerchRunGateTarget + ".\n" +
                "  • Regatta: gate THREADINGS (laps x rings) a DOMAIN's lead runner needs to " +
                "finish the mixed-fleet rail circuit. The arena lays eight rings a lap with the " +
                "rails threaded through them, so this must be a multiple of eight. Default " +
                EndConditionOverridesSO.DefaultRegattaGateTarget + ".",
                MessageType.Info);

            // ---- Live input fields (used at runtime) ----
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Live values (used at runtime)", EditorStyles.boldLabel);
            EditorGUI.BeginChangeCheck();
            int hex = Mathf.Max(0, EditorGUILayout.IntField("SkimRace - Crystal Count", _config.hexRaceCrystalCount));
            int cc  = Mathf.Max(0, EditorGUILayout.IntField("Crystal Capture - Crystal Count", _config.crystalCaptureCrystalCount));
            int jo  = Mathf.Max(0, EditorGUILayout.IntField("Joust - Joust Count", _config.joustCount));
            int mw  = Mathf.Max(0, EditorGUILayout.IntField("Maelstrom - Win Target (points)", _config.maelstromWinTarget));
            int nr  = Mathf.Max(0, EditorGUILayout.IntField("Brood Rush - Wave Target", _config.nucleusRushWaveTarget));
            int ra  = Mathf.Max(0, EditorGUILayout.IntField("Rampage - Prism Target", _config.rampagePrismTarget));
            // Per-intensity, like Cleave's below: the forest shrinks about five-fold up the ladder.
            // A 0 here falls back to the scalar above.
            var raByIntensity = new List<int>(4);
            EditorGUI.indentLevel++;
            for (int i = 0; i < 4; i++)
            {
                int authored = _config.rampagePrismTargetByIntensity != null
                               && i < _config.rampagePrismTargetByIntensity.Count
                    ? _config.rampagePrismTargetByIntensity[i] : 0;
                raByIntensity.Add(Mathf.Max(0, EditorGUILayout.IntField($"Intensity {i + 1}", authored)));
            }
            EditorGUI.indentLevel--;
            int rc  = Mathf.Max(0, EditorGUILayout.IntField("Cleave - Prism Target", _config.cleavePrismTarget));
            // Per-intensity, because this mode's four rungs are four different PLACES: 1 and 2 are
            // open 2,160-radius arenas holding roughly a third of the mass of 3 and 4. A 0 here
            // means "this rung has nothing to say" and falls back to the scalar above.
            var rcByIntensity = new List<int>(4);
            EditorGUI.indentLevel++;
            for (int i = 0; i < 4; i++)
            {
                int authored = _config.cleavePrismTargetByIntensity != null
                               && i < _config.cleavePrismTargetByIntensity.Count
                    ? _config.cleavePrismTargetByIntensity[i] : 0;
                rcByIntensity.Add(Mathf.Max(0, EditorGUILayout.IntField(
                    $"Intensity {i + 1} ({CleaveArenaNames[i]})", authored)));
            }
            EditorGUI.indentLevel--;
            int wl  = Mathf.Max(0, EditorGUILayout.IntField("Wildlife Liberation - Kill Target", _config.wildlifeKillTarget));
            int df  = Mathf.Max(0, EditorGUILayout.IntField("Dog Fight - Point Target", _config.dogFightPointTarget));
            int gc  = Mathf.Max(0, EditorGUILayout.IntField("Grizzly Charge - Point Target", _config.grizzlyChargePointTarget));
            int bd  = Mathf.Max(0, EditorGUILayout.IntField("The Bends - Bend Target", _config.bendsPointTarget));
            int ss  = Mathf.Max(0, EditorGUILayout.IntField("Scarab Scramble - Goal Target", _config.scarabScrambleGoalTarget));
            int al  = Mathf.Max(0, EditorGUILayout.IntField("Astro League - Goal Limit (mercy)", _config.astroLeagueGoalLimit));
            int sv  = Mathf.Max(0, EditorGUILayout.IntField("Salvo - Prism Target", _config.salvoPrismTarget));
            int sw  = Mathf.Max(0, EditorGUILayout.IntField("Switchback - Gate Target", _config.switchbackGateTarget));
            int ws  = Mathf.Max(0, EditorGUILayout.IntField("Waystation - Clusters", _config.waystationClusterTarget));
            int bw  = Mathf.Max(0, EditorGUILayout.IntField("Breakwater - Station Target", _config.breakwaterStationTarget));
            int bl  = Mathf.Max(0, EditorGUILayout.IntField("Breakwater - Laps", _config.breakwaterLaps));
            int sk  = Mathf.Max(0, EditorGUILayout.IntField("Skein - Ring Target", _config.skeinRingTarget));
            int hl  = Mathf.Max(0, EditorGUILayout.IntField("Headlong - Gate Target (laps x rings)", _config.headlongGateTarget));
            int hj  = Mathf.Max(0, EditorGUILayout.IntField("Hijack - Steal Target", _config.hijackStealTarget));
            int tw  = Mathf.Max(0, EditorGUILayout.IntField("Tollway - Toll Target", _config.tollwayTollTarget));
            int rl  = Mathf.Max(0, EditorGUILayout.IntField("Redline - Gate Target (laps x rings)", _config.redlineGateTarget));
            int gzt = Mathf.Max(0, EditorGUILayout.IntField("Grizzly Time - Gate Target (laps x rings)", _config.grizzlyTimeGateTarget));
            int sls = Mathf.Max(0, EditorGUILayout.IntField("Slingshot - Gate Target (laps x rings)", _config.slingshotGateTarget));
            int wpl = Mathf.Max(0, EditorGUILayout.IntField("Warpline - Gate Target (laps x rings)", _config.warplineGateTarget));
            int tht = Mathf.Max(0, EditorGUILayout.IntField("Thresher Time - Gate Target (laps x rings)", _config.thresherTimeGateTarget));
            int wrr = Mathf.Max(0, EditorGUILayout.IntField("Wrasse Run - Gate Target (laps x rings)", _config.wrasseRunGateTarget));
            int brr = Mathf.Max(0, EditorGUILayout.IntField("Burrow Run - Gate Target (laps x rings)", _config.burrowRunGateTarget));
            int srl = Mathf.Max(0, EditorGUILayout.IntField("Scarab Rally - Gate Target (rings, an open chain)", _config.scarabRallyGateTarget));
            int spt = Mathf.Max(0, EditorGUILayout.IntField("Serpent Time - Gate Target (laps x rings)", _config.serpentTimeGateTarget));
            int bst = Mathf.Max(0, EditorGUILayout.IntField("Brittle Star Time - Gate Target (laps x rings)", _config.brittleStarTimeGateTarget));
            int spp = Mathf.Max(0, EditorGUILayout.IntField("Lantern Run - Gate Target (laps x rings)", _config.lanternRunGateTarget));
            int thl = Mathf.Max(0, EditorGUILayout.IntField("Thornline - Gate Target (rings, an open chain)", _config.thornlineGateTarget));
            int spl = Mathf.Max(0, EditorGUILayout.IntField("Spearline - Gate Target (laps x 8 rings)", _config.spearlineGateTarget));
            int g80 = Mathf.Max(0, EditorGUILayout.IntField("Decoy Run - Gate Target (rings)", _config.decoyRunGateTarget));
            int g83 = Mathf.Max(0, EditorGUILayout.IntField("Breach - Gate Target (rings)", _config.breachGateTarget));
            int g82 = Mathf.Max(0, EditorGUILayout.IntField("Slip Line - Gate Target (rings)", _config.slipLineGateTarget));
            int g81 = Mathf.Max(0, EditorGUILayout.IntField("Perch Run - Gate Target (rings)", _config.perchRunGateTarget));
            int rg  = Mathf.Max(0, EditorGUILayout.IntField("Regatta - Gate Target (laps x 8 rings)", _config.regattaGateTarget));
            int wb  = Mathf.Max(0, EditorGUILayout.IntField("Wrecking Ball - Prism Target", _config.wreckingBallPrismTarget));
            int ut  = Mathf.Max(0, EditorGUILayout.IntField("Undertow - Point Target", _config.undertowPointTarget));
            int du  = Mathf.Max(0, EditorGUILayout.IntField("Dustup - Point Target", _config.dustupPointTarget));
            int sg  = Mathf.Max(0, EditorGUILayout.IntField("Hood (Serpent) - Snipe Target", _config.serpentHoodSnipeTarget));
            int js  = Mathf.Max(0, EditorGUILayout.IntField("Jackstraw - Strike Target", _config.jackstrawStrikeTarget));
            // Per-intensity: from intensity 2 every hull starts with the Magnet, and strikes come far faster. 0 falls
            // back to the scalar.
            var jsByIntensity = new List<int>(4);
            EditorGUI.indentLevel++;
            for (int i = 0; i < 4; i++)
            {
                int authored = _config.jackstrawStrikeTargetByIntensity != null
                               && i < _config.jackstrawStrikeTargetByIntensity.Count
                    ? _config.jackstrawStrikeTargetByIntensity[i] : 0;
                jsByIntensity.Add(Mathf.Max(0, EditorGUILayout.IntField($"Intensity {i + 1}", authored)));
            }
            EditorGUI.indentLevel--;
            int rps = Mathf.Max(0, EditorGUILayout.IntField("Riposte - Strike Target", _config.riposteStrikeTarget));
            int brg = Mathf.Max(0, EditorGUILayout.IntField("Bullrush - Gore Target", _config.bullrushGoreTarget));
            int wrs = Mathf.Max(0, EditorGUILayout.IntField("Windrow - Round Seconds", _config.windrowRoundSeconds));
            int lsp = Mathf.Max(0, EditorGUILayout.IntField("Landslide - Prism Target", _config.landslidePrismTarget));
            int fl  = Mathf.Max(0, EditorGUILayout.IntField("Flatline - Point Target", _config.flatlinePointTarget));
            // Per-intensity, like Cleave's: the denser panes put more fights inside cord reach. 0 falls back to the scalar.
            var flByIntensity = new List<int>(4);
            EditorGUI.indentLevel++;
            for (int i = 0; i < 4; i++)
            {
                int authored = _config.flatlinePointTargetByIntensity != null
                               && i < _config.flatlinePointTargetByIntensity.Count
                    ? _config.flatlinePointTargetByIntensity[i] : 0;
                flByIntensity.Add(Mathf.Max(0, EditorGUILayout.IntField(
                    $"Intensity {i + 1} ({FlatlineArenaNames[i]})", authored)));
            }
            EditorGUI.indentLevel--;
            int kw  = Mathf.Max(0, EditorGUILayout.IntField("Kelpwood - Bite Target", _config.kelpwoodBiteTarget));
            int cr  = Mathf.Max(0, EditorGUILayout.IntField("Corona - Bloom Target", _config.coronaBloomTarget));
            int sf  = Mathf.Max(0, EditorGUILayout.IntField("Shockfront - Ripple Target", _config.shockfrontRippleTarget));
            int fu  = Mathf.Max(0, EditorGUILayout.IntField("Fulmen - Prism Target", _config.fulmenPrismTarget));
            int rr  = Mathf.Max(0, EditorGUILayout.IntField("Railrush - Hit Target", _config.railrushHitTarget));
            int gso = Mathf.Max(0, EditorGUILayout.IntField("Standoff - Blast Target", _config.standoffBlastTarget));
            int hv  = Mathf.Max(0, EditorGUILayout.IntField("Harvest - Prism Target", _config.harvestPrismTarget));
            int sp  = Mathf.Max(0, EditorGUILayout.IntField("Shatterplane - Prism Target", _config.shatterplanePrismTarget));
            // Per-intensity, like Flatline's: each rung hangs a different amount of plate. 0 falls back to the scalar.
            var spByIntensity = new List<int>(4);
            EditorGUI.indentLevel++;
            for (int i = 0; i < 4; i++)
            {
                int authored = _config.shatterplanePrismTargetByIntensity != null
                               && i < _config.shatterplanePrismTargetByIntensity.Count
                    ? _config.shatterplanePrismTargetByIntensity[i] : 0;
                spByIntensity.Add(Mathf.Max(0, EditorGUILayout.IntField(
                    $"Intensity {i + 1} ({ShatterplaneArenaNames[i]})", authored)));
            }
            EditorGUI.indentLevel--;
            int stg = Mathf.Max(0, EditorGUILayout.IntField("Stingherd - Sting Target", _config.stingherdStingTarget));
            int trw = Mathf.Max(0, EditorGUILayout.IntField("Trawl - Prism Target", _config.trawlPrismTarget));
            int tp  = Mathf.Max(0, EditorGUILayout.IntField("Tapestry - Round Seconds", _config.tapestryRoundSeconds));
            int pls = Mathf.Max(0, EditorGUILayout.IntField("Palisade - Round Seconds", _config.palisadeRoundSeconds));
            int gh  = Mathf.Max(0, EditorGUILayout.IntField("Glasshouse - Round Seconds", _config.glasshouseRoundSeconds));
            int ch  = Mathf.Max(0, EditorGUILayout.IntField("Chum - Round Seconds", _config.chumRoundSeconds));
            int stw = Mathf.Max(0, EditorGUILayout.IntField("Starweave - Round Seconds", _config.starweaveRoundSeconds));
            int hau = Mathf.Max(0, EditorGUILayout.IntField("Haul - Round Seconds", _config.haulRoundSeconds));
            int hdg = Mathf.Max(0, EditorGUILayout.IntField("Hedgerow - Round Seconds", _config.hedgerowRoundSeconds));
            int lsh = Mathf.Max(0, EditorGUILayout.IntField("Longshot - Round Seconds", _config.longshotRoundSeconds));
            int mar = Mathf.Max(0, EditorGUILayout.IntField("Marionette - Strike Target", _config.marionetteStrikeTarget));
            int grg = Mathf.Max(0, EditorGUILayout.IntField("Gorge - Round Seconds", _config.gorgeRoundSeconds));
            int trl = Mathf.Max(0, EditorGUILayout.IntField("Treeline - Round Seconds", _config.treelineRoundSeconds));
            int udm = Mathf.Max(0, EditorGUILayout.IntField("Undermine - Round Seconds", _config.undermineRoundSeconds));
            int ph  = Mathf.Max(0, EditorGUILayout.IntField("Pod Hunt - Blast Target", _config.podHuntBlastTarget));
            int ish = Mathf.Max(0, EditorGUILayout.IntField("Ice Shelf - Round Seconds", _config.iceShelfRoundSeconds));
            int dc  = Mathf.Max(0, EditorGUILayout.IntField("Depth Charge - Prism Target", _config.depthChargePrismTarget));
            int ld  = Mathf.Max(0, EditorGUILayout.IntField("Larder - Missile Target", _config.larderMissileTarget));
            int tb  = Mathf.Max(0, EditorGUILayout.IntField("Thornbush - Round Seconds", _config.thornbushRoundSeconds));
            int frc = Mathf.Max(0, EditorGUILayout.IntField("Friction - Crystal Count", _config.frictionCrystalCount));
            int frs = Mathf.Max(0, EditorGUILayout.IntField("Friction - Run Seconds", _config.frictionSeconds));
            int lf  = Mathf.Max(0, EditorGUILayout.IntField("Lancefall - Prism Target", _config.lancefallPrismTarget));
            int fls = Mathf.Max(0, EditorGUILayout.IntField("Flitstrike - Strike Target", _config.flitstrikeStrikeTarget));
            int hcb = Mathf.Max(0, EditorGUILayout.IntField("Honeycomb - Round Seconds", _config.honeycombRoundSeconds));
            int wpk = Mathf.Max(0, EditorGUILayout.IntField("Woodpecker - Prism Target", _config.woodpeckerPrismTarget));
            int st  = Mathf.Max(0, EditorGUILayout.IntField("Sentry - Zap Target", _config.sentryZapTarget));
            int wr  = Mathf.Max(0, EditorGUILayout.IntField("Warren - Round Seconds", _config.warrenRoundSeconds));
            int ci  = Mathf.Max(0, EditorGUILayout.IntField("Cave-in - Prism Target", _config.caveInPrismTarget));
            int crm = Mathf.Max(0, EditorGUILayout.IntField("Cleaner Ram - Ram Target", _config.cleanerRamStrikeTarget));
            int rfb = Mathf.Max(0, EditorGUILayout.IntField("Reefbuild - Round Seconds", _config.reefbuildRoundSeconds));
            int blp = Mathf.Max(0, EditorGUILayout.IntField("Blastline - Prism Target", _config.blastlinePrismTarget));
            int snp = Mathf.Max(0, EditorGUILayout.IntField("Snap - Ring Hit Target", _config.snapHitTarget));
            int dnb = Mathf.Max(0, EditorGUILayout.IntField("Den Builder - Round Seconds", _config.denBuilderRoundSeconds));
            int rpt = Mathf.Max(0, EditorGUILayout.IntField("Riptide - Prism Target", _config.riptidePrismTarget));
            int sc  = Mathf.Max(0, EditorGUILayout.IntField("Sirocco - Prism Target", _config.siroccoPrismTarget));
            int bs  = Mathf.Max(0, EditorGUILayout.IntField("Broadside - Points PER PILOT", _config.broadsidePointsPerPilot));
            int tv  = Mathf.Clamp(EditorGUILayout.IntField("Tandava - Break PERCENT", _config.tandavaBreakPercent), 0, 100);
            int tf  = Mathf.Clamp(EditorGUILayout.IntField("Tandava - Halo Rings to Break the Dance", _config.tandavaHaloRingsToBreak), 0, 12);
            if (EditorGUI.EndChangeCheck())
                Persist("Edit End Game Conditions", () =>
                {
                    _config.hexRaceCrystalCount = hex;
                    _config.crystalCaptureCrystalCount = cc;
                    _config.joustCount = jo;
                    _config.maelstromWinTarget = mw;
                    _config.nucleusRushWaveTarget = nr;
                    _config.rampagePrismTarget = ra;
                    _config.rampagePrismTargetByIntensity = raByIntensity;
                    _config.cleavePrismTarget = rc;
                    _config.cleavePrismTargetByIntensity = rcByIntensity;
                    _config.wildlifeKillTarget = wl;
                    _config.dogFightPointTarget = df;
                    _config.grizzlyChargePointTarget = gc;
                    _config.bendsPointTarget = bd;
                    _config.scarabScrambleGoalTarget = ss;
                    _config.astroLeagueGoalLimit = al;
                    _config.salvoPrismTarget = sv;
                    _config.switchbackGateTarget = sw;
                    _config.waystationClusterTarget = ws;
                    _config.breakwaterStationTarget = bw;
                    _config.breakwaterLaps = bl;
                    _config.skeinRingTarget = sk;
                    _config.headlongGateTarget = hl;
                    _config.hijackStealTarget = hj;
                    _config.tollwayTollTarget = tw;
                    _config.redlineGateTarget = rl;
                    _config.grizzlyTimeGateTarget = gzt;
                    _config.slingshotGateTarget = sls;
                    _config.warplineGateTarget = wpl;
                    _config.thresherTimeGateTarget = tht;
                    _config.wrasseRunGateTarget = wrr;
                    _config.burrowRunGateTarget = brr;
                    _config.scarabRallyGateTarget = srl;
                    _config.serpentTimeGateTarget = spt;
                    _config.brittleStarTimeGateTarget = bst;
                    _config.lanternRunGateTarget = spp;
                    _config.thornlineGateTarget = thl;
                    _config.spearlineGateTarget = spl;
                    _config.decoyRunGateTarget = g80;
                    _config.breachGateTarget = g83;
                    _config.slipLineGateTarget = g82;
                    _config.perchRunGateTarget = g81;
                    _config.regattaGateTarget = rg;
                    _config.wreckingBallPrismTarget = wb;
                    _config.undertowPointTarget = ut;
                    _config.dustupPointTarget = du;
                    _config.serpentHoodSnipeTarget = sg;
                    _config.jackstrawStrikeTarget = js;
                    _config.jackstrawStrikeTargetByIntensity = jsByIntensity;
                    _config.riposteStrikeTarget = rps;
                    _config.bullrushGoreTarget = brg;
                    _config.windrowRoundSeconds = wrs;
                    _config.landslidePrismTarget = lsp;
                    _config.flatlinePointTarget = fl;
                    _config.flatlinePointTargetByIntensity = flByIntensity;
                    _config.kelpwoodBiteTarget = kw;
                    _config.coronaBloomTarget = cr;
                    _config.shockfrontRippleTarget = sf;
                    _config.fulmenPrismTarget = fu;
                    _config.railrushHitTarget = rr;
                    _config.standoffBlastTarget = gso;
                    _config.harvestPrismTarget = hv;
                    _config.shatterplanePrismTarget = sp;
                    _config.shatterplanePrismTargetByIntensity = spByIntensity;
                    _config.stingherdStingTarget = stg;
                    _config.trawlPrismTarget = trw;
                    _config.tapestryRoundSeconds = tp;
                    _config.palisadeRoundSeconds = pls;
                    _config.glasshouseRoundSeconds = gh;
                    _config.chumRoundSeconds = ch;
                    _config.starweaveRoundSeconds = stw;
                    _config.haulRoundSeconds = hau;
                    _config.hedgerowRoundSeconds = hdg;
                    _config.longshotRoundSeconds = lsh;
                    _config.marionetteStrikeTarget = mar;
                    _config.gorgeRoundSeconds = grg;
                    _config.treelineRoundSeconds = trl;
                    _config.undermineRoundSeconds = udm;
                    _config.podHuntBlastTarget = ph;
                    _config.iceShelfRoundSeconds = ish;
                    _config.depthChargePrismTarget = dc;
                    _config.larderMissileTarget = ld;
                    _config.thornbushRoundSeconds = tb;
                    _config.frictionCrystalCount = frc;
                    _config.frictionSeconds = frs;
                    _config.lancefallPrismTarget = lf;
                    _config.flitstrikeStrikeTarget = fls;
                    _config.honeycombRoundSeconds = hcb;
                    _config.woodpeckerPrismTarget = wpk;
                    _config.sentryZapTarget = st;
                    _config.warrenRoundSeconds = wr;
                    _config.caveInPrismTarget = ci;
                    _config.cleanerRamStrikeTarget = crm;
                    _config.reefbuildRoundSeconds = rfb;
                    _config.blastlinePrismTarget = blp;
                    _config.snapHitTarget = snp;
                    _config.denBuilderRoundSeconds = dnb;
                    _config.riptidePrismTarget = rpt;
                    _config.siroccoPrismTarget = sc;
                    _config.broadsidePointsPerPilot = bs;
                    _config.tandavaBreakPercent = tv;
                    _config.tandavaHaloRingsToBreak = tf;
                });

            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Effective now", EditorStyles.miniBoldLabel);
            EditorGUI.indentLevel++;
            EditorGUILayout.LabelField("SkimRace", hex > 0 ? hex.ToString() : "auto (track waypoints)");
            EditorGUILayout.LabelField("Crystal Capture", cc > 0 ? cc.ToString() : "auto (track waypoints)");
            EditorGUILayout.LabelField("Joust", jo > 0 ? jo.ToString() : EndConditionOverridesSO.DefaultJoustCount + " (default)");
            EditorGUILayout.LabelField("Maelstrom", mw > 0 ? mw.ToString() : EndConditionOverridesSO.DefaultMaelstromWinTarget + " (default)");
            EditorGUILayout.LabelField("Brood Rush", nr > 0 ? nr.ToString() : EndConditionOverridesSO.DefaultBroodRushWaveTarget + " (default)");
            string rampageEffective = ra > 0 ? ra.ToString()
                : EndConditionOverridesSO.DefaultRampagePrismTarget + " (default)";
            EditorGUILayout.LabelField("Rampage", string.Join(" / ", raByIntensity.ConvertAll(
                v => v > 0 ? v.ToString() : rampageEffective)));
            string cleaveEffective = rc > 0 ? rc.ToString()
                : EndConditionOverridesSO.DefaultCleavePrismTarget + " (default)";
            EditorGUILayout.LabelField("Cleave", string.Join(" / ", rcByIntensity.ConvertAll(
                v => v > 0 ? v.ToString() : cleaveEffective)));
            EditorGUILayout.LabelField("Wildlife Liberation", wl > 0 ? wl.ToString() : EndConditionOverridesSO.DefaultWildlifeKillTarget + " (default)");
            EditorGUILayout.LabelField("Dog Fight", df > 0 ? df.ToString() : EndConditionOverridesSO.DefaultDogFightPointTarget + " (default)");
            EditorGUILayout.LabelField("Grizzly Charge", gc > 0 ? gc.ToString() : EndConditionOverridesSO.DefaultGrizzlyChargePointTarget + " (default)");
            EditorGUILayout.LabelField("The Bends", bd > 0 ? bd.ToString() : EndConditionOverridesSO.DefaultBendsPointTarget + " (default)");
            EditorGUILayout.LabelField("Scarab Scramble", ss > 0 ? ss.ToString() : EndConditionOverridesSO.DefaultScarabScrambleGoalTarget + " (default)");
            EditorGUILayout.LabelField("Astro League", al > 0 ? al.ToString() : EndConditionOverridesSO.DefaultAstroLeagueGoalLimit + " (default)");
            EditorGUILayout.LabelField("Salvo", sv > 0 ? sv.ToString() : EndConditionOverridesSO.DefaultSalvoPrismTarget + " (default)");
            EditorGUILayout.LabelField("Switchback", sw > 0 ? sw.ToString() : EndConditionOverridesSO.DefaultSwitchbackGateTarget + " (default)");
            EditorGUILayout.LabelField("Waystation (clusters)", ws > 0 ? ws.ToString() : EndConditionOverridesSO.DefaultWaystationClusterTarget + " (default)");
            EditorGUILayout.LabelField("Breakwater", bw > 0 ? bw.ToString() : EndConditionOverridesSO.DefaultBreakwaterStationTarget + " (default)");
            EditorGUILayout.LabelField("Breakwater laps", bl > 0 ? bl.ToString() : EndConditionOverridesSO.DefaultBreakwaterLaps + " (default)");
            EditorGUILayout.LabelField("Breakwater crossings", _config.GetBreakwaterCrossingTarget() + " (1 + (stations - 1) x laps)");
            EditorGUILayout.LabelField("Skein", sk > 0 ? sk.ToString() : EndConditionOverridesSO.DefaultSkeinRingTarget + " (default)");
            EditorGUILayout.LabelField("Headlong", hl > 0 ? hl.ToString() : EndConditionOverridesSO.DefaultHeadlongGateTarget + " (default)");
            EditorGUILayout.LabelField("Hijack", hj > 0 ? hj.ToString() : EndConditionOverridesSO.DefaultHijackStealTarget + " (default)");
            EditorGUILayout.LabelField("Tollway", tw > 0 ? tw.ToString() : EndConditionOverridesSO.DefaultTollwayTollTarget + " (default)");
            EditorGUILayout.LabelField("Redline", rl > 0 ? rl.ToString() : EndConditionOverridesSO.DefaultRedlineGateTarget + " (default)");
            EditorGUILayout.LabelField("Grizzly Time", gzt > 0 ? gzt.ToString() : EndConditionOverridesSO.DefaultGrizzlyTimeGateTarget + " (default)");
            EditorGUILayout.LabelField("Slingshot", sls > 0 ? sls.ToString() : EndConditionOverridesSO.DefaultSlingshotGateTarget + " (default)");
            EditorGUILayout.LabelField("Warpline", wpl > 0 ? wpl.ToString() : EndConditionOverridesSO.DefaultWarplineGateTarget + " (default)");
            EditorGUILayout.LabelField("Thresher Time", tht > 0 ? tht.ToString() : EndConditionOverridesSO.DefaultThresherTimeGateTarget + " (default)");
            EditorGUILayout.LabelField("Wrasse Run", wrr > 0 ? wrr.ToString() : EndConditionOverridesSO.DefaultWrasseRunGateTarget + " (default)");
            EditorGUILayout.LabelField("Burrow Run", brr > 0 ? brr.ToString() : EndConditionOverridesSO.DefaultBurrowRunGateTarget + " (default)");
            EditorGUILayout.LabelField("Scarab Rally", srl > 0 ? srl.ToString() : EndConditionOverridesSO.DefaultScarabRallyGateTarget + " (default)");
            EditorGUILayout.LabelField("Serpent Time", spt > 0 ? spt.ToString() : EndConditionOverridesSO.DefaultSerpentTimeGateTarget + " (default)");
            EditorGUILayout.LabelField("Brittle Star Time", bst > 0 ? bst.ToString() : EndConditionOverridesSO.DefaultBrittleStarTimeGateTarget + " (default)");
            EditorGUILayout.LabelField("Lantern Run", spp > 0 ? spp.ToString() : EndConditionOverridesSO.DefaultLanternRunGateTarget + " (default)");
            EditorGUILayout.LabelField("Thornline", thl > 0 ? thl.ToString() : EndConditionOverridesSO.DefaultThornlineGateTarget + " (default)");
            EditorGUILayout.LabelField("Spearline", spl > 0 ? spl.ToString() : EndConditionOverridesSO.DefaultSpearlineGateTarget + " (default)");
            EditorGUILayout.LabelField("Decoy Run", g80 > 0 ? g80.ToString() : EndConditionOverridesSO.DefaultDecoyRunGateTarget + " (default)");
            EditorGUILayout.LabelField("Breach", g83 > 0 ? g83.ToString() : EndConditionOverridesSO.DefaultBreachGateTarget + " (default)");
            EditorGUILayout.LabelField("Slip Line", g82 > 0 ? g82.ToString() : EndConditionOverridesSO.DefaultSlipLineGateTarget + " (default)");
            EditorGUILayout.LabelField("Perch Run", g81 > 0 ? g81.ToString() : EndConditionOverridesSO.DefaultPerchRunGateTarget + " (default)");
            EditorGUILayout.LabelField("Regatta", rg > 0 ? rg.ToString() : EndConditionOverridesSO.DefaultRegattaGateTarget + " (default)");
            EditorGUILayout.LabelField("Wrecking Ball", wb > 0 ? wb.ToString() : EndConditionOverridesSO.DefaultWreckingBallPrismTarget + " (default)");
            EditorGUILayout.LabelField("Undertow", ut > 0 ? ut.ToString() : EndConditionOverridesSO.DefaultUndertowPointTarget + " (default)");
            EditorGUILayout.LabelField("Dustup", du > 0 ? du.ToString() : EndConditionOverridesSO.DefaultDustupPointTarget + " (default)");
            EditorGUILayout.LabelField("Hood (Serpent)", sg > 0 ? sg.ToString() : EndConditionOverridesSO.DefaultSerpentHoodSnipeTarget + " (default)");
            EditorGUILayout.LabelField("Jackstraw", js > 0 ? js.ToString() : EndConditionOverridesSO.DefaultJackstrawStrikeTarget + " (default)");
            EditorGUILayout.LabelField("Riposte", rps > 0 ? rps.ToString() : EndConditionOverridesSO.DefaultRiposteStrikeTarget + " (default)");
            EditorGUILayout.LabelField("Bullrush", brg > 0 ? brg.ToString() : EndConditionOverridesSO.DefaultBullrushGoreTarget + " (default)");
            EditorGUILayout.LabelField("Windrow (seconds)", wrs > 0 ? wrs.ToString() : EndConditionOverridesSO.DefaultWindrowRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Landslide", lsp > 0 ? lsp.ToString() : EndConditionOverridesSO.DefaultLandslidePrismTarget + " (default)");
            string flatlineEffective = fl > 0 ? fl.ToString()
                : EndConditionOverridesSO.DefaultFlatlinePointTarget + " (default)";
            EditorGUILayout.LabelField("Flatline", string.Join(" / ", flByIntensity.ConvertAll(
                v => v > 0 ? v.ToString() : flatlineEffective)));
            EditorGUILayout.LabelField("Kelpwood", kw > 0 ? kw.ToString() : EndConditionOverridesSO.DefaultKelpwoodBiteTarget + " (default)");
            EditorGUILayout.LabelField("Corona", cr > 0 ? cr.ToString() : EndConditionOverridesSO.DefaultCoronaBloomTarget + " (default)");
            EditorGUILayout.LabelField("Shockfront", sf > 0 ? sf.ToString() : EndConditionOverridesSO.DefaultShockfrontRippleTarget + " (default)");
            EditorGUILayout.LabelField("Fulmen", fu > 0 ? fu.ToString() : EndConditionOverridesSO.DefaultFulmenPrismTarget + " (default)");
            EditorGUILayout.LabelField("Railrush", rr > 0 ? rr.ToString() : EndConditionOverridesSO.DefaultRailrushHitTarget + " (default)");
            EditorGUILayout.LabelField("Standoff", gso > 0 ? gso.ToString() : EndConditionOverridesSO.DefaultStandoffBlastTarget + " (default)");
            EditorGUILayout.LabelField("Harvest", hv > 0 ? hv.ToString() : EndConditionOverridesSO.DefaultHarvestPrismTarget + " (default)");
            string shatterplaneEffective = sp > 0 ? sp.ToString()
                : EndConditionOverridesSO.DefaultShatterplanePrismTarget + " (default)";
            EditorGUILayout.LabelField("Shatterplane", string.Join(" / ", spByIntensity.ConvertAll(
                v => v > 0 ? v.ToString() : shatterplaneEffective)));
            EditorGUILayout.LabelField("Stingherd", stg > 0 ? stg.ToString() : EndConditionOverridesSO.DefaultStingherdStingTarget + " (default)");
            EditorGUILayout.LabelField("Trawl", trw > 0 ? trw.ToString() : EndConditionOverridesSO.DefaultTrawlPrismTarget + " (default)");
            EditorGUILayout.LabelField("Tapestry (seconds)", tp > 0 ? tp.ToString() : EndConditionOverridesSO.DefaultTapestryRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Palisade (seconds)", pls > 0 ? pls.ToString() : EndConditionOverridesSO.DefaultPalisadeRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Glasshouse (seconds)", gh > 0 ? gh.ToString() : EndConditionOverridesSO.DefaultGlasshouseRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Chum (seconds)", ch > 0 ? ch.ToString() : EndConditionOverridesSO.DefaultChumRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Starweave (seconds)", stw > 0 ? stw.ToString() : EndConditionOverridesSO.DefaultStarweaveRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Haul (seconds)", hau > 0 ? hau.ToString() : EndConditionOverridesSO.DefaultHaulRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Hedgerow (seconds)", hdg > 0 ? hdg.ToString() : EndConditionOverridesSO.DefaultHedgerowRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Longshot (seconds)", lsh > 0 ? lsh.ToString() : EndConditionOverridesSO.DefaultLongshotRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Marionette", mar > 0 ? mar.ToString() : EndConditionOverridesSO.DefaultMarionetteStrikeTarget + " (default)");
            EditorGUILayout.LabelField("Gorge (seconds)", grg > 0 ? grg.ToString() : EndConditionOverridesSO.DefaultGorgeRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Treeline (seconds)", trl > 0 ? trl.ToString() : EndConditionOverridesSO.DefaultTreelineRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Undermine (seconds)", udm > 0 ? udm.ToString() : EndConditionOverridesSO.DefaultUndermineRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Pod Hunt", ph > 0 ? ph.ToString() : EndConditionOverridesSO.DefaultPodHuntBlastTarget + " (default)");
            EditorGUILayout.LabelField("Ice Shelf (seconds)", ish > 0 ? ish.ToString() : EndConditionOverridesSO.DefaultIceShelfRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Depth Charge", dc > 0 ? dc.ToString() : EndConditionOverridesSO.DefaultDepthChargePrismTarget + " (default)");
            EditorGUILayout.LabelField("Larder", ld > 0 ? ld.ToString() : EndConditionOverridesSO.DefaultLarderMissileTarget + " (default)");
            EditorGUILayout.LabelField("Thornbush (seconds)", tb > 0 ? tb.ToString() : EndConditionOverridesSO.DefaultThornbushRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Friction - crystals", frc > 0 ? frc.ToString() : "auto (per intensity: 10/20/30/50)");
            EditorGUILayout.LabelField("Friction - seconds", frs > 0 ? frs + " seconds" : "auto (per intensity: 120/150/180/210)");
            EditorGUILayout.LabelField("Lancefall", lf > 0 ? lf.ToString() : EndConditionOverridesSO.DefaultLancefallPrismTarget + " (default)");
            EditorGUILayout.LabelField("Flitstrike", fls > 0 ? fls.ToString() : EndConditionOverridesSO.DefaultFlitstrikeStrikeTarget + " (default)");
            EditorGUILayout.LabelField("Honeycomb (seconds)", hcb > 0 ? hcb.ToString() : EndConditionOverridesSO.DefaultHoneycombRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Woodpecker", wpk > 0 ? wpk.ToString() : EndConditionOverridesSO.DefaultWoodpeckerPrismTarget + " (default)");
            EditorGUILayout.LabelField("Sentry", st > 0 ? st.ToString() : EndConditionOverridesSO.DefaultSentryZapTarget + " (default)");
            EditorGUILayout.LabelField("Warren (seconds)", wr > 0 ? wr.ToString() : EndConditionOverridesSO.DefaultWarrenRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Cave-in", ci > 0 ? ci.ToString() : EndConditionOverridesSO.DefaultCaveInPrismTarget + " (default)");
            EditorGUILayout.LabelField("Cleaner Ram", crm > 0 ? crm.ToString() : EndConditionOverridesSO.DefaultCleanerRamStrikeTarget + " (default)");
            EditorGUILayout.LabelField("Reefbuild (seconds)", rfb > 0 ? rfb.ToString() : EndConditionOverridesSO.DefaultReefbuildRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Blastline", blp > 0 ? blp.ToString() : EndConditionOverridesSO.DefaultBlastlinePrismTarget + " (default)");
            EditorGUILayout.LabelField("Snap", snp > 0 ? snp.ToString() : EndConditionOverridesSO.DefaultSnapHitTarget + " (default)");
            EditorGUILayout.LabelField("Den Builder (seconds)", dnb > 0 ? dnb.ToString() : EndConditionOverridesSO.DefaultDenBuilderRoundSeconds + " (default)");
            EditorGUILayout.LabelField("Riptide", rpt > 0 ? rpt.ToString() : EndConditionOverridesSO.DefaultRiptidePrismTarget + " (default)");
            EditorGUILayout.LabelField("Sirocco", sc > 0 ? sc.ToString() : EndConditionOverridesSO.DefaultSiroccoPrismTarget + " (default)");
            EditorGUILayout.LabelField("Broadside (per pilot)", bs > 0 ? bs.ToString() : EndConditionOverridesSO.DefaultBroadsidePointsPerPilot + " (default)");
            EditorGUILayout.LabelField("Tandava (break %)", tv > 0 ? tv.ToString() : EndConditionOverridesSO.DefaultTandavaBreakPercent + " (default)");
            EditorGUILayout.LabelField("Tandava (halo rings to break)", tf > 0 ? tf.ToString() : EndConditionOverridesSO.DefaultTandavaHaloRingsToBreak + " (default)");
            EditorGUI.indentLevel--;

            // ---- Build baseline (read-only display + capture button) ----
            EditorGUILayout.Space();
            DrawSeparator();
            EditorGUILayout.LabelField("Build baseline (what a shipping build uses)", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox(DescribeBuildValues(), MessageType.None);
            if (GUILayout.Button("Set Build Values  (snapshot the Live values above)"))
                Persist("Set End Game build values", _config.CaptureBuildValues);

            // ---- Auto-restore toggle ----
            EditorGUILayout.Space();
            EditorGUI.BeginChangeCheck();
            bool auto = EditorGUILayout.ToggleLeft(
                new GUIContent(
                    "Auto-restore build values before build",
                    "On: a build first copies the Build baseline onto the Live values, so test values are never shipped."),
                _config.autoRestoreBuildValuesBeforeBuild);
            if (EditorGUI.EndChangeCheck())
                Persist("Toggle End Game auto-restore", () => _config.autoRestoreBuildValuesBeforeBuild = auto);

            // ---- Asset ----
            EditorGUILayout.Space();
            if (GUILayout.Button("Ping config asset"))
                EditorGUIUtility.PingObject(_config);
        }

        string DescribeBuildValues()
        {
            return "SkimRace: " + Fmt(_config.hexRaceCrystalCountBuild, "auto") + "\n" +
                   "Crystal Capture: " + Fmt(_config.crystalCaptureCrystalCountBuild, "auto") + "\n" +
                   "Joust: " + Fmt(_config.joustCountBuild, "default " + EndConditionOverridesSO.DefaultJoustCount) + "\n" +
                   "Maelstrom: " + Fmt(_config.maelstromWinTargetBuild, "default " + EndConditionOverridesSO.DefaultMaelstromWinTarget) + "\n" +
                   "Brood Rush: " + Fmt(_config.nucleusRushWaveTargetBuild, "default " + EndConditionOverridesSO.DefaultBroodRushWaveTarget) + "\n" +
                   "Rampage: " + Fmt(_config.rampagePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultRampagePrismTarget) +
                   " (per intensity " + string.Join(" / ", _config.rampagePrismTargetByIntensityBuild ?? new List<int>()) + ")\n" +
                   "Cleave: " + Fmt(_config.cleavePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultCleavePrismTarget) + "\n" +
                   "Wildlife Liberation: " + Fmt(_config.wildlifeKillTargetBuild, "default " + EndConditionOverridesSO.DefaultWildlifeKillTarget) + "\n" +
                   "Dog Fight: " + Fmt(_config.dogFightPointTargetBuild, "default " + EndConditionOverridesSO.DefaultDogFightPointTarget) + "\n" +
                   "Grizzly Charge: " + Fmt(_config.grizzlyChargePointTargetBuild, "default " + EndConditionOverridesSO.DefaultGrizzlyChargePointTarget) + "\n" +
                   "The Bends: " + Fmt(_config.bendsPointTargetBuild, "default " + EndConditionOverridesSO.DefaultBendsPointTarget) + "\n" +
                   "Scarab Scramble: " + Fmt(_config.scarabScrambleGoalTargetBuild, "default " + EndConditionOverridesSO.DefaultScarabScrambleGoalTarget) + "\n" +
                   "Astro League: " + Fmt(_config.astroLeagueGoalLimitBuild, "default " + EndConditionOverridesSO.DefaultAstroLeagueGoalLimit) + "\n" +
                   "Salvo: " + Fmt(_config.salvoPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultSalvoPrismTarget) + "\n" +
                   "Switchback: " + Fmt(_config.switchbackGateTargetBuild, "default " + EndConditionOverridesSO.DefaultSwitchbackGateTarget) + "\n" +
                   "Waystation (clusters): " + Fmt(_config.waystationClusterTargetBuild, "default " + EndConditionOverridesSO.DefaultWaystationClusterTarget) + "\n" +
                   "Breakwater: " + Fmt(_config.breakwaterStationTargetBuild, "default " + EndConditionOverridesSO.DefaultBreakwaterStationTarget) + "\n" +
                   "Breakwater laps: " + Fmt(_config.breakwaterLapsBuild, "default " + EndConditionOverridesSO.DefaultBreakwaterLaps) + "\n" +
                   "Skein: " + Fmt(_config.skeinRingTargetBuild, "default " + EndConditionOverridesSO.DefaultSkeinRingTarget) + "\n" +
                   "Headlong: " + Fmt(_config.headlongGateTargetBuild, "default " + EndConditionOverridesSO.DefaultHeadlongGateTarget) + "\n" +
                   "Hijack: " + Fmt(_config.hijackStealTargetBuild, "default " + EndConditionOverridesSO.DefaultHijackStealTarget) + "\n" +
                   "Tollway: " + Fmt(_config.tollwayTollTargetBuild, "default " + EndConditionOverridesSO.DefaultTollwayTollTarget) + "\n" +
                   "Redline: " + Fmt(_config.redlineGateTargetBuild, "default " + EndConditionOverridesSO.DefaultRedlineGateTarget) + "\n" +
                   "Grizzly Time: " + Fmt(_config.grizzlyTimeGateTargetBuild, "default " + EndConditionOverridesSO.DefaultGrizzlyTimeGateTarget) + "\n" +
                   "Slingshot: " + Fmt(_config.slingshotGateTargetBuild, "default " + EndConditionOverridesSO.DefaultSlingshotGateTarget) + "\n" +
                   "Warpline: " + Fmt(_config.warplineGateTargetBuild, "default " + EndConditionOverridesSO.DefaultWarplineGateTarget) + "\n" +
                   "Thresher Time: " + Fmt(_config.thresherTimeGateTargetBuild, "default " + EndConditionOverridesSO.DefaultThresherTimeGateTarget) + "\n" +
                   "Wrasse Run: " + Fmt(_config.wrasseRunGateTargetBuild, "default " + EndConditionOverridesSO.DefaultWrasseRunGateTarget) + "\n" +
                   "Burrow Run: " + Fmt(_config.burrowRunGateTargetBuild, "default " + EndConditionOverridesSO.DefaultBurrowRunGateTarget) + "\n" +
                   "Scarab Rally: " + Fmt(_config.scarabRallyGateTargetBuild, "default " + EndConditionOverridesSO.DefaultScarabRallyGateTarget) + "\n" +
                   "Serpent Time: " + Fmt(_config.serpentTimeGateTargetBuild, "default " + EndConditionOverridesSO.DefaultSerpentTimeGateTarget) + "\n" +
                   "Brittle Star Time: " + Fmt(_config.brittleStarTimeGateTargetBuild, "default " + EndConditionOverridesSO.DefaultBrittleStarTimeGateTarget) + "\n" +
                   "Lantern Run: " + Fmt(_config.lanternRunGateTargetBuild, "default " + EndConditionOverridesSO.DefaultLanternRunGateTarget) + "\n" +
                   "Thornline: " + Fmt(_config.thornlineGateTargetBuild, "default " + EndConditionOverridesSO.DefaultThornlineGateTarget) + "\n" +
                   "Spearline: " + Fmt(_config.spearlineGateTargetBuild, "default " + EndConditionOverridesSO.DefaultSpearlineGateTarget) + "\n" +
                   "Decoy Run: " + Fmt(_config.decoyRunGateTargetBuild, "default " + EndConditionOverridesSO.DefaultDecoyRunGateTarget) + "\n" +
                   "Breach: " + Fmt(_config.breachGateTargetBuild, "default " + EndConditionOverridesSO.DefaultBreachGateTarget) + "\n" +
                   "Slip Line: " + Fmt(_config.slipLineGateTargetBuild, "default " + EndConditionOverridesSO.DefaultSlipLineGateTarget) + "\n" +
                   "Perch Run: " + Fmt(_config.perchRunGateTargetBuild, "default " + EndConditionOverridesSO.DefaultPerchRunGateTarget) + "\n" +
                   "Regatta: " + Fmt(_config.regattaGateTargetBuild, "default " + EndConditionOverridesSO.DefaultRegattaGateTarget) + "\n" +
                   "Wrecking Ball: " + Fmt(_config.wreckingBallPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultWreckingBallPrismTarget) + "\n" +
                   "Undertow: " + Fmt(_config.undertowPointTargetBuild, "default " + EndConditionOverridesSO.DefaultUndertowPointTarget) + "\n" +
                   "Dustup: " + Fmt(_config.dustupPointTargetBuild, "default " + EndConditionOverridesSO.DefaultDustupPointTarget) + "\n" +
                   "Hood (Serpent): " + Fmt(_config.serpentHoodSnipeTargetBuild, "default " + EndConditionOverridesSO.DefaultSerpentHoodSnipeTarget) + "\n" +
                   "Jackstraw: " + Fmt(_config.jackstrawStrikeTargetBuild, "default " + EndConditionOverridesSO.DefaultJackstrawStrikeTarget) +
                   " (per intensity " + string.Join(" / ", _config.jackstrawStrikeTargetByIntensityBuild ?? new List<int>()) + ")\n" +
                   "Riposte: " + Fmt(_config.riposteStrikeTargetBuild, "default " + EndConditionOverridesSO.DefaultRiposteStrikeTarget) + "\n" +
                   "Bullrush: " + Fmt(_config.bullrushGoreTargetBuild, "default " + EndConditionOverridesSO.DefaultBullrushGoreTarget) + "\n" +
                   "Windrow (seconds): " + Fmt(_config.windrowRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultWindrowRoundSeconds) + "\n" +
                   "Landslide: " + Fmt(_config.landslidePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultLandslidePrismTarget) + "\n" +
                   "Flatline: " + Fmt(_config.flatlinePointTargetBuild, "default " + EndConditionOverridesSO.DefaultFlatlinePointTarget) +
                   " (per intensity " + string.Join(" / ", _config.flatlinePointTargetByIntensityBuild ?? new List<int>()) + ")\n" +
                   "Kelpwood: " + Fmt(_config.kelpwoodBiteTargetBuild, "default " + EndConditionOverridesSO.DefaultKelpwoodBiteTarget) + "\n" +
                   "Corona: " + Fmt(_config.coronaBloomTargetBuild, "default " + EndConditionOverridesSO.DefaultCoronaBloomTarget) + "\n" +
                   "Shockfront: " + Fmt(_config.shockfrontRippleTargetBuild, "default " + EndConditionOverridesSO.DefaultShockfrontRippleTarget) + "\n" +
                   "Fulmen: " + Fmt(_config.fulmenPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultFulmenPrismTarget) + "\n" +
                   "Railrush: " + Fmt(_config.railrushHitTargetBuild, "default " + EndConditionOverridesSO.DefaultRailrushHitTarget) + "\n" +
                   "Standoff: " + Fmt(_config.standoffBlastTargetBuild, "default " + EndConditionOverridesSO.DefaultStandoffBlastTarget) + "\n" +
                   "Harvest: " + Fmt(_config.harvestPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultHarvestPrismTarget) + "\n" +
                   "Shatterplane: " + Fmt(_config.shatterplanePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultShatterplanePrismTarget) +
                   " (per intensity " + string.Join(" / ", _config.shatterplanePrismTargetByIntensityBuild ?? new List<int>()) + ")\n" +
                   "Stingherd: " + Fmt(_config.stingherdStingTargetBuild, "default " + EndConditionOverridesSO.DefaultStingherdStingTarget) + "\n" +
                   "Trawl: " + Fmt(_config.trawlPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultTrawlPrismTarget) + "\n" +
                   "Tapestry (seconds): " + Fmt(_config.tapestryRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultTapestryRoundSeconds) + "\n" +
                   "Palisade (seconds): " + Fmt(_config.palisadeRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultPalisadeRoundSeconds) + "\n" +
                   "Glasshouse (seconds): " + Fmt(_config.glasshouseRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultGlasshouseRoundSeconds) + "\n" +
                   "Chum (seconds): " + Fmt(_config.chumRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultChumRoundSeconds) + "\n" +
                   "Starweave (seconds): " + Fmt(_config.starweaveRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultStarweaveRoundSeconds) + "\n" +
                   "Haul (seconds): " + Fmt(_config.haulRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultHaulRoundSeconds) + "\n" +
                   "Hedgerow (seconds): " + Fmt(_config.hedgerowRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultHedgerowRoundSeconds) + "\n" +
                   "Longshot (seconds): " + Fmt(_config.longshotRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultLongshotRoundSeconds) + "\n" +
                   "Marionette: " + Fmt(_config.marionetteStrikeTargetBuild, "default " + EndConditionOverridesSO.DefaultMarionetteStrikeTarget) + "\n" +
                   "Gorge (seconds): " + Fmt(_config.gorgeRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultGorgeRoundSeconds) + "\n" +
                   "Treeline (seconds): " + Fmt(_config.treelineRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultTreelineRoundSeconds) + "\n" +
                   "Undermine (seconds): " + Fmt(_config.undermineRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultUndermineRoundSeconds) + "\n" +
                   "Pod Hunt: " + Fmt(_config.podHuntBlastTargetBuild, "default " + EndConditionOverridesSO.DefaultPodHuntBlastTarget) + "\n" +
                   "Ice Shelf (seconds): " + Fmt(_config.iceShelfRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultIceShelfRoundSeconds) + "\n" +
                   "Depth Charge: " + Fmt(_config.depthChargePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultDepthChargePrismTarget) + "\n" +
                   "Larder: " + Fmt(_config.larderMissileTargetBuild, "default " + EndConditionOverridesSO.DefaultLarderMissileTarget) + "\n" +
                   "Thornbush (seconds): " + Fmt(_config.thornbushRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultThornbushRoundSeconds) + "\n" +
                   "Friction crystals: " + Fmt(_config.frictionCrystalCountBuild, "auto, per intensity") + "\n" +
                   "Friction seconds: " + Fmt(_config.frictionSecondsBuild, "auto, per intensity") + "\n" +
                   "Lancefall: " + Fmt(_config.lancefallPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultLancefallPrismTarget) + "\n" +
                   "Flitstrike: " + Fmt(_config.flitstrikeStrikeTargetBuild, "default " + EndConditionOverridesSO.DefaultFlitstrikeStrikeTarget) + "\n" +
                   "Honeycomb (seconds): " + Fmt(_config.honeycombRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultHoneycombRoundSeconds) + "\n" +
                   "Woodpecker: " + Fmt(_config.woodpeckerPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultWoodpeckerPrismTarget) + "\n" +
                   "Sentry: " + Fmt(_config.sentryZapTargetBuild, "default " + EndConditionOverridesSO.DefaultSentryZapTarget) + "\n" +
                   "Warren (seconds): " + Fmt(_config.warrenRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultWarrenRoundSeconds) + "\n" +
                   "Cave-in: " + Fmt(_config.caveInPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultCaveInPrismTarget) + "\n" +
                   "Cleaner Ram: " + Fmt(_config.cleanerRamStrikeTargetBuild, "default " + EndConditionOverridesSO.DefaultCleanerRamStrikeTarget) + "\n" +
                   "Reefbuild (seconds): " + Fmt(_config.reefbuildRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultReefbuildRoundSeconds) + "\n" +
                   "Blastline: " + Fmt(_config.blastlinePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultBlastlinePrismTarget) + "\n" +
                   "Snap: " + Fmt(_config.snapHitTargetBuild, "default " + EndConditionOverridesSO.DefaultSnapHitTarget) + "\n" +
                   "Den Builder (seconds): " + Fmt(_config.denBuilderRoundSecondsBuild, "default " + EndConditionOverridesSO.DefaultDenBuilderRoundSeconds) + "\n" +
                   "Riptide: " + Fmt(_config.riptidePrismTargetBuild, "default " + EndConditionOverridesSO.DefaultRiptidePrismTarget) + "\n" +
                   "Sirocco: " + Fmt(_config.siroccoPrismTargetBuild, "default " + EndConditionOverridesSO.DefaultSiroccoPrismTarget) + "\n" +
                   "Broadside (per pilot): " + Fmt(_config.broadsidePointsPerPilotBuild, "default " + EndConditionOverridesSO.DefaultBroadsidePointsPerPilot) + "\n" +
                   "Tandava (break %): " + Fmt(_config.tandavaBreakPercentBuild, "default " + EndConditionOverridesSO.DefaultTandavaBreakPercent) + "\n" +
                   "Tandava (halo rings to break): " + Fmt(_config.tandavaHaloRingsToBreakBuild, "default " + EndConditionOverridesSO.DefaultTandavaHaloRingsToBreak);

            static string Fmt(int value, string zeroMeaning) => value > 0 ? value.ToString() : "0 (" + zeroMeaning + ")";
        }

        void Persist(string undoLabel, System.Action mutate)
        {
            Undo.RecordObject(_config, undoLabel);
            mutate();
            EditorUtility.SetDirty(_config);
            AssetDatabase.SaveAssets();
        }

        static void DrawSeparator()
        {
            var rect = EditorGUILayout.GetControlRect(false, 1);
            EditorGUI.DrawRect(rect, new Color(0.5f, 0.5f, 0.5f, 0.5f));
        }
    }
}
