# The atlas website's own front end (Shombith, 2026-12-12)

Shombith: "if this stays on a website it should definitely look way cooler ... one of the easiest tools for onboarding
and any other tasks", then (round 2): "a few more variations of this website on the site itself ... the circle is not
centred ... Garrett's one had this endless scrolling and zooming depth view ... 3Dish ... the left side can have the
tabs like a site or we can follow froglet games website aesthetics ... sound effects ... an audio player where you can
load up custom soundtracks", "add the music files from Cosmic Shore the game into this", and "it should look like a
serious proper atlas, not a toy ... not too much animations that ruin it". Round 3: Depth is the view ("I like depth
A and all the sound effects but can you make the circle cooler"); "I don't want anyone to get intimidated with all the
information overload"; "for an onboarding user, this whole thing should be an experience and a way to love Froglet, so
there should not be a bland background". Then: "remove the other views except depth", and the left side still looked
"just a bland bg".

`app/` is that front end, served at `/app/` by the same Worker (`PORT.md`), reading the same `views/` files the atlas
page reads. The site's address opens it (Shombith picked, 2026-12-12; the Worker's `HOME`); the classic page stays at
`/index.html`, linked from the bottom of the rail on the site.

## Calm by rule (Shombith, 2026-12-12)

Nobody should feel buried. No big numbers or counts anywhere (not in the rail or the HUD). Only the
circle you are in and what it holds are named; deeper names appear as you zoom to them, and a small circle you point at
names itself in a quiet tag. The card is short: kind, title, where it sits, a sentence or two, Go in and Source; the
rest (fields, the path, relations) is folded under "More about it". Keyboard keys show only on hover.

## What it is

**The four views (Garrett, 2026-12-12; [`FORMS.md`](FORMS.md)).** The bar at the bottom of the map picks how every
map is drawn: **Dynamic** (the default: each node takes the form that reads best, and learns from the team), **Circles**
(meaning and pictures, sized by **Size by**), **Grid** (a rigid table of text cards) and **Branches** (children over the
top, other parents round the bottom, loops that unravel). They are `js/forms.js` on the same data and tree.

**Garrett's design, our look (Shombith, 2026-12-13).** "Garrett made changes to the atlas design accommodating styles
in which we can look at the atlas, like dynamic circles etc. Those should be there and also iconography is absent in
our state, we follow the endless loop design of Garrett and we can have tabs on the left for easier navigation. We
removed the right bar omitting a lot of the information but that information should be on the tree itself, like icons,
vessel icons, quest icons etc. ... The rectangular forms will focus mostly with the texts and the circles data; all the
information is already written up by Garrett, we only work on the aesthetics, UX and UI of this part." So the four
views are the map, and **Depth (`js/depth.js`) is retired** (in git history if ever wanted back); its glass look lives
on in the four views' orbs.

### One world (Shombith, 2026-12-13)

"See the endless zoom design is not done here ... Need it to be exactly like Garrett's endless zoom: every place should
be connected. The left tab is only for ease but everything should stay at one place. It's Froglet Atlas, not Cosmic
Shore atlas." So the map is **one world** (`js/forms.js`, "ONE WORLD"): its root is **Froglet**, the shelves sit
inside it (The game, How it is made, What happens next, Who and when, Where it is written), each map's root sits inside
its shelf, and Garrett's engine goes on down from there. You can zoom out of any map to all of Froglet and into any
other, with no floor and no swap.

