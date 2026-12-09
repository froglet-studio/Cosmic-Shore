using System;

namespace CosmicShore.Titles
{
    /// <summary>
    /// One title at one rarity: a catalog key ("mvp", "jouster", "ladder.joust", "ladder.hull.Manta") and the rarity it
    /// shows at. The words come from <see cref="TitleCatalogSO.Describe"/>; this never holds player-facing text.
    /// </summary>
    [Serializable]
    public struct TitleRef : IEquatable<TitleRef>
    {
        public string Key;
        public TitleRarity Rarity;

        public TitleRef(string key, TitleRarity rarity)
        {
            Key = key;
            Rarity = rarity;
        }

        /// <summary>No title (an empty banner or badge slot).</summary>
        public bool IsEmpty => string.IsNullOrEmpty(Key);

        public bool Equals(TitleRef other) => Key == other.Key && Rarity == other.Rarity;
        public override bool Equals(object obj) => obj is TitleRef other && Equals(other);
        public override int GetHashCode() => ((Key ?? string.Empty).GetHashCode() * 397) ^ (int)Rarity;
        public override string ToString() => IsEmpty ? string.Empty : $"{Key}@{(int)Rarity}";

        /// <summary>Reads <see cref="ToString"/>'s form ("mvp@2"). Anything else is an empty title.</summary>
        public static TitleRef Parse(string compact)
        {
            if (string.IsNullOrEmpty(compact)) return default;
            int at = compact.LastIndexOf('@');
            if (at <= 0 || !int.TryParse(compact.Substring(at + 1), out int r) || r < 0 || r > 3) return default;
            return new TitleRef(compact.Substring(0, at), (TitleRarity)r);
        }
    }
}
