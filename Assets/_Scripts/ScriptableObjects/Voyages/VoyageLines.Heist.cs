using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>The Heist and Leviathan lines (Docs/Voyages/HEIST_AND_LEVIATHAN.md; Shombith, 2026-11-29): their toasts,
    /// objective box and end board. Written from Docs/Voyages/voyage_slice.json by Tools/Build/author_voyage_assets.py, like
    /// every other line.</summary>
    public partial class VoyageLines
    {
        [Tooltip("Heist: the rival Ark is met at anchor. {ark}.")]
        public string ToastHeistArk = "{ark} LIES AT ANCHOR";
        [Tooltip("Heist: under the met toast.")]
        public string ToastHeistArkSub = "Her heart burns in her reactor well. Fly in and take it.";
        [Tooltip("Heist: a seat took her heart. {name} the seat.")]
        public string ToastHeistTaken = "{name} HAS HER HEART";
        [Tooltip("Heist: under the taken toast.")]
        public string ToastHeistTakenSub = "Fly it to the Ark. Her whole crew is coming for you.";
        [Tooltip("Heist: the carrier was silenced and the heart floats loose.")]
        public string ToastHeistDropped = "THE HEART IS LOOSE";
        [Tooltip("Heist: under the dropped toast.")]
        public string ToastHeistDroppedSub = "Take it back before it flies home to her.";
        [Tooltip("Heist: a loose heart flew home to her.")]
        public string ToastHeistReturned = "THE HEART FLEW HOME";
        [Tooltip("Heist: under the returned toast. {ark}.")]
        public string ToastHeistReturnedSub = "{ark} is whole again. Go back in for it.";
        [Tooltip("Heist: the heart reached the squad's Ark.")]
        public string ToastHeistBanked = "HEART BANKED";
        [Tooltip("Heist: under the banked toast. {ark}.")]
        public string ToastHeistBankedSub = "{ark} goes dark and her hold bursts. Take what spills.";
        [Tooltip("Heist: her crew sailed her off with her heart. {ark}.")]
        public string ToastHeistEscaped = "{ark} SAILED OFF";
        [Tooltip("Heist: under the escaped toast.")]
        public string ToastHeistEscapedSub = "Her crew woke before her heart was yours.";
        [Tooltip("Heist: the objective box's goal line. {ark} {to}.")]
        public string ObjectiveHeistGoal = "Steal {ark}'s heart at {to}";
        [Tooltip("Heist: the strip line on the way. {ark} {to}.")]
        public string ObjectiveHeistReach = "{ark} lies at anchor at {to}. Get there before her crew wakes.";
        [Tooltip("Heist: the strip line while her heart is in her. {ark} {time}.")]
        public string ObjectiveHeistGuarded = "Fly into {ark} and take her heart - she sails in {time}";
        [Tooltip("Heist: the strip line while another seat carries it. {name}.")]
        public string ObjectiveHeistCarried = "{name} has her heart - cover them to the Ark!";
        [Tooltip("Heist: the strip line while you carry it.")]
        public string ObjectiveHeistCarriedYou = "You have her heart - fly it to the Ark!";
        [Tooltip("Heist: the strip line while it floats loose. {time} before it flies home.")]
        public string ObjectiveHeistLoose = "Her heart is loose - take it before it flies home in {time}";
        [Tooltip("Heist: the strip figure while her heart is in her. {time}.")]
        public string ObjectiveHeistFigure = "Sails in {time}";
        [Tooltip("Heist: the strip figure while her heart is out of her.")]
        public string ObjectiveHeistFigureOut = "Her heart is out";
        [Tooltip("Heist: the end board's title when the heart was banked. {ark}.")]
        public string ScoreHeistTitle = "{ark}'s heart is yours";
        [Tooltip("Heist: the end board's title when she sailed off. {ark}.")]
        public string ScoreHeistLostTitle = "{ark} got away";
        [Tooltip("Heist: the end board's stats line. {name} {grabs} {drops} {time}.")]
        public string ScoreHeistStats = "{name} - taken {grabs}x, dropped {drops}x - {time}";
        [Tooltip("Heist: the venture caption. {cells}.")]
        public string ScoreVentureHeist = "Steal the next heart - {cells} cells";
        [Tooltip("Leviathan: it wakes behind the Ark. {kaiju}.")]
        public string ToastLeviathanWakes = "THE {kaiju} WAKES";
        [Tooltip("Leviathan: under the wakes toast.")]
        public string ToastLeviathanWakesSub = "It follows the Ark. Lay trail across its path to draw it off her hull.";
        [Tooltip("Leviathan: it followed the Ark into another cell. {kaiju}.")]
        public string ToastLeviathanGrows = "THE {kaiju} GROWS";
        [Tooltip("Leviathan: under the grows toast.")]
        public string ToastLeviathanGrowsSub = "It is bigger in every cell it follows you into.";
        [Tooltip("Leviathan: the Ark reached the destination and it turns. {kaiju}.")]
        public string ToastLeviathanCornered = "THE {kaiju} TURNS";
        [Tooltip("Leviathan: under the cornered toast. {to}.")]
        public string ToastLeviathanCorneredSub = "{to} is the end of its water. Fell it before it sinks.";
        [Tooltip("Leviathan: it died. {kaiju}.")]
        public string ToastLeviathanFelled = "THE {kaiju} IS FELLED";
        [Tooltip("Leviathan: under the felled toast.")]
        public string ToastLeviathanFelledSub = "Every port will hear of this.";
        [Tooltip("Leviathan: its stand ran out. {kaiju}.")]
        public string ToastLeviathanEscaped = "THE {kaiju} SANK INTO THE DEEP";
        [Tooltip("Leviathan: under the escaped toast.")]
        public string ToastLeviathanEscapedSub = "It will be back, and bigger.";
        [Tooltip("Leviathan: the objective box's goal line. {kaiju} {to}.")]
        public string ObjectiveLeviathanGoal = "Lure the {kaiju} to {to} and fell it";
        [Tooltip("Leviathan: the strip line before it is in the water. {kaiju}.")]
        public string ObjectiveLeviathanWaking = "The {kaiju} is waking behind the Ark";
        [Tooltip("Leviathan: the strip line while it chases a squad trail.")]
        public string ObjectiveLeviathanLured = "It chases your trail - keep it off her hull";
        [Tooltip("Leviathan: the strip line while it goes for the Ark.")]
        public string ObjectiveLeviathanHull = "It is on her hull - lay trail across its path!";
        [Tooltip("Leviathan: the strip line at the destination. {kaiju} {time}.")]
        public string ObjectiveLeviathanCornered = "Fell the {kaiju} - it sinks in {time}";
        [Tooltip("Leviathan: the strip figure. {share} (percent of its hunt spent on trails).")]
        public string ObjectiveLeviathanFigure = "{share}% lured";
        [Tooltip("Leviathan: the end board's title when it was felled. {kaiju}.")]
        public string ScoreLeviathanTitle = "The {kaiju} is felled";
        [Tooltip("Leviathan: the end board's title when it got away. {kaiju}.")]
        public string ScoreLeviathanLostTitle = "The {kaiju} got away";
        [Tooltip("Leviathan: the end board's stats line. {name} {share} {time}.")]
        public string ScoreLeviathanStats = "{name} - lured {share}% of the time - {time}";
        [Tooltip("Leviathan: the venture caption. {cells}.")]
        public string ScoreVentureLeviathan = "Hunt the next one - {cells} cells";
    }
}
