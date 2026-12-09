namespace CosmicShore.Titles
{
    /// <summary>
    /// The four rarities a title shows at (Docs/Titles/TITLE_CODEX.md, "Rarities"). A match title climbs by how often it
    /// is earned (once, 10 times, 50 times, ten matches running); a lifetime title by its ladder's step. On the card a
    /// rarity is a colour-set domain (Common steel, Rare Blue, Epic Jade, Legendary Fire with Gold tips; MENU_REDESIGN_B
    /// 268.9). Stored values are fixed: TITLE_DATA and presence payloads carry them.
    /// </summary>
    public enum TitleRarity
    {
        Common = 0,
        Rare = 1,
        Epic = 2,
        Legendary = 3,
    }
}
