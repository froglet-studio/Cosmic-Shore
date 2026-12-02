using System;
using System.Collections.Generic;
using System.Globalization;

namespace CosmicShore.Data
{
    /// <summary>One of the player's own pilots as Tumult's server sends it (the <c>tumult-pilots</c> Cloud Code script,
    /// Docs/Pilots/TUMULT_PILOTS.md). Already cleaned by the script: plain text, a known callsign, two clade ids.</summary>
    [Serializable]
    public class TumultPilot
    {
        /// <summary>Tumult's id for the pilot (<c>made_abc123</c>); the same pilot keeps it for life.</summary>
        public string Id;
        public string Name;
        public string Title;
        /// <summary>Tumult's clade ids, head then feature (<c>owl</c>, <c>red_panda</c>).</summary>
        public List<string> Clades = new();
        /// <summary>jade, ruby, gold or empty.</summary>
        public string Domain;
        /// <summary>Cosmic Shore's callsign word (VOLT), one pilot a callsign.</summary>
        public string Callsign;
        /// <summary>The painting Tumult shows for this pilot, a key of Tumult's <c>PILOT_ART</c> (<c>SIPHON</c>), chosen
        /// there by the pilot's clade pair; empty when Tumult names none. Cosmic Shore draws the scene of the same word
        /// (<see cref="PilotRecord.ArtKey"/>).</summary>
        public string Art;
        public string Bio;
        /// <summary>The pilot's story lines, written in Tumult's play.</summary>
        public List<string> Story = new();
        /// <summary>When the pilot was made (ISO 8601), or empty.</summary>
        public string At;
    }

    /// <summary>
    /// The player's own Tumult pilots in their Cosmic Shore crew (Shombith, 2026-12-02: "whenever I create pilots here in
    /// tumult they will automatically show up in cosmic shore next run... If you delete one and replace that should be
    /// affected as well"). Tumult owns them; the crew keeps a copy that <see cref="Reconcile"/> makes equal to Tumult's
    /// list: a pilot Tumult no longer has leaves the crew, a new one joins, a changed one is rewritten. Only pilots with
    /// <see cref="Origin"/> are touched, so the painted crew and recruits are never affected.
    ///
    /// <para>A pilot's id is its callsign plus a seed hashed from Tumult's id, so the same Tumult pilot is the same crew
    /// pilot every run (squads and the Hangar keep naming them). A pilot whose callsign changes in Tumult becomes a new
    /// crew pilot on the new callsign, and squads that named the old one fall back as they do for a discontinued pilot.</para>
    ///
    /// <para>Pure data with no engine dependency, like <see cref="AccountInventory"/>, so every rule runs in an edit-mode
    /// test.</para>
    /// </summary>
    public static class TumultCrew
    {
        /// <summary>The <see cref="PilotRecord.Origin"/> of a pilot copied from Tumult.</summary>
        public const string Origin = "tumult";

        /// <summary>The most Tumult pilots a crew carries (Tumult's own cap, <c>T.MADE_CAP</c>).</summary>
        public const int Max = 5;

        // Tumult clades Cosmic Shore has no animal for, and the nearest one it has. The rest match by name
        // (red_panda is RedPanda).
        static readonly Dictionary<string, AnimalSpecies> Kin = new(StringComparer.Ordinal)
        {
            ["orca"] = AnimalSpecies.KillerWhale,
            ["butterfly"] = AnimalSpecies.Swallowtail,
            ["flytrap"] = AnimalSpecies.VenusFlytrap,
            ["black_hare"] = AnimalSpecies.Hare,
            ["jerboa"] = AnimalSpecies.Mouse,
            ["hopper"] = AnimalSpecies.Mantis,
            ["raccoon"] = AnimalSpecies.RedPanda,
        };

        /// <summary>The Cosmic Shore animal for a Tumult clade id; None when there is none.</summary>
        public static AnimalSpecies SpeciesOf(string clade)
        {
            if (string.IsNullOrEmpty(clade)) return AnimalSpecies.None;
            if (Kin.TryGetValue(clade, out var kin)) return kin;
            string word = clade.Replace("_", string.Empty);
            foreach (AnimalSpecies s in Enum.GetValues(typeof(AnimalSpecies)))
                if (s != AnimalSpecies.None && string.Equals(s.ToString(), word, StringComparison.OrdinalIgnoreCase)) return s;
            return AnimalSpecies.None;
        }

