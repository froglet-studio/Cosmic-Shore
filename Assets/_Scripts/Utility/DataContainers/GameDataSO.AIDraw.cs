using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Utility
{
    public partial class GameDataSO
    {
        /// <summary>The hulls an AI seat nobody picked for draws from (<see cref="SO_ArcadeGame.AIVessels"/>); empty: any of
        /// <see cref="AllowedVesselClasses"/>. Published with it, for the same reason.</summary>
        public readonly List<VesselClassType> AIDrawClasses = new();

        void PublishAIDraw(SO_ArcadeGame game)
        {
            AIDrawClasses.Clear();
            if (game.AIVessels == null) return;
            foreach (var hull in game.AIVessels)
                if (hull) AIDrawClasses.Add(hull.Class);
        }
    }
}
