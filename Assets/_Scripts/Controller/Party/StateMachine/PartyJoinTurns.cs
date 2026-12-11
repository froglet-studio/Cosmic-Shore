// ─────────────────────────────────────────────────────────────────────────────
// PartyJoinTurns.cs
// Who has the party layer right now: a join (Accept, Join, Spectate, Rejoin), this machine's own party session
// create, or nobody (Docs/PartySystem/BUGS.md B55). The decisions are PartyJoinGate's; this holds the two flags,
// says a refusal once in the log and the session record, and belongs to the PartyStateMachine it reads.
//
// HostConnectionService asks it at four places: the first line of each join (BeginJoinOrThrow), and the entry,
// the turn and the end of EnsurePartySessionAsync (CreateStandsDown, TryBeginCreate, CreateMayClaimHost, EndCreate).
// Main thread only, like the state machine.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The turn-taking between joins and this machine's own party session create (B55): neither starts while the
    /// other runs. Reached through <see cref="PartyStateMachine.Turns"/>.
    /// </summary>
    public sealed class PartyJoinTurns
    {
        private readonly PartyStateMachine _machine;
        private bool _joinInFlight;
        private bool _createInFlight;
        private int  _joinsBegun;          // also the number of the join in flight
        private int  _joinsAtCreateStart;

        public PartyJoinTurns(PartyStateMachine machine)
        {
            _machine = machine;
            // A reset or a sign-out ends any join in flight: nothing may stay refused because of one that never
            // came back. (A create needs no such exit: it holds the session creation mutex until it returns.)
            machine.OnStateChanged += (_, to) => { if (to == PartyState.Disconnected) _joinInFlight = false; };
        }

        /// <summary>A join is between its JoiningParty step and its end.</summary>
        public bool JoinInFlight => _joinInFlight;

        /// <summary>This machine's own party session is being created.</summary>
        public bool CreateInFlight => _createInFlight;

        /// <summary>
        /// Whether a join pressed NOW could begin (<see cref="PartyJoinGate.CanBeginJoin"/>): asked by
        /// <see cref="PartyInviteController"/> before it tears anything down, so a press that lands while this
        /// machine's own party session is still being created costs a toast and nothing else.
        /// </summary>
        public bool CanBeginJoin => PartyJoinGate.CanBeginJoin(_machine.CurrentState, _joinInFlight, _createInFlight);

        /// <summary>
        /// The first step of every join, and a BINDING one. The JoiningParty transition used to be asked and its
        /// refusal ignored: a Rejoin pressed during the boot's session create left our half-made session, joined the
        /// other party and raced the create for the NetworkManager and the party state. A join that cannot begin now
        /// throws <see cref="PartyJoinRefusedException"/> before it touches any session. Dispose the result when the
        /// join ends, landed or not (<c>using var</c>).
        /// </summary>
        public JoinTurn BeginJoinOrThrow(string flow)
        {
            var from = _machine.CurrentState;
            if (!CanBeginJoin || !_machine.TryTransition(PartyState.JoiningParty))
            {
                string why = _createInFlight ? ", own session still being created"
                           : _joinInFlight   ? ", another join in flight"
                           : "";
                CSDebug.LogWarning($"[PartyJoinTurns] {flow} refused: the party layer cannot begin a join from {from}{why}.");
                NetSessionRecorder.Mark("refused", $"{flow}: party layer {from}{why}");
                throw new PartyJoinRefusedException(flow, from);
            }
            _joinInFlight = true;
            return new JoinTurn(this, ++_joinsBegun);
        }

        /// <summary>
        /// True when a join is in flight, so a party session create must not start
        /// (<see cref="PartyJoinGate.CreateMustNotStart"/>): its shutdown would stop the joining client and its host
        /// would replace the party the player asked for. The join's own failure path recreates the solo session
        /// after it has ended.
        /// </summary>
        public bool CreateStandsDown(string when)
        {
            if (!PartyJoinGate.CreateMustNotStart(_joinInFlight)) return false;
            CSDebug.LogWarning($"[PartyJoinTurns] A join is in flight {when} - standing party session creation down.");
            NetSessionRecorder.Mark("createStoodDown", when);
            return true;
        }

        /// <summary>
        /// A create takes its turn: false (and said once) when a join is in flight, otherwise no join may begin
        /// until <see cref="EndCreate"/>. Called with the session creation mutex held, so one create at a time.
        /// </summary>
        public bool TryBeginCreate(string when)
        {
            if (CreateStandsDown(when)) return false;
            _createInFlight     = true;
            _joinsAtCreateStart = _joinsBegun;
            return true;
        }

        /// <summary>
        /// After its create returned: whether the create may write the host flag, the roster and InParty
        /// (<see cref="PartyJoinGate.CreateMayClaimHost"/>). On 2026-12-03 a create that finished after a join wrote
        /// "host" and a roster of one over the join's, and the player ended as a host listed in another player's
        /// session. <see cref="BeginJoinOrThrow"/> already refuses a join during a create; this is the second lock.
        /// </summary>
        public bool CreateMayClaimHost()
        {
            if (PartyJoinGate.CreateMayClaimHost(_joinInFlight, _joinsAtCreateStart, _joinsBegun)) return true;
            CSDebug.LogWarning(
                $"[PartyJoinTurns] Party session create finished in {_machine.CurrentState} after a join began - " +
                "not claiming the host flag, the roster or InParty.");
            NetSessionRecorder.Mark("createStoodDown", $"after create, {_machine.CurrentState}");
            return false;
        }

        /// <summary>The create that took its turn has returned, made a session or not.</summary>
        public void EndCreate() => _createInFlight = false;

        // Only the join in flight ends itself: a turn disposed late (after a reset, or after a newer join began)
        // must not end somebody else's.
        private void EndJoin(int number)
        {
            if (number == _joinsBegun) _joinInFlight = false;
        }

        /// <summary>One join's hold on the party layer; disposing it ends the join.</summary>
        public readonly struct JoinTurn : IDisposable
        {
            private readonly PartyJoinTurns _turns;
            private readonly int _number;

            internal JoinTurn(PartyJoinTurns turns, int number)
            {
                _turns  = turns;
                _number = number;
            }

            public void Dispose() => _turns?.EndJoin(_number);
        }
    }
}
