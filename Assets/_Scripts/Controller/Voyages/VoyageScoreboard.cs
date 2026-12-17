using System.Collections.Generic;
using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The end-of-voyage scoreboard (Docs/Voyages/CRYSTAL_RUN.md §4, the Milestone 1 board on Frogma): what the voyage
    /// did, a row per seat, the rewards, and the ways out. A run fills one with numbers only; the words are the authored
    /// <c>VoyageLines</c> the view fills (<see cref="CosmicShore.UI.VoyageScoreboardView"/>). One board is open at a
    /// time; while it is, the voyage scene waits for the pilot's choice before it returns to the menu.
    /// </summary>
    public sealed class VoyageScoreboard
    {
        public enum Kind
        {
            /// <summary>A Crystal Run reached its stop: Venture further or Finish.</summary>
            CrystalRun = 0,
            /// <summary>The Ark escort reached its last world: Venture further (one difficulty up) or Finish.</summary>
            Escort = 1,
            /// <summary>The Ark docked home and everything was banked: one way out.</summary>
            Docked = 2,
            /// <summary>The Ark fell and everything aboard with it: one way out.</summary>
            Lost = 3,
            /// <summary>A Hold the Core voyage was decided at its core (held, or turned): Venture further or Finish.</summary>
            CoreHold = 4,
            /// <summary>A Bounty was decided (the warrant served, or the crew made port): Venture further or Finish.</summary>
            Bounty = 5,
            /// <summary>A Heist was decided (her heart banked, or she sailed off with it): Venture further or Finish.</summary>
            Heist = 6,
            /// <summary>A Leviathan voyage was decided (it was felled, or it sank into the deep): Venture further or Finish.</summary>
            Leviathan = 7,
            /// <summary>The Ark Race was decided (Gullbone's window shut, or the squad's Ark went out): Finish or Race again.</summary>
            ArkRace = 8,
            /// <summary>The Lamplighter at Lastlight was decided (mended, stripped, or taken by the Dark): the Dock end
            /// board (Frogma Rev 180) with the crew's mood; Finish.</summary>
            Lamplighter = 9,
        }

        /// <summary>One seat's row.</summary>
        public sealed class Row
        {
            public string Name;
            public bool You;
            public VesselClassType Vessel;
            public int Crystals;
            public int Kills;
            /// <summary>Creatures felled near the Ark: the hull this seat saved.</summary>
            public int Guarded;
            /// <summary>Filled when the board is shown (<see cref="VoyageRaid.Score"/>).</summary>
            public int Score;
            /// <summary>The share of rival hulls this seat broke, 0-1 (the last blows; Rev 137 Fall's Rival Breaker).</summary>
            public float RivalHull;
        }

        public Kind Board;
        /// <summary>The goal was met (a Crystal Run) or the Ark came through (an escort).</summary>
        public bool Succeeded;
        /// <summary>The place the voyage reached (a display name).</summary>
        public string To = string.Empty;
        /// <summary>The voyage's own name (the job's title; a type's name is never one).</summary>
        public string Name = string.Empty;

        public int Done;
        public int Goal;
        public int Cells;
        public int Difficulty;
        public int Worlds;
        public int Legs;
        public float Seconds;
        /// <summary>The Ark's hull as a share of full, and the breach line it sailed with (0 = none).</summary>
        public float Hull = 1f;
        public float Breach;
        /// <summary>Hold the Core: seconds the core was yours, of the hold's goal, and the wave reached of the waves.</summary>
        public float Held;
        public float HoldGoal;
        public int Wave;
        public int Waves;
        /// <summary>Bounty: the hunted crew's name, and how it ended (<see cref="VoyageBountyFight.Outcome"/>).</summary>
        public string Rival = string.Empty;
        public VoyageBountyFight.Outcome BountyEnd;
        /// <summary>Heist: the rival Ark's name, and how often her heart was taken and dropped.</summary>
        public string RivalArk = string.Empty;
        public int Grabs;
        public int Drops;
        /// <summary>Leviathan: the kaiju's name, and the share of its hunt the squad's trails drew off the Ark (0-1).</summary>
        public string Kaiju = string.Empty;
        public float Lured;
        /// <summary>Lamplighter: the path sailed and its button words ("Strip her"), crystals banked in her (a mend), the
        /// Lamp banked (a strip, won), and what the voyage does to the crew's mood by their houses (Frogma Rev 180 Dock).</summary>
        public LampPath LampPath;
        public string LampPathName = string.Empty;
        public int LampBanked;
        public bool Lamp;
        public readonly List<CosmicShore.Core.CrewMoraleStore.ConscienceLine> LampMoods = new();
        /// <summary>Ark Race: the winning Ark's name (empty when every Ark went out), whether the squad's own Ark went out,
        /// and the standings already worded ("Jade Ark 44 / Ruby Ark 39 / Gold Ark out").</summary>
        public string RaceWinner = string.Empty;
        public bool RaceOut;
        public string RaceStandings = string.Empty;
        /// <summary>Ark Race: every Ark in finishing order with her crew and what each vessel collected (the race board,
        /// Shombith 2026-12-03: "the end game scoreboard to be interesting about AI vessels as well how much they
        /// collected"). Empty on any other board.</summary>
        public readonly List<RaceArk> RaceArks = new();

        /// <summary>Who flew a vessel of a race crew.</summary>
        public enum RaceSeatKind
        {
            You = 0,
            Wingmate = 1,
            Ai = 2,
            Friend = 3,
        }

        /// <summary>One vessel of an Ark's crew and the crystals it collected (banked and still carried).</summary>
        public sealed class RaceSeat
        {
            public VesselClassType Vessel;
            public RaceSeatKind Who;
            public int Crystals;
            /// <summary>A person's name (you, a friend, a person of another squad); empty for an AI.</summary>
            public string Name = string.Empty;
        }

        /// <summary>One Ark at the end of the race: her place (0: out), name, colour (traced through the colour set by the
        /// run), what she banked, when she came in or the leg she went out on, and her crew.</summary>
        public sealed class RaceArk
        {
            public string Name = string.Empty;
            public UnityEngine.Color Color = UnityEngine.Color.white;
            public int Place;
            public int Hold;
            public bool You;
            public bool Out;
            public bool Finished;
            /// <summary>Race seconds when she came in (finished) or went out.</summary>
            public float At;
            /// <summary>The leg she went out on (1-3), and her hull then (0-1).</summary>
            public int OutLeg;
            public float OutHull;
            /// <summary>How many people raced for her (the Ark Race's squads; the rest of her crew is AI).</summary>
            public int People;
            public readonly List<RaceSeat> Crew = new();
        }

        public readonly List<Row> Rows = new();
        /// <summary>A named voyage's places in order, for the run line over the awards (Frogma Rev 134 Awards A): where it
        /// left from, then each cell's name. Empty draws no line.</summary>
        public readonly List<string> Stops = new();
        /// <summary>The cell where the Ark fell (1-based) and its name (Rev 134 Lost: "ends at Ashwater"); 0 when it did not.</summary>
        public int LostCell;
        public string LostAt = string.Empty;
        /// <summary>Crystals stolen (a Crystal Run) or banked (docked), by element (index = (int)Element).</summary>
        public readonly int[] Crystals = new int[(int)Element.Omni + 1];
        /// <summary>The job's or the escort's pay, owed until the Ark docks home.</summary>
        public int Pay;
        /// <summary>True once docked: nothing is at stake any more.</summary>
        public bool Banked;

        /// <summary>The next run if the squad ventures further: its goal and cells, or the escort's difficulty.</summary>
        public int NextGoal;
        public int NextCells;
        public int NextDifficulty;

        /// <summary>The buttons: null hides one. A board with neither Venture nor Finish shows its one way out (Close).</summary>
        public System.Action Venture;
        public System.Action Finish;
        public System.Action Close;
        /// <summary>A met Crystal Run: bank everything here and end the voyage (null hides it). With it on the board,
        /// <see cref="Finish"/> is the escort home that pays <see cref="HomeRewardScale"/> times.</summary>
        public System.Action FinishHere;
        public float HomeRewardScale = 1f;
        /// <summary>A lost Ark's way back in: the same voyage with a fresh Ark (null hides it).</summary>
        public System.Action TryAgain;
        /// <summary>A party friend's board (Docs/Voyages/PARTY.md §5): the host chooses what next, so it offers no choice of
        /// its own, only a way to close it and keep flying; the host's next leg (or the end) reaches the voyage anyway.</summary>
        public bool Following;

        /// <summary>The run's pilot, one line in their voice under the kicker (the authored ScoreQuote lines); empty shows
        /// nothing.</summary>
        public string Quote = string.Empty;

        /// <summary>The crystals of every element on the board.</summary>
        public int CrystalTotal
        {
            get
            {
                int n = 0;
                foreach (var c in Crystals) n += c;
                return n;
            }
        }

        // ── The one open board ──────────────────────────────────────────────

        static VoyageScoreboard s_current;
        static int s_closedFrame = -1;

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_current = null;
            s_closedFrame = -1;
            Changed = null;
        }

        /// <summary>The board on screen, or null.</summary>
        public static VoyageScoreboard Current => s_current;

        /// <summary>True while a board waits for the pilot's choice.</summary>
        public static bool IsOpen => s_current != null;

        /// <summary>True while a board is up, and through the rest of the frame it closed in: the key that chose on it (B /
        /// Escape is Finish) is still "pressed this frame" for every other reader, and the pause menu read it as a pause
        /// (Shombith, 2026-11-29: "when I press finish nothing happens", the game paused on the same press).</summary>
        public static bool HoldsInput => s_current != null || s_closedFrame == UnityEngine.Time.frameCount;

        /// <summary>A board was shown, or the open one closed (null).</summary>
        public static event System.Action<VoyageScoreboard> Changed;

        /// <summary>Put <paramref name="board"/> on screen (replacing any other).</summary>
        public static void Show(VoyageScoreboard board)
        {
            if (board == null) return;
            if (board.Venture == null && board.Finish == null && board.Close == null) board.Close = () => { };
            var def = CosmicShore.ScriptableObjects.VoyageToyDefinitionSO.Load();
            foreach (var row in board.Rows)
                row.Score = def ? VoyageRaid.Score(row.Crystals, row.Kills, row.Guarded, def.ScorePerCrystal, def.ScorePerKill,
                    def.ScorePerGuard) : 0;
            if (def) VoyageToasts.PlayUi(def.ScoreboardSound);
            s_current = board;
            Changed?.Invoke(board);
        }

        /// <summary>Take the open board down without choosing (the voyage scene is leaving).</summary>
        public static void Hide()
        {
            if (s_current == null) return;
            s_current = null;
            s_closedFrame = UnityEngine.Time.frameCount;
            Changed?.Invoke(null);
        }

        /// <summary>The pilot chose: the board closes, then the choice runs (it may show the next board).</summary>
        public static void Choose(System.Action choice)
        {
            if (s_current == null) return;
            Hide();
            choice?.Invoke();
        }
    }

    /// <summary>
    /// What the in-voyage objective box shows (Docs/Voyages/CRYSTAL_RUN.md §3; Frogma Rev 113, Hud and Run): the goal,
    /// the crystal counter with its split by element (a Crystal Run), the route's stops calm or hostile, the Ark's hull
    /// against its breach line, where the Ark is, and the assault in progress. Numbers only; the words are authored
    /// (<c>VoyageLines</c>, filled by <see cref="CosmicShore.UI.VoyageObjectiveText"/>).
    /// </summary>
    public struct VoyageObjective
    {
        public enum Kind
        {
            None = 0,
            CrystalRun = 1,
            SailingHome = 2,
            Escort = 3,
            /// <summary>Hold the Core: reach the core, then keep it yours on the clock.</summary>
            CoreHold = 4,
            /// <summary>Bounty: reach the hunted crew, then beat them before they make port.</summary>
            Bounty = 5,
            /// <summary>Heist: reach the rival Ark, take her heart, carry it to the squad's Ark.</summary>
            Heist = 6,
            /// <summary>Lure the Leviathan: keep it off the Ark with your trails, fell it at the destination.</summary>
            Leviathan = 7,
            /// <summary>The Ark Race: three Arks, three routes each, most crystals banked at the finish wins.</summary>
            ArkRace = 8,
            /// <summary>The Lamplighter at Lastlight: reach her, then mend her (bank her hold back in her) or strip her
            /// (break her, carry her Lamp to the Ark) before the Dark takes her.</summary>
            Lamplighter = 9,
        }

        public Kind Goal;
        /// <summary>Where the voyage ends (a display name): the run's stop, home, the escort's last world.</summary>
        public string To;
        /// <summary>The voyage's own name (the job's title).</summary>
        public string Name;
        public int Done;
        public int Target;
        public int[] Crystals;
        public float Hull;
        public float Breach;
        /// <summary>The stop the Ark is bound for or in, from 1, and the route's stops (0 while unknown).</summary>
        public int Cell;
        public int Cells;
        public bool Hostile;
        /// <summary>Each stop of the route, held against the squad or calm, in order (null while unknown).</summary>
        public bool[] HostileCells;
        /// <summary>Each stop's name (an escort's worlds); null or an empty entry: the stop is named by its number.</summary>
        public string[] Stops;
        /// <summary>Crystals owed and aboard, at stake until the Ark docks home.</summary>
        public int AtStake;
        /// <summary>The escort's difficulty, 1-9 (0 for a job voyage).</summary>
        public int Difficulty;

        /// <summary>The Ark is inside the stop's membrane; the name of the stop it is bound for or in.</summary>
        public bool Inside;
        public string World;
        /// <summary>The Ark may regrow plates now (inside the nucleus of a world the squad holds).</summary>
        public bool Healing;
        /// <summary>The hull lost a plate in the last few seconds.</summary>
        public bool UnderAttack;
        /// <summary>The assault on the Ark (<see cref="ArkAssaultClock"/>): its phase, the seconds left in it, and the
        /// kills that drive it off.</summary>
        public ArkAssaultPhase Assault;
        public float AssaultSeconds;
        public int AssaultKills;
        public int AssaultKillsNeeded;

        /// <summary>A Crystal Run's Ark is anchored at a cell (P1): the squad raids it until the window ends.</summary>
        public bool Anchored;
        /// <summary>Seconds before the anchored Ark sails.</summary>
        public float AnchorSeconds;
        /// <summary>The window is about to close (the horn has sounded).</summary>
        public bool AnchorClosing;
        /// <summary>Crystals the local pilot carries and has not banked at the Ark (P6).</summary>
        public int Carried;
        /// <summary>The Ark's hull is below its leak line: banked crystals are falling out of the hold.</summary>
        public bool Leaking;
        /// <summary>The hull share below which the hold leaks (for the strip's words).</summary>
        public float LeakLine;
        /// <summary>The goal is met and the pause window offers to complete the run here and set sail.</summary>
        public bool CanComplete;

        /// <summary>Hold the Core: the Ark is anchored at the core and the clock is on.</summary>
        public bool AtCore;
        /// <summary>Seconds the core has been yours, of the hold's goal.</summary>
        public float Held;
        public float HoldGoal;
        /// <summary>Your share of the nucleus against the strongest other domain, 0-1; the core is yours now.</summary>
        public float Share;
        public bool CoreYours;
        /// <summary>The wave the hold is in, of its waves.</summary>
        public int Wave;
        public int Waves;
        /// <summary>Seconds before a turned core is lost (0: not turning).</summary>
        public float TurnedLeft;

        /// <summary>Bounty: the hunted crew (and their Ark's name, empty for a runaway crew); met is true once the fight is
        /// on. Escorts silenced of all, the rival Ark's hull and where she breaks, her hull open now and for how long, and
        /// the seconds before they make port.</summary>
        public string Rival;
        public string RivalArk;
        public bool RivalMet;
        public int RivalSilenced;
        public int RivalEscorts;
        public float RivalHull;
        public float RivalBreakAt;
        public bool RivalOpen;
        public float RivalOpenSeconds;
        public float RivalLeft;

        /// <summary>Heist (<see cref="Rival"/>, <see cref="RivalArk"/>, <see cref="RivalMet"/> and <see cref="RivalLeft"/>
        /// as a Bounty's): where her heart is, the seconds before a loose heart flies home, and who carries it.</summary>
        public VoyageHeist.Phase Heart;
        public float HeartReturnLeft;
        public string Carrier;
        public bool CarrierIsYou;

        /// <summary>Leviathan: its name, whether it is in the water yet, cornered at the destination, whether it chases a
        /// squad trail now (else the Ark), the share of its hunt the trails took, and the seconds before it escapes.</summary>
        public string Kaiju;
        public bool KaijuOut;
        public bool KaijuCornered;
        public bool KaijuLured;
        public float KaijuLuredShare;
        public float KaijuLeft;

        /// <summary>Lamplighter (<see cref="RivalMet"/>: she is reached; <see cref="Carrier"/> and
        /// <see cref="CarrierIsYou"/> as a Heist's): the path, where she stands, crystals banked of the goal and what you
        /// carry (a mend), her hull and where she breaks (a strip), and the seconds before the Dark takes her.</summary>
        public LampPath LampPath;
        public VoyageLamplighter.Phase Lamp;
        public int LampBanked;
        public int LampGoal;
        public int LampCarried;
        public float LampHull;
        public float LampBreakAt;
        public float LampLeft;

        /// <summary>Ark Race: the squad's place among the Arks (from 1) and how many race, and the strip's line already
        /// worded from the authored templates (the run knows the route, the stop and the window), with whether it warns.</summary>
        public int RacePlace;
        public int RaceArks;
        public string RaceLine;
        public bool RaceThreat;
        /// <summary>Ark Race: every Ark, in standing order (the race plate and the pause chart); null otherwise.</summary>
        public VoyageRaceArkFix[] RaceStandings;
        /// <summary>Ark Race: the rival feed, newest first (HUD C), and a number that changes whenever it does.</summary>
        public System.Collections.Generic.IReadOnlyList<VoyageRaceCall> RaceCalls;
        public int RaceCallsVersion;
        /// <summary>Ark Race: the race map (the HUD draws it on its side, the pause menu across); null otherwise.</summary>
        public VoyageRaceChart RaceChart;
        /// <summary>Ark Race: the race strip's line and its clock, worded ("Leg 2 of 3 - The thicket - hoop 2 of 3", "1:12").</summary>
        public string RaceStrip;
        public string RaceClock;
        /// <summary>Ark Race: the order the squad can give now ("Stop at Hookwater", empty for none), and the hold prompt
        /// that offers it near Hookwater ("Hold to stop at Hookwater" and what that does; empty while it is not offered).</summary>
        public string RaceOrder;
        public string RaceOrderPrompt;
        public string RaceOrderLine;
        /// <summary>Ark Race: the bank window's clock while it is open (empty otherwise).</summary>
        public string RaceBankClock;
        /// <summary>Ark Race: every vessel still held at the line (the orders show Ready, not the race order).</summary>
        public bool RaceHeld;
        /// <summary>Ark Race: the boost bar under the strip (Shombith, 2026-12-03: "10 crystals banked gives it a boost for 5
        /// seconds"): its words ("Boost in 4", "BOOST"), the share toward the next boost (0-1), and the share of a boost
        /// still to run (0 when none is).</summary>
        public string RaceBoostLabel;
        public float RaceBoostToward;
        public float RaceBoost01;
        /// <summary>Ark Race: how fast it feels, 0-1 (the speed lines): a boost 1, a hoop's surge less, cruising 0.</summary>
        public float RaceSpeed01;
        /// <summary>Ark Race: the finish card as the squad's Ark comes into Gullbone (empty hides it).</summary>
        public string RaceFinishKicker;
        public string RaceFinishTitle;
        public string RaceFinishLine;

        /// <summary>Copy the Ark's live state from an escort or a job voyage's <see cref="ArkEscortStatus"/>.</summary>
        public void TakeArk(in ArkEscortStatus s)
        {
            Inside = s.InsideWorld;
            Healing = s.Healing;
            UnderAttack = s.UnderAttack;
            Assault = s.Assault;
            AssaultSeconds = s.AssaultSecondsLeft;
            AssaultKills = s.AssaultKills;
            AssaultKillsNeeded = s.AssaultKillsNeeded;
        }

        /// <summary>Whatever is under way that has an objective to show (null when nothing is).</summary>
        public static IVoyageObjectiveSource Source { get; set; }

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => Source = null;
    }

    /// <summary>A voyage under way that the objective box can read.</summary>
    public interface IVoyageObjectiveSource
    {
        /// <summary>False when there is nothing to show right now (between jobs, before the Ark is underway).</summary>
        bool TryGetObjective(out VoyageObjective objective);
    }

    /// <summary>
    /// The voyage's toasts (Frogma Rev 113, Compare: picked by Shombith, 2026-11-16) go through the run's one banner path
    /// (<see cref="ArkwayRun.ShowBanner(string,float,ArkwayVoyageHud.Mood,string)"/>): a few seconds each, top centre,
    /// one at a time, a bold line and an optional line under it, an event, a threat or something good. This only adds the
    /// mood's sound (an empty slot on <see cref="CosmicShore.ScriptableObjects.VoyageToyDefinitionSO"/> plays nothing).
    /// The objective box holds what stays true; a toast marks what just changed. The words are authored.
    /// </summary>
    public static class VoyageToasts
    {
        public const float Seconds = 3.5f;

        /// <summary>Raise a toast on <paramref name="sea"/>; an empty line shows nothing (that is how a line is
        /// deleted).</summary>
        public static void Show(ArkwayRun sea, ArkwayVoyageHud.Mood mood, string line, string under = null,
            float seconds = Seconds)
        {
            if (!sea || string.IsNullOrEmpty(line)) return;
            sea.ShowBanner(line, seconds, mood, under);
            var def = CosmicShore.ScriptableObjects.VoyageToyDefinitionSO.Load();
            if (!def) return;
            var sound = mood switch
            {
                ArkwayVoyageHud.Mood.Threat => def.ToastThreatSound,
                ArkwayVoyageHud.Mood.Good => def.ToastGoodSound,
                _ => def.ToastEventSound,
            };
            PlayUi(sound);
        }

        /// <summary>A screen sound: a one-shot at the listener (an empty slot plays nothing).</summary>
        public static void PlayUi(FMODUnity.EventReference sound)
        {
            if (sound.IsNull) return;
            var cam = UnityEngine.Camera.main;
            CosmicShore.Gameplay.Audio.FMODOneShotVolumeHelper.PlaySFXOneShot(sound,
                cam ? cam.transform.position : UnityEngine.Vector3.zero, 1f);
        }
    }
}
