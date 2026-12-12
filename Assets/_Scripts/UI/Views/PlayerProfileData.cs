using System;
using System.Collections.Generic;
using CosmicShore.Core;

namespace CosmicShore.UI
{
    /// <summary>
    /// Account-level identity, economy, progression and lifecycle facts.
    /// Cloud key: <c>PLAYER_PROFILE</c>.
    ///
    /// Fields are grouped rather than flat, and the grouping is load-bearing - see
    /// Docs/Analytics/DATA_ARCHITECTURE.md §2.1. Each group maps 1:1 to a privacy class
    /// (so a GDPR export or erasure operates on a group, not a field hunt) and 1:1 to a
    /// Froglet Analytics person-property prefix (so the mirror is mechanical, not hand-maintained).
    ///
    /// Sole writer: <see cref="PlayerDataService"/>.
    /// </summary>
    [Serializable]
    public class PlayerProfileData : ISchemaVersionedRecord
    {
        // v2: the Progression group (player XP) was removed. Profiles saved at v1 still carry a
        // "Progression" key; it is ignored on load, which is the intended no-op migration.
        public const int CurrentSchemaVersion = 2;

        public int SchemaVersion = CurrentSchemaVersion;
        int ISchemaVersionedRecord.StoredSchemaVersion => SchemaVersion;
        int ISchemaVersionedRecord.BuildSchemaVersion => CurrentSchemaVersion;

        public ProfileIdentity Identity = new();
        public ProfileEconomy Economy = new();
        public ProfileLifecycle Lifecycle = new();
    }

    /// <summary>Who the account is. Privacy class P2 (personal data) - this whole group is PII.</summary>
    [Serializable]
    public class ProfileIdentity
    {
        /// <summary>
        /// UGS authentication PlayerId. The canonical identity everywhere: Cloud Save,
        /// Leaderboards, UGS Analytics, and the Froglet Analytics distinct_id.
        /// </summary>
        public string UserId = "";

        /// <summary>
        /// Player-chosen free text. Searchable in Froglet Analytics, but never the identity key -
        /// it is mutable and not unique.
        /// </summary>
        public string DisplayName = "";

        public int AvatarId;

        /// <summary>
        /// The pilot the player picked as their favourite (Docs/MENU_REDESIGN_B.md §56): a person in their crew, by
        /// <c>PilotRecord.Id</c>. Before 2026-11-29 this held an SO_Captain asset name, which now names nobody. Empty: none picked.
        /// </summary>
        public string FavouritePilot = "";

        /// <summary>
        /// What the player's title card shows (Profile > Customize, Docs/MENU_REDESIGN_B.md 268): the banner title,
        /// badges, theme and trackers, all title keys from the title catalog. Rarity is not stored: a title shows at
        /// the best rarity the player holds. Written by <see cref="PlayerDataService.SetTitleDisplay"/>.
        /// </summary>
        public ProfileDisplay Display = new();

        /// <summary>
        /// The gift titles the player holds (title catalog keys of its gift titles, "welcome"): given once by the game,
        /// never counted by the server. Written by <see cref="PlayerDataService.GrantGiftTitle"/>.
        /// </summary>
        public List<string> GiftTitles = new();
    }

    /// <summary>The player's picks for their title card. Every entry is a title catalog key ("mvp", "ladder.joust").</summary>
    [Serializable]
    public class ProfileDisplay
    {
        /// <summary>The title across the card's band. Empty: none picked (the card shows the best held title).</summary>
        public string Banner = "";

        /// <summary>Up to three titles shown as badges under the banner.</summary>
        public List<string> Badges = new();

        /// <summary>The halo theme: a family's name in lower case ("combat"). Empty: the banner's family.</summary>
        public string Theme = "";

        /// <summary>Up to three ladders or titles whose progress the card's trackers show.</summary>
        public List<string> Trackers = new();

        public const int MaxBadges = 3;
        public const int MaxTrackers = 3;

        public ProfileDisplay Clone() => new()
        {
            Banner = Banner ?? string.Empty,
            Badges = new List<string>(Badges ?? new List<string>()),
            Theme = Theme ?? string.Empty,
            Trackers = new List<string>(Trackers ?? new List<string>()),
        };
    }

    /// <summary>Balances and entitlements. Loss here is player-visible, so writes must not be dropped.</summary>
    [Serializable]
    public class ProfileEconomy
    {
        public int CrystalBalance;

