namespace CosmicShore.Data
{
    /// <summary>
    /// What a prism WEARS, apart from whose it is. A prism's domain decides every rule (who it slows, who may eat it,
    /// whose volume it is); its look only decides the paint. <see cref="Scenery"/> is for a mode's environment
    /// (set pieces, ruins, the cell's plants and creatures): the worn <c>SceneryLookSO</c> paints it in shades of the
    /// Blue domain with a tint of its owner's colour, so the mode's objective (rings, switches) is what reads as
    /// domain-coloured (Yash, 2026-12-29). Photons only: no rule reads it.
    /// </summary>
    public enum PrismLook
    {
        Domain = 0,
        Scenery = 1,
    }
}
