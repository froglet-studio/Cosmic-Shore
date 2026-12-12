using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>The Lamplighter at Lastlight lines (Docs/Voyages/LAMPLIGHTER.md; Shombith, 2026-12-08, Frogma Rev 180 A and
    /// HUD A): its toasts, objective strip, briefing fork and end board. Written from Docs/Voyages/voyage_slice.json by
    /// Tools/Build/author_voyage_assets.py, like every other line.</summary>
    public partial class VoyageLines
    {
        [Tooltip("Lamplighter: the squad reaches her at Lastlight.")]
        public string ToastLampMet = "THE LAMPLIGHTER LIES DARK";
        [Tooltip("Lamplighter (Mend her): under the met toast.")]
        public string ToastLampMetMend = "Her hold spilled across the cell. Bank six of every element back in her.";
        [Tooltip("Lamplighter (Strip her): under the met toast.")]
        public string ToastLampMetStrip = "Break her plates. When she breaks, her Lamp falls out of her well.";
        [Tooltip("Mend her: one element of her hold is full. {element}.")]
        public string ToastLampElement = "{element} IS FULL";
        [Tooltip("Mend her: under the element toast. {left} elements still short.")]
        public string ToastLampElementSub = "{left} more elements and she relights.";
        [Tooltip("Mend her: every element banked, she relights.")]
        public string ToastLampRelit = "SHE RELIGHTS";
        [Tooltip("Mend her: under the relit toast.")]
        public string ToastLampRelitSub = "The Lamplighter burns again. The Company pays.";
        [Tooltip("Strip her: her hull broke at its break line.")]
        public string ToastLampBroke = "SHE BREAKS";
        [Tooltip("Strip her: under the broke toast.")]
        public string ToastLampBrokeSub = "Her hold bursts and her Lamp floats free. Take it to your Ark.";
        [Tooltip("Strip her: a seat took her Lamp. {name} the seat.")]
        public string ToastLampTaken = "{name} HAS THE LAMP";
        [Tooltip("Strip her: under the taken toast.")]
        public string ToastLampTakenSub = "Carry it to your Ark.";
        [Tooltip("Strip her: the carrier was silenced and the Lamp floats loose.")]
        public string ToastLampDropped = "THE LAMP IS LOOSE";
        [Tooltip("Strip her: under the dropped toast.")]
        public string ToastLampDroppedSub = "Take it back before the Dark does.";
        [Tooltip("Strip her: the Lamp reached the squad's Ark.")]
        public string ToastLampBanked = "LAMP BANKED";
        [Tooltip("Strip her: under the banked toast.")]
        public string ToastLampBankedSub = "The Lamplighter goes dark for good. Your crew will remember this.";
        [Tooltip("Lamplighter: her clock ran out (the Dark took her).")]
        public string ToastLampLost = "THE DARK TOOK HER";
        [Tooltip("Lamplighter: under the lost toast.")]
        public string ToastLampLostSub = "The Lamplighter sank into the Dark.";
        [Tooltip("Lamplighter: the objective box's goal line. {to}.")]
        public string ObjectiveLampGoal = "The Lamplighter at {to}";
        [Tooltip("Lamplighter: the strip on the way. {to}.")]
        public string ObjectiveLampReach = "The Lamplighter lies dark at {to}. Get there.";
        [Tooltip("Mend her: the strip at her. {banked} crystals banked in her, {goal} asked.")]
        public string ObjectiveLampMend = "Bank her hold back in her: {banked} of {goal}";
        [Tooltip("Mend her: the strip while you carry crystals. {carried}.")]
        public string ObjectiveLampMendCarried = "Carrying {carried}. Fly them to her hold.";
        [Tooltip("Strip her: the strip while her hull stands. {hull} and {breakAt} as percentages.")]
        public string ObjectiveLampStrip = "Break her plates: {hull} of her hull left, she breaks at {breakAt}";
        [Tooltip("Strip her: the strip while the Lamp floats loose.")]
        public string ObjectiveLampLoose = "Her Lamp floats loose. Take it to your Ark.";
        [Tooltip("Strip her: the strip while a seat carries the Lamp. {name}.")]
        public string ObjectiveLampCarried = "{name} carries her Lamp to the Ark";
        [Tooltip("Strip her: the strip while you carry the Lamp.")]
        public string ObjectiveLampCarriedYou = "You carry her Lamp. Fly it to the Ark.";
        [Tooltip("Lamplighter: her clock on the objective box. {time}.")]
        public string ObjectiveLampFigure = "{time} before the Dark takes her";
        [Tooltip("End board: she was mended.")]
        public string ScoreLampMendTitle = "The Lamplighter relit";
        [Tooltip("End board: she was stripped and the Lamp banked.")]
        public string ScoreLampStripTitle = "The Lamplighter stripped";
        [Tooltip("End board: the clock ran out.")]
        public string ScoreLampLostTitle = "The Lamplighter lost to the Dark";
        [Tooltip("End board's stats line. {name} the voyage, {path} the path's button words, {banked} crystals banked in her.")]
        public string ScoreLampStats = "{name} - {path} - {banked} crystals banked in her";
        [Tooltip("End board: the Lamp reward row (Strip her won).")]
        public string ScoreLampLamp = "The Lamplighter's Lamp, in your hold";
        [Tooltip("End board: the crew's mood line. {moves} the pilots' moves, joined.")]
        public string ScoreLampMood = "The crew's mood: {moves}";
        [Tooltip("End board: one pilot's move. {name}, {delta} (+2, -3).")]
        public string ScoreLampMove = "{name} {delta}";
        [Tooltip("End board: a pilot whose morale reaches 0. {name}.")]
        public string ScoreLampLeaves = "{name} leaves at the dock";
        [Tooltip("Briefing (Rev 180 A): the label over the two paths.")]
        public string BriefForkHead = "What will you do?";
        [Tooltip("Briefing: the label over the crew's mood moves.")]
        public string BriefForkMood = "The crew's mood";
        [Tooltip("Briefing: one pilot's move on the open path. {name}, {delta}.")]
        public string BriefForkMove = "{name} {delta}";
    }
}
