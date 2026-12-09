using System;
using System.Collections.Generic;

namespace CosmicShore.Titles
{
    /// <summary>
    /// The player's earned match titles, as the server keeps them (Cloud Save protected key TITLE_DATA, written only by
    /// Tools/UGS/CloudCode/titles.js). The client holds this copy from the server's answers; it never writes it.
    /// Field names match the script's JSON.
    /// </summary>
    [Serializable]
    public class TitleData
    {
        public const string CloudKey = "TITLE_DATA";

        public int schema;
        /// <summary>One row per match title ever earned.</summary>
        public List<TitleCount> titles = new();
        /// <summary>The title of the last finished match and how many matches running it has been earned.</summary>
        public string runKey = "";
        public int runLength;
        /// <summary>Omni crystals the streak reward has paid, all titles together.</summary>
        public int omniPaid;
        /// <summary>Omni crystals earned before the wallet existed, paid by the server on a later record.</summary>
        public int omniOwed;

        public TitleCount Find(string key)
        {
            if (titles == null) return null;
            foreach (var t in titles)
                if (t != null && t.key == key) return t;
            return null;
        }

        public int CountOf(string key) => Find(key)?.count ?? 0;
    }

    /// <summary>One match title's lifetime count, and whether it has been earned ten matches running.</summary>
    [Serializable]
    public class TitleCount
    {
        public string key = "";
        public int count;
        public bool unbroken;
    }

    /// <summary>What a finished match newly earned, as the server answers (titles.js "record").</summary>
    [Serializable]
    public class TitleEarned
    {
        public string key = "";
        /// <summary>The rarity just reached (Common on the first earn, Rare at 10, Epic at 50, Legendary when Unbroken).</summary>
        public int rarity;
        public bool unbroken;
        /// <summary>Omni crystals paid into the wallet for this (the Unbroken reward), 0 otherwise.</summary>
        public int omniPaid;

        public TitleRef Title => new(key, (TitleRarity)Math.Clamp(rarity, 0, 3));
    }
}
