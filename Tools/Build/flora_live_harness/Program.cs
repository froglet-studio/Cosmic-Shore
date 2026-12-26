using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using CosmicShore.Content;
using CosmicShore.Engine;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using CosmicShore.Data;

// harness (<config.asset>@<plantScale>)+
//
// Plants each flora in Amoebius's running loop and lets the SHIPPED code grow it frame by frame: the grow clock, the
// growth pump, the prism pool, the spatial index and the limbs, none of them stood in for. Then it bites the plant and
// watches it mend. One line a plant: what the preview promised, what stood when it finished, what stood after a long
// rest, after a bite and after the mend (Tools/Build/check_flora_live_growth.py reads them).
static class Harness
{
    const float Frame = 1f / 30f;
    static readonly BindingFlags Any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;

    static List<HealthPrism> Standing(Flora flora) =>
        flora.GetComponentsInChildren<HealthPrism>(true).Where(p => p && !p.destroyed && p.LifeForm == flora).ToList();

    static int Settle(GameLoop loop, Flora flora, float quiet, float limit, out float took)
    {
        int last = -1;
        float still = 0f;
        for (took = 0f; took < limit && still < quiet; took += Frame)
        {
            loop.Tick(Frame);
            int now = flora ? flora.HealthBlockCount : 0;
            still = now == last ? still + Frame : 0f;
            last = now;
        }
        return last;
    }

    static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        string root = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../../.."));
        foreach (var arg in args)
        {
            var parts = arg.Split('@');
            using var loop = new GameLoop("flora_live_harness");
            var rt = new ContentRuntime(root, new[] { typeof(Fauna).Assembly });
            var cfg = rt.Assets.Load<FloraConfigurationSO>(new ObjRef(11400000, rt.Db.GuidOf(Path.Combine(root, parts[0])), 2));

            // The theme manager paints a set per domain at start-up; nothing here is looked at, so every domain wears the base.
            var theme = rt.Assets.Load<ThemeManagerDataContainerSO>(
                new ObjRef(11400000, rt.Db.GuidOf(Path.Combine(root, "Assets/_SO_Assets/ThemeManagerDataContainer.asset")), 2));
            theme.TeamMaterialSets = Enum.GetValues<Domains>().ToDictionary(d => d, _ => theme.BaseMaterialSet);

            Flora Make()
            {
                var made = CosmicShore.Engine.Object.Instantiate(cfg.FloraPrefab.gameObject).GetComponent<Flora>();
                if (cfg.Variant is { Enabled: true })
                {
                    cfg.Variant.PlantScale = float.Parse(parts[1], CultureInfo.InvariantCulture);
                    made.ApplyVariantTuning(cfg.Variant);
                }
                var crystal = made.GetComponentInChildren<Crystal>(true);
                var props = crystal.crystalProperties;
                props.Element = cfg.Element;
                crystal.crystalProperties = props;
                return made;
            }

            var drawn = Make();
            typeof(LifeForm).GetField("crystal", Any).SetValue(drawn, drawn.GetComponentInChildren<Crystal>(true));
            typeof(LifeForm).GetMethod("OnElementResolved", Any).Invoke(drawn, null);
            var poses = new List<SpawnPoint>();
            drawn.TryPreviewGrowth(5000, 1, poses);
            CosmicShore.Engine.Object.DestroyImmediate(drawn.gameObject);

            var plant = Make();
            plant.domain = Domains.Jade;
            plant.SetPlantPositionOverride(new Vector3(500f, 60f, 0f), new Vector3(1f, 0.12f, 0f).normalized);
            plant.Initialize(null);
            int grown = Settle(loop, plant, 40f, 900f, out float took);
            for (float t = 0; t < 60f; t += Frame) loop.Tick(Frame);
            int rested = plant.HealthBlockCount;

            var figure = Standing(plant).Select(p => p.transform.position).ToList();
            // How much of the drawn plant's mass really stands: the preview and the running plant size a prism in two places.
            float drawnMass = poses.Sum(p => p.Scale.x * p.Scale.y * p.Scale.z);
            float standingMass = Standing(plant).Sum(p => p.TargetScale.x * p.TargetScale.y * p.TargetScale.z);
            var line = $"PLANT {Path.GetFileNameWithoutExtension(parts[0])}|{parts[1]}|{poses.Count}|{grown}|{took - 40f:0}|{rested}|{standingMass / Mathf.Max(1e-3f, drawnMass):0.000}";

            // Three bites, each from the mended plant: the upper outer part; a slab across the middle, which cuts stems;
            // and every third prism anywhere, as grazers take them.
            var from = plant.transform.position;
            float far = figure.Max(p => (p - from).magnitude);
            int n = 0;
            var bites = new Func<Vector3, bool>[]
            {
                p => (p - from).magnitude > far * 0.6f && p.y > from.y,
                p => (p - from).magnitude is var d && d > far * 0.45f && d < far * 0.6f,
                _ => n++ % 3 == 0,
            };
            foreach (var bite in bites)
            {
                foreach (var p in Standing(plant))
                    if (bite(p.transform.position)) p.Damage(Vector3.up, Domains.Blue, "harness", true);
                for (float t = 0; t < 1f; t += Frame) loop.Tick(Frame);
                int bitten = plant ? plant.HealthBlockCount : 0;
                int mended = Settle(loop, plant, 40f, 900f, out float mend);
                int stray = !plant ? 0 : Standing(plant).Count(p => figure.Min(q => (q - p.transform.position).magnitude) > 4f);
                line += $"|{bitten}>{mended} in {mend - 40f:0} s, {stray} stray";
            }
            Console.WriteLine(line);
        }
        return 0;
    }
}
