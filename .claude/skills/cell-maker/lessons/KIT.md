# What the kit does with a prism, and its traps

Read before the first `write`, and when one refuses something. Part of [cell-maker](../SKILL.md). One lesson a point, each from a cell that was drawn, flown and looked at.
Add a new one here, not in SKILL.md, and only if none of these already says it.

- Lay at 430 or more from the middle: `keep` refuses a prism whose corner is under 416, and a whole floor can vanish without
  an error. A plate at 431 with a side over 25 is refused, so ground needs 416, half its diagonal and a little more. `look`, `form` and
  `write` name each part that lost prisms (`refused: crust 900 of 1,200`): read that line before you wonder where a floor went.
- **A thick rod on the core** needs a radius of 419 plus half its diagonal.
- Count by part before trimming (`collections.Counter(w.tag)`), then cut what is many, small and far from the line.
- **A plate near the core stands at 416 plus half its diagonal**: a floor of 90-unit keys had to go to 471.
- **`detail.panes` with `facet(..., fill=False)`** cuts any outline into cells that meet edge to edge and leaves some open: wings, leaded glass.
- **`W.resample(P, step)` takes a spacing, not a count.** Name windows, hoops and sites by course only after printing `len(P)`.
- **`cell.py lost <key>` finds the parts that are not there.** Of two prisms that clip, the kit shrinks and then removes the later one.
  A survey on 2026-12-24 found a woodpecker with no wings, an owl without most of its eyes and an avenue with a third of its leaves. `look`, `form` and
  `write` print a NOTE for any part that loses a quarter. The usual cures: lay the small telling part (eye, tooth, ear) BEFORE the hide it sits on, or
  lift it off the surface by half its thickness; give overlapping leaves a layer each (offset along the normal by more than their thickness);
  make nested petals and leaves patches of one bowl round a shared middle, with angles that add up to less than a full turn (3,206 prisms lost
  before, 58 after, in the Cabbage Patch).
- **`wood.sheet(w, f, us, vs, dom, skip)` lays any surface as one grid**, so nothing in it overlaps: a bract, a sail, a torn banner, a bowl. `skip` leaves out
  the windows and doors. Prefer it to scattering plates over a curve.
- **Read the "refused: part n of m" lines of every `write`.** Each one is a hole. Thirty-four parts had gone missing this way, eleven of them whole:
  Bracket Wood had no crowns and the great bat hung from nothing. A part that loses over a quarter now fails the cell; if the ball is meant to
  slice it, name it in `CUT`. A flat tile fits from about 424 up, a leaning one needs half its length more.
