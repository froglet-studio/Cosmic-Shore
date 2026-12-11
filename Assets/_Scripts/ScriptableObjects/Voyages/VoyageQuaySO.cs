using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The words of the Milestone 2 quay (Frogma Rev 134 Board B, kept in Rev 138 Board; Docs/MENU_REDESIGN_B.md section
    /// 231) and of the pilots' moods (<see cref="PilotMood"/>): the giver's ask, "Your crew says", the squad fit, Take the
    /// job, See every class, and each mood's name, line and reason. Every word is a field a person can edit or blank here
    /// (<c>Resources/Voyages/VoyageQuay</c>, made by <c>Tools/Build/author_voyage_archetypes.py</c>).
    /// </summary>
    [CreateAssetMenu(fileName = "VoyageQuay", menuName = "ScriptableObjects/Voyages/Voyage Quay")]
    public class VoyageQuaySO : ScriptableObject
    {
        /// <summary>Where the shipped words live, under Resources.</summary>
        public const string ResourcePath = "Voyages/VoyageQuay";

        static VoyageQuaySO s_loaded;

        /// <summary>The shipped words (<c>Resources/Voyages/VoyageQuay</c>), or null when the asset is missing.</summary>
        public static VoyageQuaySO Load()
        {
            if (!s_loaded) s_loaded = Resources.Load<VoyageQuaySO>(ResourcePath);
            return s_loaded;
        }

        [Header("The quay")]
        [Tooltip("Over the jobs: where the Ark is docked. Tokens {place} and {count}. Blank: no line.")]
        public string Docked = "Docked at {place}.  {count} jobs on the quay.";
        [Tooltip("The chart's label, top left.")]
        public string OnTheChart = "ON THE CHART";
        [Tooltip("Under the chart: the voyage's length and its difficulty (1-9). Tokens {cells}, {difficulty} and {danger}.")]
        public string ChartFoot = "{cells} cells  ·  Difficulty {difficulty}";

        [Header("Voyage types (a card's kind; a type is never a voyage's name)")]
        public string KindSalvage = "Salvage";
        public string KindEscort = "Escort the Ark";
        public string KindBounty = "Bounty";
        public string KindHold = "Hold the Core";
        [Tooltip("The Lamplighter's strip path (Shombith, 2026-12-08: Salvage or Piracy); its mend path is Salvage.")]
        public string KindPiracy = "Piracy";

        [Header("The sea's danger by difficulty (1-2, 3-4, 5-7, 8-9)")]
        public string DangerCalm = "Calm";
        public string DangerRough = "Rough";
        public string DangerHostile = "Hostile";
        public string DangerDeadly = "Deadly";

        [Header("The voyage briefing (Frogma Rev 152 B): its stops and what the sea holds at each difficulty")]
        [Tooltip("Steps the map back a stop.")]
        public string BriefPrevious = "PREVIOUS STOP";
        [Tooltip("The pad key drawn before Previous stop.")]
        public string BriefPreviousKey = "LB";
        [Tooltip("Flies the map on to the next stop.")]
        public string BriefNext = "NEXT STOP";
        [Tooltip("The pad key drawn after Next stop.")]
        public string BriefNextKey = "RB";
        [Tooltip("Over the pilot's words at a stop. Tokens {pilot} and {place}.")]
        public string BriefSays = "{pilot}  ·  {place}";
        [Tooltip("The pilot's words at a stop (the place's own line). Token {say}.")]
        public string BriefSay = "\u201c{say}\u201d";
        [Tooltip("Under the difficulty's 1-3: its section.")]
        public string SectionCalm = "CALM";
        [Tooltip("Under the difficulty's 4-6: its section.")]
        public string SectionRough = "ROUGH";
        [Tooltip("Under the difficulty's 7-9: its section.")]
        public string SectionDeadly = "DEADLY";
        [Tooltip("Over what the sea holds at the picked difficulty. Tokens {difficulty} and {section}.")]
        public string MeetsHead = "IN THE HYPERSEA AT {difficulty}  ·  {section}";
        [Tooltip("What every difficulty meets. Blank: no line.")]
        public string MeetCalm = "Calm water, herds grazing";
        [Tooltip("What Rough and Deadly add: predator packs at a stop on the way. Token {place}.")]
        public string MeetPacks = "Hunting packs in {place}";
        [Tooltip("What Deadly adds: a rival crew's Ark bound for the same place. Tokens {rival} and {place}.")]
        public string MeetRival = "A rival Ark, the {rival}, bound for {place} too";
        [Tooltip("The pilot's warning at Rough, under their words at every stop. Token {place}. Blank: no warning.")]
        public string WarnRough = "\u201cPacks hunt {place} at this depth. Keep the Ark moving.\u201d";
        [Tooltip("The pilot's warning at Deadly. Tokens {rival} and {place}. Blank: no warning.")]
        public string WarnDeadly = "\u201cBeware: other businesses sail this sea. The {rival} wants {place} too.\u201d";
        [Tooltip("Beside the packs on the map.")]
        public string MarkPacks = "HUNTING PACK";
        [Tooltip("Beside the rival Ark on the map. Token {rival}.")]
        public string MarkRival = "{rival}  ·  RIVAL ARK";

        [Header("The giver's ask")]
        [Tooltip("Over the giver's words. Tokens {kind}, {giver} and {faction}.")]
        public string AskLabel = "{giver}  ·  {faction}";
        [Tooltip("The giver's words. Token {say}.")]
        public string AskQuote = "\"{say}\"";
        [Tooltip("Before the archetypes the voyage asks for.")]
        public string BringMe = "BRING ME";
        [Tooltip("Over the squad column at the right of the asks (Frogma Rev 146 A).")]
        public string YourSquad = "YOUR SQUAD";
        [Tooltip("An asked seat your squad meets fully: the vessel. Token {vessel}.")]
        public string SquadFull = "{vessel}";
        [Tooltip("An asked seat your squad meets by half (its secondary or tertiary archetype). Token {vessel}.")]
        public string SquadHalf = "{vessel}, half";
        [Tooltip("An asked seat no vessel in your squad meets: the vessels that lead with the archetype, the ones in your " +
                 "hangar first. Token {vessels}.")]
        public string SquadNone = "Not in your squad: {vessels}";
        [Tooltip("An asked seat no vessel of the fleet has as primary yet.")]
        public string SquadNoneNobody = "No vessel has it as primary yet";
        [Tooltip("Between the vessel names in the empty seat's list.")]
        public string SquadNoneJoin = ", ";
        [Tooltip("How many vessel names the empty seat lists at most.")]
        public int SquadNoneMax = 3;
        [Tooltip("On a job card that asks for no archetype (the Crystal Run).")]
        public string AsksNone = "Asks for no one";

        [Header("Your crew")]
        [Tooltip("Over the crew's answers.")]
        public string CrewSays = "YOUR CREW SAYS";
        [Tooltip("A crew member's answer. Token {say}.")]
        public string CrewQuote = "\"{say}\"";

        [Header("The foot")]
        [Tooltip("Beside the fit meter. Token {fit}.")]
        public string Fit = "Squad fit {fit} of 3";
        [Tooltip("Under the chart: the voyage's length. Token {cells}.")]
        public string Cells = "{cells} cells";
        [Tooltip("The call to action: the picked job goes to Your Ark.")]
        public string TakeJob = "TAKE THE JOB";
        [Tooltip("The keycap on Take the job.")]
        public string TakeJobKey = "A";
        [Tooltip("Beside Take the job, in Ruby: sets sail at once with the Ark's active squad exactly as Your Ark built it, "
            + "skipping the seat picking. Token {squad} (the squad's name). Blank hides the button.")]
        public string FlyWithSquad = "FLY WITH {squad}";
        [Tooltip("The keycap on Fly with squad.")]
        public string FlyWithSquadKey = "X";
        [Tooltip("Opens Vessels to browse every archetype.")]
        public string SeeClasses = "SEE EVERY ARCHETYPE";
        [Tooltip("The keycap on See every archetype.")]
        public string SeeClassesKey = "Y";

        [Header("The full screen")]
        [Tooltip("Over the givers down the right. Token {place}.")]
        public string WorkAt = "WORK AT {place}";
        [Tooltip("Hides the givers' column.")]
        public string Hide = "HIDE";
        [Tooltip("Shows the givers' column again.")]
        public string Show = "SHOW";
        [Tooltip("A giver's row: its kind and the giver's faction. Tokens {kind}, {giver} and {faction}.")]
        public string GiverKicker = "{kind}  ·  {faction}";
        [Tooltip("A giver's row, after the archetypes. Tokens {place} and {danger}.")]
        public string GiverMeta = "{place}  ·  {danger}";
        [Tooltip("The picked job's card at the foot, over its name. Tokens {kind} and {giver}.")]
        public string FullKicker = "{kind}  ·  {giver}";
        [Tooltip("The picked job's card, under its name. Tokens {from}, {to} and {cells}.")]
        public string FullRoute = "{from} to {to}  ·  {cells} cells";
        [Tooltip("Before the archetypes the picked job asks for.")]
        public string Wants = "WANTS";
        [Tooltip("A rival crew on the map: its name, then this. Token {to}.")]
        public string RivalBound = "Also bound for {to}";
        [Tooltip("A wreck next door on the map.")]
        public string Wreck = "Wreck";
        [Tooltip("A bloom on the map.")]
        public string Bloom = "Bloom";

        [Header("Moods")]
        public string MoodKeen = "Keen";
        public string MoodSteady = "Steady";
        public string MoodReluctant = "Reluctant";
        public string MoodRefuses = "Refuses";
        [Tooltip("What a Keen pilot says on the quay.")]
        public string SayKeen = "Say no more. I'm in.";
        [Tooltip("What a Steady pilot says on the quay.")]
        public string SaySteady = "Work is work.";
        [Tooltip("What a Reluctant pilot says on the quay.")]
        public string SayReluctant = "Not our kind of job. If we must.";
        [Tooltip("What a pilot who refuses says on the quay.")]
        public string SayRefuses = "Not this one. Find someone else.";
        [Tooltip("Why, under a seat's mood on Your Ark (Keen).")]
        public string WhyKeen = "Their faction wants this work";
        [Tooltip("Why, under a seat's mood on Your Ark (Steady).")]
        public string WhySteady = "Pay is pay";
        [Tooltip("Why, under a seat's mood on Your Ark (Reluctant).")]
        public string WhyReluctant = "Not their faction's kind of work";
        [Tooltip("Why, under a seat's mood on Your Ark (Refuses).")]
        public string WhyRefuses = "Against their faction's ethos";
        [Tooltip("Beside a held Set sail while a seat refuses. Token {pilot}.")]
        public string RefusesBlock = "{pilot} refuses this voyage";

        [Header("Your Ark")]
        [Tooltip("Over the archetypes the job asks for, top right of Your Ark.")]
        public string Wanted = "ASKS FOR";
        [Tooltip("Beside the danger meter under the job's name: the sea. Token {danger}.")]
        public string ArkSea = "{danger} sea";
        [Tooltip("Beside the nine-segment difficulty meter under the job's name. Token {difficulty} (1-9).")]
        public string ArkDifficulty = "Difficulty {difficulty}";
        [Tooltip("The chip over a seat's hull: the asked archetype the vessel fills. Token {archetype}.")]
        public string Fills = "Fills {archetype}";
        [Tooltip("After Fills when the vessel meets the seat by half. Token {rank} (Second or Third below: secondary or tertiary).")]
        public string FillsHalf = "half: its {rank}";
        [Tooltip("The chip over a seat's hull when the vessel fills no asked seat. Blank: no chip.")]
        public string FillsNone = "Fills no seat asked";
        [Tooltip("{rank} for a vessel's secondary archetype.")]
        public string Second = "secondary";
        [Tooltip("{rank} for a vessel's tertiary archetype.")]
        public string Third = "tertiary";
        [Tooltip("Between a vessel's archetypes beside its name.")]
        public string ArchetypeJoin = "  ·  ";
        [Tooltip("After the sea under the job's name. Tokens {cells}, {giver}.")]
        public string ArkFor = "{cells} cells  ·  for {giver}";
        [Tooltip("Left of Set sail: what the job pays. Token {pay}.")]
        public string ArkPay = "Pay {pay}";

        [Header("Your Ark: the line-up fit and the crew's swap (Rev 151 D)")]
        [Tooltip("The fit bar's label over the seats. Blank: no label.")]
        public string LineUpFit = "LINE-UP FIT";
        [Tooltip("The fit beside its label. Token {fit} (0 to 3, in halves).")]
        public string LineUpFitValue = "{fit} / 3";
        [Tooltip("What the fit adds to the pay, after the fit. Token {percent}. Blank: no line.")]
        public string LineUpFitPay = "+{percent}% pay";
        [Tooltip("At the fit bar's right: how a seat is met. Blank: no line.")]
        public string LineUpFitHow = "A primary fills a seat, a secondary half";
        [Tooltip("The label in a seat's pilot box. Tokens {pilot}, {seat}.")]
        public string SeatSays = "{pilot}  ·  {seat}";
        [Tooltip("{seat} in the pilot box of your own seat.")]
        public string SeatYou = "You";
        [Tooltip("{seat} in the pilot box of another seat. Token {n} (1 to 3).")]
        public string SeatNumber = "Seat {n}";
        [Tooltip("What the pilot of the seat the crew would change says. Tokens {old}, {vessel}, {archetype}.")]
        public string SwapSay = "A {old} won't fill the {archetype} seat. Give me the {vessel} and I'll take it.";
        [Tooltip("What that pilot says once the swap is made. Tokens {vessel}, {archetype}.")]
        public string SwapTaken = "{vessel} it is. I'll hold the {archetype} seat.";
        [Tooltip("What that pilot says when you keep their vessel. Token {vessel}.")]
        public string SwapKept = "{vessel} it is, then. I'll do what I can.";
        [Tooltip("On the ghost card under the vessel: the seat it fills and the fit it adds. Tokens {archetype}, {gain}.")]
        public string SwapGain = "{archetype}  ·  +{gain}";
        [Tooltip("On the ghost card: press it to swap.")]
        public string SwapIn = "Swap in";
        [Tooltip("Under the ghost card: keep the seat as it is.")]
        public string SwapKeep = "KEEP";
        [Tooltip("Where the ghost card stood, once swapped: put the seat back.")]
        public string SwapUndo = "UNDO SWAP";

        [Header("Pilots")]
        [Tooltip("Over the pilots list. Tokens {seat}, {voyage}.")]
        public string PilotsKicker = "{seat}  ·  PILOT FOR {voyage}";
        [Tooltip("The pilots page's heading. Token {vessel}.")]
        public string PilotsHeading = "Who flies the {vessel}";
        [Tooltip("Under a pilot's name in the list. Tokens {faction}, {why}.")]
        public string PilotsRowMeta = "{faction}  ·  {why}";
        [Tooltip("The call to action: the picked pilot takes the seat.")]
        public string TakeSeat = "TAKE THE SEAT";
        [Tooltip("The keycap on Take the seat.")]
        public string TakeSeatKey = "A";

        /// <summary>The kind of a voyage type (a job template id, or escort); null for a job of no Milestone 2 type.</summary>
        public string KindOf(string type) => type switch
        {
            "job.salvage.drift" => KindSalvage,
            NamedVoyage.EscortType => KindEscort,
            "job.bounty.crew" => KindBounty,
            "job.defence.aid" => KindHold,
            VoyageLamplighter.MendJobId => KindSalvage,
            VoyageLamplighter.StripJobId => KindPiracy,
            _ => null,
        };

        /// <summary>The briefing's section of <paramref name="difficulty"/> (1-9): 0 Calm (1-3), 1 Rough (4-6), 2 Deadly
        /// (7-9). Rough brings hunting packs, Deadly a rival Ark as well (Shombith, 2026-11-29, Frogma Rev 152 B).</summary>
        public static int Section(int difficulty) => (VoyageDifficulty.Clamp(difficulty) - 1) / 3;

        /// <summary>The name of briefing section <paramref name="section"/> (<see cref="Section"/>).</summary>
        public string SectionName(int section) => section <= 0 ? SectionCalm : section == 1 ? SectionRough : SectionDeadly;

        /// <summary>How dangerous the sea is at <paramref name="difficulty"/> (1-9), 1 (calm) to 4 (deadly).</summary>
        public static int DangerLevel(int difficulty) => difficulty <= 2 ? 1 : difficulty <= 4 ? 2 : difficulty <= 7 ? 3 : 4;

        /// <summary>{rank}: the word for a vessel's archetype at <paramref name="rank"/> (1 second, 2 third), or empty.</summary>
        public string Rank(int rank) => rank == 1 ? Second : rank == 2 ? Third : string.Empty;

        /// <summary>The sea's danger at <paramref name="difficulty"/>, in words.</summary>
        public string Danger(int difficulty) => DangerLevel(difficulty) switch
        {
            1 => DangerCalm,
            2 => DangerRough,
            3 => DangerHostile,
            _ => DangerDeadly,
        };

        public string MoodName(PilotMood m) => m switch
        {
            PilotMood.Keen => MoodKeen,
            PilotMood.Steady => MoodSteady,
            PilotMood.Reluctant => MoodReluctant,
            PilotMood.Refuses => MoodRefuses,
            _ => string.Empty,
        };

        public string Say(PilotMood m) => m switch
        {
            PilotMood.Keen => SayKeen,
            PilotMood.Steady => SaySteady,
            PilotMood.Reluctant => SayReluctant,
            PilotMood.Refuses => SayRefuses,
            _ => string.Empty,
        };

        public string Why(PilotMood m) => m switch
        {
            PilotMood.Keen => WhyKeen,
            PilotMood.Steady => WhySteady,
            PilotMood.Reluctant => WhyReluctant,
            PilotMood.Refuses => WhyRefuses,
            _ => string.Empty,
        };
    }
}
