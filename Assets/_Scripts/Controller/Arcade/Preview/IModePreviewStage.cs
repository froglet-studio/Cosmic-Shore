namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A mode's own preview, on the root of its <see cref="CosmicShore.ScriptableObjects.ModePreviewDefinitionSO.StructurePrefab"/>,
    /// for a mode whose arena only makes sense in motion (Hotseat's travelling nucleus). The card opens on
    /// <see cref="ShowModel"/>; the tap builds a second instance and calls <see cref="Fly"/>. Local only, never networked.
    /// </summary>
    public interface IModePreviewStage
    {
        /// <summary>Show the mode as a small moving model, about <paramref name="radius"/> units from its middle to its edge.</summary>
        void ShowModel(float radius);

        /// <summary>Dress the preview's real cell, which the player flies in.</summary>
        void Fly(Cell cell);

        /// <summary>What the player has scored in <see cref="Fly"/>, for the card's objective box.</summary>
        int Score { get; }

        /// <summary>Give back anything pooled. Called just before the object is destroyed.</summary>
        void Strike();
    }
}
