namespace CosmicShore.Engine
{
    /// <summary>
    /// A six-faced texture (original: UnityEngine.Cubemap). The port renders no cubemap: the type exists so code that
    /// names it compiles and behaves as in Unity when none is loaded (the editor's <c>MemoryCensus</c> counts loaded
    /// objects by type and finds none of this one).
    /// </summary>
    public class Cubemap : Texture
    {
    }
}
