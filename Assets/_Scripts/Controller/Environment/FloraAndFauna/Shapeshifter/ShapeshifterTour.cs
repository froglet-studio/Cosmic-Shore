namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Where a resting shapeshifter drifts next: a TOUR of every body with its prism count (Garrett, 2026-12-13, item
    /// 21: "trim down the fauna into just the right number of prisms and know that it will morph and spend some time
    /// with each of the different fauna with the same prism count ... because we don't know what will go extinct").
    /// The target is the body of its count it has been longest away from (never is longest), among those it can reach;
    /// the step is the first change on the fewest-changes way there along the library's same-count lines, walked either
    /// way (a turning line is a straight walk between two genomes, so it is the same body read backwards, and takes the
    /// same least seconds). So a shapeshifter held at a count visits every body of it in turn and keeps doing so. A body
    /// no line reaches is visited by a direct change, so no count leaves one out. Pure C# (the harness holds it).
    /// </summary>
    public static class ShapeshifterTour
    {
        static ShapeshifterLibrary s_for;
        static System.Collections.Generic.List<(int to, float seconds)>[] s_lines;

        /// <summary>Every same-count line of every body, both ways (built once per library).</summary>
        static System.Collections.Generic.List<(int to, float seconds)>[] Lines(ShapeshifterLibrary lib)
        {
            if (s_for == lib) return s_lines;
            var forms = lib.Forms;
            var lines = new System.Collections.Generic.List<(int, float)>[forms.Length];
            for (int i = 0; i < forms.Length; i++) lines[i] = new();
            for (int u = 0; u < forms.Length; u++)
            {
                var side = forms[u].Side;
                for (int k = 0; k < side.Length; k++)
                {
                    int v = side[k];
                    if (v < 0 || v >= forms.Length || v == u || forms[v].PrismCount != forms[u].PrismCount) continue;
                    float sec = forms[u].SideSeconds[k];
                    if (!lines[u].Exists(l => l.Item1 == v)) lines[u].Add((v, sec));
                    if (!lines[v].Exists(l => l.Item1 == u)) lines[v].Add((u, sec));
                }
            }
            s_lines = lines;
            s_for = lib;
            return lines;
        }

        /// <summary>
        /// The next body to change to from <paramref name="at"/>, or -1 when its count has no other body.
        /// <paramref name="lastSeen"/> holds, per form, when it last rested there (any value below every real time,
        /// e.g. float.NegativeInfinity, for never). <paramref name="queue"/> and <paramref name="from"/> are scratch of
        /// at least the library's form count. <paramref name="seconds"/> is the line's least seconds (0 for a direct change).
        /// </summary>
        public static int Next(ShapeshifterLibrary lib, int at, float[] lastSeen, int[] queue, int[] from, out float seconds)
        {
            seconds = 0f;
            var forms = lib.Forms;
            int count = forms[at].PrismCount;

            // the oldest body of the count (ties: the lower index, so a tour is the same every time)
            int target = -1;
            for (int i = 0; i < forms.Length; i++)
            {
                if (i == at || forms[i].IsPart || forms[i].PrismCount != count) continue;
                if (target < 0 || lastSeen[i] < lastSeen[target]) target = i;
            }
            if (target < 0) return -1;

            // fewest changes there along same-count lines, either way (breadth first)
            var lines = Lines(lib);
            for (int i = 0; i < forms.Length; i++) from[i] = -2;
            int head = 0, tail = 0;
            queue[tail++] = at;
            from[at] = -1;
            while (head < tail && from[target] == -2)
            {
                int u = queue[head++];
                var out_ = lines[u];
                for (int k = 0; k < out_.Count; k++)
                {
                    int v = out_[k].to;
                    if (from[v] != -2) continue;
                    from[v] = u;
                    queue[tail++] = v;
                }
            }
            if (from[target] == -2) return target;      // no line reaches it: a direct change

            int step = target;
            while (from[step] != at) step = from[step];
            var mine = lines[at];
            for (int k = 0; k < mine.Count; k++)
                if (mine[k].to == step) { seconds = mine[k].seconds; break; }
            return step;
        }
    }
}
