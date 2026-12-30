using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The pilot a game seats for its match (Yash, 2026-12-29): a game whose objective one callsign's sight shows flies
    /// that callsign, so holding the sight button (LB) lights what the game is about. Scarab Rally is a race through
    /// gate rings, and NEEDLE's sight marks gate rings.
    ///
    /// <para>One row per game, read by <see cref="VesselPilotLoadout"/> for the local human's seat only. A game with
    /// no row keeps the Hangar's pilot. A deployed squad's seat keeps its slot's pilot (a voyage's crew is the
    /// player's own choice). A pilot is a sight and a portrait, photons only (Docs/Pilots/CALLSIGNS.md §6.1), so this
    /// changes nothing about how the vessel flies.</para>
    /// </summary>
    public static class ModePilots
    {
        /// <summary>The callsign <paramref name="mode"/> seats, or <see cref="PilotVision.None"/> to keep the Hangar's.</summary>
        public static PilotVision SightFor(GameModes mode) => mode switch
        {
            GameModes.ScarabRally => PilotVision.Needle,
            _ => PilotVision.None,
        };
    }
}
