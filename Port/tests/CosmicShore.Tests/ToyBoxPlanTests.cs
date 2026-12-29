using Amoebius;
using Xunit;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What an <c>amoebius://toybox?</c> link may ask of the Toy Box (ToyBoxPlan). The text comes from a link anyone could
    /// have written, so what is not understood is refused with a reason, never guessed at.
    /// </summary>
    public class ToyBoxPlanTests
    {
        [Fact]
        public void ReadsEverythingTheAtlasWrites()
        {
            var plan = ToyBoxPlan.Parse("vessel=Squirrel&time=5&domain=Ruby&cell=Blood+Marrow&life=Clawfish%3ATime&toy=wander%3Aark", out string error);
            Assert.Null(error);
            Assert.Equal("Squirrel", plan.Vessel);
            Assert.Equal("Ruby", plan.Domain);
            Assert.Equal("Blood Marrow", plan.Cell);
            Assert.Equal(("Clawfish", "Time"), (plan.Life, plan.LifeElement));
            Assert.Equal(ToyBoxPlan.Toys.WanderArk, plan.Toy);
            Assert.Equal(5, plan.Levels["Time"]);
        }

        [Fact]
        public void WhatTheLinkLeavesOutIsThePlainMenuFlight()
        {
            var plan = ToyBoxPlan.Parse("", out string error);
            Assert.Null(error);
            Assert.Equal("", plan.Vessel);
            Assert.Equal("Jade", plan.Domain);
            Assert.Equal("", plan.Cell);
            Assert.Equal("", plan.Life);
            Assert.Equal(ToyBoxPlan.Toys.None, plan.Toy);
            foreach (var element in new[] { "Charge", "Mass", "Space", "Time" }) Assert.Equal(0, plan.Levels[element]);
        }

        [Fact]
        public void KeepsAPaintingsOwnId()
        {
            var plan = ToyBoxPlan.Parse("?toy=painting%3Apainting_lotus", out _);
            Assert.Equal(ToyBoxPlan.Toys.Painting, plan.Toy);
            Assert.Equal("painting_lotus", plan.Painting);
        }

        [Theory]
        [InlineData("vessel=Squirrel&vessel=Manta", "twice")]
        [InlineData("vessel", "key=value")]
        [InlineData("vessel=", "plain name")]
        [InlineData("vessel=Squirrel%22%20--headless", "plain name")]
        [InlineData("cell=..%2F..%2Fsave", "plain name")]
        [InlineData("time=16", "0 to 15")]
        [InlineData("time=-1", "0 to 15")]
        [InlineData("time=1.5", "0 to 15")]
        [InlineData("life=Clawfish%3AWater", "NAME:ELEMENT")]
        [InlineData("toy=rocket", "painting:ID")]
        [InlineData("quit=now", "has no 'quit'")]
        public void RefusesWhatItDoesNotUnderstand(string query, string reason)
        {
            Assert.Null(ToyBoxPlan.Parse(query, out string error));
            Assert.Contains(reason, error);
        }

        [Fact]
        public void RefusesALongLinkAndPrintsNothingUnsafe()
        {
            Assert.Null(ToyBoxPlan.Parse("vessel=" + new string('a', 5000), out string tooLong));
            Assert.Contains("too long", tooLong);
            Assert.Null(ToyBoxPlan.Parse("\u001b[31m<b>x</b>=1", out string error));
            Assert.DoesNotContain("\u001b", error, System.StringComparison.Ordinal);
            Assert.DoesNotContain("<", error, System.StringComparison.Ordinal);
        }
    }
}
