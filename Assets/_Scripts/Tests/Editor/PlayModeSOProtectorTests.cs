#if UNITY_EDITOR
using System;
using System.IO;
using CosmicShore.Editor;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The file half of <see cref="PlayModeSOProtector"/>: what is copied into the play-mode
    /// snapshot, and what is written back when play stops.
    ///
    /// The snapshot is lazy since 2026-12-28. Entering Play copies nothing; a file is copied the
    /// first time Unity is about to save it during play, and only those files can be restored.
    /// That is only correct if four things hold, and each has a test here: the first copy is
    /// never overwritten by a later one (a later copy would hold play-mode content), an asset
    /// created during play is left alone (it has no pre-play content, whether Unity's first save
    /// of it comes before or after its file exists), a file that did not change is not rewritten
    /// (a rewrite makes Unity reimport it), and a path nobody tracked is never touched (that
    /// blindness is what keeps the protector from fighting a git pull).
    ///
    /// These run against a temp folder with no AssetDatabase: the three functions under test take
    /// the snapshot folder and plain file paths.
    /// </summary>
    public class PlayModeSOProtectorTests
    {
        // The moment the snapshot "opened". Files made by Asset() are stamped a minute before it,
        // as a file that existed before Play was pressed would be.
        static readonly DateTime Opened = new DateTime(2026, 12, 28, 12, 0, 0, DateTimeKind.Utc);

        string _root;
        string _snapshot;

        [SetUp]
        public void SetUp()
        {
            _root = Path.GetFullPath(
                Path.Combine(Path.GetTempPath(), "PlayModeSOProtectorTests_" + Path.GetRandomFileName()));
            _snapshot = Path.Combine(_root, "Snapshot");
            Directory.CreateDirectory(_root);
        }

        [TearDown]
        public void TearDown()
        {
            if (Directory.Exists(_root))
                Directory.Delete(_root, true);
        }

        string Asset(string name, string content)
        {
            var path = Path.Combine(_root, name);
            File.WriteAllText(path, content);
            File.SetLastWriteTimeUtc(path, Opened.AddMinutes(-1));
            return path;
        }

        bool Snapshot(string asset) => PlayModeSOProtector.TrySnapshot(_snapshot, asset, Opened.Ticks);

        [Test]
        public void SavedDuringPlay_IsRestoredToItsPrePlayContent()
        {
            var asset = Asset("GameData.asset", "before play");

            Assert.IsTrue(Snapshot(asset));
            File.WriteAllText(asset, "changed by play");

            var restored = PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset });

            CollectionAssert.AreEqual(new[] { asset }, restored);
            Assert.AreEqual("before play", File.ReadAllText(asset));
        }

        [Test]
        public void SecondSave_DoesNotReplaceTheFirstSnapshot()
        {
            var asset = Asset("GameData.asset", "before play");

            Assert.IsTrue(Snapshot(asset));
            File.WriteAllText(asset, "first play save");
            Assert.IsFalse(Snapshot(asset));
            File.WriteAllText(asset, "second play save");

            PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset });

            Assert.AreEqual("before play", File.ReadAllText(asset));
        }

        [Test]
        public void CreatedDuringPlay_HasNoSnapshotAndIsLeftAlone()
        {
            var asset = Path.Combine(_root, "MadeInPlay.asset");

            Assert.IsFalse(Snapshot(asset));
            File.WriteAllText(asset, "made in play");

            var restored = PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset });

            CollectionAssert.IsEmpty(restored);
            Assert.AreEqual("made in play", File.ReadAllText(asset));
        }

        [Test]
        public void CreatedDuringPlay_ThenSaved_KeepsWhatWasSaved()
        {
            // CreateAsset writes the file at once; Unity's first SAVE of it comes later, when the
            // file already exists. Its content was never pre-play, so it must not be snapshotted.
            var asset = Path.Combine(_root, "MadeInPlay.asset");
            File.WriteAllText(asset, "as created");
            File.SetLastWriteTimeUtc(asset, Opened.AddSeconds(5));

            Assert.IsFalse(Snapshot(asset));
            File.WriteAllText(asset, "filled in and saved");

            var restored = PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset });

            CollectionAssert.IsEmpty(restored);
            Assert.AreEqual("filled in and saved", File.ReadAllText(asset));
        }

        [Test]
        public void SavedWithTheSameBytes_IsNotRewritten()
        {
            var asset = Asset("Stable.asset", "same bytes");

            Snapshot(asset);
            File.WriteAllText(asset, "same bytes");

            CollectionAssert.IsEmpty(PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset }));
        }

        [Test]
        public void UntrackedPath_IsNeverTouched_EvenWhenItChanged()
        {
            var tracked = Asset("Tracked.asset", "tracked before");
            var pulledByGit = Asset("PulledByGit.asset", "old branch");

            Snapshot(tracked);
            File.WriteAllText(tracked, "tracked after");
            File.WriteAllText(pulledByGit, "new branch");

            var restored = PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { tracked });

            CollectionAssert.AreEqual(new[] { tracked }, restored);
            Assert.AreEqual("new branch", File.ReadAllText(pulledByGit));
        }

        [Test]
        public void DeletedAfterItsSnapshot_IsNotBroughtBack()
        {
            var asset = Asset("Removed.asset", "before play");

            Snapshot(asset);
            File.Delete(asset);

            CollectionAssert.IsEmpty(PlayModeSOProtector.RestoreFromSnapshot(_snapshot, new[] { asset }));
            Assert.IsFalse(File.Exists(asset));
        }

        [Test]
        public void SnapshotFiles_AreFlat_AndDifferPerAssetPath()
        {
            var a = PlayModeSOProtector.SnapshotPathFor(_snapshot, "Assets/_SO_Assets/Cell Configs/A Cell/Config.asset");
            var b = PlayModeSOProtector.SnapshotPathFor(_snapshot, "Assets/_SO_Assets/Cell Configs/B Cell/Config.asset");

            Assert.AreNotEqual(a, b);
            Assert.AreEqual(_snapshot, Path.GetDirectoryName(a));
            Assert.AreEqual(_snapshot, Path.GetDirectoryName(b));
        }
    }
}
#endif
