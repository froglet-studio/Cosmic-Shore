using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Haul - the Thresher's MASS game: a timed steal. HOOPS of neutral prisms hang in the cell (laid by this controller
    /// on every peer, <see cref="HaulField"/>). Every Thresher spawns in Mass Mode, where its ball STEALS every prism it
    /// touches that is not its colour, SHIELDS every one that is, and lays a trail of its own behind it (THRESHER.md 2b).
    /// The score is the volume a domain has STANDING in its colour when the clock runs out
    /// (<see cref="ScoringMetric.VolumeRemaining"/>).
    ///
    /// <para><b>The move is a lap INSIDE a hoop with the Winch held</b>: in a turn the ball rides outside the hull, so
    /// it rides the ring and steals it, and the chain behind it armours what the ball has just turned. The chain cuts
    /// whatever is not its pilot's colour, in Mass Mode too, so a slack chain or a pass through a hoop destroys loot
    /// that nobody then scores (<see cref="HaulField"/> has the measurements).</para>
    ///
    /// <para><b>The platform keeps the score.</b> A stolen prism is credited to its thief by <c>StatsManager</c> (+ on
    /// steal, - from the victim), so this controller only lays the field, counts it for the AI, zeroes the counters,
    /// feeds the lead toast and snapshots the whistle.</para>
    ///
    /// <para><b>The arena is a bare nucleus cell, with no food web of its own</b> (Tapestry's reasoning: grazers eat the
    /// colour a cell does not hold, the trailing team's fresh mass). Omni crystals respawn inside the nucleus: each one
    /// spins the ball round the ship for 12 s (the Windmill, THRESHER.md 2c).</para>
    ///
    /// <para><b>The AI</b> is <see cref="HaulHauler"/>: it steers, and holds the hull's own Winch while it laps. It
    /// never presses A, so it stays in Mass Mode. Nothing about the Thresher changes (the LOCKED vessel rule).</para>
    /// </summary>
    public class HaulController : MultiplayerDomainGamesController, HaulHauler.IFieldCensus
    {
        const string FieldOwnerId = "HaulField";

        [Header("Config")]
        [Tooltip("Drag HaulSettings.asset - lead feedback and the AI's haul/raid policy. The field is HaulField; the " +
                 "round length lives in EndConditionOverridesSO.")]
        [SerializeField] HaulSettingsSO settings;

        [Tooltip("Drag HaulScoringRule.asset (metric = VolumeRemaining, timed, highest wins).")]
        [SerializeField] ScoringRuleSO rule;

        [Header("Arena")]
        [Tooltip("The scene's cell. Read-only to this controller: its centre places the hoops.")]
        [SerializeField] Cell arenaCell;

        [Tooltip("The environment prism every hoop prism is laid from (SpawnablePrism.prefab).")]
        [SerializeField] Prism balePrefab;

        [Tooltip("The nucleus radius (u) the hoops keep clear of. Authored to the cell's nucleus by the generator.")]
        [SerializeField, Min(0f)] float nucleusRadius = 392f;

        [Tooltip("The membrane radius (u) the hoops keep inside. Authored to the cell's membrane by the generator.")]
        [SerializeField, Min(1f)] float membraneRadius = 1200f;

        struct FieldPrism
        {
            public Prism Prism;
            public Vector3 Position;
            public int Hoop;
            public int Ring;
        }

        /// <summary>Census slots a ring's prisms are counted into: unclaimed, then the three teams.</summary>
        const int CensusSlots = ChumReef.DomainSlots + 1;

        readonly List<HaulField.Piece> _pieces = new();
        readonly List<FieldPrism> _field = new();
        readonly List<HaulField.Hoop> _hoops = new();
        readonly HaulHauler _hauler = new();
        int[] _census = System.Array.Empty<int>();
        int _rings = 1;
        float _nextCensusAt;
        Transform _fieldRoot;

        bool _finalResultsSent;
        bool _hintPosted;
        Coroutine _progressRoutine;
        Domains _leaderDomain = Domains.Blue;
        float _lastLeadAnnounce = float.NegativeInfinity;

        protected override bool UseGolfRules => false;
        protected override bool UseSceneReloadForReplay => true;
        protected override bool HasEndGame => false;

        Vector3 Centre => arenaCell ? arenaCell.transform.position : Vector3.zero;
        int Intensity => gameData != null && gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.ScoringRule = rule;
            numberOfRounds = 1;
            numberOfTurnsPerRound = 1;
            _finalResultsSent = false;
            _hintPosted = false;
            _leaderDomain = Domains.Blue;

            LayField();
            if (IsServer) ZeroCounters();
        }

        public override void OnNetworkDespawn()
        {
            MassSpaceBooks.CloseRound(gameData);   // the nucleus zone ends with the game
            StopProgressSampler();
            DisarmHaulers();
            ClearField();
            base.OnNetworkDespawn();
        }

        /// <summary>
        /// Server-only. Every counter the metric and its breakdown read. The live stock is zeroed
        /// at the whistle's opposite end too (<see cref="OnCountdownTimerEnded"/>), so the round
        /// counts only what was woven in it.
        /// </summary>
        void ZeroCounters()
        {
            MassSpaceBooks.OpenRound(gameData, rule);   // a books rule counts only this round (MassSpaceBooks)
            var list = gameData.RoundStatsList;
            if (list == null) return;
            for (int i = 0; i < list.Count; i++)
            {
                if (list[i] == null) continue;
                list[i].VolumeRemaining = 0f;
                list[i].PrismsRemaining = 0;
                list[i].VolumeStolen = 0f;
                list[i].PrismStolen = 0;
            }
        }

        // ── The field (every peer) ───────────────────────────────────────────

        void LayField()
        {
            ClearField();
            if (!balePrefab)
            {
                CSDebug.LogWarning("[Haul] no balePrefab on the controller - the field is not laid. " +
                                   "Re-run Tools/Build/author_haul_assets.py.");
                return;
            }

            var rung = HaulField.ForIntensity(Intensity);
            HaulField.Lay(Intensity, nucleusRadius, membraneRadius, _pieces);
            _fieldRoot = new GameObject("HaulField").transform;
            _fieldRoot.position = Centre;
            var trail = new Trail();
            var scale = Vector3.one * HaulField.PrismSize;

            _rings = rung.Rings;
            _census = new int[rung.HoopCount * _rings * CensusSlots];
            for (int h = 0; h < rung.HoopCount; h++)
            {
                var hoop = HaulField.HoopAt(rung, h, nucleusRadius, membraneRadius);
                _hoops.Add(new HaulField.Hoop(Centre + hoop.Centre, hoop.Axis));
            }

            for (int i = 0; i < _pieces.Count; i++)
            {
                var piece = _pieces[i];
                var prism = PrismTrailBuilder.LayOne(balePrefab,
                    new PrismLay(new SpawnPoint(piece.Position, piece.Rotation, scale), Domains.Blue,
                                 piece.Shielded ? PrismKind.Shielded : PrismKind.Plain),
                    _fieldRoot, trail, FieldOwnerId, watchForReveal: true);
                if (!prism) continue;
                _field.Add(new FieldPrism
                    { Prism = prism, Position = Centre + piece.Position, Hoop = piece.Hoop, Ring = piece.Ring });
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Haul] intensity {Intensity}: {rung.HoopCount} hoops of {_rings} rings, {_field.Count} prisms" +
                (rung.Rind ? ", the inner ring shielded" : string.Empty) + ".");
        }

        /// <summary>Still the prism this piece was laid as: alive and where it was laid (the pool re-issues a destroyed
        /// prism somewhere else, under the same reference).</summary>
        static bool Standing(in FieldPrism piece) =>
            piece.Prism && !piece.Prism.destroyed &&
            (piece.Prism.transform.position - piece.Position).sqrMagnitude < 4f;

        void ClearField()
        {
            for (int i = 0; i < _field.Count; i++)
            {
                var piece = _field[i];
                // Only what nobody took: a stolen prism is its thief's mass now, and the scene reload takes it.
                if (Standing(piece) && piece.Prism.Domain == Domains.Blue && piece.Prism.ownerID == FieldOwnerId)
                    piece.Prism.Damage(Vector3.zero, Domains.Blue, string.Empty, devastate: true);
            }
            _field.Clear();
            _hoops.Clear();
            if (_fieldRoot) Destroy(_fieldRoot.gameObject);
            _fieldRoot = null;
        }

        // ── The census (server, for the AI only) ──────────────────────────────

        int CensusIndex(int hoop, int ring, int slot) => (hoop * _rings + ring) * CensusSlots + slot;

        /// <summary>Counts every standing field prism into its hoop, ring and holder. On the AI's slow clock, never
        /// per frame: a few thousand reads.</summary>
        void TakeCensus()
        {
            System.Array.Clear(_census, 0, _census.Length);
            for (int i = 0; i < _field.Count; i++)
            {
                var piece = _field[i];
                if (!Standing(piece)) continue;
                int index = CensusIndex(piece.Hoop, piece.Ring, ChumReef.Slot(piece.Prism.Domain) + 1);
                if (index >= 0 && index < _census.Length) _census[index]++;
            }
        }

        /// <summary>Live prisms on a ring that are not <paramref name="team"/>'s: what its ball can still take.</summary>
        public int Takeable(int hoop, int ring, Domains team)
        {
            if (hoop < 0 || ring < 0 || ring >= _rings) return 0;
            int own = ChumReef.Slot(team) + 1, n = 0;
            for (int slot = 0; slot < CensusSlots; slot++)
            {
                if (slot == own) continue;
                int index = CensusIndex(hoop, ring, slot);
                if (index < _census.Length) n += _census[index];
            }
            return n;
        }

        /// <summary>Live prisms of a hoop held by a team other than <paramref name="team"/> (never the unclaimed).</summary>
        public int RivalHeld(int hoop, Domains team)
        {
            if (hoop < 0) return 0;
            int own = ChumReef.Slot(team) + 1, n = 0;
            for (int ring = 0; ring < _rings; ring++)
                for (int slot = 1; slot < CensusSlots; slot++)
                {
                    if (slot == own) continue;
                    int index = CensusIndex(hoop, ring, slot);
                    if (index < _census.Length) n += _census[index];
                }
            return n;
        }

        protected override void OnCountdownTimerEnded()
        {
            if (!IsServer) return;

            ZeroCounters();
            base.OnCountdownTimerEnded();
            ArmHaulers();

            StopProgressSampler();
            _progressRoutine = StartCoroutine(ProgressRoutine());
        }

        void Update()
        {
            if (IsServer && _hauler.IsArmed && !_finalResultsSent && settings != null)
            {
                if (Time.time >= _nextCensusAt)
                {
                    _nextCensusAt = Time.time + settings.aiCensusSeconds;
                    TakeCensus();
                }
                _hauler.Tick();
            }

            if (_hintPosted || _finalResultsSent || gameData == null || !gameData.IsTurnRunning) return;
            _hintPosted = true;
            var local = gameData.LocalPlayer;
            if (local != null) GameToastAPI.Post(GameToastSituation.HaulHint, local.Domain);
        }

        // ── Lead feedback (server samples, every peer gets the toast) ─────────

        void StopProgressSampler()
        {
            if (_progressRoutine == null) return;
            StopCoroutine(_progressRoutine);
            _progressRoutine = null;
        }

        IEnumerator ProgressRoutine()
        {
            var wait = new WaitForSeconds(Mathf.Max(0.1f, settings ? settings.progressSampleSeconds : 1f));
            while (!_finalResultsSent)
            {
                SampleLead();
                yield return wait;
            }
            _progressRoutine = null;
        }

        void SampleLead()
        {
            if (!IsServer || rule == null || settings == null) return;
            if (Time.time - gameData.TurnStartTime < settings.leadAnnounceAfterSeconds) return;

            var leader = rule.ResolveWinner(gameData);
            if (leader == Domains.Blue || leader == _leaderDomain) return;

            int volume = rule.DomainValue(gameData, leader);
            if (volume <= 0) return;

            bool first = _leaderDomain == Domains.Blue;
            _leaderDomain = leader;
            if (first) return;   // the first leader after the opening is not a CHANGE
            if (Time.time - _lastLeadAnnounce < settings.leadAnnounceMinGapSeconds) return;

            _lastLeadAnnounce = Time.time;
            AnnounceLeadChanged_ClientRpc((int)leader, volume);
        }

        [ClientRpc]
        void AnnounceLeadChanged_ClientRpc(int domain, int volume)
        {
            GameToastAPI.Post(GameToastSituation.DomainRaceLeadChanged, (Domains)domain,
                ((Domains)domain).ToString(), volume.ToString());
        }

        // ── AI (server): haul while ahead, raid while behind ───────────────────

        /// <summary>Hands every AI Thresher to <see cref="HaulHauler"/>. Cleared on the whistle, despawn and replay.</summary>
        void ArmHaulers()
        {
            if (settings == null)
            {
                CSDebug.LogWarning("[HaulController] no settings asset wired; AI haulers not armed.");
                return;
            }
            TakeCensus();
            _nextCensusAt = Time.time + settings.aiCensusSeconds;
            _hauler.Arm(gameData, settings, Centre, _hoops, _rings, this, ShouldRaid);
        }

        /// <summary>An AI raids (works a hoop a rival holds) while its domain trails the best rival by more than its
        /// level's fraction, or once the clock is inside its level's last seconds.</summary>
        bool ShouldRaid(Domains own, int level)
        {
            if (rule == null) return false;

            var monitor = TurnMonitorRemaining();
            float late = HaulSettingsSO.Rung(settings.aiLateRaidSeconds, level);
            if (late > 0f && monitor >= 0f && monitor <= late) return true;

            float deficit = HaulSettingsSO.Rung(settings.aiRaidDeficitFraction, level);
            if (deficit >= 1f) return false;

            int mine = rule.DomainValue(gameData, own);
            int best = 0;
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                if (d == own) continue;
                best = Mathf.Max(best, rule.DomainValue(gameData, d));
            }
            return best > 0 && mine < best * (1f - deficit);
        }

        /// <summary>Seconds left on the round clock, or -1 when this scene has no timed monitor.</summary>
        float TurnMonitorRemaining()
        {
            // Resolved once and cached - there is exactly one monitor per gameplay scene - and
            // re-resolved only if it dies. Asked on the AI's slow decision clock, never per frame.
            if (!_clock) _clock = FindAnyObjectByType<TimeBasedTurnMonitor>();
            return _clock ? _clock.TimeRemaining : -1f;
        }

        TimeBasedTurnMonitor _clock;

        void DisarmHaulers() => _hauler.Disarm();

        // ── Server-authoritative game end at time-out ────────────────────────

        protected override void OnTurnEndedCustom()
        {
            base.OnTurnEndedCustom();
            if (!IsServer || _finalResultsSent) return;
            if (gameData.RoundStatsList == null || gameData.RoundStatsList.Count == 0) return;
            if (rule == null) return;

            var winningDomain = rule.ResolveWinner(gameData);
            if (winningDomain == Domains.Blue) return;

            var winnerRep = gameData.RoundStatsList
                .Where(s => s != null && s.Domain == winningDomain)
                .OrderByDescending(s => MassSpaceBooks.Standing(s, rule))
                .ThenBy(s => s.Name, System.StringComparer.Ordinal)
                .FirstOrDefault();
            if (winnerRep == null) return;

            float finishTime = Mathf.Max(0f, Time.time - gameData.TurnStartTime);
            rule.AssignScores(gameData, winningDomain, finishTime);

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);

            _finalResultsSent = true;
            StopProgressSampler();
            DisarmHaulers();
            SyncFinalScoresSnapshot(winnerRep.Name, winningDomain);
        }

        protected override void SetupNewRound()
        {
            if (_finalResultsSent) return;
            base.SetupNewRound();
        }

        void SyncFinalScoresSnapshot(string winnerName, Domains winnerDomain)
        {
            var statsList = gameData.RoundStatsList;
            int count = statsList.Count;

            var nameArray = new FixedString64Bytes[count];
            var scoreArray = new float[count];
            var domainArray = new int[count];
            var volumeArray = new float[count];
            var stolenArray = new float[count];

            for (int i = 0; i < count; i++)
            {
                nameArray[i] = new FixedString64Bytes(statsList[i].Name);
                scoreArray[i] = statsList[i].Score;
                domainArray[i] = (int)statsList[i].Domain;
                volumeArray[i] = MassSpaceBooks.Standing(statsList[i], rule);
                stolenArray[i] = statsList[i].VolumeStolen;
            }

            SyncFinalScores_ClientRpc(nameArray, scoreArray, domainArray, volumeArray, stolenArray,
                new FixedString64Bytes(winnerName), (int)winnerDomain);
        }

        [ClientRpc]
        void SyncFinalScores_ClientRpc(
            FixedString64Bytes[] names,
            float[] scores,
            int[] domains,
            float[] volumes,
            float[] stolen,
            FixedString64Bytes winnerName,
            int winnerDomain)
        {
            for (int i = 0; i < names.Length; i++)
            {
                string sName = names[i].ToString();
                var stat = gameData.RoundStatsList.FirstOrDefault(s => s.Name == sName);
                if (stat == null)
                {
                    CSDebug.LogError($"[Haul] Client could not match RoundStats for '{sName}'. " +
                                     $"Available: {string.Join(", ", gameData.RoundStatsList.Select(s => $"'{s.Name}'"))}");
                    continue;
                }
                stat.Score = scores[i];
                stat.Domain = (Domains)domains[i];
                // The whistle's snapshot, not the live value: mass can still be destroyed in the
                // frames after the server decided, and the board must show what was decided.
                MassSpaceBooks.SetStanding(stat, rule, volumes[i]);
                stat.VolumeStolen = stolen[i];
            }

            gameData.WinnerName = winnerName.ToString();
            gameData.WinnerDomain = (Domains)winnerDomain;

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);
            gameData.SetResults(rule.BuildResults(gameData));
            gameData.InvokeWinnerCalculated();
            gameData.InvokeMiniGameEnd();
        }

        // ── Replay ───────────────────────────────────────────────────────────

        protected override void OnResetForReplayCustom()
        {
            base.OnResetForReplayCustom();
            _finalResultsSent = false;
            _hintPosted = false;
            _leaderDomain = Domains.Blue;
            _lastLeadAnnounce = float.NegativeInfinity;

            StopProgressSampler();
            DisarmHaulers();

            foreach (var s in gameData.RoundStatsList)
            {
                if (s == null) continue;
                s.VolumeRemaining = 0f;
                s.BooksTotal = 0f;
                s.PrismsRemaining = 0;
                s.VolumeStolen = 0f;
                s.PrismStolen = 0;
                s.Score = 0f;
            }

            gameData.InvokeTurnStarted();
        }
    }
}
