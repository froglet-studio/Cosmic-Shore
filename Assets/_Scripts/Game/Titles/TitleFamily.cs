namespace CosmicShore.Titles
{
    /// <summary>
    /// The six title families. A family sets the title's type style and the card's halo theme outside the frame
    /// (Docs/Titles/titles.json "families"). Stored values are fixed: TITLE_DATA and presence payloads carry them.
    /// </summary>
    public enum TitleFamily
    {
        Victory = 0,
        Flight = 1,
        Combat = 2,
        Builder = 3,
        Collector = 4,
        Spirit = 5,
    }
}
