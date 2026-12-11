using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>The Ark Race lines (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30): its start panel, toasts, pause orders,
    /// objective box and end board. Written from Docs/Voyages/voyage_slice.json by Tools/Build/author_voyage_assets.py, like
    /// every other line.</summary>
    public partial class VoyageLines
    {
        [Tooltip("Ark Race: the voyage type on its card and briefing (a type, never the voyage's name).")]
        public string KindRace = "Ark Race";
        [Tooltip("Ark Race: the Jade Ark's name, for {ark}.")]
        public string RaceArkJade = "Jade Ark";
        [Tooltip("Ark Race: the Ruby Ark's name, for {ark}.")]
        public string RaceArkRuby = "Ruby Ark";
        [Tooltip("Ark Race: the Gold Ark's name, for {ark}.")]
        public string RaceArkGold = "Gold Ark";
        [Tooltip("Ark Race: the thicket route's name, for {route}.")]
        public string RaceRouteThicket = "The thicket";
        [Tooltip("Ark Race: the predator badlands route's name, for {route}.")]
        public string RaceRouteBadlands = "Predator badlands";
        [Tooltip("Ark Race: the kaiju water route's name, for {route}.")]
        public string RaceRouteKaiju = "Kaiju water";
        [Tooltip("Ark Race: the race's second cell, the safe stop (the voyage page and the chart name it).")]
        public string RaceCellStop = "Gullfold";
        [Tooltip("Ark Race: the line under the safe stop on the voyage page.")]
        public string RaceCellStopLine = "Every Ark stops here for a minute. Nobody can touch her.";
        [Tooltip("Ark Race: the race's third cell, the stop the squad chooses.")]
        public string RaceCellChoice = "Hookwater";
        [Tooltip("Ark Race: the line under the choice stop on the voyage page.")]
        public string RaceCellChoiceLine = "Stop here from the pause menu, or sail straight through.";
        [Tooltip("Ark Race: the Ready button.")]
        public string RaceReady = "Ready";
        [Tooltip("Ark Race: the Ready button's key.")]
        public string RaceReadyKey = "A";
        [Tooltip("Ark Race: under the panel once you are ready. {count} pilots still to press.")]
        public string RaceReadyWaiting = "Ready. Waiting for {count} more";
        [Tooltip("Ark Race with squads: under a friend's Ready panel once they are ready (the host starts the race).")]
        public string RaceReadyWaitingHost = "Ready. The race starts when every squad is ready";
        [Tooltip("Ark Race: the line under the Ready button, as the arcade games'.")]
        public string RaceReadyHint = "The race starts when every pilot is ready.";
        [Tooltip("Ark Race: shown when the count reaches zero.")]
        public string RaceGo = "GO";
        [Tooltip("Ark Race: a leg begins. {route} the Ark's route on it.")]
        public string ToastRaceLeg = "{route}";
        [Tooltip("Ark Race: under a thicket leg's toast.")]
        public string ToastRaceThicketSub = "Wind through the hoops round the flora walls. Cut the crystals out of the wall.";
        [Tooltip("Ark Race: under a badlands leg's toast.")]
        public string ToastRaceBadlandsSub = "Predators come for the hull the whole way across.";
        [Tooltip("Ark Race: under a kaiju water leg's toast.")]
        public string ToastRaceKaijuSub = "Straight and fast, but the kaiju is in the water.";
        [Tooltip("Ark Race: the Ark stops at Gullfold.")]
        public string ToastRaceStop = "GULLFOLD: ONE MINUTE";
        [Tooltip("Ark Race: under the Gullfold toast.")]
        public string ToastRaceStopSub = "Every Ark stops over the nucleus and nobody can touch her. Hold the nucleus and she heals.";
        [Tooltip("Ark Race: the Gullfold stop is over.")]
        public string ToastRaceSailOn = "SAIL ON";
        [Tooltip("Ark Race: under the sail-on toast.")]
        public string ToastRaceSailOnSub = "Out of the nucleus every Ark can be hit again.";
        [Tooltip("Ark Race: the Ark reaches Hookwater.")]
        public string ToastRaceHookwater = "HOOKWATER";
        [Tooltip("Ark Race: under the Hookwater toast when she sails through.")]
        public string ToastRaceHookwaterSub = "Stop here from the pause menu, or sail straight through.";
        [Tooltip("Ark Race: the Ark stops at Hookwater on the squad's order.")]
        public string ToastRaceAnchored = "STOPPED AT HOOKWATER";
        [Tooltip("Ark Race: under the Hookwater stop toast.")]
        public string ToastRaceAnchoredSub = "Sail on from the pause menu when you are ready.";
        [Tooltip("Ark Race: the pause menu's order to stop at Hookwater.")]
        public string PauseRaceStop = "Stop at Hookwater";
        [Tooltip("Ark Race: the pause menu's order to cancel the Hookwater stop.")]
        public string PauseRaceStopCancel = "Sail through Hookwater";
        [Tooltip("Ark Race: the pause menu's order to leave Hookwater.")]
        public string PauseRaceSailOn = "Sail on";
        [Tooltip("Ark Race: the first Ark reached Gullbone and the window opened.")]
        public string ToastRaceBank = "GULLBONE: ONE MINUTE TO BANK";
        [Tooltip("Ark Race: under the window toast. {ark} the first in.")]
        public string ToastRaceBankSub = "{ark} is in first. Bank every crystal you carry before the window shuts.";
        [Tooltip("Ark Race: an Ark reached Gullbone after the first. {ark}.")]
        public string ToastRaceArkIn = "{ark} IS IN";
        [Tooltip("Ark Race: under the arrival toast. {time} left in the window.")]
        public string ToastRaceArkInSub = "{time} left to bank.";
        [Tooltip("Ark Race: an Ark's hull fell below the line. {ark}.")]
        public string ToastRaceArkOut = "{ark} IS OUT";
        [Tooltip("Ark Race: under the out toast. {line} the out line.")]
        public string ToastRaceArkOutSub = "Her hull fell below {line}%. Her squad scores nothing.";
        [Tooltip("Ark Race: your Ark is near the out line. {hull}.")]
        public string ToastRaceHullLow = "HULL AT {hull}%";
        [Tooltip("Ark Race: under the hull warning. {line}.")]
        public string ToastRaceHullLowSub = "Below {line}% you are out. Tiger Moth dust grows her plates back.";
        [Tooltip("Ark Race: the race plate's kicker (top right, every Ark's standing).")]
        public string RaceBoardKicker = "The race";
        [Tooltip("Ark Race: your Ark's name on the race plate. {ark}.")]
        public string RaceBoardYou = "{ark} (you)";
        [Tooltip("Ark Race: an Ark's crystals banked on the race plate. {hold}.")]
        public string RaceBoardHold = "{hold}";
        [Tooltip("Ark Race: an Ark's hull on the race plate. {hull}.")]
        public string RaceBoardHull = "{hull}%";
        [Tooltip("Ark Race: an Ark at the line before the gun.")]
        public string RaceBoardHeld = "At the line";
        [Tooltip("Ark Race: an Ark sailing in to the first cell. {place}.")]
        public string RaceBoardRunIn = "To {place}";
        [Tooltip("Ark Race: an Ark under way. {leg} {route}.")]
        public string RaceBoardLeg = "Leg {leg} - {route}";
        [Tooltip("Ark Race: an Ark stopped at the safe cell. {place} {time}.")]
        public string RaceBoardStop = "Safe at {place} - {time}";
        [Tooltip("Ark Race: an Ark stopped at the choice cell. {place}.")]
        public string RaceBoardAnchored = "Stopped at {place}";
        [Tooltip("Ark Race: an Ark in the last cell. {place}.")]
        public string RaceBoardIn = "In {place}";
        [Tooltip("Ark Race: an Ark below the out line.")]
        public string RaceBoardOut = "Out of the race";
        [Tooltip("Ark Race: the objective box's goal. {to}.")]
        public string ObjectiveRaceGoal = "Bank the most crystals at {to}";
        [Tooltip("Ark Race: the objective strip's figure. {place} your place, {arks} the Arks.")]
        public string ObjectiveRaceFigure = "{place} of {arks}";
        [Tooltip("Ark Race: the strip while every Ark is held.")]
        public string ObjectiveRaceHeld = "Press Ready to start";
        [Tooltip("Ark Race: the strip during the count. {seconds}.")]
        public string ObjectiveRaceCount = "Starting in {seconds}";
        [Tooltip("Ark Race: the strip under way. {route} {leg} {hold}.")]
        public string ObjectiveRaceRoute = "{route} - leg {leg} of 3 - {hold} banked";
        [Tooltip("Ark Race: the strip at the Gullfold stop. {time}.")]
        public string ObjectiveRaceStop = "Safe at Gullfold - sails in {time}";
        [Tooltip("Ark Race: the strip while stopped at Hookwater.")]
        public string ObjectiveRaceAnchored = "Stopped at Hookwater - Sail on from the pause menu";
        [Tooltip("Ark Race: the strip in Gullbone's window. {time} {hold}.")]
        public string ObjectiveRaceBank = "Bank what you carry - {time} left - {hold} banked";
        [Tooltip("Ark Race: the strip once another Ark opened the window. {time}.")]
        public string ObjectiveRaceWaitBank = "Get to Gullbone - {time} left to bank";
        [Tooltip("Ark Race: the strip when the hull is near the out line. {hull} {line}.")]
        public string ObjectiveRaceHull = "Hull {hull}% - out below {line}%";
        [Tooltip("Ark Race: the end board's title when you win. {to}.")]
        public string ScoreRaceTitle = "You won the race to {to}";
        [Tooltip("Ark Race: the end board's title when another Ark wins. {ark}.")]
        public string ScoreRaceLostTitle = "{ark} won the race";
        [Tooltip("Ark Race: the end board's title when your Ark fell below the line.")]
        public string ScoreRaceOutTitle = "Out of the race";
        [Tooltip("Ark Race: the end board's title when no Ark was left.")]
        public string ScoreRaceNoneTitle = "Every Ark is out";
        [Tooltip("Ark Race: the end board's stats. {name} {standings} {time}.")]
        public string ScoreRaceStats = "{name} - {standings} - {time}";
        [Tooltip("Ark Race: one Ark in the standings. {ark} {hold}.")]
        public string ScoreRaceStanding = "{ark} {hold}";
        [Tooltip("Ark Race: an Ark that was out, in the standings. {ark}.")]
        public string ScoreRaceStandingOut = "{ark} out";
        [Tooltip("Ark Race: between the Arks in the standings.")]
        public string ScoreRaceStandingSeparator = " / ";
        [Tooltip("Ark Race: the end board's way out.")]
        public string ScoreRaceFinish = "Finish";
        [Tooltip("Ark Race: under Finish.")]
        public string ScoreRaceFinishLine = "Back to Voyages";
        [Tooltip("Ark Race: the end board's call to race again.")]
        public string ScoreRaceAgain = "Race again";
        [Tooltip("Ark Race: under Race again.")]
        public string ScoreRaceAgainLine = "The routes dealt again";
        [Tooltip("Ark Race: the race strip before GO: the first leg's routes.")]
        public string RaceStripStart = "Leg 1 - {route} for you, {other1} and {other2} for them";
        [Tooltip("Ark Race: the race strip while the Arks run in to the start.")]
        public string RaceStripRunIn = "To {place} - the start";
        [Tooltip("Ark Race: the race strip on a leg.")]
        public string RaceStripLeg = "Leg {leg} of 3 - {route} - hoop {hoop} of 3";
        [Tooltip("Ark Race: the race strip in Gullfold's stop.")]
        public string RaceStripStop = "{place} - every Ark stops one minute";
        [Tooltip("Ark Race: the race strip while stopped at Hookwater.")]
        public string RaceStripAnchored = "Stopped at {place}";
        [Tooltip("Ark Race: the race strip after the last hoop before Hookwater.")]
        public string RaceStripHookwater = "{place} ahead - stop or sail through";
        [Tooltip("Ark Race: the race strip once Gullbone's window is open.")]
        public string RaceStripBank = "{place} - one minute to bank";
        [Tooltip("Ark Race: the race strip once your Ark is out.")]
        public string RaceStripOut = "Out of the race";
        [Tooltip("Ark Race: the race map panel's title.")]
        public string RaceMapTitle = "Race map";
        [Tooltip("Ark Race: beside your Ark on the race map.")]
        public string RaceMapYou = "You";
        [Tooltip("Ark Race: the orders panel's title.")]
        public string RaceOrdersTitle = "Orders";
        [Tooltip("Ark Race: the key that gives the race's order (held; D-pad up on a pad).")]
        public string RaceOrderKey = "H";
        [Tooltip("Ark Race: the key that slides the race panels off and back.")]
        public string RacePanelsKey = "M";
        [Tooltip("Ark Race: the orders row for the panels key.")]
        public string RacePanelsHide = "Hide the race panels";
        [Tooltip("Ark Race: the pause key on the orders panel.")]
        public string RaceMenuKey = "Menu";
        [Tooltip("Ark Race: the orders row for the pause key.")]
        public string RaceMenuOrders = "Race map and orders";
        [Tooltip("Ark Race: the hold prompt after the last hoop before Hookwater.")]
        public string RaceHoldStop = "Hold to stop at {place}";
        [Tooltip("Ark Race: under the hold prompt to stop.")]
        public string RaceHoldStopLine = "Do nothing and she sails straight through";
        [Tooltip("Ark Race: the hold prompt once ordered to stop.")]
        public string RaceHoldCancel = "Hold to sail through {place}";
        [Tooltip("Ark Race: under the hold prompt to cancel the stop.")]
        public string RaceHoldCancelLine = "She stops in {place} and heals while your squad holds the nucleus";
        [Tooltip("Ark Race: the hold prompt while stopped at Hookwater.")]
        public string RaceHoldSailOn = "Hold to sail on";
        [Tooltip("Ark Race: under the hold prompt to sail on.")]
        public string RaceHoldSailOnLine = "She heals in {place} while your squad holds the nucleus";
        [Tooltip("Ark Race: over the bank window's clock at the top.")]
        public string RaceBankKicker = "Window shuts in";
        [Tooltip("Ark Race: under the Ready button.")]
        public string RaceHeldLine = "Every vessel is held at the line until GO";
        [Tooltip("Ark Race: the pause menu's race map legend, the lime hoop.")]
        public string RaceLegendNext = "Your next hoop";
        [Tooltip("Ark Race: the pause menu's race map legend, the hoops ahead.")]
        public string RaceLegendHoops = "Hoops still to sail";
        [Tooltip("Ark Race: the pause menu's race map legend, the hoops behind.")]
        public string RaceLegendPassed = "Passed hoops are gone";

        // Round 5 (Shombith, 2026-12-03): the boost, the pass calls, the finish card and the race end board.
        [Tooltip("Ark Race round 5: the toast as banked crystals give your Ark a boost.")]
        public string ToastRaceBoost = "ARK BOOST";
        [Tooltip("Under the boost toast ({count} crystals banked, {seconds} of the boost).")]
        public string ToastRaceBoostSub = "{count} crystals banked - {seconds} seconds of speed";
        [Tooltip("Ark Race: the boost bar under the strip, crystals still to bank for the next boost ({left}).")]
        public string RaceBoostIn = "Boost in {left}";
        [Tooltip("Ark Race: the boost bar while your Ark boosts.")]
        public string RaceBoostOn = "Boost";
        [Tooltip("Ark Race: the toast as another Ark passes yours ({ark}).")]
        public string ToastRacePassYou = "{ark} PASSES YOU";
        [Tooltip("Ark Race: the toast as your Ark passes another ({ark}).")]
        public string ToastRaceYouPass = "YOU PASS {ark}";
        [Tooltip("Ark Race: the toast as one of the other Arks passes the other ({ark} passes {other}).")]
        public string ToastRacePass = "{ark} PASSES {other}";
        [Tooltip("Under every pass toast: your place on the water now ({place}, a RacePlace word).")]
        public string ToastRacePassSub = "You are {place} on the water";
        [Tooltip("Ark Race: the word for first place.")]
        public string RacePlace1 = "1st";
        [Tooltip("Ark Race: the word for second place.")]
        public string RacePlace2 = "2nd";
        [Tooltip("Ark Race: the word for third place.")]
        public string RacePlace3 = "3rd";
        [Tooltip("Ark Race: the word for an Ark out of the race, where a place would be.")]
        public string RacePlaceOut = "Out";
        [Tooltip("Ark Race: over the finish card as your Ark comes into the last cell ({cell}, upper case).")]
        public string RaceFinishKicker = "{cell}";
        [Tooltip("Ark Race: the finish card's big line ({place}, a RacePlace word).")]
        public string RaceFinishTitle = "{place}";
        [Tooltip("Ark Race: under the finish card ({time} the race clock she came in at, {hold} your banked crystals, {left} the bank window).")]
        public string RaceFinishLine = "In at {time} - {hold} crystals banked - the bank shuts in {left}";
        [Tooltip("Ark Race end board: over the title ({name} the voyage, {time} the race clock).")]
        public string RaceEndKicker = "{name} - {time}";
        [Tooltip("Ark Race end board: the title when your Ark won.")]
        public string RaceEndTitleWon = "1st - you won the race";
        [Tooltip("Ark Race end board: the title when another Ark won ({place} yours, {ark} the winner).")]
        public string RaceEndTitle = "{place} - {ark} won the race";
        [Tooltip("Ark Race end board: the title when your Ark went out ({ark} the winner).")]
        public string RaceEndTitleOut = "Out of the race - {ark} won";
        [Tooltip("Ark Race end board: beside an Ark's banked count.")]
        public string RaceEndBanked = "crystals banked";
        [Tooltip("Ark Race end board: beside an out Ark's banked count.")]
        public string RaceEndBankedOut = "crystals banked - scores 0";
        [Tooltip("Ark Race end board: under an Ark's name, when she came in ({place} the last cell, {time}).")]
        public string RaceEndIn = "In at {place} {time}";
        [Tooltip("Ark Race end board: under your Ark's name, when she came in.")]
        public string RaceEndInYou = "In at {place} {time} - you";
        [Tooltip("Ark Race end board: under an out Ark's name ({leg}, {hull} percent).")]
        public string RaceEndOut = "Out on leg {leg} (hull {hull}%)";
        [Tooltip("Ark Race end board: under an Ark still sailing when the window shut.")]
        public string RaceEndSailing = "Still sailing";
        [Tooltip("Ark Race end board: the crew column's head.")]
        public string RaceEndCrew = "Crew";
        [Tooltip("Ark Race end board: the collected column's head.")]
        public string RaceEndCollected = "Collected";
        [Tooltip("Ark Race end board: under your own vessel.")]
        public string RaceEndYou = "You";
        [Tooltip("Ark Race end board: under a wingmate's vessel.")]
        public string RaceEndWingmate = "Wingmate";
        [Tooltip("Ark Race end board: under an AI crew vessel of another Ark.")]
        public string RaceEndAi = "AI";
        [Tooltip("Ark Race end board: under a party friend's vessel.")]
        public string RaceEndFriend = "Friend";
        [Tooltip("Ark Race end board: the top haul of the race, on its Ark's card ({vessel}, {count}).")]
        public string RaceEndTop = "Top haul of the race: {vessel}, {count}";
        [Tooltip("Ark Race end board: your own best vessel, on your Ark's card ({vessel}, {count}).")]
        public string RaceEndBest = "Your best: {vessel}, {count}";
        // Three squads racing their own Arks (Shombith, 2026-12-08; Frogma Rev 181, picked Lobby A, HUD C, End A).
        [Tooltip("Ark Race HUD C: over the rival feed.")]
        public string RaceCallsHead = "Rivals";
        [Tooltip("Ark Race HUD C: another Ark banked crystals ({ark}, {count} just banked, {hold} her hold now).")]
        public string RaceCallBanked = "{ark} banked {count}";
        [Tooltip("Ark Race HUD C: another Ark passed one ({ark} passed {other}).")]
        public string RaceCallPass = "{ark} passed {other}";
        [Tooltip("Ark Race HUD C: {other} in a pass call when it is your Ark.")]
        public string RaceCallYou = "you";
        [Tooltip("Ark Race HUD C: another Ark went out ({ark}).")]
        public string RaceCallOut = "{ark} is out";
        [Tooltip("Ark Race HUD C: another Ark came into the last cell ({ark}).")]
        public string RaceCallIn = "{ark} is in";
        [Tooltip("Ark Race HUD C: the route line of a standings row when people race for that Ark ({route}, {count} people).")]
        public string RaceBoardRoutePeople = "{route} - {count} aboard";
        [Tooltip("Ark Race lobby A: over the Arks on the Your Ark page (the host and every friend pick the Ark they race for).")]
        public string RaceSquadHead = "JOIN AN ARK";
        [Tooltip("Ark Race lobby A: an Ark's chip ({ark} its name, {count} the people racing for her).")]
        public string RaceSquadChip = "{ark} {count}";
        [Tooltip("Ark Race lobby A: under the Arks, the people racing for each ({ark}: {names}); an empty Ark is left out.")]
        public string RaceSquadPeople = "{ark}: {names}";
        [Tooltip("Ark Race lobby A: between the squads in the people line.")]
        public string RaceSquadSeparator = "   ";
        [Tooltip("Ark Race end A: under an Ark on the podium ({count} people raced for her).")]
        public string RaceEndPeople = "{count} aboard";
    }
}
