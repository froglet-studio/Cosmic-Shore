namespace CosmicShore.Gameplay
{
    public partial class Prism
    {
        /// <summary>
        /// Show a DESTROYED prism as a see-through ghost where it would be restored, or hide it
        /// again. Render only: the collider, the books and the spatial index stay as destroyed
        /// left them, so a ghost is never terrain. Does nothing on a live prism. Used by the
        /// Urchin's Mend (Mass level 5) to preview the gap the next Make Trail press would fill.
        /// </summary>
        public void SetGhostPreview(bool on)
        {
            if (!destroyed) return;
            SetTransparency(on);
            SetRenderVisible(on);
        }
    }
}