- **`w.plate` takes the full width, thickness and length, never halves.** Halves turn rings, arches and wheels into dotted beads.
- **To make plates lap without losing any, give neighbours different heights.** `add` takes away prisms that cross, so wheels laid like scales on one ball come out ragged. Overdressed gives each wheel the lowest of a few levels, 46 apart, that none of its nearest neighbours has, and then draws them wide enough to overlap: nothing is lost and the suit looks closed.
- **Judge old cells in the running game, not by a number.** Of ten the measures called suspect, six were fine when flown. And a flight after a failed `write` shows the OLD cell: read for "OK" first.
- **`cell.py names` prints how many open pull requests it read.** It once read only the newest hundred of 254 and said nothing. If that number looks small, do not trust a "not found".
- **Two numbers from the golden ratio are one number.** An angle of `i * W.GOLDEN` with a height or distance of `(i * 0.618) % 1` puts everything on one spiral arm; `W.fibonacci` takes its angle the same way. Use `(i * 0.7549) % 1` for the second one. The forests found it as small parts that clip each other. In seven older cells, mended as a trial, the pictures did not change, so it is a rule for new cells and no reason to rewrite old ones.
- **Skins are made of plates that nearly touch.** On a ball of radius r with n plates from `W.fibonacci(n)`, neighbours stand about 3.5 r / sqrt(n) apart: make each plate four fifths of that or more. Smaller, and a surface turns into a cloud of squares.
- **`P(s, y, g)` in a helper gives a place in the world, not a size.** Do sums on plain `np.array` and turn them into places last, or the thing comes out skewed.
- **A NAME has at most 58 characters.** The Toy Box looks up none over 60; `cell.py` refuses a longer one, and `fly.py` now says when the game did not take a cell instead of filming the one before it.
- **Do not name a function after a module.** The top of a cell file imports `room` and `land`; a function called `room` in the same file breaks the check with "no attribute 'open_starts'". The same goes for `KEY`, which is the cell's own name.
- **A cell that failed `cell.py write` still flies as its last good version.** Read the OK before believing a photograph from the running game.
- **`cell.py near` takes the whole batch at once**, `near a.py b.py c.py`: eight ideas in 40 seconds. It reads every story once, so one run for each file is eight times the work.
- **A colour is JADE, RUBY, GOLD or BLUE, never True, False or None.** `hat=k == 0` gave hats of domain 0. The game throws at the first such prism and lays
  nothing after it, so a whole turnip was missing with no word on the screen. The kit now refuses it. If a flown cell lacks its largest part, read
  `HALF BUILT` in fly.py's output before you redraw anything: the picture from `cell.py look` was whole all along.
- **Give a flight the machine to itself**, or at least compare its `LiveVolume` with the volume `cell.py write` printed.
- **Letters, digits and clock hands come out mirrored if you lay them the usual way.** The game is left-handed: for somebody who looks along f with u up, right is `cross(u, f)`. A sign faces its reader,
  so in the sign's own axes (normal n, up u) the reader's right is `cross(n, u)`. Check with a 9 or a P, which look wrong at once.
- **Plates that cross at one point take each other out.** A star is five short spokes that start a little way out from the middle, and a small hoop needs a radius of 18 or more with six sides, or its plates go.
- **A plate laid along a bend must be no longer than its step along the bend**, or every second one is removed.
- **"111 of the 148 prisms clip what was laid before them"**: when the count is a small multiple of what you meant to lay,
  the line stands inside a loop and lays the part again on top of itself. Look there before you move anything.
- **Take the floor from `floors.py`, and not the one the last cell had.** `floors.lay(w, "floes", FY - 6, "that is the ice", MAIN, SECOND)`: twenty kinds (planks, bricks, herringbone, harlequin, rug, rings, sunflower, rays, whirl, star, scales, floes, furrows, ripples, stones, street, plots, lattice, plait, steps). `python3 Tools/Build/cell_kit/floors.py /tmp/floors.png` draws them all. 188 cells had been given one chequered floor, and side by side they were one cell with different toys on it: the floor is the largest thing in the first picture and its outline is what the eye keeps. MAIN goes to the lightest team; try both orders of the other two.
- **Take people, animals and pots from `figures.py`; do not copy them into the cell.** `from figures import man, on, sit, tube` and then `ball, hd, dog, spin = on(w, "ball", "hd", "dog", "spin")`.
  `man` and `sit` make somebody, `hd` gives them a face and hair, `dog` and `horse` are ready to go, `beast` is anything else on four legs, `tube` is a thick
  thing with a bend in it, `spin` turns a pot, a bell or a skirt on a wheel, `rows` lays a great ball in tidy courses. Hundreds of the small worlds carried
  their own copy of these; a cell that takes them from the kit is a third as long and builds exactly the same prisms.
- **`spin` with a colour of None leaves a gap**: open a pot at the front with `None if math.sin(a) < -0.4 else DOM`.
- **The `hoop` helper copied from cell to cell takes (tall, thick), and works out the length along the ring itself.** Give it the length and it makes blocks that clip each other. To lay a ring flat (a clock face, a table, a hat brim) pass `tilt=99`; its `flat` squashes the ring and does not lay it down.
