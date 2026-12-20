#if UNITY_EDITOR || DEVELOPMENT_BUILD
// Editor and development builds only: this is a test harness (it hands the pilot's hull to the AI through
// PilotControl, which is compiled out of release builds for fair play). Docs/CONDITIONAL_COMPILATION.md Pattern 2.
using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using UnityEngine.UI;

namespace CosmicShore.RealPlay
{
    /// <summary>
    /// Sets up a match on the real launch panel the way a player does: every change is a press of one of the panel's
    /// own buttons (<c>Button.onClick</c>, the event a pointer or a pad's Submit raises), and a button that is hidden
    /// or not interactable is not pressed. It never writes the panel's config or <c>GameDataSO</c>.
    /// <para>A seeded <see cref="Random"/> picks the presses, so a setup is reproduced from its seed. One press per
    /// <see cref="Step"/>, so the panel redraws (and a domain request reaches the server) between presses.</para>
    /// </summary>
    public sealed class RealPlayPanelDriver
    {
        enum Kind { Intensity, AddAi, KickAi, OwnTeam, AiTeam, CardLevel, SeatLevel, OwnHull, AiHull }

        // Adding an AI and moving seats between teams are drawn more often than a kick, so a random setup tends to
        // a fuller, mixed lobby (the rosters where a wrong seat shows) rather than back to one pilot.
        static readonly Kind[] Weighted =
        {
            Kind.Intensity, Kind.Intensity,
            Kind.AddAi, Kind.AddAi, Kind.AddAi,
            Kind.KickAi,
            Kind.OwnTeam, Kind.AiTeam, Kind.AiTeam,
            Kind.CardLevel, Kind.SeatLevel, Kind.SeatLevel,
            Kind.OwnHull, Kind.AiHull,
        };

        static readonly Domains[] Teams = { Domains.Jade, Domains.Ruby, Domains.Gold };
        static readonly AIDifficulty[] Levels = { AIDifficulty.Easy, AIDifficulty.Medium, AIDifficulty.Hard, AIDifficulty.Legendary };

        readonly ArcadeGameConfigureModal _modal;
        readonly Random _rng;
        readonly List<string> _actions;
        int _stepsLeft;
        // A press that needs a seat selected first is two or three presses; the rest wait here.
        readonly Queue<Func<bool>> _pending = new();

        public RealPlayPanelDriver(ArcadeGameConfigureModal modal, int seed, int steps, List<string> actions)
        {
            _modal = modal;
            _rng = new Random(seed);
            _stepsLeft = steps;
            _actions = actions;
        }

        ArcadeLaunchPanel Panel => _modal ? _modal.ActiveLaunchPanel : null;

        /// <summary>One press. Returns false once the setup is finished.</summary>
        public bool Step()
        {
            if (!Panel) return false;
            if (_pending.Count > 0) { _pending.Dequeue()(); return true; }
            if (_stepsLeft <= 0) return false;
            _stepsLeft--;

            // A few draws, so a step whose control this card does not offer falls through to one it does.
            for (int attempt = 0; attempt < 12; attempt++)
                if (Plan(Weighted[_rng.Next(Weighted.Length)])) return true;
            return true;
        }

        bool Plan(Kind kind)
        {
            switch (kind)
            {
                case Kind.Intensity: return PressIntensity();
                case Kind.AddAi: return PressAddAi();
                case Kind.KickAi: return PressKick();
                case Kind.OwnTeam: return PlanTeam(ai: false);
                case Kind.AiTeam: return PlanTeam(ai: true);
                case Kind.CardLevel: return PlanLevel(seat: false);
                case Kind.SeatLevel: return PlanLevel(seat: true);
                case Kind.OwnHull: return PlanHull(ai: false);
                case Kind.AiHull: return PlanHull(ai: true);
            }
            return false;
        }

        // ── Intensity ────────────────────────────────────────
        bool PressIntensity()
        {
            var open = new List<IntensitySelectButton>();
            foreach (var pip in Panel.IntensityButtons)
                if (pip && pip.IsActiveLevel && !pip.IsLocked && !pip.IsSelected && pip.gameObject.activeInHierarchy) open.Add(pip);
            if (open.Count == 0) return false;
            var target = open[_rng.Next(open.Count)];
            bool pressed = target.TryGetComponent(out Button button) && Press(button, $"intensity {target.Intensity} (the row's pip)");
            if (!target.IsSelected)
            {
                // The pip's own Select() is what its Button's onClick is wired to in the prefab.
                target.Select();
                _actions.Add($"intensity {target.Intensity} (IntensitySelectButton.Select: " +
                             (pressed ? "the pip's onClick did not light it" : "the pip has no pressable Button") + ")");
            }
            return true;
        }

        // ── Seats ────────────────────────────────────────────
        bool PressAddAi()
        {
            var ways = new List<(Button button, string what)>();
            var lineup = Panel.SeatLineup;
            if (lineup)
                for (int i = 0; i < lineup.PedestalCount; i++)
                {
                    var seat = lineup.Pedestal(i);
                    if (seat && seat.IsOpenSeat && Pressable(seat.SeatButton)) ways.Add((seat.SeatButton, $"add AI (open seat {i + 1})"));
                }
            foreach (var tile in Panel.DomainTiles)
                if (tile && Pressable(tile.AddAIButton)) ways.Add((tile.AddAIButton, $"add AI on {tile.Domain} (the tile's + AI)"));
            if (ways.Count == 0) return false;
            var way = ways[_rng.Next(ways.Count)];
            return Press(way.button, way.what);
        }

