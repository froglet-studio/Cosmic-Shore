using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A cell environment whose layout is DATA: every prism and planting site is read from a layout
    /// file made offline by the cell kit (<c>Tools/Build/cell_kit/cell.py</c>, the /cell-maker skill),
    /// so a new cell needs a Python world and its assets and no new C# class.
    ///
    /// <para>The file is a <see cref="PrismLayoutBakeFormat"/> bake, the same format the generated
    /// worlds are served from. Its fingerprint is the FNV-1a of the file's own name, so a layout that was
    /// renamed, truncated or written by another version does not load, and says so.</para>
    ///
    /// <para>A listed world names its layout (<see cref="layoutKey"/>) and does not reference it. The Cell Selector and
    /// the world library reference every world, so a referenced layout is in memory from the main menu on, for all of
    /// them at once. A named one is loaded when its world is built and unloaded as soon as it is decoded, as
    /// <see cref="PrismLayoutBake"/> does for the generated worlds.</para>
    ///
    /// <para>The world is made flush, balanced and clear of the nucleus where it is authored, and
    /// <c>cell.py --check</c> holds the file to the Python that made it.</para>
    /// </summary>
    public class SpawnableAuthoredWorld : CellEnvironmentSpawnableBase
    {
        [Header("Authored World")]
        [Tooltip("The layout made by Tools/Build/cell_kit/cell.py, on a world that is not yet offered anywhere. Empty on a listed world, which names its layout below. The file name is part of its key: do not rename it by hand.")]
        [SerializeField] TextAsset layout;

        [Tooltip("The name of this world's layout in Resources/WorldLayouts, written by cell.py when the world is listed. It is loaded when the world is built, so the menu does not hold it. Read only when no layout is referenced above.")]
        [SerializeField] string layoutKey;

        /// <summary>The Resources folder a listed world's layout is loaded from.</summary>
        public const string OnDemandFolder = "WorldLayouts";

        /// <summary>Nothing here is random: the layout was rolled once, offline.</summary>
        protected override int DefaultSeed => 1;

        /// <summary>The layout is already a file, referenced directly, so there is nothing to bake.</summary>
        protected override bool BakesLayout => false;

        /// <summary>The kit refuses to write a world with no planting sites, so flora always waits for them.</summary>
        public override bool PreparesPlantingSites => true;

        /// <summary>The kit states every size on purpose, long rails and wide panes included.</summary>
        protected override bool AdmitsAuthoredPrismScale => true;

        /// <summary>A kit world is a figure drawn prism by prism: a quarter of a jellyfish's panes is a scatter of dots,
        /// not a jellyfish. Whole, it costs what a generated world costs thinned.</summary>
        protected override bool ThinsOnlyToBudget => true;

        protected override int BuildParameterHash() => layout ? layout.GetInstanceID()
            : string.IsNullOrEmpty(layoutKey) ? 0 : PrismLayoutBakeFormat.SourceHash(layoutKey).GetHashCode();

        protected override void BuildEnvironment()
        {
            var file = layout ? layout : LoadOnDemand();
            bool read = TryRead(file, out var lays, out var sites);
            if (file && file != layout) Resources.UnloadAsset(file);   // decoded: nothing needs the bytes again
            if (!read)
            {
                CSDebug.LogError($"[{nameof(SpawnableAuthoredWorld)}] {name}: the layout " +
                                 $"{(layout ? layout.name : string.IsNullOrEmpty(layoutKey) ? "(none)" : layoutKey)} does not read. " +
                                 "Write it again with python3 Tools/Build/cell_kit/cell.py", this);
                return;
            }
            // Through Emit and Sow, so a mode's spawn clearance is kept here as in every other world.
            foreach (var lay in lays)
                Emit(lay.Point.Position, lay.Point.Rotation, lay.Point.Scale, lay.Domain, lay.Kind);
            foreach (var site in sites)
                Sow(site.Position, site.Up, site.Kind);
        }

        TextAsset LoadOnDemand() =>
            string.IsNullOrEmpty(layoutKey) ? null : Resources.Load<TextAsset>($"{OnDemandFolder}/{layoutKey}");

        /// <summary>Read a layout file: false when it is missing or is not the file its name says it is.</summary>
        public static bool TryRead(TextAsset layout, out List<PrismLay> lays, out List<FloraPlantingSite> sites)
        {
            lays = null;
            sites = null;
            return layout && PrismLayoutBakeFormat.TryDecode(layout.bytes,
                PrismLayoutBakeFormat.SourceHash(layout.name), out lays, out sites);
        }
    }
}
