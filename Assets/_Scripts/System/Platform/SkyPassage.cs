using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The sky between two worlds, for a corridor that flies from one to the next. Two skies cannot simply be mixed:
    /// their stars and clouds are laid by different numbers, and numbers half way between make them crawl. So what both
    /// skies lay alike is mixed all the way, and what they lay differently goes down, changes in the dark, and comes up
    /// again as the next world's. <c>Docs/CELL_PARTS.md</c>.
    /// </summary>
    public static class SkyPassage
    {
        /// <summary>A world's sky begins this many membrane radii from its centre: just outside the wall.</summary>
        public const float Begins = 1.15f;

        /// <summary>The passage lasts this many membrane radii, so it is over well inside the wall.</summary>
        public const float Length = 0.4f;

        /// <summary>Below this the sky's shader does not draw a thing at all.</summary>
        const float Drawn = 0.001f;

        /// <summary>One thing the sky draws: how bright it is, and the numbers that say where and how it is laid.</summary>
        readonly struct Feature
        {
            public readonly int Strength;
            readonly int[] _numbers, _directions;

            public Feature(string strength, string[] numbers, params string[] directions)
            {
                Strength = Shader.PropertyToID(strength);
                _numbers = System.Array.ConvertAll(numbers, Shader.PropertyToID);
                _directions = System.Array.ConvertAll(directions, Shader.PropertyToID);
            }

            /// <summary>Both skies lay this the same way. A thing only one of them draws is never alike: the passage is
            /// drawn with one sky's compiled variant at a time, and the other's scenery is not in it.</summary>
            public bool LaidAlike(Material a, Material b)
            {
                if (_numbers.Length > 0 && (a.GetFloat(Strength) < Drawn) != (b.GetFloat(Strength) < Drawn)) return false;
                foreach (int id in _numbers)
                    if (!Mathf.Approximately(a.GetFloat(id), b.GetFloat(id))) return false;
                foreach (int id in _directions)
                    if (a.GetVector(id) != b.GetVector(id)) return false;
                return true;
            }
        }

        // The dust lies over the band, the stars and the clouds, so its own shape is part of theirs.
        static readonly Feature[] Features =
        {
            new("_StarBrightness", new[] { "_StarDensity", "_StarBaseProb", "_StarGalacticBoost", "_StarConcentration",
                "_TwinkleSpeed", "_DustScale", "_DriftSpeed" }, "_GalacticNormal"),
            new("_GalacticBrightness", new[] { "_GalacticWidth", "_GalacticNoiseScale", "_GalacticNoiseStrength",
                "_DustScale", "_DriftSpeed" }, "_GalacticNormal"),
            new("_NebulaStrength", new[] { "_NebulaScale", "_DustScale", "_DriftSpeed" }),
            new("_CoreBrightness", new[] { "_CoreSize", "_CoreHaloSize" }, "_CoreDirection"),
            new("_AndromedaBrightness", new[] { "_AndromedaSize" }, "_AndromedaDirection"),
            new("_CellOverlayStrength", new[] { "_CellOverlayScale", "_CellEdgeSharpness", "_DriftSpeed" }),
            new("_AtmosphereStrength", new[] { "_AtmosphereHeight", "_AtmosphereFalloff" }),
            new("_CurtainStrength", new[] { "_CurtainScale", "_CurtainHeight", "_DriftSpeed" }),
            new("_SisterStrength", new[] { "_SisterCount", "_SisterSize", "_SisterSeed", "_SisterVeins" }, "_SisterDirection", "_CoreDirection"),
            new("_ShaftStrength", new[] { "_ShaftScale", "_ShaftFalloff", "_DriftSpeed" }, "_ShaftDirection"),
            new("_CurrentStrength", new[] { "_CurrentScale", "_CurrentLines", "_CurrentWidth", "_DriftSpeed" }),
            new("_RidgeStrength", new[] { "_RidgeHeight", "_RidgeRise", "_RidgeScale", "_RidgeMirror" }),
            new("_HaloStrength", new[] { "_HaloCount", "_HaloSize", "_HaloWidth" }, "_HaloDirection"),
            new("_TrunkStrength", new[] { "_TrunkCount", "_TrunkWidth", "_TrunkSeed" }),
            new("_RockStrength", new[] { "_RockCount", "_RockOpen", "_RockSeed" }, "_RockDirection"),
            new("_TownStrength", new[] { "_TownCount", "_TownRise", "_TownHeight", "_TownRoof", "_TownLit", "_TownSeed" }),
            new("_CanvasStrength", new[] { "_CanvasCount", "_CanvasReach" }, "_CanvasDirection"),
            new("_DrapeStrength", new[] { "_DrapeCount", "_DrapeOpen" }, "_DrapeDirection"),
            new("_ShelfStrength", new[] { "_ShelfCount", "_ShelfRise", "_ShelfTop", "_ShelfJars", "_ShelfSeed" }),
            new("_ArchStrength", new[] { "_ArchCount", "_ArchRise", "_ArchTiers", "_ArchHeight", "_ArchMirror" }),
            new("_SeaStrength", new[] { "_SeaHeight", "_SeaRise", "_SeaScale", "_SeaGlint" }, "_SeaDirection"),
            new("_CloudStrength", new[] { "_CloudHeight", "_CloudRise", "_CloudScale", "_CloudGlow" }, "_CloudDirection"),
            new("_WheelStrength", new[] { "_WheelCount", "_WheelSize", "_WheelFace", "_WheelSeed" }, "_WheelDirection"),
            new("_PageStrength", new[] { "_PageHeight", "_PageKind", "_PageCount", "_PageTall", "_PageWarm", "_PageSeed" }),
            new("_StandStrength", new[] { "_StandHeight", "_StandKind", "_StandCount", "_StandTall", "_StandFar", "_StandEven", "_StandFull", "_StandGlow", "_StandWarm", "_StandGround", "_StandLamps", "_StandSeed" }, "_StandDirection"),
            new("_PipeStrength", new[] { "_PipeRings", "_PipeStaves", "_PipeBond", "_PipeTwist", "_PipeRibs", "_PipeRough", "_PipeSeams", "_PipeLong", "_PipeWarm", "_PipeWater" }, "_PipeDirection"),
            new("_PaneStrength", new[] { "_PaneCount", "_PaneRise", "_PaneHeight", "_PaneWidth", "_PaneTall", "_PaneTiers", "_PaneShape", "_PaneBars", "_PanePaper", "_PaneCloth", "_PaneRoof" }),
            new("_GlobeStrength", new[] { "_GlobeSize", "_GlobeBands", "_GlobeStone", "_GlobeWarm", "_GlobeRing", "_GlobeCrown" }, "_GlobeDirection"),
            new("_GrassStrength", new[] { "_GrassCount", "_GrassRise", "_GrassHeight", "_GrassLean", "_GrassBloom", "_GrassSeed" }),
            // A glow with next to no shape, and what the dust takes away: mixed whatever else changes.
            new("_AmbientStrength", System.Array.Empty<string>()),
            new("_DustStrength", System.Array.Empty<string>()),
        };

        /// <summary>
        /// How far into a world's sky a camera is: 0 in open water, 1 once well inside. <paramref name="reach"/> is the
        /// furthest from the centre a sky may begin (half way to the next world), so two worlds never both claim it.
        /// </summary>
        public static float Arrival(float distance, float radius, float reach)
        {
            if (radius <= 0f) return 0f;
            float outer = Mathf.Min(radius * Begins, reach);
            return Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(outer, outer - radius * Length, distance));
        }

        /// <summary>The share of its brightness a feature laid differently keeps at <paramref name="arrival"/>: whole at both ends, none half way.</summary>
        public static float Light(float arrival) => Mathf.Abs(2f * Mathf.Clamp01(arrival) - 1f);

        /// <summary>Makes <paramref name="into"/> the sky at <paramref name="arrival"/> on the way from one to the other.
        /// Its colours are copied each time, so a colour set worn on the way is the one drawn.</summary>
        public static void Blend(Material into, Material from, Material to, float arrival)
        {
            var near = arrival < 0.5f ? from : to;
            if (into.shader != near.shader) into.shader = near.shader;
            // The keywords come with them: they say which scenery this sky's variant holds.
            into.CopyPropertiesFromMaterial(near);
            // A scene may author some other kind of sky: it changes half way, with nothing to dim.
            if (from.shader != to.shader) return;

            float light = Light(arrival);
            foreach (var feature in Features)
                into.SetFloat(feature.Strength, feature.LaidAlike(from, to)
                    ? Mathf.Lerp(from.GetFloat(feature.Strength), to.GetFloat(feature.Strength), arrival)
                    : near.GetFloat(feature.Strength) * light);
        }
    }
}
