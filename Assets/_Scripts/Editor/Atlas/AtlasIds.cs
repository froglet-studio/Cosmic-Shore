using System;
using System.Collections.Generic;
using System.IO;

namespace CosmicShore.Editor.Atlas
{
    /// <summary>
    /// The Froglet Atlas's ids for files in the Unity project, both ways (<c>froglet-tools atlas/VIEWS.md</c> §5.9). The
    /// atlas names a vessel <c>V:&lt;Vessel&gt;</c> (its ability map), an arcade card <c>G:&lt;Mode&gt;</c>, an
    /// edit-mode suite <c>test:&lt;Suite&gt;</c>, an assembly <c>asm:&lt;Name&gt;</c>, any other file
    /// <c>f:&lt;path&gt;</c> and a folder <c>d:&lt;path&gt;</c>; the atlas build checks these names hold. Pure string
    /// rules: the AssetDatabase lookups come in through <c>find</c>, so the rules are testable without an editor.
    /// </summary>
    public static class AtlasIds
    {
        /// <summary>What the atlas card's Unity button copies: <c>atlas:&lt;id&gt; &lt;path&gt;</c>.</summary>
        public const string ClipPrefix = "atlas:";

        const string AbilityMaps = "Assets/Resources/ElementalAbilityMaps/";

        /// <summary>Reads a copied atlas reference. False when the text is not one.</summary>
        public static bool TryParseClip(string text, out string id, out string path)
        {
            id = path = "";
            if (string.IsNullOrEmpty(text)) return false;
            text = text.Trim();
            if (!text.StartsWith(ClipPrefix, StringComparison.Ordinal) || text.IndexOf('\n') >= 0) return false;
            var body = text.Substring(ClipPrefix.Length);
            var cut = body.IndexOf(' ');
            id = cut < 0 ? body : body.Substring(0, cut);
            path = cut < 0 ? "" : body.Substring(cut + 1).Trim();
            return id.Length > 0;
        }

        /// <summary>The atlas id of a project path (<c>Assets/...</c>).</summary>
        public static string IdForPath(string path, bool isFolder)
        {
            if (string.IsNullOrEmpty(path)) return "";
            path = path.Replace('\\', '/').TrimEnd('/');
            if (isFolder) return "d:" + path;
            var file = Path.GetFileName(path);
            var stem = Path.GetFileNameWithoutExtension(path);
            if (path.StartsWith(AbilityMaps, StringComparison.Ordinal) && path.EndsWith(".asset", StringComparison.Ordinal)
                && path.IndexOf('/', AbilityMaps.Length) < 0)
                return "V:" + stem;
            if (file.StartsWith("ArcadeGame", StringComparison.Ordinal) && file.EndsWith(".asset", StringComparison.Ordinal)
                && path.Contains("/_SO_Assets/Games/"))
                return "G:" + stem.Substring("ArcadeGame".Length);
            if (file.EndsWith("Tests.cs", StringComparison.Ordinal) && path.Contains("/Editor/"))
                return "test:" + stem;
            if (file.EndsWith(".asmdef", StringComparison.Ordinal))
                return "asm:" + stem;
            return "f:" + path;
        }

        /// <summary>
        /// The project path an atlas id names, or "" when it names nothing in the project. <c>find</c> takes an
        /// AssetDatabase search filter and returns paths (FindAssets plus GUIDToAssetPath).
        /// </summary>
        public static string PathForId(string id, Func<string, IEnumerable<string>> find)
        {
            if (string.IsNullOrEmpty(id)) return "";
            var colon = id.IndexOf(':');
            if (colon <= 0) return "";
            var kind = id.Substring(0, colon);
            var name = id.Substring(colon + 1);
            switch (kind)
            {
                case "f":
                case "d":
                case "asset":
                    return InProject(name) ? name : "";
                case "V":
                    return AbilityMaps + name + ".asset";
                case "G":
                    return Named(find, "ArcadeGame" + name, ".asset");
                case "test":
                    return Named(find, name + " t:MonoScript", ".cs", name);
                case "asm":
                    return Named(find, name + " t:AssemblyDefinitionAsset", ".asmdef", name);
                default:
                    return "";
            }
        }

        /// <summary>True for a path Unity can select (Assets, Packages, ProjectSettings).</summary>
        public static bool InProject(string path) =>
            !string.IsNullOrEmpty(path) && (path.StartsWith("Assets/", StringComparison.Ordinal) || path == "Assets"
                                            || path.StartsWith("Packages/", StringComparison.Ordinal)
                                            || path.StartsWith("ProjectSettings/", StringComparison.Ordinal));

        static string Named(Func<string, IEnumerable<string>> find, string filter, string ext, string stem = null)
        {
            if (find == null) return "";
            stem ??= filter;
            foreach (var p in find(filter))
                if (Path.GetFileName(p) == stem + ext) return p;
            return "";
        }
    }
}