- **Nodes are addressed `<map>\u0003<id>`** (`world\u0003froglet`, `world\u0003shelf:game` for the world's own places).
  A map's root is named as the map (Loops, Fleet, Docs) and shows its map's glyph.
- **Maps load as you come close** (a place of theirs drawn 260 px across, `K.load`), when you fly to one, or when you
  land in their shelf; the smaller maps (up to 1,700 records) then come in quietly one at a time. A map's size in its
  shelf is set by its record count (6 + √count) and its root stays a disc (a square card in Grid), so nothing moves
  when it arrives. `core.js` `loadView` tells the world through `FA.onLoaded`.
- **Doors between maps.** A relation whose target lives in another map, and the same thing's other appearances
  (`atlas.json` `xref`), are portals like Garrett's: a dashed circle you zoom into, and its loops (↺) unravel across maps
  too. Dynamic still scores a node by its links inside its own map, as Garrett tuned it, so the Loops map keeps its
  orbit. (FORMS.md section 6, item 4: done.)
- **The tabs only fly.** A shelf tab flies to that shelf, a map in the drawer flies to that map, search and links fly
  to the node, the trail reads `Froglet / The game / Loops / ...`, and the logo goes back to Froglet. The address is
  `#v=<map>&n=<id>` inside a map, `#w=<shelf>` on a shelf, empty at the top.
- Froglet and a shelf have a short card: what that part of the studio is and the places inside it.

### Icons on the tree (`js/icons.js`, `js/marks.js`)

What the classic page kept in its right bar is drawn on the nodes themselves, all of it read from the records the build
already writes (VIEWS.md); forms.js's `content()` calls `FA.marks`, and the engine (layout, sizes, Dynamic) is Garrett's,
unchanged, except that an Orbit's ring now runs in the order of its loop's steps.

| On the node | From | Drawn as |
| --- | --- | --- |
| What it is | `k`, a loop's `loop.term` (Era, Arc, Session, Round, Role, Combo, Verb, Pulse, Kit), a name with "quest" or "mission" | a line glyph (`icons.js`, one set for the map, the tabs and the card) and a small-caps kicker over the name |
| Its own art | `vs`: the vessel's icon, the ability's icon, the artifact, the pilot, the game's card | the art first, the glyph when it has none |
| Its state | `st`, coloured by the map's `view.json` `status` | the rim; dashed while open, dark or missing; a dot and a word on text cards and open headers |
| Its step in its parent's loop | `loop.at` | a numbered badge on the rim (STEP n in an open header) |
| How often a pass repeats it | `loop.reps` | `×n` |
| Holes still open inside | children of kind `hole` not built | a red diamond with the count |
| What moves people | `loop.dv` (joy, mastery, rival, crew, make, break, find, goal, stake, own, reward, story) | a row of small driver glyphs |
| Its elements | `vs.el`, a combo's `vs.chain` | the element shapes (Time diamond, Charge pentagon, Mass triangle, Space kite), in the theme's ink: elements carry no colour (UI_STYLE_GUIDE.md) |
| A loop's steps | `loop.ph` | round the inside of the ring, clockwise from the top and back to step 1: numbered diamonds, the step names along the arc, a chevron pointing the way round (Garrett's endless loop) |
| A text card's facts | `f` | Grid cards (the rectangles) are words first: the kicker and state, the name, the text, then the record's fields as a label and value list, as many as fit |

### Tabs on the left

The rail is a column of tabs and a drawer. One tab per shelf (Game, Made, Next, Team, Sources, from `atlas.json`
`shelves`), then the studio's pages (Games, Chat, People, `studio.js`); the drawer holds the open shelf's maps, each with
its glyph, then the player and the themes. Pressing the open shelf again, or **Fold**, folds the drawer away and gives
the map the room (kept per browser, `fa2.drawer`). Searching or following a link to another shelf's map opens that
shelf. A tab never swaps the map: it flies the camera through the one world (above).

The shell (`core.js`): a left rail of frosted glass over the HyperSea, tabs and a drawer (above; the open shelf under a
banner cut from a scene of the game, each map its glyph in its colour, the current one on a skewed froglet.games
highlight), the music player (each game track wears a scene from the game as its cover) and the themes; a
trail and search (`/`, every map at once) along the top; one short card for whatever you click (above); a first run (welcome, pick a starting map, four tips; Guide replays
it); the address keeps the map, the node and the view (`#v=loops&n=L:fleet&m=relief`). Themes are the froglet.games
HyperSea set (Photic, Nocturne, Octopus, Nacre), with its fonts (Chakra Petch over Inter), cut corners and backdrop.
Motion is only a camera move, a hover or a change of place; every transition stops under `prefers-reduced-motion`.

### Froglet Analytics (`js/analytics.js`; Shombith, 2026-12-13)

"The instrumentation that we have in Froglet Analytics should be completely added to the atlas." The Instrumentation
map holds all of `Docs/Analytics/EVENT_SCHEMA.json`: every event with each parameter as its own place (type, optional,
set by, sinks, privacy), the envelope stamped on every event, the player properties and the questions the events
answer, beside the KPIs and the blind-spot plan. Over it, from Froglet Analytics through the atlas's server
(`server/src/analytics.js`, Froglets and Frogs only, the key stays on the server):

- each sent event's **rim**: green when the newest build sent it, gold when only older builds did, amber when it has
  been quiet a month, red when it was never seen; its card says when, on which builds and versions, and on which
  devices; the map's card and the Events group carry a small legend and the newest version of each build;
