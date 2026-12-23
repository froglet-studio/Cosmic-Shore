using System;
using System.Collections.Generic;
using System.Linq;
using Amoebius;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Engine;
using CosmicShore.Engine.SceneManagement;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using GamePlayer = CosmicShore.Gameplay.Player;
using Object = CosmicShore.Engine.Object;

namespace CosmicShore.Player
{
    /// <summary>
    /// The control port's <c>toybox QUERY</c>: the game's Toy Box set up the way a link asks and handed over flying
    /// (Shombith, 2026-12-23: "play any feature in the toy box from here"; the Froglet Atlas's workbenches send it through
    /// the Hub's warm engine). It goes to the main menu, enters freestyle and presses the toys' own options, the ones the
    /// Toy Box window lists (<see cref="IToyShellSurface.BuildShellOptions"/>): vessel, domain, cell, creature or plant,
    /// then a wander or a painting. So a toy stays the one authority on what it offers and does, and a name it does not
    /// offer is reported (<see cref="Notes"/>), never forced. Only the element levels are set and not pressed: the
    /// Element Charger adds five petals a press, and a bench asks for an exact level.
    /// </summary>
    internal static class ToyBoxRun
    {
        enum Step { Idle, Menu, Freestyle, Home, Vessel, Domain, Cell, Life, Levels, Toy, Flying, Stopped }

        // A step that waits on the game (a swap, a blend) gives up after this much of both: seconds alone would fail a
        // machine that draws a few frames a second, frames alone would hurry one that draws hundreds.
        const double StepSeconds = 20;
        const int StepFrames = 240, SettleFrames = 90;

        static ToyBoxPlan _plan;
        static Step _step;
        static bool _pressed, _used;
        static object _selector;       // the Cell Selector _menuCell was read from: a new menu has a new one
        static string _menuCell = "";
        static int _stepFrame = -1, _menuSince = -1;
        static long _stepAt;
        static readonly List<string> _notes = new();
        static readonly List<ToyShellOption> _options = new();

        /// <summary>idle, one of the steps on the way (menu, freestyle, vessel, domain, cell, life, levels, toy), flying
        /// (set up, the person has the stick), or stopped (it could not start; <see cref="Notes"/> says why).</summary>
        public static string Phase => _step.ToString().ToLowerInvariant();

        /// <summary>True while a set-up is on its way: a hidden warm player must not idle then.</summary>
        public static bool Busy => _step is not (Step.Idle or Step.Flying or Step.Stopped);

        /// <summary>What could not be set the way the link asked, in words a person can read; empty when all of it was.</summary>
        public static string Notes => string.Join(" ", _notes);

        /// <summary>True while the player is on the way out of freestyle, back to the menu: a card must wait for it.</summary>
        public static bool Leaving { get; private set; }

        public static bool Begin(string query)
        {
            var plan = ToyBoxPlan.Parse(query, out string error);
            if (plan == null) { Console.WriteLine($"[toybox] {error}"); return false; }
            ArcadeAutoStart.Cancel();
            _plan = plan; _notes.Clear(); Leaving = false; _menuSince = -1;
            Go(Step.Menu);
            Console.WriteLine($"[toybox] {(plan.Vessel.Length > 0 ? plan.Vessel : "the vessel being flown")}: setting up");
            if (ArcadeAutoStart.MenuSeen && !OnMenu) ArcadeAutoStart.ReturnToMenu();
            return true;
        }

        /// <summary>Forget the set-up and give freestyle back to the menu, which also ends a wander or a painting run.</summary>
        public static void Leave()
        {
            _plan = null;
            Go(Step.Idle);
            Leaving = OnMenu && Freestyle is { } f && f.IsInFreestyle;
        }

        public static void Tick(int frame)
        {
            if (Leaving) { TickLeaving(); return; }
            if (!Busy) return;
            if (_stepFrame < 0) { _stepFrame = frame; _stepAt = Environment.TickCount64; }
            try { Run(frame); }
            catch (Exception e)
            {
                // A toy that throws costs its own step, as in the game's shuffle: the rest is still set up.
                Console.WriteLine($"[toybox] {Phase}: {e}");
                Note($"The {Phase} step failed.");
                Next();
            }
        }

        static void TickLeaving()
        {
            var f = Freestyle;
            if (!OnMenu || !f || (!f.IsInFreestyle && !f.IsTransitioning)) { Leaving = false; return; }
            if (f.IsInFreestyle && !f.IsTransitioning) f.ToggleTransition();
        }

