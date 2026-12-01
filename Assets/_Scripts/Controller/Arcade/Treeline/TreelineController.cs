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
    /// Treeline - the Squirrel's MASS-SPACE game: a timed team race on the volume books (TREELINE.md). Avenues of neutral
    /// prisms stand in the cell (laid by this controller on every peer, <see cref="TreelineGrove"/>). A Squirrel flown
    /// down an avenue's bore STEALS every rail prism its skimmer reaches (its Space verb) and is paid skim boost for
    /// each one; its Boost Ring (its Mass verb) lays mass of its own anywhere. A pilot's score is the volume they added
    /// to their own domain plus the volume they took from the others (<see cref="VolumeLedger"/>), so a rival's claimed
    /// avenue is worth twice a neutral one. Most volume built and taken when the clock runs out wins.
    ///
    /// <para><b>The platform keeps the books.</b> <c>StatsManager</c> books every lay, steal and loss for every mode;
    /// this controller only lays the field, clears the books at the whistle, posts them as the live score, steers the
    /// AI and snapshots the end.</para>
    ///
    /// <para><b>The AI only steers.</b> A skim steals on contact, so flying the bore is the whole Space verb; the
    /// hull's own boost policy (<c>SquirrelAIBoostPolicy</c>) lays the Boost Ring on a straight. Nothing about the
    /// Squirrel changes (the LOCKED vessel rule).</para>
    /// </summary>
    public class TreelineController : MultiplayerDomainGamesController
    {
        const string FieldOwnerId = "TreelineGrove";
        const int BooksStride = 5;
        const int DomainSlots = 8;

        [Header("Config")]
        [Tooltip("Drag TreelineSettings.asset - the books' sample rate, lead feedback and the AI's line. The field is " +
                 "TreelineGrove; the round length lives in EndConditionOverridesSO.")]
        [SerializeField] TreelineSettingsSO settings;

        [Tooltip("Drag TreelineScoringRule.asset (timed, highest wins, scored on the volume books).")]
        [SerializeField] ScoringRuleSO rule;

        [Header("Arena")]
        [Tooltip("The scene's cell. Read-only to this controller: its centre places the avenues.")]
        [SerializeField] Cell arenaCell;

        [Tooltip("The environment prism every rail prism is laid from (SpawnablePrism.prefab).")]
        [SerializeField] Prism balePrefab;

        [Tooltip("The nucleus radius (u) the avenues keep clear of. Authored to the cell's nucleus by the generator.")]
        [SerializeField, Min(0f)] float nucleusRadius = 392f;

        [Tooltip("The membrane radius (u) the avenues keep inside. Authored to the cell's membrane by the generator.")]
        [SerializeField, Min(1f)] float membraneRadius = 1200f;

        struct RailPrism
        {
            public Prism Prism;
            public Vector3 LaidAt;
            public int Avenue;
        }

        /// <summary>One AI's pass: which avenue, the points down its bore, and how far along it is.</summary>
        sealed class Pass
        {
            public int Avenue = -1;
            public readonly List<Vector3> Line = new();
            public int Next;
            public float GiveUpAt;
            /// <summary>Passes flown out the far mouth, and passes dropped on the timeout: the match record's.</summary>
            public int Finished, GivenUp;
        }

        readonly List<TreelineGrove.Piece> _pieces = new();
        readonly List<RailPrism> _rails = new();
        readonly Dictionary<IPlayer, Pass> _passes = new();
        TreelineGrove.Rung _rung;
        int[] _avenueNeutral = System.Array.Empty<int>();
        int[,] _avenueOwned = new int[0, DomainSlots];
        Transform _fieldRoot;
        float _nextCensus;

        bool _finalResultsSent;
        bool _hintPosted;
        Coroutine _booksRoutine;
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
        }

        public override void OnNetworkDespawn()
        {
            StopBooksSampler();
            DisarmPilots();
            ClearField();
            base.OnNetworkDespawn();
        }

        // ── The field (every peer) ───────────────────────────────────────────

        void LayField()
        {
            ClearField();
            if (!balePrefab)
            {
                CSDebug.LogWarning("[Treeline] no balePrefab on the controller - the avenues are not laid. " +
                                   "Re-run Tools/Build/author_treeline_assets.py.");
                return;
            }

            _rung = TreelineGrove.ForIntensity(Intensity);
            TreelineGrove.Lay(Intensity, nucleusRadius, membraneRadius, _pieces);
            _fieldRoot = new GameObject("TreelineGrove").transform;
            _fieldRoot.position = Centre;
            var trail = new Trail();
            var scale = TreelineGrove.PrismScale;

            _avenueNeutral = new int[_rung.Avenues];
            _avenueOwned = new int[_rung.Avenues, DomainSlots];

            for (int i = 0; i < _pieces.Count; i++)
            {
                var piece = _pieces[i];
                var prism = PrismTrailBuilder.LayOne(balePrefab,
                    new PrismLay(new SpawnPoint(piece.Position, piece.Rotation, scale), Domains.Blue,
                                 piece.Shielded ? PrismKind.Shielded : PrismKind.Plain),
                    _fieldRoot, trail, FieldOwnerId, watchForReveal: true);
                if (!prism) continue;
                _rails.Add(new RailPrism { Prism = prism, LaidAt = prism.transform.position, Avenue = piece.Avenue });
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Treeline] intensity {Intensity}: {_rung.Avenues} avenues of {_rung.Rails} rails, {_rails.Count} prisms.");
        }

        /// <summary>Still the prism laid here: alive and where it was laid (a pooled prism re-issued elsewhere is not).</summary>
        static bool Standing(in RailPrism rail) =>
            rail.Prism && !rail.Prism.destroyed && (rail.Prism.transform.position - rail.LaidAt).sqrMagnitude < 1f;

        void ClearField()
        {
            for (int i = 0; i < _rails.Count; i++)
            {
                var rail = _rails[i];
                // Only what nobody took: a stolen prism is its thief's, and the scene unload retires it with the rest.
                if (Standing(rail) && rail.Prism.Domain == Domains.Blue && rail.Prism.ownerID == FieldOwnerId)
                    rail.Prism.Damage(Vector3.zero, Domains.Blue, string.Empty, devastate: true);
            }
            _rails.Clear();
            if (_fieldRoot) Destroy(_fieldRoot.gameObject);
            _fieldRoot = null;
        }

        /// <summary>Server, on the AI's slow clock: how many prisms each avenue still holds, neutral and by owner.</summary>
        void TakeCensus()
        {
            System.Array.Clear(_avenueNeutral, 0, _avenueNeutral.Length);
            System.Array.Clear(_avenueOwned, 0, _avenueOwned.Length);
            for (int i = 0; i < _rails.Count; i++)
            {
                var rail = _rails[i];
                if (!Standing(rail) || rail.Avenue < 0 || rail.Avenue >= _avenueNeutral.Length) continue;
                var domain = rail.Prism.Domain;
                if (domain == Domains.Blue) { _avenueNeutral[rail.Avenue]++; continue; }
                int slot = (int)domain;
                if (slot >= 0 && slot < DomainSlots) _avenueOwned[rail.Avenue, slot]++;
            }
        }

        /// <summary>What a pass down <paramref name="avenue"/> is worth to <paramref name="own"/>: every neutral prism
        /// one, every rival's prism <paramref name="rivalWeight"/> (a steal from a rival counts in both books).</summary>
        float AvenueWorth(int avenue, Domains own, float rivalWeight)
        {
            float worth = _avenueNeutral[avenue];
            for (int slot = 0; slot < DomainSlots; slot++)
                if (slot != (int)own) worth += rivalWeight * _avenueOwned[avenue, slot];
            return worth;
        }

        protected override void OnCountdownTimerEnded()
        {
            if (!IsServer) return;

            // The round counts only what was built and taken in it.
            gameData.VolumeLedger.Clear();
            var list = gameData.RoundStatsList;
            if (list != null)
                for (int i = 0; i < list.Count; i++)
                    if (list[i] != null) list[i].Score = 0f;

            base.OnCountdownTimerEnded();
            ArmPilots();

            StopBooksSampler();
            _booksRoutine = StartCoroutine(BooksRoutine());
        }

        void Update()
        {
            if (_hintPosted || _finalResultsSent || gameData == null || !gameData.IsTurnRunning) return;
            _hintPosted = true;
            var local = gameData.LocalPlayer;
            if (local != null) GameToastAPI.Post(GameToastSituation.TreelineHint, local.Domain);
        }

        // ── The books as the live score (server posts, every peer reads) ──────

        void StopBooksSampler()
        {
            if (_booksRoutine == null) return;
            StopCoroutine(_booksRoutine);
            _booksRoutine = null;
        }

        IEnumerator BooksRoutine()
        {
            var wait = new WaitForSeconds(Mathf.Max(0.1f, settings ? settings.booksSampleSeconds : 0.5f));
            while (!_finalResultsSent)
            {
                PostBooks();
                SampleLead();
                yield return wait;
            }
            _booksRoutine = null;
        }

        /// <summary>Every pilot's VC + VD into their replicated score, which is what the rule folds a domain from.</summary>
        void PostBooks()
        {
            if (!IsServer) return;
            var list = gameData.RoundStatsList;
            if (list == null) return;
            for (int i = 0; i < list.Count; i++)
            {
                var stats = list[i];
                if (stats == null) continue;
                float total = gameData.VolumeLedger.Get(stats.Name).Total;
                if (!Mathf.Approximately(stats.Score, total)) stats.Score = total;
            }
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

        // ── AI (server): fly the bore of the avenue worth most ───────────────

        /// <summary>
        /// Every AI Squirrel picks the avenue worth most for the flight it costs (prisms it can still take, a rival's
        /// weighted by its rung of <see cref="TreelineSettingsSO.aiRivalPrismWeight"/>, over the distance to the nearer
        /// mouth), lines up <see cref="TreelineSettingsSO.aiRunUp"/> short of that mouth and flies the bore point by
        /// point out the far end. It only STEERS (<see cref="AIPilot.SetExternalTargetProvider"/>): the skim steals by
        /// contact and the hull's own boost policy lays the ring. Difficulty is the seat's AI level, never the
        /// intensity. Cleared on the whistle, despawn and replay.
        /// </summary>
        void ArmPilots()
        {
            if (settings == null)
            {
                CSDebug.LogWarning("[TreelineController] no settings asset wired; AI pilots not armed.");
                return;
            }

            _passes.Clear();
            foreach (var p in gameData.Players)
            {
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var pilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (pilot == null) continue;

                var captured = p;
                int level = (int)gameData.AIDifficultyFor(p);
                var pass = new Pass();
                _passes[captured] = pass;

                pilot.SetExternalTargetProvider(() =>
                {
                    Vector3 centre = Centre;
                    var selfTf = captured.Vessel?.Transform;
                    if (selfTf == null || _finalResultsSent) return centre;

                    float now = Time.time;
                    if (now >= _nextCensus)
                    {
                        _nextCensus = now + 0.5f;
                        TakeCensus();
                    }

                    Vector3 at = selfTf.position;
                    if (pass.Avenue < 0 || pass.Next >= pass.Line.Count || now >= pass.GiveUpAt)
                    {
                        if (pass.Avenue >= 0 && pass.Next < pass.Line.Count) pass.GivenUp++;
                        ChoosePass(captured, pass, at, level);
                    }
                    if (pass.Avenue < 0)
                        return arenaCell ? arenaCell.GetExplosionTarget(captured.Domain) : centre;

                    // Move on when the point is reached, or already behind the hull (a fast pass overshoots).
                    Vector3 to = pass.Line[pass.Next] - at;
                    float arrive = settings.aiArriveDistance;
                    if (to.sqrMagnitude < arrive * arrive ||
                        (pass.Next > 0 && Vector3.Dot(to, selfTf.forward) < 0f && to.sqrMagnitude < arrive * arrive * 9f))
                    {
                        pass.Next++;
                        if (pass.Next >= pass.Line.Count)
                        {
                            pass.Finished++;
                            return at + selfTf.forward * arrive;
                        }
                    }
                    return pass.Line[pass.Next];
                });
            }
        }

        void ChoosePass(IPlayer player, Pass pass, Vector3 at, int level)
        {
            pass.Avenue = -1;
            pass.Line.Clear();
            pass.Next = 0;

            float rivalWeight = TreelineSettingsSO.Rung(settings.aiRivalPrismWeight, level);
            float least = TreelineSettingsSO.Rung(settings.aiMinPrismsWorthAPass, level);
            Vector3 centre = Centre;
            float half = 0.5f * _rung.Length;

            int best = -1;
            float bestScore = 0f;
            bool bestFromEnd = false;
            for (int avenue = 0; avenue < _rung.Avenues; avenue++)
            {
                float worth = AvenueWorth(avenue, player.Domain, rivalWeight);
                if (worth < least || ClaimedByAnother(player, avenue)) continue;

                Vector3 mouthA = centre + TreelineGrove.BorePoint(_rung, avenue, -half, nucleusRadius, membraneRadius, out _, out _);
                Vector3 mouthB = centre + TreelineGrove.BorePoint(_rung, avenue, half, nucleusRadius, membraneRadius, out _, out _);
                float dA = (mouthA - at).magnitude, dB = (mouthB - at).magnitude;
                float score = worth / (Mathf.Min(dA, dB) + 200f);
                if (score <= bestScore) continue;
                bestScore = score;
                best = avenue;
                bestFromEnd = dB < dA;
            }
            if (best < 0) return;

            TreelineGrove.BoreLine(_rung, best, nucleusRadius, membraneRadius, settings.aiBoreSamples, settings.aiRunUp,
                                   pass.Line);
            for (int i = 0; i < pass.Line.Count; i++) pass.Line[i] += centre;
            if (bestFromEnd) pass.Line.Reverse();
            pass.Avenue = best;
            pass.GiveUpAt = Time.time + TreelineSettingsSO.Rung(settings.aiAvenueTimeoutSeconds, level);
        }

        /// <summary>Two AIs in one bore meet head on, so an avenue another AI is flying is left to it.</summary>
        bool ClaimedByAnother(IPlayer player, int avenue)
        {
            foreach (var kv in _passes)
                if (kv.Key != player && kv.Value.Avenue == avenue && kv.Value.Next < kv.Value.Line.Count) return true;
            return false;
        }

        void DisarmPilots()
        {
            _passes.Clear();
            var players = gameData != null ? gameData.Players : null;
            if (players == null) return;
            foreach (var p in players)
            {
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status is Component c && c && c.TryGetComponent(out AIPilot ai)) ai.ClearExternalTargetProvider();
            }
        }

        // ── Server-authoritative game end at time-out ────────────────────────

        protected override void OnTurnEndedCustom()
        {
            base.OnTurnEndedCustom();
            if (!IsServer || _finalResultsSent) return;
            if (gameData.RoundStatsList == null || gameData.RoundStatsList.Count == 0) return;
            if (rule == null) return;

            // The second way to the number (Garrett, 2026-11-18): what every pilot still owns, measured from the field.
            gameData.VolumeLedger.CountLive(PrismSpatialIndex.Instance,
                gameData.RoundStatsList.Where(s => s != null).Select(s => s.Name).ToList());

            // Scores first: the winner is the domain whose pilots built and took the most, at this instant.
            rule.AssignScores(gameData, Domains.Blue, Mathf.Max(0f, Time.time - gameData.TurnStartTime));
            var winningDomain = rule.ResolveWinner(gameData);
            if (winningDomain == Domains.Blue) return;

            var winnerRep = gameData.RoundStatsList
                .Where(s => s != null && s.Domain == winningDomain)
                .OrderByDescending(s => s.Score)
                .ThenBy(s => s.Name, System.StringComparer.Ordinal)
                .FirstOrDefault();
            if (winnerRep == null) return;

            gameData.SortRoundStats(UseGolfRules);
            gameData.CalculateDomainStats(UseGolfRules);

            _finalResultsSent = true;
            StopBooksSampler();
            LogMatchRecord(winningDomain);
            DisarmPilots();
            SyncFinalScoresSnapshot(winnerRep.Name, winningDomain);
        }

        /// <summary>
        /// The match's record, once, on the server, on the ArcadeMatch log channel (off by default; FrogletTools >
        /// Toolbox > Logging): what each pilot LAID against what they STOLE, their books, how the rails ended and how
        /// the AIs' passes went. It is the data for TREELINE.md's open questions: do the avenues decide a match or
        /// does the trail, and does an AI hold a bore?
        /// </summary>
        void LogMatchRecord(Domains winner)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;

            TakeCensus();
            int neutral = 0, owned = 0;
            for (int avenue = 0; avenue < _avenueNeutral.Length; avenue++)
            {
                neutral += _avenueNeutral[avenue];
                for (int slot = 0; slot < DomainSlots; slot++) owned += _avenueOwned[avenue, slot];
            }

            var text = new System.Text.StringBuilder();
            text.Append($"[Treeline] record: intensity {Intensity}, {Time.time - gameData.TurnStartTime:0.#} s, winner {winner}. ")
                .Append($"Rails: {_rails.Count} laid, {neutral} still neutral, {owned} owned, {_rails.Count - neutral - owned} gone.");
            foreach (var s in gameData.RoundStatsList)
            {
                if (s == null) continue;
                var line = gameData.VolumeLedger.Get(s.Name);
                text.Append($" | {s.Name} ({s.Domain}): score {line.Total:0}, built {line.Created:0}, taken {line.Reduced:0}, ")
                    .Append($"lost {line.Lost:0}, standing {(line.HasCount ? line.Counted : line.Remaining):0}; ")
                    .Append($"laid {s.VolumeCreated:0}, stolen {s.VolumeStolen:0} in {s.PrismStolen} prisms");
            }
            foreach (var kv in _passes)
                text.Append($" | AI {kv.Key.Name}: {kv.Value.Finished} passes finished, {kv.Value.GivenUp} given up");
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, text.ToString());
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
            // The volume books, five numbers a pilot (built, taken, lost, super-shields, counted): the server kept
            // them, so every client's scoreboard shows the server's breakdown, not zeros.
            var booksArray = new float[count * BooksStride];

            for (int i = 0; i < count; i++)
            {
                nameArray[i] = new FixedString64Bytes(statsList[i].Name);
                scoreArray[i] = statsList[i].Score;
                domainArray[i] = (int)statsList[i].Domain;
                var line = gameData.VolumeLedger.Get(statsList[i].Name);
                int o = i * BooksStride;
                booksArray[o] = line.Created;
                booksArray[o + 1] = line.Reduced;
                booksArray[o + 2] = line.Lost;
                booksArray[o + 3] = line.SuperShieldsBroken;
                booksArray[o + 4] = line.HasCount ? line.Counted : float.NaN;
            }

            SyncFinalScores_ClientRpc(nameArray, scoreArray, domainArray, booksArray,
                new FixedString64Bytes(winnerName), (int)winnerDomain);
        }

        [ClientRpc]
        void SyncFinalScores_ClientRpc(
            FixedString64Bytes[] names,
            float[] scores,
            int[] domains,
            float[] books,
            FixedString64Bytes winnerName,
            int winnerDomain)
        {
            for (int i = 0; i < names.Length; i++)
            {
                string sName = names[i].ToString();
                var stat = gameData.RoundStatsList.FirstOrDefault(s => s.Name == sName);
                if (stat == null)
                {
                    CSDebug.LogError($"[Treeline] Client could not match RoundStats for '{sName}'. " +
                                     $"Available: {string.Join(", ", gameData.RoundStatsList.Select(s => $"'{s.Name}'"))}");
                    continue;
                }
                stat.Score = scores[i];
                stat.Domain = (Domains)domains[i];

                int o = i * BooksStride;
                if (books == null || o + BooksStride > books.Length) continue;
                float counted = books[o + 4];
                gameData.VolumeLedger.Set(sName, new VolumeLedger.Line
                {
                    Created = books[o],
                    Reduced = books[o + 1],
                    Lost = books[o + 2],
                    SuperShieldsBroken = Mathf.RoundToInt(books[o + 3]),
                    Counted = float.IsNaN(counted) ? 0f : counted,
                    HasCount = !float.IsNaN(counted),
                });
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

            StopBooksSampler();
            DisarmPilots();

            foreach (var s in gameData.RoundStatsList)
                if (s != null) s.Score = 0f;

            gameData.InvokeTurnStarted();
        }
    }
}
