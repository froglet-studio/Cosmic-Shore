using System.Reflection;
using CosmicShore.Gameplay;
using NUnit.Framework;
using Unity.Collections;
using Unity.Netcode;
using Choice = CosmicShore.Gameplay.CellNetworkSync.CellConfigChoice;
using Action = CosmicShore.Gameplay.CellNetworkSync.GuestConfigAction;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The networked lava lamp's config (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S1): the wire struct, the
    /// guest's reconcile rule, and the two authority branches (where a swap goes; whether a boot waits).
    /// Each test plants the defect it is named after: a field missing from the wire or from Equals, a guest
    /// that swaps locally, a solo or offline cell that waits for a host that does not exist.
    /// </summary>
    public class CellConfigReplicationTests
    {
        static Choice Host(short index, ushort epoch = 0, bool clear = false) =>
            new() { Index = index, Epoch = epoch, ClearLooseTrailMass = clear };

        // ── The wire ─────────────────────────────────────────────────────

        [Test]
        public void Choice_RoundTripsThroughTheWire()
        {
            var sent = Host(17, 65535, clear: true);
            using var writer = new FastBufferWriter(64, Allocator.Temp);
            writer.WriteNetworkSerializable(in sent);
            using var reader = new FastBufferReader(writer, Allocator.Temp);
            reader.ReadNetworkSerializable(out Choice received);
            Assert.AreEqual(sent, received, "a CellConfigChoice field is not serialized");
        }

        [Test]
        public void Choice_EveryFieldParticipatesInEquality()
        {
            foreach (var field in typeof(Choice).GetFields(BindingFlags.Public | BindingFlags.Instance))
            {
                object mutated = Host(0);
                if (field.FieldType == typeof(short)) field.SetValue(mutated, (short)7);
                else if (field.FieldType == typeof(ushort)) field.SetValue(mutated, (ushort)7);
                else if (field.FieldType == typeof(bool)) field.SetValue(mutated, true);
                else Assert.Fail($"CellConfigChoice.{field.Name} is a {field.FieldType.Name}; teach this test to mutate it.");
                Assert.IsFalse(Host(0).Equals((Choice)mutated),
                    $"Equals ignores '{field.Name}': a change to it never dirties the NetworkVariable, so no guest sees it.");
            }
        }

        [Test]
        public void Choice_None_IsNotAConfig() => Assert.AreEqual(-1, Choice.None.Index);

        // ── The guest's rule ─────────────────────────────────────────────

        [Test]
        public void Guest_HostNotChosenYet_DoesNothing() =>
            Assert.AreEqual(Action.None, CellNetworkSync.DecideGuestConfigAction(Choice.None, 3, false, false, -1));

        [Test]
        public void Guest_NotBootedYet_PinsTheHostsConfig() =>
            Assert.AreEqual(Action.Pin, CellNetworkSync.DecideGuestConfigAction(Host(4), -1, false, false, -1));

        [Test]
        public void Guest_BootedOnTheHostsPin_AdoptsWithoutATeardown() =>
            Assert.AreEqual(Action.Adopt, CellNetworkSync.DecideGuestConfigAction(Host(4, 2), 4, true, false, -1));

        [Test]
        public void Guest_SameConfigGrownLocallyBeforeTheJoin_TearsDownAndRebuilds() =>
            Assert.AreEqual(Action.Swap, CellNetworkSync.DecideGuestConfigAction(Host(4), 4, false, false, -1));

        [Test]
        public void Guest_DifferentConfig_Swaps() =>
            Assert.AreEqual(Action.Swap, CellNetworkSync.DecideGuestConfigAction(Host(5, 1), 4, true, false, 0));

        [Test]
        public void Guest_HostResetTheSameConfig_Swaps() =>
            Assert.AreEqual(Action.Swap, CellNetworkSync.DecideGuestConfigAction(Host(4, 3), 4, true, false, 2));

        [Test]
        public void Guest_AlreadyTheHostsChoice_DoesNothing() =>
            Assert.AreEqual(Action.None, CellNetworkSync.DecideGuestConfigAction(Host(4, 3), 4, true, false, 3));

        [Test]
        public void Guest_MidSwap_WaitsForTheSwapToEnd() =>
            Assert.AreEqual(Action.Wait, CellNetworkSync.DecideGuestConfigAction(Host(5, 4), 4, true, true, 3));

        // ── Authority: where a swap goes ─────────────────────────────────

        [Test]
        public void Swap_AnAuthoritySwapsLocally()
        {
            // Offline, solo (the solo player hosts its own party) and the party host.
            Assert.AreEqual(Cell.SwapRoute.Local, Cell.ComputeSwapRoute(simAuthority: true, hostDecidesConfig: true, syncSpawned: true));
            Assert.AreEqual(Cell.SwapRoute.Local, Cell.ComputeSwapRoute(true, true, false));
        }

        [Test]
        public void Swap_AGuestAsksTheHost_AndNeverSwapsLocally()
        {
            Assert.AreEqual(Cell.SwapRoute.AskHost, Cell.ComputeSwapRoute(simAuthority: false, hostDecidesConfig: true, syncSpawned: true));
            Assert.AreEqual(Cell.SwapRoute.Refuse, Cell.ComputeSwapRoute(false, true, false));
        }

        [Test]
        public void Swap_ACellTheHostDoesNotDecide_KeepsItsOldLocalBehaviour() =>
            Assert.AreEqual(Cell.SwapRoute.Local, Cell.ComputeSwapRoute(simAuthority: false, hostDecidesConfig: false, syncSpawned: true));

        // ── Authority: whether a boot waits ──────────────────────────────

        [Test]
        public void Boot_AnAuthorityNeverWaits()
        {
            Assert.IsFalse(Cell.ComputeWaitsForHostConfig(simAuthority: true, hostDecidesConfig: true, hasPin: false, waitExpired: false));
            Assert.IsFalse(Cell.ComputeWaitsForHostConfig(true, false, false, false));
        }

        [Test]
        public void Boot_AGuestWaitsOnlyUntilThePinOrTheDeadline()
        {
            Assert.IsTrue(Cell.ComputeWaitsForHostConfig(simAuthority: false, hostDecidesConfig: true, hasPin: false, waitExpired: false));
            Assert.IsFalse(Cell.ComputeWaitsForHostConfig(false, true, hasPin: true, waitExpired: false));
            Assert.IsFalse(Cell.ComputeWaitsForHostConfig(false, true, hasPin: false, waitExpired: true));
        }

        [Test]
        public void Boot_AMinigameCellNeverWaits() =>
            Assert.IsFalse(Cell.ComputeWaitsForHostConfig(simAuthority: false, hostDecidesConfig: false, hasPin: false, waitExpired: false));
    }
}
