using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Threading;
using CosmicShore.Content.Models;
using StbImageSharp;

namespace CosmicShore.Content
{
    /// <summary>
    /// Reads the pictures and models a boot needs on other threads, before the loading thread asks for them. Decoding
    /// them was 5 s of an 11 s boot, one after the other on one core. What a boot needs is what the last boot used: the
    /// guids are kept beside the <see cref="MetaIndex"/>. Only the pure reading happens here (a file to pixels, an FBX
    /// to its nodes); textures and meshes are still made by whoever asks, in the order they ask, so the boot's result is
    /// the same with or without it. A file not read yet is read by the loading thread itself, as before.
    /// </summary>
    public sealed class ReadAhead
    {
        readonly AssetDatabase _db;
        readonly string _file;
        readonly List<string> _next = new();
        readonly ConcurrentDictionary<string, Lazy<object>> _read = new(StringComparer.Ordinal);
        readonly List<string> _used = new();
        readonly HashSet<string> _usedSet = new(StringComparer.Ordinal);
        int _cursor = -1;
        volatile bool _done;

        /// <summary>How many files the loading thread found already read, or being read (tests).</summary>
        public int Taken { get; private set; }

        ReadAhead(AssetDatabase db, string file) { _db = db; _file = file; }

        /// <summary>Starts reading what the last boot of this project used. Null when there is nowhere to keep the list.</summary>
        public static ReadAhead Begin(AssetDatabase db, int threads)
        {
            var index = MetaIndex.FileFor(db.ProjectRoot);
            if (index == null) return null;
            var ahead = new ReadAhead(db, Path.ChangeExtension(index, ".boot"));
            try
            {
                if (File.Exists(ahead._file))
                    foreach (var guid in File.ReadAllLines(ahead._file))
                        if (ahead.Reader(guid) is { } read && ahead._read.TryAdd(guid, new Lazy<object>(read))) ahead._next.Add(guid);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
            for (int i = 0; i < Math.Min(threads, ahead._next.Count); i++)
                new Thread(ahead.Work) { IsBackground = true, Name = "Read ahead", Priority = ThreadPriority.BelowNormal }.Start();
            return ahead;
        }

        Func<object> Reader(string guid)
        {
            var path = _db.PathOf(guid);
            if (path == null) return null;
            if (Textures.TextureImporter.IsImage(path)) return () => Textures.TextureImporter.Decode(path);
            if (path.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)) return () => FbxScene.Load(path);
            return null;
        }

        void Work()
        {
            while (!_done)
            {
                int i = Interlocked.Increment(ref _cursor);
                if (i >= _next.Count) return;
                if (!_read.TryGetValue(_next[i], out var item)) continue; // the loading thread was there first
                try { _ = item.Value; }
                catch (Exception) { } // whoever asks for this file gets the same error, and reports it
            }
        }

        internal ImageResult Image(string guid, string path) => (ImageResult)Take(guid) ?? Textures.TextureImporter.Decode(path);

        internal FbxScene Model(string guid, string path) => (FbxScene)Take(guid) ?? FbxScene.Load(path);

        object Take(string guid)
        {
            if (_done) return null;
            lock (_used) if (_usedSet.Add(guid)) _used.Add(guid);
            if (!_read.TryRemove(guid, out var item)) return null;
            Taken++;
            return item.Value; // waits when a thread is halfway, reads it here when none has begun
        }

        /// <summary>The boot is over: stop reading and let go of what nobody asked for.</summary>
        public void Finish()
        {
            Keep();
            _done = true;
            _read.Clear();
        }

        /// <summary>Keeps the list of what this boot used so far, for the next one.</summary>
        public void Keep()
        {
            lock (_used)
            {
                var next = $"{_file}.{Environment.ProcessId}.next";
                try
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(_file)!);
                    File.WriteAllLines(next, _used);
                    File.Move(next, _file, overwrite: true);
                }
                catch (Exception e) when (e is IOException or UnauthorizedAccessException)
                {
                    try { File.Delete(next); } catch (Exception d) when (d is IOException or UnauthorizedAccessException) { }
                }
            }
        }
    }
}
