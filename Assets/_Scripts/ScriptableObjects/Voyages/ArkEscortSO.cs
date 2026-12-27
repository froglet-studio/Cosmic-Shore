using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The <b>Ark escort</b> (Garrett, 2026-10-29): a voyage of its own where a squad of any three vessels escorts its Ark
    /// through a run of cells on the HyperSea, at a difficulty from 1 (an easy crossing) to 9 (not meant to be survived).
    /// The cells are authored worlds with their own fauna; the difficulty is a tier of numbers applied to all of them.
    /// A tier says how many creatures each world seeds and caps, who controls the world when the Ark arrives, how fast the
    /// Ark's reactor regrows its hull, and how hard a hostile world's fauna are lured onto the Ark, steadily and in
    /// announced assaults. The food web does the rest (Docs/Voyages/ARK_ESCORT.md). The job voyages' hostile cells read the
    /// same tiers at the job's difficulty (VoyageRun.Assault.cs): one rule for fauna that attack an Ark.
    /// </summary>
    [CreateAssetMenu(fileName = "ArkEscort", menuName = "ScriptableObjects/Voyages/Ark Escort")]
    public sealed class ArkEscortSO : ScriptableObject
    {
        public const int MinDifficulty = 1;
        public const int MaxDifficulty = 9;

        [Serializable]
        public sealed class Leg
        {
            [Tooltip("The world's name on the banner as the Ark crosses into it.")]
            public string Name;

            [Tooltip("The world the Ark sails through (a cell config with an environment). Each leg's world must be a " +
                     "different config: the corridor stands each config once.")]
            public CellConfigDataSO World;

            [Tooltip("Harder versions of this world, easiest first (a biome's own 1-4 configs): difficulty 1-9 is spread " +
                     "evenly over them, so the world itself grows meaner as the difficulty rises. Empty = World at every " +
                     "difficulty.")]
            public List<CellConfigDataSO> Ladder = new();

            [Min(0f), Tooltip("This world's share of the tier's threat: its population is the tier's population times this.")]
            public float Threat = 1f;

            [Tooltip("The world starts controlled by a domain opposing the squad's, so its fauna graze the Ark until the " +
                     "squad takes the world. Off: the world starts as the corridor leaves it (friendly in solo play).")]
            public bool Hostile = true;

            [Range(1, 9), Tooltip("The lowest difficulty at which this world can start hostile (below it, it starts as the " +
                                  "corridor leaves it).")]
            public int HostileFrom = 1;

            [Tooltip("The banner line as the Ark crosses into this world (tokens {name}, {leg}, {legs}). Empty shows nothing.")]
            [TextArea] public string Arrival;

            [Min(0f), Tooltip("Variety: how likely this world is to be one of a voyage's worlds when the voyage sails fewer " +
                              "worlds than the escort lists (the hungriest world is always sailed, last).")]
            public float Weight = 1f;

            [Tooltip("Variety: alternative versions of this world (its signature threat variants). Each voyage rolls one " +
                     "by weight; empty = the world above, always.")]
            public List<WorldVariant> Variants = new();
        }

        /// <summary>One version of a leg's world: a voyage's seed rolls one per leg, by weight.</summary>
        [Serializable]
        public sealed class WorldVariant
        {
            [Tooltip("Shown on the card and the arrival banner instead of the leg's name. Empty keeps the leg's name.")]
            public string Name;
            [Tooltip("This variant's world (and its harder rungs). Empty keeps the leg's world and ladder.")]
            public CellConfigDataSO World;
            public List<CellConfigDataSO> Ladder = new();
            [Min(0f)] public float Weight = 1f;
            [Min(0f), Tooltip("Multiplier on the leg's threat (population share) for this variant.")]
            public float ThreatScale = 1f;
        }

        /// <summary>What a voyage modifier changes (applied to the run's copy of the escort, never to an asset).</summary>
        public enum ModifierKind
        {
            /// <summary>Every world's population (seeds and caps) times Factor.</summary>
            Population = 0,
            /// <summary>The reactor's seconds per regrown plate times Factor (above 1: thinner regrowth).</summary>
            RegrowSeconds = 1,
            /// <summary>Every creature's speed times Factor.</summary>
            FaunaSpeed = 2,
            /// <summary>Every armour bite times Factor.</summary>
            ArmourBite = 3,
            /// <summary>Every world starts hostile, at every difficulty.</summary>
            AllHostile = 4,
            /// <summary>The Ark's crawl and entry speeds times Factor (below 1: longer in every world).</summary>
            ArkCrawl = 5,
            /// <summary>The share of a world that pacifies it times Factor (below 1: easier to turn).</summary>
            PacifyShare = 6,
        }

        /// <summary>A named twist one voyage may roll (Garrett, 2026-10-31: every voyage its own experience).</summary>
        [Serializable]
        public sealed class VoyageModifier
        {
            [Tooltip("Shown on the card and the departure banner.")]
            public string Name;
            public ModifierKind Kind;
            public float Factor = 1f;
            [Min(0f)] public float Weight = 1f;
            [Range(1, 9), Tooltip("The lowest difficulty that can roll it.")]
            public int MinDifficulty = 1;
        }

        [Serializable]
        public sealed class Tier
        {
            [Min(0.05f), Tooltip("Multiplier on every world's fauna and flora seeds and caps (before the leg's threat).")]
            public float Population = 1f;

            [Min(0.05f), Tooltip("Seconds per hull prism the Ark's reactor regrows.")]
            public float RegrowSeconds = 2f;

            [Range(0f, 1f), Tooltip("Chance each Hostile leg actually starts hostile. Low tiers leave some worlds friendly.")]
            public float HostileShare = 1f;

            [Min(0.25f), Tooltip("Multiplier on the Ark's CRAWL and ENTRY speeds (the pace inside a world): a slower Ark " +
                                 "spends longer in each world. Open-water cruise is not scaled, so the gaps between " +
                                 "worlds stay short and the Ark never outruns its escort.")]
            public float ArkSpeed = 1f;

            [Range(0f, 0.95f), Tooltip("The breach line: the Ark is overrun when its hull falls below this share. 0 = only " +
                                       "the true fall (the last plate). Set it above the armoured share of the hull (about " +
                                       "0.21) on tiers whose fauna cannot gnaw armour, or the Ark cannot be lost there.")]
            public float BreachHull;

            [Range(0f, 1f), Tooltip("Share of a hostile world's fauna goal picks that steer onto the Ark (the escort's " +
                                    "feeding lure, Docs/ECOSYSTEM.md 0.z): 0 = the food web alone, 1 = every creature " +
                                    "hunts the Ark. Steering only; diets are unchanged.")]
            public float LureShare;

            [Min(0.05f), Tooltip("Multiplier on every escort world's fauna spawn period: below 1, waves come faster.")]
            public float SpawnPeriodScale = 1f;

            [Min(0f), Tooltip("Every escort creature that bites armour bites at least this hard, in armour points per bite " +
                              "(a shield cracks at 1); the Ark's armoured plates are otherwise only gnawed by the few " +
                              "species that author a bite. 0 = authored bites only.")]
            public float ShieldBiteMin;
            [Min(0f), Tooltip("As above for super-shields (crack at 2).")]
            public float SuperShieldBiteMin;
            [Min(0f), Tooltip("Multiplier on every armour bite in the escort's worlds.")]
            public float BiteScale = 1f;

            [Header("Assaults (the fauna attack the Ark in waves)")]
            [Range(0f, 1f), Tooltip("During an ASSAULT, this share of the Ark's world's fauna goal picks steer onto the Ark " +
                                    "(the feeding lure at full strength, Docs/ECOSYSTEM.md 0.z): the world's creatures " +
                                    "converge on the hull. 0 = no assaults at this difficulty.")]
            public float AssaultLureShare;

            [Min(1f), Tooltip("Seconds an assault lasts if the squad does not drive it off first.")]
            public float AssaultSeconds = 30f;

            [Min(1f), Tooltip("Seconds of lull between one assault's end and the next one's warning.")]
            public float AssaultGapSeconds = 35f;

            [Min(1), Tooltip("Attackers the squad must kill near the Ark (inside the escort's guard radius) to drive an " +
                             "assault off before its time is up.")]
            public int AssaultRepelKills = 6;
        }

        [Header("The run")]
        [SerializeField, Tooltip("The worlds, in the order the Ark crosses them.")]
        List<Leg> legs = new();

        [SerializeField, Tooltip("Difficulty 1 to 9, in order. Missing tiers repeat the last one.")]
        List<Tier> tiers = new();

        [SerializeField, Min(0.1f), Tooltip("Ceiling on a world's population multiplier (leg threat times tier), so the " +
                                            "hardest tier cannot ask a world for more creatures than a frame can carry.")]
        float maxPopulation = 4f;

        [Header("The Ark's pace (cell-aware: cruise the gaps, brake on the membrane, crawl the cytoplasm)")]
        [SerializeField, Tooltip("The escort's speed profile. The tier's ArkSpeed scales Crawl and Entry only. Cruise and " +
                                 "Ceiling stay below every hull's cruise speed: the Ark must never outrun a Squirrel.")]
        ArkSpeedProfile arkPacing = ArkSpeedProfile.Default;

        [SerializeField, Min(0f), Tooltip("Centre-to-centre spacing between the escort's worlds, overriding the Arkway " +
                                          "settings' spacing (0 keeps it). Must exceed two membrane radii (~1200-1300 " +
                                          "each) plus a short gap of open water; the corridor floors it at 2000.")]
        float cellSpacing = 2800f;

        [SerializeField, Tooltip("The escort's worlds let creatures that can gnaw armour (a species' shield / super-shield " +
                                 "bite) wear through shielded and super-shielded mass (Cell.ArmourIsFood), so the Ark's " +
                                 "plates are real food and the hull can truly fall. Off: armour is never food (the old rule).")]
        bool platesAreFood = true;

        [SerializeField, Range(0f, 1f), Tooltip("STAGED RELEASE: a world whose spawn profile starts its fauna at release " +
                                                "tier 0 (The Boneyard's escort profiles: the first scavenger wave) opens tier 1 " +
                                                "(the second wave) once the Ark is inside the world and within this share of the " +
                                                "membrane radius from its centre. Production gating only, nothing is culled. " +
                                                "0 = never (a world's tier stays where its profile put it).")]
        float secondWaveAt = 0.6f;
        [Header("Variety (each voyage's seed rolls its worlds, their variants and its modifiers)")]
        [SerializeField, Min(0), Tooltip("Worlds per voyage, drawn from the legs by weight (the hungriest world always last, " +
                                         "the rest ramped by threat with a little shuffle). 0 = every leg.")]
        int worldsPerVoyage = 4;

        [SerializeField, Range(0f, 0.5f), Tooltip("Shuffle in the ramp: each world's threat is jittered by up to this before " +
                                                  "ordering, so near-equal worlds trade places between voyages.")]
        float rampJitter = 0.15f;

        [SerializeField, Tooltip("Chance of 0, 1 and 2 modifiers on a voyage (normalized).")]
        Vector3 modifierCountWeights = new(0.3f, 0.45f, 0.25f);

        [SerializeField, Tooltip("The modifiers a voyage can roll.")]
        List<VoyageModifier> modifiers = new();

        [SerializeField, Range(0f, 1f), Tooltip("A HOSTILE world is PACIFIED once the squad holds this share of its control volume " +
                                                "(the nucleus claim, or the whole cell without a nucleus): its control is pinned " +
                                                "to the squad, its live fauna re-coloured into the squad's domain, and its fauna " +
                                                "stop grazing the squad's mass, the Ark included. 0 = never pacify.")]
        float pacifyShare = 0.75f;

        [SerializeField, Min(0f), Tooltip("Squad control volume (nucleus claim, cubic units) a world needs before it can be " +
                                          "pacified: a trail crossing an empty hostile nucleus is not a pacification; a " +
                                          "cultivator weaving mass into it is.")]
        float pacifyMinVolume = 25000f;

        [SerializeField, Min(0f), Tooltip("A world pacifies only after squad seats have spent this many seconds (in total) " +
                                          "inside its nucleus: cultivation is deliberate work, not a pass through the core.")]
        float pacifyNucleusSeconds = 40f;

        [Header("Taking a world (what shows on screen)")]
        [SerializeField, Tooltip("Each escort world's nucleus wears its holder's colour (from the worn colour set): a hostile " +
                                 "world's core reads as the enemy's, and it turns to the squad's as the claim is laid " +
                                 "(Garrett 2026-12-14: taking the cell is the story's fourth beat, and it had no picture).")]
        bool showNucleusHolder = true;

        [SerializeField, Min(0.01f), Tooltip("Seconds the nucleus eases from one holder's colour to the next.")]
        float nucleusEaseSeconds = 2.5f;

        [SerializeField, Min(1f), Tooltip("How much brighter a nucleus the squad holds glows than an enemy's: in a colour set " +
                                          "where the squad's colour is also its trails' and the Ark's, a taken core vanished " +
                                          "into them at 1 (Gbox fix01, 2026-12-15).")]
        float squadNucleusGlow = 1.8f;

        [SerializeField, Min(0f), Tooltip("Seconds the nucleus flares when the world turns to the squad (0 = no flare).")]
        float pacifyFlareSeconds = 3f;

        [SerializeField, Min(0f), Tooltip("How much brighter the nucleus glows at the start of that flare (2 = three times).")]
        float pacifyFlareGain = 2f;

        [Header("Holders (a rival crew holds each hostile world's core)")]
        [SerializeField, Tooltip("The hulls a hostile world's holding crew flies, in order (the first N fly). They are AI " +
                                 "players of the world's opposing domain, released at its core when the Ark sets course for " +
                                 "it, so the core is really theirs: their mass is what the cultivator outgrows and the " +
                                 "destroyer tears down, and the world's creatures spawn in their colour. Empty: no holders " +
                                 "(the play test of 2026-12-24 found every hostile core empty, taken by the first trail).")]
        List<VesselClassType> holderHulls = new() { VesselClassType.Squirrel, VesselClassType.Sparrow, VesselClassType.Dolphin };

        [SerializeField, Tooltip("How many holders a hostile world gets at difficulty 1 to 9 (missing entries repeat the " +
                                 "last). 0 = none at that difficulty.")]
        int[] holdersByDifficulty = { 0, 1, 1, 1, 2, 2, 2, 3, 3 };

        [SerializeField, Min(1f), Tooltip("A holder that strays past this many nucleus radii from the core is set back at " +
                                          "the core (a world without a nucleus: past this share of a quarter membrane).")]
        float holderLeash = 1.6f;

        [SerializeField, Tooltip("When the Ark sets course for a held world (tokens {name}, {count}). Empty shows nothing.")]
        [TextArea] string holdersLine = "{count} RIVAL HULLS HOLD THE CORE OF {name}";

        [SerializeField, Tooltip("When the squad takes a held world and its holders leave (token {name}). Empty shows nothing.")]
        [TextArea] string holdersFledLine = "THE RIVALS ABANDON {name}";

        [Header("The turn (the core changing hands, told as it happens)")]
        [SerializeField, Range(0f, 1f), Tooltip("The squad's share of a hostile core at which the turn begins to be told " +
                                                 "(the TurningLine), and below which, once told, the rivals are taking it back.")]
        float turningShare = 0.5f;

        [SerializeField, Tooltip("The squad's share of a hostile core passed the turning share (tokens {name}, {share}, " +
                                 "{need}). Empty shows nothing.")]
        [TextArea] string turningLine = "THE CORE OF {name} IS TURNING - {share}% YOURS, {need}% TAKES IT";

        [SerializeField, Tooltip("The squad holds enough of the core but has not worked it long enough (tokens {name}, " +
                                 "{seconds}). Empty shows nothing.")]
        [TextArea] string holdLine = "HOLD THE CORE OF {name} - {seconds}S MORE";

        [SerializeField, Tooltip("The squad's share fell back under the turning share after it was told (token {name}, " +
                                 "{share}). Empty shows nothing.")]
        [TextArea] string slippingLine = "THE RIVALS ARE TAKING {name} BACK - {share}% YOURS";

        [SerializeField, Tooltip("The squad took the world (tokens {name}, {turned}: the creatures that turned with it). " +
                                 "Empty shows nothing.")]
        [TextArea] string takenLine = "{name} IS YOURS - {turned} CREATURES TURN WITH IT";

        [SerializeField, Tooltip("The Ark sailed out of a hostile world the squad did not take (tokens {name}, {share}). " +
                                 "Empty shows nothing.")]
        [TextArea] string keptLine = "{name} STAYS HOSTILE - YOU HELD {share}% OF ITS CORE";

        [Header("Assaults")]
        [SerializeField, Min(0f), Tooltip("Seconds after the Ark crosses into a hostile world before its first assault is " +
                                          "announced.")]
        float assaultFirstDelay = 10f;

        [SerializeField, Min(0f), Tooltip("Seconds of warning between an assault being announced and the fauna turning on " +
                                          "the Ark (the HUD's \"incoming\" moment).")]
        float assaultWarningSeconds = 5f;
        [Header("Wild strikes (Garrett, 2026-11-14)")]
        [SerializeField, Tooltip("On a hostile world the escort has not pacified, a wild creature within reach of a squad vessel " +
                                 "plays its ATTACK at it (a Brittlestar's legs whip out; a body with no limbs lunges) and this " +
                                 "contact lands on the vessel: a danger contact, petals only (\"fauna missing this should have " +
                                 "this and use it against vessels when attacking an ark\"). Empty: no wild strikes.")]
        VesselElementalDebuffByDangerPrismEffectSO faunaStrikeEffect;

        [SerializeField, Min(0f), Tooltip("How far a wild strike reaches beyond the creature's body (u).")]
        float faunaStrikeReach = 24f;

        [SerializeField, Min(0.1f), Tooltip("The wait between one creature's strikes (s).")]
        float faunaStrikeCooldown = 2.5f;

        [SerializeField, Min(0.1f), Tooltip("How long a wild strike's attack animation plays (s).")]
        float faunaStrikeSeconds = 0.6f;

        [SerializeField, Min(0f), Tooltip("The contact's weight in the burn rules (a bite is 1, a drain 0.25).")]
        float faunaStrikeWeight = 1f;

        [Header("Words (every line is authored; empty shows nothing)")]
        [SerializeField, Tooltip("The voyage's name, on the build veil and the card.")]
        string voyageName = "ARK ESCORT";

        [SerializeField, Tooltip("The card's title (token {difficulty}).")]
        string cardTitle = "Escort the Ark - difficulty {difficulty}";

        [SerializeField, Tooltip("The card's line (tokens {legs}, {difficulty}).")]
        [TextArea] string cardLine = "Take any three vessels and see the Ark through {legs} worlds of the HyperSea.";

        [SerializeField, Tooltip("When the Ark sets sail (tokens {legs}, {difficulty}).")]
        [TextArea] string departLine = "ESCORT THE ARK THROUGH {legs} WORLDS";

        [SerializeField, Tooltip("When the Ark clears the last world (tokens {difficulty}, {hull}).")]
        [TextArea] string survivedLine = "THE ARK MADE IT THROUGH";

        [SerializeField, Tooltip("When the Ark falls (tokens {name}, {leg}, {legs}).")]
        [TextArea] string fallenLine = "THE ARK FELL IN {name}";

        [SerializeField, Tooltip("When the hull falls below the tier's breach line and the Ark is overrun (tokens {name}, " +
                                 "{leg}, {legs}, {hull}).")]
        [TextArea] string overrunLine = "THE ARK IS OVERRUN IN {name}";

        [SerializeField, Tooltip("Under the departure banner when the escort sails between two places on the chart " +
                                 "(tokens {from}, {to}; Docs/Voyages/ARK_ESCORT.md §5). Empty shows nothing.")]
        string courseLine = "{from} TO {to}";

        [SerializeField, Tooltip("Under the made-it banner when the escort berths at a place on the chart (token {to}).")]
        string berthedLine = "BERTHED AT {to}";

        [SerializeField, Tooltip("When an assault is announced (tokens {name}, {seconds}). Empty shows nothing.")]
        [TextArea] string assaultIncomingLine = "THE FAUNA OF {name} ARE CIRCLING THE ARK";

        [SerializeField, Tooltip("When the fauna turn on the Ark (tokens {name}, {kills}). Empty shows nothing.")]
        [TextArea] string assaultLine = "THE ARK IS UNDER ATTACK - KILL {kills} ATTACKERS NEAR IT";

        [SerializeField, Tooltip("When the squad drives an assault off (tokens {name}, {lost}: hull plates it cost). " +
                                 "Empty shows nothing.")]
        [TextArea] string assaultRepelledLine = "ATTACK DRIVEN OFF";

        [SerializeField, Tooltip("When an assault runs out its time without being driven off (tokens {name}, {lost}). " +
                                 "Empty shows nothing.")]
        [TextArea] string assaultPassedLine = "THE ATTACKERS FALL BACK - THE ARK LOST {lost} PLATES";

        public IReadOnlyList<Leg> Legs => legs;
        public IReadOnlyList<VoyageModifier> Modifiers => modifiers;
        public int WorldsPerVoyage { get => worldsPerVoyage; set => worldsPerVoyage = Mathf.Max(0, value); }
        public float RampJitter => rampJitter;
        public Vector3 ModifierCountWeights => modifierCountWeights;

        /// <summary>Replace the legs (a RUNTIME copy only: the rolled voyage's worlds, in order).</summary>
        public void SetLegs(List<Leg> rolled) => legs = rolled ?? new List<Leg>();

        /// <summary>Replace the modifier list (a runtime copy or a test).</summary>
        public void SetModifiers(List<VoyageModifier> list) => modifiers = list ?? new List<VoyageModifier>();
        public IReadOnlyList<Tier> Tiers => tiers;
        public ArkSpeedProfile ArkPacing { get => arkPacing; set => arkPacing = value; }
        public float CellSpacing { get => cellSpacing; set => cellSpacing = Mathf.Max(0f, value); }
        public bool PlatesAreFood { get => platesAreFood; set => platesAreFood = value; }
        public float PacifyShare { get => pacifyShare; set => pacifyShare = Mathf.Clamp01(value); }
        public float SecondWaveAt { get => secondWaveAt; set => secondWaveAt = Mathf.Clamp01(value); }
        public float PacifyMinVolume { get => pacifyMinVolume; set => pacifyMinVolume = Mathf.Max(0f, value); }
        public bool ShowNucleusHolder => showNucleusHolder;
        public float NucleusEaseSeconds => nucleusEaseSeconds;
        public float SquadNucleusGlow => squadNucleusGlow;
        public float PacifyFlareSeconds => pacifyFlareSeconds;
        public float PacifyFlareGain => pacifyFlareGain;
        public float PacifyNucleusSeconds { get => pacifyNucleusSeconds; set => pacifyNucleusSeconds = Mathf.Max(0f, value); }
        public IReadOnlyList<VesselClassType> HolderHulls => holderHulls;
        public float HolderLeash { get => holderLeash; set => holderLeash = Mathf.Max(1f, value); }
        public string HoldersLine => holdersLine;
        public string HoldersFledLine => holdersFledLine;
        public float TurningShare => turningShare;
        public string TurningLine => turningLine;
        public string HoldLine => holdLine;
        public string SlippingLine => slippingLine;
        public string TakenLine => takenLine;
        public string KeptLine => keptLine;

        /// <summary>How many holders a hostile world gets at <paramref name="difficulty"/> (0 with none authored).</summary>
        public int HoldersFor(int difficulty)
        {
            if (holdersByDifficulty is not { Length: > 0 } || holderHulls is not { Count: > 0 }) return 0;
            int i = Mathf.Clamp(difficulty, MinDifficulty, MaxDifficulty) - 1;
            return Mathf.Clamp(holdersByDifficulty[Mathf.Min(i, holdersByDifficulty.Length - 1)], 0, holderHulls.Count);
        }

        /// <summary>Set the holders at every difficulty (a runtime copy: the sim's <c>escort.holders</c> override).</summary>
        public void SetHolders(int count)
        {
            holdersByDifficulty = new int[MaxDifficulty];
            for (int i = 0; i < holdersByDifficulty.Length; i++) holdersByDifficulty[i] = Mathf.Max(0, count);
        }
        public VesselElementalDebuffByDangerPrismEffectSO FaunaStrikeEffect => faunaStrikeEffect;
        public float FaunaStrikeReach => faunaStrikeReach;
        public float FaunaStrikeCooldown => faunaStrikeCooldown;
        public float FaunaStrikeSeconds => faunaStrikeSeconds;
        public float FaunaStrikeWeight => faunaStrikeWeight;
        public string OverrunLine => overrunLine;
        public float AssaultFirstDelay { get => assaultFirstDelay; set => assaultFirstDelay = Mathf.Max(0f, value); }
        public float AssaultWarningSeconds { get => assaultWarningSeconds; set => assaultWarningSeconds = Mathf.Max(0f, value); }
        public string AssaultIncomingLine => assaultIncomingLine;
        public string AssaultLine => assaultLine;
        public string AssaultRepelledLine => assaultRepelledLine;
        public string AssaultPassedLine => assaultPassedLine;
        public string CourseLine => courseLine;
        public string BerthedLine => berthedLine;
        public float MaxPopulation { get => maxPopulation; set => maxPopulation = Mathf.Max(0.1f, value); }
        public string VoyageName => voyageName;
        public string CardTitle => cardTitle;
        public string CardLine => cardLine;
        public string DepartLine => departLine;
        public string SurvivedLine => survivedLine;
        public string FallenLine => fallenLine;

        /// <summary>The tier for <paramref name="difficulty"/>, clamped to 1-9; null when no tier is authored.</summary>
        public Tier TierFor(int difficulty)
        {
            if (tiers.Count == 0) return null;
            int i = Mathf.Clamp(difficulty, MinDifficulty, MaxDifficulty) - 1;
            return tiers[Mathf.Min(i, tiers.Count - 1)];
        }

        /// <summary>Leg <paramref name="leg"/>'s population multiplier at <paramref name="difficulty"/>.</summary>
        public float PopulationFor(int leg, int difficulty)
        {
            var tier = TierFor(difficulty);
            if (tier == null || leg < 0 || leg >= legs.Count) return 1f;
            return Mathf.Clamp(tier.Population * legs[leg].Threat, 0.05f, maxPopulation);
        }

        /// <summary>Leg <paramref name="leg"/>'s world at <paramref name="difficulty"/>: its ladder rung, else its World.</summary>
        public CellConfigDataSO WorldFor(int leg, int difficulty)
        {
            if (leg < 0 || leg >= legs.Count) return null;
            var l = legs[leg];
            if (l.Ladder is not { Count: > 0 }) return l.World;
            int d = Mathf.Clamp(difficulty, MinDifficulty, MaxDifficulty) - 1;
            int rung = Mathf.Min(l.Ladder.Count - 1, d * l.Ladder.Count / MaxDifficulty);
            return l.Ladder[rung] ? l.Ladder[rung] : l.World;
        }

        /// <summary>The worlds in leg order at <paramref name="difficulty"/> (the corridor's route indexes into this list).</summary>
        public List<CellConfigDataSO> Worlds(int difficulty)
        {
            var worlds = new List<CellConfigDataSO>(legs.Count);
            for (int i = 0; i < legs.Count; i++) worlds.Add(WorldFor(i, difficulty));
            return worlds;
        }
    }
}