        bool PressKick()
        {
            var seats = TakenSeats(ai: true, s => Pressable(s.KickButton));
            if (seats.Count == 0) return false;
            var seat = seats[_rng.Next(seats.Count)];
            // The picked seat moves with a kick, so give the panel back to the pilot's own seat afterwards.
            bool pressed = Press(seat.KickButton, $"kick AI {seat.AiOrdinal} (its x)");
            _pending.Enqueue(SelectOwnSeat);
            return pressed;
        }

        // ── Teams ────────────────────────────────────────────
        bool PlanTeam(bool ai)
        {
            var card = Panel.SeatCard;
            var seats = TakenSeats(ai, s => Pressable(s.PickButton));
            if (seats.Count == 0) return false;
            var seat = seats[_rng.Next(seats.Count)];
            var team = Teams[_rng.Next(Teams.Length)];
            string who = ai ? $"AI {seat.AiOrdinal}" : "own seat";

            if (!card)
            {
                // No seat card: the pilot's own team is a domain tile's press; an AI cannot be moved here.
                if (ai) return false;
                foreach (var tile in Panel.DomainTiles)
                    if (tile && tile.Domain == team && Pressable(tile.Button)) return Press(tile.Button, $"own team {team} (the domain tile)");
                return false;
            }

            _pending.Enqueue(SelectOwnSeat);
            if (ai) _pending.Enqueue(() => Press(seat.PickButton, $"select {who} (its pedestal)"));
            _pending.Enqueue(() =>
            {
                var button = card.DomainButton(team);
                return Pressable(button) && Press(button, $"{who} to {team} (the seat card's team tile)");
            });
            if (ai) _pending.Enqueue(SelectOwnSeat);
            return true;
        }

        // ── AI level ─────────────────────────────────────────
        bool PlanLevel(bool seat)
        {
            var row = Panel.AIDifficultyRow;
            if (!row || !row.gameObject.activeInHierarchy) return false;
            var level = Levels[_rng.Next(Levels.Length)];
            if (!seat)
            {
                _pending.Enqueue(SelectOwnSeat);
                _pending.Enqueue(() => Pressable(row.ButtonFor(level)) && Press(row.ButtonFor(level), $"every AI to {level} (the difficulty row)"));
                return true;
            }
            var seats = TakenSeats(ai: true, s => Pressable(s.PickButton));
            if (seats.Count == 0) return false;
            var target = seats[_rng.Next(seats.Count)];
            _pending.Enqueue(SelectOwnSeat);
            _pending.Enqueue(() => Press(target.PickButton, $"select AI {target.AiOrdinal} (its pedestal)"));
            _pending.Enqueue(() => Pressable(row.ButtonFor(level)) && Press(row.ButtonFor(level), $"AI {target.AiOrdinal} to {level} (the difficulty row)"));
            _pending.Enqueue(SelectOwnSeat);
            return true;
        }

        // ── Hulls (the arena's vessel carousel) ──────────────
        bool PlanHull(bool ai)
        {
            if (Panel is not ArenaLaunchPanel arena) return false;
            int turns = 1 + _rng.Next(3);
            bool forward = _rng.Next(2) == 0;
            if (!Pressable(forward ? arena.NextVesselButton : arena.PrevVesselButton)) return false;
            ConfigureSeatPedestal target = null;
            if (ai)
            {
                var seats = TakenSeats(ai: true, s => Pressable(s.PickButton));
                if (seats.Count == 0) return false;
                target = seats[_rng.Next(seats.Count)];
            }
            string who = ai ? $"AI {target.AiOrdinal}'s hull" : "own hull";
            _pending.Enqueue(SelectOwnSeat);
            if (ai) _pending.Enqueue(() => Press(target.PickButton, $"select AI {target.AiOrdinal} (its pedestal)"));
            for (int i = 0; i < turns; i++)
                _pending.Enqueue(() =>
                {
                    var arrow = forward ? arena.NextVesselButton : arena.PrevVesselButton;
                    return Pressable(arrow) && Press(arrow, $"{who}: {(forward ? "next" : "previous")} (the carousel's arrow)");
                });
            if (ai) _pending.Enqueue(SelectOwnSeat);
            return true;
        }

        /// <summary>An arena card holds Start until the pilot confirms a hull: press the picker's Select.</summary>
        public bool ConfirmVessel()
        {
            if (Panel is not ArenaLaunchPanel arena || !_modal.NeedsVesselConfirmation) return false;
            return Pressable(arena.SelectVesselButton) && Press(arena.SelectVesselButton, "confirm the hull (the picker's Select)");
        }

        /// <summary>Start is held (a mode that needs two teams, with every pilot on one): add an AI, as a player would.</summary>
        public bool TryUnblockStart() => PressAddAi();

        // ── Presses ──────────────────────────────────────────
        bool SelectOwnSeat()
        {
            var own = TakenSeats(ai: false, s => Pressable(s.PickButton));
            // Quiet: giving the panel back to the pilot's own seat sets nothing up.
            if (own.Count > 0) own[0].PickButton.onClick.Invoke();
            return own.Count > 0;
        }

        List<ConfigureSeatPedestal> TakenSeats(bool ai, Func<ConfigureSeatPedestal, bool> usable)
        {
            var seats = new List<ConfigureSeatPedestal>();
            var lineup = Panel ? Panel.SeatLineup : null;
            if (!lineup) return seats;
            for (int i = 0; i < lineup.PedestalCount; i++)
            {
                var seat = lineup.Pedestal(i);
                if (seat && seat.IsTaken && seat.IsAi == ai && usable(seat)) seats.Add(seat);
            }
            return seats;
        }

        public static bool Pressable(Button button) =>
            button && button.gameObject.activeInHierarchy && button.enabled && button.IsInteractable();

        bool Press(Button button, string what)
        {
            if (!Pressable(button)) return false;
            button.onClick.Invoke();
            _actions.Add(what);
            return true;
        }
    }
}
#endif
