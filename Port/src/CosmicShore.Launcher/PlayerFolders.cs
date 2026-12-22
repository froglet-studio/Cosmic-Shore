using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// Where the player's build goes. Windows keeps a running program's files as they are, so a build into the folder an
    /// open game runs from cannot finish: on Shombith's PC every engine update refused for hours because a game left by
    /// another app was still open, and nobody could see which (2026-12-22, "this keeps happening"). So a build takes the
    /// first folder nothing runs from: <c>net10.0</c>, and <c>net10.0-2</c> to <c>-4</c> beside it. Games that are open
    /// keep theirs; <see cref="Pointer"/> names the newest build's, for every new start (and for tools outside the
    /// launcher, such as the Hub's Trailer Studio).
    /// </summary>
    public static class PlayerFolders
    {
        public const string First = "net10.0";
        public const int Count = 4;

        /// <summary>A text file beside the folders: the name of the one the newest build is in. Missing = <see cref="First"/>.</summary>
        public const string Pointer = "current.txt";

        static IEnumerable<string> Names => Enumerable.Range(1, Count).Select(n => n == 1 ? First : $"{First}-{n}");

        /// <summary>The folder the newest build is in, under <paramref name="bin"/> (…/CosmicShore.Player/bin/Release).</summary>
        public static string Current(string bin)
        {
            try
            {
                var name = File.ReadAllText(Path.Combine(bin, Pointer)).Trim();
                if (Names.Contains(name) && Directory.Exists(Path.Combine(bin, name))) return name;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
            return First;
        }

        /// <summary>The build in this folder is the newest from now on.</summary>
        public static void Use(string bin, string name)
        {
            var file = Path.Combine(bin, Pointer);
            File.WriteAllText(file + ".next", name + "\n");
            File.Move(file + ".next", file, overwrite: true);
        }

        /// <summary>The folders a build may write to now, best first.</summary>
        public static IEnumerable<string> Free(string bin) => Names.Where(name => !InUse(Path.Combine(bin, name)));

        /// <summary>A program runs from this folder, or something else holds one of its programs or libraries.</summary>
        public static bool InUse(string dir)
        {
            if (!Directory.Exists(dir)) return false;
            foreach (var file in Directory.EnumerateFiles(dir).Where(f => f.EndsWith(".dll", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".exe", StringComparison.OrdinalIgnoreCase)))
                try { using var _ = new FileStream(file, FileMode.Open, FileAccess.ReadWrite, FileShare.None); }
                catch (IOException) { return true; }
                catch (UnauthorizedAccessException) { } // read-only: the build says so itself
            return false;
        }
    }
}
