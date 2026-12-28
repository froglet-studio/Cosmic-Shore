# Sharing out the three teams and the pale blue

Read before choosing which part goes to which team, and when `write` says volumes differ. Part of [cell-maker](../SKILL.md). One lesson a point, each from a cell that was drawn, flown and looked at.
Add a new one here, not in SKILL.md, and only if none of these already says it.

- **Colour by angle, in 6 or 9 sectors,** keeps the teams even. Colour by nearest axis can end near half.
- **Give each vein, petal or panel to one team, and count them in threes,** so the teams balance without thinning anything.
- **Rotate the three colours along a repeat** (rib by rib, room by room) when a cell has one subject; give each subject
  its own colour when it has several.
- **One colour to a kind of thing.** Ten older cells striped every limb in all three teams, and nobody could find the animal. `detail.paint(w,
  scale=C, belly=A, leaf=A)`, called last in `build`, gives each part one team and keeps its pale lines. Measure the volume of each part first and share
  the parts out so the teams come out near even: `settle` thins and recolours the heaviest team, and stray tiles of the wrong colour are its mark.
  Give a wall or a body too big for one team scalloped stages (Pitcher) or bands along it (Pangolin's back, flank and belly).
- **Share out teams by weight, not by index**: biggest body first, each to the lightest team so far. Dealt by index, Banyan Court's thinnest team kept
  0.51 of its tiles; dealt by weight, 0.98.
- **Short of one team's volume? Give that team its own thing to be**, not a stripe: Water Bear's purple became the moss's spore capsules
  and the shed skin. The capsules then fill the empty air between ground and wall.
- **Colour an animal by body part, one team a part, with neutral blue only as its border.** The Chameleon in eight bands of three colours
  vanished into its tree; hide, bough and leaves in a colour each, it reads at a glance. Thirty-four striped birds became a flock as twenty
  larger ones, one colour each, all facing one way.
- **When the subject has three kinds, give each kind a team and everything else goes pale.** Where Light Lands: three kinds of cone in three
  colours among pale rods. It is the clearest use of three teams so far, and the pale ones make the colours look brighter.
- **Repaint before you rebuild.** Of 200 older cells looked at together, the ten weakest all had a good form dealt out in three teams. One
  `detail.paint` line each, thing by thing (dragon gold, roofs purple, walls cyan), fixed all ten; no form was changed.
- **Give the ground the team its subject uses least.** An anteater vanished on orange ground that matched its tongue, and stood out on violet.
- **Two sides are two colours, and the ground is the third.** Endgame's chessmen had gold collars on blue and purple bodies and read as jars; one
  colour to a side, the board in gold and pale, and they were chessmen from across the cell. Mind the Gap's two nerves did it from the first draft.
- **Colour by function**: one colour a wheel, or by the way a face points. A change of colour every few pieces is confetti.
- **`cell.py muddle <key>` measures it**: how often neighbours in one part wear different teams (0 is one colour to a region, 0.67 is chance).
- **When one part outweighs the rest, give it two teams and what you ride the third.** One team to all the spires of Rope Bridges failed the balance of
  volumes. Two for the spires and one for every bridge, ledge and pennant passed, and the bridges show from anywhere.
- **Look at a repaint beside the old picture, and undo it if it is no better.** Trees whose twigs and needles mix finely (Spruce Towers) read
  better with one team to a tree.
- **Colour a crowd by material, not by turn.** Trees, soldiers or mills that take the three teams in rotation dissolve into confetti. One team to the
  timber, one to the rock, one to the ore: Old Workings became a mine with a vein to follow. Thirty more woods and towns were cured by one
  `detail.paint` line each on 2026-12-25, with no form changed: bark, leaf and fruit in a wood; wall, tower and roof in a town. `cell.py look` and
  `write` now print a NOTE naming every part that is shared out between all three teams. Before painting, add up each part's volume: the smallest
  team needs about a fifth of the largest, or the volumes cannot be made equal. The cure fails where the plants are thin and tangled (Bramble):
  there, one team to a whole plant reads better than one to a leaf.
- **`cell.py muddle` scores how mixed the colours are inside each part.** Over 0.2, look at the picture. Bands that are the subject may stay (Arches 0.35, Paperfold 0.60); stripes across a body may not: Moth Court's
  moths, Whale Fall's ribs and Contour Peaks' mountains all appeared once each wing, half ribcage or mountain had one colour and pale lines.
- **When one thing is the subject, let nothing else wear its team.** A lost aeroplane was a grey tube among trees until no tree had the
  metal's colour. A wall that is itself a crowd (Plumage, Ripples) hides flowers the same way; Veins does not.
- **A manufactured thing is one colour and white.** A carousel's canvas, a snow globe's base or a thread's beads in all three teams is confetti;
  in one team with pale stripes it is recognised at once, and the next ride along takes the next team.
- **Colour a machine by material**: keys, ink and brass each took one team in Carriage Return, and steel and paper stayed pale. Of many like
  things (ships, kites), each takes one team from end to end. The ground under them goes pale, with a coloured line here and there.
- **Two teams meshed on a third** (The Strainer: purple and orange fingers round a blue pipe) stay clear at any distance, because each team
  keeps to its own strip. A pipe reads from outside by what grips it, and from inside by its rings: 110 u across is the least to fly.
- **An even step picks one kind of site.** `(A, B)[k % 2]` in a loop that steps by 8 sows only A; use `k // 8 % 2`.
- **Pale is for what stands behind the subject or trims it** (a page, a wall, icing, steam), never for the subject itself.
- **Stripes read when a whole row changes colour**, not single plates. Rings on the floor going out from the feet point at the subject.
- **`volumes differ` after a fair-looking layout** usually means the thin team's prisms were dropped for overlapping: spread them out before
  you thicken them. Struts of a truss that cross in pairs lose one of each pair, so stand every second one a little further out.
- **`cell.py muddle` only points.** Three Downs scores worst of all and is right: a step there is one pilot's floor and another's wall, and the
  colour says which. Look at a picture before you recolour.
- **Parts of very different weight cannot each have a team**: the balance step thins the heavy one to a fifth. Give each whole plant, burst or
  gallery one team instead, spread by weight. Something that must be seen inside another (a seed in its husk) needs a team nothing round it wears.
- **When one part is too big for one team, split it where nature does.** Pine trunks alone broke the balance; dark bark below and orange above, as real pines
  have, fixed it and looked better than either (The Crooked Wood). `paint` takes a function of (where, index).
- **A folded or layered thing needs its cut edge drawn.** Cut it open on one side and run one bold line, in one colour, along the whole edge: shelves that read as
  floors became a fold at a glance (What the Breath Is For). Give the two faces of a sheet different colours, so you know which side you are on.
- **A thing that travels keeps one colour all the way; what it arrives at gets another.** In the first draft of Tell the Next One the letters and the gates they open were both gold, and the gap was a gold heap. Letters in the colour of the bags they came out of, gates in their own, and the whole story can be read from one side to the other.
- **Seams close up at a distance; stripes do not.** Three Generations was a fine tiled skin in the offline picture and one flat blue slab in the game, because far prisms swell until the gaps shut. A pale row every third course, not every fifth, gave her back her roundness. Any big smooth body needs its form drawn in colour, not in gaps.
- **Give the part the story is about a colour nothing near it wears.** The fork in Anywhere but Here is why the animal is in the air, and it vanished against a leaf of its own colour. With the leaf purple and the rest of the animal gold, the one teal thing is the thing to look at.
- **Outline a great part by colour, not by a pale edge on every piece.** With pale rims on all 24 cells Sixteen, Please was a grey fan; one solid colour a ring, and pale only round the windows, made a cogwheel.
- **Put the join in the colour of what pulls on it.** The hem of each sail in Heartstrings is gold like the strings, so that the eye follows a string up to what it holds.
- **A tangle needs two colours along its length.** The loops of Is It Warm in Here melted into one lump in the game until the first half of the tube was teal and the second gold; now each lap crosses one of the other colour. `apart` in `warminhere.py` pushes the laps of any line off one another until a tube fits.
- **A small dear part cannot weigh against a wall.** Funnel walls came to ten times the face in It Saw You Coming, past what the balance may thin. Make the big team's plates 4 thick from the start and the small team's 20 or more.
- **Shade a crowd by which end faces you.** Heads in one team, tails in another, and what they stand in a third: And Behind Your Ears is three clean rings from every side.
- **Tie each rope to the colour of what it pulls.** In I Was Never Here the ropes of 238 colour bags were pale at first and the cell was grey string. In the bag's own colour each one became a flower.
- **A cage reads best in one colour with the odd things in another.** The ribs of `hesaysnot` are one team and everything that was swallowed is another, so the key and the coins are found at once through ten pairs of bones.
- **If one team is a cage or a shell and another is a few small things, the shell must be thin from the start** (ribs 8 thick, the key 60). The balance can take a team down to a fifth and no further.
- **A stripe that runs unbroken along the form is the strongest pattern there is.** `stripesin` is one rope in three stripes and needs nothing else, and all three teams weigh the same without any help. Noise from one plate to the next reads as camouflage (the forests found the same).
- **When two teams stay too heavy at the thinnest setting, paint a third of their plates `W.BLUE`** before you touch the shape. The pale plates also draw the pattern (`keepitinabottle`, a chequered shell).
- **A picture inside a cell needs one team to itself on a pale sheet, nine squares across or more.** The printed cat (`donotopen`) vanished in a colour that its frame also used, and behind twenty rays of light; gold on pale blue with eight rays reads at once.
- **The brightest team goes to the part that carries the outline.** The mower's wheels were purple on a dark sky and vanished in the game; the same wheels in gold read at once.
- **When one team is far too heavy, first move a whole part to the light team, then change thicknesses.** The castanets' floor went from teal to purple in one word; thinning alone had left them three times apart.
- **Try the three teams the other way round before you redraw.** The placenta (`lunchisserved`) was a purple smudge; the same prisms with the tree in gold are a coral.
- **A box, a shell or a wall that shares one material takes one team to a side.** The folded box (`foldedabox`) was one teal mass with all the weight in one team; teal walls, gold ends and a purple lid show the folding and balance by themselves.
- **A web of many strings is one pale colour, broken into dashes,** and the one string that matters is thick, solid and in a team of its own (`mineaswell`). In three colours it was a thicket.
- **Give a body one team to each kind of part.** A skeleton all in one colour was a grey rope, and too heavy for its team besides. With the back in one colour, the ribs in another and the arms and legs in the third (`nobodyhaswoundit`) it was somebody.
- **Check the colour behind, not only the colour.** A purple face in front of a purple settee was gone; an orange settee gave it back. Teal pieces lay unseen on a teal road until the road went neutral. Look at the first view and ask what stands behind the subject there.
- **A cutaway reads when one flat cut goes through everything and its edge is one pale line.** A wedge taken out of the skin left two loose wings; cutting it
  straight across at one depth, with the pocket's own edge traced, made one body of it (Standing on End).
- **Many colours are right when the things really differ** (books on a shelf): one team to a kind is for bodies, trees and buildings.
- **Pale plates sprinkled over a team read as damage.** Put them in one line, or at one edge, or leave them out.
- **Where a creature holds or bites part of itself, give the two parts that meet different teams** (lineup thread, Hold That Thought): in one colour the join cannot be seen.
- **`W.BLUE` is a line, not a mark.** On a team's plate it draws as dark blue, so pips on a playing card, teeth and the edge of a
  blade all vanish. Give a mark the third team and it reads at once (`nobodyknowsthefifthone`, `theyputthechildrenintheloft`).
- **When one team weighs too much, look for its big plain thing first.** Thinning petals from 20 to 13 looks the same and takes a
  third off. If that is not enough, give every other post of a frame or half of the floor to the lightest team.
- **A limb that comes out pale from end to end is a stripe that was measured wrongly.** The `tube` helper in many cells tells the
  colour how far along it is in points, not in parts of one, so `W.BLUE if t > 0.85` painted everything after the first point: El
  Cid's horse, the Miser's arms and John Henry's elbows were all dark blue. Divide by the number of points less one
  (`bands(u / (len(P) - 1), e)`), and look for the great limb's own colour in the first picture before you judge its shape.
- **A smooth skin beats a ragged one.** Lola Montez's skirts were loose tiles until each plate lay along the line from its tier's waist
  to its hem, with its face at right angles to that line; after that the same plates were cloth.
- **What evening out can and cannot do.** The kit thins the heavy teams to a fifth of what they weigh and no further, so a team that weighs more than five times the lightest one fails.
  Make the lightest team heavier first (more plates, or thicker ones), then thin the heavy one, and recolour last. A wall, a floor or a road usually is the heavy one: 9 to 13 thick is enough.
- **Rings round one point make the strongest wall.** Colour the inside of a globe in bands that spread from ONE place in the story (where the gong was hit, the hinge, the plug hole), four or five courses to a band. `moonbell`, `clockspring` and `iceballroom` read at once from every camera; the same tiles mixed at random read as confetti.
