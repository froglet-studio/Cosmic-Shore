#if UNITY_EDITOR
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The TEMPORARY username sign-in's local checks (<see cref="PasswordRules"/>, UGS's own rules) and the device-data
    /// owner check that keeps one player's snapshots from falling in as another's (<see cref="DeviceDataOwner"/>).
    /// </summary>
    public class PasswordSignInTests
    {
        [TestCase("abc", true)]
        [TestCase("Pilot.One-2@x_y", true)]
        [TestCase("abcdefghijklmnopqrst", true)]   // 20
        [TestCase("ab", false)]
        [TestCase("abcdefghijklmnopqrstu", false)] // 21
        [TestCase("has space", false)]
        [TestCase("pilot!", false)]
        [TestCase("pilöt", false)]                 // letters outside ASCII are refused by UGS
        [TestCase("", false)]
        [TestCase(null, false)]
        public void Username_follows_the_UGS_rules(string username, bool valid) =>
            Assert.That(PasswordRules.IsValidUsername(username), Is.EqualTo(valid));

        [TestCase("Abcdef1!", true)]
        [TestCase("Abcdefghijklmnopqrstuvwxyz12!@", true)]  // 30
        [TestCase("Abcde1!", false)]                         // 7
        [TestCase("Abcdefghijklmnopqrstuvwxyz123!@", false)] // 31
        [TestCase("abcdef1!", false)]                        // no upper case
        [TestCase("ABCDEF1!", false)]                        // no lower case
        [TestCase("Abcdefg!", false)]                        // no digit
        [TestCase("Abcdefg1", false)]                        // no symbol
        [TestCase("Abc def1", false)]                        // a space is not a symbol
        [TestCase(null, false)]
        public void Password_follows_the_UGS_rules(string password, bool valid) =>
            Assert.That(PasswordRules.IsValidPassword(password), Is.EqualTo(valid));

        [Test]
        public void Data_of_another_player_is_foreign() =>
            Assert.That(DeviceDataOwner.IsForeign("player-a", "player-b"), Is.True);

        [Test]
        public void Data_of_the_same_player_is_not_foreign() =>
            Assert.That(DeviceDataOwner.IsForeign("player-a", "player-a"), Is.False);

        [TestCase("", "player-b")]     // an install from before the owner was recorded keeps its data
        [TestCase(null, "player-b")]
        [TestCase("player-a", "")]     // not signed in: nothing to compare against
        public void Unknown_owner_or_player_is_not_foreign(string owner, string player) =>
            Assert.That(DeviceDataOwner.IsForeign(owner, player), Is.False);

        [Test]
        public void The_create_account_screen_has_its_words()
        {
            var words = ScriptableObject.CreateInstance<PasswordSignInConfigSO>();
            Assert.That(words.CreateTitle, Is.Not.Empty);
            Assert.That(words.ConfirmPlaceholder, Is.Not.Empty);
            Assert.That(words.BackLabel, Is.Not.Empty);
            Assert.That(words.PasswordsDifferLine, Is.Not.Empty);
            Object.DestroyImmediate(words);
        }

        [Test]
        public void The_window_modes_keep_their_serialized_values()
        {
            Assert.That((int)PasswordSignInWindow.Mode.SignIn, Is.EqualTo(0));
            Assert.That((int)PasswordSignInWindow.Mode.SaveToThisPilot, Is.EqualTo(1));
            Assert.That((int)PasswordSignInWindow.Mode.Create, Is.EqualTo(2));
        }
    }
}
#endif
