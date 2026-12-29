// Drop-in for a shoot worktree (Assets/_Scripts/Editor/Trailer/), beside TrailerShoot.cs. Not compiled from here.
// Gives the director three look verbs the footage loop's look levers need, all play-mode only and all undone by `look reset`:
//   colorset ID|reset          wear a catalog colour set for the shoot (ThemeManager.PreviewColorSet: shown, never saved,
//                              so the player's pick and PlayerPrefs stay as they were; locked sets are shown too)
//   sky PROP VALUE|reset       set one HyperSeaSkybox property on a copy of the sky (floats, or r,g,b[,a] colours);
//                              the sky asset is never touched
//   lens dof FOCUS APERTURE FOCAL | lens grade EXPOSURE CONTRAST SATURATION | lens vignette AMOUNT | lens bloom AMOUNT | lens off
//                              a global post volume above every scene volume, built in memory
// Wiring in TrailerShoot.cs (the director's switch):
//   case "colorset": Log(TrailerShootLook.ColorSet(w[1])); return null;
//   case "sky": Log(TrailerShootLook.Sky(w[1], w.Length > 2 ? w[2] : null)); return null;
//   case "lens": Log(TrailerShootLook.Lens(w.Skip(1).ToArray())); return null;
//   case "timescale": Log(TrailerShootLook.TimeScale(w[1])); return null;   // 0 freezes the game, the camera still renders
//   case "look": Log(TrailerShootLook.Reset()); return null;          // "look reset"
// With timescale 0 use `wait FRAMES`, never `sec`: scaled seconds never pass.
// and call TrailerShootLook.Reset() at the top of BackToMenu() only if a script wants every take clean (scripts say it).
using System.Globalization;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace CosmicShore.Editor.Trailer
{
    public static class TrailerShootLook
    {
        static Material s_skyAuthored, s_skyCopy;
        static GameObject s_volumeGo;
        static VolumeProfile s_profile;

        static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);

        public static string ColorSet(string id)
        {
            var tm = ThemeManager.Instance;
            if (!tm || !ThemeManager.Data) return "colorset: no ThemeManager up";
            if (id == "reset") return "colorset reset -> " + (tm.PreviewColorSet(tm.Equipped) ? tm.Equipped.name : "failed");
            var catalog = ThemeManager.Data.Catalog;
            var entry = catalog ? catalog.Get(catalog.IndexOfId(id)) : null;
            if (entry == null || !entry.colorSet) return $"colorset: '{id}' is not in the catalog";
            return $"colorset {id} -> " + (tm.PreviewColorSet(entry.colorSet) ? entry.colorSet.name : "failed");
        }

        public static string Sky(string prop, string value)
        {
            if (prop == "reset")
            {
                if (s_skyAuthored) RenderSettings.skybox = s_skyAuthored;
                if (s_skyCopy) Object.Destroy(s_skyCopy);
                s_skyAuthored = s_skyCopy = null;
                DynamicGI.UpdateEnvironment();
                return "sky reset";
            }
            var sky = RenderSettings.skybox;
            if (!sky) return "sky: no skybox";
            if (sky != s_skyCopy)
            {
                s_skyAuthored = sky;
                s_skyCopy = new Material(sky) { name = sky.name + " (shoot)" };
                RenderSettings.skybox = s_skyCopy;
            }
            if (!s_skyCopy.HasProperty(prop)) return $"sky: {sky.shader.name} has no {prop}";
            var parts = value.Split(',');
            if (parts.Length >= 3)
                s_skyCopy.SetColor(prop, new Color(F(parts[0]), F(parts[1]), F(parts[2]), parts.Length > 3 ? F(parts[3]) : 1f));
            else s_skyCopy.SetFloat(prop, F(value));
            DynamicGI.UpdateEnvironment();
            return $"sky {prop} = {value}";
        }

        static T Override<T>() where T : VolumeComponent
        {
            if (!s_volumeGo)
            {
                s_volumeGo = new GameObject("TrailerShootLook Volume") { hideFlags = HideFlags.DontSave };
                Object.DontDestroyOnLoad(s_volumeGo);
                var v = s_volumeGo.AddComponent<Volume>();
                v.isGlobal = true;
                v.priority = 1000f;
                s_profile = ScriptableObject.CreateInstance<VolumeProfile>();
                v.sharedProfile = s_profile;
            }
            if (!s_profile.TryGet<T>(out var c)) c = s_profile.Add<T>(true);
            c.active = true;
            return c;
        }

        public static string Lens(string[] a)
        {
            if (a.Length == 0) return "lens: dof|grade|vignette|bloom|off";
            switch (a[0])
            {
                case "dof":
                {
                    var d = Override<DepthOfField>();
                    d.mode.Override(DepthOfFieldMode.Bokeh);
                    d.focusDistance.Override(F(a[1]));
                    d.aperture.Override(F(a[2]));
                    d.focalLength.Override(a.Length > 3 ? F(a[3]) : 50f);
                    return $"lens dof focus {a[1]} f/{a[2]}";
                }
                case "grade":
                {
                    var g = Override<ColorAdjustments>();
                    g.postExposure.Override(F(a[1]));
                    g.contrast.Override(F(a[2]));
                    g.saturation.Override(F(a[3]));
                    return $"lens grade exp {a[1]} con {a[2]} sat {a[3]}";
                }
                case "vignette":
                    Override<Vignette>().intensity.Override(F(a[1]));
                    return $"lens vignette {a[1]}";
                case "bloom":
                    Override<Bloom>().intensity.Override(F(a[1]));
                    return $"lens bloom {a[1]}";
                case "off":
                    if (s_volumeGo) Object.Destroy(s_volumeGo);
                    if (s_profile) Object.Destroy(s_profile);
                    s_volumeGo = null; s_profile = null;
                    return "lens off";
            }
            return $"lens: unknown '{a[0]}'";
        }

        public static string TimeScale(string v)
        {
            Time.timeScale = Mathf.Max(0f, F(v));
            return $"timescale {Time.timeScale}";
        }

        public static string Reset() => string.Join("; ", Lens(new[] { "off" }), Sky("reset", null), ColorSet("reset"), TimeScale("1"));
    }
}