        /// <summary>Lifetime totals, so hoarding-vs-spending needs no event-store roll-up.</summary>
        public long LifetimeCrystalsEarned;
        public long LifetimeCrystalsSpent;

        public List<string> UnlockedRewardIds = new();

        // ----- Episode tokens (real-money entitlement) -----

        /// <summary>
        /// Unspent episode tokens. One token unlocks one episode. Only ever incremented by
        /// <c>EpisodeTokenService.GrantTokens</c>, which requires a verified order - never by the
        /// client on its own.
        /// </summary>
        public int EpisodeTokenBalance;

        /// <summary>Lifetime totals, for support/refund questions and funnel analysis.</summary>
        public long LifetimeEpisodeTokensPurchased;
        public long LifetimeEpisodeTokensSpent;

        /// <summary>
        /// Episode ids the player owns. Ownership is permanent: spending a token writes here and
        /// the entitlement is never revoked by gameplay.
        /// </summary>
        public List<string> OwnedEpisodeIds = new();

        /// <summary>
        /// Order ids already redeemed, so a replayed or duplicated grant cannot mint free tokens.
        /// This is what makes <c>GrantTokens</c> idempotent across retries, app restarts, and a
        /// player opening the same receipt twice.
        /// </summary>
        public List<string> RedeemedOrderIds = new();

        /// <summary>
        /// The Hangar's bought elemental levels (<c>HangarUpgradeStore</c>): one entry per vessel and element
        /// with a level above 0. Here, beside the balance, because they are paid for with it: the debit and the
        /// level go up in the same save, so a reinstall or a second device keeps both.
        /// </summary>
        public List<HangarUpgradeLevel> HangarUpgrades = new();

        /// <summary>
        /// The player's ELEMENTAL crystals, one entry per element that has ever had any (Docs/MENU_REDESIGN_B.md
        /// section 97; Shombith 2026-10-27: "put them in cloud data"). Held is what the player has now; Earned and
        /// Spent are lifetime totals, so the Hangar can show held and spent and the Ark can convert them. Here beside
        /// the OmniCrystal balance because they are the same kind of money and ride the same save.
        /// </summary>
        public List<ElementalCrystalBalance> ElementalCrystals = new();

        /// <summary>
        /// The starting grant (Shombith 2026-11-13: "the first should be 0 but for now lets give everyone 10 of each by
        /// default"): every element (Charge 1 .. Time 4) with no entry yet gets one holding <paramref name="amount"/>,
        /// counted as earned. An element that has an entry is left alone, even at 0 held, so spending never refills
        /// it and the grant is given once per element per account. True when anything was added.
        /// </summary>
        public bool GrantStartingElementalCrystals(int amount)
        {
            if (amount <= 0) return false;
            ElementalCrystals ??= new List<ElementalCrystalBalance>();
            bool added = false;
            for (int element = 1; element <= 4; element++)
            {
                if (ElementalCrystals.Exists(b => b != null && b.Element == element)) continue;
                ElementalCrystals.Add(new ElementalCrystalBalance { Element = element, Held = amount, Earned = amount });
                added = true;
            }
            return added;
        }
    }

    /// <summary>One element's crystals. Element is the enum's stored value (Charge 1 .. Time 4).</summary>
    [Serializable]
    public class ElementalCrystalBalance
    {
        public int Element;
        public int Held;
        public long Earned;
        public long Spent;
    }

    /// <summary>One bought Hangar level. Vessel and Element are the enums' stored values.</summary>
    [Serializable]
    public class HangarUpgradeLevel
    {
        public int Vessel;
        public int Element;
        public int Level;
    }

    /// <summary>Account timeline and last-known client facts. Retention/segmentation denominators.</summary>
    [Serializable]
    public class ProfileLifecycle
    {
        /// <summary>Stamped once, when the profile is first created. Install-relative cohorting.</summary>
        public long FirstSeenUtcMs;

        /// <summary>
        /// Refreshed each session. Was <c>PLAYER_STATS_PROFILE.LastLoginTick</c> (.NET ticks),
        /// which was never a per-game-mode stat.
        /// </summary>
        public long LastSeenUtcMs;

        public int SessionCount;
        public int GamesCompleted;

        /// <summary>
        /// Lifetime sum of the per-game flight time reported on <c>game_completed</c>.
        /// The two must reconcile; a drift between them is a real instrumentation alarm.
        /// </summary>
        public float TotalFlightTimeSeconds;

        public string LastAppVersion = "";
        public string LastPlatform = "";
    }
}
