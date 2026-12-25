using System;
using System.Collections.Generic;
using System.Text;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What every crystal of a Big, Giant or Kaiju colony is made of, and which colony a swarm of crystals can become
    /// (Garrett, 2026-12-13, shapeshifter decision sheet items 5 and 12: "only one form for large, giant, and Kaiju
    /// fauna ... multidomain and multielement ... merger require the larger form as a subset of the swarm. and splits
    /// only form into what they can"; "swarms converge before merging ... so the form they converge to has a
    /// connection to the form they merge to").
    ///
    /// <para>A crystal is a TOKEN: one of 16 (element x domain), index <c>(element - 1) * 4 + (domain - 1)</c> with
    /// the game's <c>Element</c> 1..4 (Charge, Mass, Space, Time) and <c>Domains</c> 1..4 (Jade, Ruby, Blue, Gold).
    /// Each station of each colony carries one (ShapeshifterRecipes.bytes, written by unity_export.py from the lab's
    /// <c>ladder/recipes.py</c>). A swarm holding token counts <c>have</c> CONVERGES to the colony and crystal count
    /// whose recipe is a subset of <c>have</c>: the largest count wins, then the recipe whose element and domain
    /// shares are nearest the swarm's, then the library's order. A SPLIT takes forms out of the members the same way,
    /// largest first, and what is left over goes free.</para>
    ///
    /// <para>Pure C# (no Unity type): the harness holds it to recipes.py case by case.</para>
    /// </summary>
    public sealed class ShapeshifterRecipes
    {
        public const int Tokens = 16;

        /// <summary>Token index of an element (1..4) and a domain (1..4); -1 when either is out of range.</summary>
        public static int Token(int element, int domain) =>
            element >= 1 && element <= 4 && domain >= 1 && domain <= 4 ? (element - 1) * 4 + (domain - 1) : -1;

        public static int ElementOf(int token) => token / 4 + 1;
        public static int DomainOf(int token) => token % 4 + 1;

        readonly ShapeshifterLibrary _lib;

        /// <summary>Per colony (library order), per station id (Station.Id): its token, -1 when the table has none.</summary>
        public int[][] StationTokens { get; }

        // per colony, per crystal count from its HurtTo to its Hi: the recipe's token counts, and its parts' prisms
        readonly int[][][] _recipes;
        readonly int[][] _prisms;
        readonly bool[] _buds;

        ShapeshifterRecipes(ShapeshifterLibrary lib, int[][] stationTokens, bool[] buds)
        {
            _lib = lib;
            _buds = buds;
            StationTokens = stationTokens;
            _recipes = new int[lib.Colonies.Length][][];
            _prisms = new int[lib.Colonies.Length][];
            for (int ci = 0; ci < lib.Colonies.Length; ci++)
            {
                var col = lib.Colonies[ci];
                _recipes[ci] = new int[col.Hi - col.HurtTo + 1][];
                _prisms[ci] = new int[col.Hi - col.HurtTo + 1];
                for (int c = col.HurtTo; c <= col.Hi; c++)
                {
                    var counts = new int[Tokens];
                    int prisms = 0;
                    foreach (int r in col.Layout(c))
                    {
                        int t = TokenOfRecord(ci, r);
                        if (t >= 0) counts[t]++;
                        prisms += lib.Forms[col.Records[r].Form].PrismCount;
                    }
                    _recipes[ci][c - col.HurtTo] = counts;
                    _prisms[ci][c - col.HurtTo] = prisms;
                }
            }
        }

        /// <summary>The token of station record <paramref name="record"/> of colony <paramref name="colony"/>.</summary>
        public int TokenOfRecord(int colony, int record)
        {
            int id = _lib.Colonies[colony].Records[record].Id;
            var row = StationTokens[colony];
            return row != null && id >= 0 && id < row.Length ? row[id] : -1;
        }

        /// <summary>The recipe of a colony at a crystal count (token counts). Null outside its counts.</summary>
        public int[] Recipe(int colony, int crystals)
        {
            var col = _lib.Colonies[colony];
            return crystals < col.HurtTo || crystals > col.Hi ? null : _recipes[colony][crystals - col.HurtTo];
        }

        /// <summary>The prisms of a colony's parts at a crystal count (what its members are born with); 0 outside its counts.</summary>
        public int Prisms(int colony, int crystals)
        {
            var col = _lib.Colonies[colony];
            return crystals < col.HurtTo || crystals > col.Hi ? 0 : _prisms[colony][crystals - col.HurtTo];
        }

        /// <summary>
        /// The skeleton a merge sheds (DRAFT, behind ShapeshifterFauna.shedSkeletonOnMerge; transitions study rec 2, on
        /// Garrett's rule of 2026-12-18: "if the prism count or the crystal count match a new form then the other can be
        /// shed or grown to fill in"). The bodies taken bring <paramref name="prisms"/>[0..count), nearest first; the
        /// form seats <paramref name="formPrisms"/>. What they bring over that is left in the cell as a skeleton instead
        /// of vanishing: taken from the farthest body first, each body giving at most what it has.
        /// <paramref name="shed"/>[i] gets body i's share. Returns the prisms shed (0 when they bring no more than the
        /// form seats: then the colony grows the rest by eating). Bodies keep prisms + shed conserved exactly:
        /// sum(prisms) == formPrisms + returned, whenever the return is positive (harness bar B28).
        /// </summary>
        public static int ShedPlan(int formPrisms, int count, int[] prisms, int[] shed)
        {
            int have = 0;
            for (int i = 0; i < count; i++) { have += prisms[i]; shed[i] = 0; }
            int over = have - Math.Max(0, formPrisms);
            if (over <= 0) return 0;
            int left = over;
            for (int i = count - 1; i >= 0 && left > 0; i--)
            {
                int s = Math.Min(Math.Max(0, prisms[i]), left);
                shed[i] = s;
                left -= s;
            }
            return over - left;
        }

        /// <summary>Read the table against the library it was written with. Throws FormatException when it does not fit.</summary>
        public static ShapeshifterRecipes Parse(string text, ShapeshifterLibrary lib)
        {
            if (lib == null) throw new FormatException("no library");
            var lines = text.Replace("\r", "").Split('\n');
            if (lines.Length == 0 || lines[0].Trim() != "SSR1") throw new FormatException("not a recipe table (SSR1)");
            var tokens = new int[lib.Colonies.Length][];
            var buds = new bool[lib.Colonies.Length];
            for (int li = 1; li < lines.Length; li++)
            {
                var line = lines[li].Trim();
                if (line.Length == 0) continue;
                var cells = line.Split(' ');
                if (cells[0] == "@buds")
                {
                    // "@buds <colony>": it reproduces by budding daughters (the Volvox)
                    int bi = cells.Length == 2 ? lib.FindColony(cells[1]) : -1;
                    if (bi >= 0) buds[bi] = true;
                    continue;
                }
                if (cells.Length < 2) throw new FormatException($"line {li + 1}: too short");
                int ci = lib.FindColony(cells[0]);
                if (ci < 0) continue;                       // a colony the library does not hold
                if (!int.TryParse(cells[1], out int n) || cells.Length != n + 2) throw new FormatException($"line {li + 1}: {cells[0]} names {cells[1]} stations");
                var row = new int[n];
                for (int i = 0; i < n; i++)
                {
                    var cell = cells[i + 2];
                    int t = cell.Length == 2 ? Token(cell[0] - '0', cell[1] - '0') : -1;
                    if (t < 0) throw new FormatException($"line {li + 1}: '{cell}' is not a token");
                    row[i] = t;
                }
                tokens[ci] = row;
            }
            for (int ci = 0; ci < tokens.Length; ci++)
                if (tokens[ci] == null) throw new FormatException($"colony {lib.Colonies[ci].Key} has no recipe");
            return new ShapeshifterRecipes(lib, tokens, buds);
        }

        public static ShapeshifterRecipes Parse(byte[] bytes, ShapeshifterLibrary lib) => Parse(Encoding.UTF8.GetString(bytes), lib);

        /// <summary>True when the colony has a recipe at that count.</summary>
        public bool Has(int colony, int crystals) => Recipe(colony, crystals) != null;

        /// <summary>True for a colony that reproduces by budding daughters (the Volvox): the table's "@buds" line.</summary>
        public bool BudsDaughters(int colony) => _buds != null && colony >= 0 && colony < _buds.Length && _buds[colony];

        /// <summary>True when <paramref name="have"/> holds the colony's recipe at that count (false outside its counts).</summary>
        public bool Holds(int colony, int crystals, int[] have)
        {
            var need = Recipe(colony, crystals);
            return need != null && Subset(need, have);
        }

        static bool Subset(int[] need, int[] have)
        {
            for (int t = 0; t < Tokens; t++)
                if (have[t] < need[t]) return false;
            return true;
        }

        /// <summary>How unlike two token counts are: the L1 distance of their element shares plus their domain shares
        /// (recipes.distance).</summary>
        public static double Distance(int[] a, int[] b)
        {
            double na = 0, nb = 0;
            for (int t = 0; t < Tokens; t++) { na += a[t]; nb += b[t]; }
            if (na <= 0) na = 1;
            if (nb <= 0) nb = 1;
            double d = 0;
            for (int e = 0; e < 4; e++)
            {
                double sa = 0, sb = 0;
                for (int k = 0; k < 4; k++) { sa += a[e * 4 + k]; sb += b[e * 4 + k]; }
                d += Math.Abs(sa / na - sb / nb);
            }
            for (int k = 0; k < 4; k++)
            {
                double sa = 0, sb = 0;
                for (int e = 0; e < 4; e++) { sa += a[e * 4 + k]; sb += b[e * 4 + k]; }
                d += Math.Abs(sa / na - sb / nb);
            }
            return d;
        }

        /// <summary>How a crowd becomes a colony (<see cref="Choose"/>).</summary>
        public enum Route { None = 0, Crystals = 1, Prisms = 2 }

        readonly int[] _have = new int[Tokens], _need = new int[Tokens];
        readonly List<int> _try = new(), _best = new();
        readonly HashSet<int> _in = new();

        static bool TooFew(int colony, int tier, int bodies, int leastBigBodies, int[] leastBodiesOf) =>
            (tier == 1 && bodies < leastBigBodies)
            || (leastBodiesOf != null && colony < leastBodiesOf.Length && bodies < leastBodiesOf[colony]);

        /// <summary>
        /// The colony a CROWD becomes, and who of it (Garrett, 2026-12-18, "yes" to recommendation 4 of the
        /// transitions study: the crowd picks the form whose prisms fit best; his rule the same day: "if the prism
        /// count or the crystal count match a new form then the other can be shed or grown to fill in"). The crowd is
        /// bodies nearest first: body i holds its heart <paramref name="token"/>[i], <paramref name="prisms"/>[i]
        /// prisms and the crystals it minted, <paramref name="minted"/>[i].
        /// <list type="number">
        /// <item>Crystal route: every (colony, count) whose recipe is a subset of the crowd's crystals. The recipe is
        /// spent nearest first (<see cref="Converge"/>'s holders), then fillers join (bodies holding none of it, nearest
        /// first, each only if it brings the taken prisms nearer the form's). Cost: |form prisms - taken prisms|.</item>
        /// <item>Prism route: every (colony, count) that some bodies, nearest first, skipping any that would overshoot,
        /// make exactly in prisms. Cost: |crystals the whole crowd holds - count| x (form prisms / count).</item>
        /// </list>
        /// The lowest cost wins; a crystal route breaks a tie toward the larger count, a prism route must be cheaper.
        /// <paramref name="taken"/> gets the indices of the bodies it takes, in the order taken. Twin of the transition
        /// model's merge (Tools/Build/fauna_kit/shapeshifter/transitions/choose_reference.py; harness bar B25).
        /// <paramref name="leastBigBodies"/>: a Big colony is no choice for fewer bodies than this (Garrett, 2026-12-18:
        /// "Wait for about 6 bodies" - two or three bodies cannot draw the animal they mimic); 0 = no floor, the model's.
        /// <paramref name="leastBodiesOf"/>: per colony index, a floor of its own that also binds when larger (null = none):
        /// the spiky Big forms whose spines only read with 10 or more smaller bodies (thin-spined swarm study, round 3).
        /// </summary>
        public Route Choose(int count, int[] token, int[] prisms, int[][] minted, List<int> taken, out int colony, out int crystals,
                            int tierMask = 7, int leastBigBodies = 0, int[] leastBodiesOf = null)
        {
            colony = -1;
            crystals = 0;
            taken.Clear();
            _best.Clear();
            Array.Clear(_have, 0, Tokens);
            for (int i = 0; i < count; i++)
            {
                if (token[i] >= 0) _have[token[i]]++;
                var m = minted[i];
                if (m != null) for (int j = 0; j < m.Length; j++) if (m[j] >= 0) _have[m[j]]++;
            }
            int n = 0;
            for (int t = 0; t < Tokens; t++) n += _have[t];

            double bestCost = double.PositiveInfinity;
            var route = Route.None;
            for (int ci = 0; ci < _lib.Colonies.Length; ci++)
            {
                var col = _lib.Colonies[ci];
                if ((tierMask & (1 << (col.Tier - 1))) == 0 || n < col.Lo) continue;
                for (int c = col.Lo; c <= Math.Min(col.Hi, n); c++)
                {
                    var need = _recipes[ci][c - col.HurtTo];
                    if (!Subset(need, _have)) continue;
                    int target = _prisms[ci][c - col.HurtTo];
                    int took = SpendAndRecruit(count, token, prisms, minted, need, target, _try);
                    if (TooFew(ci, col.Tier, _try.Count, leastBigBodies, leastBodiesOf)) continue;
                    double cost = Math.Abs(target - took);
                    if (route == Route.None || cost < bestCost || (cost == bestCost && c > crystals))
                    {
                        route = Route.Crystals; bestCost = cost; colony = ci; crystals = c;
                        _best.Clear(); _best.AddRange(_try);
                    }
                }
            }
            for (int ci = 0; ci < _lib.Colonies.Length; ci++)
            {
                var col = _lib.Colonies[ci];
                if ((tierMask & (1 << (col.Tier - 1))) == 0) continue;
                for (int c = col.Lo; c <= col.Hi; c++)
                {
                    int target = _prisms[ci][c - col.HurtTo];
                    if (!Prefix(count, prisms, target, _try) || TooFew(ci, col.Tier, _try.Count, leastBigBodies, leastBodiesOf)) continue;
                    double cost = Math.Abs(n - c) * ((double)target / c);
                    if (route == Route.None || cost < bestCost)
                    {
                        route = Route.Prisms; bestCost = cost; colony = ci; crystals = c;
                        _best.Clear(); _best.AddRange(_try);
                    }
                }
            }
            taken.AddRange(_best);
            return route;
        }

        // the recipe's holders nearest first (a body is taken when its heart or a crystal it minted is still owed), then
        // fillers nearest first while each brings the taken prisms nearer the target; the taken prisms
        int SpendAndRecruit(int count, int[] token, int[] prisms, int[][] minted, int[] need, int target, List<int> into)
        {
            into.Clear();
            _in.Clear();
            Array.Copy(need, _need, Tokens);
            int owed = 0, sum = 0;
            for (int t = 0; t < Tokens; t++) owed += _need[t];
            for (int i = 0; i < count && owed > 0; i++)
            {
                bool used = false;
                if (token[i] >= 0 && _need[token[i]] > 0) { _need[token[i]]--; owed--; used = true; }
                var m = minted[i];
                if (m != null)
                    for (int j = 0; j < m.Length; j++)
                        if (m[j] >= 0 && _need[m[j]] > 0) { _need[m[j]]--; owed--; used = true; }
                if (used) { into.Add(i); _in.Add(i); sum += prisms[i]; }
            }
            for (int i = 0; i < count; i++)
            {
                if (_in.Contains(i)) continue;
                if (Math.Abs(target - (sum + prisms[i])) < Math.Abs(target - sum)) { into.Add(i); _in.Add(i); sum += prisms[i]; }
            }
            return sum;
        }

        // the bodies, nearest first, skipping any that would overshoot, until they make the target exactly
        static bool Prefix(int count, int[] prisms, int target, List<int> into)
        {
            into.Clear();
            int sum = 0;
            for (int i = 0; i < count; i++)
            {
                if (sum + prisms[i] > target) continue;
                sum += prisms[i];
                into.Add(i);
                if (sum == target) return true;
            }
            into.Clear();
            return false;
        }

        /// <summary>
        /// The colony a swarm holding <paramref name="have"/> converges to, and at how many crystals; false when no
        /// colony's recipe at its bracket floor is a subset. <paramref name="tierMask"/>: bit (tier - 1) allows a tier
        /// (1 Big, 2 Giant, 4 Kaiju; 7 all). <paramref name="leastCrystals"/>: a count it must at least reach (a colony
        /// that grows asks for more than it has).
        /// </summary>
        public bool Converge(int[] have, out int colony, out int crystals, int tierMask = 7, int leastCrystals = 0)
        {
            colony = -1;
            crystals = 0;
            int n = 0;
            for (int t = 0; t < Tokens; t++) n += have[t];
            double bestDistance = 0;
            for (int ci = 0; ci < _lib.Colonies.Length; ci++)
            {
                var col = _lib.Colonies[ci];
                if ((tierMask & (1 << (col.Tier - 1))) == 0 || n < col.Lo) continue;
                int floor = Math.Max(col.Lo, leastCrystals);
                for (int c = Math.Min(col.Hi, n); c >= floor; c--)
                {
                    var need = _recipes[ci][c - col.HurtTo];
                    if (!Subset(need, have)) continue;
                    double d = Distance(need, have);
                    // larger first, then nearer; the library's order (sorted keys) settles the rest, as the lab's does
                    if (c > crystals || (c == crystals && d < bestDistance - 1e-12))
                    {
                        colony = ci;
                        crystals = c;
                        bestDistance = d;
                    }
                    break;                          // recipes nest: the first count that fits from the top is the largest
                }
            }
            return colony >= 0;
        }

        /// <summary>Split <paramref name="members"/> into the colonies they can make, largest first (into
        /// <paramref name="made"/> as (colony, crystals)); <paramref name="members"/> is left holding what goes free.</summary>
        public void Split(int[] members, List<(int colony, int crystals)> made, int tierMask = 7)
        {
            made.Clear();
            while (Converge(members, out int ci, out int c, tierMask))
            {
                var need = _recipes[ci][c - _lib.Colonies[ci].HurtTo];
                for (int t = 0; t < Tokens; t++) members[t] -= need[t];
                made.Add((ci, c));
            }
        }
    }
}
