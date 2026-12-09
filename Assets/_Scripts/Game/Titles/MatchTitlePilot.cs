using System.Collections.Generic;
using CosmicShore.Data;

namespace CosmicShore.Titles
{
    /// <summary>One pilot of a finished match, as <see cref="MatchTitlePicker"/> reads them.</summary>
    public sealed class MatchTitlePilot
    {
        public string Name = "";
        public string UgsPlayerId = "";
        public bool IsAI;
        public Domains Domain;
        /// <summary>1-based final place (1 is the winner, golf rules already applied).</summary>
        public int Rank;
        public float Score;
        /// <summary>Flew to the end (did not leave).</summary>
        public bool Finished = true;
        /// <summary>A team game's winning team.</summary>
        public bool OnWinningTeam;
        /// <summary>This pilot's first match of this game. Known only for the local player today.</summary>
        public bool FirstMatchOfMode;
        /// <summary>Points behind the leader at the half, when the mode keeps a score at the half (none does yet).</summary>
        public bool HasHalfDeficit;
        public float HalfDeficit;
        /// <summary>The lead stats this peer knows for the pilot. A missing stat is not counted for anyone.</summary>
        public readonly Dictionary<TitleStat, float> Stats = new();
    }

    /// <summary>One pilot's title for one match. Raised to every surface by <see cref="MatchTitles.Decided"/>.</summary>
    public readonly struct MatchTitleAward
    {
        public readonly string PlayerName;
        public readonly string UgsPlayerId;
        public readonly bool IsAI;
        public readonly Domains Domain;
        public readonly int Rank;
        public readonly TitleRef Title;
        /// <summary>The number that earned it (the stat, or the score for a placement title).</summary>
        public readonly float Value;
        public readonly bool IsMvp;
        /// <summary>Times this pilot has now earned it, this match included; 0 when unknown (another player).</summary>
        public readonly int TimesEarned;

        public MatchTitleAward(string playerName, string ugsPlayerId, bool isAI, Domains domain, int rank, TitleRef title,
            float value, bool isMvp, int timesEarned)
        {
            PlayerName = playerName;
            UgsPlayerId = ugsPlayerId;
            IsAI = isAI;
            Domain = domain;
            Rank = rank;
            Title = title;
            Value = value;
            IsMvp = isMvp;
            TimesEarned = timesEarned;
        }

        public MatchTitleAward WithProgress(TitleRarity rarity, int timesEarned) =>
            new(PlayerName, UgsPlayerId, IsAI, Domain, Rank, new TitleRef(Title.Key, rarity), Value, IsMvp, timesEarned);
    }
}
