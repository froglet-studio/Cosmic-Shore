using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Maelstrom hub's ready-up and countdown: who has pressed READY, which round is drawn,
    /// and when it launches.
    ///
    /// <para><b>It is a plain MonoBehaviour, and that is the point.</b> Its predecessor
    /// (<c>MaelstromLobbyNetwork</c>) was a <c>NetworkBehaviour</c> that had to be placed in the
    /// Maelstrom scene to exist at all - and it never was. The scene shipped with
    /// <c>lobbyNetwork: {fileID: 0}</c>, so the ready-up it was written to drive had not run once:
    /// the hub fell through to a local fallback where the host's button started the round
    /// immediately and nobody else's did anything. Placing it correctly would have fixed that
    /// scene; moving the state onto <see cref="Player"/> - which is networked, persistent, and
    /// already in every scene - means there is nothing left to place, so no future edit of that
    /// scene can un-wire it again. The trade is stated on
    /// <see cref="Player.NetMaelstromRound"/>: the session ticket is written to every player
    /// rather than to one object.</para>
    ///
    /// <para><b>Authority.</b> The host arms the deadline, counts the presses and calls
    /// <see cref="MaelstromController.BeginNextRound"/>. Every peer only READS - the countdown it
    /// renders is derived from one synchronised <c>ServerTime</c> instant, so no peer ticks a
    /// clock of its own and two machines cannot disagree about how long is left.</para>
    ///
    /// <para><b>No clock between matches (Shombith, 2026-12-02: "remove the ready timer in maelstrom
    /// between matches").</b> The round launches when every pilot has pressed READY, at once: no
    /// auto-start and no 3-2-1. All three fields below ship at 0, which is "off"; a value above 0
    /// brings that clock back (the auto-start and the all-ready delay are one deadline, readying
    /// up SNAPS it in to <see cref="allReadySeconds"/>). The cost is stated: a pilot who never
    /// readies holds the party in the hub - until a pilot has waited
    /// <see cref="MaelstromDataSO.StartWithoutThemSeconds"/>, when the HOST may press "Start without them"
    /// (<see cref="StartWithoutThem"/>): the AI flies each unready pilot's seat for that game only.</para>
    ///
    /// <para>Only ever active in <see cref="MaelstromPhase.Lobby"/> (the opening lobby and the
    /// between-round hub). It stays idle on the summary/stats screen, which shares the scene.</para>
    /// </summary>
    public class MaelstromLobby : MonoBehaviour
    {
        [Header("Data")]
        [SerializeField] GameDataSO gameData;
        [SerializeField] MaelstromDataSO tournamentData;

        [Header("Countdown (seconds)")]
        [Tooltip("Auto-start delay when NOT everyone is ready. 0 = never: the hub waits until every " +
                 "pilot has readied.")]
        [SerializeField, Min(0f)] float autoStartSeconds = 0f;

        [Tooltip("Start delay once EVERY connected player has readied. 0 = launch at once.")]
        [SerializeField, Min(0f)] float allReadySeconds = 0f;

        [Tooltip("How many seconds out the GAME STARTS IN counter becomes visible. 0 = never shown.")]
        [SerializeField, Min(0f)] float countdownVisibleSeconds = 0f;

        [Header("Hand-over to the round")]
        [Tooltip("Longest the host holds the round's scene load, after the countdown reaches zero, " +
                 "while the hub's arena is handed to the prism pool for the round to reuse (that " +
                 "includes waiting for a preview still being laid). The arena eases away meanwhile. " +
                 "The load starts as soon as the hand-over finishes; at this limit it starts anyway " +
                 "and the round clones what was not parked. 0 does not wait.")]
        [SerializeField, Min(0f)] float parkArenaMaxSeconds = 5f;

        // The host's authoritative copy. Mirrored onto every Player so peers can read it; held
        // here as well so a player object spawning late can be caught up (see PublishTicket).
        MaelstromRoundTicket _authoritative = MaelstromRoundTicket.None;

        bool _armed;      // server: deadline set for this hub visit
        bool _started;    // server: the countdown reached zero and the launch began (one-shot)
        bool _launchHeld; // server: zero reached, BeginNextRound waits on the arena hand-over
        float _firstReadyAt = -1f;   // server: unscaled time the first pilot readied this hub visit (-1 = none yet)
        float _launchHoldDeadline;   // unscaled time at which a held launch goes anyway

        readonly List<IPlayer> _humans = new();

        static bool IsHost => NetworkManager.Singleton == null || NetworkManager.Singleton.IsServer;

        /// <summary>True while the hub (not the summary/stats screen) owns the screen.</summary>
        public bool IsCountingDown =>
            MaelstromController.Instance != null &&
            MaelstromController.Instance.Phase == MaelstromPhase.Lobby;

        /// <summary>The ticket as THIS peer currently sees it.</summary>
        public MaelstromRoundTicket Ticket { get; private set; } = MaelstromRoundTicket.None;

        /// <summary>The drawn mode this hub is standing in front of, or null before the draw lands.</summary>
        public SO_ArcadeGame PendingGame => tournamentData != null ? tournamentData.PendingGame : null;

        /// <summary>The intensity rolled for the drawn mode (1 until the draw lands).</summary>
        public int PendingIntensity =>
            tournamentData != null && tournamentData.PendingIntensity > 0 ? tournamentData.PendingIntensity : 1;

        /// <summary>
        /// Whole seconds until the round launches (ceil, never negative). Shows the full
        /// auto-start delay before the host has armed anything, so the hub never opens on "0".
        /// </summary>
        public int SecondsRemaining
        {
            get
            {
                var nm = NetworkManager.Singleton;
                if (nm == null || !Ticket.IsArmed) return Mathf.CeilToInt(autoStartSeconds);
                return Mathf.Max(0, Mathf.CeilToInt((float)(Ticket.StartServerTime - nm.ServerTime.Time)));
            }
        }

        /// <summary>True while the 3-2-1 should be on screen - the last few seconds either way.</summary>
        public bool ShowFinalCountdown => countdownVisibleSeconds > 0f && Ticket.IsArmed &&
                                          SecondsRemaining <= Mathf.CeilToInt(countdownVisibleSeconds);

        /// <summary>This peer's own ready state.</summary>
        public bool LocalReady
        {
            get
            {
                var local = LocalPlayer();
                return local != null && local.IsMaelstromReady;
            }
        }

        public int ReadyCount
        {
            get
            {
                RefreshHumans();
                int n = 0;
                for (int i = 0; i < _humans.Count; i++)
                    if (_humans[i].IsMaelstromReady) n++;
                return n;
            }
        }

        public int TotalPlayers
        {
            get
            {
                RefreshHumans();
                return _humans.Count;
            }
        }

        /// <summary>
        /// The human pilots the hub waits on, in a stable order, so the view can draw a face per
        /// ready press. AI are absent by construction: they have no button, so a chip for one
        /// could never change and would read as a player who never arrives - the same argument
        /// the connecting panel's roster already makes.
        /// </summary>
        public IReadOnlyList<IPlayer> HumanPlayers
        {
            get
            {
                RefreshHumans();
                return _humans;
            }
        }

        /// <summary>
        /// Host only: may the host start the round now WITHOUT the pilots who have not readied? True once a pilot has
        /// been ready for <see cref="MaelstromDataSO.StartWithoutThemSeconds"/> while somebody still is not (atlas hole
        /// round.party 1). Nothing starts by itself: the host decides (no timer between rounds, Shombith 2026-12-02).
        /// </summary>
        public bool CanStartWithoutThem
        {
            get
            {
                if (!IsHost || !IsCountingDown || _started || !_armed || _firstReadyAt < 0f) return false;
                float wait = tournamentData != null ? tournamentData.StartWithoutThemSeconds : 0f;
                return OffersStartWithoutThem(ReadyCount, TotalPlayers, Time.unscaledTime - _firstReadyAt, wait);
            }
        }

        /// <summary>
        /// Is "Start without them" offered? Someone is ready, someone is not, and the first ready press is
        /// <paramref name="waitSeconds"/> old. 0 seconds = never offered.
        /// </summary>
        internal static bool OffersStartWithoutThem(int ready, int total, float sinceFirstReady, float waitSeconds) =>
            waitSeconds > 0f && ready > 0 && ready < total && sinceFirstReady >= waitSeconds;

        /// <summary>
        /// Host only: launch the round now. The host counts as ready (they chose to start); every other human pilot
        /// not yet ready is a STAND-IN for this game: <see cref="Player.SetMaelstromStandInServer"/> replicates it, and
        /// on that pilot's own machine <see cref="MaelstromStandInPilot"/> hands their hull to the AI once the round
        /// runs. They stay in the party, and the flag clears with the next scene load, so they are back in their seat
        /// for the next game. The launch itself is the ordinary one (the deadline set to now), so the hub's bots, the
        /// arena hand-over and the load run exactly as when everyone readies.
        /// </summary>
        public bool StartWithoutThem()
        {
            if (!CanStartWithoutThem) return false;
            var nm = NetworkManager.Singleton;
            if (nm == null) return false;

            var host = LocalPlayer();
            if (host != null && !host.IsMaelstromReady) host.SetMaelstromReady(true);

            RefreshHumans();
            int standIns = 0;
            for (int i = 0; i < _humans.Count; i++)
            {
                if (_humans[i] is not Player p || p.IsMaelstromReady || ReferenceEquals(p, host)) continue;
                p.SetMaelstromStandInServer();
                standIns++;
            }

            _authoritative.StartServerTime = nm.ServerTime.Time;
            NetSessionRecorder.Mark("maelstromStartWithout", standIns.ToString());
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[MaelstromLobby] The host started without {standIns} pilot(s); the AI flies their seats this round.");
            return true;
        }

        // ── Local input ──────────────────────────────────────────────────────────

        public void ToggleLocalReady() => SetLocalReady(!LocalReady);

        public void SetLocalReady(bool ready)
        {
            var local = LocalPlayer();
            if (local == null) return;
            if (local.IsMaelstromReady == ready) return;
            local.SetMaelstromReady(ready);
        }

        // ── Drive ────────────────────────────────────────────────────────────────

        void Update()
        {
            ReadTicket();

            if (!IsHost) return;
            if (!IsCountingDown) return;

            var tc = MaelstromController.Instance;
            var nm = NetworkManager.Singleton;
            if (tc == null || nm == null) return;

            if (!_armed)
            {
                // Draw the round BEFORE arming, so the ticket the party receives already names the
                // mode its preview has to build. Arming first would publish a countdown against a
                // round nobody can see yet, and every peer would spend the first frames of the hub
                // showing an empty preview frame for a game that had in fact been chosen.
                tc.PrepareNextRound();

                // Fix the field before anything reads it: SeatCount pilots, the party's humans
                // plus AI for the rest, and the AI roster DEALT here rather than by whichever
                // round happens to backfill first. The hub is where a player decides whether to
                // ready up, so it is the last place that should be vague about who they are
                // racing.
                RefreshHumans();
                tc.ApplyRoster(_humans);

                _authoritative = new MaelstromRoundTicket
                {
                    GameIndex = (short)Mathf.Clamp(tournamentData != null ? tournamentData.PendingGameIndex : -1,
                                                   -1, short.MaxValue),
                    Intensity = (byte)Mathf.Clamp(tournamentData != null ? tournamentData.PendingIntensity : 0, 0, 255),
                    // Unarmed (0) without an auto-start: only everyone readying sets the instant.
                    StartServerTime = autoStartSeconds > 0f ? nm.ServerTime.Time + autoStartSeconds : 0d,
                };
                _armed = true;
                ClearReadyFlags();
            }

            if (_firstReadyAt < 0f && ReadyCount > 0) _firstReadyAt = Time.unscaledTime;
            MaybeSnapToAllReady(nm);
            PublishTicket();

            // NOT after _started. DespawnHubBots clears the spawner's per-seat ledger, and this
            // Update keeps running for the frames between BeginNextRound and the scene actually
            // loading - so an ungated call would re-field every bot it had just taken down, and
            // those bodies are spawned destroyWithScene:false, which means they would survive the
            // load and double the round's AI. The teardown has to be the LAST thing that happens
            // to the roster in this hub.
            if (!_started) EnsureHubBots();

            if (!_started && _authoritative.IsArmed && nm.ServerTime.Time >= _authoritative.StartServerTime)
            {
                _started = true;

                // The round's own scene spawns these same seats from RequestedAIBackfillCount, so
                // the hub's bodies come down FIRST or every bot is fielded twice. Before
                // BeginNextRound, which loads the scene.
                ResolveHubInitializer()?.DespawnHubBots();

                // Hand the previewed arena to the prism pool BEFORE the load: the round lays the
                // same world, and prisms parked now are re-issued there instead of cloned again
                // (two full lays a round, each a long frame with Relay live, is where a host
                // dropped the party: Docs/Reports/MAELSTROM_MULTIPLAYER_RUNS.md finding 1). Every
                // peer starts its own hand-over at zero (MaelstromSceneView); only the host can
                // hold the load for it, and only for parkArenaMaxSeconds.
                var preview = ResolvePreviewHost();
                if (preview) preview.ParkArenaForRound();
                _launchHeld = true;
                _launchHoldDeadline = Time.unscaledTime + parkArenaMaxSeconds;
            }

            if (_launchHeld)
            {
                var preview = ResolvePreviewHost();
                bool handOverRunning = preview && preview.IsParkingArena;
                if (ShouldLaunchNow(handOverRunning, Time.unscaledTime, _launchHoldDeadline))
                {
                    _launchHeld = false;
                    // Still running at the limit: the round clones what was not parked. Say so in the
                    // test log, or a run with "Prisms reused 0" has nothing that explains it.
                    if (handOverRunning)
                        NetSessionRecorder.Mark("arenaParkCutShort", $"{parkArenaMaxSeconds:0.0}s");
                    tc.BeginNextRound();
                }
            }
        }

        /// <summary>
        /// Does a launch held for the arena hand-over go now? When the hand-over is no longer
        /// running (finished, or there was nothing to hand over), or at the deadline whatever it is
        /// doing - a hand-over that stalls must never hold the party on the launch sheet.
        /// </summary>
        internal static bool ShouldLaunchNow(bool handOverRunning, float now, float deadline) =>
            !handOverRunning || now >= deadline;

        MaelstromPreviewHost _previewHost;

        /// <summary>The hub's preview panel, found once. Null in a hub with none: nothing to hand over.</summary>
        MaelstromPreviewHost ResolvePreviewHost()
        {
            if (_previewHost) return _previewHost;
            _previewHost = FindFirstObjectByType<MaelstromPreviewHost>(FindObjectsInactive.Include);
            return _previewHost;
        }

        MaelstromHubVesselInitializer _hubInitializer;

        /// <summary>
        /// The hub's spawner, found once. Null in a hub scene that carries no spawn pair, which is
        /// a survivable state - the arena is then look-only, and this simply fields no bots.
        /// </summary>
        MaelstromHubVesselInitializer ResolveHubInitializer()
        {
            if (_hubInitializer) return _hubInitializer;
            _hubInitializer = FindFirstObjectByType<MaelstromHubVesselInitializer>(FindObjectsInactive.Exclude);
            return _hubInitializer;
        }

        /// <summary>
        /// Put the tournament's AI in the sky beside the party. Called every host tick because the
        /// seats can be re-dealt while the hub is open (a player joining or leaving changes how
        /// many are needed); the spawner itself is idempotent per seat NAME, so a tick that finds
        /// nothing new costs one loop over three entries.
        /// </summary>
        void EnsureHubBots()
        {
            if (tournamentData == null) return;
            ResolveHubInitializer()?.EnsureHubBots(tournamentData.MaelstromAISeats, PendingGame);
        }

        /// <summary>
        /// Once every connected human has readied, pull the deadline in to
        /// <see cref="allReadySeconds"/>.
        ///
        /// <para>Deliberately one-way. Un-readying after the snap does NOT push the deadline back
        /// out: the party has already been shown a 3-2-1, and letting one player cancel it is a
        /// griefing lever on a screen whose whole job is to get everyone into the next round.</para>
        /// </summary>
        void MaybeSnapToAllReady(NetworkManager nm)
        {
            RefreshHumans();
            if (_humans.Count == 0) return;

            for (int i = 0; i < _humans.Count; i++)
                if (!_humans[i].IsMaelstromReady) return;

            double snap = nm.ServerTime.Time + allReadySeconds;
            if (!_authoritative.IsArmed || snap < _authoritative.StartServerTime)
                _authoritative.StartServerTime = snap;
        }

        /// <summary>
        /// Push the authoritative ticket onto every player whose copy differs. Re-checked every
        /// frame rather than written once, so a client that connects (or whose Player spawns) in
        /// the middle of a hub is caught up without anyone having to notice it arrived.
        /// </summary>
        void PublishTicket()
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || nm.SpawnManager == null) return;

            var roster = MaelstromRosterTicket.From(
                tournamentData != null ? tournamentData.MaelstromAISeats : null);

            var spawned = nm.SpawnManager.SpawnedObjectsList;
            foreach (var no in spawned)
            {
                if (no == null || !no.TryGetComponent<Player>(out var p)) continue;
                p.SetMaelstromRoundServer(_authoritative);
                p.SetMaelstromRosterServer(roster);
            }
        }

        void ClearReadyFlags()
        {
            var nm = NetworkManager.Singleton;
            if (nm == null || nm.SpawnManager == null) return;

            foreach (var no in nm.SpawnManager.SpawnedObjectsList)
                if (no != null && no.TryGetComponent<Player>(out var p))
                    p.SetMaelstromReady(false);
        }

        /// <summary>
        /// Mirror the replicated ticket into <see cref="MaelstromDataSO"/> so every other reader -
        /// the preview host, the round cards, the splash formatter - asks the same asset the host
        /// does and never has to know which side of the wire it is on.
        /// </summary>
        void ReadTicket()
        {
            var ticket = ResolveTicket();
            Ticket = ticket;

            if (tournamentData == null) return;

            ReadRoster();

            // The HOST owns PendingGameIndex outright (it drew it); overwriting it from a ticket
            // that has not been published yet this frame would blank the draw it just made.
            if (IsHost) return;

            if (!ticket.HasGame)
            {
                tournamentData.ClearPendingRound();
                return;
            }

            tournamentData.PendingGameIndex = ticket.GameIndex;
            tournamentData.PendingIntensity = ticket.Intensity;
            var game = tournamentData.PendingGame;
            if (game != null)
            {
                tournamentData.NextGameName = game.DisplayName;
                tournamentData.NextGameIntensity = ticket.Intensity;
            }
        }

        /// <summary>
        /// Mirror the replicated AI roster into <see cref="MaelstromDataSO.MaelstromAISeats"/> on
        /// a CLIENT, so the hub's field list, the round cards and anything else that asks for the
        /// roster read the same asset the host does.
        ///
        /// <para>Host-skipped for the reason <see cref="ReadTicket"/> skips the pending round: the
        /// host DEALT these seats, so copying a ticket back over them would, on the frame before
        /// the first publish, blank the deal it had just made.</para>
        ///
        /// <para>An EMPTY ticket is ignored rather than applied. A client that reaches the hub
        /// before the host's first publish holds the default, and treating that as "no AI" would
        /// clear a roster the client had legitimately received a moment earlier - the same
        /// not-yet-versus-none distinction the round ticket draws with <c>HasGame</c>.</para>
        /// </summary>
        void ReadRoster()
        {
            if (IsHost) return;

            var roster = ResolveRoster();
            if (!roster.HasSeats) return;
            if (_appliedRoster.Equals(roster)) return;

            _appliedRoster = roster;
            roster.CopyInto(tournamentData.MaelstromAISeats);
        }

        MaelstromRosterTicket _appliedRoster;

        MaelstromRosterTicket ResolveRoster()
        {
            var local = LocalPlayer() as Player;
            if (local != null && local.IsSpawned)
            {
                var r = local.NetMaelstromRoster.Value;
                if (r.HasSeats) return r;
            }

            var nm = NetworkManager.Singleton;
            if (nm != null && nm.SpawnManager != null)
            {
                foreach (var no in nm.SpawnManager.SpawnedObjectsList)
                {
                    if (no == null || !no.TryGetComponent<Player>(out var p) || !p.IsSpawned) continue;
                    var r = p.NetMaelstromRoster.Value;
                    if (r.HasSeats) return r;
                }
            }

            return MaelstromRosterTicket.None;
        }

        MaelstromRoundTicket ResolveTicket()
        {
            if (IsHost) return _authoritative;

            // The local player is the one Player every peer is guaranteed to hold, so it is read
            // first; any other is an equally valid copy, because the host writes them identically.
            var local = LocalPlayer() as Player;
            if (local != null && local.IsSpawned)
            {
                var t = local.NetMaelstromRound.Value;
                if (t.HasGame || t.IsArmed) return t;
            }

            var nm = NetworkManager.Singleton;
            if (nm != null && nm.SpawnManager != null)
            {
                foreach (var no in nm.SpawnManager.SpawnedObjectsList)
                {
                    if (no == null || !no.TryGetComponent<Player>(out var p) || !p.IsSpawned) continue;
                    var t = p.NetMaelstromRound.Value;
                    if (t.HasGame || t.IsArmed) return t;
                }
            }

            return MaelstromRoundTicket.None;
        }

        // ── Roster ───────────────────────────────────────────────────────────────

        int _humansFrame = -1;

        // Cached per frame: the view asks for the tally, the total and the roster separately, and
        // each answer is a sweep of the spawn list. One sweep per frame is plenty for a screen
        // that changes when somebody presses a button.
        void RefreshHumans()
        {
            if (_humansFrame == Time.frameCount) return;
            _humansFrame = Time.frameCount;

            _humans.Clear();
            var nm = NetworkManager.Singleton;
            if (nm == null || nm.SpawnManager == null) return;

            foreach (var no in nm.SpawnManager.SpawnedObjectsList)
            {
                if (no == null || !no.TryGetComponent<Player>(out var p)) continue;
                if (!p.IsSpawned || p.IsInitializedAsAI) continue;
                if (SpectatorSession.IsSpectatorClient(p.OwnerClientId)) continue;
                _humans.Add(p);
            }

            // Stable across frames and across peers: OwnerClientId is the one ordering every
            // machine already agrees on (the same argument PartyRoster makes for party seating).
            _humans.Sort(static (a, b) => a.OwnerClientNetId.CompareTo(b.OwnerClientNetId));
        }

        IPlayer LocalPlayer()
        {
            if (gameData != null && gameData.LocalPlayer != null) return gameData.LocalPlayer;

            var nm = NetworkManager.Singleton;
            var obj = nm != null ? nm.LocalClient?.PlayerObject : null;
            if (obj != null && obj.TryGetComponent<Player>(out var p)) return p;
            return null;
        }

        /// <summary>
        /// Called by the view when the hub screen opens, so a second hub visit re-arms. Without it
        /// the one-shot guards below would hold from the previous round and the countdown would
        /// never start again.
        /// </summary>
        public void ArmForNewHub(GameDataSO data, MaelstromDataSO tournament)
        {
            if (data != null) gameData = data;
            if (tournament != null) tournamentData = tournament;

            _armed = false;
            _started = false;
            _launchHeld = false;
            _firstReadyAt = -1f;
            _authoritative = MaelstromRoundTicket.None;
            Ticket = MaelstromRoundTicket.None;

            if (tournamentData == null)
                CSDebug.LogError("[MaelstromLobby] No MaelstromDataSO - the hub cannot draw or " +
                                 "preview a round.");
        }
    }
}
