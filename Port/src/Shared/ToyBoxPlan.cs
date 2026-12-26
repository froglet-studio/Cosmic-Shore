using System;
using System.Collections.Generic;
using System.Globalization;

namespace Amoebius
{
    /// <summary>
    /// What the control port's <c>toybox QUERY</c> asks for, as plain data: <c>vessel=Squirrel&amp;time=5&amp;cell=Yggdra
    /// &amp;life=Clawfish%3ATime&amp;toy=wander%3Aark</c>. It is the part of an <c>amoebius://toybox?</c> link after the
    /// question mark (the Froglet Atlas's workbenches write it), so its text comes from a link anyone could have written:
    /// every key is known, a value is a short plain name, and nothing here acts. The names are looked up among the
    /// game's own options by the player (ToyBoxRun).
    /// </summary>
    internal sealed class ToyBoxPlan
    {
        public const int MaxLength = 400, MaxValue = 60, TopLevel = 15;
        public static readonly string[] Elements = { "Charge", "Mass", "Space", "Time" };

        /// <summary>The vessel's class name; empty leaves the one being flown.</summary>
        public string Vessel = "";
        /// <summary>The petals held in each element, 0 to 15. An element the link leaves out is 0.</summary>
        public readonly Dictionary<string, int> Levels = new(StringComparer.Ordinal) { ["Charge"] = 0, ["Mass"] = 0, ["Space"] = 0, ["Time"] = 0 };
        /// <summary>Jade, Ruby, Gold or Blue; a link that names none means Jade, which is where the menu starts.</summary>
        public string Domain = "Jade";
        public string Cell = "";
        /// <summary>A creature or a plant by its species name, and the element form to release (empty: the first it has).</summary>
        public string Life = "", LifeElement = "";
        public enum Toys { None, Wander, WanderArk, Painting }
        public Toys Toy = Toys.None;
        public string Painting = "";

        /// <summary>Reads a query; null with a reason a person can read when any part of it is not understood.</summary>
        public static ToyBoxPlan Parse(string query, out string error)
        {
            error = null;
            var plan = new ToyBoxPlan();
            query = (query ?? "").Trim().TrimStart('?');
            if (query.Length > MaxLength) { error = "the link is too long"; return null; }
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var part in query.Split('&', StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = part.IndexOf('=');
                if (eq <= 0) { error = $"'{Printable(part)}' is not key=value"; return null; }
                string key = part[..eq].ToLowerInvariant(), value = Uri.UnescapeDataString(part[(eq + 1)..].Replace('+', ' ')).Trim();
                if (!seen.Add(key)) { error = $"'{Printable(key)}' is given twice"; return null; }
                if (!NameOk(value)) { error = $"'{Printable(key)}' has a value that is not a plain name"; return null; }
                switch (key)
                {
                    case "vessel": plan.Vessel = value; break;
                    case "domain": plan.Domain = value; break;
                    case "cell": plan.Cell = value; break;
                    case "charge": case "mass": case "space": case "time":
                        if (!int.TryParse(value, NumberStyles.None, CultureInfo.InvariantCulture, out int level) || level > TopLevel)
                        { error = $"{key} is a level from 0 to {TopLevel}"; return null; }
                        plan.Levels[Element(key)] = level;
                        break;
                    case "life":
                    {
                        int colon = value.LastIndexOf(':');
                        plan.Life = (colon < 0 ? value : value[..colon]).Trim();
                        plan.LifeElement = colon < 0 ? "" : Element(value[(colon + 1)..].Trim());
                        if (plan.Life.Length == 0 || plan.LifeElement == null) { error = "life is NAME or NAME:ELEMENT"; return null; }
                        break;
                    }
                    case "toy":
                        if (value.Equals("wander", StringComparison.OrdinalIgnoreCase)) plan.Toy = Toys.Wander;
                        else if (value.Equals("wander:ark", StringComparison.OrdinalIgnoreCase)) plan.Toy = Toys.WanderArk;
                        else if (value.StartsWith("painting:", StringComparison.OrdinalIgnoreCase) && value.Length > "painting:".Length)
                        { plan.Toy = Toys.Painting; plan.Painting = value["painting:".Length..].Trim(); }
                        else { error = "toy is wander, wander:ark or painting:ID"; return null; }
                        break;
                    default: error = $"the Toy Box has no '{Printable(key)}'"; return null;
                }
            }
            return plan;
        }

        /// <summary>The element's own name whatever the case; null when it is not one of the four.</summary>
        static string Element(string text) => Array.Find(Elements, e => e.Equals(text, StringComparison.OrdinalIgnoreCase));

        /// <summary>A name as the game writes one: letters, digits, spaces and a little punctuation, 1 to 60 characters.</summary>
        static bool NameOk(string value)
        {
            if (value.Length is 0 or > MaxValue) return false;
            foreach (char c in value) if (!char.IsLetterOrDigit(c) && " _-'.,&:!()".IndexOf(c) < 0) return false;
            return true;
        }

        /// <summary>Text from the link that is safe to print in a message: its plain characters, cut short.</summary>
        static string Printable(string text)
        {
            var kept = new System.Text.StringBuilder();
            foreach (char c in text) if (kept.Length < 24 && (char.IsAsciiLetterOrDigit(c) || c is '-' or '_' or ' ')) kept.Append(c);
            return kept.ToString();
        }
    }
}
