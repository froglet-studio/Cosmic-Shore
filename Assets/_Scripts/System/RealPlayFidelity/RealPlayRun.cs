#if UNITY_EDITOR || DEVELOPMENT_BUILD
// Editor and development builds only: this is a test harness (it hands the pilot's hull to the AI through
// PilotControl, which is compiled out of release builds for fair play). Docs/CONDITIONAL_COMPILATION.md Pattern 2.
using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.RealPlay
{
    /// <summary>How one setup is played. The Unity smoke test fills it from <c>ModeSmokeConfigSO</c>.</summary>
    [Serializable]
    public class RealPlayOptions
    {
        /// <summary>"default": open the card, touch nothing, press Start. "random": <see cref="steps"/> seeded presses first.</summary>
        public string setup = "default";
        public int seed;
        public int steps = 6;
        /// <summary>After the end screen, press Play Again and read the seats once more.</summary>
        public bool rematch;
        public float timeScale = 4f;
        public float bootTimeoutSeconds = 180f;
        public float sceneTimeoutSeconds = 180f;
        public float startTimeoutSeconds = 120f;
        /// <summary>Game seconds the match may take to end by itself.</summary>
        public float matchBudgetSeconds = 600f;
        /// <summary>
        /// When the match has not ended by itself within <see cref="matchBudgetSeconds"/>, raise the game's own turn-end
        /// event (the one a turn monitor raises when its end condition is met) so the end screen is still read. Off: the
        /// run stops there, with no end screen. The result counts the raises (<see cref="RealPlayResult.turnEndsRaised"/>).
        /// Never done in a race (<see cref="RealPlayRun.EndsOnlyOnItsObjective"/>): there a turn end restarts the race.
        /// </summary>
        public bool endMatchAtBudget = true;
        /// <summary>
        /// Game seconds a race gets (<see cref="RealPlayRun.EndsOnlyOnItsObjective"/>: the run cannot end it): the
        /// longer of this and <see cref="matchBudgetSeconds"/>, so a short budget for a fast sweep does not cut a race
        /// off before a racer finishes. 0: the match budget.
        /// </summary>
        public float raceBudgetSeconds;
        public float endScreenTimeoutSeconds = 60f;
        public float movingDistance = 10f;
    }

    /// <summary>
    /// Plays ONE setup of ONE card from the menu's real launch panel to the end screen, and records the four stages
    /// (<see cref="RealPlayProbe"/>): open the card through its own click handler, press the panel's buttons
    /// (<see cref="RealPlayPanelDriver"/>), read what the panel shows, press Start, read the launch data at the
    /// panel's launch sync, wait for the game scene and read the seats, press Ready, hand the pilot's hull to the AI
    /// (the Third Eye's AI-flies switch) and run the clock fast, then read the scoreboard at the end.
    /// <para>Ticked from outside (the Unity editor's smoke driver, or <see cref="RealPlayHost"/> in a running game), so
    /// it has no Unity editor dependency. It never writes a vessel, a score, an end condition, the panel's config or
    /// the launch data. A match that has not ended by itself within its budget is ended through the game's own
    /// turn-end event (<see cref="RealPlayOptions.endMatchAtBudget"/>), and the result says so; a race is never ended
    /// that way (<see cref="EndsOnlyOnItsObjective"/>).</para>
    /// </summary>
    public sealed class RealPlayRun
    {
        public enum Phase { Boot, Settle, OpenCard, Drive, PreStart, Launching, SceneWait, StartTurn, Match, EndScreen, Rematch, Done }

        const double PressEverySeconds = 0.25;
        const double RetryReadySeconds = 15.0;
        const double SampleSeconds = 0.5;
        // A match the run has to end (RealPlayOptions.endMatchAtBudget). Every card today is one round of one turn,
        // so one raise ends it; a card with several turns gets a short turn each, up to this many.
        const int MaxTurnEndsRaised = 4;
        const float RaisedTurnGameSeconds = 2f;
        const double RaisedEndRealSeconds = 90.0;

        readonly GameModes _mode;
        readonly RealPlayOptions _options;
        readonly RealPlayResult _result;

        Phase _phase = Phase.Boot;
        double _phaseStarted, _startedAt, _lastPress, _lastReady = double.NegativeInfinity, _lastSample, _matchRealStart;
        float _matchGameStart, _turnGameStart;
        double _overBudgetSince = -1.0;
        ArcadeGameConfigureModal _modal;
        SO_ArcadeGame _card;
        GameDataSO _gameData;
        RealPlayPanelDriver _driver;
        bool _subscribed, _launchSeen, _openRequested, _wasTurnRunning, _sampled, _skippedName, _startPressed, _rematchPressed;
        int _unblockTries, _maxHumanSeats, _stableSeatTicks;
        readonly Dictionary<IPlayer, Vector3> _lastPos = new();
        readonly Dictionary<IPlayer, float> _path = new();
        readonly HashSet<IPlayer> _flownByAI = new();

        public RealPlayResult Result => _result;
        public Phase Current => _phase;
        public bool IsMatchPhase => _phase is Phase.StartTurn or Phase.Match;

        /// <summary>
        /// True for a mode whose turn end ends the match only once its own objective is reached: the races
        /// (<see cref="GateRaceController"/> and <see cref="SkimRaceController"/>, whose OnTurnEndedCustom returns
        /// unless the scoring rule's IsObjectiveReached says a racer finished). A turn that ends there with nobody
        /// finished sets up a new round (MiniGameControllerBase.EndRound), so raising the turn-end event does not end
        /// a race, it restarts it. Such a match is left to end by itself.
        /// <para>A new controller that gates its end the same way is named here; check_arcade_contract.py fails a
        /// card whose controller does and is not.</para>
        /// </summary>
        public static bool EndsOnlyOnItsObjective(MiniGameControllerBase controller) =>
            controller is GateRaceController or SkimRaceController;

        public RealPlayRun(GameModes mode, RealPlayOptions options, double now)
        {
            _mode = mode;
            _options = options ?? new RealPlayOptions();
            _result = new RealPlayResult
            {
                ran = true, card = mode.ToString(), modeId = (int)mode, setup = _options.setup, seed = _options.seed,
                rematchAsked = _options.rematch, phaseReached = Phase.Boot.ToString(),
            };
            _startedAt = _phaseStarted = now;
        }

        /// <summary>Advances the run. Returns true once it is finished (to the end screen or not).</summary>
        public bool Tick(double now)
        {
            switch (_phase)
            {
                case Phase.Boot: TickBoot(now); break;
                case Phase.Settle: if (now - _phaseStarted > 1.5) Enter(Phase.OpenCard, now); break;
                case Phase.OpenCard: TickOpenCard(now); break;
                case Phase.Drive: TickDrive(now); break;
                case Phase.PreStart: TickPreStart(now); break;
                case Phase.Launching: TickLaunching(now); break;
                case Phase.SceneWait: TickSceneWait(now); break;
                case Phase.StartTurn: TickStartTurn(now); break;
                case Phase.Match: TickMatch(now); break;
                case Phase.EndScreen: TickEndScreen(now); break;
                case Phase.Rematch: TickRematch(now); break;
            }
            return _phase == Phase.Done;
        }

        /// <summary>Stops the run where it is (a watchdog, or Play ended under it).</summary>
        public void Abort(double now, string why)
        {
            if (_phase != Phase.Done) Finish(now, why);
        }

        void Enter(Phase phase, double now)
        {
            _phase = phase;
            _phaseStarted = now;
            _result.phaseReached = phase.ToString();
        }

        // ── Boot ─────────────────────────────────────────────
        void TickBoot(double now)
        {
            if (IsMenu() && FindModal() && _modal.LaunchGameData && _modal.LaunchGameData.LocalPlayer?.Vessel != null)
            {
                _gameData = _modal.LaunchGameData;
                _result.reachedMenu = true;
                Enter(Phase.Settle, now);
                return;
            }
            if (now - _lastPress >= PressEverySeconds)
            {
                _lastPress = now;
                // Nobody is here to answer the first-run prompts: close the privacy overlay unanswered (nothing is
                // granted, analytics stays off) and leave the username step without claiming a name.
                var privacy = PrivacyConsentOverlay.Current;
                if (privacy) { Note("closed the unanswered privacy overlay"); privacy.CloseUnanswered(); }
                if (!_skippedName)
                {
                    var auth = UnityEngine.Object.FindAnyObjectByType<AuthenticationSceneController>();
                    if (auth && auth.SkipUsernameStepUnattended()) { _skippedName = true; Note("skipped the username step"); }
                }
            }
            if (now - _phaseStarted > _options.bootTimeoutSeconds)
                Finish(now, $"the menu never gave a local pilot and a launch panel within {_options.bootTimeoutSeconds:0} s");
        }

        bool FindModal()
        {
            if (_modal) return true;
            foreach (var modal in UnityEngine.Object.FindObjectsByType<ArcadeGameConfigureModal>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                var card = FindCard(modal);
                if (!card || !modal.CanOpen(card)) continue;
                _modal = modal;
                _card = card;
                return true;
            }
            return false;
        }

        SO_ArcadeGame FindCard(ArcadeGameConfigureModal modal)
        {
            foreach (var view in UnityEngine.Object.FindObjectsByType<ArcadeExploreView>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                var game = view.FindGameByMode(_mode);
                if (game) return game;
            }
            foreach (var game in Resources.FindObjectsOfTypeAll<SO_ArcadeGame>())
                if (game && game.Mode == _mode && modal.CanOpen(game)) return game;
            return null;
        }

        // ── The panel ────────────────────────────────────────
        void TickOpenCard(double now)
        {
            if (_modal.OpenCard == _card && _modal.ActiveLaunchPanel)
            {
                if (now - _phaseStarted < 1.5) return;   // the panel's first redraws (the roster, the remembered setup)
                if (!_subscribed) { ArcadeGameConfigureModal.LaunchDataSynced += OnLaunchDataSynced; _subscribed = true; }
                int steps = _options.setup == "default" ? 0 : Mathf.Max(1, _options.steps);
                _driver = new RealPlayPanelDriver(_modal, _options.seed, steps, _result.actions);
                Enter(Phase.Drive, now);
                return;
            }
            if (!_openRequested)
            {
                _openRequested = true;
                bool opened = false;
                foreach (var view in UnityEngine.Object.FindObjectsByType<ArcadeExploreView>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                {
                    if (view.FindGameByMode(_mode) != _card) continue;
                    view.SelectGame(_card);   // the card's own click handler
                    opened = true;
                    break;
                }
                if (!opened)
                {
                    Note("no arcade grid lists this card: opened through ArcadeGameConfigureModal.OpenFor, the call the card's click makes");
                    _modal.OpenFor(_card);
                }
            }
            if (now - _phaseStarted > 30.0) Finish(now, "the launch panel did not open for this card within 30 s");
        }

        void TickDrive(double now)
        {
            if (now - _lastPress < PressEverySeconds) return;
            _lastPress = now;
            if (!_modal.ActiveLaunchPanel) { Finish(now, "the launch panel closed while it was being set up"); return; }
            if (_driver.Step()) return;
            Enter(Phase.PreStart, now);
        }

        void TickPreStart(double now)
        {
            if (now - _lastPress < PressEverySeconds * 2) return;
            _lastPress = now;
            var panel = _modal.ActiveLaunchPanel;
            if (!panel) { Finish(now, "the launch panel closed before Start"); return; }

            if (_modal.NeedsVesselConfirmation)
            {
                if (_driver.ConfirmVessel()) return;
                if (now - _phaseStarted > 30.0) Finish(now, "the arena's hull could not be confirmed within 30 s (the picker's Select is not pressable)");
                return;
            }
            if (!RealPlayPanelDriver.Pressable(panel.StartButton))
            {
                string refusal = panel.ShownStartRefusal;
                if (_unblockTries < 3 && _driver.TryUnblockStart())
                {
                    _unblockTries++;
                    Note($"Start was held ('{refusal}'): added an AI");
                    return;
                }
                if (now - _phaseStarted > 20.0) Finish(now, $"Start is not pressable ('{refusal}')");
                return;
            }

            // What the panel shows, at the moment Start is pressed.
            _result.shown = RealPlayProbe.ReadShown(_modal, _gameData);
            _result.actions.Add("Start (the panel's Start button)");
            panel.StartButton.onClick.Invoke();
            _startPressed = true;
            Enter(Phase.Launching, now);
        }

        void OnLaunchDataSynced(ArcadeGameConfigureModal modal)
        {
            if (modal != _modal || _launchSeen) return;
            _launchSeen = true;
            _result.launched = RealPlayProbe.ReadLaunched(modal.LaunchGameData);
        }

        void TickLaunching(double now)
        {
            if (_launchSeen)
            {
                SubscribeGameEvents();
                Enter(Phase.SceneWait, now);
                return;
            }
            if (now - _phaseStarted > 30.0)
                Finish(now, _modal && _modal.LocalPilotReady
                    ? "Start latched but the launch never came (the ready-up did not complete within 30 s)"
                    : "Start was pressed and refused");
        }

        // ── The game scene ───────────────────────────────────
        void TickSceneWait(double now)
        {
            if (SceneManager.GetActiveScene().name == _gameData.SceneName)
            {
                _result.sceneLoaded = true;
                var controller = UnityEngine.Object.FindAnyObjectByType<MiniGameControllerBase>();
                int seats = CountSeats();
                _result.seats = Mathf.Max(_result.seats, seats);
                int wanted = Mathf.Max(1, _result.shown.seatCount);
                _stableSeatTicks = controller != null && seats >= wanted ? _stableSeatTicks + 1 : 0;
                // Every seat the panel showed has a vessel, and it stayed so for a moment (a late seat would join now).
                if (_stableSeatTicks > 30 && now - _phaseStarted > 2.0)
                {
                    _result.seated = RealPlayProbe.ReadSeated(_gameData);
                    Enter(Phase.StartTurn, now);
                    return;
                }
            }
            if (now - _phaseStarted <= _options.sceneTimeoutSeconds) return;
            if (_result.sceneLoaded && CountSeats() > 0)
            {
                // Fewer seats than shown is itself the finding: record what is there and say so.
                _result.seated = RealPlayProbe.ReadSeated(_gameData);
                Note($"only {CountSeats()} of the {_result.shown.seatCount} shown seats had a vessel after {_options.sceneTimeoutSeconds:0} s");
                Enter(Phase.StartTurn, now);
                return;
            }
            Finish(now, _result.sceneLoaded
                ? $"the scene loaded but no seat had a vessel within {_options.sceneTimeoutSeconds:0} s"
                : $"the scene '{_gameData.SceneName}' did not load within {_options.sceneTimeoutSeconds:0} s");
        }

        void TickStartTurn(double now)
        {
            if (_gameData.IsTurnRunning)
            {
                _result.turnStarted = true;
                _result.endsOnItsObjective = EndsOnlyOnItsObjective(UnityEngine.Object.FindAnyObjectByType<MiniGameControllerBase>());
                OnTurnBegan();
                _matchRealStart = now;
                _matchGameStart = Time.time;
                _lastSample = now;
                Enter(Phase.Match, now);
                return;
            }
            PressReadyIfDue(now);
            if (now - _phaseStarted > _options.startTimeoutSeconds)
                Finish(now, $"no turn started within {_options.startTimeoutSeconds:0} s of pressing Ready");
        }

        void PressReadyIfDue(double now)
        {
            if (now - _lastReady < RetryReadySeconds) return;
            _lastReady = now;
            var controller = UnityEngine.Object.FindAnyObjectByType<MiniGameControllerBase>();
            if (controller != null) controller.OnReadyClicked();
        }

        void OnTurnBegan()
        {
            _wasTurnRunning = true;
            foreach (var p in _gameData.Players)
            {
                if (p == null || !Alive(p.Vessel) || p.IsInitializedAsAI) continue;
                if (p is not Player human || !human) continue;
                if (!PilotControl.TrySetAIFlies(human, true, _gameData, out string refusal))
                    Note($"the pilot's seat was not handed to the AI: {refusal}");
            }
            Time.timeScale = _options.timeScale;
            _turnGameStart = Time.time;
            _lastPos.Clear();
            // Where each seat starts: with the sample taken when the match ends, a match shorter than a sampling
            // interval (Grizzly Charge with six seats ends within a real second) still shows who moved.
            SampleOrNote();
        }

        void TickMatch(double now)
        {
            bool running = _gameData.IsTurnRunning;
            if (running && !_wasTurnRunning) OnTurnBegan();
            if (!running && _wasTurnRunning) _wasTurnRunning = false;
            if (running && Mathf.Approximately(Time.timeScale, 1f) && _options.timeScale > 1f)
                Time.timeScale = _options.timeScale;

            if (now - _lastSample >= SampleSeconds)
            {
                _lastSample = now;
                if (running) Sample();
            }

            if (_result.gameEnded)
            {
                SampleOrNote();   // the stretch since the last sample: a match can end between two of them
                _result.gameSeconds = Time.time - _matchGameStart;
                Time.timeScale = 1f;
                Enter(Phase.EndScreen, now);
                return;
            }
            if (!running) PressReadyIfDue(now);

            float gameSeconds = Time.time - _matchGameStart;
            float budget = _result.endsOnItsObjective
                ? Mathf.Max(_options.matchBudgetSeconds, _options.raceBudgetSeconds)
                : _options.matchBudgetSeconds;
            float realCap = budget / Mathf.Max(1f, _options.timeScale) * 1.5f + 60f;
            bool overGame = gameSeconds > budget;
            if (!overGame && now - _matchRealStart <= realCap) return;
            string ran = overGame ? $"{gameSeconds:0} game seconds" : $"{now - _matchRealStart:0} real seconds";
            if (_result.endsOnItsObjective)
                Finish(now, $"the race ran {ran} and no racer finished it (a race ends only when a racer reaches its " +
                            "objective: a turn end would restart it, so the run does not raise one)");
            else if (_options.endMatchAtBudget) EndMatchAtBudget(now, running, ran);
            else Finish(now, $"the match ran {ran} without the game-over event");
        }

        // ── A match that does not end by itself ──────────────
        // Some matches cannot end with the generic AI in the pilot's seat (a score race whose scoring pilot is armed
        // only on seats created as AI), and what the end screen reports does not depend on how the match ended. So at
        // the budget the run raises the game's own turn-end event - what TurnMonitorController raises when a monitor's
        // end condition is met - and the game's own chain (turn, round, winner, scoreboard) runs from there. Nothing
        // else of the match is written, and the result counts the raises. Not for a race (EndsOnlyOnItsObjective):
        // its controller answers a turn end nobody finished with a new round.
        void EndMatchAtBudget(double now, bool running, string ran)
        {
            if (_overBudgetSince < 0.0) _overBudgetSince = now;
            if (now - _overBudgetSince > RaisedEndRealSeconds)
            {
                Finish(now, $"the match ran {ran} without the game-over event, and raising its turn-end event " +
                            $"{_result.turnEndsRaised} time(s) did not bring it (a mode that ends only on its own " +
                            "objective is named in RealPlayRun.EndsOnlyOnItsObjective)");
                return;
            }
            // Between turns Ready is pressed above; a turn that has just begun gets a moment before it is ended too.
            // After the last allowed raise the run only waits (the end chain may take a moment) until the limit above.
            if (!running || Time.time - _turnGameStart < RaisedTurnGameSeconds) return;
            if (_result.turnEndsRaised >= MaxTurnEndsRaised) return;
            _result.turnEndsRaised++;
            if (_result.turnEndsRaised == 1)
                Note($"the match had not ended by itself after {ran}: the run raised the game's turn-end event to reach the end screen");
            try { _gameData.InvokeGameTurnConditionsMet(); }
            catch (Exception e)
            {
                // The same report TurnMonitorController makes: the chain was cut short at the subscriber that threw.
                Debug.LogException(e);
                Note($"a turn-end subscriber threw when the run raised the turn-end event: {e.GetType().Name}");
            }
        }

        // A sample outside the regular ones (a turn's first moment, the moment the match ended or the run stopped):
        // a seat may be half made or half gone there, and that must not end the run.
        void SampleOrNote()
        {
            try { Sample(); }
            catch (Exception e) { Note($"a sample of the seats was skipped: {e.GetType().Name}"); }
        }

        void Sample()
        {
            int seats = 0, human = 0;
            foreach (var p in _gameData.Players)
            {
                if (p == null || !Alive(p.Vessel)) continue;
                var hull = p.Vessel.Transform;
                if (hull == null) continue;
                seats++;
                if (p.IsInitializedAsAI || (p is Player pilot && PilotControl.IsHeldByAI(pilot))) _flownByAI.Add(p);
                else human++;
                Vector3 pos = hull.position;
                if (_lastPos.TryGetValue(p, out var last))
                    _path[p] = (_path.TryGetValue(p, out var d) ? d : 0f) + Vector3.Distance(last, pos);
                _lastPos[p] = pos;
            }
            if (seats == 0) return;
            _sampled = true;
            _result.seats = Mathf.Max(_result.seats, seats);
            _maxHumanSeats = Mathf.Max(_maxHumanSeats, human);
        }

        // ── The end screen ───────────────────────────────────
        void TickEndScreen(double now)
        {
            var reported = RealPlayProbe.ReadReported(_gameData, _result.seated);
            // Rows are spawned over a frame or two: read once the board holds a row for every seat, or at the timeout.
            bool complete = reported.read && reported.seatCount >= Mathf.Max(1, _result.seated.seatCount);
            bool late = now - _phaseStarted > _options.endScreenTimeoutSeconds;
            if (!complete && !late) return;
            _result.reported = reported;
            if (!reported.read) Note($"no scoreboard drew a pilot row within {_options.endScreenTimeoutSeconds:0} s of the game-over event");
            if (_options.rematch && reported.read) Enter(Phase.Rematch, now);
            else Finish(now, null);
        }

        void TickRematch(double now)
        {
            if (!_rematchPressed)
            {
                if (now - _phaseStarted < 2.0) return;
                _rematchPressed = true;
                foreach (var board in UnityEngine.Object.FindObjectsByType<Scoreboard>(FindObjectsSortMode.None))
                {
                    if (!board || !board.isActiveAndEnabled) continue;
                    _result.actions.Add("Play Again (Scoreboard.OnPlayAgainButtonPressed, the button's handler)");
                    board.OnPlayAgainButtonPressed();
                    break;
                }
                _stableSeatTicks = 0;
                return;
            }
            // The rematch is seated once every seat has a vessel again and the end screen is gone.
            bool boardGone = !RealPlayProbe.ReadReported(_gameData, _result.seated).read;
            _stableSeatTicks = boardGone && CountSeats() >= Mathf.Max(1, _result.seated.seatCount) ? _stableSeatTicks + 1 : 0;
            if (_stableSeatTicks > 60 && now - _phaseStarted > 5.0)
            {
                _result.rematch = RealPlayProbe.ReadSeated(_gameData);
                Finish(now, null);
                return;
            }
            if (now - _phaseStarted > 90.0)
            {
                Note("the rematch was not seated within 90 s of Play Again (not read)");
                Finish(now, null);
            }
        }

        // ── Events ───────────────────────────────────────────
        bool _gameEventsOn;

        void SubscribeGameEvents()
        {
            if (_gameEventsOn || _gameData == null) return;
            if (_gameData.OnMiniGameEnd != null) _gameData.OnMiniGameEnd.OnRaised += OnGameEnd;
            else Note("GameDataSO.OnMiniGameEnd is not wired");
            _gameEventsOn = true;
        }

        void OnGameEnd() => _result.gameEnded = true;

        public void Unsubscribe()
        {
            if (_subscribed) ArcadeGameConfigureModal.LaunchDataSynced -= OnLaunchDataSynced;
            _subscribed = false;
            if (_gameEventsOn && _gameData != null && _gameData.OnMiniGameEnd != null) _gameData.OnMiniGameEnd.OnRaised -= OnGameEnd;
            _gameEventsOn = false;
        }

        // ── Finish ───────────────────────────────────────────
        void Finish(double now, string fault)
        {
            if (!string.IsNullOrEmpty(fault)) _result.fault = fault;
            if (_phase == Phase.Match && _gameData != null)
            {
                SampleOrNote();
                _result.gameSeconds = Time.time - _matchGameStart;
            }
            int moving = 0;
            foreach (var kv in _path)
                if (kv.Value >= _options.movingDistance && _flownByAI.Contains(kv.Key)) moving++;
            _result.movingSeats = moving;
            _result.aiSeats = _sampled ? Mathf.Max(0, _result.seats - _maxHumanSeats) : 0;
            _result.wallSeconds = (float)(now - _startedAt);
            if (_startPressed && !_launchSeen && string.IsNullOrEmpty(_result.fault)) _result.fault = "Start was pressed but the launch data was never synced";
            RealPlayCompare.Judge(_result);
            foreach (string line in _result.dealtAgain)
                Note($"Play Again dealt an AI nobody picked a hull for another hull (not a mismatch): {line}");
            Time.timeScale = 1f;
            Unsubscribe();
            _phase = Phase.Done;
        }

        void Note(string line)
        {
            if (!_result.notes.Contains(line)) _result.notes.Add(line);
        }

        int CountSeats()
        {
            int n = 0;
            if (_gameData == null) return 0;
            foreach (var p in _gameData.Players) if (p != null && Alive(p.Vessel)) n++;
            return n;
        }

        static bool Alive(IVessel vessel) => vessel is UnityEngine.Object o ? o : vessel != null;

        static bool IsMenu() =>
            SceneManager.GetActiveScene().name.IndexOf("Menu", StringComparison.OrdinalIgnoreCase) >= 0;
    }
}
#endif
