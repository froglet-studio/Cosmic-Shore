# Animals, people, faces and hands

Read when anything in the cell has a face, a body or a hand. Part of [cell-maker](../SKILL.md). One lesson a point, each from a cell that was drawn, flown and looked at.
Add a new one here, not in SKILL.md, and only if none of these already says it.

- **A clear animal is a net, not a skin.** Lay two sets of thin ribs that cross in diamonds, 18 units apart in depth, and put solid
  organs inside in another colour (`waterflea.py`): it reads as glass from outside and as a room from inside. Leave a real way in.
- **A square prism is no butterfly wing or feather at arm's length.** Many small winged things read as confetti.
- **One large animal reads best when its pose gives the core a job**: a frog's swollen throat, a scarab's ball, a hermit crab's shell, the thing
  a swan carries between its wings. Choose the pose for what the core will be, then draw the animal.
- **Two flat faces turned to the main camera beat any amount of body.** Two Wheels, a rotifer, was a tangle while its wheels faced up; turned to
  face the way in, like two flowers, the whole animal read at once. Find the subject's round, flat part and point it at the first shot.
- **A hollow animal is two cells in one**: the core sits inside the coat or the skin, and the opening is centred on the core so it shows from the
  front. Close a muzzle with `bodies.py`'s `lay` over its last quarter; `tufts` leaves a hole at the tip.
- **Judge a face alone before the whole**: only the animal built, from about 1,000 units, a 38 degree lens. Six faces in a row were wrong the first
  time, and the wide views hid it. Turn a head along the wall or over the shoulder, never at the wall: the camera has no room to step back.
- **Clear the face before drawing the body.** From the main camera, compare the angle of the head with the angle of the near arm: six first drafts
  had an arm across the face, and moving the shoulder's path cured each. A face reads best as a flat disc of rows whose markings are picked plate
  by plate (a raccoon's mask, a panda's patches) with a stepped snout in front. Animals patched or ringed by nature read at any distance.
- **A body made of different stuffs reads by its bands.** Everything It Found is one tube, but stone, reed, sand and shell each have their own team,
  size and lay, so the ride through it changes every few seconds.
- **`bodies.first(w, "eye", "tooth", ...)`**, called once after the subject is built and before `plots`, moves small parts to the front of the
  list, so the hide gives way to them. Parts fanned from one root (feathers, toes) still crush each other: start each a little way out.
- **A small part on a big one needs `land.first(w, "eye", ...)` as the last line of `build`** (before `room.open_starts`). A sweep of all 348 cells
  found a fox with no eye, umbrellas with no tips and a mistletoe with no berries, twenty-six cells in all, and that one line mended most. A part
  that loses three quarters of itself now fails the cell. Parts that crush each other (petals, seeds, toes from one root) must start further out.
- **Fur reads when it bends in waves.** Every oar leans by one sine of where it stands, so the coat shows bands from far off (Ten Thousand Oars). Oars all at one angle look like spines.
- **Make the arms of one animal uneven.** Eight equal arms read as a flower; the same eight with different lengths, girths and spacing read as something alive that is reaching (Stay for Supper).
- **An animal looks like itself from the front and a little above.** One Eye Is Plenty was an egg from the side and from behind; its feelers, eye and shoulders only made an animal of it once the first view stood in front of its face. Try the face before changing the body.
- **One smooth body doing one thing beats a scene.** Excuse Me, Coming Through is a single outline drawn as a line of (width, height) points and turned round an axis, with a slice left open. Squeezing, bulging and leaning all read from across the cell, because the outline does the acting. Draw it with `W.resample` and one loop, as `body` in `comingthrough.py`.
- **For animals (from the animals thread, after twenty-four of them).** Draw the far head 1.25 to 1.45 times too big, with the nose pointing down at the core, or it hides the face. Give head, legs and ground a team each. Keep toes further apart than they are wide, or the kit removes them. Long thin arches over a flat floor read from every side.
- **A face needs eyes a quarter as wide as the head.** The chicks in `onehasgone` were orange balls until the eyes went from 46 to 74 units across and each chick was turned to look at the way in.
- **A face needs skin round it, eyes in it, and hair.** The diving mask (`upmynose`) was an oval ring with nobody in it until it had two eyes behind the glass, purple skin all round the window and hair of another team. The core alone is never a face.
- **Runners on a road go round the inside of it.** On the outside of a winding track they were specks at the top of the picture. On the inside of one big ring, seen from the end, everybody is in profile and as large as the ring allows (`halfofwhatsleft`).
- **A shape that points at the pilot is not seen.** Ys whose tails stood straight out from the core looked like Vs from everywhere. Laid over on one side, so
  that the whole letter faces outward, they read at once (We Have Met Before). The same goes for hands, flowers on stalks and anything with a stem.
