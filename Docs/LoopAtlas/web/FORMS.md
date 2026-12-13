# The four views: Circles, Grid, Branches and Dynamic

Garrett, 2026-12-12: "get these views into the froglet atlas as a fundamental way of controlling how everything is
viewed. do a deep dive into everything needed to support all 4 views. do a thorough job of determining the quantitative
parameters that the circle views will display. how we will bias between graphical and text data/assets, etc. in the
circles and grid views. and how the dynamic view will be updated based on user behaviors etc." And: "the four views all
have a purpose. circles are best when analyzing meaning and graphical assets, grid is best for gaining some familiar
tabular structure for holding text boxes, etc., branches shine when navigating large graphs with lots of loops, dynamic
understands their different benefits and limitations. it adapts to the landscape using the best of the three and beyond
when none of them are best for the job. dynamic is always learning and updating based on how people use the atlas and
give feedback."

They were designed in the view lab (https://claude.ai/artifact/CXcLVmhk5K2eZW5kkWCZcf, project thread "Froglet Atlas:
live run", 2026-12-11 and 12) on a made-up graph. This is the same engine on the atlas's real records, in the website
(`app/js/forms.js`). The bar at the bottom of the map picks the view (Dynamic, Circles, Grid, Branches) and what sizes
the circles (**Size by**). The words are in the glossary: *the four views*, *Dynamic*, *size by*.

| File | What changed |
| --- | --- |
| `app/js/forms.js` | New. The engine: the graph on core.js's records, the four modes, sizes, content, Dynamic and its learning |
| `app/index.html` | The bar (`#forms`) and its styles; loads `forms.js` after `depth.js` |
| `app/js/core.js` | Three small edits: Dynamic is the default view (`store` key `view`), the address keeps the view (`&m=`), the card calls `FA.onCardForms` after the sticky notes |
| `atlas-rules.js`, `model/access.yaml` | `atlas/viewvotes/<user>` and the step `teach: propose` (section 4) |
| `server/test/server.test.mjs` | A test for the votes' rule |

## 1. One world, zoom only

These hold in every view, exactly as in the lab:

- **Nothing rotates and nothing jumps.** Every node owns a frame (a disc; a card in Grid) and always draws the same view
  inside it, wherever it appears. The camera lives in the frame of an **anchor**, the deepest node whose frame covers
  the screen. When a smaller frame covers the screen the anchor moves into it, and the pixels are identical, so the seam
  is never seen.
- **Zoom out goes home.** Every node has one home parent (its `p`, or the group core.js put it in). Esc, the down arrow
  and the trail go there.
- **Links are portals.** A node's other parents (section 1.1) are drawn as portals (dashed rim, ↗). Zooming into one
  shows that node's own view; zooming out of it first fills the screen with it (the world quietly becomes its home, off
  screen), then goes to its home parent. A portal back to an ancestor is a loop (↺): zooming in can unravel it forever.
- **No panels.** What the lab once showed in side panels lives inside the nodes. Nodes are content containers, and the
  semantic zoom picks the most worthy content for the space (section 3).
- **A parent already shown is never repeated.** The home parent is the frame you are in (or the stem you came up), so
  it is not drawn again inside the node. A node with no other parents and no children is just its leaf.

### 1.1 Other parents, from the atlas's relations

