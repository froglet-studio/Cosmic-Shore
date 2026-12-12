# The atlas website's own front end (Shombith, 2026-12-12)

Shombith: "if this stays on a website it should definitely look way cooler ... one of the easiest tools for onboarding
and any other tasks", then (round 2): "a few more variations of this website on the site itself ... the circle is not
centred ... Garrett's one had this endless scrolling and zooming depth view ... 3Dish ... the left side can have the
tabs like a site or we can follow froglet games website aesthetics ... sound effects ... an audio player where you can
load up custom soundtracks", "add the music files from Cosmic Shore the game into this", and "it should look like a
serious proper atlas, not a toy ... not too much animations that ruin it". Round 3: Depth is the view ("I like depth
A and all the sound effects but can you make the circle cooler"); "I don't want anyone to get intimidated with all the
information overload"; "for an onboarding user, this whole thing should be an experience and a way to love Froglet, so
there should not be a bland background".

`app/` is that front end, served at `/app/` by the same Worker (`PORT.md`), reading the same `views/` files the atlas
page reads. The classic page stays at `/` until the team picks.

## Calm by rule (Shombith, 2026-12-12)

Nobody should feel buried. No big numbers or counts anywhere (not in the rail, the HUD, Orbit or Strata). Only the
circle you are in and what it holds are named; deeper names appear as you zoom to them, and a small circle you point at
names itself in a quiet tag. The card is short: kind, title, where it sits, a sentence or two, Go in and Source; the
rest (fields, the path, relations) is folded under "More about it". Keyboard keys show only on hover.

## What it is

Depth is the chosen view; the other three stay one click away. One map, four ways to see it, switched from the rail (or keys 1 to 4). Every view keeps where you are.

- **Depth** (`js/depth.js`): circles inside circles with an endless zoom, Garrett's depth view done as a camera that
  re-anchors on the circle you are in (`core.js`, `CAM`): zoom far enough into a circle and it becomes the frame, zoom
  out and its parent does, with no floor. Clicks fly there on a van Wijk zoom path. A circle that holds things is glass
  (clear in the middle, coloured toward a lit rim, a specular arc at the top left); a thing with nothing inside is a
  small lit gem that calms into a readable panel up close. The circle you are in wears an instrument dial and shows its
  core (design 8, the circuit mandala) wired to what it holds by 45-degree traces; the trace to a hovered circle lights.
  You feel the depth: stars stream past only while you zoom, a gauge down the left scrolls with the zoom (one mark per
  layer, named on hover, click to rise there), and each new layer plays a note a step lower. A leaf drawn large shows
  its words; a region's name runs around its rim the way a map labels a region.
- **Relief** (`js/relief.js`): the same camera and map laid on a tilted table in perspective, every circle a lit plate
  standing on its parent, so the layers read as terraces, with shadows, a ground grid and distance fog.
- **Orbit** (`js/orbit.js`): the place you are is a planet with a turning graticule; what it holds are moons on tilted
  orbits. Drag turns it, scroll in lands on a moon, scroll out rises; the parent is the horizon along the bottom.
- **Strata** (`js/strata.js`): Depth's circles pulled apart into floors, an exploded drawing. Scroll spreads the floors.

The shell (`core.js`): a left rail with the four views, every map on its shelf, the music player and the themes; a
trail and search (`/`, every map at once) along the top; one short card for whatever you click (above); a first run (welcome, pick a starting map, four tips; Guide replays
it); the address keeps the map, the node and the view (`#v=loops&n=L:fleet&m=relief`). Themes are the froglet.games
HyperSea set (Photic, Nocturne, Octopus, Nacre), with its fonts (Chakra Petch over Inter), cut corners and backdrop.
Motion is only a camera move, a hover or a change of place; Orbit's slow drift and every transition stop under
`prefers-reduced-motion`.

## The HyperSea behind the map

Going a layer deeper in the atlas dives a level deeper in the HyperSea, on the froglet.games Voyages map's own scales:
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

## Files and build

`app/index.html` (structure and styles), `app/js/*.js` (no build step), `app/d3-hierarchy.min.js` (d3-hierarchy 3.1.2,
ISC: circle packing) and `app/assets/` (the five HyperSea plates in `sea/`, the welcome `scene.webp` and the Froglet
logo, from the froglet.games repo `Cosmic-Shore-landing-page`; `python3 Docs/LoopAtlas/web/tools/sea_art.py <that
checkout>` remakes the plates). `froglet_atlas build --web DIR` copies `app/` to `DIR/app/`, points it at `../views/` and
writes `DIR/app/music/`. `froglet_atlas music DIR` writes the music alone.

## Not yet

The Code view (sharded, from the Code Atlas) is left out. Proposing, notes, tests and the other card actions of the
classic page are not here yet: they come with the page provider (`runtime/atlas-runtime.js`) once the team picks this
front end.
