using System.Collections.Generic;
using System.Text;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Spearline's match record (SPEARLINE.md section 8): one line a race on the ArcadeMatch log channel, so a flight
    /// leaves numbers behind. Per pilot THIS machine flies (the host's line covers the AI seats): each lap's time, the
    /// mean and top speed, and how the sealed rings went (opened on the first pass, opened later, closed passes). Off
    /// with the channel, and it costs nothing then. Reads only: nothing here is replicated or read by the race.
    /// </summary>
    public partial class SpearlineController
    {
        sealed class RaceRecord
        {
            public readonly List<float> LapEnds = new();
            public double SpeedSum;
            public int Samples;
            public float TopSpeed;
            public int FirstPass, LaterPass, Closed;
        }

        readonly Dictionary<IPlayer, RaceRecord> _records = new();
        bool _recordLogged;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.OnMiniGameEnd.OnRaised += LogRaceRecord;
        }

        void ResetRecord()
        {
            _records.Clear();
            _recordLogged = false;
        }

        static bool Recording => CSDebug.IsVerbose(CSLogChannel.ArcadeMatch);

        RaceRecord RecordOf(IPlayer pilot)
        {
            if (!_records.TryGetValue(pilot, out var record)) _records[pilot] = record = new RaceRecord();
            return record;
        }

        /// <summary>A sealed ring was judged for <paramref name="pilot"/> (<see cref="ThreadsGate"/>).</summary>
        void RecordSeal(IPlayer pilot, bool opened, bool firstPass)
        {
            if (!Recording) return;
            var record = RecordOf(pilot);
            if (!opened) record.Closed++;
            else if (firstPass) record.FirstPass++;
            else record.LaterPass++;
        }

        /// <summary>Every frame of a running race: sample the speed of each hull this machine flies and note the time
        /// its gate count completes a lap.</summary>
        void TickRecord()
        {
            if (!Recording || gameData == null || !gameData.IsTurnRunning || _course.Count == 0) return;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || !p.IsNetworkOwner || p.Vessel == null || p.RoundStats == null) continue;
                var status = p.Vessel.VesselStatus;
                if (status == null) continue;
                var record = RecordOf(p);
                record.SpeedSum += status.Speed;
                record.Samples++;
                record.TopSpeed = Mathf.Max(record.TopSpeed, status.Speed);
                int lapsDone = p.RoundStats.SwitchesThreaded / _course.Count;
                while (record.LapEnds.Count < lapsDone) record.LapEnds.Add(Time.time - gameData.TurnStartTime);
            }
        }

        /// <summary>The line, once a race, on every peer as the match ends.</summary>
        void LogRaceRecord()
        {
            if (_recordLogged || !Recording) return;
            _recordLogged = true;
            TickRecord();

            var line = new StringBuilder(256);
            line.Append("[Spearline] record I").Append(Intensity)
                .Append(" seconds=").Append((Time.time - gameData.TurnStartTime).ToString("0.0"))
                .Append(" winner=").Append(gameData.WinnerDomain);
            foreach (var pair in _records)
            {
                var record = pair.Value;
                line.Append(" | ").Append(pair.Key.Name).Append(' ').Append(pair.Key.Domain)
                    .Append(" rings=").Append(pair.Key.RoundStats?.SwitchesThreaded ?? 0)
                    .Append(" laps=");
                float from = 0f;
                for (int lap = 0; lap < record.LapEnds.Count; lap++)
                {
                    if (lap > 0) line.Append('/');
                    line.Append((record.LapEnds[lap] - from).ToString("0.0"));
                    from = record.LapEnds[lap];
                }
                line.Append(" meanSpeed=").Append(record.Samples > 0 ? (record.SpeedSum / record.Samples).ToString("0") : "-")
                    .Append(" topSpeed=").Append(record.TopSpeed.ToString("0"))
                    .Append(" sealsFirstPass=").Append(record.FirstPass)
                    .Append(" sealsLater=").Append(record.LaterPass)
                    .Append(" closedPasses=").Append(record.Closed);
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, line.ToString());
        }
    }
}
