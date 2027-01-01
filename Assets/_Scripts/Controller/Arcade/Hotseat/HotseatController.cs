using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat (HOTSEAT.md), a PARTY game: one nucleus, three pilots, each on a colour of their own. Whoever is
    /// inside the nucleus and nearest its centre scores a point a second (<see cref="HotseatRules"/>). The nucleus travels an
    /// irregular loop through obstacles (HotseatController.Course.cs). Most points when the clock runs out wins; level on
    /// points, whoever is nearest the centre then.
    ///
    /// <para>The server decides who is inside and the score; every peer shows the holder on the cell's own nucleus,
    /// which glows white while nobody has it (<see cref="Cell.ShowControlAsGoal"/>). Mass laid inside claims nothing here, which is
    /// the party rule. Ships are untouched, and the AI (HotseatController.AI.cs) only works the stick and the throttle.</para>
    /// </summary>
    public partial class HotseatController : MultiplayerDomainGamesController, IAIPilotArming
    {
        [Header("Hotseat")]
        [SerializeField] HotseatSettingsSO settings;
        [Tooltip("Drag HotseatScoringRule.asset.")]
        [SerializeField] ScoringRuleSO rule;
        [Tooltip("The scene's cell. Its nucleus is the seat.")]
        [SerializeField] Cell arenaCell;

        readonly NetworkVariable<Domains> n_Holder = new(Domains.Blue);

        readonly Dictionary<string, float> _heldSeconds = new();
        bool _finalResultsSent;
        bool _seatOpen;              // server: the turn is live and the seat is scoring
        float _untilLook;            // server: seconds to the next look at who is nearest
        bool _contestTold;
        Domains _lastHolderTold = Domains.Blue;
        float _nextTakenToastAt;

        protected override bool UseGolfRules => false;
        protected override bool UseSceneReloadForReplay => true;
        protected override bool HasEndGame => false;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.ScoringRule = rule;
            numberOfRounds = 1;
            numberOfTurnsPerRound = 1;
            _finalResultsSent = false;

            if (IsServer) n_Holder.Value = Domains.Blue;
            arenaCell.SetNucleusWorldRadius(settings.nucleusRadius);
            OpenCourse();
            arenaCell.ShowControl(true, settings.colourEaseSeconds);
            arenaCell.ShowControlAsGoal(settings.freeGlow, settings.heldGlow);
            arenaCell.SetModeControlOverride(n_Holder.Value);

            n_Holder.OnValueChanged += HandleHolderChanged;
            gameData.OnMiniGameTurnStarted.OnRaised += HandleTurnStarted;
            gameData.OnMiniGameTurnEnd.OnRaised += HandleTurnEnded;
        }

        public override void OnNetworkDespawn()
        {
            n_Holder.OnValueChanged -= HandleHolderChanged;
            gameData.OnMiniGameTurnStarted.OnRaised -= HandleTurnStarted;
            gameData.OnMiniGameTurnEnd.OnRaised -= HandleTurnEnded;
            _seatOpen = false;
            ReleaseAI();
            CloseCourse();
            base.OnNetworkDespawn();
        }

        // ── Every peer: the seat's look ───────────────────────────────────

        void HandleTurnStarted()
        {
            _travelling = true;
            GameToastAPI.Post(GameToastSituation.HotseatHint);
        }

        void HandleTurnEnded() => _seatOpen = _travelling = false;

        void HandleHolderChanged(Domains previous, Domains holder)
        {
            arenaCell.SetModeControlOverride(holder);
            PopCactus(holder);
            if (holder != Domains.Blue) arenaCell.FlareNucleus(settings.flareSeconds, settings.flareGain, holder);
        }

        void Update()
        {
            if (!IsSpawned) return;
            TickCourse(Time.deltaTime);
            if (IsServer && _seatOpen) TickSeat(Time.deltaTime);
        }

        // ── Server: who has the seat ──────────────────────────────────────

        protected override void OnCountdownTimerEnded()
        {
            base.OnCountdownTimerEnded(); // ClientRpc: SetPlayersActive + StartTurn
            if (!IsServer) return;

            _heldSeconds.Clear();
            _untilLook = 0f;
            _contestTold = false;
            _lastHolderTold = Domains.Blue;
            _nextTakenToastAt = 0f;
            _seatOpen = true;
            SteerAI();
            StartWatching();
        }

        void TickSeat(float dt)
        {
            _untilLook -= dt;
            if (_untilLook > 0f) return;
            _untilLook += settings.lookSeconds;

            Vector3 centre = arenaCell.NucleusCentre;
            int inside = 0;
            float nearest = float.MaxValue;
            IPlayer first = null;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var hull = players[i]?.Vessel?.Transform;
                if (!hull || !arenaCell.IsInsideNucleus(hull.position)) continue;
                inside++;
                float distance = Vector3.Distance(hull.position, centre);
                if (distance >= nearest) continue;
                nearest = distance;
                first = players[i];
            }

            var holder = first?.Domain ?? Domains.Blue;
            if (n_Holder.Value != holder) n_Holder.Value = holder;
            if (first != null) PayHolder(first, settings.lookSeconds);

            if (inside > 1 && !_contestTold)
            {
                _contestTold = true;
                AnnounceContested_ClientRpc();
            }
        }

        /// <summary>Level on points, whoever is nearest the centre now wins, inside the nucleus or not.</summary>
        void AddTiebreak()
        {
            Vector3 centre = arenaCell.NucleusCentre;
            var order = gameData.Players.Where(p => p?.Vessel?.Transform)
                .OrderBy(p => Vector3.Distance(p.Vessel.Transform.position, centre)).ToList();
            for (int i = 0; i < order.Count; i++)
            {
                var stats = gameData.RoundStatsList.FirstOrDefault(s => s != null && s.Name == order[i].Name);
                if (stats != null) stats.Score += HotseatRules.Tiebreak(i);
            }
        }

        void PayHolder(IPlayer holder, float dt)
        {
            if (holder.Domain != _lastHolderTold && Time.time >= _nextTakenToastAt)
            {
                _lastHolderTold = holder.Domain;
                _nextTakenToastAt = Time.time + settings.takenToastSeconds;
                AnnounceTaken_ClientRpc((int)holder.Domain, new FixedString64Bytes(holder.Name));
            }

            _heldSeconds.TryGetValue(holder.Name, out float held);
            int points = HotseatRules.Bank(ref held, dt, settings.secondsPerPoint);
            _heldSeconds[holder.Name] = held;
            if (points <= 0) return;

            var stats = gameData.RoundStatsList.FirstOrDefault(s => s != null && s.Name == holder.Name);
            if (stats != null) stats.GoalsScored += points;
        }

        [ClientRpc]
        void AnnounceTaken_ClientRpc(int domain, FixedString64Bytes pilot) =>
            GameToastAPI.Post(GameToastSituation.HotseatTaken, (Domains)domain, pilot.ToString());

        [ClientRpc]
        void AnnounceContested_ClientRpc() => GameToastAPI.Post(GameToastSituation.HotseatContested);

        // ── End of the match (Brood Rush's snapshot pattern) ──────────────

        protected override void OnTurnEndedCustom()
        {
            base.OnTurnEndedCustom();
            if (!IsServer || _finalResultsSent) return;
            if (gameData.RoundStatsList == null || gameData.RoundStatsList.Count == 0) return;

            // Scores first: they carry the tiebreak the winner is read from.
            rule.AssignScores(gameData, Domains.Blue, 0f);
            AddTiebreak();
            var winner = rule.ResolveWinner(gameData);
            var winnerStats = gameData.RoundStatsList.FirstOrDefault(s => s != null && s.Domain == winner);
            if (winner == Domains.Blue || winnerStats == null) return;

            _finalResultsSent = true;
            _seatOpen = false;
            ReleaseAI();

            var stats = gameData.RoundStatsList.Where(s => s != null).ToList();
            SyncFinalScores_ClientRpc(
                stats.Select(s => new FixedString64Bytes(s.Name)).ToArray(),
                stats.Select(s => s.GoalsScored).ToArray(),
                stats.Select(s => s.Score).ToArray(),
                stats.Select(s => (int)s.Domain).ToArray(),
                new FixedString64Bytes(winnerStats.Name), (int)winner);
        }

        /// <summary>The game just ended: the base flow must not offer another round.</summary>
        protected override void SetupNewRound()
        {
            if (_finalResultsSent) return;
            base.SetupNewRound();
        }

        [ClientRpc]
        void SyncFinalScores_ClientRpc(FixedString64Bytes[] names, int[] points, float[] scores, int[] domains,
            FixedString64Bytes winnerName, int winnerDomain)
        {
            for (int i = 0; i < names.Length; i++)
            {
                string pilot = names[i].ToString();
                var stat = gameData.RoundStatsList.FirstOrDefault(s => s != null && s.Name == pilot);
                if (stat == null)
                {
                    CSDebug.LogError($"[Hotseat] No RoundStats for '{pilot}' on this machine.");
                    continue;
                }
                stat.Domain = (Domains)domains[i];
                stat.GoalsScored = points[i];
                stat.Score = scores[i];
            }

            gameData.WinnerName = winnerName.ToString();
            gameData.WinnerDomain = (Domains)winnerDomain;
            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);
            gameData.SetResults(rule.BuildResults(gameData));
            gameData.InvokeWinnerCalculated();
            gameData.InvokeMiniGameEnd();
        }

        protected override void OnResetForReplayCustom()
        {
            base.OnResetForReplayCustom();
            _finalResultsSent = false;
            foreach (var s in gameData.RoundStatsList)
            {
                if (s == null) continue;
                s.GoalsScored = 0;
                s.Score = 0f;
            }
            gameData.InvokeTurnStarted();
        }
    }
}
