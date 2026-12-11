using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One Ark of an Ark Race as the screens show it (Shombith, 2026-11-30: "We should show the Opponent ark's UI as well
    /// somewhere, the pause menu does not have the UI"): the race HUD's standings (<c>VoyageRaceHud</c>) and the pause
    /// chart read it from <see cref="VoyageObjective.RaceStandings"/>, in standing order. The run words
    /// <see cref="Where"/> from the authored RaceBoard* lines.
    /// </summary>
    public struct VoyageRaceArkFix
    {
        /// <summary>The Ark's name ("Ruby Ark"; yours marked as yours).</summary>
        public string Name;
        /// <summary>Its domain's colour, from the worn colour set.</summary>
        public Color Color;
        public bool You;
        public bool Out;
        public bool Finished;
        /// <summary>Its hull, 0-1.</summary>
        public float Hull;
        /// <summary>The crystals it has banked.</summary>
        public int Hold;
        /// <summary>Where it is and what it is doing, worded ("Leg 2 - Kaiju water", "Safe at Gullfold - 0:42").</summary>
        public string Where;
        /// <summary>How far along the course it is, on the same scale as <c>VoyageCourseFix.Progress</c>, so the pause chart
        /// places it on the same line as the squad's own Ark.</summary>
        public float Progress;
        /// <summary>The route she sails now, worded ("Kaiju water"), or where she lies ("At the line").</summary>
        public string Route;
    }
}
