using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The voyage slice's content (Docs/Voyages/SLICE.md §3): the HyperSea map, the crew's people, the jobs, the events
    /// that chain them, the seed news, the worlds each location is, and every line the voyage shows. One shipped asset
    /// under Resources (<see cref="Load"/>), written from <c>Docs/Voyages/voyage_slice.json</c> by
    /// <c>Tools/Build/author_voyage_assets.py</c>; the cell pool is the one hand-authored field (the generator leaves it
    /// as it finds it).
    /// </summary>
    [CreateAssetMenu(fileName = "VoyageContent", menuName = "ScriptableObjects/Voyages/Voyage Content")]
    public class VoyageContentSO : ScriptableObject
    {
        public const string ResourcePath = "Voyages/VoyageContent";

        [Tooltip("The map, crew, jobs, events and seed news. Written by Tools/Build/author_voyage_assets.py from " +
                 "Docs/Voyages/voyage_slice.json; edit the JSON and re-run it, or edit here and port the change back.")]
        [SerializeField] VoyageContent content = new();

        [Header("Worlds")]
        [Tooltip("The worlds a location's Cell index and a lane's open-sea cells draw from (index modulo the count). " +
                 "Empty = the host cell's own worlds, the same ones the Arkway flies.")]
        [SerializeField] List<CellConfigDataSO> cellPool = new();

        [Header("Lines (tokens: {to} {from} {about} {pilot} {count} {seconds})")]
        [SerializeField] VoyageLines lines = new();

        public VoyageContent Content => content;
        public IReadOnlyList<CellConfigDataSO> CellPool => cellPool;
        public VoyageLines Lines => lines;

        static VoyageContentSO _loaded;

        /// <summary>The shipped content, or null when the asset is missing (the voyage then refuses to start, loudly).</summary>
        public static VoyageContentSO Load()
        {
            if (!_loaded) _loaded = Resources.Load<VoyageContentSO>(ResourcePath);
            return _loaded;
        }
    }

    /// <summary>Every line the voyage HUD and its stations show. An empty line shows nothing.</summary>
    [System.Serializable]
    public partial class VoyageLines
    {
        [Tooltip("The harbour toy's label and the build veil's.")]
        public string VoyageName = "VOYAGE";
        [Tooltip("Banner when the Ark sets sail.")]
        public string Depart = "BOUND FOR {to}";
        [Tooltip("Banner on arrival.")]
        public string Arrived = "ARRIVED AT {to}";
        [Tooltip("Banner at a vault field.")]
        public string Vaults = "VAULTS AHEAD: CRACK ONE, GRAB ITS ARTIFACT, STOW IT AT THE ARK";
        [Tooltip("Banner where a wreck lies.")]
        public string Wreck = "A WRECK: GRAB WHAT FLOATS WITH RB AND STOW IT AT THE ARK";
        [Tooltip("Banner at a core to hold.")]
        public string Hold = "HOLD {to}: STAY WITH THE ARK";
        [Tooltip("The hold's countdown.")]
        public string HoldProgress = "HOLDING {to}: {seconds}";
        [Tooltip("Banner when the job's work is done.")]
        public string Done = "JOB DONE";
        [Tooltip("Banner when a job is left undone.")]
        public string Failed = "JOB LEFT UNDONE";
        [Tooltip("Banner when a voyage is left at sea after a world was reached: it waits as a chapter (P13). Empty shows nothing.")]
        public string WaypointSaved = "THE VOYAGE WAITS: PICK IT UP FROM THE HARBOUR";
        [Tooltip("Banner when a waiting voyage is picked up. Tokens: {to}. Empty shows nothing.")]
        public string WaypointResumed = "VOYAGE RESUMED: ON TO {to}";
        [Tooltip("Banner when something is stowed aboard.")]
        public string Stowed = "STOWED ABOARD";
        [Tooltip("Banner on docking at home.")]
        public string Extracted = "DOCKED AT {to}: {count} FOUND ARTIFACTS ARE YOURS";
        [Tooltip("Banner when the Ark falls.")]
        public string ArkLost = "THE ARK IS LOST";
        [Tooltip("The Voyage window's card when no seated pilot has work here.")]
        public string NoWork = "No pilot has work here. Seat other pilots, or sail on.";
        [Tooltip("A friend's banner while the host's board decides the next job.")]
        public string Following = "SAILING WITH YOUR HOST: THEY PICK THE NEXT JOB";
        [Tooltip("A friend's banner when their own Ark falls while the host's sails on: they rejoin the host's next leg.")]
        public string FollowerArkLost = "YOUR ARK FELL. FLY WITH YOUR HOST: YOU REJOIN THEIR NEXT LEG";
        [Tooltip("A friend's banner when their own Ark falls in an escort: the host's outcome is everyone's.")]
        public string EscortHoldFallen = "YOUR ARK IS DOWN: YOUR HOST'S ARK DECIDES THE ESCORT";
        [Tooltip("A friend's banner when their own Ark clears the escort's last world before the host's.")]
        public string EscortHoldThrough = "THROUGH: WAITING FOR YOUR HOST'S ARK";
        [Tooltip("A friend pressed the HUD's exit: only the host ends the voyage, and the party returns with them.")]
        public string GuestStays = "YOUR HOST LEADS THE VOYAGE: YOU RETURN WITH THEM";
        [Tooltip("Banner after a job's work is done or left undone: where the next voyage is chosen.")]
        public string ChooseNext = "LEAVE FREESTYLE TO CHOOSE YOUR NEXT VOYAGE";

        [Header("The stops the depth pass added (Docs/Voyages/DEPTH.md section 4, section 10)")]
        [Tooltip("Banner at a lair: its creatures wear the other colour.")]
        public string Lair = "A LAIR: THE PREDATORS HERE WEAR ANOTHER COLOUR";
        [Tooltip("Banner at the thieves' hoard.")]
        public string Hoard = "THE THIEVES' HOARD: CRACK A SHELL, GRAB WHAT THEY STOLE, STOW IT";
        [Tooltip("Banner at a nursery.")]
        public string Nursery = "A NURSERY: THE HERDS FEED HERE";
        [Tooltip("Banner at a derelict.")]
        public string Derelict = "A DERELICT: STAND BY IT WITH THE ARK";
        [Tooltip("Banner at the pens.")]
        public string Pen = "THE PENS: RAZE THE MASS THAT HOLDS THE HERDS";
        [Tooltip("Banner at a shrine.")]
        public string Shrine = "A SHRINE: KEEP THE ARK AT THE BEACON";
        [Tooltip("Banner when the Kaiju lairs at the stop.")]
        public string KaijuHere = "THE LEVIATHAN LAIRS HERE";
        [Tooltip("Banner when the stop's world starts under the other colour.")]
        public string HostileWater = "THIS WATER IS HELD AGAINST YOU";
        [Tooltip("Banner when a rival crew stands at the stop: {rival} its name.")]
        public string RivalHere = "{rival} ARE HERE";
        [Tooltip("Banner when a racing rival opens a shell first: {rival}.")]
        public string RivalOpened = "{rival} OPENED A SHELL BEFORE YOU";
        [Tooltip("Banner when arriving put the place on the chart: {to}.")]
        public string Charted = "{to} IS ON YOUR CHART";
        [Tooltip("Banner when a relic comes aboard: {relic} its name.")]
        public string Relic = "{relic} IS ABOARD";
        [Tooltip("Banner when news aboard reached the port: {to}.")]
        public string Delivered = "NEWS DELIVERED AT {to}";
        [Tooltip("Banner on a convoy's arrival rule: {percent} the hull floor.")]
        public string Convoy = "KEEP THE HULL ABOVE {percent} PERCENT";
        [Tooltip("Progress lines per verb: {done} so far, {goal} the goal.")]
        public string ProgressStow = "STOWED {done} OF {goal}";
        public string ProgressHold = "HOLDING: {done} OF {goal} SECONDS";
        public string ProgressGather = "GATHERED {done} OF {goal} CRYSTALS";
        public string ProgressCull = "FELLED {done} OF {goal}";
        public string ProgressLay = "LAID {done} OF {goal} PRISMS";
        public string ProgressRaze = "RAZED {done} OF {goal}";
        public string ProgressObserve = "OBSERVED {done} OF {goal} SECONDS";
        public string ProgressMeet = "THEY ARE HERE: THE WARRANT IS SERVED";
        [Tooltip("A voyage card's eyebrow in the Voyage window: the course, and the pilot who brought the job.")]
        public string CardRoute = "{from} TO {to} - {pilot}";
        [Tooltip("The way home's card eyebrow in the Voyage window.")]
        public string CardHomeRoute = "{from} TO {to}";
        [Tooltip("The Voyage window's card for the job under way.")]
        public string CardUnderway = "UNDER WAY TO {to}";
        [Tooltip("A voyage card's course line on the galaxy map: {ly} light years sailed (and light takes as many years: " +
                 "{years}), {minutes} at a minute a cell, {sea} the thickest water crossed, {intensity} the course's I1-I4.")]
        public string CardCourse = "{ly} LY THROUGH {sea} - LIGHT TAKES {years} YEARS";
        [Tooltip("The sea's names, thinnest to thickest, for {sea}.")]
        public string SeaSpray = "SPRAY";
        public string SeaFroth = "FROTH";
        public string SeaWater = "WATER";
        public string SeaThick = "THICK WATER";
        public string SeaReef = "REEF";
        [Tooltip("A voyage card's chip that opens it to its brief, and closes it again.")]
        public string CardOpen = "Open";
        public string CardClose = "Close";
        [Tooltip("An open voyage card's brief. Tokens: {summary} the job, {to} and {place} the destination and its line, " +
                 "{squad} the seats, {role} the squad role it suits, {standing} how far the pilot's faction trusts the crew, " +
                 "{intensity} the course's I1-I4, {reward} the crystals it pays, {warnings} the world's warnings (CardWarnings), " +
                 "{pilot} and {story} who brought it. <br> breaks a line.")]
        [TextArea] public string CardDetails =
            "{summary}<br><br>{to}: {place}<br><br>SQUAD  {squad}<br>INTENSITY  I{intensity}<br>PAYS  {reward} CRYSTALS<br><br>{pilot}: {story}";
        [Tooltip("The way home's brief (the same tokens; it pays nothing itself).")]
        [TextArea] public string CardHomeDetails = "{summary}<br><br>SQUAD  {squad}<br>INTENSITY  I{intensity}";
        [Tooltip("The warnings block a brief's {warnings} becomes when a job has warnings (empty otherwise): {warnings} the lines joined.")]
        public string CardWarnings = "<br>{warnings}";
        [Tooltip("What stands between two warning lines.")]
        public string CardWarningSeparator = "<br>";
        [Tooltip("One seat of the squad in a brief's {squad}: {vessel} its hull, {pilot} its pilot.")]
        public string CardSquadSeat = "{vessel} ({pilot})";
        [Tooltip("What stands between two seats in {squad}.")]
        public string CardSquadSeparator = ", ";
        [Tooltip("Under the galaxy map when the player taps a place no job sails to: {name} the place, {blurb} its line.")]
        public string MapPlace = "{name} - {blurb}";
        [Tooltip("The caption on the map's edge view (the disk seen edge-on at true scale): {place} the place it is " +
                 "centred on, {height} that place's height (one of the three lines below).")]
        public string EdgeCaption = "EDGE ON, TRUE SCALE - DISK 1,000 LY - {place} {height}";
        [Tooltip("{height} above, below and on the midplane; {ly} the light years.")]
        public string EdgeAbove = "{ly} LY ABOVE THE MIDPLANE";
        public string EdgeBelow = "{ly} LY BELOW THE MIDPLANE";
        public string EdgeMidplane = "ON THE MIDPLANE";

        [Header("Galaxy map deep zoom (Docs/Voyages/VOYAGE_BOARD.md §4b)")]
        [Tooltip("The galaxy map's zoom ladder, widest to narrowest: each tier's name (a press dives to it) and its line in the readout.")]
        public string MapTierGalaxy = "GALAXY";
        public string MapTierArm = "ARM";
        public string MapTierSector = "SECTOR";
        public string MapTierRegion = "REGION";
        public string MapTierNeighbourhood = "NEIGHBOURHOOD";
        public string MapTierCell = "CELL";
        public string MapTierSystem = "SYSTEM";
        public string MapTierGalaxyWhat = "arms, bulge, the halo's globular clusters";
        public string MapTierArmWhat = "giant nurseries, the brightest supergiants";
        public string MapTierSectorWhat = "star clusters and the brightest stars";
        public string MapTierRegionWhat = "clusters, clouds and the stars you see by eye";
        public string MapTierNeighbourhoodWhat = "a slab of nearby stars around one height";
        public string MapTierCellWhat = "one 20 ly cell: membrane, cytoplasm, nucleus, and its stars";
        public string MapTierSystemWhat = "single star systems a few ly apart";
        [Tooltip("The ladder's dives: a press flies from wherever the map is down to Sol's star system, or Tumult's.")]
        public string MapDiveSol = "SOL";
        public string MapDiveTumult = "TUMULT";
        [Tooltip("The map's readout: {tier} and {what} the tier on show, {width} the view's width (MapLy), {slab} MapReadoutSlab from Neighbourhood down, else nothing.")]
        public string MapReadout = "{tier}: {what} - {width} across{slab}";
        [Tooltip("{thick} how far the slice reaches above and below (MapLy), {height} where it is centred (MapAbove, MapBelow or MapMidplane).")]
        public string MapReadoutSlab = " - a slice {thick} either side of {height}";
        [Tooltip("A distance on the map: {ly} the light years.")]
        public string MapLy = "{ly} ly";
        [Tooltip("A height on the map; {ly} is MapLy.")]
        public string MapAbove = "{ly} above the midplane";
        public string MapBelow = "{ly} below the midplane";
        public string MapMidplane = "on the midplane";
        [Tooltip("The card a tapped star, cluster or landmark opens on the map: {kind} what it is, {name}, {body} its line, {source} where it comes from, {where} its height and distances (MapWhere). <br> breaks a line.")]
        [TextArea] public string MapInspect = "<size=80%>{kind}</size><br><b>{name}</b><br>{body} <size=80%>[{source}]</size><br><size=80%>{where}</size>";
        [Tooltip("{height} MapAbove/MapBelow/MapMidplane, {sol} {tumult} {here} distances (MapLy), {time} MapMinutes or MapHours.")]
        public string MapWhere = "{height} - {sol} from Sol - {tumult} from Tumult - {here} from your squad, {time} by Ark in a straight line";
        public string MapMinutes = "{n} min";
        public string MapHours = "{n} h";
        [Tooltip("{kind} for a catalogue star, a model star, one of Tumult's named stars, and the two kinds of cluster (a landmark shows its own kind).")]
        public string MapKindStar = "Star";
        public string MapKindModelStar = "Star, from the galaxy model";
        public string MapKindTumultStar = "Star, as Tumult's crews chart it";
        public string MapKindGlobular = "Globular cluster";
        public string MapKindOpen = "Open cluster";
        [Tooltip("{name} for a catalogue star with no name, and a model star.")]
        public string MapUnnamedStar = "Unnamed star";
        public string MapUnchartedStar = "Uncharted star";
        [Tooltip("A star's {body}: {type} below, {light} MapLight, {mag} its absolute magnitude, {also} MapStarAlso when it has a designation besides its name.")]
        public string MapStarBody = "A {type}, {light} the Sun's light (absolute magnitude {mag}).{also}";
        public string MapStarAlso = " Also {desig}.";
        [Tooltip("How bright, against the Sun: {x} the multiple.")]
        public string MapLight = "{x}x";
        [Tooltip("A star's {type}, by its colour (O/B, B, A, F, G, K, M), and for the brightest red stars.")]
        public string MapTypeOB = "blue-white giant";
        public string MapTypeB = "blue-white star";
        public string MapTypeA = "white star";
        public string MapTypeF = "yellow-white star";
        public string MapTypeG = "yellow star like the Sun";
        public string MapTypeK = "orange star";
        public string MapTypeM = "red star";
        public string MapTypeRedSupergiant = "red supergiant";
        public string MapTypeGiant = "giant";
        [Tooltip("A globular cluster's {body}; {light} MapLight.")]
        public string MapGlobularBody = "A ball of hundreds of thousands of old stars orbiting through the halo, about {light} the Sun's light.";
        [Tooltip("An open cluster's {body}: {members} its stars, {age} MapOpenAge or nothing; MapOpenBodyYoung when its members are not counted.")]
        public string MapOpenBody = "{members} member stars{age}.";
        public string MapOpenBodyYoung = "A young star cluster{age}.";
        [Tooltip("{age} MapAgeBillion or MapAgeMillion; {n} the number.")]
        public string MapOpenAge = ", about {age} years old";
        public string MapAgeBillion = "{n} billion";
        public string MapAgeMillion = "{n} million";
        [Tooltip("{source} on the card: a catalogue's credit ({source}), the model, Tumult's names, a real or a proposed landmark.")]
        public string MapSourceCatalog = "S - {source}";
        public string MapSourceModel = "M - drawn from the galaxy model, not a catalog star";
        public string MapSourceTumult = "A - invented name; the star is drawn from the model";
        public string MapSourceReal = "S - real";
        public string MapSourceProposed = "A - proposed";

        [Header("Galaxy map: the cells")]
        [Tooltip("A cell's name on the map once it is big enough to name: {sea} its sea (SeaSpray...), {q} {r} its coordinates.")]
        public string MapCellLabel = "{sea} {q}, {r}";
        [Tooltip("The {kind} on a cell's card.")]
        public string MapKindCell = "Cell";
        [Tooltip("A cell's {name} on its card: {q} {r} its coordinates.")]
        public string MapCellName = "Cell {q}, {r}";
        [Tooltip("A cell's {body}: {sea} its sea, {density} its perceived density, {danger} 0-3, {berth} MapCellBerth or nothing.")]
        public string MapCellBody = "{sea}, {density} g/cc. Danger {danger} of 3. 20 ly across: an Ark crosses it in a minute.{berth}";
        [Tooltip("{berth} on a cell's card when a place is within its berth (3 cells): {place} its name.")]
        public string MapCellBerth = " Inside the berth of {place}.";
        [Tooltip("{source} on a cell's card.")]
        public string MapSourceCell = "M - the sea model at the cell's centre";

        [Header("Galaxy map: the cells in 3D (Docs/Voyages/VOYAGE_BOARD.md 4c)")]
        [Tooltip("The nucleus's tag inside the cell at the view's centre (once a cell is 200 px wide).")]
        public string MapCellNucleus = "Nucleus";
        [Tooltip("The nucleus's tag in the central cell, whose nucleus is Sgr A*.")]
        public string MapCellNucleusHeart = "Nucleus - Sgr A*, the Heart";
        [Tooltip("Under the nucleus's tag when the slice cuts the nucleus.")]
        public string MapCellNucleusBody = "6.5 ly across - omni regrows here";
        [Tooltip("Under the nucleus's tag when the slice passes under it: {ly} how far (MapLy).")]
        public string MapCellNucleusAbove = "{ly} above this slice - 6.5 ly across";
        [Tooltip("Under the nucleus's tag when the slice passes over it: {ly} how far (MapLy).")]
        public string MapCellNucleusBelow = "{ly} below this slice - 6.5 ly across";
        [Tooltip("The cytoplasm's tag.")]
        public string MapCellCytoplasm = "Cytoplasm";
        [Tooltip("Under the cytoplasm's tag: {sea} the cell's sea, {density} its perceived density.")]
        public string MapCellCytoplasmBody = "{sea}, {density} g/cc - flora and fauna live here";
        [Tooltip("The membrane's tag.")]
        public string MapCellMembrane = "Membrane";
        [Tooltip("The membrane's tag in the central cell.")]
        public string MapCellMembraneHeart = "Membrane - the circumnuclear disk";
        [Tooltip("Under the membrane's tag.")]
        public string MapCellMembraneBody = "14 faces - 20 ly across the square ones";
        [Tooltip("The edge view's caption once the map shows cells: {height} the slice's height (MapAbove, MapBelow or MapMidplane).")]
        public string EdgeCaptionCells = "THE CELLS CUT UPRIGHT ALONG THE MAP'S BOTTOM EDGE - DRAG THE GREEN BAR OR SCROLL HERE TO SLICE THE MAP AT ANOTHER HEIGHT - SLICED {height}";
        [Tooltip("The label on the slice bar's handle in the edge view.")]
        public string EdgeSlice = "SLICE";

        // The open voyage card (Rev 49 C, Docs/MENU_REDESIGN_B.md section 119): three levels, the voyage, its Ark crew, its story.
        [Tooltip("The open card's way back to the voyage cards (B).")]
        public string CardBack = "VOYAGES";
        [Tooltip("The open card's place among the voyages: {n} this one, {count} all of them.")]
        public string CardPager = "VOYAGE {n} OF {count}";
        [Tooltip("The open card's step to the previous voyage (D-pad left).")]
        public string CardPrevious = "<";
        [Tooltip("The open card's step to the next voyage (D-pad right).")]
        public string CardNext = ">";
        [Tooltip("The open card's first level, the voyage.")]
        public string CardLevelVoyage = "1 VOYAGE";
        [Tooltip("The open card's second level, the squad's twelve settings.")]
        public string CardLevelCrew = "2 ARK CREW";
        [Tooltip("The open card's third level, the story.")]
        public string CardLevelStory = "3 STORY";
        [Tooltip("The chip on the open card's course: {ly} light years.")]
        public string CardCourseChip = "YOUR COURSE - {ly} LY";
        [Tooltip("Who brought the voyage: {pilot} the crew member's name.")]
        public string CardFoundBy = "FOUND BY {pilot}";
        [Tooltip("Over the open card's title: {n} its number, {place} where it goes.")]
        public string CardKicker = "VOYAGE {n} - {place}";
        [Tooltip("Under the open card's course number.")]
        public string CardCourseLabel = "COURSE";
        [Tooltip("The open card's course number: {ly} light years.")]
        public string CardCourseValue = "{ly} ly";
        [Tooltip("Under the open card's sailing time.")]
        public string CardSailLabel = "SAIL";
        [Tooltip("The open card's sailing time: {minutes} minutes.")]
        public string CardSailValue = "{minutes} min";
        [Tooltip("Under the open card's intensity.")]
        public string CardIntensityLabel = "INTENSITY";
        [Tooltip("The open card's intensity: {intensity} 1-4.")]
        public string CardIntensityValue = "I{intensity}";
        [Tooltip("Between the course's two ends on the open card: {cells} 20 ly cells, {minutes} minutes.")]
        public string CardCells = "{cells} CELLS - {minutes} MIN";
        [Tooltip("Under the course's first end: where the Ark is.")]
        public string CardYourArk = "YOUR ARK";
        [Tooltip("Under the course's last end.")]
        public string CardDestination = "DESTINATION";
        [Tooltip("Over the squad's name on the open card.")]
        public string CardSquadLabel = "YOUR SQUAD";
        [Tooltip("Over the squads to pick from (the Ark's squads).")]
        public string CardPresetsLabel = "SQUAD PRESETS";
        [Tooltip("Where the squad presets stand when the player has made none.")]
        public string CardNoSquad = "Make a squad in the Ark to sail with it.";
        [Tooltip("Opens the open card's second level, the squad's settings.")]
        public string CardConfigure = "CONFIGURE THE SQUAD";
        [Tooltip("Sails the open voyage.")]
        public string CardSetSail = "SET SAIL";
        [Tooltip("Opens the open card's second level.")]
        public string CardCrew = "ARK CREW";
        [Tooltip("Opens the open card's third level.")]
        public string CardStory = "STORY";
        [Tooltip("Back to the open card's first level.")]
        public string CardVoyage = "VOYAGE";
        [Tooltip("Over the squad's name on the second level.")]
        public string CardCrewHead = "ARK CREW - THREE SEATS, FOUR SETTINGS EACH";
        [Tooltip("Under the squad's name on the second level.")]
        public string CardCrewNote = "Press a setting to change it. Save squad keeps the change.";
        [Tooltip("Under a joined squad's name on the second level: {owner} who made it.")]
        public string CardCrewJoined = "{owner}'s squad - only your own seat changes here.";
        [Tooltip("Saves the squad's settings.")]
        public string CardSaveSquad = "SAVE SQUAD";
        [Tooltip("Save squad's label once the squad is saved.")]
        public string CardSaved = "SAVED";
        [Tooltip("The first seat's name.")]
        public string CardSeatLeader = "LEADER";
        [Tooltip("The second seat's name.")]
        public string CardSeatRogueOne = "ROGUE ONE";
        [Tooltip("The third seat's name.")]
        public string CardSeatRogueTwo = "ROGUE TWO";
        [Tooltip("Who flies the player's own seat.")]
        public string CardSeatYou = "You";
        [Tooltip("Who flies an AI seat.")]
        public string CardSeatAi = "AI wingmate";
        [Tooltip("Who flies an open seat (a friend takes it).")]
        public string CardSeatOpen = "Open seat";
        [Tooltip("A seat's vessel setting.")]
        public string CardSettingVessel = "VESSEL";
        [Tooltip("A seat's pilot setting.")]
        public string CardSettingPilot = "PILOT";
        [Tooltip("A seat's element setting.")]
        public string CardSettingElement = "ELEMENT";
        [Tooltip("A seat's artifact setting.")]
        public string CardSettingArtifact = "ARTIFACT";
        [Tooltip("A seat that carries no artifact.")]
        public string CardNoArtifact = "No artifact";
        [Tooltip("The Charge element's name on a seat.")]
        public string ElementCharge = "Charge";
        [Tooltip("The Mass element's name on a seat.")]
        public string ElementMass = "Mass";
        [Tooltip("The Space element's name on a seat.")]
        public string ElementSpace = "Space";
        [Tooltip("The Time element's name on a seat.")]
        public string ElementTime = "Time";
        [Tooltip("Over the story's beats on the third level.")]
        public string CardStoryHead = "STORY";
        [Tooltip("Beside the story's head: the story can be skipped.")]
        public string CardStoryOptional = "OPTIONAL";
        [Tooltip("The story's beat about the news that brought the voyage.")]
        public string StoryNews = "THE NEWS";
        [Tooltip("The story's beat about where the voyage goes.")]
        public string StoryPlace = "THE PLACE";
        [Tooltip("The story's beat about the crew member who found it.")]
        public string StoryCrew = "WHO BROUGHT IT";
        [Tooltip("Under the crew beat: {pilot} the crew member's name.")]
        public string StoryCrewBy = "{pilot}";
        [Tooltip("The story's beat about the course.")]
        public string StoryWater = "THE WATER";
        [Tooltip("The water beat: {years} light's years, {to} the place, {minutes} the Ark's minutes.")]
        public string StoryWaterLine = "Light takes {years} years to reach {to}. You take {minutes} minutes.";
        [Tooltip("Under the water beat: {sea} the thickest water on the course.")]
        public string StoryWaterBy = "{sea} on the way";
        [Tooltip("The story's beat about the sea today: the job's warnings.")]
        public string StoryWorld = "THE SEA TODAY";
        [Tooltip("Under the sea beat: {warnings} the warnings, one line each.")]
        public string StoryWorldBy = "{warnings}";
        [Tooltip("The story's beat about the crew's own record.")]
        public string StoryLog = "YOUR LOG";
        [Tooltip("The log beat: {voyages} sailed, {extracted} finds brought home, {relics}, {charted} places charted, {arks} Arks lost, {kaiju} felled.")]
        public string StoryLogLine = "{voyages} voyages sailed, {extracted} finds brought home, {relics} relics, {charted} places charted, {arks} Arks lost.";
        [Tooltip("A voyage's row on the Voyages list (Rev 81 B5): its number and where it goes.")]
        public string BoardRowTitle = "{n}  {place}";
        [Tooltip("Under a row's place: the pilot who brought the voyage.")]
        public string BoardRowBy = "Brought by {pilot}";
        [Tooltip("Under a row's place: the voyage's three numbers.")]
        public string BoardRowMeta = "{ly} ly - {minutes} min - Intensity {intensity}";
        [Tooltip("Over the open voyage's distance, in the right panel.")]
        public string BoardDistanceLabel = "DISTANCE";
        [Tooltip("Over the open voyage's sailing time.")]
        public string BoardSailLabel = "SAIL";
        [Tooltip("Over the open voyage's intensity.")]
        public string BoardIntensityLabel = "INTENSITY";
        [Tooltip("The open voyage's intensity.")]
        public string BoardIntensityValue = "{intensity}";
        [Tooltip("Beside the squad chips over the seat cards.")]
        public string BoardSquadLabel = "SQUAD";
        [Tooltip("A squad chip for a squad the player joined.")]
        public string BoardSquadJoined = "{name} - {owner}'s";
        [Tooltip("A seat card's first line: who flies it and the pilot.")]
        public string BoardSeatWho = "{who} - {pilot}";
        [Tooltip("A seat card's second line on a seat the player may change.")]
        public string BoardSeatKit = "{element} - {artifact}";
        [Tooltip("A seat card's second line on a seat the player may not change.")]
        public string BoardSeatNotYours = "{owner}'s seat";
        [Tooltip("Over the seat editor (Rev 83 S2): the seat being changed.")]
        public string BoardEditorTitle = "{role} - {who} - {squad}";
        [Tooltip("Under the seat editor's pilot.")]
        public string BoardPilotLine = "Flies the {vessel} for {squad}";
        [Tooltip("Under a pilot in the editor's list who flies another seat now.")]
        public string BoardPilotSwaps = "Flies the {vessel} - swaps";
        [Tooltip("Under the pilot in the editor's list who flies this seat.")]
        public string BoardPilotFlying = "Flying";
        [Tooltip("Under the seat editor's element.")]
        public string BoardElementLine = "The element this seat flies with";
        [Tooltip("Under the seat editor's artifact when the seat carries none.")]
        public string BoardNoArtifactLine = "This seat carries no artifact";
        [Tooltip("The seat editor's close button.")]
        public string BoardDone = "DONE";
        [Tooltip("The Set sail button while the voyage is out.")]
        public string BoardUnderway = "UNDER WAY";
        [Tooltip("The keycap before Set sail (empty: none).")]
        public string BoardSailKey = "A";
        [Tooltip("The keycap before the seat editor's Done (empty: none).")]
        public string BoardDoneKey = "B";
        [Tooltip("Over the open voyage's name on the Voyages tab: which voyage it is and who brought it.")]
        public string BoardKicker = "Voyage {n} of {count} - brought by {pilot}";
        [Tooltip("Over the open voyage's name when nobody brought it.")]
        public string BoardKickerAlone = "Voyage {n} of {count}";
        [Tooltip("Under the open voyage's name: its three numbers on one line.")]
        public string BoardStats = "{distance}   -   {sail}   -   Intensity {intensity}";
        [Tooltip("A stepper's step back (a seat's vessel, pilot, element or artifact).")]
        public string BoardStepBack = "<";
        [Tooltip("A stepper's step on.")]
        public string BoardStepOn = ">";
        [Tooltip("The voyage screen's zoom-in step over the map.")]
        public string BoardZoomIn = "+";
        [Tooltip("The voyage screen's zoom-out step over the map.")]
        public string BoardZoomOut = "-";
        [Tooltip("The voyage screen's button that opens the squad screen.")]
        public string BoardConfigure = "CONFIGURE SQUAD";
        [Tooltip("The pad key drawn before Configure squad.")]
        public string BoardConfigureKey = "X";
        [Tooltip("The squad screen's way back to the voyage screen.")]
        public string BoardBack = "VOYAGES";
        [Tooltip("The pad key drawn before the squad screen's way back.")]
        public string BoardBackKey = "B";
        [Tooltip("The squad screen's button that keeps the squad as a new squad.")]
        public string BoardSavePreset = "SAVE AS PRESET";
        [Tooltip("The pad key drawn before Save as preset.")]
        public string BoardSavePresetKey = "Y";
        [Tooltip("The squad screen's note at its foot: what changing your own vessel also changes.")]
        public string BoardHangarNote = "A vessel brings the pilot you keep for it in the Hangar.";
        [Tooltip("Who flies a squad, under its name on the voyage screen: {leader}, {one} and {two} are the three seats.")]
        public string BoardPresetWho = "{leader}, {one}, {two}";
        [Tooltip("Under a pilot who flies another seat of the squad: taking them swaps the two; {vessel} is the vessel they leave.")]
        public string BoardSwapsWith = "Swaps with {vessel}";
        [Tooltip("A chip on a table's left (a saga part, a quest): its number and name.")]
        public string SlabChip = "{n}  {name}";
        [Tooltip("Under a saga part's chip.")]
        public string SlabSagaPart = "Part {n} of {count}";
        [Tooltip("Over the picked saga part's name.")]
        public string SlabSagaKicker = "Saga - part {n} of {count}";
        [Tooltip("Over a form's station on the Saga table's front face.")]
        public string SlabSagaForm = "Form {n}";
        [Tooltip("Over the episode's name on the Quests table.")]
        public string SlabQuestsKicker = "Episode 1";
        [Tooltip("The episode's name over the Quests table.")]
        public string SlabQuestsName = "The Hypersea";
        [Tooltip("Under the episode's name: how many quests are claimed.")]
        public string SlabQuestsProgress = "{claimed} of {total} claimed";
        [Tooltip("Over the picked quest in the Quests table's right column.")]
        public string SlabQuestKicker = "Quest {n} of {count}";
        [Tooltip("A quest that is claimed.")]
        public string SlabQuestClaimed = "Claimed";
        [Tooltip("A quest that is done and waits to be claimed.")]
        public string SlabQuestReady = "Done - claim it";
        [Tooltip("The quest to play next.")]
        public string SlabQuestNext = "Next to play";
        [Tooltip("A locked quest: the quest it opens after.")]
        public string SlabQuestLocked = "After {name}";
        [Tooltip("The Quests table's button on a quest that is done.")]
        public string SlabQuestClaim = "CLAIM";
        [Tooltip("The Quests table's button on the quest to play next.")]
        public string SlabQuestPlay = "PLAY QUEST";
        [Tooltip("Over the next episode's name on the Episodes table.")]
        public string SlabEpisodesKicker = "Episodes";
        [Tooltip("The next episode's name.")]
        public string SlabEpisodesName = "Episode 2";
        [Tooltip("Under the next episode's name.")]
        public string SlabEpisodesSoon = "Coming soon";
        [Tooltip("The Episodes table's one line.")]
        public string SlabEpisodesLine = "Voyages and the Saga are open now.";
        [Tooltip("On the Episodes table's front face.")]
        public string SlabEpisodesFace = "New episodes arrive here";
        [Tooltip("The Episodes table's button back to the Voyages tab.")]
        public string SlabEpisodesBack = "BACK TO VOYAGES";
        [Tooltip("The keycap before the Episodes table's button (empty: none).")]
        public string SlabEpisodesBackKey = "LB";
        [Tooltip("Over the saga's name on the Saga table while the saga is locked.")]
        public string SlabSagaLockedKicker = "Saga";
        [Tooltip("The locked Saga table's one line.")]
        public string SlabSagaLockedLine = "Voyages are open now.";
        [Tooltip("On the locked Saga table's front face.")]
        public string SlabSagaLockedFace = "The saga opens here";

        // The Quests window (Docs/MENU_REDESIGN_B.md sections 208 and 200, Rev 107 D).
        [Tooltip("The Quests window's title, top left.")]
        public string QuestsTitle = "Quests";
        [Tooltip("The Quests window's way back to Home.")]
        public string QuestsBack = "BACK";
        [Tooltip("The keycap before the way back (empty: none).")]
        public string QuestsBackKey = "B";
        [Tooltip("A quest whose goals are done and whose reward waits.")]
        public string QuestsReady = "Ready to claim";
        [Tooltip("A quest being played: {done} goals of {total}.")]
        public string QuestsOpen = "{done} of {total} goals";
        [Tooltip("Under a quest's first goal: what reaching it opens.")]
        public string QuestsTier3 = "Opens Intensity 3";
        [Tooltip("Under a quest's second goal: what reaching it opens.")]
        public string QuestsTier4 = "Opens Intensity 4";
        [Tooltip("Under the goal of a quest that opens a feature, not a game ({name} is the quest's).")]
        public string QuestsTierFeature = "Opens the {name}";
        [Tooltip("Beside a goal that is done.")]
        public string QuestsGoalDone = "Done";
        [Tooltip("Beside the goal being played for.")]
        public string QuestsGoalNext = "Next";
        [Tooltip("The last step of every quest.")]
        public string QuestsClaimStep = "Claim";
        [Tooltip("Under the claim step: the colour set it gives.")]
        public string QuestsClaimUnlocks = "Unlocks {reward}";
        [Tooltip("Beside the claim step when it can be pressed.")]
        public string QuestsClaimReady = "Ready";
        [Tooltip("Over the reward while it is not the player's.")]
        public string QuestsRewardKicker = "Reward";
        [Tooltip("Over the reward once the quest is claimed.")]
        public string QuestsRewardKickerYours = "Your colour set";
        [Tooltip("Under the reward's name.")]
        public string QuestsRewardKind = "Colour set";
        [Tooltip("Under the reward once the quest is claimed.")]
        public string QuestsRewardYours = "Yours. Wear it from the Profile.";
        [Tooltip("Under the reward when the quest is ready to claim.")]
        public string QuestsRewardReady = "Claim to unlock it";
        [Tooltip("Under the reward while the quest is still being played or locked.")]
        public string QuestsRewardLater = "Unlocked by this quest";
        [Tooltip("Under the reward's Jade prism.")]
        public string QuestsDomainJade = "Jade";
        [Tooltip("Under the reward's Ruby prism.")]
        public string QuestsDomainRuby = "Ruby";
        [Tooltip("Under the reward's Gold prism.")]
        public string QuestsDomainGold = "Gold";
        [Tooltip("Under the reward's Blue prism.")]
        public string QuestsDomainBlue = "Blue";
        [Tooltip("Over what else claiming the quest opens.")]
        public string QuestsAlsoOpens = "Claim also opens";
        [Tooltip("Over what claiming the quest opened, once claimed.")]
        public string QuestsOpened = "Opened";
        [Tooltip("Over Play quest: where the button takes the player.")]
        public string QuestsPlayNote = "Play {name} in the Arcade";
        [Tooltip("Over the saga's name on its locked card at the foot of the Voyages page (Frogma Rev 103 A).")]
        public string StripSagaKicker = "Saga";
        [Tooltip("The saga's name on its locked card at the foot of the Voyages page.")]
        public string StripSagaName = "Tandava and The Severing";
        [Tooltip("Over the episode's name on its locked card at the foot of the Voyages page.")]
        public string StripEpisodesKicker = "Episodes";
        [Tooltip("The next episode's name on its locked card at the foot of the Voyages page.")]
        public string StripEpisodesName = "Episode 2";
        [Tooltip("Under a locked card's name at the foot of the Voyages page.")]
        public string StripSoon = "Coming soon";
        [Tooltip("Under a locked card's name once it is pressed: it opens nothing.")]
        public string StripNotOpen = "Not open yet. Voyages are open now.";
        [Tooltip("The Voyages page's first step in the header: the HyperSea table and your crew's voyages.")]
        public string StepSea = "01  THE HYPERSEA";
        [Tooltip("The second step in the header: the voyage opened.")]
        public string StepVoyage = "02  THE VOYAGE";
        [Tooltip("The third step in the header: your lobby or a squad, then Set sail.")]
        public string StepArk = "03  YOUR ARK";
        [Tooltip("The header's way back a step (the voyage and Ark pages).")]
        public string PageBack = "BACK";
        [Tooltip("The pad key drawn before Back.")]
        public string PageBackKey = "B";
        [Tooltip("Opens the HyperSea table as a full-screen map.")]
        public string SeaFullScreen = "FULL SCREEN";
        [Tooltip("Takes the full-screen map back to the table.")]
        public string SeaFullScreenBack = "BACK FROM FULL SCREEN";
        [Tooltip("Slides your crew's voyages out beside their portraits.")]
        public string SeaCrew = "CREW";
        [Tooltip("Slides your crew's voyages away again.")]
        public string SeaCrewHide = "HIDE";
        [Tooltip("Beside a zoom tier: how wide the view is there; {ly} is the width.")]
        public string SeaTierWidth = "{ly} ly";
        [Tooltip("The picked voyage's call to action: opens the voyage page.")]
        public string SeaOpenVoyage = "OPEN VOYAGE";
        [Tooltip("Over a voyage's name on the HyperSea page: {kind} is the job, {pilot} who recommends it.")]
        public string SeaOfferKicker = "{kind} - {pilot}";
        [Tooltip("Beside a voyage's difficulty: the crystals it pays; {pay} and {element}.")]
        public string SeaOfferPay = "{pay} {element}";
        [Tooltip("Over a voyage on the crew's sliding cards: who recommends it.")]
        public string SeaCrewRecommends = "{pilot} recommends";
        [Tooltip("The label over the crew's drawer on the HyperSea page (Frogma Rev 111 Full).")]
        public string SeaCrewDrawer = "YOUR CREW RECOMMENDS";
        [Tooltip("Over the voyage's name on the voyage page.")]
        public string BriefKicker = "{kind} - offered by {pilot}";
        [Tooltip("Under the voyage's name: how far, how long, how many stops.")]
        public string BriefStats = "{ly} ly - {minutes} min - {stops} stops";
        [Tooltip("The difficulty gauge's label (1 to 9).")]
        public string BriefDifficulty = "DIFFICULTY";
        [Tooltip("Beside the difficulty label: the pilot's recommendation, the difficulty the voyage sails at.")]
        public string BriefRecommended = "Recommended by {pilot}: {difficulty}";
        [Tooltip("The rewards' label.")]
        public string BriefRewards = "REWARDS";
        [Tooltip("The crystals the voyage pays at its difficulty.")]
        public string BriefCrystals = "{pay} {element} crystals";
        [Tooltip("Under the crystals: that the pay grows with the difficulty; {difficulty} is the voyage's.")]
        public string BriefCrystalsBy = "More at a higher difficulty";
        [Tooltip("A reward: standing with the house of the pilot who offers it.")]
        public string BriefStanding = "Standing with {faction}";
        [Tooltip("Under the standing reward.")]
        public string BriefStandingBy = "They trust you more";
        [Tooltip("Under the rewards: the squad's role on this voyage.")]
        public string BriefRole = "Your squad sails as {role}";
        [Tooltip("Over the stop the drawing route has reached.")]
        public string BriefStop = "STOP {n} OF {count}";
        [Tooltip("The voyage page's call to action: opens your Ark.")]
        public string BriefReady = "READY YOUR ARK";
        [Tooltip("The Ark page's label when you have a lobby.")]
        public string ArkLobby = "YOUR LOBBY";
        [Tooltip("Under Your lobby: who is in it; {names} are their names.")]
        public string ArkLobbyWith = "{names} sail with you";
        [Tooltip("The Ark page's label when a squad sails.")]
        public string ArkSquadHead = "FLY A SQUAD";
        [Tooltip("Under Fly a squad.")]
        public string ArkSquadLine = "AI wingmates fly the other seats";
        [Tooltip("Under Fly a squad, when you have a lobby.")]
        public string ArkSquadLineLobby = "Your lobby waits; AI wingmates fly the other seats";
        [Tooltip("Your own seat card's name.")]
        public string ArkYou = "You";
        [Tooltip("An AI seat card's name.")]
        public string ArkWingmate = "AI wingmate";
        [Tooltip("A friend's seat card: they pick their own seat on their own screen.")]
        public string ArkInLobby = "IN YOUR LOBBY";
        [Tooltip("Under a friend's seat on the Ark page. {name} is the friend.")]
        public string ArkFriendLine = "{name} picks their own seat.";
        [Tooltip("A seat card's artifact line.")]
        public string ArkArtifact = "Artifact - {artifact}";
        [Tooltip("Leaves your lobby's seats for a squad of your own.")]
        public string ArkFlySquad = "FLY A SQUAD INSTEAD";
        [Tooltip("The pad key drawn before Fly a squad instead.")]
        public string ArkFlySquadKey = "X";
        [Tooltip("From a squad back to your lobby's seats.")]
        public string ArkBackToLobby = "BACK TO YOUR LOBBY";
        [Tooltip("Under the voyage's name on the Ark page, before its difficulty.")]
        public string ArkVoyageLine = "{kind}";
        [Tooltip("On a squad card: an AI wingmate's seat, short (\"You - AI - AI\").")]
        public string ArkSeatAiShort = "AI";
        [Tooltip("On a squad card: between the seats' names.")]
        public string ArkSquadSeparator = " - ";
        [Tooltip("Leaves a squad for your lobby's seats, AI wingmates in the seats no friend flies.")]
        public string ArkNoSquad = "FLY WITHOUT A SQUAD";
        [Tooltip("An AI seat whose squad member is not in your lobby.")]
        public string ArkAiFor = "AI flies for {name} until they join";
        [Tooltip("Under an AI seat card: no seat is open, a friend takes an AI's place.")]
        public string ArkAiLine = "A friend who joins your lobby takes this seat";
        [Tooltip("The seat picker's title.")]
        public string PickTitle = "Change your seat";
        [Tooltip("The seat picker's title for an AI seat; {seat} is its place in the squad.")]
        public string PickTitleSeat = "Change {seat}";
        [Tooltip("Over the quick kits: a vessel, pilot, element and artifact in one press.")]
        public string PickKits = "QUICK KITS - ALL FOUR IN ONE PRESS";
        [Tooltip("The kit built for the open voyage (its pilot and its crystals' element).")]
        public string PickKitVoyage = "For this voyage";
        [Tooltip("The kit you last set sail with.")]
        public string PickKitLast = "Last flown";
        [Tooltip("Under a kit's name: what it sets.")]
        public string PickKitWho = "{vessel} - {pilot} - {element}";
        [Tooltip("The pilots' filter label: what each pilot sees.")]
        public string PickSees = "SEES";
        [Tooltip("The filter that shows every pilot.")]
        public string PickSeesAll = "All";
        [Tooltip("Pilots who see crystals.")]
        public string PickSeesCrystals = "Crystals";
        [Tooltip("Pilots who see prisms and mass.")]
        public string PickSeesPrisms = "Prisms";
        [Tooltip("Pilots who see plants and fauna.")]
        public string PickSeesLife = "Life";
        [Tooltip("Pilots who see vessels and Arks.")]
        public string PickSeesVessels = "Vessels";
        [Tooltip("Pilots who see gates, switches and solitons.")]
        public string PickSeesPaths = "Paths";
        [Tooltip("Over the choices: how many the filter shows.")]
        public string PickCount = "{shown} of {total}";
        [Tooltip("Over a pilot or vessel suggested for the open voyage.")]
        public string PickForVoyage = "FOR THIS VOYAGE";
        [Tooltip("Under the choices.")]
        public string PickNote = "One press saves it to your seat for this voyage, the same seat Set sail reads.";
        [Tooltip("The seat picker's close mark.")]
        public string PickClose = "X";
        [Tooltip("Over the HyperSea page's open voyages (Rev 113 Sea).")]
        public string SeaOpenNow = "OPEN NOW";
        [Tooltip("The button that opens the crew's voyages. {count} is how many they recommend.")]
        public string SeaCrewButton = "CREW RECOMMENDS - {count}";
        [Tooltip("The crew button's keycap.")]
        public string SeaCrewKey = "Y";
        [Tooltip("Under the crew button. {count} is how many are locked; empty hides it.")]
        public string SeaLockedLine = "{count} crew voyages, locked for Milestone 1";
        [Tooltip("The crew screen's title (Rev 113 Crew, Rev 114 C2).")]
        public string CrewTitle = "Your crew, and the work they bring";
        [Tooltip("Under the crew popup's title.")]
        public string CrewLine = "Pick a pilot to hear their job. The open voyages sail now; the others open after Milestone 1.";
        [Tooltip("The faction rail's first row: every voyage.")]
        public string CrewAll = "All";
        [Tooltip("Under the faction rail.")]
        public string CrewLeftOut = "Factions with no work from your crew are left out.";
        [Tooltip("Over the voyages that sail now.")]
        public string CrewOpenNow = "OPEN NOW";
        [Tooltip("Over the crew's other voyages, by faction.")]
        public string CrewVoyages = "CREW VOYAGES";
        [Tooltip("Beside Crew voyages: why they cannot sail.")]
        public string CrewLocked = "Locked for Milestone 1";
        [Tooltip("An open voyage's button: opens it on the voyage page.")]
        public string CrewOpen = "OPEN";
        [Tooltip("An open voyage's length. {stops} is its stops.")]
        public string CrewStops = "{stops} stops";
        [Tooltip("Said when a locked voyage is pressed. {title} is its name.")]
        public string CrewLockedPress = "{title} opens after Milestone 1.";
        [Tooltip("The escort's tile name on the crew screen (Rev 114 C2), where a job shows its pilot's first name.")]
        public string CrewArk = "The Ark";
        [Tooltip("Over the escort's words on the crew screen, where a job says who asks.")]
        public string CrewArkAsks = "The Ark asks";
        [Tooltip("Over the picked pilot's job on the crew screen. {pilot} is their name, {faction} their faction.")]
        public string CrewAsks = "{pilot}, {faction}, asks";
        [Tooltip("The picked pilot's job in their own words. {quote} is the job's line.")]
        public string CrewQuote = "\"{quote}\"";
        [Tooltip("How many worlds the picked job sails through. {worlds} is the count.")]
        public string CrewWorlds = "{worlds} worlds";
        [Tooltip("What the picked job pays. {pay} is the crystals. Empty hides it.")]
        public string CrewRewards = "Rewards: {pay} crystals";
        [Tooltip("The crew screen's call to action: opens the picked job's voyage.")]
        public string CrewTake = "TAKE THE JOB";
        [Tooltip("The Y button: the other open voyage. {title} is its name.")]
        public string CrewInstead = "{title} instead";
        [Tooltip("The other open voyage button's keycap.")]
        public string CrewInsteadKey = "Y";
        [Tooltip("The group for a voyage whose pilot has no faction.")]
        public string FactionNone = "Crew";
        [Tooltip("The Merchant faction's group.")]
        public string FactionMerchant = "Merchants";
        [Tooltip("The Hunter faction's group.")]
        public string FactionHunter = "Hunters";
        [Tooltip("The Aristocrat faction's group.")]
        public string FactionAristocrat = "Aristocrats";
        [Tooltip("The Pirate faction's group.")]
        public string FactionPirate = "Pirates";
        [Tooltip("The Bounty Hunter faction's group.")]
        public string FactionBountyHunter = "Bounty hunters";
        [Tooltip("The Explorer faction's group.")]
        public string FactionExplorer = "Explorers";
        [Tooltip("The Activist faction's group.")]
        public string FactionActivist = "Activists";
        [Tooltip("The Thief faction's group.")]
        public string FactionThief = "Thieves";
        [Tooltip("The Gatherer faction's group.")]
        public string FactionGatherer = "Gatherers";
        [Tooltip("The Contractor faction's group.")]
        public string FactionContractor = "Contractors";
        [Tooltip("The Sport faction's group.")]
        public string FactionSport = "Sport";
        [Tooltip("The Researcher faction's group.")]
        public string FactionResearcher = "Researchers";
        [Tooltip("The Preservationist faction's group.")]
        public string FactionPreservationist = "Preservationists";
        [Tooltip("The First Responder faction's group.")]
        public string FactionFirstResponder = "First responders";
        [Tooltip("The Priest faction's group.")]
        public string FactionPriest = "Priests";
        [Tooltip("The Diplomat faction's group.")]
        public string FactionDiplomat = "Diplomats";
        [Tooltip("Under Your lobby (Rev 113 Lobby).")]
        public string ArkLobbyLine = "Pick your seat. Friends who join pick their own. Empty seats fly with AI wingmates.";
        [Tooltip("On your own seat card: this seat is what sails.")]
        public string ArkFlies = "FLIES THIS VOYAGE";
        [Tooltip("An AI seat's button: opens the friends list.")]
        public string ArkInvite = "INVITE A FRIEND";
        [Tooltip("An AI seat's button: changes the wingmate in it.")]
        public string ArkChangeWingmate = "CHANGE WINGMATE";
        [Tooltip("Copies a saved squad's wingmates into the AI seats only.")]
        public string ArkFillSquad = "FILL THE AI SEATS FROM A SAVED SQUAD";
        [Tooltip("The fill button's keycap.")]
        public string ArkFillKey = "Y";
        [Tooltip("Said when there is no saved squad to fill from.")]
        public string ArkFillNone = "No saved squad yet. Make one in the Ark.";
        [Tooltip("Beside Set sail: the vessel and element the voyage spawns you in.")]
        public string ArkSailAs = "You sail as {vessel} - {element}";
        [Tooltip("The Ark page's line under YOUR LOBBY on a friend's machine in someone else's lobby.")]
        public string ArkLobbyLineGuest = "Pick your own seat. The host picks the voyage, fills the AI seats and sets sail.";
        [Tooltip("The Set sail button's words on a friend's machine: only the host sets sail.")]
        public string ArkHostSails = "THE HOST SETS SAIL";
        [Tooltip("Over the Ark's domain chips on the host's (or a solo pilot's) Ark page: the host picks the one domain every seat and the Ark fly.")]
        public string ArkDomainHead = "ARK DOMAIN";
        [Tooltip("Over the domain chips on a friend's Ark page: the host picks, a friend's press is a vote.")]
        public string ArkDomainHeadGuest = "VOTE FOR THE ARK'S DOMAIN";
        [Tooltip("The Jade chip.")]
        public string ArkDomainJade = "Jade";
        [Tooltip("The Ruby chip.")]
        public string ArkDomainRuby = "Ruby";
        [Tooltip("The Gold chip.")]
        public string ArkDomainGold = "Gold";
        [Tooltip("A chip some friends voted for: {domain} the chip's name, {votes} how many voted for it.")]
        public string ArkDomainVotes = "{domain} - {votes}";
        [Tooltip("Under your seat on the Ark page (Rev 115 A): opens the seat picker.")]
        public string ArkChangeSeat = "CHANGE YOUR SEAT";
        [Tooltip("Change your seat's keycap.")]
        public string ArkChangeSeatKey = "X";
        [Tooltip("The picker's foot before a press: a press saves to this voyage's seat, never a saved squad.")]
        public string PickSavedHere = "Saved to your seat for this voyage.";
        [Tooltip("Over the seat as it stands, in the picker (Rev 115 A).")]
        public string PickSeatNow = "YOUR SEAT NOW";
        [Tooltip("The seat as it stands, in the picker. Tokens: {vessel}, {pilot}, {element}, {artifact}.")]
        public string PickSeatLine = "{vessel} - {pilot} - {element} - {artifact}";
        [Tooltip("Under the choices after a press on your seat.")]
        public string PickSaved = "{choice} is your {setting} for {voyage}. Your seat card behind has changed.";
        [Tooltip("Under the choices after a press on a wingmate's seat.")]
        public string PickSavedSeat = "{choice} is the {setting} for {seat} on {voyage}.";
        [Tooltip("The word for a vessel in the saved line.")]
        public string PickWordVessel = "vessel";
        [Tooltip("The word for a pilot in the saved line.")]
        public string PickWordPilot = "pilot";
        [Tooltip("The word for an element in the saved line.")]
        public string PickWordElement = "element";
        [Tooltip("The word for an artifact in the saved line.")]
        public string PickWordArtifact = "artifact";
        [Tooltip("A courier job's name.")]
        public string KindCourier = "Courier";
        [Tooltip("A vault hunt's name.")]
        public string KindHunt = "Vault hunt";
        [Tooltip("A salvage job's name.")]
        public string KindSalvage = "Salvage";
        [Tooltip("A defence job's name.")]
        public string KindDefence = "Defence";
        [Tooltip("A survey job's name.")]
        public string KindSurvey = "Survey";
        [Tooltip("A harvest job's name.")]
        public string KindHarvest = "Harvest";
        [Tooltip("A study job's name.")]
        public string KindStudy = "Study";
        [Tooltip("A rescue job's name.")]
        public string KindRescue = "Rescue";
        [Tooltip("A liberation job's name.")]
        public string KindLiberate = "Liberation";
        [Tooltip("A build job's name.")]
        public string KindBuild = "Build";
        [Tooltip("A thieves' lift's name.")]
        public string KindLift = "Lift";
        [Tooltip("A bounty hunt's name.")]
        public string KindBounty = "Bounty hunt";
        [Tooltip("A rite's name.")]
        public string KindRite = "Rite";
        [Tooltip("A parley's name.")]
        public string KindParley = "Parley";
        [Tooltip("A raid's name.")]
        public string KindRaid = "Piracy";
        [Tooltip("A tending job's name.")]
        public string KindTend = "Tending";
        [Tooltip("An exhibition's name.")]
        public string KindExhibition = "Exhibition";
        [Tooltip("A convoy's name.")]
        public string KindConvoy = "Convoy";
        [Tooltip("A cull's name (predators, or the Kaiju).")]
        public string KindCull = "Hunt";
        [Tooltip("The way home's name.")]
        public string KindHome = "Home";
        [Tooltip("The Ark escort's name.")]
        public string KindEscort = "Ark escort";

        // ── Crystal Run: the objective box, the toasts and the scoreboard (Docs/Voyages/CRYSTAL_RUN.md) ──

        [Tooltip("Objective box: the kicker over a Crystal Run's goal.")]
        public string ObjectiveRaidKicker = "CRYSTAL RUN";
        [Tooltip("Objective box: the kicker over a named voyage's goal ({name}: the voyage's own name, Milestone 2).")]
        public string ObjectiveVoyageKicker = "{name}";
        [Tooltip("Objective box: a Crystal Run's goal ({goal}, {to}).")]
        public string ObjectiveRaidGoal = "Steal {goal} crystals before the Ark reaches {to}";
        [Tooltip("Objective box: the counter's label.")]
        public string ObjectiveCrystals = "CRYSTALS";
        [Tooltip("Objective box: the counter ({done}, {goal}).")]
        public string ObjectiveCount = "{done} / {goal}";
        [Tooltip("Objective box: one element's share of the stolen crystals ({element}, {count}).")]
        public string ObjectiveElement = "{element} {count}";
        [Tooltip("Objective box: between the elements' shares.")]
        public string ObjectiveElementSeparator = "   ";
        [Tooltip("Objective box: the Ark's hull ({hull}).")]
        public string ObjectiveHull = "ARK HULL {hull}%";
        [Tooltip("Objective box: the breach line ({breach}); empty when the job has none.")]
        public string ObjectiveBreach = "FAILS BELOW {breach}%";
        [Tooltip("Objective box: where on the leg the Ark is ({cell}, {cells}).")]
        public string ObjectiveCell = "CELL {cell} / {cells}";
        [Tooltip("Objective box: the action line in a calm cell.")]
        public string ObjectiveCalm = "Calm cell: few crystals, nothing hunts the Ark";
        [Tooltip("Objective box: the action line in a hostile cell.")]
        public string ObjectiveHostile = "Hostile cell: rich in crystals, but its fauna go for the Ark";
        [Tooltip("Objective box: the action line once the goal is met.")]
        public string ObjectiveGoalMet = "Goal met. Every crystal more is yours too.";
        [Tooltip("Objective box: the kicker on the way home.")]
        public string ObjectiveHomeKicker = "SAILING HOME";
        [Tooltip("Objective box: the goal on the way home ({to}).")]
        public string ObjectiveHomeGoal = "Escort the Ark home to {to}. Docking banks everything.";
        [Tooltip("Objective box: what the Ark carries home ({count}).")]
        public string ObjectiveAtStake = "{count} crystals aboard and at stake";
        [Tooltip("Toast: a calm cell of the leg begins ({cell}).")]
        public string ToastCellCalm = "ENTERING CELL {cell}. CALM.";
        [Tooltip("Toast: a hostile cell of the leg begins ({cell}).")]
        public string ToastCellHostile = "ENTERING CELL {cell}. HOSTILE.";
        [Tooltip("Toast: the leg's last cell begins.")]
        public string ToastFinalCell = "FINAL CELL: THE DESTINATION";
        [Tooltip("Toast: the Crystal Run's goal is met ({goal}).")]
        public string ToastGoalReached = "{goal} CRYSTALS. BRING THEM HOME.";
        [Tooltip("Scoreboard: the kicker when the goal was met.")]
        public string ScoreKickerDone = "VOYAGE COMPLETE";
        [Tooltip("Scoreboard: the kicker when the goal was missed.")]
        public string ScoreKickerFailed = "GOAL MISSED";
        [Tooltip("Scoreboard: the kicker when the Ark fell.")]
        public string ScoreKickerLost = "THE ARK IS LOST";
        [Tooltip("Scoreboard: the kicker when the Ark docked home.")]
        public string ScoreKickerDocked = "HOME";
        [Tooltip("Scoreboard: a Crystal Run's title ({done}, {goal}).")]
        public string ScoreRaidTitle = "{done} of {goal} crystals stolen";
        [Tooltip("Scoreboard: a Crystal Run's line ({to}, {cells}, {time}).")]
        public string ScoreRaidStats = "Crystal Run to {to} - {cells} cells - {time}";
        [Tooltip("Scoreboard: a named voyage's line ({name}, {to}, {cells}, {time}; Milestone 2).")]
        public string ScoreVoyageStats = "{name} - {cells} cells - {time}";
        [Tooltip("Scoreboard: an escort's title ({to}).")]
        public string ScoreEscortTitle = "The Ark reached {to}";
        [Tooltip("Scoreboard: an escort's line ({difficulty}, {worlds}, {legs}, {time}).")]
        public string ScoreEscortStats = "Escort the Ark - difficulty {difficulty} - {worlds} of {legs} worlds - {time}";
        [Tooltip("Scoreboard: a named escort voyage's line ({name}, {worlds}, {legs}, {time}; Milestone 2).")]
        public string ScoreEscortVoyageStats = "{name} - {worlds} of {legs} cells - {time}";
        [Tooltip("Scoreboard: the title when the Ark fell.")]
        public string ScoreLostTitle = "Everything aboard went down with it";
        [Tooltip("Scoreboard: the title when the Ark docked home ({to}).")]
        public string ScoreDockedTitle = "Docked at {to}";
        [Tooltip("Scoreboard: the line when the Ark docked home.")]
        public string ScoreDockedStats = "Everything aboard is yours now";
        [Tooltip("Scoreboard: the hull's label.")]
        public string ScoreHull = "ARK HULL";
        [Tooltip("Scoreboard: the hull ({hull}).")]
        public string ScoreHullValue = "{hull}%";
        [Tooltip("Scoreboard: the seat column's head.")]
        public string ScoreColSeat = "Seat";
        [Tooltip("Scoreboard: the crystals column's head.")]
        public string ScoreColCrystals = "Crystals";
        [Tooltip("Scoreboard: the kills column's head.")]
        public string ScoreColKills = "Kills";
        [Tooltip("Scoreboard: a seat's row ({name}, {vessel}).")]
        public string ScoreRowSeat = "{name} - {vessel}";
        [Tooltip("Scoreboard: the local pilot's name in their row.")]
        public string ScoreRowYou = "You";
        [Tooltip("Scoreboard: the rewards' head.")]
        public string ScoreRewards = "REWARDS";
        [Tooltip("Scoreboard: the stolen crystals' label.")]
        public string ScoreStolen = "Crystals stolen";
        [Tooltip("Scoreboard: one element's share ({element}, {count}).")]
        public string ScoreStolenBy = "{element} {count}";
        [Tooltip("Scoreboard: between the elements' shares.")]
        public string ScoreStolenSeparator = "   ";
        [Tooltip("Scoreboard: the job's pay label.")]
        public string ScorePay = "Job pay";
        [Tooltip("Scoreboard: the escort's pay label ({difficulty}).")]
        public string ScoreEscortPay = "Crystals for difficulty {difficulty}";
        [Tooltip("Scoreboard: a reward's value ({count}).")]
        public string ScoreRewardValue = "+ {count}";
        [Tooltip("Scoreboard: under the rewards while they are not banked yet.")]
        public string ScoreAtStake = "At stake until the Ark docks home";
        [Tooltip("Scoreboard: under the rewards once docked home.")]
        public string ScoreBanked = "Banked: every crystal is yours";
        [Tooltip("Scoreboard: the quiet way out.")]
        public string ScoreFinish = "FINISH";
        [Tooltip("Scoreboard: what Finish does.")]
        public string ScoreFinishLine = "Sail the Ark home and bank it all";
        [Tooltip("Scoreboard: the call to action.")]
        public string ScoreVenture = "VENTURE FURTHER";
        [Tooltip("Scoreboard: what Venture further does on a Crystal Run ({goal}, {cells}).")]
        public string ScoreVentureRaid = "Next run: {goal} crystals, {cells} cells";
        [Tooltip("Scoreboard: what Venture further does on an escort ({difficulty}).")]
        public string ScoreVentureEscort = "Same escort, difficulty {difficulty}";
        [Tooltip("Scoreboard: the one button once the voyage is over.")]
        public string ScoreDone = "BACK TO VOYAGES";
        [Tooltip("Scoreboard: what the last button does.")]
        public string ScoreDoneLine = "Return to the Voyages page";
        [Tooltip("Scoreboard on a party friend's machine: the host chooses Venture further or Finish.")]
        public string ScoreHostChooses = "Your host chooses what comes next";
        [Tooltip("Scoreboard on a party friend's machine: the one button, which closes the board.")]
        public string ScoreKeepFlying = "KEEP FLYING";
        [Tooltip("Scoreboard: the pad key on Finish.")]
        public string ScoreFinishKey = "B";
        [Tooltip("Scoreboard: the pad key on Venture further and on the last button.")]
        public string ScoreVentureKey = "A";
        [Tooltip("Toast: the line under a hostile cell's toast.")]
        public string ToastCellHostileSub = "More crystals here. Its fauna are hunting the Ark.";
        [Tooltip("Toast: the line under a calm cell's toast.")]
        public string ToastCellCalmSub = "Fewer crystals. Nothing here hunts the Ark.";
        [Tooltip("Toast: a Crystal Run sets off ({goal}, {to}).")]
        public string ToastSetOff = "STEAL {goal} CRYSTALS";
        [Tooltip("Toast: the line under the set-off toast ({to}, {breach}).")]
        public string ToastSetOffSub = "Before the Ark reaches {to}. Keep its hull above {breach}%.";
        [Tooltip("Toast: the Ark sets off home.")]
        public string ToastHome = "SAIL THE ARK HOME";
        [Tooltip("Toast: the line under the way-home toast ({to}).")]
        public string ToastHomeSub = "Docking at {to} banks everything aboard.";
        [Tooltip("Objective box: under the leg's last stop when it has no calm or hostile word.")]
        public string ObjectiveDestinationTag = "Destination";
        [Tooltip("Objective box: under a calm cell on the route.")]
        public string ObjectiveCalmTag = "Calm";
        [Tooltip("Objective box: under a hostile cell on the route.")]
        public string ObjectiveHostileTag = "Hostile";
        [Tooltip("Objective box: a cell's name on the route ({cell}).")]
        public string ObjectiveCellName = "Cell {cell}";
        [Tooltip("Toast: the Ark started losing plates.")]
        public string ToastArkUnderAttack = "ARK UNDER ATTACK";
        [Tooltip("Under the attack toast ({threats}).")]
        public string ToastArkUnderAttackSub = "{threats} near the hull. Hunt what is biting it.";
        [Tooltip("Toast: the hull is close to the breach line.")]
        public string ToastBreachClose = "BREACH CLOSE";
        [Tooltip("Under the breach toast ({hull}, {breach}).")]
        public string ToastBreachCloseSub = "Hull {hull}%. Below {breach}% the Ark is lost.";
        [Tooltip("The objective box's kicker in an escort ({difficulty}).")]
        public string ObjectiveEscortKicker = "ESCORT THE ARK - DIFFICULTY {difficulty}";
        [Tooltip("The escort's goal with a breach line ({breach}, {to}).")]
        public string ObjectiveEscortGoal = "Keep the Ark's hull above {breach}% to {to}'s core";
        [Tooltip("The escort's goal without a breach line ({to}).")]
        public string ObjectiveEscortGoalNoBreach = "Bring the Ark to {to}'s core";
        [Tooltip("Where the Ark is: between worlds ({world}).")]
        public string ObjectiveArkBound = "Ark bound for {world}";
        [Tooltip("Where the Ark is: inside a world ({world}).")]
        public string ObjectiveArkInside = "Ark inside {world}";
        [Tooltip("The action line during an assault ({kills}, {needed}).")]
        public string ObjectiveActionAssault = "Drive the assault off: {kills} / {needed} attackers near the Ark";
        [Tooltip("The action line when an assault is announced ({seconds}).")]
        public string ObjectiveActionIncoming = "Fauna turn on the Ark in {seconds}s. Get close to it.";
        [Tooltip("The action line while the hull loses plates.")]
        public string ObjectiveActionUnderAttack = "The Ark is losing plates. Hunt what is biting it.";
        [Tooltip("The action line while the Ark regrows plates.")]
        public string ObjectiveActionHealing = "The Ark is healing in the nucleus.";
        [Tooltip("The escort's action line in a hostile world.")]
        public string ObjectiveEscortHostile = "Hostile world: its fauna go for the Ark until you pacify it";
        [Tooltip("The escort's action line in a calm world.")]
        public string ObjectiveEscortCalm = "A world you hold: gather crystals and stay with the Ark";
        [Tooltip("Objective strip (Rev 114 O1): the escort's title on its first line.")]
        public string ObjectiveStripEscort = "ESCORT THE ARK";
        [Tooltip("Objective strip: the hull figure on the first line's right. {hull} is the percent.")]
        public string ObjectiveStripHull = "{hull}%";
        [Tooltip("Objective strip: the world and its state. {place} is the world, {state} hostile or calm.")]
        public string ObjectiveStripPlace = "{place} - {state}";
        [Tooltip("Objective strip: the {state} word for a hostile world.")]
        public string ObjectiveStripHostile = "hostile";
        [Tooltip("Objective strip: the {state} word for a calm world.")]
        public string ObjectiveStripCalm = "calm";
        [Tooltip("Objective strip: the count beside each element flower. {count} is the crystals of that element.")]
        public string ObjectiveStripElement = "{count}";
        [Tooltip("Scoreboard column: creatures felled near the Ark.")]
        public string ScoreColGuarded = "Off the Ark";
        [Tooltip("Scoreboard column: the seat's score.")]
        public string ScoreColScore = "Score";
        [Tooltip("A lost Ark's button: the same voyage again.")]
        public string ScoreTryAgain = "TRY AGAIN";
        [Tooltip("Under the Try again button.")]
        public string ScoreTryAgainLine = "Same voyage, a fresh Ark";
        [Tooltip("Toast: the Ark anchors in a cell of a Crystal Run.")]
        public string ToastAnchored = "THE ARK DROPS ANCHOR";
        [Tooltip("Toast: the line under the anchor toast ({seconds}).")]
        public string ToastAnchoredSub = "{seconds}s to raid this cell. Bank crystals at the Ark.";
        [Tooltip("Toast: the raid window is closing ({seconds}).")]
        public string ToastAnchorClosing = "THE ARK SAILS IN {seconds}";
        [Tooltip("Toast: the line under the window-closing toast.")]
        public string ToastAnchorClosingSub = "Bank what you carry or lose it.";
        [Tooltip("Toast: the Ark weighs anchor.")]
        public string ToastWeighed = "THE ARK SAILS ON";
        [Tooltip("Toast: the pilot banked what they carried at the Ark ({count}, {done}, {goal}).")]
        public string ToastBanked = "BANKED {count}";
        [Tooltip("Toast: the line under the banked toast ({count}, {done}, {goal}).")]
        public string ToastBankedSub = "{done} of {goal} aboard.";
        [Tooltip("Toast: the pilot picked up a crystal ({element}). A quick string of pickups is one toast that keeps " +
                 "count; empty shows no pickup toast.")]
        public string ToastCrystal = "+1 {element}";
        [Tooltip("Toast: the line under the pickup toast while crystals are carried until banked ({carried}). When " +
                 "crystals count at once, the banked toast's line ({done} of {goal}) is used instead.")]
        public string ToastCrystalCarrySub = "Carrying {carried}. Bank them at the Ark.";
        [Tooltip("Toast: a hit spilled what the pilot carried ({count}).")]
        public string ToastSpilled = "CRYSTALS SPILLED";
        [Tooltip("Toast: the line under the spilled toast ({count}).")]
        public string ToastSpilledSub = "{count} lost. Grab them back before the Ark sails.";
        [Tooltip("Objective strip: the raid window while the Ark is anchored. {time} is m:ss.")]
        public string ObjectiveStripAnchor = "Raid: the Ark sails in {time}";
        [Tooltip("Objective strip: crystals the pilot carries unbanked. {count}.")]
        public string ObjectiveStripCarried = "Carrying {count}. Bank them at the Ark.";
        public string ToastGoalReachedSub = "Pause and choose Complete and set sail, or keep raiding for more.";
        public string PauseCompleteAndSail = "Complete and set sail";
        public string ObjectiveStripComplete = "Goal met. Pause to complete and set sail.";
        public string ObjectiveStripArkHull = "Ark hull {hull}%";
        /// <summary>The caption on the Ark's hull rail down the left edge (Frogma Rev 116 A).</summary>
        public string ObjectiveRailLabel = "Ark hull";
        public string ObjectiveStripLeaking = "Hull below {line}%: the hold is losing crystals.";
        [Tooltip("The Ark's plate (Frogma Rev 120 B): the crystals aboard, big. {done}.")]
        public string PlateCount = "{done}";
        [Tooltip("The Ark's plate: the goal, small beside the count. {goal}.")]
        public string PlateGoal = "/ {goal}";
        [Tooltip("The Ark's plate on the way home: the word beside what is aboard.")]
        public string PlateAboard = "aboard";
        [Tooltip("The Ark's plate on an escort: the hull is the score. {hull}.")]
        public string PlateHull = "{hull}%";
        [Tooltip("The Ark's plate on an escort: the word beside the hull.")]
        public string PlateHullTag = "hull";
        [Tooltip("The Ark's plate: crystals the pilot carries unbanked. {count}.")]
        public string PlateCarried = "+{count} to bank";
        [Tooltip("The Ark's plate: the raid window at anchor. {time}.")]
        public string PlateSails = "Sails in {time}";
        [Tooltip("The Ark's plate: the Ark is losing plates.")]
        public string PlateUnderAttack = "Under attack";
        [Tooltip("The Ark's plate: the hull is under the leak line.")]
        public string PlateLeaking = "Leaking: guard the hold";
        [Tooltip("The Ark's plate: an assault under way. {kills}, {needed}.")]
        public string PlateAssault = "Assault: {kills} of {needed}";
        [Tooltip("The Ark's plate: an assault announced. {seconds}.")]
        public string PlateIncoming = "Assault in {seconds}";
        [Tooltip("The Ark's plate: the goal is met.")]
        public string PlateGoalMet = "Goal met. Bring them home.";
        [Tooltip("The Ark's plate on the way home.")]
        public string PlateHome = "Docking banks it all";
        [Tooltip("The Ark's plate when nothing else is up: where the Ark is. {place}, {cell}, {cells}.")]
        public string PlatePlace = "{place}, {cell} of {cells}";
        [Tooltip("The chip top left (Rev 120 B): the crystals aboard. {done}, {goal}.")]
        public string ChipCount = "{done}/{goal}";
        [Tooltip("The chip: crystals carried unbanked. {count}.")]
        public string ChipCarried = "+{count}";
        [Tooltip("The chip: the Ark's hull. {hull}.")]
        public string ChipHull = "{hull}%";
        [Tooltip("The chip: the raid clock. {time}.")]
        public string ChipClock = "{time}";
        public string ToastHullLeaking = "THE HOLD IS LEAKING";
        public string ToastHullLeakingSub = "The hull is below {line}%. Banked crystals spill one by one: guard the Ark and grab them back.";
        public string ToastRaiders = "RAIDERS IN OPEN WATER";
        public string ToastRaidersSub = "Big creatures are coming for the Ark between the cells.";
        public string ToastGoalMissed = "GOAL MISSED: {done} / {goal}";
        public string ToastGoalMissedSub = "This run's haul is lost. Try again, or sail home.";
        public string ScoreRetryRaid = "Same goal: {goal} crystals in {cells} cells";
        [Tooltip("Toast: a kaiju waits in the open water between two cells ({kaiju}: the HyperSea's apex creature, the " +
                 "content's kaiju name).")]
        public string ToastKaiju = "SPAWN OF THE {kaiju}";
        [Tooltip("Toast: the line under the kaiju toast ({kaiju}).")]
        public string ToastKaijuSub = "It smells the crystal in the Ark's hold. Bring it down before it reaches the hull.";
        [Tooltip("Toast: the run's pilot on the comms as a Crystal Run sets off, after its goal toast ({pilot}: the pilot " +
                 "whose job it is). Empty shows nothing; so does a run with no pilot named.")]
        public string PilotBriefTitle = "{pilot} ON THE COMMS";
        [Tooltip("Toast: the line under the pilot's set-off toast ({pilot}, {goal}, {to}).")]
        public string PilotBrief = "Her hold is nearly dry. Every creature out here carries crystal: bring {goal} to the Ark and she sails us home.";
        [Tooltip("The scoreboard: the run's pilot, under the kicker, when a Crystal Run met its goal ({pilot}).")]
        public string ScoreQuoteMet = "{pilot}: \"That is enough crystal to cross half the sea. Your call.\"";
        [Tooltip("The scoreboard: the run's pilot when a Crystal Run fell short ({pilot}).")]
        public string ScoreQuoteMissed = "{pilot}: \"Not enough to fill her. The sea keeps what we could not carry.\"";
        [Tooltip("The scoreboard: the run's pilot when the Ark docked home ({pilot}).")]
        public string ScoreQuoteDocked = "{pilot}: \"Home. Every crystal in her hold is ours.\"";
        [Tooltip("The scoreboard: the run's pilot when the Ark was lost ({pilot}).")]
        public string ScoreQuoteLost = "{pilot}: \"She is gone, and her hold with her. We sail again.\"";
        [Tooltip("Toast: the pilot is past the stray radius; held while the countdown runs ({seconds}: 5, 4, 3, 2, 1).")]
        public string ToastStray = "RETURN TO THE ARK: {seconds}";
        [Tooltip("Toast: the line under the stray countdown when the pilot carries nothing ({seconds}).")]
        public string ToastStraySub = "Too far out. Turn back or the Ark recalls you.";
        [Tooltip("Toast: the line under the stray countdown when the pilot carries crystals ({carried}, {seconds}).")]
        public string ToastStrayCarrySub = "Turn back or lose the {carried} crystals you carry.";
        [Tooltip("Toast: the countdown ran out and the pilot was set back in their formation seat.")]
        public string ToastRecalled = "RECALLED TO THE ARK";
        [Tooltip("Toast: the line under the recall when nothing was lost.")]
        public string ToastRecalledSub = "Back in your seat beside the Ark.";
        [Tooltip("Toast: the line under the recall when carried crystals were lost ({count}).")]
        public string ToastRecalledLostSub = "{count} carried crystals lost.";
        [Tooltip("Scoreboard: a met Crystal Run's button that banks everything at the stop and ends the voyage.")]
        public string ScoreFinishHere = "FINISH HERE";
        [Tooltip("Scoreboard: the line under Finish here.")]
        public string ScoreFinishHereLine = "Bank it all now and end the voyage";
        [Tooltip("Scoreboard: the key Finish here is on.")]
        public string ScoreFinishHereKey = "X";
        [Tooltip("Scoreboard: a met Crystal Run's escort-home button ({scale}: the reward multiplier).")]
        public string ScoreSailHome = "SAIL HOME";
        [Tooltip("Scoreboard: the line under Sail home ({scale}).")]
        public string ScoreSailHomeLine = "Escort the Ark home for {scale}x the crystals";

        // ── The Milestone 2 run screens (Frogma Rev 134 / Rev 137, Docs/MENU_REDESIGN_B.md sections 227 and 230) ──
        [Tooltip("Pause chart (Frogma Rev 134 Pause A): the kicker over the voyage's name.")]
        public string PauseKicker = "Paused";
        [Tooltip("Pause chart: the crystals aboard, big. {done}.")]
        public string PauseCount = "{done}";
        [Tooltip("Pause chart: the goal beside the count. {goal}.")]
        public string PauseGoal = "/ {goal} aboard";
        [Tooltip("Pause chart: where the Ark is and how rough the sea is. {cell}, {cells}, {sea}.")]
        public string PauseWhere = "Cell {cell} of {cells} - {sea}";
        [Tooltip("Pause chart: where the Ark is, on a leg with no difficulty of its own. {cell}, {cells}.")]
        public string PauseWhereCalm = "Cell {cell} of {cells}";
        [Tooltip("Pause chart: the resume button.")]
        public string PauseResume = "Resume";
        [Tooltip("Pause chart: the key Resume is on.")]
        public string PauseResumeKey = "B";
        [Tooltip("Pause chart: the settings button.")]
        public string PauseSettings = "Settings";
        [Tooltip("Pause chart: the leave button (the host, or alone).")]
        public string PauseLeave = "Leave voyage";
        [Tooltip("Pause chart: the leave button for a party guest.")]
        public string PauseLeaveParty = "Leave party";
        [Tooltip("Pause chart: under the buttons in a party (time is not frozen).")]
        public string PauseParty = "The party keeps sailing while you look";
        [Tooltip("Pause chart: the label by the Ark.")]
        public string ChartYou = "You";
        [Tooltip("Pause chart: the label by the Ark with the cell clock. {time}.")]
        public string ChartYouNext = "You - {time} to the next cell";
        [Tooltip("Pause chart: the stop at the end of the leg. {place}.")]
        public string ChartStop = "{place} dock";
        [Tooltip("Pause chart: an event next door, its timer and the work a detour there is. {time}, {verb}.")]
        public string ChartTimer = "{time} left - {verb}";
        [Tooltip("An event next door (Rev 134 WorldEvents): a fallen Ark's hull rising.")]
        public string ChartWreck = "Wreck surfacing";
        [Tooltip("An event next door: a cell lit from inside, crystals and flora thick.")]
        public string ChartBloom = "Bloom";
        [Tooltip("An event next door: a flare over a still derelict.")]
        public string ChartDistress = "Distress call";
        [Tooltip("An event next door: red-lit bodies gathering at the membrane.")]
        public string ChartPredators = "Predator pack";
        [Tooltip("An event next door: a rival crew.")]
        public string ChartRivalCrew = "Rival crew";
        [Tooltip("Pause chart: a rival crew sailing its own Ark. {name}.")]
        public string ChartRivalArk = "{name} - rival Ark";
        [Tooltip("Pause chart: a rival crew with no Ark. {name}.")]
        public string ChartRunaway = "{name} - runaway crew";
        [Tooltip("Pause chart: a rival Ark's line. {place}, {hold}.")]
        public string ChartRivalArkLine = "Also bound for {place} - hold {hold}";
        [Tooltip("Pause chart: a runaway crew's line.")]
        public string ChartRunawayLine = "Loose in the next cell - no Ark";
        [Tooltip("Pause chart: a rival in your cell, racing you. {place}.")]
        public string ChartRivalRacing = "Racing you to {place}";
        [Tooltip("Pause chart: a rival breaking your Ark or raiding your hold.")]
        public string ChartRivalAttacking = "Attacking your Ark";
        [Tooltip("Pause chart: a runaway crew that broke and ran.")]
        public string ChartRivalRouted = "Routed - dropped their haul";
        [Tooltip("Pause chart: a rival Ark whose hull broke.")]
        public string ChartRivalBroken = "Hold burst - turning back";
        [Tooltip("Pause chart legend: the Ark's mark.")]
        public string ChartLegendArk = "The Ark, live";
        [Tooltip("Pause chart legend: an event's mark.")]
        public string ChartLegendEvent = "Event next door";
        [Tooltip("Pause chart legend: a rival's mark.")]
        public string ChartLegendRival = "Rival crew";
        [Tooltip("Pause chart legend: the squad's dots round the Ark.")]
        public string ChartLegendSquad = "Your squad";
        [Tooltip("Pause chart: your seat in the squad list by the Ark. {pilot}.")]
        public string ChartSquadYou = "{pilot} - you";
        [Tooltip("Pause chart: a party friend's seat in the squad list by the Ark. {pilot}, {player}.")]
        public string ChartSquadFriend = "{pilot} - {player}";
        [Tooltip("Pause chart: an AI wingmate's seat in the squad list by the Ark. {pilot}.")]
        public string ChartSquadWingmate = "{pilot}";
        [Tooltip("How dangerous the sea is: the voyage's difficulty, 1-9 (Docs/Voyages/MILESTONE_2.md section 3). {difficulty}.")]
        public string SeaDifficulty = "difficulty {difficulty}";
        [Tooltip("Which side of the lane: port (left).")]
        public string SidePort = "port";
        [Tooltip("Which side of the lane: starboard (right).")]
        public string SideStarboard = "starboard";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbArrive = "Arrive";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbStow = "Stow";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbHold = "Hold";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbGather = "Gather";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbCull = "Cull";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbLay = "Lay";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbRaze = "Raze";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbObserve = "Observe";
        [Tooltip("A work verb as the chart names it.")]
        public string VerbMeet = "Meet";
        [Tooltip("Detour vote (Frogma Rev 134 Vote B): who asks. {pilot}, {whose}.")]
        public string VoteAsker = "{pilot} - {whose}";
        [Tooltip("Detour vote: the asker is the player's own pilot.")]
        public string VoteAskerYours = "your pilot";
        [Tooltip("Detour vote: the asker is a party friend's pilot. {friend}.")]
        public string VoteAskerFriend = "{friend}'s pilot";
        [Tooltip("Detour vote: the asker is an AI wingmate.")]
        public string VoteAskerWingmate = "wingmate";
        [Tooltip("Detour vote: the asker's words about a wreck. {event}.")]
        public string VoteQuoteWreck = "\"Wreck coming up to port. We strip it, we sink nothing. Detour?\"";
        [Tooltip("Detour vote: the asker's words about a bloom. {event}.")]
        public string VoteQuoteBloom = "\"There's a bloom next door, thick with crystal. Detour?\"";
        [Tooltip("Detour vote: the asker's words about a distress call. {event}.")]
        public string VoteQuoteDistress = "\"Someone's calling for help next door. We go?\"";
        [Tooltip("Detour vote: the asker's words about a predator pack. {event}.")]
        public string VoteQuotePredators = "\"A pack is gathering next door. We hunt them first?\"";
        [Tooltip("Detour vote: the asker's words about a rival crew. {event}.")]
        public string VoteQuoteRival = "\"{event}, next door. We take them on?\"";
        [Tooltip("Detour vote, alone: the pilot's words. {event}.")]
        public string VoteQuoteSolo = "\"{event} next door. Your call, captain.\"";
        [Tooltip("Detour vote: what the detour costs and wins. {time}, {gain}.")]
        public string VoteCost = "Detour one cell: {time} on the clock, {gain}.";
        [Tooltip("Detour vote: what a wreck is worth.")]
        public string VoteGainWreck = "the wreck's crystals into the hold";
        [Tooltip("Detour vote: what a bloom is worth.")]
        public string VoteGainBloom = "the bloom's crystals into the hold";
        [Tooltip("Detour vote: what answering a distress call is worth.")]
        public string VoteGainDistress = "a crew that will remember you";
        [Tooltip("Detour vote: what culling a pack is worth.")]
        public string VoteGainPredators = "a quieter sea for the Ark";
        [Tooltip("Detour vote: what beating a rival is worth.")]
        public string VoteGainRival = "whatever they carry";
        [Tooltip("Detour vote: the left choice (D-pad left).")]
        public string VoteDetour = "Detour";
        [Tooltip("Detour vote: the right choice (D-pad right).")]
        public string VotePressOn = "Press on";
        [Tooltip("Detour vote: a ballot for the detour.")]
        public string VoteDetourWord = "Detour";
        [Tooltip("Detour vote: a ballot to press on.")]
        public string VotePressOnWord = "Press on";
        [Tooltip("Detour vote: a seat that has not pressed.")]
        public string VoteNoBallot = "No vote";
        [Tooltip("Detour vote: the host's ballot. {choice}.")]
        public string VoteBallotHost = "{choice} - host";
        [Tooltip("Detour vote: the rule under the ballots in a party.")]
        public string VoteRuleParty = "A tie goes to the host. The AI votes with its pilot's mood.";
        [Tooltip("Detour vote: the rule alone.")]
        public string VoteRuleSolo = "Solo: one press decides. No press in 5 s: press on.";
        [Tooltip("Detour vote: how it ended, most presses. {choice}.")]
        public string VoteEndChosen = "{choice}.";
        [Tooltip("Detour vote: a tie the host broke. {choice}.")]
        public string VoteEndTie = "Tie: the host's vote wins. {choice}.";
        [Tooltip("Detour vote: nobody pressed.")]
        public string VoteEndNoPress = "No press: press on.";
        [Tooltip("Rival plate (Frogma Rev 137): the crew's faction and temper. {faction}, {temper}.")]
        public string RivalTemper = "{faction} - {temper}";
        [Tooltip("A rival crew's temper.")]
        public string TemperCareful = "Careful";
        [Tooltip("A rival crew's temper.")]
        public string TemperBold = "Bold";
        [Tooltip("A rival crew's temper.")]
        public string TemperGreedy = "Greedy";
        [Tooltip("Rival plate: a rival Ark's hold.")]
        public string RivalHold = "Hold";
        [Tooltip("Rival plate: what a runaway crew carries.")]
        public string RivalCarrying = "Carrying";
        [Tooltip("Rival plate: a rival Ark's hull.")]
        public string RivalHull = "Hull";
        [Tooltip("Rival plate: the hull share. {hull}.")]
        public string RivalHullValue = "{hull}%";
        [Tooltip("Rival plate: an escort guarding.")]
        public string RivalGuarding = "Guarding";
        [Tooltip("Rival plate: an escort silenced.")]
        public string RivalSilenced = "Silenced";
        [Tooltip("Rival plate: an escort silenced, with the time left. {time}.")]
        public string RivalSilencedFor = "Silenced - {time}";
        [Tooltip("Rival plate: a routed escort running.")]
        public string RivalRunning = "Running";
        [Tooltip("Rival plate: an escort turning back to its broken Ark.")]
        public string RivalTurningBack = "Turning back";
        [Tooltip("Rival plate: how to beat a rival Ark.")]
        public string RivalNoteArk = "Her escorts wall her hull. Silence them, then break her.";
        [Tooltip("Rival plate: a rival Ark's hull open. {count}.")]
        public string RivalNoteArkOpen = "{count} escorts silenced: her hull is open. Destroyers, now.";
        [Tooltip("Rival plate: a rival Ark broken.")]
        public string RivalNoteBroken = "Her hold is gone. The crew turns back to save her.";
        [Tooltip("Rival plate: how to beat a runaway crew.")]
        public string RivalNoteRunaway = "Silence all three at once and they run.";
        [Tooltip("Rival plate: a runaway crew partly silenced. {count}, {total}.")]
        public string RivalNoteRunawayPart = "Silence all three at once and they run. {count} of {total} down.";
        [Tooltip("Rival plate: a runaway crew routed.")]
        public string RivalNoteRouted = "All three silenced at once. They drop their haul and run.";
        [Tooltip("Feed (Frogma Rev 134 Crossing): a named voyage crosses into a cell. {place}.")]
        public string ToastCellNamed = "{place}";
        [Tooltip("Feed: the line under the cell's name. {cell}, {cells}, {sea}.")]
        public string ToastCellNamedSub = "Cell {cell} of {cells} - {sea}";
        [Tooltip("Feed: the line under the cell's name with no difficulty of its own. {cell}, {cells}.")]
        public string ToastCellNamedSubCalm = "Cell {cell} of {cells}";
        [Tooltip("Feed (Rev 134 Event): an event next door. {event}, {side}.")]
        public string ToastEventNext = "{event} to {side}";
        [Tooltip("Feed: the line under an event next door. {time}.")]
        public string ToastEventNextSub = "Next door, {time} before it is gone. Your squad will vote.";
        [Tooltip("Feed (Rev 134 Detour): the squad turned off the lane. {event}.")]
        public string ToastDetour = "Detour: {event}";
        [Tooltip("Feed: the line under a detour. {verb}.")]
        public string ToastDetourSub = "{verb} it before it is gone. The lane waits one cell over.";
        [Tooltip("Feed (Rev 134 Joins): a friend takes an AI's seat. {friend}.")]
        public string ToastJoins = "{friend} joins at the next cell";
        [Tooltip("Feed: the line under a friend joining. {place}.")]
        public string ToastJoinsSub = "They take the AI's seat as the Ark crosses into {place}.";
        [Tooltip("Feed (Rev 134 Rival): a rival crew in your cell. {name}.")]
        public string ToastRivalHere = "{name} are here";
        [Tooltip("Feed: the line under a rival crew arriving.")]
        public string ToastRivalHereSub = "Same drift, same crystals. Whatever they stow is theirs.";
        [Tooltip("Feed (Rev 134 Hostile): a rival breaking your Ark. {name}.")]
        public string ToastRivalAttack = "{name} want your hold";
        [Tooltip("Feed: the line under a rival attacking.")]
        public string ToastRivalAttackSub = "They are breaking the Ark's mass. Protectors, hold them off.";
        [Tooltip("Feed (Rev 137 ArkMeet): a rival Ark arrives. {name}.")]
        public string ToastRivalArk = "{name} sail their own Ark";
        [Tooltip("Feed: the line under a rival Ark. {ark}, {hold}.")]
        public string ToastRivalArkSub = "{ark} carries {hold} crystals. Break her hull and the hold spills.";
        [Tooltip("Feed (Rev 137 ArkOpen): a rival Ark's escorts silenced. {ark}.")]
        public string ToastRivalOpen = "{ark} is unguarded";
        [Tooltip("Feed: the line under an open hull. {count}, {time}.")]
        public string ToastRivalOpenSub = "{count} escorts are silenced for {time}. Break her hull before they recover.";
        [Tooltip("Feed (Rev 137 ArkBreak): a rival Ark broken. {ark}.")]
        public string ToastRivalBurst = "{ark}'s hold bursts";
        [Tooltip("Feed: the line under a burst hold. {count}.")]
        public string ToastRivalBurstSub = "{count} crystals drift loose. Take what you can reach before the fauna do.";
        [Tooltip("Feed (Rev 137 Runaway): a runaway crew raiding. {name}.")]
        public string ToastRunaway = "{name} are in your drift";
        [Tooltip("Feed: the line under a runaway crew.")]
        public string ToastRunawaySub = "A runaway crew: no Ark, nothing to lose. They take from your hold.";
        [Tooltip("Feed (Rev 137 Rout): a runaway crew routed. {name}.")]
        public string ToastRout = "{name} break and run";
        [Tooltip("Feed: the line under a rout. {count}.")]
        public string ToastRoutSub = "They dropped {count} crystals in the drift. Grudge raised: they will remember you.";
        [Tooltip("End board (Frogma Rev 134 Awards A): the kicker. {name}, {cells}, {time}.")]
        public string AwardsKicker = "{name} - {cells} cells - {time}";
        [Tooltip("End board: the title when the goal was met.")]
        public string AwardsTitleDone = "Voyage complete";
        [Tooltip("End board: the title when the goal was missed.")]
        public string AwardsTitleMissed = "Voyage short";
        [Tooltip("End board: the player's own card. {name}, {vessel}.")]
        public string AwardsYou = "You - {vessel}";
        [Tooltip("End board: a seat's card. {name}, {vessel}.")]
        public string AwardsSeat = "{name} - {vessel}";
        [Tooltip("End board: the word beside the pay.")]
        public string AwardsPay = "Pay";
        [Tooltip("An award: the most crystals.")]
        public string AwardTopSalvager = "Top salvager";
        [Tooltip("An award's line. {count}.")]
        public string AwardTopSalvagerLine = "{count} crystals stowed";
        [Tooltip("An award: the most hull saved.")]
        public string AwardWall = "Wall of the voyage";
        [Tooltip("An award's line. {share}.")]
        public string AwardWallLine = "{share}% of the Ark's damage stopped";
        [Tooltip("An award: the last blows on rival hulls.")]
        public string AwardRivalBreaker = "Rival breaker";
        [Tooltip("An award's line. {share}.")]
        public string AwardRivalBreakerLine = "{share}% of the rival hulls broken";
        [Tooltip("An award: the most kills.")]
        public string AwardHunter = "Hunter";
        [Tooltip("An award's line. {count}.")]
        public string AwardHunterLine = "{count} felled";
        [Tooltip("An award: a seat no other award fits.")]
        public string AwardCrew = "Steady hand";
        [Tooltip("An award's line.")]
        public string AwardCrewLine = "Sailed with her all the way";
        [Tooltip("End board, the Ark fallen (Rev 134 Lost): the kicker.")]
        public string AwardsLostKicker = "The Ark is lost";
        [Tooltip("End board, the Ark fallen: the title. {name}, {place}.")]
        public string AwardsLostTitle = "{name} ends at {place}";
        [Tooltip("End board, the Ark fallen: the line. {cell}, {cells}, {time}, {count}.")]
        public string AwardsLostLine = "Cell {cell} of {cells} - {time} - {count} crystals went down with her";
    }
}
