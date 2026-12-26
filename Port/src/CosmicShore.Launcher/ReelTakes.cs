using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text.Json;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// REEL's takes: a request in the Reel layout asks Claude for two versions of one change, A and B, as live values
    /// (object, component, member, value) instead of file edits. The window sets take A's values on engine A and take
    /// B's on engine B through the control port's <c>set</c>, the person compares them side by side, and the one they
    /// keep is then written into the project's files as an ordinary turn. Neither puts the old values back.
    /// </summary>
    public static class ReelTakes
    {
        public sealed class Set
        {
            public string Obj = "", Comp = "", Member = "", Value = "";
            public string? Original;              // the value before the take, read with `get`
            public bool Ok;                       // the engine took it
        }

        public sealed class Take
        {
            public string Title = "", Why = "";
            public List<Set> Sets = new();
        }

        /// <summary>The words Claude gets for a Reel request; <paramref name="text"/> is the person's own.</summary>
        public static string Prompt(string text, int portA, int portB) =>
            "REEL: the person sees two copies of the game side by side, A (control port " + portA + ") and B (control port " + portB +
            "), on the same level, and wants two takes of one change to compare before anything is written. Their words: \"" + text.Trim() + "\"\n\n" +
            "Do not edit any file for this request. Find the live values that make the change: game_attach to port " + portA +
            ", then game_find and game_get (objects, their components, members). End your reply with ONE json block of exactly this shape:\n" +
            "```json\n{\"a\": {\"title\": \"short name\", \"why\": \"one line\", \"set\": [[\"OBJECT\", \"Component\", \"member\", \"value\"]]},\n" +
            " \"b\": {\"title\": \"...\", \"why\": \"...\", \"set\": [[\"OBJECT\", \"Component\", \"member\", \"value\"]]}}\n```\n" +
            "A and B must be worth comparing: two directions, or a gentle and a bold version. OBJECT is the name or path game_find shows; value is " +
            "written the way the control port's set reads it (numbers with a dot, vectors and colours as x,y,z). Amoebius sets take A on A and take B " +
            "on B; when the person keeps one, you will be asked to write it into the project's files.";

        /// <summary>The two takes from Claude's reply (its last json block, or the outermost braces); null when there are none.</summary>
        public static (Take A, Take B)? Parse(string reply)
        {
            if (string.IsNullOrWhiteSpace(reply)) return null;
            string body;
            int s = reply.LastIndexOf("```json", StringComparison.OrdinalIgnoreCase);
            if (s >= 0)
            {
                int e = reply.IndexOf("```", s + 7, StringComparison.Ordinal);
                body = e > s ? reply[(s + 7)..e] : reply[(s + 7)..];
            }
            else
            {
                s = reply.IndexOf('{');
                int e = reply.LastIndexOf('}');
                if (s < 0 || e <= s) return null;
                body = reply[s..(e + 1)];
            }
            try
            {
                using var doc = JsonDocument.Parse(body);
                var a = TakeOf(doc.RootElement, "a");
                var b = TakeOf(doc.RootElement, "b");
                return a != null && b != null && (a.Sets.Count > 0 || b.Sets.Count > 0) ? (a, b) : null;
            }
            catch (JsonException) { return null; }
        }

        static Take? TakeOf(JsonElement root, string key)
        {
            if (root.ValueKind != JsonValueKind.Object) return null;
            JsonElement t = default;
            bool found = false;
            foreach (var p in root.EnumerateObject())
                if (string.Equals(p.Name, key, StringComparison.OrdinalIgnoreCase)) { t = p.Value; found = true; break; }
            if (!found || t.ValueKind != JsonValueKind.Object) return null;
            var take = new Take
            {
                Title = Str(t, "title"),
                Why = Str(t, "why"),
            };
            if (t.TryGetProperty("set", out var sets) && sets.ValueKind == JsonValueKind.Array)
                foreach (var row in sets.EnumerateArray())
                {
                    if (row.ValueKind != JsonValueKind.Array || row.GetArrayLength() < 4) continue;
                    var cells = row.EnumerateArray().Select(Text).ToArray();
                    if (cells.Take(3).Any(c => c.Length == 0)) continue;
                    take.Sets.Add(new Set { Obj = cells[0], Comp = cells[1], Member = cells[2], Value = cells[3] });
                }
            return take;
        }

        static string Str(JsonElement o, string key) => o.TryGetProperty(key, out var v) ? Text(v) : "";

        static string Text(JsonElement v) => v.ValueKind switch
        {
            JsonValueKind.String => v.GetString() ?? "",
            JsonValueKind.Number => v.GetDouble().ToString("R", CultureInfo.InvariantCulture),
            JsonValueKind.True => "true",
            JsonValueKind.False => "false",
            JsonValueKind.Array => string.Join(",", v.EnumerateArray().Select(Text)),
            _ => "",
        };

        /// <summary>A control-port argument word: quoted when it holds a space.</summary>
        public static string Word(string s) => s.Contains(' ') ? "\"" + s + "\"" : s;

        /// <summary>The value in a <c>get</c> reply (<c>PATH Comp.member = VALUE</c>), or null.</summary>
        public static string? ValueOf(string getOutput)
        {
            var line = getOutput.Split('\n').Select(l => l.Trim()).FirstOrDefault(l => l.Contains(" = ", StringComparison.Ordinal));
            if (line == null) return null;
            string v = line[(line.IndexOf(" = ", StringComparison.Ordinal) + 3)..].Trim();
            return v.Length == 0 ? null : v;
        }
    }
}
