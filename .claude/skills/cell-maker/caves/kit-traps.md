# What the kit takes away, and how to keep it

Part of [CAVES.md](../CAVES.md). Each line was learned by drawing it wrong first; the name in brackets is the cave it came from, so
open that file in `Tools/Build/cell_kit/cells/` when you want the code. Add yours at the end, in this form.

- **Lay the thin telling part first.** Where two prisms clip, the later one goes, so rims and ribs laid after their wall vanish: Cenotes kept
  169 of 758 edge pieces. `Q.first(w, "rim")` at the end of `build` puts a part ahead of the rest. Make a small crystal one solid prism:
  plates on a thing under 30 wide clip each other away.
- **Read the `refused:` line of `cell.py write`.** It still says OK. Five caves had lost a floor, a rim or a roof that way: 691 of 691 pieces in one.
- Two sets of crossing rods need about 24 units between them, or the overlap check takes most of the second set and leaves loose bits.
- **A small round thing seen from close by must be solid** (One More Ladle, 2026-12-25): stones made as shells of small panes looked hollow as soon as
  panes clipped each other. Three slabs of four prisms, each turned an eighth of a turn on the one below, make a rock, lose nothing and cost 12.
- **Compare a batch with itself, and again before it lands** (2026-12-26): eight of 157 caves were doubles. Three pairs were drawn twice within the batch, and five were places that another thread had landed since. Run `cell.py near` over every file of the branch just before the merge.
- **`cell.py near` says READ for a reason**: a stone wearing a pothole was drawn before anyone read The Stone Did All the Work, which came second in its answer at 0.20 and is the same story in other words.
- `draft.py` draws the copy in the checkout before the one in /tmp/next, so copy a changed cell over before you look at it again.
- **Read the two best answers of `near`, also under 0.3** (Number Four Is Humming a Different Tune): it was first drawn as the turbine hall of a dam, and one older cave had the same dam, wheel and kettle at 0.27. The same wheel went into a cavern of fans over a road tunnel.
- **`cell.py write` answers `FAIL - 1 of 4 cells` when one cell passed**, not when one failed, and writes nothing for the rest. Read each cell's own line.
  `fly.py` now ends with an error when the selector does not offer a cell; before, a cell that was never written looked flown.
- **When one team's volume is too large, thin its edges first**: `write` refused the snowball cell until its cyan rims went from 15 thick to 11.

- Never give a drawing function a name that the kit uses (`room`, `at`, `eye`, `window`, `ball`, `FACE`). It fails only later, when the sites are found.
- `write_` takes the size of one DOT, not of one letter. A letter is 6 dots wide, so 15 fits five letters on a board of 480.
- A new key may be in use already: `ls` it in `cell_kit/cells` before drawing, or the pictures you look at are of another cell.
- When one team is thinned hard, look for the team that is short, not for the one that is thinned. Give the short one a band of the big thing, or make its big surfaces thicker (tent canvas 34 instead of 14).
- Each picture is 1 to 2 MB and a container has a fixed allowance: a full disk cuts files short without an error in the file. Delete old flight pictures after a merge.

- A plate's size is (across, thick, along). With the wrong order a wall turns into slats, and neighbours crush each other.
- A cloth that is carried (veil, sheet, carpet) is one smooth slope of plates laid FIRST. Folds down its length make the plates cut into each other, and two thirds of them go.
- A filled disc made of rings eats itself: use one square plate inside a ring.
- Figures in front of a table hide it: stand them at x 320 and start the table at x 600.
- A name can score as free in the search and still be taken: grep for the exact words in `cell_kit/cells` as well.

- **Do not run the ship gates while a flight runs.** `fly.py` shortens the species catalog for its own time, and that gate then fails for no reason.
- **Studs and rivets on a band** must stand clear of it (band's radius plus half its thickness, plus half the stud, plus 2). A small ring round each stud was removed whole, as it cut into the band.
- **After fetching bleeding-edge in a partial clone**, `cell.py write` can hang for minutes while git fetches cell files one at a time. Fetch the missing blobs in one go first (`git fetch --stdin` with their ids).

- **`w.ring(c, axis, r, long, thick, n, team)`: the fourth number is the length ALONG the axis, the fifth is how thick it is outward.** Swapped, a roll or a tape comes out as ragged fins.
- **"TEAMS DIFFER" belongs to the cell on the line just above it.** Move one LARGE surface to the light team or the neutral one; small parts do not change the balance.
- **Letters are mirrored** when x offsets run the wrong way for the face they stand on. Look at one word before drawing the rest.
- **Rings of confetti or teacups hide the picture.** Choose streams, and a thin mote (Needles, Pencil, Shaving), for a cell with small things in it.
- **A plate on a door that stands ajar** (handle, sign) is moved out along the DOOR's own face, not the wall's.

- **Marks on the front of the core that vanish were in a pilot's starting place.** `room.open_starts` takes out the prisms in the way, and which ones changes with everything else in the cell. Set the mark flush (middle at 508, not 530 or more) and keep it inside 0.45 of the outline.
- **A numeral is made of straight bars** (seven-bar digits), 74 wide, on the curve of the core. Curved strokes cut into themselves at the bends. Plus x is LEFT on the screen: a 3 has its uprights at minus x.
- **A thin ring at `Z * 205`, radius 516 to 524,** makes the core a coin, a lamp, a clock or a door knob from every side at once.
- **A crowd over 11,000 prisms**: fewer prisms to a person before fewer persons. `walker(..., hat=None)` where something else sits on the head.

- **A handle or an arm that goes sideways** must show its broad face: give `w.plate` the normal Z, not the cross of its own direction with Z, or the pilot sees a line.
- **An arrow head that touches its shaft loses its tip**, because the later prism yields. Stop the shaft short and draw the tip first.

- **The three teams must come out within about five in a hundred of each other**, whatever the picture wants. Move one large plain surface (a floor, one wall stripe, a roof) to the lightest team. Never trim the picture to get there.
