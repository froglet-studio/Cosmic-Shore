#if UNITY_EDITOR
using System.IO;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// B59: at a scene exit the host takes a guest's vessel back before despawning it (B53), and the presses the
    /// guest had already sent arrived at a host that now owned the ship. Netcode's own owner check dropped each one
    /// with an error (<c>Rpc message received from a client without permission</c>, 14 on one host in
    /// <c>yskha+belac+owner+gradi-20261205_194756</c>). These hold the fix: the vessel's owner-only ServerRpcs check
    /// the sender themselves (<see cref="OwnerOnlyRpc"/>), so a late call is dropped without an error and a call
    /// from anyone but the owner still never runs.
    /// </summary>
    [TestFixture]
    public class OwnerOnlyRpcTests
    {
        const ulong Server = 0, Guest = 1, Guest2 = 2;

        [Test]
        public void TheOwnersCall_Runs()
        {
            Assert.IsTrue(OwnerOnlyRpc.SentByOwner(Guest, Guest), "a guest pressing on its own ship");
            Assert.IsTrue(OwnerOnlyRpc.SentByOwner(Server, Server), "the host pressing on its own ship");
        }

        [Test]
        public void ACallAfterTheHostTookTheShipBack_IsDropped()
        {
            Assert.IsFalse(OwnerOnlyRpc.SentByOwner(Guest, Server), "the guest's press in flight at a scene exit");
        }

        [Test]
        public void AnotherPlayersCall_IsDropped()
        {
            Assert.IsFalse(OwnerOnlyRpc.SentByOwner(Guest2, Guest), "a guest pressing on someone else's ship");
            Assert.IsFalse(OwnerOnlyRpc.SentByOwner(Server, Guest), "the host through a guest's owner route");
        }

        const string ActionHandler = "Assets/_Scripts/Controller/Vessel/R_VesselActionHandler.cs";
        const string Vessel = "Assets/_Scripts/Controller/Vessel/VesselController.cs";
        // B59's second half (2026-12-20): the same race on the vessel's other owner-only RPCs. Bug Ledger E-50783a381f
        // (a Serpent, 8 Dec, on a build that had the first half) was NetworkBehaviourId 5 there: NetworkVesselImpactor.
        const string Impactor = "Assets/_Scripts/Controller/ImpactEffects/Impactors/NetworkVesselImpactor.cs";
        const string Rearm = "Assets/_Scripts/Controller/Vessel/VesselRearmOnPrismDestruction.cs";
        const string StoatLatch = "Assets/_Scripts/Controller/Vessel/StoatLatchNetworkRelay.cs";
        const string MantaBomb = "Assets/_Scripts/Controller/Vessel/MantaBombNetworkRelay.cs";
        const string ScarabJuke = "Assets/_Scripts/Controller/Vessel/ScarabJukeController.cs";

        /// <summary>
        /// The defect was <c>[ServerRpc]</c> with Netcode's ownership check on an RPC a guest sends every few frames.
        /// Each owner-only vessel RPC must leave that check off and make <see cref="OwnerOnlyRpc.Accept"/> its first
        /// statement; putting Netcode's check back, or dropping ours, fails here.
        /// </summary>
        [TestCase(ActionHandler, "SendButtonPressed_ServerRpc")]
        [TestCase(ActionHandler, "SendButtonReleased_ServerRpc")]
        [TestCase(ActionHandler, "AutopilotAction_ServerRpc")]
        [TestCase(Vessel, "SetPose_ServerRpc")]
        [TestCase(Impactor, "ExecuteJoust_ServerRpc")]
        [TestCase(Impactor, "ExecuteCrystalImpact_ServerRpc")]
        [TestCase(Impactor, "ExecuteElementalCrystalImpact_ServerRpc")]
        [TestCase(Impactor, "PublishEject_ServerRpc")]
        [TestCase(Impactor, "PetalsTaken_ServerRpc")]
        [TestCase(Rearm, "PublishAmmo_ServerRpc")]
        [TestCase(StoatLatch, "BiteFauna_ServerRpc")]
        [TestCase(StoatLatch, "BiteRival_ServerRpc")]
        [TestCase(MantaBomb, "ReportBloom_ServerRpc")]
        [TestCase(ScarabJuke, "NotifyJukeFired_ServerRpc")]
        public void OwnerOnlyVesselRpc_ChecksTheSenderItself(string path, string method)
        {
            Assert.IsTrue(File.Exists(path), $"{path} moved; update this test.");
            string source = File.ReadAllText(path);

            var declaration = Regex.Match(source,
                @"\[ServerRpc(?<args>\([^\]]*\))?\](?:[ \t]*//[^\r\n]*)?\s*(?:private\s+)?void\s+" + Regex.Escape(method) +
                @"\((?<params>[^)]*)\)\s*\{\s*(?<first>[^\r\n]*)");
            Assert.IsTrue(declaration.Success, $"{method} not found in {path}; update this test.");

            StringAssert.Contains("RequireOwnership = false", declaration.Groups["args"].Value,
                $"{method} uses Netcode's ownership check again: a press that lands after the host took the ship back logs an error on the host (B59).");
            StringAssert.Contains("ServerRpcParams", declaration.Groups["params"].Value,
                $"{method} cannot tell who sent it without ServerRpcParams (B59).");
            StringAssert.StartsWith("if (!OwnerOnlyRpc.Accept(this, rpc", declaration.Groups["first"].Value.Trim(),
                $"{method} must drop a call from anyone but the owner before it does anything (B59).");
        }

        /// <summary>A new ServerRpc on a vessel component with Netcode's ownership check has the same defect.</summary>
        [TestCase(ActionHandler)]
        [TestCase(Vessel)]
        [TestCase(Impactor)]
        [TestCase(Rearm)]
        [TestCase(StoatLatch)]
        [TestCase(MantaBomb)]
        [TestCase(ScarabJuke)]
        public void VesselComponent_HasNoRpcOnNetcodesOwnershipCheck(string path)
        {
            Assert.IsTrue(File.Exists(path), $"{path} moved; update this test.");
            string source = File.ReadAllText(path);
            Assert.IsFalse(Regex.IsMatch(source, @"\[ServerRpc(\(\s*\))?\]|RequireOwnership\s*=\s*true"),
                $"{Path.GetFileName(path)} has a ServerRpc on Netcode's ownership check: use [ServerRpc(RequireOwnership = false)] and OwnerOnlyRpc.Accept (B59).");
        }
    }
}
#endif