        /// <summary>The faction type a Tumult domain flies for: one of that domain's types, chosen by the pilot's seed
        /// (<see cref="FactionCatalog.DomainOf"/>); any recruitable type when the pilot names no domain.</summary>
        public static FactionType FactionTypeOf(string domain, ulong seed)
        {
            Domains? want = domain switch { "jade" => Domains.Jade, "ruby" => Domains.Ruby, "gold" => Domains.Gold, _ => null };
            var types = new List<FactionType>();
            foreach (var t in FactionCatalog.Recruitable)
                if (want == null || FactionCatalog.DomainOf(t) == want) types.Add(t);
            return types.Count == 0 ? FactionType.None : types[(int)(seed % (ulong)types.Count)];
        }

        /// <summary>The crew id for a Tumult pilot on <paramref name="vision"/>.</summary>
        public static string IdFor(string tumultId, PilotVision vision) =>
            UniqueId.Compose(Callsigns.IdOf(vision), SeedOf(tumultId));

        static ulong SeedOf(string tumultId) => SeededRandom.Hash(Origin + ":" + tumultId);

        /// <summary>The crew record for one Tumult pilot, or null when it cannot be one (no id, an unknown callsign).</summary>
        public static PilotRecord ToRecord(TumultPilot t, long nowMs)
        {
            if (t == null || string.IsNullOrEmpty(t.Id) || !Callsigns.TryParse(Callsigns.IdPrefix + (t.Callsign ?? string.Empty).ToLowerInvariant(), out var vision))
                return null;
            ulong seed = SeedOf(t.Id);
            string name = (t.Name ?? string.Empty).Trim();
            int space = name.IndexOf(' ');
            var type = FactionTypeOf(t.Domain, seed);
            var founding = FactionCatalog.FoundingNames(type);
            string faction = founding.Count == 0 ? string.Empty : founding[(int)((seed >> 16) % (ulong)founding.Count)];
            var record = new PilotRecord
            {
                Id = IdFor(t.Id, vision),
                CallsignId = Callsigns.IdOf(vision),
                GivenName = space < 0 ? name : name.Substring(0, space),
                FamilyName = space < 0 ? string.Empty : name.Substring(space + 1).Trim(),
                SpeciesOne = SpeciesOf(t.Clades != null && t.Clades.Count > 0 ? t.Clades[0] : null),
                SpeciesTwo = SpeciesOf(t.Clades != null && t.Clades.Count > 1 ? t.Clades[1] : null),
                FactionType = type,
                FactionId = string.IsNullOrEmpty(faction) ? string.Empty : FactionCatalog.IdOf(type, faction),
                FactionName = faction,
                Backstory = t.Bio ?? string.Empty,
                Origin = Origin,
                ArtKey = (t.Art ?? string.Empty).Trim(),
                MintedAtMs = MsOf(t.At, nowMs),
            };
            if (t.Story != null)
                foreach (var line in t.Story)
                    if (!string.IsNullOrWhiteSpace(line)) record.Chronicle.Add(line);
            if (record.Chronicle.Count > PilotRecord.MaxChronicle)
                record.Chronicle.RemoveRange(0, record.Chronicle.Count - PilotRecord.MaxChronicle);
            return record;
        }

        static long MsOf(string iso, long fallback) =>
            DateTimeOffset.TryParse(iso, CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out var at)
                ? at.ToUnixTimeMilliseconds()
                : fallback;

        /// <summary>Whether the crew already holds <paramref name="t"/> (the crew pilot its id and callsign make).</summary>
        public static bool Holds(AccountInventory inventory, TumultPilot t)
        {
            var record = ToRecord(t, 0);
            return inventory != null && record != null && inventory.Pilot(record.Id) != null;
        }

