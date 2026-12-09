namespace CosmicShore.Titles
{
    /// <summary>
    /// Where a lifetime ladder's number is kept (Docs/Titles/titles.json "lifetime_ladders", kept_in). Stored values are
    /// fixed (the catalog asset serializes them).
    /// </summary>
    public enum TitleLadderSource
    {
        None = 0,
        SquirrelJoustsWon = 1,        // HANGAR_DATA Squirrel counter JoustsWon
        MvpTitlesEarned = 2,          // TITLE_DATA count of "mvp"
        DrifterTitlesEarned = 3,      // TITLE_DATA count of "drifter"
        GamesInOneVessel = 4,         // HANGAR_DATA <vessel>.GamesPlayed (one ladder per vessel)
        PrismsDamaged = 5,            // HANGAR_DATA TotalPrismsDamaged, every vessel summed
        SquirrelPrismsStolen = 6,     // HANGAR_DATA Squirrel counter PrismsStolen
        CrystalsEarned = 7,           // PLAYER_PROFILE Economy.LifetimeCrystalsEarned
        HoursFlown = 8,               // PLAYER_PROFILE Lifecycle.TotalFlightTimeSeconds, counted in hours
    }
}
