using System;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The worlds a match can be played in, whatever its mode: every cell the cell kit makes
    /// (<c>Tools/Build/cell_kit/cell.py</c>, the /cell-maker skill), and the modes that can be played in any of them.
    ///
    /// <para>The asset (<c>Resources/WorldLibrary.asset</c>) is WRITTEN by <c>Tools/Build/cell_kit/arenas.py</c>, which
    /// <c>cell.py write</c> runs, so a new cell joins every mode here with no other work. Its labels are authored in the
    /// asset and kept by the generator. <c>cell.py --check</c> holds the rest.</para>
    ///
    /// <para>A mode is listed only when its arena is COVER and nothing in its rules reads the arena itself
    /// (Docs/WORLDS_IN_MODES.md). A mode plays its own arena unless the host picks a world on the launch panel.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "WorldLibrary", menuName = "ScriptableObjects/Cells/World Library")]
    public class WorldLibrarySO : ScriptableObject
    {
        public const string ResourcePath = "WorldLibrary";

        /// <summary>The pick that lets the server draw one of the worlds at the start of the match.</summary>
        public const string Surprise = "*";

        /// <summary>One world, with what a mode has to know about it before it is built.</summary>
        [Serializable]
        public class World
        {
            [Tooltip("The cell, as the Cell Selector and the voyages stand it.")]
            public CellConfigDataSO Config;
            [Tooltip("Prisms the environment lays. Added to a mode's own phase ladder when the mode keeps its own life.")]
            [Min(0)] public int Prisms;
            [Tooltip("Their volume, for the same reason.")]
            [Min(0f)] public float Volume;
            [Tooltip("Where pilots start, by how many there are (first entry = 1 pilot): x is the spawn ring's radius, y " +
                     "turns the ring about the vertical, in degrees. Chosen so that no pilot starts in or facing a prism.")]
            public List<Vector2> Starts = new();
        }

        /// <summary>One mode that can be played in any world.</summary>
        [Serializable]
        public class Mode
        {
            public GameModes Game;
            [Tooltip("The mode's scene. A cell asks by its scene, because a guest's machine learns the mode only from the host.")]
            public string Scene;
            [Tooltip("On: the world's structure stands, but the creatures, the plants and their clock stay the mode's own. " +
                     "For a mode that keeps score by them (Brood Rush).")]
            public bool KeepsOwnLife;
        }

        [Header("Written by Tools/Build/cell_kit/arenas.py")]
        [SerializeField] List<World> worlds = new();
        [SerializeField] List<Mode> modes = new();

        [Header("What the launch panel says")]
        [Tooltip("The picker's line. Token: {world}.")]
        [SerializeField] string pickerTemplate = "World  {world}";
        [Tooltip("The {world} word when the mode plays in its own arena.")]
        [SerializeField] string ownArenaLabel = "Home arena";
        [Tooltip("The {world} word when the match draws a world by itself.")]
        [SerializeField] string surpriseLabel = "Surprise me";
        [SerializeField] string previousLabel = "<";
        [SerializeField] string nextLabel = ">";

        public IReadOnlyList<World> Worlds => worlds;
        public IReadOnlyList<Mode> Modes => modes;
        public string PickerTemplate => pickerTemplate;
        public string PreviousLabel => previousLabel;
        public string NextLabel => nextLabel;

        static WorldLibrarySO _cached;
        static bool _looked;

        /// <summary>The project's library from Resources, or null.</summary>
        public static WorldLibrarySO Load()
        {
            if (_looked) return _cached;
            _looked = true;
            _cached = Resources.Load<WorldLibrarySO>(ResourcePath);
            return _cached;
        }

        /// <summary>The mode's entry, or null when it only plays in its own arena.</summary>
        public Mode ModeFor(GameModes game)
        {
            foreach (var mode in modes)
                if (mode.Game == game) return mode;
            return null;
        }

        /// <summary>The entry of the mode whose scene this is, or null.</summary>
        public Mode ModeForScene(string scene)
        {
            if (string.IsNullOrEmpty(scene)) return null;
            foreach (var mode in modes)
                if (mode.Scene == scene) return mode;
            return null;
        }

        /// <summary>The world whose config is called <paramref name="configName"/> (its asset name, or the name
        /// <see cref="Compose"/> gave a mode's version of it), or null.</summary>
        public World Find(string configName)
        {
            if (string.IsNullOrEmpty(configName)) return null;
            foreach (var world in worlds)
                if (world.Config && (world.Config.name == configName ||
                                     configName.StartsWith(world.Config.name + ComposedJoin, StringComparison.Ordinal)))
                    return world;
            return null;
        }

        /// <summary><see cref="Find"/> in the project's library: null when there is no library either.</summary>
        public static World FindWorld(string configName)
        {
            var library = Load();
            return library ? library.Find(configName) : null;
        }

        /// <summary>
        /// The world a match is played in, as a config name, from what the host picked: the pick itself when the library
        /// has it, one drawn by <paramref name="roll"/> (0 to 1) for <see cref="Surprise"/>, and empty (the mode's own
        /// arena) for no pick, an unknown one, or a mode that is not listed.
        /// </summary>
        public string Draw(GameModes game, string pick, double roll)
        {
            if (string.IsNullOrEmpty(pick) || ModeFor(game) == null || worlds.Count == 0) return string.Empty;
            if (pick != Surprise) return Find(pick)?.Config.name ?? string.Empty;
            int at = Math.Min(worlds.Count - 1, (int)(Math.Max(0d, roll) * worlds.Count));
            return worlds[at].Config ? worlds[at].Config.name : string.Empty;
        }

        /// <summary>The pick <paramref name="step"/> places from <paramref name="pick"/> in the order the panel shows: the
        /// mode's own arena, <see cref="Surprise"/>, then every world. It goes round at both ends.</summary>
        public string Step(string pick, int step)
        {
            int count = worlds.Count + 2;
            int at = string.IsNullOrEmpty(pick) ? 0 : pick == Surprise ? 1 : 0;
            if (at == 0 && !string.IsNullOrEmpty(pick))
                for (int i = 0; i < worlds.Count; i++)
                    if (worlds[i].Config && worlds[i].Config.name == pick) at = i + 2;
            at = ((at + step) % count + count) % count;
            return at == 0 ? string.Empty : at == 1 ? Surprise : worlds[at - 2].Config ? worlds[at - 2].Config.name : string.Empty;
        }

        /// <summary>The word the panel shows for a pick.</summary>
        public string LabelFor(string pick)
        {
            if (pick == Surprise) return surpriseLabel;
            var world = Find(pick);
            return world != null ? world.Config.CellName : ownArenaLabel;
        }

        /// <summary>Where <paramref name="count"/> pilots start in this world: the ring's radius and its turn in degrees.
        /// False when the library has nothing for that many.</summary>
        public static bool TryGetStart(World world, int count, out float radius, out float turn)
        {
            radius = turn = 0f;
            if (world?.Starts == null || count < 1 || count > world.Starts.Count) return false;
            radius = world.Starts[count - 1].x;
            turn = world.Starts[count - 1].y;
            return radius > 0f;
        }

        // ── A mode's version of a world ─────────────────────────────────────

        const string ComposedJoin = " for ";

        readonly Dictionary<(CellConfigDataSO, CellConfigDataSO), CellConfigDataSO> _composed = new();

        /// <summary>
        /// The config a cell builds for <paramref name="world"/> under <paramref name="mode"/>: the world's own, or, for a
        /// mode that <see cref="Mode.KeepsOwnLife"/>, the mode's (<paramref name="own"/>) with the world's structure in it.
        /// </summary>
        public CellConfigDataSO ConfigFor(Mode mode, World world, CellConfigDataSO own)
        {
            if (world == null || !world.Config) return own;
            if (mode is not { KeepsOwnLife: true } || !own) return world.Config;
            var key = (own, world.Config);
            if (_composed.TryGetValue(key, out var made) && made) return made;
            return _composed[key] = Compose(own, world);
        }

        /// <summary>
        /// A runtime copy of <paramref name="own"/> with <paramref name="world"/>'s structure standing in it. The phase
        /// ladder is raised by what the structure weighs, so the cell is as calm at the start as the mode authored it.
        /// </summary>
        public static CellConfigDataSO Compose(CellConfigDataSO own, World world)
        {
            var copy = Instantiate(own);
            copy.name = world.Config.name + ComposedJoin + own.name;
            copy.hideFlags = HideFlags.DontSave;
            copy.CellName = world.Config.CellName;
            copy.Description = world.Config.Description;
            copy.EnvironmentPrefab = world.Config.EnvironmentPrefab;
            copy.EnvironmentIntensity = world.Config.EnvironmentIntensity;
            var ladder = own.PhaseThresholds;
            copy.PhaseThresholds = (ladder.IsAllZero ? CellPhaseThresholds.Default : ladder).Raised(world.Volume, world.Prisms);
            return copy;
        }
    }
}
