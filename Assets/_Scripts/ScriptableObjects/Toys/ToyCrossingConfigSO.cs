using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// The Vessel Changer's crossing (Loop Atlas toy.changers / hole toybox 0; <see cref="ToyCrossingRules"/>): how long
    /// a picked hull is flown before its Time game is offered, the offer's words, and which arcade card is each hull's
    /// Time game. One asset at <c>Assets/Resources/ToyCrossingConfig.asset</c>. Every word is authored here; an empty
    /// offer line shows no offer.
    ///
    /// <para>The hull-to-game table is the game kit's Time column (<c>python3 Tools/Build/elemental_loop.py</c>,
    /// <c>Docs/ElementalLoop/STATUS.md</c>): a hull with no row (the Starling has no Time game yet) is never offered
    /// anything. A new Time game is one row here.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "ToyCrossingConfig", menuName = "ScriptableObjects/Toys/Toy Crossing Config")]
    public class ToyCrossingConfigSO : ScriptableObject
    {
        public const string ResourcePath = "ToyCrossingConfig";

        [Serializable]
        public struct HullTimeGame
        {
            [Tooltip("The hull picked in the Vessel Changer.")]
            public VesselClassType Hull;

            [Tooltip("Its Time arcade game (the game kit's Time column); the card is found in the arcade list below.")]
            public GameModes TimeGame;
        }

        [Header("When")]
        [Tooltip("Seconds of freestyle flight in a hull picked in the Vessel Changer before its Time game is offered " +
                 "(summed over the sitting's flights in that hull). The offer shows when the flight that crosses this ends.")]
        [SerializeField, Min(1f)] float secondsInHull = 120f;

        [Tooltip("The intensity the offered Time game opens on.")]
        [SerializeField, Range(1, 4)] int offerIntensity = 1;

        [Tooltip("Seconds the offer stays up before it hides by itself (hiding is the same as Not now).")]
        [SerializeField, Min(1f)] float showSeconds = 10f;

        [Header("Where the offer goes")]
        [Tooltip("Every arcade card: each hull's Time game is found here by its mode.")]
        [SerializeField] SO_GameList arcadeGames;

        [Tooltip("Each hull's Time game. A hull missing here is never offered anything.")]
        [SerializeField] List<HullTimeGame> timeGames = new();

        [Header("Words")]
        [Tooltip("The offer. {hull} is the hull's name.")]
        [SerializeField] string offerLine = "Race the {hull}'s Time game";

        [Tooltip("The line under the offer. {game} is the card's name, {intensity} the intensity it opens on.")]
        [SerializeField] string detailLine = "{game} at Intensity {intensity}";

        public float SecondsInHull => secondsInHull;
        public int OfferIntensity => offerIntensity;
        public float ShowSeconds => showSeconds;
        public string OfferLine => offerLine;
        public string DetailLine => detailLine;

        /// <summary>The Time game card for <paramref name="hull"/>, or false (quietly) when it has none.</summary>
        public bool TryGetTimeGame(VesselClassType hull, out SO_ArcadeGame card)
        {
            card = null;
            if (!arcadeGames || arcadeGames.Games == null || timeGames == null) return false;
            foreach (var row in timeGames)
            {
                if (row.Hull != hull) continue;
                foreach (var g in arcadeGames.Games)
                {
                    if (!g || g.Mode != row.TimeGame) continue;
                    card = g;
                    return true;
                }
                return false;
            }
            return false;
        }

        static ToyCrossingConfigSO _cached;

        /// <summary>The project's asset, cached; null (and one warning) when it is missing, so no offer is drawn.</summary>
        public static ToyCrossingConfigSO Load()
        {
            if (_cached) return _cached;
            _cached = Resources.Load<ToyCrossingConfigSO>(ResourcePath);
            if (!_cached)
                CSDebug.LogWarning($"[ToyCrossing] Resources/{ResourcePath} is missing - the Vessel Changer offers no Time game.");
            return _cached;
        }
    }
}