- the **Live test** place: open its card during a play test and it lists the newest events every few seconds, with
  build, version, device, which parameters arrived (values only for numbers and categories) and what is missing; a
  player is a short tag, never an id, and a tag narrows the list to one person.

Not connected yet, it says so in one line. The claude.ai preview shows marked sample data. The VM console's other
pages (overview, sessions, play types, errors, dashboards, notebook) come next; the console is retired once they are
here.

## The HyperSea behind the map

The sea runs under the whole page, the rail included, centred on the map. Going a layer deeper in the atlas dives a
level deeper in the HyperSea, on the froglet.games Voyages map's own scales:
galaxy (layer 1), arm, sector, neighbourhood of cells, and one living cell with its nucleus (layer 5 and below). Within a
layer the plate leans in as you zoom; a new layer cross-fades in. It moves only when you do (still under reduced
motion). Nacre shows the same plates inverted, like mother-of-pearl. The welcome screen sits over a Cosmic Shore game
scene. The plates are the site's art with its labels, markers and info boxes painted out by `tools/sea_art.py`.

## Sound (`js/audio.js`)

- **Music**: the game's own soundtrack. `froglet_atlas build --web` runs `froglet_atlas/music.py`, which takes each
  track in `Assets/_Audio/Music` (the full-quality MP3 where the game keeps one), makes a 96 kbps MP3 with ffmpeg
  (27 MB for the 11 tracks) and lists them in `app/music/tracks.json`. Without ffmpeg it copies the game's MP3s and
  leaves the WAV-only tracks out. Nothing is copied into Docs: the game folder stays the source.
- **Your music**: Add music takes any audio file; it stays in that browser (IndexedDB) and can be removed from the list.
- **Interface sounds**: short, quiet synthesised ticks and chimes (hover, select, go in, go up, change view, and a
  note per layer that steps lower the deeper you go), on by default, off with Sounds. Music never starts by itself.

## The studio (`js/studio.js`; Shombith, 2026-12-12)

Four tabs at the top of the rail: **Atlas** (the map), **Games**, **Chat** and **People**. A tab opens a page of frosted
glass over the map; Escape or "Back to the map" closes it, and picking any map does too. Your account sits top right
(your name and role, People and roles, Sign out); a guest sees "Guest" and Sign in.

- **Our games**: a 2x2 of where each game sits, Galactic or Planetary by Tabletop or Action RPG (Shombith's
  placements: Cosmic Shore and Before the Sky are galactic action RPGs, Slipstream and Windrift planetary tabletop;
  Windrift is today's Tumult game under its coming name). Play opens the game inside the page (Windrift from
  froglet.games/tumult/play, Cosmic Shore's web Toybox from froglet.games/play) and pauses the atlas music; a game
  with no build yet says Coming, a square with none says Open. The placements are the `GAMES` list in `studio.js`.
- **Chat**: rooms `general`, `ideas` and `builds` with who is online beside them, for Tadpoles and up. A room with
  something new gets a dot, never a count.
- **People**: who is online, and everyone with their role. A Frog gives roles from a menu on each row; the first
  Frogs claim the role with the steward's secret. What each role can do is in `PORT.md` "Roles", not on the site
  (Shombith: "Dont need this info on the site").
- **Sticky notes**: every card has "Suggest a change", where a Tadpole and up puts up a sticky note (a `pins`
  document on that record) and takes down their own.

With no server (the claude.ai preview) these pages show pilots from the game as sample people and say nothing is real.

## Files and build

`app/index.html` (structure and styles), `app/js/*.js` (no build step), `app/d3-hierarchy.min.js` (d3-hierarchy 3.1.2,
ISC: circle packing) and `app/assets/` (the five HyperSea plates in `sea/`, two pilot scenes in `games/` for Our games (from `Docs/Pilots/art/scenes/`), the welcome `scene.webp`, eleven game scenes in `scenes/` for the
shelf banners and track covers, and the Froglet logo, from the froglet.games repo `Cosmic-Shore-landing-page`; `python3 Docs/LoopAtlas/web/tools/sea_art.py <that
checkout>` remakes the plates and scenes). `froglet_atlas build --web DIR` copies `app/` to `DIR/app/`, points it at `../views/` and
writes `DIR/app/music/`. `froglet_atlas music DIR` writes the music alone.

## Not yet

The Code view (sharded, from the Code Atlas) is left out. Planning (Froglet) and enacting (Frog: a plan as an
artifact, built in Amoebius, then in Unity for batch tests) are not on the website's cards yet; the classic page has
its propose, plan and develop steps.
