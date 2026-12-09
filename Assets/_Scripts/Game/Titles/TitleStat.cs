namespace CosmicShore.Titles
{
    /// <summary>
    /// What a match title measures. Lead stats are compared across the match's pilots by <see cref="MatchTitlePicker"/>;
    /// the placement rules (MVP, Photo Finish, Scenic Route, Wingman, First Flight, Never Quit) are decided by place,
    /// team and history instead. Stored values are fixed (the catalog asset serializes them).
    /// </summary>
    public enum TitleStat
    {
        None = 0,

        // Placement rules
        FirstPlace = 1,
        CloseSecond = 2,
        LastAndFinished = 3,
        FurthestBehindAtHalf = 4,
        WinningTeamNoOther = 5,
        FirstMatchOfMode = 6,

        // Lead stats (IRoundStats unless noted)
        LongestDrift = 20,          // VesselTelemetry.MaxDriftTime (local only until synced)
        LongestBoost = 21,          // VesselTelemetry.MaxBoostTime (local only until synced)
        Skims = 22,                 // SkimmerShipCollisions
        SwitchesThreaded = 23,
        CleanStreak = 24,           // SquirrelVesselTelemetry.MaxCleanStreak (local only until synced)
        Jousts = 25,                // JoustCollisions
        WeaponHits = 26,            // BulletHitsLanded + MissileHitsLanded
        PetalsTaken = 27,
        RivalPrismsDestroyed = 28,  // HostilePrismsDestroyed
        LifeformsKilled = 29,
        FusesBeaten = 30,
        VolumeBuilt = 31,           // VolumeCreated
        PrismsStolen = 32,          // PrismStolen
        VolumeRestored = 33,
        GoalsScored = 34,
        CrystalsCollected = 35,
        OmniCrystalsCollected = 36,
        ElementalCrystalsCollected = 37,
        AbilityTime = 38,           // the seven *AbilityActiveTime fields summed
    }
}
