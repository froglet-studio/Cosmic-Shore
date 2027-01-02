namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The world the next match must be played in instead of the host's pick, or null for "as picked": the world twin of
    /// <see cref="CourseVariantOverride"/>. The match replay sets it to the recorded cell config's name before it loads a
    /// recorded match's scene, so the replay stands the world the match was flown in. Empty, or the name of a mode's own
    /// arena, means that arena. Read only on the host, where the draw happens (<c>GameDataSO.DrawWorld</c>).
    /// </summary>
    public static class WorldOverride
    {
        /// <summary>The cell config's name, or null.</summary>
        public static string Forced;
    }
}
