#if UNITY_EDITOR
using System.IO;
using CosmicShore.Data;
using CosmicShore.Utility;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The domain a pilot pressed Start on is the domain they fly (<see cref="LaunchDomainLock"/>).
    ///
    /// <para>Yash, 2026-12-13, Slingshot: "I choose Jade Ruby Gold, but it showing 2 Gold". The panel showed the pilot on
    /// Ruby and the bots on Jade and Gold; the bots launched as shown and the pilot reached the race on Gold
    /// (flight_Slingshot_Stoat_20261213_014109: domain Gold at the start). The match now seats every human where the
    /// launch held them, and the write that moved them is reported with its caller.</para>
    /// </summary>
    public class LaunchDomainLockTests
    {
        const ulong Host = 0, Guest = 1;

        [Test]
        public void PilotHeldOnRuby_FoundOnGold_Disagrees()
        {
            var launch = new LaunchDomainLock();
            launch.Hold(Host, Domains.Ruby);

            Assert.IsTrue(launch.Disagrees(Host, Domains.Gold, out var held), "the Slingshot case: shown Ruby, found Gold");
            Assert.AreEqual(Domains.Ruby, held, "the spawn seats them back on what the panel showed");
            Assert.IsFalse(launch.Disagrees(Host, Domains.Ruby, out _), "negative control: where they launched is fine");
        }

        [Test]
        public void NothingHeld_NothingDisagrees()
        {
            var launch = new LaunchDomainLock();

            Assert.IsFalse(launch.IsArmed);
            Assert.IsFalse(launch.Disagrees(Host, Domains.Gold, out _),
                           "a launch outside the panel (a replay, a smoke drive) seats pilots as before");
        }

        [Test]
        public void EachHuman_IsHeldOnTheirOwn()
        {
            var launch = new LaunchDomainLock();
            launch.Hold(Host, Domains.Ruby);
            launch.Hold(Guest, Domains.Gold);

            Assert.IsFalse(launch.Disagrees(Guest, Domains.Gold, out _), "the guest stays on their own Gold");
            Assert.IsTrue(launch.Disagrees(Host, Domains.Gold, out _), "the host is not seated on the guest's domain");
        }

        [Test]
        public void Blue_IsNeverHeld()
        {
            var launch = new LaunchDomainLock();
            launch.Hold(Host, Domains.Blue);

            Assert.IsFalse(launch.IsArmed, "Blue is the no-team sentinel - nothing to keep a pilot on");
            Assert.IsFalse(launch.Disagrees(Host, Domains.Jade, out _));
        }

        [Test]
        public void AMove_IsReportedOncePerLaunch()
        {
            var launch = new LaunchDomainLock();
            launch.Hold(Host, Domains.Ruby);

            Assert.IsTrue(launch.ShouldReport(Host), "the first move is reported");
            Assert.IsFalse(launch.ShouldReport(Host), "a second is not - no console flood");

            launch.Hold(Host, Domains.Ruby);   // the next launch
            Assert.IsTrue(launch.ShouldReport(Host), "a new launch reports again");
        }

        [Test]
        public void Clear_ForgetsTheLaunch()
        {
            var launch = new LaunchDomainLock();
            launch.Hold(Host, Domains.Ruby);
            launch.Clear();

            Assert.IsFalse(launch.IsArmed);
            Assert.IsFalse(launch.Disagrees(Host, Domains.Jade, out _),
                           "the menu's Jade reset after a match is not a pilot moved off their launch domain");
        }

        /// <summary>The pieces stay joined: the launch holds the humans' domains, and the one spawn every minigame
        /// scene uses (<c>DefaultSeatsFollowHumansTests.EveryMinigameScene_SeatsPilotsThroughTheOneLaunchSpawner</c>)
        /// seats them there before anything reads where they stand.</summary>
        [Test]
        public void TheLaunchHolds_AndTheSpawnSeats()
        {
            var launch = File.ReadAllText("Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.cs");
            StringAssert.Contains("HoldLaunchDomains();", launch, "the launch holds where the humans stand");

            var spawn = File.ReadAllText("Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs");
            int seat = spawn.IndexOf("SeatHumansWhereLaunched(humans, gameData.LaunchDomains);", System.StringComparison.Ordinal);
            int widen = spawn.IndexOf("var activeDomains = BuildActiveDomains(gameData.RequestedDomainCount);", System.StringComparison.Ordinal);
            Assert.GreaterOrEqual(seat, 0, "the spawn seats the humans where the launch held them");
            Assert.Less(seat, widen, "before the active domains and the AI seats are derived from where the humans stand");
        }
    }
}
#endif
