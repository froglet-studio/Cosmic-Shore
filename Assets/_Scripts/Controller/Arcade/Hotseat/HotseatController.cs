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
    /// Hotseat (HOTSEAT.md), a PARTY game: one nucleus, three pilots, each on a colour of their own. Alone inside the
    /// nucleus you score a point a second; with a rival inside nobody does and it shrinks until only one fits
    /// (<see cref="HotseatRules"/>). First to the target wins.
    ///
    /// <para>The server decides who is inside, the score and the radius; every peer shows them on the cell's own nucleus:
    /// its size, and its holder's colour (<see cref="Cell.ShowControl"/>). Mass laid inside claims nothing here, which is
    /// the party rule. Ships are untouched, and the AI only steers.</para>
    /// </summary>
    public class HotseatController : MultiplayerDomainGamesController, IAIPilotArming
    {
        [Header("Hotseat")]
        [SerializeField] HotseatSettingsSO settings;
        [Tooltip("Drag HotseatScoringRule.asset.")]
        [SerializeField] ScoringRuleSO rule;
        [Tooltip("The scene's cell. Its nucleus is the seat.")]
        [SerializeField] Cell arenaCell;

        readonly NetworkVariable<Domains> n_Holder = new(Domains.Blue);
        readonly NetworkVariable<float> n_Radius = new(0f);

        const float RadiusSendStep = 2f;   // world units; clients glide between the values they are sent

        readonly Dictionary<string, float> _heldSeconds = new();
        bool _finalResultsSent;
        bool _seatOpen;              // server: the turn is live and the seat is scoring
        bool _contestTold;
        Domains _lastHolderTold = Domains.Blue;
        float _nextTakenToastAt;
        float _radius;               // the server's exact radius; a client's shown one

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

            _radius = settings.fullRadius;
            if (IsServer)
            {
                n_Radius.Value = _radius;
                n_Holder.Value = Domains.Blue;
            }
            arenaCell.SetNucleusWorldRadius(_radius);
            arenaCell.ShowControl(true, settings.colourEaseSeconds);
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
            base.OnNetworkDespawn();
        }

        // ── Every peer: the seat's look ───────────────────────────────────

        void HandleTurnStarted() => GameToastAPI.Post(GameToastSituation.HotseatHint);

        void HandleTurnEnded() => _seatOpen = false;

        void HandleHolderChanged(Domains previous, Domains holder)
        {
            arenaCell.SetModeControlOverride(holder);
            if (holder != Domains.Blue) arenaCell.FlareNucleus(settings.flareSeconds, settings.flareGain, holder);
        }

        void Update()
        {
            if (!IsSpawned) return;
            if (IsServer)
            {
                if (_seatOpen) TickSeat(Time.deltaTime);
                return;
            }

            float target = n_Radius.Value;
            if (target <= 0f || Mathf.Approximately(_radius, target)) return;
            float glide = 2f * Mathf.Max(settings.shrinkPerSecond, settings.growPerSecond) * Time.deltaTime;
            _radius = Mathf.MoveTowards(_radius, target, glide);
            arenaCell.SetNucleusWorldRadius(_radius);
        }

        // ── Server: who has the seat ──────────────────────────────────────

        protected override void OnCountdownTimerEnded()
        {
            base.OnCountdownTimerEnded(); // ClientRpc: SetPlayersActive + StartTurn
            if (!IsServer) return;

            _heldSeconds.Clear();
            _contestTold = false;
            _lastHolderTold = Domains.Blue;
            _nextTakenToastAt = 0f;
            _seatOpen = true;
            SteerAI();
        }

        void TickSeat(float dt)
        {
            int inside = 0;
            IPlayer last = null;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var hull = players[i]?.Vessel?.Transform;
                if (!hull || !arenaCell.IsInsideNucleus(hull.position)) continue;
                inside++;
                last = players[i];
            }

            var holder = HotseatRules.Holder(inside, last?.Domain ?? Domains.Blue);
            if (n_Holder.Value != holder) n_Holder.Value = holder;
            if (holder != Domains.Blue) PayHolder(last, dt);

            if (HotseatRules.IsContested(inside) && !_contestTold)
            {
                _contestTold = true;
                AnnounceContested_ClientRpc();
            }

            float next = HotseatRules.StepRadius(_radius, inside, settings.smallestRadius, settings.fullRadius,
                settings.shrinkPerSecond, settings.growPerSecond, dt);
            if (Mathf.Approximately(next, _radius)) return;
            _radius = next;
            arenaCell.SetNucleusWorldRadius(_radius);
            bool settled = _radius <= settings.smallestRadius || _radius >= settings.fullRadius;
            if (settled || Mathf.Abs(n_Radius.Value - _radius) >= RadiusSendStep) n_Radius.Value = _radius;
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

        // ── Server: the AI fly to the seat and circle in it ───────────────

        void SteerAI()
        {
            foreach (var player in gameData.Players)
            {
                if (player != null && player.IsInitializedAsAI) ArmAIPilot(player);
            }
        }

        /// <summary>Also a human's hull handed to the AI mid-match (<see cref="PilotControl"/>).</summary>
        public bool ArmAIPilot(IPlayer player)
        {
            var pilot = player?.Vessel?.VesselStatus?.AIPilot;
            if (!IsServer || !pilot) return false;
            pilot.SetExternalTargetProvider(() => SeatPointFor(player));
            return true;
        }

        void ReleaseAI()
        {
            if (gameData.Players == null) return;
            foreach (var player in gameData.Players)
                player?.Vessel?.VesselStatus?.AIPilot?.ClearExternalTargetProvider();
        }

        Vector3 SeatPointFor(IPlayer pilot)
        {
            Vector3 centre = arenaCell.transform.position;
            var hull = pilot.Vessel?.Transform;
            if (!hull || !arenaCell.IsInsideNucleus(hull.position)) return centre;

            // Round its own up axis, a lead ahead of where it is: a circle that stays inside as the seat shrinks.
            Vector3 flat = Vector3.ProjectOnPlane(hull.position - centre, hull.up);
            if (flat.sqrMagnitude < 1f) flat = hull.forward;
            float side = Vector3.Dot(Vector3.Cross(hull.up, flat), hull.forward) >= 0f ? 1f : -1f;
            return centre + Quaternion.AngleAxis(side * settings.aiCircleLeadDegrees, hull.up) * flat.normalized
                * (_radius * settings.aiCircleShare);
        }

        // ── End of the match (Brood Rush's snapshot pattern) ──────────────

        protected override void OnTurnEndedCustom()
        {
            base.OnTurnEndedCustom();
            if (!IsServer || _finalResultsSent) return;
            if (gameData.RoundStatsList == null || gameData.RoundStatsList.Count == 0) return;

            var winner = rule.ResolveWinner(gameData);
            var winnerStats = gameData.RoundStatsList.FirstOrDefault(s => s != null && s.Domain == winner);
            if (winner == Domains.Blue || winnerStats == null) return;

            _finalResultsSent = true;
            _seatOpen = false;
            ReleaseAI();
            rule.AssignScores(gameData, winner, 0f);

            var stats = gameData.RoundStatsList.Where(s => s != null).ToList();
            SyncFinalScores_ClientRpc(
                stats.Select(s => new FixedString64Bytes(s.Name)).ToArray(),
                stats.Select(s => s.GoalsScored).ToArray(),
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
        void SyncFinalScores_ClientRpc(FixedString64Bytes[] names, int[] points, int[] domains,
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
                stat.Score = points[i];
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
