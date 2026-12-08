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
    /// Undermine - the Meerkat's MASS-SPACE game: a timed team race on the volume books (UNDERMINE.md). It replaces the
    /// Meerkat's two separate games, Warren (Mass: build) and Cave-in (Space: break), with one game that scores creation
    /// and destruction as one pair (Docs/ArcadeRestructure/PLAN.md, ruling 2; Yash's core game rule, 2026-12-02).
    ///
    /// <para><b>Build:</b> everything a Meerkat lays is its own volume (VC): its trail, and the EXIT PORTAL every soliton
    /// rings its way out with (six prisms on a hexagon, bigger with Mass; Danger Portal at Mass 5).
    /// <b>Raid:</b> a soliton formed beside mass SWALLOWS it and fires it out of its way out; a fired prism that runs into
    /// another breaks both, credited to the soliton's maker. A rival's prism broken that way is volume taken (VD). With
    /// Steal (Space 5) every swallowed prism becomes the maker's: a neutral plate is volume built, a rival's prism both
    /// built and taken. Shatterplane's neutral plates (from I2) are ammunition and loot: tunnel a plate that lies between
    /// you and a rival and what comes out of the far side caves in their mass. The platform books every lay, steal and
    /// loss (<c>StatsManager</c>, <see cref="VolumeLedger"/>); this controller adds nothing to the score.</para>
    ///
    /// <para><b>Nothing about the Meerkat changes</b> (the LOCKED vessel rule). The mode's levers are the cell (a bare
    /// nucleus cell at I1, Shatterplane's plate environments from I2, authored as this mode's own cell configs), the
    /// scene's omni crystals, the card's per-intensity starting elements, and the AI (<see cref="MeerkatArcadeSteer"/>:
    /// steering only - the hull's own autopilot forms the solitons).</para>
    ///
    /// <para>Structurally <see cref="TreelineController"/> without its laid field (1 round / 1 turn, HasEndGame=false,
    /// timed, the books cleared at the whistle and posted as each pilot's replicated score, the field counted at the
    /// end and the books sent with the final snapshot). MEERKAT-ONLY is enforced by the arcade card's Vessels list.</para>
    /// </summary>
    public class UndermineController : MultiplayerDomainGamesController
    {
        const int BooksStride = 5;

        [Header("Config")]
        [Tooltip("Drag UndermineSettings.asset - the books' sample rate, lead feedback and the AI. The round length lives " +
                 "in EndConditionOverridesSO, resolved by UndermineTimeTurnMonitor.")]
        [SerializeField] UndermineSettingsSO settings;

        [Tooltip("Drag UndermineScoringRule.asset (timed, highest wins, scored on the volume books).")]
        [SerializeField] ScoringRuleSO rule;

        [Header("Arena")]
        [Tooltip("The scene's cell. Read-only to this controller: its centre, nucleus and membrane bound where the AI " +
                 "builds, and its Shatterplane environment (from I2) answers where the plates are.")]
        [SerializeField] Cell arenaCell;

        readonly MeerkatArcadeSteer _steer = new();
        readonly List<MeerkatArcadeSteer.Plate> _plates = new();

        bool _finalResultsSent;
        bool _hintPosted;
        Coroutine _booksRoutine;
        Domains _leaderDomain = Domains.Blue;
        float _lastLeadAnnounce = float.NegativeInfinity;

        /// <summary>The AI's choices this match, for the match record: raids, plates mined, builds, crystals.</summary>
        int _aiRaids, _aiMines, _aiBuilds, _aiCrystals;

        protected override bool UseGolfRules => false;
        protected override bool UseSceneReloadForReplay => true;
        protected override bool HasEndGame => false;

        Vector3 Centre => arenaCell ? arenaCell.transform.position : Vector3.zero;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.ScoringRule = rule;
            numberOfRounds = 1;
            numberOfTurnsPerRound = 1;
            _finalResultsSent = false;
            _hintPosted = false;
            _leaderDomain = Domains.Blue;
        }

        public override void OnNetworkDespawn()
        {
            StopBooksSampler();
            _steer.Disarm();
            base.OnNetworkDespawn();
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

            base.OnCountdownTimerEnded(); // ClientRpc: SetPlayersActive + StartTurn

            if (settings == null)
            {
                CSDebug.LogWarning("[UndermineController] no settings asset wired; the books are not posted and the AI " +
                                   "flies the platform's own steering. Re-run Tools/Build/author_undermine_assets.py.");
                return;
            }

            MeerkatArcadeSteer.CollectPlates(Environment(), _plates);
            _aiRaids = _aiMines = _aiBuilds = _aiCrystals = 0;
            _steer.Arm(gameData, (int)GameModes.Undermine, Centre, PickUndermine,
                s => MeerkatArcadeSteer.Rung(settings.aiRetargetSeconds, s.Level));

            StopBooksSampler();
            _booksRoutine = StartCoroutine(BooksRoutine());
        }

        void Update()
        {
            if (_finalResultsSent || gameData == null || !gameData.IsTurnRunning) return;

            if (!_hintPosted)
            {
                _hintPosted = true;
                var local = gameData.LocalPlayer;
                if (local != null) GameToastAPI.Post(GameToastSituation.UndermineHint, local.Domain);
            }

            if (IsServer && _steer.IsArmed) _steer.Tick();
        }

        /// <summary>The cell's plate environment, or null in a bare cell (I1).</summary>
        SpawnableShatterplane Environment() =>
            arenaCell ? arenaCell.GetComponentInChildren<SpawnableShatterplane>(true) : null;

        // ── AI (server): raid, mine a plate, take a crystal, or build ────────

        /// <summary>
        /// Where an AI Meerkat goes next. By its rung's chance, a RAID: just behind the nearest rival, where their
        /// freshest trail is, so the next soliton forms beside it and swallows it (VD). Otherwise an omni crystal within
        /// reach. Otherwise, where the arena has plates and by its rung's chance, MINE one: a fresh point on the face of
        /// the plate it is working (<see cref="MeerkatArcadeSteer.Seat.StateA"/>; after the rung's number of choices,
        /// counted in <see cref="MeerkatArcadeSteer.Seat.StateB"/>, it moves on - by its rung's chance to the plate lying
        /// between it and the nearest rival, so what the soliton fires out flies on into their mass, else to the
        /// nearest). Otherwise BUILD: a fresh point in open space between the nucleus and the membrane. Steering only.
        /// </summary>
        Vector3 PickUndermine(MeerkatArcadeSteer.Seat seat, Transform self)
        {
            int level = seat.Level;
            Vector3 at = self.position;
            float error = MeerkatArcadeSteer.Rung(settings.aiAimError, level);

            var rival = _steer.NearestRival(seat, at, MeerkatArcadeSteer.Rung(settings.aiRaidRange, level));
            if (rival != null && seat.Rng.NextDouble() < MeerkatArcadeSteer.Rung(settings.aiRaidChance, level))
            {
                _aiRaids++;
                return MeerkatArcadeSteer.Jitter(seat,
                    MeerkatArcadeSteer.Led(rival, -MeerkatArcadeSteer.Rung(settings.aiRaidBehindSeconds, level)), error);
            }

            if (MeerkatArcadeSteer.NearestOmniCrystal(at) is Vector3 crystal &&
                Vector3.Distance(crystal, at) <= settings.aiCrystalReach)
            {
                _aiCrystals++;
                return crystal;
            }

            if (_plates.Count > 0 && seat.Rng.NextDouble() < MeerkatArcadeSteer.Rung(settings.aiMineChance, level))
            {
                _aiMines++;
                int perPlate = Mathf.Max(1, Mathf.RoundToInt(MeerkatArcadeSteer.Rung(settings.aiChoicesPerPlate, level)));
                if (seat.StateA < 0 || seat.StateA >= _plates.Count || seat.StateB >= perPlate)
                {
                    int next = -1;
                    var target = _steer.NearestRival(seat, at, float.MaxValue);
                    if (target?.Vessel?.Transform &&
                        seat.Rng.NextDouble() < MeerkatArcadeSteer.Rung(settings.aiAimAtRivalChance, level))
                        next = MeerkatArcadeSteer.PlateToward(_plates, at, target.Vessel.Transform.position,
                                                               settings.aiPlateRange);
                    if (next < 0) next = MeerkatArcadeSteer.NearestPlate(_plates, seat.StateA, at);
                    seat.StateA = Mathf.Max(0, next);
                    seat.StateB = 0;
                }
                seat.StateB++;
                return MeerkatArcadeSteer.Jitter(seat,
                    MeerkatArcadeSteer.PointOnFace(seat, _plates[seat.StateA], settings.aiFaceSpread), error);
            }

            _aiBuilds++;
            float nucleus = arenaCell ? arenaCell.NucleusWorldRadius : 0f;
            float membrane = arenaCell ? arenaCell.MembraneRadius : 1200f;
            float inner = nucleus + settings.aiLayClearance;
            return MeerkatArcadeSteer.OpenSpacePoint(seat, Centre, inner, membrane * settings.aiLayOuterFraction,
                                                     self.forward);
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
            var wait = new WaitForSeconds(Mathf.Max(0.1f, settings.booksSampleSeconds));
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
            _steer.Disarm();
            SyncFinalScoresSnapshot(winnerRep.Name, winningDomain);
        }

        /// <summary>
        /// The match's record, once, on the server, on the ArcadeMatch log channel (off by default; FrogletTools >
        /// Toolbox > Logging): each pilot's books against what they LAID, STOLE and BROKE, and how the AI spent its
        /// choices. It is the data for UNDERMINE.md's open questions: does the raid pay against the build, and do the
        /// plates matter?
        /// </summary>
        void LogMatchRecord(Domains winner)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;

            var text = new System.Text.StringBuilder();
            // The rung shows as the plate count (0 / 10 / 15 / 8): the shared steering gate keeps the intensity out of
            // every Meerkat game's controller, so the record does not read it either.
            text.Append($"[Undermine] record: {Time.time - gameData.TurnStartTime:0.#} s, ")
                .Append($"winner {winner}, {_plates.Count} plates.");
            foreach (var s in gameData.RoundStatsList)
            {
                if (s == null) continue;
                var line = gameData.VolumeLedger.Get(s.Name);
                text.Append($" | {s.Name} ({s.Domain}): score {line.Total:0}, built {line.Created:0}, taken {line.Reduced:0}, ")
                    .Append($"lost {line.Lost:0}, standing {(line.HasCount ? line.Counted : line.Remaining):0}; ")
                    .Append($"laid {s.VolumeCreated:0}, stolen {s.VolumeStolen:0} in {s.PrismStolen} prisms, ")
                    .Append($"broke {s.HostilePrismsDestroyed} hostile prisms");
            }
            text.Append($" | AI choices: {_aiRaids} raids, {_aiMines} mining, {_aiBuilds} building, {_aiCrystals} crystals");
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
                    CSDebug.LogError($"[Undermine] Client could not match RoundStats for '{sName}'. " +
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
            _steer.Disarm();

            foreach (var s in gameData.RoundStatsList)
                if (s != null) s.Score = 0f;

            gameData.InvokeTurnStarted();
        }
    }
}