        static void Run(int frame)
        {
            switch (_step)
            {
                case Step.Menu:
                    if (!OnMenu) { _menuSince = -1; return; }   // a boot, or a game on its way back: no hurry
                    if (_menuSince < 0) _menuSince = frame;
                    if (frame - _menuSince < SettleFrames || MissingOnMenu() is not null)
                    {
                        if (Overdue(frame)) Stop($"The menu did not finish loading: {MissingOnMenu()}.");
                        return;
                    }
                    foreach (var window in Object.FindObjectsByType<ModalWindowManager>(FindObjectsSortMode.None))
                        if (window.IsOpen) window.ModalWindowOut();
                    if (!ReferenceEquals(_selector, Toy<CellSelectorToy>()))
                    {
                        _selector = Toy<CellSelectorToy>();
                        _menuCell = Options<CellSelectorToy>().Find(o => o.IsCurrent)?.Label ?? "";
                        _used = false;
                    }
                    Next();
                    return;

                case Step.Freestyle:
                {
                    var f = Freestyle;
                    if (f && f.IsInFreestyle && !f.IsTransitioning) { Next(); return; }
                    if (f && !f.IsInFreestyle) f.ToggleTransition();   // refused under the boot veil: asked again next frame
                    if (Overdue(frame)) Stop("The game did not hand over the vessel.");
                    return;
                }

                case Step.Home:
                {
                    // a wander left running from the last set-up is ended by its own Come home
                    var live = Options<WanderToy>().Find(o => o.IsCurrent);
                    if (live == null) { Next(); return; }
                    if (!_pressed) Press(live);
                    else if (Overdue(frame)) { Note("The last wander is still running."); Next(); }
                    return;
                }

                case Step.Vessel:
                {
                    if (_plan.Vessel.Length == 0) { Next(); return; }
                    Settle<VesselChangerToy>(frame, o => o.Payload is VesselClassType v && Same(v.ToString(), _plan.Vessel) || Same(o.Label, _plan.Vessel),
                        $"The Vessel Changer does not offer {_plan.Vessel}.", $"{_plan.Vessel} did not arrive.");
                    return;
                }

                case Step.Domain:
                    Settle<DomainChangerToySet>(frame, o => Same(o.Label, _plan.Domain),
                        $"The Domain Changer does not offer {_plan.Domain}.", $"The domain did not change to {_plan.Domain}.");
                    return;

                case Step.Cell:
                {
                    // Choosing the world you are in is the Cell Selector's own reset, so after an earlier set-up the
                    // world is always chosen again: its creatures and trails are not left for the next one.
                    string cell = _plan.Cell.Length > 0 ? _plan.Cell : _used ? _menuCell : "";
                    if (cell.Length == 0) { Next(); return; }
                    Settle<CellSelectorToy>(frame, o => Same(o.Label, cell), $"The Cell Selector does not offer {cell}.",
                        $"The world did not change to {cell}.", evenIfCurrent: _used);
                    return;
                }

                case Step.Life:
                    if (_plan.Life.Length > 0) Release();
                    Next();
                    return;

                case Step.Levels:
                    if (Pilot?.Vessel?.VesselStatus?.ResourceSystem is { } petals && petals)
                        foreach (var (name, level) in _plan.Levels)
                            petals.SetElementLevel(Enum.Parse<Element>(name), level / 10f);
                    else Note("The vessel has no elements to set.");
                    Next();
                    return;

                case Step.Toy:
                    StartToy();
                    Next();
                    return;
            }
        }

        /// <summary>
        /// One toy's setting: press the option unless it already stands, then wait until the toy itself calls it
        /// current. While a swap is on the toy offers nothing, so a name counts as unknown only once it offers others.
        /// </summary>
        static void Settle<T>(int frame, Predicate<ToyShellOption> wanted, string unknown, string stuck, bool evenIfCurrent = false) where T : class
        {
            var offered = Options<T>();
            var option = offered.Find(wanted);
            if (option is { IsCurrent: true } && (_pressed || !evenIfCurrent)) { Next(); return; }
            if (!_pressed && option != null) { Press(option); return; }
            if (offered.Count > 0 && option == null) { Note(unknown); Next(); return; }
            if (!Overdue(frame)) return;
            Note(stuck);
            Next();
        }

        /// <summary>Releases the creature or plant, and stands the vessel off it, facing it.</summary>
        static void Release()
        {
            var species = Options<SpawnMatrixToy>().Where(IsLife)
                .SelectMany(k => k.Expand()).FirstOrDefault(s => Same(s.Label, _plan.Life));
            if (species == null) { Note($"The Spawn Matrix does not offer {_plan.Life}."); return; }
            var forms = species.Expand();
            var form = _plan.LifeElement.Length == 0 ? forms.FirstOrDefault() : forms.Find(o => Same(o.Label, _plan.LifeElement));
            if (form == null) { Note($"{species.Label} has no {_plan.LifeElement} form."); return; }
            Press(form);
            var made = form.WorldAnchor?.Invoke();
            if (made) Face(made, form.WorldAnchorRadius);
        }

        static void StartToy()
        {
            if (_plan.Toy == ToyBoxPlan.Toys.None) return;
            if (_plan.Toy == ToyBoxPlan.Toys.Painting)
            {
                var painting = Options<PaintingGalleryToy>().Find(o => o.Payload is PaintingDefinitionSO p && Same(p.PaintingId, _plan.Painting));
                if (painting == null) Note("The gallery does not have that painting.");
                // A finished canvas offers Share and Repaint. Repaint clears it, and that is for the person to press.
                else if (painting.Apply == null) Note($"{painting.Label} is already finished here. To paint it again, choose Repaint in the Toy Box.");
                else if (!painting.IsCurrent) Press(painting);
                return;
            }
            string label = _plan.Toy == ToyBoxPlan.Toys.WanderArk ? WanderToy.WithArkLabel : WanderToy.WithoutArkLabel;
            var wander = Options<WanderToy>().Find(o => o.Label == label);
            if (wander?.Apply == null) Note("Wander is not ready here.");
            else Press(wander);
        }

