using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using CosmicShore.Content;
using CosmicShore.Data;
using CosmicShore.Engine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Player
{
    /// <summary>
    /// <c>--export-hulls DIR [--hulls Dolphin,Manta]</c>: every vessel as the Hangar shows it, written as one
    /// <c>DIR/&lt;Class&gt;.json</c> each, for pages that draw the fleet outside the engine (the Froglet Atlas's Vessels
    /// workbench). The hull comes from <see cref="VesselModelBuilder.TryBuildLive"/>, the builder the Hangar and the Toy Box
    /// use, on the prefab the game spawns, so it is the assembled ship with every triangle, Unity's normals and the
    /// materials it wears. Nothing is spawned, no scene loads and no window opens.
    ///
    /// <para>A file holds <c>b</c> (its box), <c>p</c> (positions, 16 bits an axis across that box), <c>n</c> (normals, 8
    /// bits an axis), <c>t</c> (triangles, 16 bits an index, or 32 when <c>wide</c>), <c>g</c> (material, first index,
    /// count) and <c>m</c> (each material's name, <c>_Color1</c> as <c>rim</c>, <c>_Color2</c> as <c>face</c>, both sRGB as the
    /// material stores them, and <c>_ColorMultiplier</c> as <c>k</c>; <c>domain</c> marks the slots the pilot's team
    /// colour replaces). Right-handed with +Y up and the nose at +Z: Unity's X is negated.</para>
    /// </summary>
    static class HullExport
    {
        /// <summary>Where to write; null when not exporting.</summary>
        public static string Dir;
        /// <summary>Only these classes (comma list); null for the fleet.</summary>
        public static string Only;

        const string Prefabs = "Assets/_SO_Assets/Vessel Prefab Container.asset";

        /// <summary>Runs after a content-only boot (<see cref="PlayerBoot.NoScene"/>). Returns the exit code.</summary>
        public static int Run()
        {
            var content = ContentRuntime.Current;
            string file = Path.Combine(content.Db.ProjectRoot, Prefabs);
            var fleet = content.Assets.Load<VesselPrefabContainer>(new ObjRef(11400000, content.Db.GuidOf(file), 2));
            if (!fleet) { Console.WriteLine($"[hulls] {Prefabs} did not load"); return 1; }
            Directory.CreateDirectory(Dir);
            var wanted = Only?.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            // Stands in for the team's ShipMaterial: a slot that wears it is a domain slot.
            var team = new Material((Shader)null) { name = "Domain" };
            int failed = 0, done = 0;
            foreach (var vessel in Enum.GetValues<VesselClassType>())
            {
                if (wanted != null && !wanted.Contains(vessel.ToString(), StringComparer.OrdinalIgnoreCase)) continue;
                if (!fleet.TryGetShipPrefab(vessel, out Transform prefab, reportMissing: false) || !prefab) continue;
                try
                {
                    if (!VesselModelBuilder.TryBuildLive(prefab, 0f, team, out var model)) { Console.WriteLine($"[hulls] {vessel}: no hull on {prefab.name}"); failed++; continue; }
                    var (tris, parts) = Write(vessel.ToString(), prefab.name, model, team);
                    CosmicShore.Engine.Object.Destroy(model);
                    Console.WriteLine($"[hulls] {vessel}: {tris} triangles in {parts} part(s)");
                    done++;
                }
                catch (Exception e) { Console.WriteLine($"[hulls] {vessel}: {e.GetType().Name}: {e.Message}"); failed++; }
            }
            Console.WriteLine($"[hulls] {done} written to {Dir}, {failed} failed");
            return failed > 0 || done == 0 ? 1 : 0;
        }

        static (int tris, int parts) Write(string name, string prefab, GameObject model, Material team)
        {
            var positions = new List<Vector3>();
            var normals = new List<Vector3>();
            var slots = new List<Material>();
            var bySlot = new List<List<int>>();
            int parts = 0;
            foreach (var mf in model.GetComponentsInChildren<MeshFilter>(true))
            {
                var mesh = mf.sharedMesh;
                var mr = mf.GetComponent<MeshRenderer>();
                if (!mesh || !mr) continue;
                parts++;
                var t = mf.transform;
                var s = t.lossyScale;
                bool mirrored = s.x * s.y * s.z < 0f;
                int first = positions.Count;
                var ns = mesh.normals;
                var vs = mesh.vertices;
                for (int i = 0; i < vs.Length; i++)
                {
                    var p = t.TransformPoint(vs[i]);
                    // A normal goes through the inverse scale, then the rotation.
                    var n = i < ns.Length ? t.rotation * new Vector3(ns[i].x / Safe(s.x), ns[i].y / Safe(s.y), ns[i].z / Safe(s.z)) : Vector3.up;
                    n = n.normalized;
                    positions.Add(new Vector3(-p.x, p.y, p.z));
                    normals.Add(new Vector3(-n.x, n.y, n.z));
                }
                var mats = mr.sharedMaterials;
                for (int sub = 0; sub < mesh.subMeshCount; sub++)
                {
                    var mat = mats[Math.Min(sub, mats.Length - 1)];
                    int slot = slots.IndexOf(mat);
                    if (slot < 0) { slot = slots.Count; slots.Add(mat); bySlot.Add(new List<int>()); }
                    var tri = mesh.GetTriangles(sub);
                    // Unity's front is clockwise and the page's is counter-clockwise; the X flip changes both axes and picture
                    // together, so an unmirrored part turns its order round and a mirrored one keeps it.
                    for (int i = 0; i + 2 < tri.Length; i += 3)
                    {
                        bySlot[slot].Add(first + tri[i]);
                        bySlot[slot].Add(first + tri[i + (mirrored ? 1 : 2)]);
                        bySlot[slot].Add(first + tri[i + (mirrored ? 2 : 1)]);
                    }
                }
            }

            var lo = positions[0];
            var hi = positions[0];
            foreach (var p in positions) { lo = Vector3.Min(lo, p); hi = Vector3.Max(hi, p); }
            var size = hi - lo;
            var pb = new byte[positions.Count * 6];
            var nb = new byte[positions.Count * 3];
            for (int i = 0; i < positions.Count; i++)
                for (int a = 0; a < 3; a++)
                {
                    ushort q = (ushort)Math.Round((positions[i][a] - lo[a]) / Safe(size[a]) * 65535f);
                    pb[i * 6 + a * 2] = (byte)q;
                    pb[i * 6 + a * 2 + 1] = (byte)(q >> 8);
                    nb[i * 3 + a] = (byte)(sbyte)Math.Round(Math.Clamp(normals[i][a], -1f, 1f) * 127f);
                }
            bool wide = positions.Count > 65535;
            using var index = new MemoryStream();
            using var w = new BinaryWriter(index);
            var groups = new List<int[]>();
            int at = 0;
            for (int k = 0; k < slots.Count; k++)
            {
                groups.Add(new[] { k, at, bySlot[k].Count });
                at += bySlot[k].Count;
                foreach (int i in bySlot[k]) if (wide) w.Write((uint)i); else w.Write((ushort)i);
            }
            w.Flush();
            var o = new Dictionary<string, object>
            {
                ["v"] = 1, ["vessel"] = name, ["prefab"] = prefab, ["tris"] = at / 3, ["parts"] = parts,
                ["b"] = new[] { Round(lo), Round(hi) },
                ["m"] = slots.Select(m => Look(m, m == team)).ToArray(), ["g"] = groups,
                ["p"] = Convert.ToBase64String(pb), ["n"] = Convert.ToBase64String(nb), ["t"] = Convert.ToBase64String(index.ToArray()),
            };
            if (wide) o["wide"] = true;
            File.WriteAllText(Path.Combine(Dir, name + ".json"), JsonSerializer.Serialize(o) + "\n");
            return (at / 3, parts);
        }

        static Dictionary<string, object> Look(Material m, bool domain)
        {
            var look = new Dictionary<string, object> { ["n"] = m ? m.name : "" };
            if (domain) { look["domain"] = true; return look; }
            if (!m || !m.HasProperty("_Color1") || !m.HasProperty("_Color2")) return look;   // the page falls back to the body
            look["rim"] = Rgb(m.GetColor("_Color1"));
            look["face"] = Rgb(m.GetColor("_Color2"));
            look["k"] = m.HasProperty("_ColorMultiplier") ? Math.Round(m.GetFloat("_ColorMultiplier"), 3) : 1;
            return look;
        }

        static double[] Rgb(Color c) => new[] { Math.Round(c.r, 4), Math.Round(c.g, 4), Math.Round(c.b, 4) };
        static double[] Round(Vector3 v) => new[] { Math.Round(v.x, 5), Math.Round(v.y, 5), Math.Round(v.z, 5) };
        static float Safe(float x) => Math.Abs(x) < 1e-8f ? 1f : x;
    }
}
