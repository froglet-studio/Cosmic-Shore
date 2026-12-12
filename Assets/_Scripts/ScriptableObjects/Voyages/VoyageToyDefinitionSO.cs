using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The <b>voyage settings</b> (Docs/Voyages/SLICE.md): what a voyage sails and how the Voyage window draws it. Not a
    /// toy (the name is history): voyages have their own scene, <c>Voyage.unity</c>, and nothing of them stands in
    /// freestyle (Garrett, 2026-11-01: "we do not need to connect the freestyle and voyage modes"). The app shell's Voyage
    /// window draws one card per job on offer and the Ark escort's card, and Set sail loads the voyage scene with the
    /// choice (<see cref="VoyageLaunch"/>), where <see cref="VoyageHarbour"/> deploys the squad and the Ark sails.
    ///
    /// <para>The Ark, the corridor, the leash and the payloads are the Arkway's own (<see cref="ArkwayRun"/>), sailed from
    /// <see cref="withArk"/>'s settings. The map, crew, jobs and every line are <see cref="VoyageContentSO"/>. The shipped
    /// asset is <c>Resources/Voyages/Voyage</c> (<see cref="Load"/>).</para>
    /// </summary>
    [CreateAssetMenu(fileName = "Voyage", menuName = "ScriptableObjects/Voyages/Voyage Settings")]
    public class VoyageToyDefinitionSO : ScriptableObject
    {
        /// <summary>Where the shipped settings live, under Resources.</summary>
        public const string ResourcePath = "Voyages/Voyage";

        static VoyageToyDefinitionSO s_loaded;

        /// <summary>The shipped voyage settings (<c>Resources/Voyages/Voyage</c>), or null when the asset is missing.</summary>
        public static VoyageToyDefinitionSO Load()
        {
            if (!s_loaded) s_loaded = Resources.Load<VoyageToyDefinitionSO>(ResourcePath);
            return s_loaded;
        }

        [Header("Identity")]
        [SerializeField, Tooltip("The voyage's name where no content names one.")]
        string displayName = "Voyage";

        [SerializeField, TextArea, Tooltip("One line on what a voyage is.")]
        string description;

        [SerializeField, Tooltip("The voyage's accent colour.")]
        Color accentColor = new(0.95f, 0.75f, 0.25f, 1f);

        [Header("Voyage - what it sails")]
        [SerializeField, Tooltip("The Ark and corridor settings (the Arkway's own asset, Wander_WithArk). Empty = code " +
                                 "defaults with no prism prefab, so no Ark can be laid and the voyage refuses to sail.")]
        ArkwaySettingsSO withArk;

        [SerializeField, Tooltip("The map, crew, jobs and lines. Empty = the shipped Resources/Voyages/VoyageContent.")]
        VoyageContentSO content;

        [SerializeField, Tooltip("The Ark escort: its worlds, its 1-9 difficulty tiers and its lines. Empty = no escort card.")]
        ArkEscortSO arkEscort;

        [SerializeField, Tooltip("The rules every cell follows while the voyage scene stands (Missions, Garrett 2026-12-01): " +
                                 "a Frenzy trips on any ONE domain's volume, the fauna spawn interval and wave size, the " +
                                 "nucleus in its claimant's colour and the danger colour in a Frenzy. Empty = the platform " +
                                 "rules, as in every other mode.")]
        CosmicShore.Utility.CellRuleSetSO cellRules;

        [Header("Voyage - the squad")]
        [SerializeField, Range(0f, 1f), Tooltip("Element level a seat starts in its slot's element (normalized: 0.1 is one " +
                                                "petal, 0.5 the level-5 twist). Raised to, never lowered.")]
        float seedElementLevel = 0.5f;

        [SerializeField, Min(200f), Tooltip("An AI wingmate further than this from the Ark is brought back to its flank.")]
        float wingmateLeash = 1600f;

        [Header("Voyage - straying from the Ark")]
        [SerializeField, Range(1f, 3f), Tooltip("How far the pilot may range from the Ark, in radii of the cell it is at " +
                                                "(Shombith 2026-11-17). The Ark anchors at a cell's core, so 1 is that " +
                                                "cell's membrane; 1.25 at 2.5x cells is about 3750 u. Past it a 5-4-3-2-1 " +
                                                "warning runs; still out when it ends, the pilot is set back in their " +
                                                "formation seat and loses every crystal they carry unbanked.")]
        float strayRadiusCells = 1.25f;

        [SerializeField, Range(1f, 15f), Tooltip("Seconds of warning before a pilot past the stray radius is recalled.")]
        float strayCountdownSeconds = 5f;

        [SerializeField, Tooltip("Where the squad sails beside the Ark - one seat off each side, one over its back - and how " +
                                 "the intro launches them there from the hangar (Shombith 2026-11-17).")]
        ArkFormationSettings arkFormation = new();

        [Header("Voyage - the starter squad")]
        [SerializeField, Tooltip("The name of the squad a player with no squad is given (Shombith, 2026-11-16: the board's " +
                                 "jobs come from the active squad's three pilots only, so every player needs one). Empty " +
                                 "= the squad book's default name.")]
        string starterSquadName = "Starter Squad";

        [SerializeField, Tooltip("The starter squad's three seats, leader first: vessel, element and pilot id (one pilot " +
                                 "per seat, each of a different callsign, so the board offers three different jobs). The " +
                                 "defaults are Garrett's three archetypes (Docs/Voyages/HANDOFF.md section 8.4): a Guardian " +
                                 "in Charge with TALON, a Cultivator Squirrel in Mass with ANVIL, a Destroyer Dolphin in " +
                                 "Space with CITADEL.")]
        SquadSlot[] starterSeats =
        {
            new(VesselClassType.Sparrow, Element.Charge, "pilot.callsign.talon"),
            new(VesselClassType.Squirrel, Element.Mass, "pilot.callsign.anvil"),
            new(VesselClassType.Dolphin, Element.Space, "pilot.callsign.citadel"),
        };

        [Header("Voyage - the Ark's first line-up")]
        [SerializeField, Tooltip("The vessels the Ark page seats on a player's first voyage, before they have picked any: " +
                                 "yours first (the port seat), then the AI wingmates (starboard, then on top). After the " +
                                 "first pick the Ark opens on the player's last line-up instead (VoyageSeatRecord.Remember). " +
                                 "Shombith, 2026-11-20: hulls that fly well on both a phone and a PC (Docs/Reports/" +
                                 "MOBILE_VESSELS.md: every ability reachable by touch) - you in the Sparrow, AI in the " +
                                 "Squirrel and AI in the Dolphin, the starter squad's hulls. Until then the Butterfly and " +
                                 "the Serpent, whose Fold and scope do not work on touch.")]
        VesselClassType[] firstLineUp = { VesselClassType.Sparrow, VesselClassType.Squirrel, VesselClassType.Dolphin };

        [Header("Voyage - which voyages can sail (Milestone 1)")]
        [SerializeField, Tooltip("Lock the crew's job voyages, except the ones listed below (Shombith, 2026-11-16: make one " +
                                 "voyage good before the others open). A locked job is left off the board: no pilot recommends it. " +
                                 "Off = every job sails.")]
        bool lockJobs = true;

        [SerializeField, Tooltip("Lock the Ark escort (Shombith, 2026-11-21: Beta Phase 1 sails the Crystal Run only). " +
                                 "Locked, its card still shows in the crew's locked voyages but cannot be opened or sailed.")]
        bool lockEscort = true;

        [SerializeField, Tooltip("Named voyages kept off the board for now, by Codex id (Shombith, 2026-11-29: \"For now ground " +
                                 "tollmoor crossing and add leviathan\"). A grounded voyage shows nowhere and cannot set sail; " +
                                 "take its id out to bring it back. Empty since 2026-11-30: The Tollmoor Crossing sails again, " +
                                 "as the Ark Race.")]
        string[] groundedVoyages = { };

        [SerializeField, Tooltip("Voyage types archived: kept whole (templates, rules, tests, saved records) but shown nowhere " +
                                 "- not on the quay, not as a HyperSea pin, not in the crew's locked voyages - and refused at " +
                                 "launch. Shombith, 2026-12-08: \"archive all the other voyages except the ark racing and stop " +
                                 "showing them in the UI\". Take a type out of the list to bring it back. Sail home (job.return) " +
                                 "is never archived: it is the way back, not a voyage.")]
        string[] archivedVoyageTypes =
        {
            SalvageJobId, NamedVoyage.EscortType, BountyJobId, HoldJobId, HeistJobId, LeviathanJobId, CrystalRunJobId,
        };

        /// <summary>The Bounty voyages' type (Milestone 2: a rival crew to run down).</summary>
        public const string BountyJobId = "job.bounty.crew";

        /// <summary>The Hold the Core voyages' type (Milestone 2).</summary>
        public const string HoldJobId = "job.defence.aid";

        /// <summary>The Tollmoor Crossing: a named escort until 2026-11-29 (grounded), the Ark Race since 2026-11-30
        /// (Shombith: "Build this and replace it with Tollmoor crossing").</summary>
        public const string TollmoorCrossingId = "voyage.race.tollmoor";

        /// <summary>The Ark Race voyages' type (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30).</summary>
        public const string RaceJobId = "job.race.ark";

        [SerializeField, Tooltip("Offer \"Fill the AI seats from a saved squad\" on Your Ark (Shombith, 2026-11-21: removed " +
                                 "for now). Off = the button is hidden; each AI seat is still set on its own.")]
        bool offerFillFromSquad;

        [SerializeField, Tooltip("The job templates that still sail while jobs are locked (VoyageJob.TemplateId). Sail home " +
                                 "(job.return) and the Salvage voyages (job.salvage.drift). The Crystal Run (job.raid.crystals) " +
                                 "was taken off the board on 2026-11-29 (Shombith: \"Remove the Crystal Ark mission\"); its " +
                                 "named-voyage replacements, the Heist and the Leviathan, sail as named voyages. Add a template " +
                                 "id here to open that job.")]
        string[] openJobs = { VoyageRules.ReturnJobId, SalvageJobId };

        /// <summary>The Milestone 1 crew voyage, Crystal Run (Shombith, 2026-11-16: steal elemental crystals on the way).
        /// Off the board since 2026-11-29 (Shombith: "Remove the Crystal Ark mission"); the id stays, saved records name it.</summary>
        public const string CrystalRunJobId = "job.raid.crystals";

        /// <summary>The Heist voyages' type (Shombith, 2026-11-29: steal a rival Ark's heart, in place of the Crystal Run).</summary>
        public const string HeistJobId = "job.heist.heart";

        /// <summary>The Leviathan voyages' type: the Hunter's kaiju job, sailed as named voyages (Shombith, 2026-11-29).</summary>
        public const string LeviathanJobId = "job.hunt.kaiju";

        /// <summary>The Milestone 2 Salvage voyages' type (Shombith, 2026-11-24: collect loose crystals), beside Crystal
        /// Run, which stays as it was.</summary>
        public const string SalvageJobId = "job.salvage.drift";

        [Header("Voyage - arrivals")]
        [SerializeField, Min(80f), Tooltip("How far from the Ark a vault shell or a wreck stands.")]
        float findDistance = 520f;

        [SerializeField, Min(4f), Tooltip("A vault shell's radius.")]
        float vaultRadius = 26f;

        [SerializeField, Range(8, 200), Tooltip("Super-shielded prisms in a vault shell.")]
        int vaultPrisms = 40;

        [SerializeField, Tooltip("Each vault prism's scale.")]
        Vector3 vaultPrismScale = new(5f, 5f, 8f);

        [SerializeField, Range(0.05f, 1f), Tooltip("Share of a shell's super-shields that must be cracked before it opens.")]
        float vaultOpenShare = 0.5f;

        [SerializeField, Min(50f), Tooltip("How close to the Ark the pilot must stay for a core's hold to run.")]
        float holdRadius = 700f;

        [SerializeField, Min(100f), Tooltip("A creature felled within this of the Ark counts for a cull (Docs/Voyages/DEPTH.md section 4).")]
        float cullRadius = 900f;

        [SerializeField, Min(20f), Tooltip("A living creature within this of the pilot counts as observed (a researcher's study).")]
        float observeRadius = 260f;

        [SerializeField, Min(100f), Tooltip("How far abeam of the Ark a rival crew's hulls stand at a stop.")]
        float rivalAbeam = 420f;

        [Header("Voyage - the escort's pay (Docs/Voyages/CRYSTAL_RUN.md section 5)")]
        [SerializeField, Min(0), Tooltip("Crystals an Ark escort that came through pays per difficulty step: owed at the last " +
                                         "world, banked when the Ark docks home.")]
        int escortCrystalsPerDifficulty = 30;

        [SerializeField, Tooltip("The element the escort's pay is in.")]
        Element escortRewardElement = Element.Omni;

        [Header("Voyage - the scoreboard's score (a seat's score is the sum of these)")]
        [SerializeField, Min(0), Tooltip("Score per crystal a seat stole.")]
        int scorePerCrystal = 10;

        [SerializeField, Min(0), Tooltip("Score per creature a seat felled.")]
        int scorePerKill = 5;

        [SerializeField, Min(0), Tooltip("Extra score per creature felled near the Ark (hull the seat saved).")]
        int scorePerGuard = 15;

        [Header("Voyage - HUD sounds (shipped empty: an unwired slot is a visible TODO)")]
        [SerializeField, Tooltip("A toast that marks an event (setting off, a calm cell, the final cell).")]
        FMODUnity.EventReference toastEventSound;

        [SerializeField, Tooltip("A toast that marks a threat (a hostile cell, an assault, the breach line close).")]
        FMODUnity.EventReference toastThreatSound;

        [SerializeField, Tooltip("A toast that marks something good (the goal reached, an assault repelled).")]
        FMODUnity.EventReference toastGoodSound;

        [SerializeField, Tooltip("The end-of-voyage scoreboard coming up.")]
        FMODUnity.EventReference scoreboardSound;

        [SerializeField, Tooltip("The Ark's horn: it weighs anchor soon (the raid window is closing).")]
        FMODUnity.EventReference arkHornSound;

        [Header("Voyage - Crystal Run raid windows (P1, Shombith 2026-11-16)")]
        [SerializeField, Min(0f), Tooltip("Seconds the Ark anchors in a HOSTILE cell of a Crystal Run before it sails on. " +
                                          "0 = it does not stop.")]
        float raidAnchorHostileSeconds = 30f;

        [SerializeField, Min(0f), Tooltip("Seconds the Ark anchors in a CALM cell of a Crystal Run before it sails on. " +
                                          "0 = it does not stop.")]
        float raidAnchorCalmSeconds = 30f;

        [SerializeField, Min(0), Tooltip("The Ark anchors at a cell only when it holds at least this many lifeforms (every " +
                                         "lifeform carries one crystal); a cell with less is sailed through (Shombith " +
                                         "2026-11-17: \"the ark stops at cells where there is literally nothing to " +
                                         "collect\"). 0 = anchor at every cell.")]
        int raidAnchorMinLife = 6;

        [SerializeField, Min(0f), Tooltip("Seconds before the Ark sails that its horn sounds and the window-closing toast shows.")]
        float raidAnchorWarnSeconds = 10f;

        [Header("Voyage - Crystal Run carried crystals (P6, Shombith 2026-11-16)")]
        [SerializeField, Tooltip("On: a crystal a seat takes is CARRIED until that seat flies within the bank radius of the " +
                                 "Ark, and a hit from a hostile danger prism spills everything it carries back into the " +
                                 "sea. Off: a crystal counts the moment it is taken.")]
        bool raidCrystalsAtRisk = true;

        [SerializeField, Min(10f), Tooltip("How close to the Ark's centre, u, a seat banks what it carries.")]
        float raidBankRadius = 180f;

        [SerializeField, Min(0f), Tooltip("After a spill, seconds before the same seat can spill again.")]
        float raidSpillCooldownSeconds = 1.5f;

        [Header("Voyage - Crystal Run hull raids and the way home (Shombith 2026-11-16, round 3)")]
        [SerializeField, Range(0f, 1f), Tooltip("Share of a CALM cell's fauna goal picks that go for the Ark in a Crystal " +
                                                "Run (hostile cells use the Ark escort tier's share). 0 = calm cells leave " +
                                                "the Ark alone.")]
        float raidCalmLureShare = 0.2f;

        [SerializeField, Range(0f, 1f), Tooltip("Below this share of its hull, the Ark loses banked crystals one by one. " +
                                                "0 = it never does.")]
        float raidHullLeakBelow = 0.3f;

        [SerializeField, Min(0.1f), Tooltip("Seconds between two lost crystals while the hull is below the leak line.")]
        float raidHullLeakSeconds = 1.5f;

        [SerializeField, Min(1f), Tooltip("On the way home, every cell's lure share is multiplied by this (calm cells " +
                                          "start from the calm share), and the fauna's assaults may come in any cell. 2 drew most " +
                                          "of a cell onto the Ark, beside the camera, on the way home: 2 FPS in the editor " +
                                          "(Shombith 2026-11-17), so 1.25.")]
        float homewardLureFactor = 1.25f;

        [SerializeField, Min(0f), Tooltip("On the way home, seconds between two waves of raiders in the open water " +
                                          "between cells. 0 = no raiders.")]
        float homewardRaiderSeconds = 12f;

        [SerializeField, Min(0), Tooltip("Raiders in one wave.")]
        int homewardRaiderCount = 2;

        [SerializeField, Min(0), Tooltip("No new wave while this many raiders are alive.")]
        int homewardRaiderMax = 6;

        [SerializeField, Min(1f), Tooltip("A raider's body is this many times its species' size.")]
        float homewardRaiderScale = 1.8f;

        [SerializeField, Min(50f), Tooltip("How far from the Ark, u, a raider comes in (ahead and to the side).")]
        float homewardRaiderDistance = 260f;

        [SerializeField, Tooltip("Raiders come in the open water between cells on the way OUT of a Crystal Run too, not " +
                                 "only on the way home (Shombith 2026-11-17: \"more attacks outside the cell\").")]
        bool raidersOutbound = true;

        [Header("Voyage - kaiju between the cells (Shombith 2026-11-17)")]
        [SerializeField, Min(0), Tooltip("Kaiju waiting in the open water on each crossing between two cells: a huge grazer " +
                                         "that comes for the Ark's hull. Never while the Ark is anchored. 0 = no kaiju.")]
        int kaijuPerCrossing = 1;

        [SerializeField, Min(0), Tooltip("No new kaiju while this many are alive (one per crossing, so a second only " +
                                         "lingered from the gap before; 2026-11-17 perf pass: 1).")]
        int kaijuMax = 1;

        [SerializeField, Min(1f), Tooltip("A kaiju's body is this many times its species' size (\"pretty huge\").")]
        float kaijuScale = 14f;

        [SerializeField, Min(1f), Tooltip("A kaiju's body PRISMS grow this many times, not Kaiju Scale (its frame does): a body " +
                                          "prism is a thin plate, and one grown 12-14x read as a flat featureless square " +
                                          "bigger than the Ark's plates (Shombith 2026-11-20).")]
        float kaijuPrismScale = 3f;

        [SerializeField, Min(0f), Tooltip("The crossing (and its kaiju) starts this far, u, before the Ark leaves the cell " +
                                          "behind it, so the kaiju is already waiting in the gap when the Ark comes out.")]
        float kaijuLeadDistance = 900f;

        [SerializeField, Min(0f), Tooltip("How far off the Ark's line, u, a kaiju waits in the gap.")]
        float kaijuSideOffset = 300f;

        [Header("Voyage - the cells")]
        [SerializeField, Range(1f, 4f), Tooltip("A voyage cell's membrane and nucleus are this many times their authored " +
                                                "size (Shombith 2026-11-16: 50% bigger; 2026-11-17: still not big enough, " +
                                                "2.5). The cell's own environment mass keeps its authored size.")]
        float cellScale = 2.5f;

        [SerializeField, Min(0f), Tooltip("Open water between two neighbouring voyage cells' membranes, u (Shombith " +
                                          "2026-11-17: \"the distances between them smaller\"). 0 = the corridor's " +
                                          "authored spacing grown with the cells, which left 1200 u at 1.5x.")]
        float cellGap = 500f;

        [SerializeField, Tooltip("A voyage cell's life (and so its crystals, the hearts) is born all through its open " +
                                 "water instead of on one feeding ground near the core (Cell.ScatterLifeSpawns).")]
        bool scatterLifeSpawns = true;

        [SerializeField, Range(0.5f, 4f), Tooltip("Every voyage cell's fauna and flora populations (seed floors and caps " +
                                                  "together) times this, on top of the leg's pacing (Shombith 2026-11-17: " +
                                                  "\"more fauna inside the cells and more crystals\"; every lifeform carries " +
                                                  "one crystal). Production gating only: nothing is culled.")]
        float cellLifeScale = 2.5f;

        [SerializeField, Range(0.25f, 4f), Tooltip("A voyage cell's PLANT populations (seed floors and caps) times this, " +
                                                   "in place of Cell Life Scale (on a phone, never more than Mobile Cell " +
                                                   "Life Scale). Plants are a cell's growing prism mass, which every sense, " +
                                                   "sweep and draw pays for: at 2x one Hesperides grew 222 plants and 36,656 " +
                                                   "prisms (2026-11-17 capture).")]
        float cellFloraScale = 1f;

        [SerializeField, Range(0.5f, 6f), Tooltip("The most any one voyage cell's creatures are scaled, after the leg's " +
                                                  "per-cell life and Cell Life Scale multiply (the storyboard's Geode, 1.4 " +
                                                  "x 2.5 = 3.5x, held 10 FPS in the editor; Shombith 2026-11-17).")]
        float cellLifeMax = 2.5f;

        [SerializeField, Range(0.5f, 6f), Tooltip("Cell Life Max on a phone or tablet.")]
        float mobileCellLifeMax = 1.25f;

        [Header("Voyage - phones (Shombith 2026-11-17: \"keep in mind we are also designing it for the mobile too\")")]
        [SerializeField, Range(0.5f, 4f), Tooltip("Cell Life Scale on a phone or tablet (Application.isMobilePlatform): " +
                                                  "a voyage cell's fauna and flora there. Every creature is a skinned, " +
                                                  "rigged body with its own prisms, so a phone holds the authored floor.")]
        float mobileCellLifeScale = 1f;

        [SerializeField, Min(1f), Tooltip("Kaiju Scale on a phone or tablet. A bigger body is a bigger collider in the " +
                                          "physics broadphase and more screen to shade; still several raiders tall.")]
        float mobileKaijuScale = 8f;

        [SerializeField, Min(0), Tooltip("Homeward Raider Max on a phone or tablet.")]
        int mobileRaiderMax = 3;

        [SerializeField, Range(0.1f, 4f), Tooltip("Cell Flora Scale on a phone or tablet: a voyage cell's PLANT populations " +
                                                  "(seed floors and caps). Plants are a cell's growing prism mass (Hesperides " +
                                                  "stood 222 plants and 36,656 prisms on 2026-11-17), which every draw, sense " +
                                                  "and sweep pays for, so a phone grows half the authored plants (Shombith " +
                                                  "2026-11-20, the phone pass). Production gating only: nothing living is culled.")]
        float mobileCellFloraScale = 0.5f;

        [SerializeField, Min(0f), Tooltip("On a phone or tablet, the open water, u, the Ark puts between itself and the " +
                                          "membrane of the cell it left before that cell is queued for its off-screen " +
                                          "retirement (the desktop keeps CellConveyor.DepartedRetireMargin, 600). Sooner " +
                                          "means one fewer world standing behind the Ark.")]
        float mobileRetireMargin = 150f;

        [SerializeField, Tooltip("On a phone or tablet, a voyage creature's rig stops animating while no camera sees it " +
                                 "(Animator culling Cull Completely). Its body still swims where its code steers it; only " +
                                 "the off-screen pose stops. The 2026-11-18 captures spent 2 ms a frame in Animators.Update.")]
        bool mobileStillOffscreenCreatures = true;

        [Header("Voyage - Crystal Run goal missed (Shombith 2026-11-17)")]
        [SerializeField, Tooltip("A Crystal Run that reaches its stop short of its goal loses this run's haul (crystals " +
                                 "earlier legs owe are kept), and the board offers Try again (the same goal from here) or " +
                                 "Finish instead of Venture further. Off: the haul is owed as on a success.")]
        bool raidMissForfeits = true;

        [Header("Voyage - finishing a met Crystal Run (Shombith 2026-11-17)")]
        [SerializeField, Min(1f), Tooltip("A met Crystal Run's board offers Finish here (bank now, as it is) and Sail home: " +
                                          "escorting the Ark home multiplies every crystal owed by this when it docks. " +
                                          "1 turns Finish here off and Sail home pays as it is.")]
        float homeEscortRewardScale = 2f;

        [Header("Voyage - the Ark's speed")]
        [SerializeField, Range(0.5f, 4f), Tooltip("The Ark's speed in a voyage (crawling through a cell and cruising between " +
                                                  "them) times this, over the Arkway's own (Wander_WithArk). Shombith " +
                                                  "2026-11-17: \"make the ark fly faster\".")]
        float arkSpeedScale = 1.5f;

        [SerializeField, Range(1f, 4f), Tooltip("On the way home (Sail home, the return job) the Ark sails this many times " +
                                                "faster again: nothing is stolen on the way home, so its crossings are only " +
                                                "the escort. Shombith 2026-11-20 (a run in 6-10 minutes): read from the code, " +
                                                "a 4-cell Crystal Run reaches its stop in about 8 minutes, and at 1 the way " +
                                                "home added about 6 more; at 2 it adds about 3. 1 keeps the outbound speed.")]
        float homewardArkSpeedFactor = 2f;

        [Header("Voyage - the sea's danger and the cell clock (Milestone 2, Shombith 2026-11-24)")]
        [SerializeField, Tooltip("How dangerous the sea is at each difficulty, 1 to 9 (the Voyage Codex's ladder): the share of a named " +
                                 "voyage's cells held against the squad (the map's most dangerous first), each cell's life, " +
                                 "the breach line, raiders out and home, and kaiju crossings (0 none, 1 the first, 2 every). " +
                                 "Difficulty is how dangerous the water is, never a timer; nothing here touches a vessel.")]
        VoyageSeaDanger[] seaDanger = VoyageSeaDanger.Defaults();

        [SerializeField, Range(20f, 120f), Tooltip("Seconds a named voyage's cell takes, core to core with its anchor " +
                                                   "(Shombith 2026-11-24: runs of 3-5 minutes over 1-6 cells, so about 50 s " +
                                                   "a cell). The Ark's speed is set to cross in this less the anchor.")]
        float cellSeconds = 50f;

        [SerializeField, Range(0f, 60f), Tooltip("Seconds the Ark anchors in each cell of a named voyage (was 20-40 a cell " +
                                                 "in the 4-cell Crystal Run, which took 8 minutes).")]
        float namedAnchorSeconds = 15f;

        [SerializeField, Range(10f, 200f), Tooltip("The fastest the Ark crawls through a cell, u/s, whatever the cell clock " +
                                                   "asks: the escort keeps the Ark slower than the hulls guarding it. " +
                                                   "Open water between cells is this times the Arkway's cruise factor (4). " +
                                                   "20 (Shombith 2026-11-28: 75 was \"way too fast\"; the fixed speed " +
                                                   "before the cell clock was 18).")]
        float arkCrawlCeiling = 20f;

        [Header("Voyage - Hold the Core (Docs/Voyages/MILESTONE_2.md section 6)")]
        [SerializeField, Tooltip("What holding a core asks at each difficulty, 1 first: the seconds the core must be yours, " +
                                 "the waves, the hulls of the other domain's crew that come to retake it in wave 2, and how " +
                                 "long it may stay theirs before the hold is lost.")]
        VoyageCoreHoldPlan[] coreHold = VoyageCoreHoldPlan.Defaults();

        [SerializeField, Range(5f, 60f), Tooltip("Seconds each wave's fauna may assault the Ark at the core (the assault " +
                                                 "clock's warnings and assaults run inside it).")]
        float coreWaveSeconds = 25f;

        [SerializeField, Tooltip("The hulls a retaking crew flies, first first (a crew of N takes the first N).")]
        VesselClassType[] coreRetakeHulls = { VesselClassType.Sparrow, VesselClassType.Rhino, VesselClassType.Dolphin };

        [SerializeField, Range(100f, 1200f), Tooltip("How far from the Ark a retaking crew appears, u.")]
        float coreRetakeDistance = 420f;

        [Header("Voyage - events next door and the detour vote (Frogma Rev 134 WorldEvents, Vote B)")]
        [SerializeField, Range(0f, 1f), Tooltip("The chance each cell of a named voyage (but its last) has an event next " +
                                                "door: a wreck or a bloom beside the lane.")]
        float neighbourChance = 0.5f;

        [SerializeField, Range(10f, 180f), Tooltip("Seconds an event next door lasts once the Ark is in its cell, give or " +
                                                   "take a quarter (the vote and the detour must fit inside it).")]
        float neighbourSeconds = 60f;

        [SerializeField, Range(0f, 60f), Tooltip("Seconds a detour holds the Ark in the cell while the squad takes the event " +
                                                 "(added to the cell's anchor, or to the anchor already dropped).")]
        float detourSeconds = 20f;

        [SerializeField, Range(0, 40), Tooltip("Loose crystals a wreck next door spilled (a detour brings them to the lane's side).")]
        int wreckCrystals = 10;

        [SerializeField, Range(0, 40), Tooltip("Loose crystals a bloom next door holds.")]
        int bloomCrystals = 14;

        [Header("Voyage - Bounty (Docs/Voyages/MILESTONE_2.md section 7; Frogma Rev 137)")]
        [SerializeField, Tooltip("What a Bounty asks at each difficulty, 1 first: seconds before the hunted crew makes port, " +
                                 "the crystals it carries (all spill when it is beaten), the rival Ark's hull share at which " +
                                 "she breaks, and how many escorts must be silenced at once to open her hull.")]
        VoyageBountyPlan[] bounty = VoyageBountyPlan.Defaults();

        [SerializeField, Range(150f, 1500f), Tooltip("How far from the squad's Ark the hunted crew is met, u (a rival Ark " +
                                                     "lies abeam at this range; a runaway crew circles there).")]
        float bountyDistance = 520f;

        [SerializeField, Range(60f, 400f), Tooltip("How far apart a hunted crew's escorts stand round their centre, u.")]
        float bountySpread = 140f;

        [SerializeField, Range(1f, 20f), Tooltip("Seconds a beaten or escaping crew stays in sight, turning back or " +
                                                 "running, before its hulls leave.")]
        float bountyLeaveSeconds = 6f;

        [SerializeField, Range(0.2f, 1f), Tooltip("A rival Ark's hull length against the squad's Ark (she is a smaller ship).")]
        float rivalArkScale = 0.7f;

        [Header("Voyage - Heist (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 1; Shombith 2026-11-29)")]
        [SerializeField, Tooltip("What a Heist asks at each difficulty, 1 first: seconds her heart may stay in her before her " +
                                 "crew sails her off (the clock stops while it is out of her), seconds a dropped heart floats " +
                                 "before it flies home to her, and the crystals her hold spills when the heart is banked.")]
        VoyageHeistPlan[] heist = VoyageHeistPlan.Defaults();

        [SerializeField, Range(10f, 200f), Tooltip("How close a seat flies to her heart (the omni crystal in her reactor " +
                                                   "well), or to a loose heart, to take it, u.")]
        float heistGrabRadius = 45f;

        [SerializeField, Range(20f, 400f), Tooltip("How close the carrier brings the heart to the squad's own Ark to bank " +
                                                   "it, u (from her centre).")]
        float heistBankRadius = 160f;

        [SerializeField, Range(0.5f, 1.2f), Tooltip("A Heist's rival Ark's hull length against the squad's Ark. Full size, so " +
                                                    "her mouth and tube fit every vessel that flies in for her heart.")]
        float heistArkScale = 1f;

        [SerializeField, Range(0f, 200f), Tooltip("The speed she hunts the carrier at once her heart is out of her, u/s " +
                                                  "(0 = she stays at anchor; her escorts hunt either way).")]
        float heistChaseSpeed = 40f;

        [Header("Voyage - The Lamplighter at Lastlight (Docs/Voyages/LAMPLIGHTER.md; Shombith 2026-12-08)")]
        [SerializeField, Tooltip("What the Lamplighter asks at each difficulty, 1 first: crystals of each element a mend " +
                                 "banks in her, loose crystals her burst hold spilled across the cell, the share of her hull " +
                                 "already gone, the hull share a strip breaks her at, what her hold bursts with then, and the " +
                                 "seconds before the Dark takes her.")]
        VoyageLamplighterPlan[] lamplighter = VoyageLamplighterPlan.Defaults();

        [SerializeField, Range(20f, 400f), Tooltip("Mend: how close a seat flies to her centre to bank what it carries in " +
                                                   "her hold, u.")]
        float lampBankRadius = 180f;

        [SerializeField, Range(10f, 200f), Tooltip("Strip: how close a seat flies to her loose Lamp to take it, u.")]
        float lampGrabRadius = 45f;

        [SerializeField, Range(0.5f, 1.2f), Tooltip("Her hull length against the squad's Ark (a merchant Ark, full size).")]
        float lampArkScale = 1f;

        [SerializeField, Tooltip("Strip: the artifact her Lamp is in the squad's hold once banked (an artifact id, " +
                                 "Assets/_SO_Assets/Pilots/Artifacts). Empty: the Lamp is no artifact.")]
        string lampArtifact = "artifact.aegis";

        [Header("Voyage - Ark Race (Docs/Voyages/ARK_RACE.md; Shombith 2026-11-30)")]
        [SerializeField, Tooltip("The Ark Race's numbers (one difficulty, the recommended one): the count, the Gullfold stop, " +
                                 "the Gullbone bank window from the first arrival, the out line, the pace from the hull, and " +
                                 "the seconds a leg takes on each route (thicket 45, badlands 40, kaiju water 30).")]
        VoyageArkRacePlan arkRace = VoyageArkRacePlan.Default();

        [SerializeField, Tooltip("Where the Ark Race starts (a location id): the voyage and briefing pages draw its course from " +
                                 "here to the voyage's end, through the race's four cells (Shombith, 2026-11-30: \"the voyage " +
                                 "screen should show the exact path and hypersea too\").")]
        string raceStart = "loc.tollmoor";

        [SerializeField, Range(100f, 3000f), Tooltip("How far to each side of the course the left and right lanes run, u. " +
                                                      "Every Ark sails the left, the straight and the right lane once (a route " +
                                                      "keeps its side; Shombith, 2026-12-07: \"I never got the left or the right " +
                                                      "path\"). 1500 keeps the side lanes inside the cells they cross (a race " +
                                                      "cell's membrane is about 3000; at 2600 the side lanes ran mostly in open " +
                                                      "water: \"left, right should have had cells\"), and every bend turns " +
                                                      "outward, so two lanes' hoops never meet. Raid war (Shombith, 2026-12-07): " +
                                                      "1100 (was 1500), so the Arks race within reach of each other's raiders " +
                                                      "the whole way and the hoops (about 1000 across) still clear.")]
        float raceLaneSpread = 1100f;

        [SerializeField, Range(100f, 4000f), Tooltip("How far apart the Arks line up at Tollmoor, u (Shombith, 2026-12-01: the " +
                                                      "Arks started too close). Each comes in to her lane after the start.")]
        float raceStartSpread = 2600f;

        [SerializeField, Tooltip("The race starts in a quiet cell: Tollmoor grows no plants or creatures and the scene's shards " +
                                 "are hidden while the race runs (Shombith, 2026-12-07: \"We should start on an empty cell\").")]
        bool raceStartEmpty = true;

        [SerializeField, Range(0, 120), Tooltip("Loose crystals strewn along your Ark's own lane every leg, whatever its route, " +
                                                "for your squad to pick up and bank (Shombith, 2026-12-07: \"the player should " +
                                                "get at least 50 elements by the end\"). Three legs of 30 and the thicket's " +
                                                "own give a squad well over 50 to find.")]
        int raceLegCrystals = 30;

        [SerializeField, Range(0, 12), Tooltip("Plants on the inside of the bends of the badlands and kaiju water, one per hoop " +
                                               "at most (the thicket has its own walls: Race Thicket Flora).")]
        int raceRouteFlora = 2;

        [SerializeField, Range(0, 3), Tooltip("How many of each rival crew's vessels are raiders: a raider leaves its crystals " +
                                              "to fly at the nearest of your pilots who comes within Race Crew Hunt Range, and " +
                                              "its kit takes their petals (Shombith, 2026-12-07: \"they are not attacking my " +
                                              "vessel\"). Never at a stop, where the race is safe.")]
        int raceCrewHunters = 2;   // raid war (2026-12-07): two raiders, one guard

        [SerializeField, Range(200f, 5000f), Tooltip("How near one of your pilots must come for a rival raider to go for them, u.")]
        float raceCrewHuntRange = 1800f;

        [SerializeField, Range(0, 3), Tooltip("Of each rival crew's raiders, how many also go for YOUR Ark when none of your " +
                                              "pilots is near: they fly at its hull and their kit strikes its plates.")]
        int raceCrewArkRaiders = 2;

        [SerializeField, Range(0f, 4000f), Tooltip("Raid war: a rival crew's vessels that are not raiders guard their own Ark. One " +
                                                   "flies at the nearest of your pilots who comes within this of its Ark's hull, u " +
                                                   "(0: no guards).")]
        float raceCrewGuardRange = 1200f;

        [SerializeField, Range(0, 10), Tooltip("Raid war: every crystal an Ark's squad banks grows this many of her broken plates " +
                                              "back (0: banking repairs nothing). Hull is speed, so banking is how a beaten Ark " +
                                              "gets her pace back.")]
        int raceRepairPerCrystal = 2;

        [Header("Ark Race - strikes on an Ark")]
        [SerializeField, Tooltip("Shombith's pick A (2026-12-07, plan page \"Hits on an Ark you can see\"): a pilot's hit on " +
                                 "an Ark's super-shielded plate steps it down to a one-hit shield, shedding the super " +
                                 "shield as debris, so every plate wears down super, shielded, plain, broken.")]
        bool raceStrikeCracks = true;

        [SerializeField, Range(0f, 1f), Tooltip("How hard a struck Ark's jets and wings flinch per hit (puppetry, eased back).")]
        float raceStrikeFlinch = 0.45f;

        [SerializeField, Range(0f, 40f), Tooltip("The light a hit flashes on an Ark's hull at the struck plate, in its domain's " +
                                                 "trail highlight (0: none).")]
        float raceStrikeLight = 10f;

        [SerializeField, Range(10f, 1000f), Tooltip("That light's range, u.")]
        float raceStrikeLightRange = 220f;

        [SerializeField, Range(0.05f, 1f), Tooltip("Seconds that light takes to fade.")]
        float raceStrikeLightSeconds = 0.3f;

        [SerializeField, Tooltip("Played at the struck plate on every hit on an Ark (the crack-and-ring). Ships empty: an " +
                                 "unwired slot is silent.")]
        FMODUnity.EventReference raceStrikeSound;

        [SerializeField, Range(0f, 10000f), Tooltip("The other two Arks' prisms follow their hulls every other frame while the " +
                                                    "camera is further than this from them, u (0: every frame).")]
        float raceFarSyncDistance = 1500f;

        [SerializeField, Range(0.5f, 1.2f), Tooltip("The other two Arks' hull length against the squad's Ark (1 = the same).")]
        float raceArkScale = 1f;

        [SerializeField, Range(0, 12), Tooltip("Predators sent at an Ark on the badlands and the thicket each wave.")]
        int raceRaiders = 3;

        [SerializeField, Range(3f, 60f), Tooltip("Seconds between predator waves on the badlands (the thicket waits twice as long).")]
        float raceRaidSeconds = 10f;

        [SerializeField, Range(0, 60), Tooltip("Crystals grown into the thicket's flora along each route leg.")]
        int raceThicketCrystals = 18;

        [SerializeField, Range(0f, 0.2f), Tooltip("The share of an AI Ark's hull one bite takes (her squad is simulated, so her " +
                                                  "hull is too): a predator wave on the badlands every Race Raid Seconds, on " +
                                                  "the thicket every twice that, and the kaiju once a crossing for three bites.")]
        float raceAiBite = 0.03f;

        [SerializeField, Range(1.2f, 5f), Tooltip("A hoop's mouth radius against the Ark's half length: the Ark sails through " +
                                                  "every hoop of its route, so the mouth must clear her hull.")]
        float raceHoopMouth = 2.2f;

        [SerializeField, Range(0f, 1500f), Tooltip("How far a thicket hoop stands off its lane, u: the thicket's three hoops " +
                                                   "zigzag out, across and out again round its flora walls (the plan's map).")]
        float raceThicketBend = 360f;
        [SerializeField, Range(0f, 1500f), Tooltip("How far the middle badlands hoop stands off its lane, u (the two either " +
                                                   "side stand at 0.6 of it): one arc. Kaiju water's hoops run straight.")]
        float raceBadlandsBend = 240f;

        [SerializeField, Range(0, 12), Tooltip("Flora walls planted on the inside of the thicket's bends, one per hoop at most " +
                                               "(the Ark weaves round them).")]
        int raceThicketFlora = 4;

        [SerializeField, Tooltip("The squad that flies for the first of the other two Arks (Shombith, 2026-12-03: \"use the two " +
                                 "selected squads\"): real AI vessels with the voyage AI, which pick up crystals and bank them at " +
                                 "their own Ark. Nothing is credited to an Ark any other way.")]
        VesselClassType[] raceCrewA = { VesselClassType.Sparrow, VesselClassType.Squirrel, VesselClassType.Dolphin };
        [SerializeField, Tooltip("The squad that flies for the second of the other two Arks.")]
        VesselClassType[] raceCrewB = { VesselClassType.Thresher, VesselClassType.Swordfish, VesselClassType.TigerMoth };
        [SerializeField, Range(0, 60), Tooltip("Loose crystals spilled along each of the other two Arks' lanes every leg, for " +
                                               "their crews to pick up: as many as your own lane gets (Race Leg " +
                                               "Crystals), so both sides have as much to find.")]
        int raceCrewCrystals = 30;
        [SerializeField, Range(500f, 8000f), Tooltip("A rival crew's vessel further than this from its own Ark is brought back " +
                                                     "beside her, u.")]
        float raceCrewLeash = 3200f;

        [SerializeField, Range(50f, 1500f), Tooltip("An AI Ark has reached a cell within this many units of her stop in it.")]
        float raceArriveRadius = 260f;

        [SerializeField, Range(100f, 2000f), Tooltip("How far apart the Arks berth in a stop (Gullfold, Hookwater, Gullbone), u: " +
                                                     "the lanes run wide in open water and close in to three berths round the " +
                                                     "cell's middle, so every Ark comes in and stops inside it (Shombith, " +
                                                     "2026-12-01: \"None of the AI stopped at gullbone\"). Tollmoor's start keeps " +
                                                     "the lanes' spread.")]
        float raceBerthSpread = 700f;
        [SerializeField, Range(100f, 4000f), Tooltip("How far out from her berth an Ark starts to slow onto it, u.")]
        float raceBerthSlow = 1400f;
        [SerializeField, Range(1f, 60f), Tooltip("An Ark's speed as she comes onto her berth, u/s.")]
        float raceBerthSpeed = 20f;

        [Header("Voyage - Ark Race helm (Shombith, 2026-12-01: \"the ark is still too slow and their movement is not at all interesting\")")]
        [SerializeField, Range(0f, 400f), Tooltip("Every Ark's race speed at full pace, u/s (times the hull's pace, 85-115%). " +
                                                  "0 sails the Ark's own open-water speed instead.")]
        float raceSpeed = 120f;   // 180 until 2026-12-07 (Shombith: "too fast now")
        [SerializeField, Range(1f, 80f), Tooltip("How fast an Ark gathers way in the race, u/s per second: off the line at GO " +
                                                 "and out of every stop.")]
        float raceLaunch = 30f;
        [SerializeField, Range(0f, 400f), Tooltip("The speed an Ark surges to as she threads a hoop, u/s at full pace (0: no surge).")]
        float raceSurgeSpeed = 160f;
        [SerializeField, Range(0f, 6f), Tooltip("Seconds the surge after a hoop lasts.")]
        float raceSurgeSeconds = 2f;
        [SerializeField, Range(0f, 45f), Tooltip("Most an Ark banks into a turn in the race, degrees.")]
        float raceBank = 25f;
        [SerializeField, Range(5f, 120f), Tooltip("Fastest an Ark's bow swings in the race, degrees per second.")]
        float raceTurnRate = 40f;
        [SerializeField, Range(0f, 180f), Tooltip("How fast the race's hoops turn round their mouths, degrees per second (each " +
                                                  "hoop the other way from the last).")]
        float raceHoopSpin = 40f;
        [SerializeField, Range(0.05f, 2f), Tooltip("Seconds a hoop takes to go once an Ark has threaded it.")]
        float raceHoopRetire = 0.5f;
        [SerializeField, Range(0.2f, 3f), Tooltip("Seconds the race's order key (Stop at Hookwater, Sail on) is held to give it.")]
        float raceOrderHold = 1f;

        [Header("Voyage - Ark Race round 5 (Shombith, 2026-12-03)")]
        [SerializeField, Range(0, 50), Tooltip("Every this many crystals an Ark's squad banks, the Ark boosts (\"Maybe 10 " +
                                               "crystals banked gives it a boost for 5 seconds\"). 0: no boost.")]
        int raceBoostEvery = 10;
        [SerializeField, Range(0f, 20f), Tooltip("Seconds an Ark boost lasts.")]
        float raceBoostSeconds = 5f;
        [SerializeField, Range(0f, 500f), Tooltip("An Ark's speed while she boosts, u/s at full pace.")]
        float raceBoostSpeed = 200f;
        [SerializeField, Range(0f, 0.2f), Tooltip("How far ahead along the course (a share of it) an Ark must get before a pass " +
                                                  "is called, so two Arks side by side do not trade the call back and forth.")]
        float racePassMargin = 0.01f;
        [SerializeField, Range(0f, 30f), Tooltip("Seconds before the same two Arks' pass can be called again.")]
        float racePassSeconds = 8f;
        [SerializeField, Range(0f, 2f), Tooltip("The camera kick when your Ark threads a hoop (a boost kicks twice as hard); " +
                                                "0 = none.")]
        float raceKick = 0.35f;
        [SerializeField, Range(0f, 1f), Tooltip("Seconds the camera kick lasts.")]
        float raceKickSeconds = 0.3f;
        [SerializeField, Range(0f, 1f), Tooltip("How strong the speed lines are at the edge of the screen while your Ark " +
                                                "surges or boosts (0 = none).")]
        float raceSpeedLines = 0.5f;
        [SerializeField, Tooltip("The whoosh as your Ark threads a hoop or boosts. Ships empty: wire it in FMOD.")]
        FMODUnity.EventReference raceWhooshSound;
        [SerializeField, Tooltip("The sting as your Ark comes in at Gullbone (the finish card). Ships empty: wire it in FMOD.")]
        FMODUnity.EventReference raceFinishSound;
        [SerializeField, Range(1f, 10f), Tooltip("Seconds the finish card stays up at Gullbone.")]
        float raceFinishSeconds = 4f;

        [Header("Voyage - Lure the Leviathan (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 2; Shombith 2026-11-29)")]
        [SerializeField, Tooltip("What a Leviathan voyage asks at each difficulty, 1 first: its growth each cell it follows " +
                                 "the Ark into, and the seconds it stands at the destination before it escapes.")]
        VoyageLeviathanPlan[] leviathan = VoyageLeviathanPlan.Defaults();

        [SerializeField, Range(50f, 1500f), Tooltip("How far the Leviathan smells the squad's trails, u: it goes for the " +
                                                    "nearest squad trail prism within this reach before the Ark's plates.")]
        float leviathanLureRadius = 420f;

        [SerializeField, Range(100f, 1500f), Tooltip("How far behind the Ark the Leviathan wakes when she sets sail, u.")]
        float leviathanWakeDistance = 600f;

        [Header("Voyage - Salvage's loose crystals (Shombith 2026-11-24: \"collect loose crystals\")")]
        [SerializeField, Min(0), Tooltip("Loose elemental crystals that drift through each cell of a voyage whose type " +
                                         "gathers (Salvage), before the difficulty's life: about one and a half times the goal per " +
                                         "cell, so there is more than the squad can take.")]
        int driftCrystalsPerCell = 18;

        [SerializeField, Range(0f, 1f), Tooltip("Share of a cell's loose crystals bunched round one point (where an Ark's " +
                                                "hold burst); the rest drift alone through the cell.")]
        float driftClusterShare = 0.5f;

        [SerializeField, Range(0f, 40f), Tooltip("How fast a loose crystal drifts, u/s.")]
        float driftSpeed = 6f;

        [Header("Voyage - AI wingmates in a Crystal Run (a light nudge, Shombith 2026-11-17; his own AI plan comes later)")]
        [SerializeField, Min(0), Tooltip("An AI wingmate carrying this many crystals flies to the Ark to bank them before it " +
                                         "goes back to its escort role. 0 turns the bank run off.")]
        int wingmateBankAt = 3;

        [SerializeField, Min(0f), Tooltip("Seconds of every Wingmate Seek Period an AI wingmate leaves its escort role to " +
                                          "hunt crystals with its own pilot, while no creature threatens the Ark. 0 turns " +
                                          "it off. Seats take turns, so the Ark is never left with nobody.")]
        float wingmateSeekSeconds = 8f;

        [SerializeField, Min(1f), Tooltip("The cycle a wingmate's crystal hunt repeats on, seconds.")]
        float wingmateSeekPeriod = 25f;

        [Header("Voyage - the galaxy map (the Voyage window's cards)")]
        [SerializeField, Tooltip("The course a card's job sails, drawn over the map.")]
        Color routeColor = new(0.70f, 1f, 0.35f, 1f);

        [SerializeField, Tooltip("Where the squad is now.")]
        Color hereColor = new(1f, 0.78f, 0.25f, 1f);

        [SerializeField, Tooltip("A port's (and a harbour's) marker colour.")]
        Color portColor = new(0.96f, 0.94f, 0.86f, 1f);

        [SerializeField, Tooltip("A vault field's marker colour.")]
        Color vaultColor = new(0.55f, 0.75f, 1f, 1f);

        [SerializeField, Tooltip("A core's marker colour.")]
        Color coreColor = new(1f, 0.45f, 0.35f, 1f);

        [SerializeField, Tooltip("A lair's (and a pen's) marker colour.")]
        Color lairColor = new(1f, 0.3f, 0.55f, 1f);

        [SerializeField, Tooltip("A nursery's marker colour.")]
        Color nurseryColor = new(0.6f, 1f, 0.6f, 1f);

        [SerializeField, Tooltip("A shrine's (and a derelict's, a hoard's) marker colour.")]
        Color shrineColor = new(0.9f, 0.85f, 1f, 1f);

        [SerializeField, Tooltip("A place this crew has not found yet, where the map shows one at all.")]
        Color unchartedColor = new(0.5f, 0.5f, 0.5f, 0.6f);

        [SerializeField, Tooltip("A lane's colour.")]
        Color laneColor = new(1f, 1f, 1f, 0.35f);

        public string DisplayName => displayName;
        public string Description => description;
        public Color AccentColor => accentColor;

        public ArkwaySettingsSO WithArk => withArk;
        public VoyageContentSO Content => content ? content : VoyageContentSO.Load();
        public ArkEscortSO ArkEscort => arkEscort;
        public CosmicShore.Utility.CellRuleSetSO CellRules => cellRules;
        // The map's colours are the worn colour set's (ColorTrace): the Voyage window draws them on its canvas.
        public Color RouteColor => ColorTrace.Retrace(ColorTrace.Ui, routeColor);
        public Color HereColor => ColorTrace.Retrace(ColorTrace.Ui, hereColor);
        public float SeedElementLevel => seedElementLevel;
        public string StarterSquadName => starterSquadName;
        public IReadOnlyList<SquadSlot> StarterSeats => starterSeats;
        public IReadOnlyList<VesselClassType> FirstLineUp => firstLineUp;

        /// <summary>
        /// True when <paramref name="job"/> may set sail: jobs are not locked, it is a named voyage (Milestone 2), or its
        /// template is one of <see cref="openJobs"/>. False for no job.
        /// </summary>
        public bool IsJobOpen(VoyageJob job)
        {
            if (job == null) return false;
            if (!lockJobs) return true;
            // A named voyage (Milestone 2) sails: only a built type's named voyages reach the board (Salvage, Hold the
            // Core; VoyageTypeInfo.OnBoard), so the lock keeps the news-brought work of the same template closed.
            if (job.IsNamed) return true;
            if (openJobs == null) return false;
            foreach (var id in openJobs)
                if (!string.IsNullOrEmpty(id) && id == job.TemplateId) return true;
            return false;
        }

        /// <summary>True when the named voyage <paramref name="voyageId"/> is grounded (<see cref="groundedVoyages"/>).</summary>
        public bool IsGrounded(string voyageId)
        {
            if (string.IsNullOrEmpty(voyageId) || groundedVoyages == null) return false;
            foreach (var id in groundedVoyages)
                if (id == voyageId) return true;
            return false;
        }

        /// <summary>True when the voyage type <paramref name="type"/> (a job template id, or
        /// <see cref="NamedVoyage.EscortType"/>) is archived (<see cref="archivedVoyageTypes"/>). Sail home never is.</summary>
        public bool IsArchived(string type)
        {
            if (string.IsNullOrEmpty(type) || type == VoyageRules.ReturnJobId || archivedVoyageTypes == null) return false;
            foreach (var id in archivedVoyageTypes)
                if (id == type) return true;
            return false;
        }

        /// <summary><see cref="IsArchived"/> on the shipped settings; with no settings asset nothing is archived.</summary>
        public static bool Archived(string type)
        {
            var settings = Load();
            return settings && settings.IsArchived(type);
        }

        /// <summary><see cref="IsGrounded"/> on the shipped settings; with no settings asset nothing is grounded.</summary>
        public static bool Grounded(string voyageId)
        {
            var settings = Load();
            return settings && settings.IsGrounded(voyageId);
        }

        /// <summary>True when the Ark escort may set sail (<see cref="lockEscort"/> off).</summary>
        public bool IsEscortOpen => !lockEscort;

        /// <summary><see cref="IsEscortOpen"/> on the shipped settings; with no settings asset the escort is open.</summary>
        public static bool EscortSails()
        {
            var settings = Load();
            return !settings || settings.IsEscortOpen;
        }

        /// <summary>True when Your Ark offers to fill the AI seats from a saved squad (<see cref="offerFillFromSquad"/>).</summary>
        public bool OffersFillFromSquad => offerFillFromSquad;

        /// <summary><see cref="OffersFillFromSquad"/> on the shipped settings; with no settings asset it is offered.</summary>
        public static bool FillFromSquadOffered()
        {
            var settings = Load();
            return !settings || settings.OffersFillFromSquad;
        }

        /// <summary><see cref="IsJobOpen"/> on the shipped settings, and its type not archived; with no settings asset every
        /// job is open.</summary>
        public static bool JobSails(VoyageJob job)
        {
            var settings = Load();
            return job != null && (!settings || !settings.IsArchived(job.TemplateId) && settings.IsJobOpen(job));
        }

        public float WingmateLeash => wingmateLeash;
        public float StrayRadiusCells => strayRadiusCells;
        public float StrayCountdownSeconds => strayCountdownSeconds;
        public ArkFormationSettings ArkFormation => arkFormation ??= new ArkFormationSettings();
        public float FindDistance => findDistance;
        public float VaultRadius => vaultRadius;
        public int VaultPrisms => vaultPrisms;
        public Vector3 VaultPrismScale => vaultPrismScale;
        public float VaultOpenShare => vaultOpenShare;
        public float HoldRadius => holdRadius;
        public float CullRadius => cullRadius;
        public float ObserveRadius => observeRadius;
        public float RivalAbeam => rivalAbeam;
        public int EscortCrystalsPerDifficulty => escortCrystalsPerDifficulty;
        public Element EscortRewardElement => escortRewardElement;
        public int ScorePerCrystal => scorePerCrystal;
        public int ScorePerKill => scorePerKill;
        public int ScorePerGuard => scorePerGuard;
        public FMODUnity.EventReference ToastEventSound => toastEventSound;
        public FMODUnity.EventReference ToastThreatSound => toastThreatSound;
        public FMODUnity.EventReference ToastGoodSound => toastGoodSound;
        public FMODUnity.EventReference ScoreboardSound => scoreboardSound;
        public FMODUnity.EventReference ArkHornSound => arkHornSound;
        public float RaidAnchorHostileSeconds => raidAnchorHostileSeconds;
        public float RaidAnchorCalmSeconds => raidAnchorCalmSeconds;
        public int RaidAnchorMinLife => raidAnchorMinLife;
        public float RaidAnchorWarnSeconds => raidAnchorWarnSeconds;
        public bool RaidCrystalsAtRisk => raidCrystalsAtRisk;
        public float RaidBankRadius => raidBankRadius;
        public float RaidSpillCooldownSeconds => raidSpillCooldownSeconds;
        public float RaidCalmLureShare => raidCalmLureShare;
        public float RaidHullLeakBelow => raidHullLeakBelow;
        public float RaidHullLeakSeconds => raidHullLeakSeconds;
        public float HomewardLureFactor => homewardLureFactor;
        public float HomewardRaiderSeconds => homewardRaiderSeconds;
        public int HomewardRaiderCount => homewardRaiderCount;
        public int HomewardRaiderMax => OnMobile ? Mathf.Min(homewardRaiderMax, mobileRaiderMax) : homewardRaiderMax;
        public float HomewardRaiderScale => homewardRaiderScale;
        public float HomewardRaiderDistance => homewardRaiderDistance;
        public bool RaidersOutbound => raidersOutbound;
        public int KaijuPerCrossing => kaijuPerCrossing;
        public int KaijuMax => kaijuMax;
        public float KaijuScale => OnMobile ? Mathf.Min(kaijuScale, mobileKaijuScale) : kaijuScale;
        public float KaijuPrismScale => Mathf.Min(kaijuPrismScale, KaijuScale);
        public float KaijuLeadDistance => kaijuLeadDistance;
        public float KaijuSideOffset => kaijuSideOffset;
        public float CellScale => cellScale;
        public float CellGap => cellGap;
        public bool ScatterLifeSpawns => scatterLifeSpawns;
        public float CellLifeScale => OnMobile ? Mathf.Min(cellLifeScale, mobileCellLifeScale) : cellLifeScale;
        public float CellLifeMax => OnMobile ? Mathf.Min(cellLifeMax, mobileCellLifeMax) : cellLifeMax;
        public float CellFloraScale => OnMobile ? Mathf.Min(cellFloraScale, mobileCellFloraScale) : cellFloraScale;
        /// <summary>How far past the departed cell's membrane the Ark sails before that cell retires; negative keeps the
        /// conveyor's own (<c>CellConveyor.DepartedRetireMargin</c>).</summary>
        public float RetireMargin => OnMobile ? mobileRetireMargin : -1f;
        /// <summary>A voyage creature's rig stops animating off screen (phones only).</summary>
        public bool StillOffscreenCreatures => OnMobile && mobileStillOffscreenCreatures;
        public float MobileCellFloraScale => mobileCellFloraScale;

        /// <summary>The desktop numbers, whatever the platform (tests and the kaiju page read these).</summary>
        public float DesktopKaijuScale => kaijuScale;
        public float DesktopCellLifeScale => cellLifeScale;
        public float MobileKaijuScale => mobileKaijuScale;
        public float MobileCellLifeScale => mobileCellLifeScale;
        public int MobileRaiderMax => mobileRaiderMax;

        /// <summary>A phone or tablet build: the voyage takes its mobile numbers there.</summary>
        static bool OnMobile => Application.isMobilePlatform;
        public bool RaidMissForfeits => raidMissForfeits;
        public int WingmateBankAt => wingmateBankAt;
        public float HomeEscortRewardScale => homeEscortRewardScale;
        public float ArkSpeedScale => arkSpeedScale;
        /// <summary>How dangerous the sea is at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageSeaDanger SeaDanger(int difficulty) => VoyageSea.At(seaDanger, difficulty);
        public float CellSeconds => cellSeconds;
        public float NamedAnchorSeconds => namedAnchorSeconds;
        /// <summary>What holding a core asks at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageCoreHoldPlan CoreHold(int difficulty) => VoyageCoreHoldPlan.At(coreHold, difficulty);
        public float CoreWaveSeconds => coreWaveSeconds;
        public IReadOnlyList<VesselClassType> CoreRetakeHulls => coreRetakeHulls;
        public float CoreRetakeDistance => coreRetakeDistance;
        public float NeighbourChance => neighbourChance;
        public float NeighbourSeconds => neighbourSeconds;
        public float DetourSeconds => detourSeconds;
        public int WreckCrystals => wreckCrystals;
        public int BloomCrystals => bloomCrystals;
        /// <summary>What a Bounty asks at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageBountyPlan Bounty(int difficulty) => VoyageBountyPlan.At(bounty, difficulty);
        public float BountyDistance => bountyDistance;
        public float BountySpread => bountySpread;
        public float BountyLeaveSeconds => bountyLeaveSeconds;
        public float RivalArkScale => rivalArkScale;
        /// <summary>What a Heist asks at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageHeistPlan Heist(int difficulty) => VoyageHeistPlan.At(heist, difficulty);
        public float HeistGrabRadius => heistGrabRadius;
        public float HeistBankRadius => heistBankRadius;
        public float HeistArkScale => heistArkScale;
        public float HeistChaseSpeed => heistChaseSpeed;
        /// <summary>What the Lamplighter asks at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageLamplighterPlan Lamplighter(int difficulty) => VoyageLamplighterPlan.At(lamplighter, difficulty);
        public float LampBankRadius => lampBankRadius;
        public float LampGrabRadius => lampGrabRadius;
        public float LampArkScale => lampArkScale;
        public string LampArtifact => lampArtifact;
        /// <summary>The Ark Race's plan (one difficulty).</summary>
        public VoyageArkRacePlan ArkRace => arkRace.Clamped();
        public float RaceLaneSpread => raceLaneSpread;
        public float RaceStartSpread => raceStartSpread;
        public bool RaceStartEmpty => raceStartEmpty;
        public int RaceLegCrystals => raceLegCrystals;
        public int RaceRouteFlora => raceRouteFlora;
        public int RaceCrewHunters => raceCrewHunters;
        public float RaceCrewHuntRange => raceCrewHuntRange;
        public float RaceFarSyncDistance => raceFarSyncDistance;
        public int RaceCrewArkRaiders => raceCrewArkRaiders;
        public float RaceCrewGuardRange => raceCrewGuardRange;
        public int RaceRepairPerCrystal => raceRepairPerCrystal;
        public bool RaceStrikeCracks => raceStrikeCracks;
        public float RaceStrikeFlinch => raceStrikeFlinch;
        public float RaceStrikeLight => raceStrikeLight;
        public float RaceStrikeLightRange => raceStrikeLightRange;
        public float RaceStrikeLightSeconds => raceStrikeLightSeconds;
        public FMODUnity.EventReference RaceStrikeSound => raceStrikeSound;
        /// <summary>Where the Ark Race starts (a location id).</summary>
        public string RaceStart => raceStart;
        public float RaceArkScale => raceArkScale;
        public int RaceRaiders => raceRaiders;
        public float RaceRaidSeconds => raceRaidSeconds;
        public int RaceThicketCrystals => raceThicketCrystals;
        public float RaceAiBite => raceAiBite;
        public float RaceHoopMouth => raceHoopMouth;
        public int RaceThicketFlora => raceThicketFlora;
        /// <summary>The squad that flies for the other Ark <paramref name="rival"/> (0 or 1).</summary>
        public VesselClassType[] RaceCrew(int rival) => rival == 0 ? raceCrewA : raceCrewB;
        public int RaceCrewCrystals => raceCrewCrystals;
        public float RaceCrewLeash => raceCrewLeash;
        public int RaceBoostEvery => raceBoostEvery;
        public float RaceBoostSeconds => raceBoostSeconds;
        public float RaceBoostSpeed => raceBoostSpeed;
        public float RacePassMargin => racePassMargin;
        public float RacePassSeconds => racePassSeconds;
        public float RaceKick => raceKick;
        public float RaceKickSeconds => raceKickSeconds;
        public float RaceSpeedLines => raceSpeedLines;
        public FMODUnity.EventReference RaceWhooshSound => raceWhooshSound;
        public FMODUnity.EventReference RaceFinishSound => raceFinishSound;
        public float RaceFinishSeconds => raceFinishSeconds;
        public float RaceArriveRadius => raceArriveRadius;
        public float RaceBerthSpread => raceBerthSpread;
        public float RaceBerthSlow => raceBerthSlow;
        public float RaceBerthSpeed => raceBerthSpeed;
        public float RaceSpeed => raceSpeed;
        public float RaceLaunch => raceLaunch;
        public float RaceSurgeSpeed => raceSurgeSpeed;
        public float RaceSurgeSeconds => raceSurgeSeconds;
        public float RaceBank => raceBank;
        public float RaceTurnRate => raceTurnRate;
        public float RaceHoopSpin => raceHoopSpin;
        public float RaceHoopRetire => raceHoopRetire;
        public float RaceOrderHold => raceOrderHold;
        /// <summary>How far a route's hoops stand off its lane at most (<see cref="ArkRaceRoutes.HoopSide"/> shapes them).</summary>
        public float RaceBend(ArkRaceRoute route) => route switch
        {
            ArkRaceRoute.Thicket => raceThicketBend,
            ArkRaceRoute.Badlands => raceBadlandsBend,
            _ => 0f,
        };
        /// <summary>What a Leviathan voyage asks at <paramref name="difficulty"/> (1-9).</summary>
        public VoyageLeviathanPlan Leviathan(int difficulty) => VoyageLeviathanPlan.At(leviathan, difficulty);
        public float LeviathanLureRadius => leviathanLureRadius;
        public float LeviathanWakeDistance => leviathanWakeDistance;
        public float ArkCrawlCeiling => arkCrawlCeiling;
        public int DriftCrystalsPerCell => driftCrystalsPerCell;
        public float DriftClusterShare => driftClusterShare;
        public float DriftSpeed => driftSpeed;
        public float HomewardArkSpeedFactor => homewardArkSpeedFactor;
        public float WingmateSeekSeconds => wingmateSeekSeconds;
        public float WingmateSeekPeriod => wingmateSeekPeriod;
        public Color PortColor => ColorTrace.Retrace(ColorTrace.Ui, portColor);
        public Color VaultColor => ColorTrace.Retrace(ColorTrace.Ui, vaultColor);
        public Color CoreColor => ColorTrace.Retrace(ColorTrace.Ui, coreColor);
        public Color LairColor => ColorTrace.Retrace(ColorTrace.Ui, lairColor);
        public Color NurseryColor => ColorTrace.Retrace(ColorTrace.Ui, nurseryColor);
        public Color ShrineColor => ColorTrace.Retrace(ColorTrace.Ui, shrineColor);
        public Color UnchartedColor => ColorTrace.Retrace(ColorTrace.Ui, unchartedColor);
        public Color LaneColor => laneColor;

        /// <summary>The Ark's settings for a voyage, the corridor's worlds taken from the content's cell pool when it
        /// names any.</summary>
        public ArkwayConfig BuildArkConfig(VoyageContentSO voyage)
        {
            string label = voyage ? voyage.Lines.VoyageName : DisplayName;
            var cfg = withArk ? withArk.BuildConfig(label) : new ArkwayConfig { DisplayName = label };
            if (voyage && voyage.CellPool is { Count: > 0 }) cfg.Cells = voyage.CellPool;
            cfg.CellScale = Mathf.Max(1f, cellScale);
            cfg.CellGap = Mathf.Max(0f, cellGap);
            cfg.ScatterLifeSpawns = scatterLifeSpawns;
            float speed = Mathf.Max(0.1f, arkSpeedScale);
            cfg.ArkSpeed *= speed;
            if (cfg.ArkPacing is { } pacing)
            {
                pacing.Cruise *= speed;
                pacing.Entry *= speed;
                pacing.Crawl *= speed;
                cfg.ArkPacing = pacing;
            }
            // The voyage's own leash (the Arkway's is three cell radii, which a pilot never reaches in a voyage cell).
            cfg.LeashRadiusFactor = Mathf.Max(1f, strayRadiusCells);
            cfg.LeashGraceSeconds = Mathf.Max(1f, strayCountdownSeconds);
            return cfg;
        }
    }
}
