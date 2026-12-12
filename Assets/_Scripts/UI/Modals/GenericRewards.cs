using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>Where the generic rewards remember what was already paid. A key is a reward kind plus, for the title
    /// rewards, the caller's key (the title, or the title and its ladder step).</summary>
    public interface IGenericRewardLedger
    {
        bool Has(string key);
        void Add(string key);
    }

    /// <summary>The ledger on this device, beside the FTUE's own progress (quest progress is PlayerPrefs-only while
    /// <c>ProgressionBackendGate.CloudEnabled</c> is false; anything sent to the live backend goes through Shombith
    /// first, CLAUDE.md).</summary>
    public sealed class PlayerPrefsGenericRewardLedger : IGenericRewardLedger
    {
        const string Prefix = "cs.reward.generic.";

        public bool Has(string key) => PlayerPrefs.GetInt(Prefix + key, 0) == 1;

        public void Add(string key)
        {
            PlayerPrefs.SetInt(Prefix + key, 1);
            PlayerPrefs.Save();
        }
    }

    /// <summary>
    /// The pure rule of when a generic reward pays (Frogma Rev 186, the RewardTypes board; Shombith, 2026-12-09):
    /// Welcome, Training complete and First win once ever; On a roll once per app session, at the authored match count;
    /// New ladder step and Unbroken once per caller key. Kept apart from Unity for the tests.
    /// </summary>
    public sealed class GenericRewardRules
    {
        readonly IGenericRewardLedger _ledger;
        readonly HashSet<string> _session = new();
        int _sessionMatches;

        public GenericRewardRules(IGenericRewardLedger ledger) => _ledger = ledger;

        public int SessionMatches => _sessionMatches;

        /// <summary>True when the kind needs a caller key (the title rewards).</summary>
        public static bool NeedsKey(GenericRewardKind kind) =>
            kind is GenericRewardKind.NewLadderStep or GenericRewardKind.Unbroken;

        /// <summary>True when the kind pays once per app session rather than once ever.</summary>
        public static bool PerSession(GenericRewardKind kind) => kind == GenericRewardKind.OnARoll;

        /// <summary>The ledger key: the kind's number, then the caller's key when one is given (a title reward's title,
        /// the Welcome reward's gift title: a reward that changes what it gives is a new reward).</summary>
        public static string KeyOf(GenericRewardKind kind, string key) =>
            string.IsNullOrEmpty(key) ? ((int)kind).ToString() : $"{(int)kind}.{key}";

        /// <summary>Records the reward as paid and answers true, or false when it was already paid (or a title reward
        /// came without a key).</summary>
        public bool TryEarn(GenericRewardKind kind, string key = null)
        {
            if (NeedsKey(kind) && string.IsNullOrEmpty(key)) return false;
            string k = KeyOf(kind, key);
            if (PerSession(kind)) return _session.Add(k);
            if (_ledger.Has(k)) return false;
            _ledger.Add(k);
            return true;
        }

        /// <summary>A finished arcade or arena match: the kinds it earns, in the order they open (First win, then On a
        /// roll). <paramref name="pays"/> says whether a kind gives anything yet; one that does not is not recorded, so it
        /// still pays once it does.</summary>
        public void NoteMatchFinished(bool won, int onARollMatches, List<GenericRewardKind> earned,
            Func<GenericRewardKind, bool> pays = null)
        {
            earned.Clear();
            _sessionMatches++;
            bool Pays(GenericRewardKind k) => pays == null || pays(k);
            if (won && Pays(GenericRewardKind.FirstWin) && TryEarn(GenericRewardKind.FirstWin))
                earned.Add(GenericRewardKind.FirstWin);
            if (_sessionMatches >= onARollMatches && Pays(GenericRewardKind.OnARoll) && TryEarn(GenericRewardKind.OnARoll))
                earned.Add(GenericRewardKind.OnARoll);
        }

        /// <summary>A new app session: the session's match count and per-session rewards start again.</summary>
        public void ResetSession()
        {
            _session.Clear();
            _sessionMatches = 0;
        }
    }

    /// <summary>
    /// The door every generic reward goes through (Docs/UI/specs/rev186-generic-rewards.md): decides whether it pays
    /// (<see cref="GenericRewardRules"/>), and hands its deal, with its own header, to the reward cards popup
    /// (<see cref="RewardCardsQueue"/>), which opens it in the app shell when the menu is at rest. A reward with a gift
    /// title grants it here, before the popup shows (Frogma Rev 190: the Welcome reward gives "Welcome Aboard"); a kind
    /// with no cards pays nothing until Shombith names what it gives (2026-12-12: no placeholder rewards). Nothing is
    /// earned while <see cref="GenericRewardsSO.Live"/> is off.
    ///
    /// <para>Wired: Welcome (<see cref="ScreenSwitcher"/>, the menu's first load), Training complete
    /// (<see cref="FTUEEventManager.OnQuestCompleted"/>), First win and On a roll (<c>MatchRewardWatcher</c> on every
    /// arcade and arena game controller). Title rewards (New ladder step, Unbroken) are called by the title system with
    /// <see cref="Earn"/> and a key, once it is built (Frogma Rev 174-186, section 268).</para>
    /// </summary>
    public static class GenericRewards
    {
        static GenericRewardRules s_Rules;
        static readonly List<GenericRewardKind> s_Earned = new();
        static PlayerDataService s_WaitingOn;
        static readonly List<GenericRewardKind> s_WaitingKinds = new();

        static GenericRewardRules Rules => s_Rules ??= new GenericRewardRules(new PlayerPrefsGenericRewardLedger());

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            FTUEEventManager.OnQuestCompleted -= HandleQuestCompleted;
            s_Rules = null;
            s_Earned.Clear();
            s_WaitingOn = null;
            s_WaitingKinds.Clear();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Listen()
        {
            FTUEEventManager.OnQuestCompleted -= HandleQuestCompleted;
            FTUEEventManager.OnQuestCompleted += HandleQuestCompleted;
        }

        static void HandleQuestCompleted(string questId)
        {
            var words = GenericRewardsSO.Load();
            if (words && !string.IsNullOrEmpty(questId) && questId == words.TrainingQuestId)
                Earn(GenericRewardKind.TrainingComplete);
        }

        /// <summary>Pays a generic reward once by its rule and queues its popup. <paramref name="key"/> is required for
        /// the title rewards (the title id, or the title id and the ladder step); <paramref name="title"/> fills
        /// "{title}" in the header. Answers whether it paid.</summary>
        public static bool Earn(GenericRewardKind kind, string key = null, string title = null)
        {
            var words = GenericRewardsSO.Load();
            if (!words || !words.Live) return false;
            var entry = words.Find(kind);
            if (entry == null || entry.Cards is not { Count: > 0 }) return false;

            string gift = entry.GiftTitle;
            PlayerDataService data = null;
            if (!string.IsNullOrEmpty(gift))
            {
                // The gift lives on the profile: wait for it to load, and skip the reward when the profile already holds
                // the title (given on another device).
                data = PlayerDataService.Instance;
                if (data == null) return false;
                if (data.CurrentProfile == null) { WaitForProfile(data, kind); return false; }
                if (data.HasGiftTitle(gift)) return false;
                key ??= gift;
            }

            if (!Rules.TryEarn(kind, key)) return false;
            if (data != null && data.GrantGiftTitle(gift)) TitleDataService.Recompute();
            RewardCardsQueue.Enqueue(DealOf(entry, title), ownHeader: true);
            return true;
        }

        static void WaitForProfile(PlayerDataService data, GenericRewardKind kind)
        {
            if (!s_WaitingKinds.Contains(kind)) s_WaitingKinds.Add(kind);
            if (s_WaitingOn == data) return;
            if (s_WaitingOn != null) s_WaitingOn.OnProfileChanged -= HandleProfileLoaded;
            s_WaitingOn = data;
            data.OnProfileChanged += HandleProfileLoaded;
        }

        static void HandleProfileLoaded(PlayerProfileData profile)
        {
            if (profile == null || s_WaitingOn == null) return;
            s_WaitingOn.OnProfileChanged -= HandleProfileLoaded;
            s_WaitingOn = null;
            var kinds = s_WaitingKinds.ToArray();
            s_WaitingKinds.Clear();
            foreach (var kind in kinds) Earn(kind);
        }

        /// <summary>A finished arcade or arena match on this machine: pays First win and On a roll by their rules.</summary>
        public static void NoteMatchFinished(bool won)
        {
            var words = GenericRewardsSO.Load();
            if (!words || !words.Live) return;
            Rules.NoteMatchFinished(won, words.OnARollMatches, s_Earned, kind => words.Find(kind) is { Cards: { Count: > 0 } });
            foreach (var kind in s_Earned)
                if (words.Find(kind) is { Cards: { Count: > 0 } } entry)
                    RewardCardsQueue.Enqueue(DealOf(entry, null), ownHeader: true);
        }

        /// <summary>The popup's deal for an entry: its header (with the title filled) and its cards.</summary>
        public static RewardDeal DealOf(GenericRewardEntry entry, string title) =>
            new(TemplateText.Fill(entry.Kicker, "title", title), TemplateText.Fill(entry.Result, "title", title), entry.Cards)
            {
                Headline = TemplateText.Fill(entry.Headline, "title", title),
                Subline = TemplateText.Fill(entry.Subline, "title", title),
                GoTo = entry.GoTo, GoLabel = entry.GoLabel, GoKey = entry.GoKey,
                LaterLabel = entry.LaterLabel, LaterKey = entry.LaterKey,
            };
    }
}
