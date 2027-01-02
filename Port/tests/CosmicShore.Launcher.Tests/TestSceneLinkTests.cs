using CosmicShore.Launcher;
using Xunit;

namespace CosmicShore.Launcher.Tests
{
    /// <summary>amoebius:// test-scene links (the Froglet Atlas's Tests view): parsed strictly, never free text to the player.</summary>
    public class TestSceneLinkTests
    {
        [Fact]
        public void Parse_ModeIntensitySeatsSeedAndId_BecomeFixedPlayerFlags()
        {
            var s = TestSceneLink.Parse("amoebius://play/SkimRace?i=2&p=3&seed=-7&scene=SkimRace/I2", out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.Equal(new[] { "--arcade", "SkimRace", "--arcade-intensity", "2", "--arcade-players", "3", "--seed", "-7" }, s!.PlayerArgs());
            Assert.Equal("SkimRace/I2", s.Id);
        }

        [Fact]
        public void Parse_JustAMode_OpensItsCardWithItsDefaults()
        {
            var s = TestSceneLink.Parse("AMOEBIUS://play/Joust/", out _);
            Assert.NotNull(s);
            Assert.Equal(new[] { "--arcade", "Joust" }, s!.PlayerArgs());
            Assert.Equal("Joust", s.Id);
        }

        [Theory]
        [InlineData("https://play/SkimRace")]
        [InlineData("amoebius://build/SkimRace")]
        [InlineData("amoebius://play/Skim%20Race%20--headless")]
        [InlineData("amoebius://play/SkimRace?i=9")]
        [InlineData("amoebius://play/SkimRace?i=2;rm")]
        [InlineData("amoebius://play/SkimRace?p=0")]
        [InlineData("amoebius://play/SkimRace?seed=1e9")]
        [InlineData("amoebius://play/SkimRace?scene=../../x")]
        [InlineData("amoebius://play/SkimRace/extra")]
        [InlineData("amoebius://play/SkimRace?at=1,2,3&size=800x600")]
        [InlineData("amoebius://play/SkimRace?at=0,0&size=10x10")]
        [InlineData("amoebius://play/SkimRace?size=800x600%20--headless")]
        public void Parse_RefusesAnythingButTheFixedShape(string link)
        {
            Assert.Null(TestSceneLink.Parse(link, out var err));
            Assert.NotEqual("", err);
        }

        [Fact]
        public void Parse_IgnoresUnknownKeys_SoNewerLinksOpenOlderLaunchers()
        {
            var s = TestSceneLink.Parse("amoebius://play/Regatta?i=1&branch=claude/x&view=chase", out _);
            Assert.NotNull(s);
            Assert.Equal(new[] { "--arcade", "Regatta", "--arcade-intensity", "1" }, s!.PlayerArgs());
        }

        [Fact]
        public void Parse_PlacesTheWindow_WhenTheHubPlaysItInPlace()
        {
            var s = TestSceneLink.Parse("amoebius://play/DogFight?i=1&p=2&at=-120,40&size=1280x720", out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.Equal(new[] { "--arcade", "DogFight", "--arcade-intensity", "1", "--arcade-players", "2",
                "--position", "-120,40", "--size", "1280x720", "--borderless", "--windowed" }, s!.PlayerArgs());
            var half = TestSceneLink.Parse("amoebius://play/DogFight?at=10,10", out _);
            Assert.Null(half!.At); // a place with no size is no placement: the window opens where it always does
        }

        [Fact]
        public void Parse_Start_IsTheWholeGame_WithNoCard()
        {
            var s = TestSceneLink.Parse("amoebius://start/", out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.Empty(s!.PlayerArgs());
            var placed = TestSceneLink.Parse("amoebius://start?at=10,20&size=800x600&i=3", out _);
            Assert.Equal(new[] { "--position", "10,20", "--size", "800x600", "--borderless", "--windowed" }, placed!.PlayerArgs());
            Assert.Null(TestSceneLink.Parse("amoebius://start/SkimRace", out _));
        }

        [Fact]
        public void IsLink_OnlyOurScheme() =>
            Assert.True(TestSceneLink.IsLink("amoebius://play/X") && !TestSceneLink.IsLink("--auto") && !TestSceneLink.IsLink(null));

        const string Key = "0123456789abcdef0123456789abcdef";

        [Fact]
        public void Warm_WithTheHostsKey_BecomesAHiddenOwnedPlayerWithAControlPort()
        {
            var s = TestSceneLink.Parse("amoebius://warm?port=47833&owner=1312456&size=960x540", Key, out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.Equal(new[] { "--windowed", "--hidden", "--borderless", "--size", "960x540", "--owner", "1312456", "--control-port", "47833" }, s!.PlayerArgs());
        }

        [Fact]
        public void Warm_PlaysOfflineUnlessTheHostAsksForOnline()
        {
            Assert.False(TestSceneLink.Parse("amoebius://warm?port=47833&owner=5", Key, out _)!.Warm!.Online);
            Assert.False(TestSceneLink.Parse("amoebius://warm?port=47833&owner=5&online=yes", Key, out _)!.Warm!.Online);
            var s = TestSceneLink.Parse("amoebius://warm?port=47833&owner=5&size=960x540&online=1", Key, out var err);
            Assert.Equal("", err);
            Assert.True(s!.Warm!.Online);
            // online is the player's environment (START ONLINE's), never an argument a link could add
            Assert.Equal(new[] { "--windowed", "--hidden", "--borderless", "--size", "960x540", "--owner", "5", "--control-port", "47833" }, s.PlayerArgs());
        }

        [Fact]
        public void Warm_AiOne_IsAnOnlineAiSeatThatNeverUpdates()
        {
            var s = TestSceneLink.Parse("amoebius://warm?port=47834&owner=5&ai=1&update=1", Key, out var err);
            Assert.Equal("", err);
            Assert.True(s!.Warm!.Ai);
            Assert.True(s.Warm.Online);    // an AI seat only plays in a party
            Assert.False(s.Warm.Update);   // the person's own engine updates; the seat starts what is built
            Assert.Equal(new[] { "--windowed", "--hidden", "--borderless", "--size", "1280x720", "--owner", "5", "--control-port", "47834", "--ai-pilot" }, s.PlayerArgs());
            Assert.Null(TestSceneLink.Parse("amoebius://warm?port=47834&owner=5&ai=yes", Key, out err));
            Assert.Contains("ai", err);
            Assert.False(TestSceneLink.Parse("amoebius://warm?port=47834&owner=5", Key, out _)!.Warm!.Ai);
        }

        [Theory]
        [InlineData("amoebius://warm?port=47833&owner=1312456", false)]
        [InlineData("amoebius://warm?port=47833&owner=1312456&update=0", false)]
        [InlineData("amoebius://warm?port=47833&owner=1312456&update=1", true)]
        public void Warm_UpdateOne_AsksForTheNewestBuild_AndPlaysTheSameHiddenPlayer(string link, bool update)
        {
            var s = TestSceneLink.Parse(link, Key, out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.Equal(update, s!.Warm!.Update);
            Assert.Equal(new[] { "--windowed", "--hidden", "--borderless", "--size", "1280x720", "--owner", "1312456", "--control-port", "47833" }, s.PlayerArgs());
        }

        [Theory]
        [InlineData(null)]
        [InlineData("")]
        [InlineData("short")]
        [InlineData("0123456789abcdef0123456789abcde!")]
        public void Warm_WithoutAProperKey_IsRefused_SoAWebPageCannotOpenAControlPort(string? key)
        {
            Assert.Null(TestSceneLink.Parse("amoebius://warm?port=47833&owner=1312456", key, out var err));
            Assert.NotEqual("", err);
        }

        [Theory]
        [InlineData("amoebius://warm")]
        [InlineData("amoebius://warm?port=47833")]
        [InlineData("amoebius://warm?owner=5")]
        [InlineData("amoebius://warm?port=80&owner=5")]
        [InlineData("amoebius://warm?port=47833&owner=-5")]
        [InlineData("amoebius://warm?port=47833%20--do&owner=5")]
        [InlineData("amoebius://warm?port=47833&owner=5&size=1x1")]
        [InlineData("amoebius://warm?port=47833&owner=5&update=yes")]
        [InlineData("amoebius://warmer?port=47833&owner=5")]
        [InlineData("amoebius://warm/extra?port=47833&owner=5")]
        public void Warm_BadLinks_AreRefused_EvenWithAKey(string link)
        {
            Assert.True(TestSceneLink.IsWarm(link));
            Assert.Null(TestSceneLink.Parse(link, Key, out _));
        }

        [Fact]
        public void Join_BecomesTheJoinFlag_AndPlaysOnline()
        {
            var s = TestSceneLink.Parse("amoebius://join/AbC123xyz_-45?commit=84c55692a4", out var err);
            Assert.NotNull(s);
            Assert.Equal("", err);
            Assert.True(s!.Online);
            Assert.Equal("84c55692a4", s.Join!.Commit);
            Assert.False(s.Join.Watch);
            Assert.Equal(new[] { "--join", "AbC123xyz_-45" }, s.PlayerArgs());
        }

        [Fact]
        public void Join_Watch_AndPlacement()
        {
            var s = TestSceneLink.Parse("amoebius://join/AbC123xyz45?watch=1&at=10,20&size=800x600", out _);
            Assert.True(s!.Join!.Watch);
            Assert.Null(s.Join.Commit);
            Assert.Equal(new[] { "--join", "AbC123xyz45", "--join-watch", "--position", "10,20", "--size", "800x600", "--borderless", "--windowed" }, s.PlayerArgs());
        }

        [Fact]
        public void APlayLink_IsNotOnline()
        {
            Assert.False(TestSceneLink.Parse("amoebius://play/Joust", out _)!.Online);
            Assert.False(TestSceneLink.Parse("amoebius://start", out _)!.Online);
        }

        [Theory]
        [InlineData("amoebius://join")]
        [InlineData("amoebius://join/")]
        [InlineData("amoebius://join/short")]
        [InlineData("amoebius://join/AbC123xyz45/extra")]
        [InlineData("amoebius://join/AbC123xyz45%20--do")]
        [InlineData("amoebius://join/-AbC123xyz45")]
        [InlineData("amoebius://join/AbC123xyz45?watch=yes")]
        [InlineData("amoebius://join/AbC123xyz45?commit=HEAD")]
        [InlineData("amoebius://join/AbC123xyz45?commit=84c55692a4%20--scene")]
        [InlineData("amoebius://join/AbC123xyz45?size=1x1")]
        public void Join_BadLinks_AreRefused(string link)
        {
            Assert.Null(TestSceneLink.Parse(link, out var err));
            Assert.NotEqual("", err);
        }

        [Fact]
        public void APlacedScene_IsNeverFullScreen()
        {
            var s = TestSceneLink.Parse("amoebius://play/Joust?at=10,20&size=800x600", out _);
            Assert.Equal(new[] { "--arcade", "Joust", "--position", "10,20", "--size", "800x600", "--borderless", "--windowed" }, s!.PlayerArgs());
        }
    }
}
