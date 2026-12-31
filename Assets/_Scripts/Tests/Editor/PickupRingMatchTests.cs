using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Which boost ring a Squirrel's collected crystal lands on (<see cref="PickupRingMatch"/>): the
    /// one its own pickup laid, however far away a guest's round trip put it, and never another
    /// pickup's, however near. And every refusal names the check that made it.
    /// </summary>
    [TestFixture]
    public class PickupRingMatchTests
    {
        const Domains Mine = Domains.Jade;
        const Domains Other = Domains.Ruby;

        static PickupRingMatch Waiting(out int pickup)
        {
            using (CrystalPickupDispatch.Open())
            {
                pickup = CrystalPickupDispatch.Current;
                return new PickupRingMatch(pickup, Mine);
            }
        }

        [TestCase(10f)]     // a host: the ring lands in the frame of the collect
        [TestCase(61f)]     // just past the old capture radius
        [TestCase(250f)]    // a fast guest on a slow connection
        public void ThePickupsOwnRing_IsTakenAtAnyDistance(float distance)
        {
            var match = Waiting(out int pickup);
            Assert.AreEqual(PickupRingVerdict.Mine, match.Judge(pickup, Mine, PrismKind.Shielded, distance));
            Assert.AreEqual("none", match.Refusals);
        }

        [Test]
        public void ATeammatesRing_IsRefusedEvenAtTheCollect()
        {
            var first = Waiting(out int a);
            var second = Waiting(out int b);
            Assert.AreNotEqual(a, b);

            Assert.AreEqual(PickupRingVerdict.OtherPickup, first.Judge(b, Mine, PrismKind.Shielded, 0f));
            Assert.AreEqual(PickupRingVerdict.OtherPickup, second.Judge(a, Mine, PrismKind.Shielded, 0f));
            Assert.AreEqual(PickupRingVerdict.Mine, first.Judge(a, Mine, PrismKind.Shielded, 5f));
            Assert.AreEqual(PickupRingVerdict.Mine, second.Judge(b, Mine, PrismKind.Shielded, 5f));
        }

        [Test]
        public void ARingNoPickupLaid_IsRefused()
        {
            var match = Waiting(out _);
            Assert.AreEqual(PickupRingVerdict.OtherPickup,
                match.Judge(CrystalPickupDispatch.None, Mine, PrismKind.Shielded, 0f));
            StringAssert.Contains("not laid by a crystal pickup", match.Refusals);
        }

        [Test]
        public void AMorphBegunOutsideAnyPickup_TakesNothing()
        {
            var match = new PickupRingMatch(CrystalPickupDispatch.None, Mine);
            Assert.AreEqual(PickupRingVerdict.OtherPickup,
                match.Judge(CrystalPickupDispatch.None, Mine, PrismKind.Shielded, 0f));
        }

        [Test]
        public void EachRefusal_NamesItsCheckAndItsDistance()
        {
            var match = Waiting(out int pickup);
            Assert.AreEqual(PickupRingVerdict.OtherPickup, match.Judge(pickup + 1, Mine, PrismKind.Shielded, 12f));
            Assert.AreEqual(PickupRingVerdict.WrongDomain, match.Judge(pickup, Other, PrismKind.Shielded, 34f));
            Assert.AreEqual(PickupRingVerdict.WrongKind, match.Judge(pickup, Mine, PrismKind.Danger, 56f));

            Assert.AreEqual(3, match.Seen);
            StringAssert.Contains("ring 1: laid by another pickup (12u", match.Refusals);
            StringAssert.Contains($"ring 2: domain {Other}, expected {Mine} (34u", match.Refusals);
            StringAssert.Contains($"ring 3: kind {PrismKind.Danger}, expected {PrismKind.Shielded} (56u", match.Refusals);
        }

        [Test]
        public void ADispatch_EndsWithItsScopeAndRestoresTheOuterOne()
        {
            Assert.AreEqual(CrystalPickupDispatch.None, CrystalPickupDispatch.Current);
            using (CrystalPickupDispatch.Open())
            {
                int outer = CrystalPickupDispatch.Current;
                using (CrystalPickupDispatch.Open())
                    Assert.AreNotEqual(outer, CrystalPickupDispatch.Current);
                Assert.AreEqual(outer, CrystalPickupDispatch.Current);
            }
            Assert.AreEqual(CrystalPickupDispatch.None, CrystalPickupDispatch.Current);
        }
    }
}
