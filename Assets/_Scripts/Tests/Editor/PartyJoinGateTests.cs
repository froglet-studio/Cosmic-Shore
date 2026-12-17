#if UNITY_EDITOR
using System;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// B55 (Docs/PartySystem/BUGS.md): a join and this machine's own party session create never run over each other,
    /// and a join counts as landed only for a real client of the session it asked for. The three-PC test of
    /// 2026-12-03 planted every case here: a Rejoin pressed while the boot's create ran, a create that finished after
    /// the join and wrote "host" over it, and a "connected" and "ready" that this machine's own host satisfied.
    /// </summary>
    [TestFixture]
    public class PartyJoinGateTests
    {
        // ── Rule 1: a join begins only when the party layer can begin one ────────────────────────

        [TestCase(PartyState.InParty,      true,  TestName = "CanBeginJoin_FromInParty")]
        [TestCase(PartyState.Inviting,     true,  TestName = "CanBeginJoin_FromInviting_AJoinMadeWhileAnInviteIsOut")]
        [TestCase(PartyState.Reconnecting, true,  TestName = "CanBeginJoin_FromReconnecting")]
        [TestCase(PartyState.HostingParty, true,  TestName = "CanBeginJoin_FromHostingParty_WhenNoCreateIsRunning")]
        [TestCase(PartyState.Disconnected,    false, TestName = "CannotBeginJoin_FromDisconnected")]
        [TestCase(PartyState.InPresenceLobby, false, TestName = "CannotBeginJoin_FromInPresenceLobby")]
        [TestCase(PartyState.JoiningParty,    false, TestName = "CannotBeginJoin_FromJoiningParty")]
        public void CanBeginJoin_ByState(PartyState state, bool expected)
        {
            Assert.AreEqual(expected, PartyJoinGate.CanBeginJoin(state, joinInFlight: false, createInFlight: false));
        }

        [Test]
        public void CannotBeginJoin_WhileOwnSessionIsBeingCreated()
        {
            // The incident: HostingParty with EnsurePartySessionAsync inside its create.
            Assert.IsFalse(PartyJoinGate.CanBeginJoin(PartyState.HostingParty, joinInFlight: false, createInFlight: true));
            // A re-create from a settled state is refused the same way, whatever the state reads.
            foreach (PartyState state in Enum.GetValues(typeof(PartyState)))
                Assert.IsFalse(PartyJoinGate.CanBeginJoin(state, joinInFlight: false, createInFlight: true), state.ToString());
        }

        [Test]
        public void CannotBeginJoin_WhileAnotherJoinIsInFlight()
        {
            foreach (PartyState state in Enum.GetValues(typeof(PartyState)))
                Assert.IsFalse(PartyJoinGate.CanBeginJoin(state, joinInFlight: true, createInFlight: false), state.ToString());
        }

        [Test]
        public void RejoinPressedDuringTheBootCreate_IsRefusedAndMovesNothing()
        {
            // The boot of 2026-12-03, step for step: presence joined, the create took HostingParty and is running.
            var machine = new PartyStateMachine();
            Assert.IsTrue(machine.TryTransition(PartyState.InPresenceLobby));
            Assert.IsTrue(machine.TryTransition(PartyState.HostingParty));
            bool createInFlight = true;

            Assert.IsFalse(PartyJoinGate.CanBeginJoin(machine.CurrentState, joinInFlight: false, createInFlight),
                "Rejoin pressed 0.5 s after the host came up, the create still running");
            Assert.AreEqual(PartyState.HostingParty, machine.CurrentState, "asking moves nothing");

            // The create ends; the same press a moment later goes through.
            createInFlight = false;
            Assert.IsTrue(machine.TryTransition(PartyState.InParty));
            Assert.IsTrue(PartyJoinGate.CanBeginJoin(machine.CurrentState, joinInFlight: false, createInFlight));
            Assert.IsTrue(machine.TryTransition(PartyState.JoiningParty));
        }

        [Test]
        public void JoinAfterOwnCreateFailed_StillGoesThrough()
        {
            // A create that threw leaves HostingParty with nothing running (the boot's manual retry is on screen).
            // Accepting an invite from there worked before B55 only because the refusal was ignored; it is legal now.
            var machine = new PartyStateMachine();
            machine.TryTransition(PartyState.InPresenceLobby);
            machine.TryTransition(PartyState.HostingParty);

            Assert.IsTrue(PartyJoinGate.CanBeginJoin(machine.CurrentState, joinInFlight: false, createInFlight: false));
            Assert.IsTrue(machine.TryTransition(PartyState.JoiningParty));
            Assert.IsTrue(machine.TryTransition(PartyState.InParty));
        }

        [Test]
        public void JoinRefused_CarriesTheStateItWasRefusedFrom()
        {
            var refused = new PartyJoinRefusedException("JoinPartyDirect", PartyState.HostingParty);
            Assert.AreEqual(PartyState.HostingParty, refused.State);
            Assert.IsInstanceOf<InvalidOperationException>(refused);
            StringAssert.Contains("JoinPartyDirect", refused.Message);
        }

        // ── The transition table: the starts that used to carry on past a refusal are listed ─────

        [TestCase(PartyState.Inviting)]
        [TestCase(PartyState.Reconnecting)]
        [TestCase(PartyState.HostingParty)]
        [TestCase(PartyState.InParty)]
        public void StateMachine_JoiningPartyIsLegalFrom(PartyState from)
        {
            Assert.IsTrue(PartyStateMachine.CanTransition(from, PartyState.JoiningParty));
        }

        [TestCase(PartyState.Disconnected)]
        [TestCase(PartyState.InPresenceLobby)]
        [TestCase(PartyState.JoiningParty)]
        public void StateMachine_JoiningPartyIsIllegalFrom(PartyState from)
        {
            Assert.IsFalse(PartyStateMachine.CanTransition(from, PartyState.JoiningParty));
        }

        [Test]
        public void StateMachine_CanTransitionAgreesWithTryTransition()
        {
            foreach (PartyState to in Enum.GetValues(typeof(PartyState)))
            {
                var machine = new PartyStateMachine();
                machine.TryTransition(PartyState.InPresenceLobby);
                bool asked = PartyStateMachine.CanTransition(PartyState.InPresenceLobby, to);
                Assert.AreEqual(asked, machine.TryTransition(to), $"InPresenceLobby -> {to}");
            }
        }

        // ── Rule 2: a create stands down for a join ──────────────────────────────────────────────

        [Test]
        public void CreateMustNotStart_WhileAJoinIsInFlight()
        {
            Assert.IsTrue(PartyJoinGate.CreateMustNotStart(joinInFlight: true));
            Assert.IsFalse(PartyJoinGate.CreateMustNotStart(joinInFlight: false));
        }

        [Test]
        public void CreateMayClaimHost_OnlyWhenNoJoinBeganWhileItRan()
        {
            Assert.IsTrue(PartyJoinGate.CreateMayClaimHost(joinInFlight: false, joinsAtStart: 2, joinsNow: 2),
                "the ordinary create: nobody joined anything");

            // The boot overwrite of 2026-12-03: the join began and landed while the create was inside its request.
            Assert.IsFalse(PartyJoinGate.CreateMayClaimHost(joinInFlight: false, joinsAtStart: 0, joinsNow: 1),
                "a join began and ended during the create: the host flag and the roster are the join's");
            Assert.IsFalse(PartyJoinGate.CreateMayClaimHost(joinInFlight: true, joinsAtStart: 0, joinsNow: 1),
                "a join is still in flight");
            Assert.IsFalse(PartyJoinGate.CreateMayClaimHost(joinInFlight: true, joinsAtStart: 1, joinsNow: 1));
        }

        // ── Rule 3: a join landed only as a real client of the session it asked for ──────────────

        [Test]
        public void JoinedAsClientOf_AHostIsNotAClient()
        {
            // NetworkManager.IsConnectedClient is true for a host. That alone passed the connection wait on 2026-12-03.
            Assert.IsFalse(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: true, "target", "target"));
        }

        [Test]
        public void JoinedAsClientOf_NotConnectedIsNotJoined()
        {
            Assert.IsFalse(PartyJoinGate.JoinedAsClientOf(isConnectedClient: false, isServer: false, "target", "target"));
        }

        [Test]
        public void JoinedAsClientOf_AClientOfTheTargetSession()
        {
            Assert.IsTrue(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: false, "target", "target"));
        }

        [Test]
        public void JoinedAsClientOf_AClientHoldingAnotherSessionIsNotJoined()
        {
            Assert.IsFalse(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: false, "own-solo", "target"));
            Assert.IsFalse(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: false, "Target", "target"),
                "session ids are compared exactly");
        }

        [TestCase(null, "target")]
        [TestCase("", "target")]
        [TestCase("held", null)]
        [TestCase("held", "")]
        [TestCase(null, null)]
        public void JoinedAsClientOf_AnUnknownIdIsNotEvidenceOfAWrongSession(string held, string target)
        {
            Assert.IsTrue(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: false, held, target));
            Assert.IsFalse(PartyJoinGate.JoinedAsClientOf(isConnectedClient: true, isServer: true, held, target),
                "a server is never a joined client, whatever the ids");
        }

        // ── PartyJoinTurns: the same rules, held by the state machine HostConnectionService drives ──

        /// <summary>A machine in the settled InParty state, as after a boot whose create finished.</summary>
        static PartyStateMachine SettledMachine()
        {
            var machine = new PartyStateMachine();
            machine.TryTransition(PartyState.InPresenceLobby);
            machine.TryTransition(PartyState.HostingParty);
            machine.TryTransition(PartyState.InParty);
            return machine;
        }

        [Test]
        public void Turns_JoinDuringTheBootCreate_ThrowsBeforeAnythingMoves()
        {
            var machine = new PartyStateMachine();
            machine.TryTransition(PartyState.InPresenceLobby);
            Assert.IsTrue(machine.Turns.TryBeginCreate("test"), "the boot's create takes its turn");
            machine.TryTransition(PartyState.HostingParty);

            Assert.IsFalse(machine.Turns.CanBeginJoin);
            var refused = Assert.Throws<PartyJoinRefusedException>(() => machine.Turns.BeginJoinOrThrow("JoinPartyDirect"));
            Assert.AreEqual(PartyState.HostingParty, refused.State);
            Assert.AreEqual(PartyState.HostingParty, machine.CurrentState, "a refused join moves nothing");
            Assert.IsFalse(machine.Turns.JoinInFlight);
            Assert.IsTrue(machine.Turns.CreateMayClaimHost(), "the create it would have raced still claims its own session");

            // The create returns; the same press now begins.
            machine.Turns.EndCreate();
            machine.TryTransition(PartyState.InParty);
            using (machine.Turns.BeginJoinOrThrow("JoinPartyDirect"))
            {
                Assert.AreEqual(PartyState.JoiningParty, machine.CurrentState);
                Assert.IsTrue(machine.Turns.JoinInFlight);
            }
            Assert.IsFalse(machine.Turns.JoinInFlight, "disposing the turn ends the join");
        }

        [Test]
        public void Turns_ACreateStandsDownWhileAJoinIsInFlight()
        {
            var machine = SettledMachine();
            var join = machine.Turns.BeginJoinOrThrow("AcceptInvite");

            Assert.IsTrue(machine.Turns.CreateStandsDown("at entry"), "the boot's Relay retry, arriving mid-join");
            Assert.IsFalse(machine.Turns.TryBeginCreate("test"));
            Assert.IsFalse(machine.Turns.CreateInFlight);

            join.Dispose();
            Assert.IsFalse(machine.Turns.CreateStandsDown("at entry"));
            Assert.IsTrue(machine.Turns.TryBeginCreate("test"), "the failed join's own recovery recreates the solo session");
        }

        [Test]
        public void Turns_ASecondJoinIsRefusedWhileOneIsInFlight()
        {
            var machine = SettledMachine();
            using var first = machine.Turns.BeginJoinOrThrow("JoinPartyDirect");

            Assert.Throws<PartyJoinRefusedException>(() => machine.Turns.BeginJoinOrThrow("AcceptInvite"));
            Assert.IsTrue(machine.Turns.JoinInFlight, "the refused second join does not end the first");
        }

        [Test]
        public void Turns_AResetEndsTheJoinInFlight_AndALateDisposeEndsNobodyElse()
        {
            var machine = SettledMachine();
            var hung = machine.Turns.BeginJoinOrThrow("JoinPartyDirect");

            // The join never came back; the party layer is reset (sign-out, ResetPartyLayerAsync).
            machine.TryTransition(PartyState.Disconnected);
            Assert.IsFalse(machine.Turns.JoinInFlight, "nothing stays refused because of a join that never returned");
            Assert.IsFalse(machine.Turns.CreateStandsDown("at entry"));

            // The layer comes back and a new join begins; the old one finally returns and disposes its turn.
            machine.TryTransition(PartyState.InPresenceLobby);
            machine.TryTransition(PartyState.HostingParty);
            machine.TryTransition(PartyState.InParty);
            using var second = machine.Turns.BeginJoinOrThrow("AcceptInvite");
            hung.Dispose();
            Assert.IsTrue(machine.Turns.JoinInFlight, "only the join in flight ends itself");
        }

        [Test]
        public void Turns_AJoinAfterOwnCreateFailed_Begins()
        {
            // The create threw: its finally ended the turn and the machine stays in HostingParty.
            var machine = new PartyStateMachine();
            machine.TryTransition(PartyState.InPresenceLobby);
            machine.Turns.TryBeginCreate("test");
            machine.TryTransition(PartyState.HostingParty);
            machine.Turns.EndCreate();

            Assert.IsTrue(machine.Turns.CanBeginJoin);
            using var join = machine.Turns.BeginJoinOrThrow("AcceptInvite");
            Assert.AreEqual(PartyState.JoiningParty, machine.CurrentState);
        }
    }
}
#endif
