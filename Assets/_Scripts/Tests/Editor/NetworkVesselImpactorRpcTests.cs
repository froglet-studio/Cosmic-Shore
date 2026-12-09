#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A client still loading a scene can hold a vessel before its pilot is paired there, and an RPC
    /// sent to every peer then reads no pilot: "No Player found to get domain!" (Bug Ledger
    /// E-6e925c3b8b) and a NullReferenceException in IVesselStatus.IsLocalUser. It was fixed one RPC at
    /// a time (the crystal pickups, then the joust, then the silence publish). This holds the rule for
    /// the next one: every broadcast ClientRpc on NetworkVesselImpactor checks PilotPairedHere, or is
    /// listed below with the reason it does not.
    /// </summary>
    [TestFixture]
    public class NetworkVesselImpactorRpcTests
    {
        const string Folder = "Assets/_Scripts/Controller/ImpactEffects/Impactors/";
        const string Guard = "PilotPairedHere";

        /// <summary>Broadcast ClientRpcs that may run with no pilot paired here, and why.</summary>
        static readonly Dictionary<string, string> Allowed = new()
        {
            // Skipping it would leave this peer without the crystals every other peer mints. It reads only
            // the victim's name, which falls back with a warning.
            ["PublishEject_ClientRpc"] = "the peer would lose crystals",
            // A strike starts a chain that the later burn messages refer to, so skipping it drops the burns.
            // The igniter's domain rides in the message, and ApplyStrike reads the name only from a paired pilot.
            ["FulmenStrike_ClientRpc"] = "the chain's later burns refer to it",
            ["FulmenChild_ClientRpc"] = "reads no pilot",
            ["FulmenBurns_ClientRpc"] = "reads no pilot",
        };

        static string Source() =>
            string.Join("\n", Directory.GetFiles(Folder, "NetworkVesselImpactor*.cs").Select(File.ReadAllText));

        /// <summary>Each [ClientRpc] sent to every peer (no ClientRpcParams) and its body.</summary>
        internal static Dictionary<string, string> BroadcastRpcs(string source)
        {
            var found = new Dictionary<string, string>();
            var head = new Regex(@"\[ClientRpc[^\]]*\]\s*(?:\w+\s+)*void\s+(\w+)\s*\(([^)]*)\)\s*\{");
            foreach (Match m in head.Matches(source))
            {
                if (m.Groups[2].Value.Contains("ClientRpcParams")) continue;   // sent to one machine
                int depth = 1, i = m.Index + m.Length;
                while (i < source.Length && depth > 0)
                {
                    if (source[i] == '{') depth++;
                    else if (source[i] == '}') depth--;
                    i++;
                }
                found[m.Groups[1].Value] = source.Substring(m.Index + m.Length, i - m.Index - m.Length);
            }
            return found;
        }

        internal static string[] Unguarded(string source) =>
            BroadcastRpcs(source).Where(r => !r.Value.Contains(Guard) && !Allowed.ContainsKey(r.Key))
                                 .Select(r => r.Key).OrderBy(n => n).ToArray();

        [Test]
        public void EveryBroadcastRpc_ChecksThePilotIsPaired_OrSaysWhyNot()
        {
            CollectionAssert.IsEmpty(Unguarded(Source()),
                "a ClientRpc sent to every peer reads a vessel whose pilot may not be paired here yet: " +
                "return early on PilotPairedHere, or add it to Allowed with the reason");
        }

        [Test]
        public void TheFourGuardedRpcs_AreFound()
        {
            var rpcs = BroadcastRpcs(Source());
            foreach (var name in new[] { "ExecuteJoust_ClientRpc", "ExecuteCrystalImpact_ClientRpc",
                                         "ExecuteElementalCrystalImpact_ClientRpc", "PublishSilence_ClientRpc" })
            {
                Assert.IsTrue(rpcs.ContainsKey(name), name + " is not read as a broadcast ClientRpc");
                StringAssert.Contains(Guard, rpcs[name], name);
            }
        }

        [Test]
        public void EveryAllowedRpc_StillExists()
        {
            var rpcs = BroadcastRpcs(Source());
            foreach (var name in Allowed.Keys)
                Assert.IsTrue(rpcs.ContainsKey(name), name + " is gone: take it off the list");
        }

        [Test]
        public void AnUnguardedBroadcast_IsCaught_AndATargetedOneIsNot()
        {
            const string sample = @"
        [ClientRpc]
        void Plain_ClientRpc(float x)
        {
            if (x > 0) { Use(); }
            Use();
        }

        [ClientRpc]
        void Owner_ClientRpc(uint p, ClientRpcParams rpcParams = default)
        {
            Use();
        }";
            CollectionAssert.AreEqual(new[] { "Plain_ClientRpc" }, Unguarded(sample), "a nested block is read to its end");
        }
    }
}
#endif