- **Turn the best face to the main view.** One Way Out was a muddle from the side and a flower from straight above. If the subject has a face, aim
  `whole` along it, and lay tall lips and rims down flat so they do not hide the shape behind them.
- **When the core is somebody's middle, the arms and legs are thick and one colour to the wrist.** The knife thrower's partner (`allroundher`) had thin arms that turned pale
  half way, on a wheel of two colours, and nobody found her. Arms a quarter as wide as the core, all orange, on a wheel all teal: a person with her arms out.
- **A person bigger than the core stands best with it as the head or the chest** (`likeahat`, `itisawholesentence`): only hat, arms, legs and one thing held are needed.
- **Cut a figure out of a small ASCII picture** (the forests): people, animals and cartoon trees read best as flat silhouettes, one colour to a kind of thing. `cut` in
  `cells/redcarpet.py` does it.
- **A figure round the core hugs it with arms that cross in front** (`stayedwiththestick`): the head goes over the top and no nearer the back than the middle, or the core hides it.
- **Somebody beside a big box stands further out than its front corner looks.** The chairmen (`acupboardwithaladyin`) stood level with the middle of the chair and the chair hid them both.
  Bring them towards the camera as well as out to the side.
- **A long neck goes over the core, not in front of the sky.** With the head at y 560 the game cut it off; bent over the core and down to y 340, the goose (`itisagoose`) is all in the first view.
- **A horse is read from its head in profile** (`heisonlystandingforoneseat`, `hehadonlyleantoverabit`). From the front, or with the neck curling back over the body, it was a snail and then an elephant.
  Neck straight up, muzzle two and a half times as long as the head is wide and pointing away from the body, tall ears, a row of mane in another team down the back of the neck. The body stays thinner than feels right, or it is a bear.
- **A flat black shape with the core in a hole through it** reads at once (`hehadtriedwithsoap`, a shadow being sewn on). Cut the outline first; no round body is needed.
- **Ears and an eye turn a curved tube into an animal** (`itwashisownideatosayit`, a fox with its jaws round the core). Two jaws and a row of teeth were only an arch.
  Stand the ears in front of the skull's skin, not on top of it: a skull 200 thick swallows everything within 200 of its middle line. Give the eye a team of its own with a pale ring round it; a pale eye with a dark middle vanishes.
- **One long body as an arch over the core, head hanging at one end** (`thenyouhadbetterbethebridge`), shows a whole giant in the first view: feet at the left, hands at the right, small people walking along the back, water under the core.
- **Ladies in a row read by one thing each** (`sheaskedthemtothewedding`): one foot, one lip, one thumb, each as big as a person, and no bodies at all.
- **The core as a face under a load** (`itwasalittlebitmoreeachday`, a man with a bull on his shoulders). Pale eyes 450 in front of the middle, a beard below, a wreath above,
  then shoulders under the core and the load as an arch over it, its legs hanging down where the hands hold them. All of it is in the first view.
- **A round person is a hollow ball with jointed arms** (`hisworkshadrundown`, `ithadhadhalfoftheladder`). One arm up and one down says who it is before the face does; the head may be small, a hat brim makes up for it.
- **An animal that stands over the core** reads better than one beside it: the back along the top at about 600, four legs
  down at x of plus and minus 500, the head turned back to look (`theywereinabasketandtheywerecold`). A long animal
  across the front below the core does it too (`shehadthesamefaceasthepicture`).
- **A pair facing each other over the core**, like the two beasts on a coat of arms, is read at once and leaves the core
  clear (`theyhadalllearneditatparties`). Give the coat of each a second team so that the legs do not melt into it.
- **A ring of faces**: one team for every skin and one other for all the hair, heads of 110 or more, arms low. With mixed
  colours or heads of 90 they turned to lumps (`hehadonlygoneforthewater`).