        /// <summary>
        /// Adds one Tumult pilot to the crew by hand (the Pilots tab's Tumult list; Shombith, 2026-12-02: "when we redeem
        /// from that menu it gets added to our pilot list"). Invalid for a pilot that cannot be one, DuplicateId when the
        /// crew holds it already, Full when the crew carries <see cref="Max"/> Tumult pilots.
        /// </summary>
        public static AccountInventory.AddResult Redeem(AccountInventory inventory, TumultPilot t, long nowMs)
        {
            var record = ToRecord(t, nowMs);
            if (inventory == null || record == null) return AccountInventory.AddResult.Invalid;
            inventory.Pilots ??= new List<PilotRecord>();
            if (inventory.Pilot(record.Id) != null) return AccountInventory.AddResult.DuplicateId;
            int held = 0;
            foreach (var p in inventory.Pilots)
                if (p != null && p.Origin == Origin) held++;
            if (held >= Max) return AccountInventory.AddResult.Full;
            return inventory.TryAddPilot(record);
        }

        /// <summary>What <see cref="Reconcile"/> changed.</summary>
        public struct Result
        {
            public int Added, Updated, Removed;
            public bool Changed => Added + Updated + Removed > 0;
        }

        /// <summary>
        /// Makes the crew's Tumult pilots equal to <paramref name="pilots"/> (at most <see cref="Max"/>, one a callsign;
        /// the first in the list keeps a callsign another also names). Pilots of any other origin are left as they are.
        /// </summary>
        public static Result Reconcile(AccountInventory inventory, IReadOnlyList<TumultPilot> pilots, long nowMs)
        {
            var result = new Result();
            if (inventory == null) return result;
            inventory.Pilots ??= new List<PilotRecord>();

            var wanted = new List<PilotRecord>();
            var callsigns = new HashSet<string>(StringComparer.Ordinal);
            if (pilots != null)
                foreach (var t in pilots)
                {
                    if (wanted.Count >= Max) break;
                    var record = ToRecord(t, nowMs);
                    if (record == null || !callsigns.Add(record.CallsignId)) continue;
                    wanted.Add(record);
                }

            var keep = new HashSet<string>(StringComparer.Ordinal);
            foreach (var r in wanted) keep.Add(r.Id);
            var gone = new List<string>();
            foreach (var p in inventory.Pilots)
                if (p != null && p.Origin == Origin && !keep.Contains(p.Id)) gone.Add(p.Id);
            foreach (var id in gone)
                if (inventory.RemovePilot(id)) result.Removed++;

            foreach (var r in wanted)
            {
                var have = inventory.Pilot(r.Id);
                if (have == null)
                {
                    if (inventory.TryAddPilot(r) == AccountInventory.AddResult.Added) result.Added++;
                    continue;
                }
                if (have.Origin != Origin) continue; // an id another origin holds (a hash collision): leave it
                if (Same(have, r)) continue;
                have.GivenName = r.GivenName;
                have.FamilyName = r.FamilyName;
                have.SpeciesOne = r.SpeciesOne;
                have.SpeciesTwo = r.SpeciesTwo;
                have.FactionType = r.FactionType;
                have.FactionId = r.FactionId;
                have.FactionName = r.FactionName;
                have.Backstory = r.Backstory;
                have.ArtKey = r.ArtKey;
                have.MintedAtMs = r.MintedAtMs;
                have.Chronicle = r.Chronicle;
                result.Updated++;
            }
            return result;
        }

        static bool Same(PilotRecord a, PilotRecord b) =>
            a.GivenName == b.GivenName && a.FamilyName == b.FamilyName && a.SpeciesOne == b.SpeciesOne &&
            a.SpeciesTwo == b.SpeciesTwo && a.FactionType == b.FactionType && a.FactionId == b.FactionId &&
            a.FactionName == b.FactionName && a.Backstory == b.Backstory && a.ArtKey == b.ArtKey && a.MintedAtMs == b.MintedAtMs &&
            SameLines(a.Chronicle, b.Chronicle);

        static bool SameLines(List<string> a, List<string> b)
        {
            int na = a?.Count ?? 0, nb = b?.Count ?? 0;
            if (na != nb) return false;
            for (int i = 0; i < na; i++)
                if (a[i] != b[i]) return false;
            return true;
        }
    }
}
