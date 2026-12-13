using System;
using System.Collections.Generic;

namespace CosmicShore.RealPlay
{
    /// <summary>One human seat as a stage states it. An empty string means the stage does not state that value.</summary>
    [Serializable]
    public class RealPlayHuman
    {
        /// <summary>The pilot's Netcode client id, or -1 where the stage cannot name it.</summary>
        public long clientId = -1;
        public string name = "";
        public string domain = "";
        public string hull = "";
    }

    /// <summary>One AI seat as a stage states it. An empty string means the stage does not state that value.</summary>
    [Serializable]
    public class RealPlayAi
    {
        /// <summary>The seat's place among the AI: the launch panel's placement ordinal, the launch lists' index, the
        /// order the match seated them. -1 where the stage has no order (the end screen ranks by score).</summary>
        public int ordinal = -1;
        public string name = "";
        public string domain = "";
        public string level = "";
        public string hull = "";
    }

    /// <summary>
    /// What one stage of a launch states about the match: the same fields at every stage, so they can be compared.
    /// The four stages are <c>shown</c> (the launch panel's widgets when Start is pressed), <c>launched</c>
    /// (<c>GameDataSO</c> right after the panel's launch sync), <c>seated</c> (the loaded game scene) and
    /// <c>reported</c> (the end screen's scoreboard). 0 and "" mean "this stage does not state it".
    /// </summary>
    [Serializable]
    public class RealPlayStage
    {
        public bool read;
        public int intensity;
        public int seatCount;
        /// <summary>Teams that hold at least one seat.</summary>
        public int domainCount;
        /// <summary>The domain-count CONTROL: the panel's stepper where it has one, GameDataSO.RequestedDomainCount at
        /// the launch. 0 where the stage has no such control.</summary>
        public int domainCountControl;
        public List<RealPlayHuman> humans = new();
        public List<RealPlayAi> ai = new();
        /// <summary>Where each value was read from, in words (a widget, or the panel's own draw data).</summary>
        public List<string> sources = new();
        /// <summary>Values this stage could not read, and why.</summary>
        public List<string> unread = new();
    }

    [Serializable]
    public class RealPlayMismatch
    {
        public string stage = "";
        public string field = "";
        public string shown = "";
        public string actual = "";
    }

    /// <summary>
    /// One setup of one card, played from the real launch panel to the end screen: what was pressed, the four stages,
    /// every difference from <see cref="shown"/>, and the smoke facts of the match. Serialised with JsonUtility; the
    /// field names are the keys <c>Tools/Launch/smoke_report.py</c> reads.
    /// </summary>
    [Serializable]
    public class RealPlayResult
    {
        public bool ran;
        public string card = "";
        public int modeId;
        /// <summary>"default" (open the card, touch nothing, press Start) or "random".</summary>
        public string setup = "";
        public int seed;
        /// <summary>The presses, in order, each naming the control it went through.</summary>
        public List<string> actions = new();
        public RealPlayStage shown = new();
        public RealPlayStage launched = new();
        public RealPlayStage seated = new();
        public RealPlayStage reported = new();
        /// <summary>The seats after Play Again, when the setup asked for the rematch check.</summary>
        public bool rematchAsked;
        public RealPlayStage rematch = new();
        public List<RealPlayMismatch> mismatches = new();
        /// <summary>Why the run stopped before the end screen ("" when it reached it).</summary>
        public string fault = "";
        public string phaseReached = "";
        public List<string> notes = new();

        // The smoke facts of the match (ModeSmokeResult's, measured the same way).
        public bool reachedMenu;
        public bool sceneLoaded;
        public bool turnStarted;
        public bool gameEnded;
        /// <summary>
        /// How many times the run raised the game's turn-end event because the match had not ended by itself within
        /// its budget. 0: the match ended by itself. Above 0 the end screen is still the game's own, reached through
        /// its own turn-end chain; only the moment was the run's.
        /// </summary>
        public int turnEndsRaised;
        public int seats;
        public int aiSeats;
        public int movingSeats;
        public float gameSeconds;
        public float wallSeconds;
    }

