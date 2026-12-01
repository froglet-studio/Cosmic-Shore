using CosmicShore.Data;
using CosmicShore.UI;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The launch panel's one-team rule (<c>ArcadeGameConfigureModal.OneTeamRule.cs</c>): a mode that cannot end
    /// without an opponent does not start while every seat is on one domain. Four humans who never change team are
    /// all on Jade with no AI, and a Riposte match between them never ends (2026-12-01).
    /// </summary>
    public class OneTeamStartRuleTests
    {
        [TestCase(GameModes.Riposte)]
        [TestCase(GameModes.Maelstrom)]
        public void EveryoneOnOneTeam_HoldsStart(GameModes mode)
        {
            Assert.IsTrue(ArcadeGameConfigureModal.OneTeamHoldsStart(mode,
                new[] { Domains.Jade, Domains.Jade, Domains.Jade, Domains.Jade }));
        }

        [TestCase(GameModes.Riposte)]
        [TestCase(GameModes.Maelstrom)]
        public void ASecondTeam_LetsItStart(GameModes mode)
        {
            Assert.IsFalse(ArcadeGameConfigureModal.OneTeamHoldsStart(mode,
                new[] { Domains.Jade, Domains.Jade, Domains.Jade, Domains.Ruby }));
        }

        [TestCase(GameModes.Spearline)]
        [TestCase(GameModes.Palisade)]
        [TestCase(GameModes.Cleave)]
        public void AModeThatCanEndWithoutAnOpponent_KeepsItsOneTeamLobby(GameModes mode)
        {
            Assert.IsFalse(ArcadeGameConfigureModal.OneTeamHoldsStart(mode, new[] { Domains.Jade, Domains.Jade }));
        }
    }
}
