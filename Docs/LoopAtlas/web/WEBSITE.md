# The atlas website's own front end (Shombith, 2026-12-12)

Shombith: "if this stays on a website it should definitely look way cooler ... one of the easiest tools for onboarding
and any other tasks." `app/index.html` is that front end, served at `/app/` by the same Worker (`PORT.md`), reading
the same `views/` files the atlas page reads. The classic page stays at `/` until the team picks.

## What it is

- **The planet.** The node you are on is a lit globe. Its children are cells socketed into the surface, each wired to
  the white-hot core by a circuit trace with light running out along it (core design 8, "Circuit mandala", from the
  core variations Shombith picked). A cell shows how much it holds as small moons inside it.
- **Layers.** Diving into a cell flies the camera into it and it becomes the next planet. Every ancestor stays as a
  dashed shell around it, named on its rim, so the depth of a loop reads as the layers of a world.
- **Links as moons.** A node's relations (built by, docs, games, ...) orbit outside the planet; click one to fly there,
  in whatever view owns it (`atlas.json` `xref`).
- **Chrome that floats.** A command bar (`/`) searches every view at once (`views/find.json.txt`). A dock at the bottom
  holds the views on their shelves. One glass card explains whatever you touch, closable, and a bottom sheet on phones.
  The trail at the top is where you are, and each step goes back up.
- **First run.** A welcome, then "What brings you here?" (new, design, vessels, code, testing, what's new), which lands
  you in the view for it, then three tips (tap, dive, search). The Guide button replays it.
- **Themes.** Deep Sea (default), Nocturne, Dart Frog and Photic (light), each setting the page and the canvas
  colours together (`SKINS`). Motion stops under `prefers-reduced-motion`.

Controls: click a cell for its card, click it again (or double-click, scroll up, Enter, or pinch out) to dive, Esc,
Backspace, scrolling down or pinching in goes up a layer, arrow keys walk the cells, `/` searches.

## Files and build

`app/index.html` (one file, no build step) and `app/d3-hierarchy.min.js` (d3-hierarchy 3.1.2, ISC: the circle
packing). `froglet_atlas build --web DIR` copies `app/` to `DIR/app/` and points it at `../views/`.

## Not yet

The Code view (sharded, from the Code Atlas) is left out. Proposing, notes, tests and the other card actions of the
classic page are not here yet: they come with the page provider (`runtime/atlas-runtime.js`) once the team picks this
front end.
