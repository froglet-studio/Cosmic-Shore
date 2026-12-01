using System;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The words of the three pick screens a seat on Your Ark opens (Frogma v2 Rev 149 Vessels, Pilots and Archetypes;
    /// Docs/MENU_REDESIGN_B.md section 241), held by <see cref="VoyageArchetypesSO.Pick"/>. A vessel's archetypes are only
    /// ever named primary, secondary and tertiary (Shombith, 2026-11-29: never "leads with", first, second or third).
    /// </summary>
    [Serializable]
    public class PickWords
    {
        [Header("All three")]
        [Tooltip("Over the heading: the seat and the voyage. Tokens {seat} and {voyage}.")]
        public string Kicker = "{seat}  ·  {voyage}";
        [Tooltip("Top right: before the archetype the seat is asked for.")]
        public string SeatAsked = "This seat is asked for";
        [Tooltip("A vessel's primary archetype.")]
        public string Primary = "primary";
        [Tooltip("A vessel's secondary archetype.")]
        public string Secondary = "secondary";
        [Tooltip("A vessel's tertiary archetype.")]
        public string Tertiary = "tertiary";
        [Tooltip("The tab of everything. Token {count}.")]
        public string TabAll = "All  {count}";
        [Tooltip("Under a grid that holds more than shows. Tokens {shown} and {total}.")]
        public string ScrollHint = "{shown} of {total}  ·  scroll for more";
        [Tooltip("The keycaps at the tabs' ends (the shoulders step the tabs).")]
        public string PrevTabKey = "LB";
        public string NextTabKey = "RB";
        [Tooltip("Top left of the card of what is in this seat now.")]
        public string InSeat = "In this seat";
        [Tooltip("Top left of a pilot's card who flies another seat. Token {seat}.")]
        public string InOther = "In {seat}";

        [Header("Vessels")]
        [Tooltip("The heading.")]
        public string VesselsHeading = "Choose the vessel";
        [Tooltip("The tab of the vessels that meet the seat's ask. Token {count}.")]
        public string TabMeets = "Meets the ask  {count}";
        [Tooltip("The focused vessel when its primary is the seat's ask. Token {archetype}.")]
        public string FitPrimary = "{archetype} is its primary: meets the ask.";
        [Tooltip("The focused vessel when its secondary or tertiary is the seat's ask. Tokens {archetype} and {rank}.")]
        public string FitHalf = "{archetype} is its {rank}: half the ask.";
        [Tooltip("The focused vessel when it does not have the seat's ask. Token {archetype}.")]
        public string FitNone = "No {archetype}: does not meet the ask.";
        [Tooltip("The keycap that opens Every archetype from Vessels.")]
        public string ArchetypesKey = "Y";

        [Header("Pilots")]
        [Tooltip("The tab of the pilots keen on this job.")]
        public string TabForJob = "For this job";
        [Tooltip("At the foot, left: how the pilots are ordered.")]
        public string PilotsOrder = "Keen first; who refuses is last";
        [Tooltip("Under the focused pilot's name. Tokens {callsign} and {house}.")]
        public string PilotTag = "{callsign}  ·  {house}";
        [Tooltip("What the focused pilot's callsign shows. Token {sees}.")]
        public string Sees = "Sees: {sees}";
        [Tooltip("The call to action. Token {name} (the pilot's given name).")]
        public string SeatPilot = "SEAT {name}";

        [Header("Archetypes")]
        [Tooltip("The heading.")]
        public string ArchetypesHeading = "Every archetype";
        [Tooltip("Top right of Every archetype.")]
        public string ArchetypesNote = "Each vessel has a primary archetype, a secondary, sometimes a tertiary";
        [Tooltip("On an archetype's card. Tokens {primary} and {other} (how many vessels have it as primary, and as " +
                 "secondary or tertiary).")]
        public string ArchetypeCount = "{primary} primary  ·  {other} secondary or tertiary";
        [Tooltip("On an archetype's card when no vessel has it as primary.")]
        public string NoPrimary = "No vessel has it as primary yet";
        [Tooltip("After the pictures on a card that has more primary vessels. Token {count}.")]
        public string More = "+{count}";
        [Tooltip("Over the focused archetype's primary vessels.")]
        public string PrimaryTitle = "Primary";
        [Tooltip("Before what the focused archetype counters.")]
        public string Counters = "Counters";
        [Tooltip("Before what counters the focused archetype.")]
        public string CounteredBy = "Countered by";
        [Tooltip("The call to action: Vessels on the focused archetype. Token {archetype}.")]
        public string SeeVessels = "SEE {archetype} VESSELS";
    }
}
