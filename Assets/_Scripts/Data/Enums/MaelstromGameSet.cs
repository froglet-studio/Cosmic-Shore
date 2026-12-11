namespace CosmicShore.Data
{
    /// <summary>
    /// Which games a Maelstrom deals from (Shombith, 2026-11-28; the Rev 147 A board, Docs/MENU_REDESIGN_B.md section
    /// 236). The three element sets are the arcade categories (<see cref="ArcadeCategory"/>); All is every card in the
    /// pool, Party included; the curated squad is a test set: the Time, Mass-Space and Charge games of six vessels
    /// (<c>MaelstromDataSO.CuratedSquad</c>).
    /// </summary>
    public enum MaelstromGameSet
    {
        All = 0,
        Time = 1,
        MassSpace = 2,
        Charge = 3,
        CuratedSquad = 4,
    }
}