    /// <summary>
    /// The fidelity verdict: every way a later stage differs from what the panel showed. Pure, so the edit-mode tests
    /// and <c>smoke_report.py</c> (which judges the same facts again, independently) can be checked against it.
    /// </summary>
    public static class RealPlayCompare
    {
        /// <summary>
        /// Differences of <paramref name="actual"/> from <paramref name="shown"/>, appended to <paramref name="into"/>.
        /// A value either stage does not state is not compared. <paramref name="aiByOrdinal"/>: compare AI seat i with
        /// AI seat i (the launch lists are indexed like the panel's placements); otherwise the AI seats are compared as
        /// a set, because the match and the end screen order them their own way.
        /// </summary>
        public static void Diff(RealPlayStage shown, RealPlayStage actual, string stage, bool aiByOrdinal,
                                List<RealPlayMismatch> into)
        {
            if (shown == null || actual == null || !shown.read || !actual.read) return;

            Number(shown.intensity, actual.intensity, stage, "intensity", into);
            Number(shown.seatCount, actual.seatCount, stage, "seatCount", into);
            Number(shown.domainCount, actual.domainCount, stage, "domainCount", into);
            Number(shown.domainCountControl, actual.domainCountControl, stage, "domainCountControl", into);

            if (shown.humans.Count != actual.humans.Count)
                Add(into, stage, "humans.count", shown.humans.Count.ToString(), actual.humans.Count.ToString());
            foreach (var h in shown.humans)
            {
                var other = FindHuman(actual.humans, h);
                string who = $"humans[{(h.clientId >= 0 ? h.clientId.ToString() : h.name)}]";
                if (other == null) { Add(into, stage, who, Describe(h), "(no such pilot)"); continue; }
                Text(h.domain, other.domain, stage, who + ".domain", into);
                Text(h.hull, other.hull, stage, who + ".hull", into);
            }

            if (shown.ai.Count != actual.ai.Count)
                Add(into, stage, "ai.count", shown.ai.Count.ToString(), actual.ai.Count.ToString());

            if (aiByOrdinal)
            {
                foreach (var a in shown.ai)
                {
                    var other = actual.ai.Find(x => x.ordinal == a.ordinal);
                    if (other == null) continue;   // the count mismatch above names it
                    string who = $"ai[{a.ordinal}]";
                    Text(a.domain, other.domain, stage, who + ".domain", into);
                    Text(a.level, other.level, stage, who + ".level", into);
                    Text(a.hull, other.hull, stage, who + ".hull", into);
                }
                return;
            }

            // As a set, on the values BOTH stages state for every AI seat.
            bool domain = States(shown.ai, a => a.domain) && States(actual.ai, a => a.domain);
            bool level = States(shown.ai, a => a.level) && States(actual.ai, a => a.level);
            bool hull = States(shown.ai, a => a.hull) && States(actual.ai, a => a.hull);
            if (!domain && !level && !hull) return;
            string field = "ai{" + string.Join(",", Named(domain, level, hull)) + "}";
            var left = Keys(shown.ai, domain, level, hull);
            var right = Keys(actual.ai, domain, level, hull);
            if (left.Count == right.Count)
            {
                bool same = true;
                for (int i = 0; i < left.Count; i++) same &= left[i] == right[i];
                if (same) return;
            }
            Add(into, stage, field, string.Join(" + ", left), string.Join(" + ", right));
        }

        static RealPlayHuman FindHuman(List<RealPlayHuman> list, RealPlayHuman wanted)
        {
            if (wanted.clientId >= 0)
            {
                var byId = list.Find(x => x.clientId == wanted.clientId);
                if (byId != null) return byId;
            }
            return string.IsNullOrEmpty(wanted.name) ? null : list.Find(x => x.clientId < 0 && x.name == wanted.name);
        }

        static string Describe(RealPlayHuman h) => $"{h.name} {h.domain} {h.hull}".Trim();

        static bool States(List<RealPlayAi> list, Func<RealPlayAi, string> value)
        {
            if (list.Count == 0) return true;
            foreach (var a in list) if (string.IsNullOrEmpty(value(a))) return false;
            return true;
        }

        static List<string> Named(bool domain, bool level, bool hull)
        {
            var names = new List<string>();
            if (domain) names.Add("domain");
            if (level) names.Add("level");
            if (hull) names.Add("hull");
            return names;
        }

        static List<string> Keys(List<RealPlayAi> list, bool domain, bool level, bool hull)
        {
            var keys = new List<string>();
            foreach (var a in list)
            {
                var parts = new List<string>();
                if (domain) parts.Add(a.domain);
                if (level) parts.Add(a.level);
                if (hull) parts.Add(a.hull);
                keys.Add(string.Join("/", parts));
            }
            keys.Sort(string.CompareOrdinal);
            return keys;
        }

        static void Number(int shown, int actual, string stage, string field, List<RealPlayMismatch> into)
        {
            if (shown > 0 && actual > 0 && shown != actual) Add(into, stage, field, shown.ToString(), actual.ToString());
        }

        static void Text(string shown, string actual, string stage, string field, List<RealPlayMismatch> into)
        {
            if (!string.IsNullOrEmpty(shown) && !string.IsNullOrEmpty(actual) && shown != actual)
                Add(into, stage, field, shown, actual);
        }

        static void Add(List<RealPlayMismatch> into, string stage, string field, string shown, string actual) =>
            into.Add(new RealPlayMismatch { stage = stage, field = field, shown = shown, actual = actual });

        /// <summary>
        /// The "remembered" setup (the card opened again and started untouched) against the launch before it: the
        /// panel must re-open on the intensity, the seat count and the pilot's own team it last launched with. Each
        /// AI's own level, an ally's picked hull and where a default seat stands are not remembered by design
        /// (ArcadeGameConfigureModal.RestoreRememberedRoster), so they are not compared.
        /// </summary>
        public static void DiffRemembered(RealPlayStage lastLaunchShown, RealPlayStage reopenedShown, List<RealPlayMismatch> into)
        {
            if (lastLaunchShown == null || reopenedShown == null || !lastLaunchShown.read || !reopenedShown.read) return;
            Number(lastLaunchShown.intensity, reopenedShown.intensity, "remembered", "intensity", into);
            Number(lastLaunchShown.seatCount, reopenedShown.seatCount, "remembered", "seatCount", into);
            foreach (var h in lastLaunchShown.humans)
            {
                var other = FindHuman(reopenedShown.humans, h);
                if (other != null) Text(h.domain, other.domain, "remembered", $"humans[{(h.clientId >= 0 ? h.clientId.ToString() : h.name)}].domain", into);
            }
        }

        /// <summary>Every stage of <paramref name="result"/> against its shown stage, written to its mismatch list.</summary>
        public static void Judge(RealPlayResult result)
        {
            result.mismatches.Clear();
            Diff(result.shown, result.launched, "launched", true, result.mismatches);
            Diff(result.shown, result.seated, "seated", false, result.mismatches);
            Diff(result.shown, result.reported, "reported", false, result.mismatches);
            // After Play Again the seats must be the first match's: the rematch is compared with what was seated.
            if (result.rematchAsked) Diff(result.seated, result.rematch, "rematch", false, result.mismatches);
        }
    }
}
