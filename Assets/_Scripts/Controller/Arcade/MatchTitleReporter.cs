using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Titles;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Picks every pilot's title when a match ends (Docs/Titles/TITLE_CODEX.md) and raises <see cref="MatchTitles.Decided"/>
    /// on this peer. Round stats are network variables, so every peer reads the same numbers and picks the same titles.
    /// With <see cref="TitleReportGate"/> on, the local human then sends the match's titles to the server, which counts
    /// its own (TITLE_DATA) and answers what was newly earned.
    ///
    /// Attached beside <see cref="MatchReporter"/> by <see cref="MultiplayerMiniGameControllerBase"/>, so arcade and arena
    /// games only. Not yet fed: Long Drifter, Afterburner and Clean Line (their telemetry is local to each vessel, not
    /// synced), Never Quit (no mode keeps a score at the half), and First Flight for other players (their mode stats).
    /// </summary>
    public sealed class MatchTitleReporter : MonoBehaviour
    {
        GameDataSO _gameData;
        bool _subscribed;
        bool _decided;

        public static void Attach(GameObject host, GameDataSO gameData)
        {
            if (!host.TryGetComponent(out MatchTitleReporter reporter))
                reporter = host.AddComponent<MatchTitleReporter>();
            reporter.Bind(gameData);
        }

        void Bind(GameDataSO gameData)
        {
            _gameData = gameData;
            if (_subscribed) return;
            _gameData.OnMiniGameTurnStarted.OnRaised += HandleTurnStarted;
            _gameData.OnWinnerCalculated.OnRaised += HandleWinnerCalculated;
            _gameData.OnResetForReplay.OnRaised += HandleResetForReplay;
            _subscribed = true;
        }

        void OnDestroy()
        {
            if (!_subscribed) return;
            _gameData.OnMiniGameTurnStarted.OnRaised -= HandleTurnStarted;
            _gameData.OnWinnerCalculated.OnRaised -= HandleWinnerCalculated;
            _gameData.OnResetForReplay.OnRaised -= HandleResetForReplay;
            _subscribed = false;
        }

        void HandleTurnStarted()
        {
            if (_decided) return;
            MatchTitles.Clear();
        }

        void HandleResetForReplay()
        {
            _decided = false;
            MatchTitles.Clear();
        }

        void HandleWinnerCalculated()
        {
            if (_decided) return;
            _decided = true;
            DecideNextFrameAsync().Forget();
        }

        // The mode writes Results beside the winner; one frame lets every peer's results land before they are read.
        async UniTaskVoid DecideNextFrameAsync()
        {
            if (await UniTask.DelayFrame(1, cancellationToken: destroyCancellationToken).SuppressCancellationThrow()) return;
            var catalog = TitleCatalogSO.Load();
            if (!catalog) return;

            var pilots = BuildPilots(out bool teamGame);
            var awards = MatchTitlePicker.Pick(catalog, pilots, teamGame);
            string localName = LocalHumanName();
            for (int i = 0; i < awards.Count; i++)
            {
                if (awards[i].PlayerName != localName) continue;
                awards[i] = WithLocalProgress(catalog, awards[i]);
            }
            MatchTitles.Publish(awards);

            if (!TitleReportGate.IsActive || string.IsNullOrEmpty(localName)) return;
            var sent = new List<ServerTitles.Award>(awards.Count);
            foreach (var a in awards)
                if (!a.IsAI && !string.IsNullOrEmpty(a.UgsPlayerId))
                    sent.Add(new ServerTitles.Award { id = a.UgsPlayerId, key = a.Title.Key, value = a.Value });
            TitleDataService.RecordMatchAsync(_gameData.MatchId, _gameData.GameMode.ToString(), sent).Forget();
        }

        // The local player's award shows at the rarity it reaches with this match counted.
        static MatchTitleAward WithLocalProgress(TitleCatalogSO catalog, MatchTitleAward award)
        {
            var row = TitleDataService.Current.Find(award.Title.Key);
            int times = (row?.count ?? 0) + 1;
            TitleProgress.TryMatchRarity(times, row?.unbroken ?? false, catalog.RareAt, catalog.EpicAt, out var rarity);
            return award.WithProgress(rarity, times);
        }

        string LocalHumanName()
        {
            foreach (var p in _gameData.Players)
                if (p is Player np && np.IsLocalUser && !np.NetIsAI.Value) return np.Name;
            return null;
        }

        List<MatchTitlePilot> BuildPilots(out bool teamGame)
        {
            var pilots = new List<MatchTitlePilot>(_gameData.RoundStatsList.Count);
            var domains = new HashSet<Domains>();
            foreach (var stats in _gameData.RoundStatsList)
            {
                if (stats == null || string.IsNullOrEmpty(stats.Name)) continue;
                var pilot = new MatchTitlePilot { Name = stats.Name, Domain = stats.Domain, Score = stats.Score };
                domains.Add(stats.Domain);
                if (TryFindPlayer(stats.Name, out var player))
                {
                    pilot.UgsPlayerId = player.UgsPlayerId;
                    pilot.IsAI = player.NetIsAI.Value;
                }
                FillStats(pilot, stats);
                pilots.Add(pilot);
            }

            teamGame = pilots.Count > domains.Count;
            AssignRanks(pilots);
            foreach (var p in pilots)
                p.OnWinningTeam = teamGame && p.Domain == _gameData.WinnerDomain;
            return pilots;
        }

        void AssignRanks(List<MatchTitlePilot> pilots)
        {
            bool fromResults = _gameData.Results is { Count: > 0 };
            if (fromResults)
            {
                foreach (var p in pilots)
                foreach (var r in _gameData.Results)
                    if (r.Name == p.Name) { p.Rank = r.Rank; break; }
            }

            // A pilot the results do not name (or no results at all) is placed by score, after the named ones.
            var unplaced = pilots.FindAll(p => p.Rank <= 0);
            unplaced.Sort((a, b) => b.Score.CompareTo(a.Score));
            int next = 0;
            foreach (var p in pilots) next = Mathf.Max(next, p.Rank);
            foreach (var p in unplaced) p.Rank = ++next;
        }

        bool TryFindPlayer(string name, out Player player)
        {
            foreach (var p in _gameData.Players)
                if (p is Player np && np.Name == name) { player = np; return true; }
            player = null;
            return false;
        }

        static void FillStats(MatchTitlePilot pilot, IRoundStats s)
        {
            var map = pilot.Stats;
            map[TitleStat.Skims] = s.SkimmerShipCollisions;
            map[TitleStat.SwitchesThreaded] = s.SwitchesThreaded;
            map[TitleStat.Jousts] = s.JoustCollisions;
            map[TitleStat.WeaponHits] = s.BulletHitsLanded + s.MissileHitsLanded;
            map[TitleStat.PetalsTaken] = s.PetalsTaken;
            map[TitleStat.RivalPrismsDestroyed] = s.HostilePrismsDestroyed;
            map[TitleStat.LifeformsKilled] = s.LifeformsKilled;
            map[TitleStat.FusesBeaten] = s.FusesBeaten;
            map[TitleStat.VolumeBuilt] = s.VolumeCreated;
            map[TitleStat.PrismsStolen] = s.PrismStolen;
            map[TitleStat.VolumeRestored] = s.VolumeRestored;
            map[TitleStat.GoalsScored] = s.GoalsScored;
            map[TitleStat.CrystalsCollected] = s.CrystalsCollected;
            map[TitleStat.OmniCrystalsCollected] = s.OmniCrystalsCollected;
            map[TitleStat.ElementalCrystalsCollected] = s.ElementalCrystalsCollected;
            map[TitleStat.AbilityTime] = s.FullSpeedStraightAbilityActiveTime + s.RightStickAbilityActiveTime +
                                         s.LeftStickAbilityActiveTime + s.FlipAbilityActiveTime +
                                         s.Button1AbilityActiveTime + s.Button2AbilityActiveTime +
                                         s.Button3AbilityActiveTime;
        }
    }
}