The atlas has no record with two `p`s (0 of 40,696 records sit in two containers), so "many parents" come from
relations (`r`). A target is another parent when it is a record **of the same map**, not the home parent and not one
of the node's own children. Relations a reader follows first come first: `in, home, laneOf, game, owner, worksOn,
visits, feeds, fedBy, uses, usedBy, decides, decidedBy, governedBy, needs, neededBy, flags, about, docs, by, did`, then
the rest. `near, read, shapes, same, when, during` never make a parent (they say "similar" or "read about", not "part
of"). At most 8 per node (`K.maxLinks`). Cross-map equivalents (`x`, `atlas.json` `xref`) are not portals yet (section 6).

## 2. What sizes a circle (Size by)

Circles size a node's **area** by the measure; Branches size each circle along an arc by **rank** in that measure's
order (biggest first, gentle log decay); Grid never sizes (it is rigid) but keeps the generator's order. Every measure
rolls up its leaves: a container's value is the sum over what it holds (a container's own `m` total wins over the sum of
its children, as a lens's `sum` rollup does). A node with a zero value still gets a small circle (0.4% of the largest
sibling's value), so nothing vanishes.

What the atlas's records actually carry (the 2026-12-12 build, 32 maps, 40,696 records):

| Field | Records | Where |
| --- | --- | --- |
| a measure `m` | 17,455 (43%) | 110 measure names; the common ones below |
| words `d` / `body` / `hl` | 24,278 / 2,105 / 228 | every map; median 121 characters, 90th percentile 402, 99th 2,467 |
| a picture `img` or depictions `vs` | 1,317 (3%) | fleet 165 of 202, games 96 of 103, loops 231, assets 478, canon 96, team 119, tests 91, ideas 36 |
| a date `t` | 14,372 (35%) | time, people, docs, decisions, tasks, drive, notion, figma, risks |
| relations `r` | 22,704 (56%) | `read` 6,144, `by` 4,885, `lanes` 2,478, `docs` 2,323, `when` 2,211, `code` 2,134, `in` 1,752 |

The common measures (`m` keys) and the maps that carry them: `effort` (5,585; people, time), `files` (2,419; drive,
people, studio), `lines` (2,394; docs, people, risks, systems, time, tools, tumult), `adds`/`dels`/`days` (2,345;
people), `commits` (1,921; people, time), `open` (1,580; risks, tasks), `age_days` (928; figma, notion), `locked` (836;
docs, systems), `sections` (806; docs), `materials`/`models` (765; assets), `tests` (688; tests), `hours` (640; time),
`PRs in 90 days` (597; tools), `signoffs` (353; tests), `steps`/`minutes` (players), `tier`/`tmin`/`tmax` (loops),
`severity`/`size` (insights), `vessels`/`maxPlayers` (games).

So Size by offers, in this order:

| Size by | Value of a node (rolled up over what it holds) | Best for |
| --- | --- | --- |
| **Content inside** (default) | things + w<sub>text</sub> × paragraphs + w<sub>pic</sub> × pictures, where a paragraph is 300 characters of `hl`, `d` and `body`, and the weights are the form's bias (section 3) | "where is there the most to see"; Garrett's default |
| Things inside | records under it, itself included | structure |
| Words | 1 + paragraphs | where the reading is |
| Pictures | 0.3 + pictures (`img` and every picture path in `vs`) | the art |
| Connections | 1 + relations (not `near`, `read`, `shapes`, `same`, `when`, `during`) | hubs |
| Recent | 1 + 9 × e<sup>−age/60 days</sup> of the latest `t` end inside | what moved lately |
| Equal | 1 | reading every name the same |
| every `m` key on 3 or more of this map's records (at most 10, most common first) | the sum | effort, lines, commits, open, tests, hours ... on the maps that carry them |

The page keeps your pick per browser (`fa2.forms`). A pick a map does not carry falls back to Content inside.

## 3. Pictures against words

The atlas is mostly words: 3% of records carry a picture, and 60% carry a description. Left alone, every view would be
text. Garrett's bias: **Circles weight graphical content higher, Grid weights text higher, and both are contained and
weighted dynamically inside the circles of Branches.** The same rule applies in two places.

**Sizes.** In Content inside a picture and a paragraph weigh, by form (`K.bias`):

| Form | One picture | One paragraph (300 characters) | So |
| --- | --- | --- | --- |
| Circles (and the toolkit) | 3 | 0.5 | a vessel with its silhouette, icons and card art outweighs a long doc |
| Grid | 0.5 | 2 | the writing sets the order you meet things, never their size |
| Branches | 1 | 1 | both, as they are |

**What fills a node.** Each form has a ladder of content, chosen by the node's size on screen. A container rolls its
leaves up: the colours of its leaves (by kind), its best four pictures (its own first, then its biggest children's), its
words, its measures. So a high-level node is never a grey circle.

| On screen | Circles (pictures first) | Grid (words first) | Branches (both) |
| --- | --- | --- | --- |
| under 30 px | its colour; a container, its rolled-up pictures as a rosette or its leaves' colours as a pie | a card tinted its colour, with a strip of its leaves' colours | its colour, with a ring of its leaves' colours |
| 30 to 75 px | + its name | + its name, and its own picture as a thumbnail at the right | + its name |
| 75 to 150 px (opening) | a leaf: its picture large and its words; a container: + its headline (`hl`, or how many it holds), fading into what it holds | a leaf: its words; a container: fading into its grid | the body: pictures share the ring in proportion to the node's own mix (`picShare`), words inside |
| 150 px and up (open) | a ring of its leaves' colours, its own picture as a crest on the upper left, its name round the top, what it holds inside | its name, a colour strip, its cards in rigid columns, an "Also in" band for other parents | its body in the middle, children over the top, other parents round the bottom, stems between |

`picShare` = 3 × pictures ÷ (3 × pictures + paragraphs + 0.5), clamped to 0.12-0.88: the share of a Branches ring the
pictures and colours take. Pictures are the depictions the build already resolves (`vs`, `img`: VIEWS.md section
5.10), so the game's real art reaches every view with no new data.

## 4. Dynamic

### 4.1 How it picks

For each node, from the node alone (never from where it is drawn, so all its copies agree), Dynamic scores each form,
adds what it has learned (section 4.2) and takes the best. With *n* things inside, *leaves* of them with nothing inside,
*links* its other parents, *ps* its picShare and *ts* = 1 − *ps*:

| Form | Score | Why |
| --- | --- | --- |
| Branches | (0.9 + 0.15 × min(links, 6) if it has links, else 0.05) + 0.6 × share of things with links | crossroads and loops |
| Grid | (0.75 + 0.4 × ts) × leaves/n + 0.35 if n > 5 − 0.2 × ps (a leaf: 0.55 + 0.4 × ts) | rows of text boxes |
| Circles | 0.3 + min(0.6, 1.2 × the spread of its things' sizes) + 0.6 × ps + 0.35 × share of things that are containers | meaning in size, pictures, containers of containers |
| **The toolkit**, beyond the three: | | |
| Ladder | 2, for a concept map (`form: ladder`, or things with `quiz`) | prerequisites from the bottom up (Onboarding) |
| Orbit | 1.6 for a loop with steps (`loop.ph`); 1.4 for `form: orbit` with 2-18 things | a cycle reads round a ring |
| Timeline | 1.35 when 4-48 things and 75% of them are dated, over more than one day | what happened when |
| Spiral | 1.3 when 75% of its things carry `m.order` | a queue: next up in the middle, winding out (the Tests queue) |
| Rows | 1.2 for `form: rows` | an order the generator chose (the current jog first) |

The toolkit is never in the bar (Garrett, 2026-12-12: "great spiral views etc. that are not selectable options but
should be preserved as part of the dynamic view's toolkit"). On the 2026-12-12 build Dynamic picks, over every
container: Grid for lists of text records (docs 1,840, team 533, time 485), Circles for containers of containers and
picture-rich maps (fleet 33 of 35, people 136, drive 132), Branches where things are linked (lore 14, loops 8, tumult
8), Orbit for 30 loops, Timeline 216 times in Time, Spiral for the test and launch queues, Ladder for Onboarding.

The card says why (Dynamic only, folded under "Shown as ..."): every form's score, what was learned, and **Reads best
as**, the buttons that teach it.

### 4.2 How it learns

Dynamic learns per **situation**, not per node, so what one node teaches carries to every node like it: the map, the
kind, how much it holds (leaf, few up to 6, some up to 26, many), whether it is linked, and whether it is mostly
pictures or words (`fleet|vessel|few|linked|pictures`).

| Signal | Vote | Where it comes from |
| --- | --- | --- |
| Use | +0.25 for the form shown | a node held in the middle of the screen for 5 seconds in Circles, Grid or Branches (when it changes, when you switch view, when you leave the page) |
| Teaching | +3 for the form pressed | **Reads best as** on the card, in Dynamic |

A form's learned bonus is 0.8 × log<sub>2</sub>(1 + votes) (`K.learn`), so the first votes count most and use alone
cannot bury what a node is: one teaching adds 1.6, three add 2.7 (enough to flip any node whose forms score within that
of each other, as the lab's "teach 1A to Branches" did), while forty dwells add 2.8 spread over weeks. Each vote decays with a
half-life of 45 days, so the atlas follows how the team works now.

Where votes live:
- **In the browser, at once** (`localStorage` `fa2.formvotes`, at most 400 situations), for everyone, guests
  included. Dynamic changes for you the moment you teach it.
- **In the atlas database, for the team**: `atlas/viewvotes/<your id>`, written 4 seconds after your last vote and when
  you leave the page. Each person writes only their own (step `teach: propose`, so Tadpoles and up); a Guest writes
  nothing anyone else reads (Shombith's rule), so a guest's votes stay in their browser. On load the page reads every
  member's document and sums them, each decayed, with yours from the browser. The server keeps only known forms,
  weights in 0-1000 and at most 400 situations (`validVotes` in `atlas-rules.js`; tested).
- On claude.ai (the preview, no server) only the browser's votes count.

Next, when the team is bigger than a few dozen people: the daily steward sums `viewvotes` into one `viewmodel/<map>`
document so pages read one file, and the summary goes on the card ("12 people found this reads best as Grid"). Other
signals worth adding once there is data to judge them: zooming straight back out of a node within 2 seconds (a vote
against the form), switching view while on a node and staying (a vote for the new one), and an Ask on the card that
names a form.

## 5. Branches and Grid, as Garrett set them

- **Branches.** Touching circles along the inside of the rim, each touching the rim and its neighbour, shrinking with
  a gentle log decay by rank (`K.rank` 0.5), biggest and most relevant first in the Size by order. Children run left
  to right over the top, other parents right to left round the bottom, the two arcs the same chain turned half a turn,
  a small gap (`K.gap`, 6°) where they meet. When few things leave room, the decay flattens so the arc still fills.
  The body is 34% of the radius (`K.body`).
- **Grid.** Rigid: 4 columns at every level (`K.cols`), the generator's order from the top left, each row as tall as
  its tallest card, a text leaf wide and short like a table row. Other parents (never the home parent you came from)
  are their own band at the bottom of the card, "Also in", in small slots of one size. New on real data: a card is
  never taller than 1.5 × its width (`K.gridMax`); a container with more than that shrinks its cells, centred, and
  keeps its columns, so a map with thousands of records stays one zoomable table.
- **Circles.** Packed by area, biggest first, in the upper part of the disc; other parents as small circles along the
  inside bottom, sized by how deep their home is (shallower is bigger), not by their content.

## 6. For Shombith: what is yours to pick up

Shombith is porting the atlas to froglet.games; this is the website's view layer now.

1. **It deploys on merge.** Nothing to set up: `atlas-site.yml` builds and deploys on the push to bleeding-edge. The
   votes need no migration (they are documents in the existing `docs` table under `atlas/viewvotes/`).
2. **Depth.** Retired (Shombith, 2026-12-13: follow Garrett's design, with our look). The four views now draw with
   icons on the tree (`js/icons.js`, `js/marks.js`; WEBSITE.md "Icons on the tree"), through `content()` as planned.
3. **Calm by rule still holds.** No counts or big numbers were added. The only new text on the map is the names,
   headlines and words that the semantic zoom already chose; the bar is one small strip.
4. **Open items**, in order of value:
   - ~~Cross-map portals~~: done 2026-12-13 with the one world (WEBSITE.md "One world"): every map is a place inside
     Froglet, and a relation into another map or the same thing's other appearance (`xref`) is a portal. Dynamic's
     scores count only a node's links inside its own map, so its picks are unchanged.
   - The steward summary `viewmodel/<map>` (section 4.2) once there are many members.
   - Guest door: a Guest sees only Onboarding (Garrett, 2026-12-12), so for guests the four views are the Onboarding
     map's four views; nothing more is needed here.
   - The classic page (`page/froglet.template.html`, the claude.ai map) still has its own forms; it is not changed.

## 7. Checks

- `node --test Docs/LoopAtlas/web/server/test/*.test.mjs` (26 pass, the votes' rule included) and `node --test
  Docs/LoopAtlas/web/atlas-rules.test.mjs`.
- `python3 Tools/Build/froglet_atlas build --web <dir>`, serve `<dir>`, open `<dir>/app/`: every map was opened in all
  four views in headless Chrome (1400 × 900 and a 390 × 844 phone) with no page errors; zooming from a map's root to a
  leaf's words, a portal round trip, Size by and Reads best as were tried by hand on Fleet, Loops, Games, Team and
  Onboarding. `window.FA.forms` exposes `scores`, `formOf`, `situation`, `metricOf` and `roll` for checks.
