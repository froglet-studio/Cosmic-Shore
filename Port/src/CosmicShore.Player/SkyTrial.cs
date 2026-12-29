using System;
using System.Globalization;
using CosmicShore.Engine;

namespace CosmicShore.Player
{
    /// <summary>
    /// A sky tried on: the control command <c>sky _Name=value ...</c> draws a copy of the game's own sky with those numbers
    /// changed, so a new cell sky is judged in the real game before it is an asset. Each call starts again from the game's own.
    /// </summary>
    static class SkyTrial
    {
        static Material s_own, s_trial;

        public static void Apply(string arg)
        {
            // The game may have changed its own sky since the last trial (another cell, another scene).
            if (RenderSettings.skybox != s_trial) s_own = RenderSettings.skybox;
            if (s_own == null) { Console.WriteLine("[sky] the scene draws none"); return; }
            RenderSettings.skybox = s_own;
            var parts = arg.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length == 0) { Console.WriteLine($"[sky] {s_own.name}"); return; }

            s_trial = new Material(s_own) { name = "Sky trial" };
            foreach (var part in parts)
            {
                int eq = part.IndexOf('=');
                string name = eq > 0 ? part[..eq] : part;
                if (eq <= 0 || !s_trial.HasProperty(name)) { Console.WriteLine($"[sky] no number '{part}' in {s_own.name}"); return; }
                var v = Array.ConvertAll(part[(eq + 1)..].Split(','), x => float.Parse(x, CultureInfo.InvariantCulture));
                if (v.Length == 1) s_trial.SetFloat(name, v[0]);
                else s_trial.SetVector(name, new Vector4(v[0], v[1], v.Length > 2 ? v[2] : 0f, v.Length > 3 ? v[3] : 0f));
            }
            RenderSettings.skybox = s_trial;
            Console.WriteLine($"[sky] {parts.Length} numbers changed in {s_own.name}");
        }
    }
}
