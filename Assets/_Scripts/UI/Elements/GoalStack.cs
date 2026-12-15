using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Soap;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>One goal to draw. Entry 0 of a stack is the primary.</summary>
    public readonly struct GoalEntry
    {
        public readonly Sprite Glyph;
        public readonly string Label;
        public readonly int Current;
        public readonly int Target;
        /// <summary>Set when the goal is a count; clear for a clock or any other raw readout.</summary>
        public readonly bool IsCount;
        public readonly string RawValue;
        /// <summary>A proportion (0..1) drawn as the hairline under a mode-worded value; NaN when the goal has none.</summary>
        public readonly float Fraction;
        public bool HasFraction => !float.IsNaN(Fraction);

        GoalEntry(Sprite glyph, string label, int current, int target, bool isCount, string raw, float fraction = float.NaN)
        {
            Glyph = glyph; Label = label; Current = current;
            Target = target; IsCount = isCount; RawValue = raw; Fraction = fraction;
        }

        public static GoalEntry Count(Sprite glyph, string label, int current, int target) =>
            new GoalEntry(glyph, label, current, target, true, null);

        public static GoalEntry Text(Sprite glyph, string label, string value) =>
            new GoalEntry(glyph, label, 0, 0, false, value);

        /// <summary>A value the mode words itself ("62%", "Body 86%") over a hairline filled to <paramref name="fraction"/>.</summary>
        public static GoalEntry Progress(Sprite glyph, string label, float fraction, string value) =>
            new GoalEntry(glyph, label, 0, 0, false, value, float.IsNaN(fraction) ? 0f : fraction);
    }

    /// <summary>
    /// A MODE that draws its own goal rows - the seam <see cref="GoalStack.SetGoals"/> was left for. Tandava's objective
    /// is not a metric to race: the stack shows the creature's form and how close it is to the next, what it is doing,
    /// and the clock. While a source is set (<see cref="GoalStack.Source"/>) every stack draws its rows instead of the
    /// metric row; the mode clears it when it ends. Rows are re-read on every rebuild (each turn-monitor tick) and on
    /// <see cref="GoalStack.RefreshAll"/>.
    /// </summary>
    public interface IGoalSource
    {
        /// <summary>Fill <paramref name="goals"/> (it arrives empty), entry 0 the primary. False = draw the metric row.</summary>
        bool TryGetGoals(List<GoalEntry> goals);

        /// <summary>Bumped whenever something the player must notice happens (Tandava: a new form). The stack flares its
        /// primary row the first time it draws a new revision.</summary>
        int Revision { get; }
    }

    /// <summary>
    /// The top-left goal stack: the mode's objective on top, any further goals under it, in one
    /// vertical layout group anchored to the corner so the stack grows DOWNWARD and nothing below
    /// it moves.
    ///
    /// It adds no plumbing. The number is the one every turn monitor already publishes through
    /// <c>onUpdateTurnMonitorDisplay</c> - the metric REMAINING - and the label, glyph and target
    /// come from the mode's own <c>ScoringRuleSO</c> by way of <see cref="ObjectiveIconSetSO"/>.
    /// So a new mode picking an existing metric gets a correct goal line for free, and the row
    /// can never disagree with the condition that actually ends the turn.
    ///
    /// The two inputs arrive on different schedules - the metric when the game config syncs, the
    /// count on every monitor tick - so both are stored and the row is rebuilt from whichever
    /// lands. Neither is meaningful without the other, which is why the stack hides until it has
    /// both rather than showing half an objective.
    ///
    /// A mode with a count objective AND a time limit (Friction) has two things to say, and one
    /// string cannot carry both. Its time monitor publishes on a SECOND channel -
    /// <see cref="ClockChannelPath"/> - which the stack draws as a quieter clock row UNDER the
    /// objective. The clock-only modes are untouched: their monitor still publishes on the
    /// objective channel and the clock stays the primary row, so nothing is drawn twice.
    /// </summary>
    public class GoalStack : MonoBehaviour
    {
        [Header("Wiring")]
        [Tooltip("The rows, top to bottom. Authored in the prefab rather than pooled: the count " +
                 "is small and fixed, and a serialized row can be styled in the inspector.")]
        [SerializeField] GoalRow[] rows = new GoalRow[0];

        [Tooltip("Leave empty to load Resources/ObjectiveIconSet.")]
        [SerializeField] ObjectiveIconSetSO iconSet;

        [Tooltip("The channel a time monitor raises seconds-remaining on when the clock is NOT " +
                 "the mode's objective (Friction). Leave empty to load " +
                 "Resources/Channels/TurnClockChannel - no per-scene wiring, the same way the " +
                 "icon set is found.")]
        [SerializeField] ScriptableEventString clockChannel;

        /// <summary>Resources path of the secondary clock channel.</summary>
        public const string ClockChannelPath = "Channels/TurnClockChannel";

        [Tooltip("The channel a mode raises the LOCAL pilot's remaining lives on, when a mode can " +
                 "take one (Friction's hunters). Leave empty to load " +
                 "Resources/Channels/CatchLivesChannel - no per-scene wiring, like the clock.")]
        [SerializeField] ScriptableEventString livesChannel;

        /// <summary>Resources path of the secondary lives channel.</summary>
        public const string LivesChannelPath = "Channels/CatchLivesChannel";

        [Header("Content")]
        [Tooltip("What to call the objective when the mode publishes a value that is not a count " +
                 "- the six time-limited scenes. Their monitor raises a clock string, so the row " +
                 "shows it verbatim with no target and no progress bar.")]
        [SerializeField] string clockLabel = "Time remaining";

        [Tooltip("What to call the lives row. Blank it to hide the row even while a mode publishes.")]
        [SerializeField] string livesLabel = "Lives";

        readonly List<GoalEntry> _entries = new();

        /// <summary>The goals as last drawn - the pause window's summary reads them.</summary>
        public IReadOnlyList<GoalEntry> Entries => _entries;

        static IGoalSource s_source;
        static readonly List<GoalStack> s_live = new();
        int _drawnRevision = int.MinValue;

        /// <summary>The mode drawing its own rows, or null (every mode but Tandava): see <see cref="IGoalSource"/>.
        /// Setting it rebuilds every live stack.</summary>
        public static IGoalSource Source
        {
            get => s_source;
            set { s_source = value; RefreshAll(); }
        }

        /// <summary>Rebuild every live stack now (a source's rows changed between monitor ticks - a new form).</summary>
        public static void RefreshAll()
        {
            for (int i = s_live.Count - 1; i >= 0; i--)
                if (s_live[i]) s_live[i].Rebuild();
                else s_live.RemoveAt(i);
        }

        void OnEnable()
        {
            if (!s_live.Contains(this)) s_live.Add(this);
            if (clockChannel == null) clockChannel = Resources.Load<ScriptableEventString>(ClockChannelPath);
            if (clockChannel != null) clockChannel.OnRaised += SetClockPayload;
            if (livesChannel == null) livesChannel = Resources.Load<ScriptableEventString>(LivesChannelPath);
            if (livesChannel != null) livesChannel.OnRaised += SetLivesPayload;
        }

        void OnDisable()
        {
            s_live.Remove(this);
            if (clockChannel != null) clockChannel.OnRaised -= SetClockPayload;
            if (livesChannel != null) livesChannel.OnRaised -= SetLivesPayload;
        }

        ScoringMetric? _metric;
        int _target;
        bool _secondsMode;
        string _payload = string.Empty;
        string _clockPayload = string.Empty;
        string _livesPayload = string.Empty;

        void Awake()
        {
            if (iconSet == null) iconSet = ObjectiveIconSetSO.Load();
            Rebuild();
        }

        /// <summary>
        /// Point the stack at a mode's scoring metric and target. Idempotent, and safe to call
        /// before the game config has synced - a null metric means "not known yet", which hides
        /// the stack rather than naming another mode's objective.
        /// </summary>
        public void SetObjective(ScoringMetric? metric, int target, bool secondsRemaining = false)
        {
            _metric = metric;
            _target = target;
            _secondsMode = secondsRemaining;
            Rebuild();
        }

        /// <summary>
        /// The turn monitor's own readout, verbatim. What it MEANS is not knowable from the string
        /// - every monitor publishes a bare integer, a time monitor included - so the reading is
        /// decided by <see cref="SetObjective"/>'s secondsRemaining, off the monitor's own
        /// declaration.
        /// </summary>
        public void SetMonitorPayload(string payload)
        {
            _payload = payload ?? string.Empty;
            // The HUD blanks the objective channel at turn end and on replay. A clock that
            // stopped ticking, or a lives count for a turn that is over, would otherwise outlive
            // the turn it was describing.
            if (_payload.Length == 0)
            {
                _clockPayload = string.Empty;
                _livesPayload = string.Empty;
            }
            Rebuild();
        }

        /// <summary>
        /// The LOCAL pilot's remaining lives, raised on <see cref="livesChannel"/> by a mode that can
        /// take one. Drawn as the quietest row, under the objective and the clock — it is a standing
        /// state rather than a thing to race, so it must never outrank either.
        /// </summary>
        public void SetLivesPayload(string payload)
        {
            _livesPayload = payload ?? string.Empty;
            Rebuild();
        }

        /// <summary>
        /// Seconds remaining from a time monitor that is NOT the objective, raised on
        /// <see cref="clockChannel"/>. Drawn as the secondary row while the primary is a count;
        /// ignored while the primary IS the clock, so a scene can never show two clocks.
        /// </summary>
        public void SetClockPayload(string payload)
        {
            _clockPayload = payload ?? string.Empty;
            Rebuild();
        }

        /// <summary>
        /// The local pilot's domain colour, for the win condition's progress bar. Null = no
        /// domain (the rows fall back to their token).
        /// </summary>
        public void SetAccent(Color? accent)
        {
            if (rows == null) return;
            for (int i = 0; i < rows.Length; i++)
                if (rows[i] != null) rows[i].SetAccent(accent);
        }

        /// <summary>
        /// Draw an explicit list of goals, entry 0 first. Nothing authors a multi-goal list yet -
        /// a ScoringRuleSO names exactly one objective, the one that ends the turn - so this is
        /// the seam a mode-authored list plugs into, and the layout below already handles it.
        /// </summary>
        public void SetGoals(IReadOnlyList<GoalEntry> goals)
        {
            _entries.Clear();
            if (goals != null)
                for (int i = 0; i < goals.Count; i++) _entries.Add(goals[i]);
            Draw();
        }

        void Rebuild()
        {
            _entries.Clear();

            // a mode that words its own goals draws them instead of the metric row
            var source = s_source;
            if (source != null)
            {
                if (source.TryGetGoals(_entries))
                {
                    Draw();
                    int revision = source.Revision;
                    if (revision != _drawnRevision)
                    {
                        // a new revision is something to look at - but not the first one a stack ever draws (arriving
                        // at a value is not something that just happened)
                        if (_drawnRevision != int.MinValue && rows is { Length: > 0 } && rows[0]) rows[0].Punch();
                        _drawnRevision = revision;
                    }
                    return;
                }
                _entries.Clear();
            }

            if (!string.IsNullOrEmpty(_payload))
            {
                if (_secondsMode)
                {
                    // Seconds, so it gets its own label and no glyph - naming it after the metric
                    // would read as "Collect crystals 1:12". Formatted here because the monitor
                    // publishes a bare integer.
                    _entries.Add(GoalEntry.Text(null, clockLabel, FormatClock(_payload)));
                }
                else if (_metric.HasValue && _target > 0 && int.TryParse(_payload, out int remaining))
                {
                    Sprite glyph = iconSet != null ? iconSet.For(_metric.Value) : null;
                    string label = iconSet != null ? iconSet.LabelFor(_metric.Value) : string.Empty;
                    // The monitor publishes what is LEFT; the row shows what is DONE.
                    int current = Mathf.Clamp(_target - remaining, 0, _target);
                    _entries.Add(GoalEntry.Count(glyph, label, current, _target));
                }
                // else: a count we cannot NAME (the config has not synced, or the mode's rule
                // publishes no target). Draw nothing rather than a bare number under a borrowed
                // label - an unlabelled count is the thing the ring was retired for.
            }

            // The secondary clock. Appended AFTER the objective so it takes the quieter rank;
            // when the objective cannot be drawn yet it is simply the only row, which beats
            // hiding the one thing the mode can say.
            if (!_secondsMode && !string.IsNullOrEmpty(_clockPayload))
                _entries.Add(GoalEntry.Text(null, clockLabel, FormatClock(_clockPayload)));

            // Lives last, so it is quieter than both the objective and the clock. The mode publishes
            // the local pilot's own count, so this row is per-machine and needs no server round trip.
            if (!string.IsNullOrEmpty(_livesPayload) && !string.IsNullOrEmpty(livesLabel))
                _entries.Add(GoalEntry.Text(null, livesLabel, _livesPayload));

            Draw();
        }

        /// <summary>Seconds as m:ss. A bare "72" is what the ring showed; this is why it went.</summary>
        static string FormatClock(string payload)
        {
            if (!int.TryParse(payload, out int seconds) || seconds < 0) return payload;
            return $"{seconds / 60}:{seconds % 60:00}";
        }

        void Draw()
        {
            if (rows == null) return;

            for (int i = 0; i < rows.Length; i++)
            {
                var row = rows[i];
                if (row == null) continue;

                if (i >= _entries.Count) { row.Hide(); continue; }

                var e = _entries[i];
                var rank = i == 0 ? GoalRank.Primary : GoalRank.Secondary;
                if (e.IsCount)          row.ShowCount(e.Glyph, e.Label, e.Current, e.Target, rank);
                else if (e.HasFraction) row.ShowProgress(e.Glyph, e.Label, e.RawValue, e.Fraction, rank);
                else                    row.ShowText(e.Glyph, e.Label, e.RawValue, rank);
            }
        }
    }
}