        static void Press(ToyShellOption option)
        {
            Console.WriteLine($"[toybox] {Phase}: {option.Label}");
            _pressed = true;
            if (_step is Step.Life or Step.Toy) _used = true;
            option.Apply?.Invoke();
        }

        /// <summary>
        /// Stands the vessel off a released creature on the side of the world's centre and faces it, as the Toy Box's own
        /// Navigate does (ToyConfigureModal.PlaceVesselAt), with the game's own arrow to it once it is off screen.
        /// </summary>
        static void Face(Transform target, float radius)
        {
            const float StandOff = 7.2f;   // ToyConfigureModal.arrivalDistanceFactor
            var at = target.position;
            var cell = Cell.FindNearestActiveCell(at);
            var inward = (cell ? cell.transform.position : Vector3.zero) - at;
            float lane = inward.magnitude, reach = Mathf.Max(1f, radius) * StandOff;
            if (lane > 1f) reach = Mathf.Min(reach, lane * 0.8f);
            var stand = at + (lane > 0.03f ? inward / lane : target.forward) * reach;
            Pilot.SetPoseOfVessel(new Pose(stand, Quaternion.LookRotation(at - stand, Vector3.up)));
            ToyNavigationBeacon.PointAt(target, radius, _plan.Life, Pilot, Freestyle);
        }

        /// <summary>
        /// <c>toybox options</c>: every name a link may use, as the toys themselves offer them now. The Froglet Atlas
        /// lists the same names from the game's assets; this is what to compare them with.
        /// </summary>
        public static bool PrintOptions()
        {
            if (MissingOnMenu() is { } missing) { Console.WriteLine($"[toybox] {missing}"); return false; }
            void Row(string key, IEnumerable<string> names) => Console.WriteLine($"{key}: {string.Join(" | ", names)}");
            Row("vessel", Options<VesselChangerToy>().Select(o => o.Payload is VesselClassType v ? v.ToString() : o.Label));
            Row("domain", Options<DomainChangerToySet>().Select(o => o.Label));
            Row("cell", Options<CellSelectorToy>().Select(o => o.Label));
            foreach (var kingdom in Options<SpawnMatrixToy>().Where(IsLife).ToList())
                Row("life, " + kingdom.Label, kingdom.Expand().Select(s => s.Label));
            Row("toy=painting", Options<PaintingGalleryToy>().Where(o => o.Payload is PaintingDefinitionSO)
                .Select(o => ((PaintingDefinitionSO)o.Payload).PaintingId));
            return true;
        }

        static bool IsLife(ToyShellOption kingdom) => kingdom.Label is "Fauna" or "Flora";

        // ── what is asked of the game ─────────────────────────────────────────

        static bool OnMenu => (SceneManager.GetActiveScene()?.name ?? "") == ArcadeAutoStart.MenuScene;

        static MenuCrystalClickHandler Freestyle => Object.FindAnyObjectByType<MenuCrystalClickHandler>();

        static IPlayer Pilot => Object.FindObjectsByType<GamePlayer>(FindObjectsSortMode.None).FirstOrDefault(p => p.IsLocalUser);

        static IToyShellSurface Toy<T>() where T : class =>
            ToyShellRegistry.Surfaces.FirstOrDefault(s => s is T && (s is not Object o || o) && s.ShellAvailable);

        /// <summary>What the toy offers right now: empty while it is not there, or is in the middle of a swap.</summary>
        static List<ToyShellOption> Options<T>() where T : class
        {
            _options.Clear();
            Toy<T>()?.BuildShellOptions(_options);
            return _options;
        }

        /// <summary>What the menu still lacks before a toy can be pressed; null when it is ready.</summary>
        static string MissingOnMenu() =>
            Pilot?.Vessel == null ? "there is no vessel yet"
            : !Freestyle ? "there is no way into freestyle"
            : Toy<VesselChangerToy>() == null ? "the toys are not out yet"
            : null;

        static bool Same(string a, string b) => string.Equals(a?.Trim(), b, StringComparison.OrdinalIgnoreCase);

        // ── the steps ─────────────────────────────────────────────────────────

        static void Go(Step step) { _step = step; _pressed = false; _stepFrame = -1; }

        static void Next()
        {
            Go(_step + 1);
            if (_step == Step.Flying) Console.WriteLine($"[toybox] flying{(_notes.Count > 0 ? ". " + Notes : "")}");
        }

        static void Stop(string why) { Note(why); Go(Step.Stopped); Console.WriteLine($"[toybox] stopped. {why}"); }

        static void Note(string text) { _notes.Add(text); }

        static bool Overdue(int frame) => frame - _stepFrame > StepFrames && Environment.TickCount64 - _stepAt > StepSeconds * 1000;
    }
}
