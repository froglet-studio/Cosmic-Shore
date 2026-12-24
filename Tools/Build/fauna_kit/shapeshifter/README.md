# Shapeshifters: the fauna ladder and the mesh genome as one body model

Design, bars and what was measured: `Docs/Studios/SHAPESHIFTERS.md`. The lab model is here; since 2026-12-12 the
game reads it (section 12 there, `/shapeshifter`): `corpus.py`, `unity_export.py` and `sync.py` are the game's side.
After any new or reshaped body: `python3 Tools/Build/fauna_kit/shapeshifter/sync.py run`. Everything runs on one machine's CPU (no Froglet Compute job).

A shapeshifter is a crystal, its prisms and a skin (the mesh genome's 2,880 vertices) that walks the fauna ladder.
The designed kit bodies are the normal fauna it converts into.

| file | what it is |
|---|---|
| `forms.py` | every body a shapeshifter can be: the ladder's one-crystal bodies and the colonies' members; fits a mesh genome to those that lack one |
| `shapeshifter.py` | the model: the turning line between two genomes, which lines pass, the shift graph, the right state, prism seats; its bars |
| `galaxy.py` | where shapeshifters live: their share of fauna by distance from the galaxy's centre |
| `swarm_target.py` | the outline a tadpole swarm draws for a giant, from the colony's own stations and members |
| `swarm_nca.py` | the swarm's automaton (the ladder's Growing NCA, told which giant to draw): train, eval, export, parity |
| `swarm_runtime.js` | the same automaton for the page and for node |
| `ss_export.py` | everything the page needs, as one JSON |
| `corpus.py`, `corpus/` | every form's matched genome, kept in the repository; `add` brings a new fit in without moving any other |
| `unity_export.py` | the GAME's library (`Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes`) and the harness's reference |
| `murmuration/fields.py`, `train.js`, `score.js` | a colony's mimic field (the shape a swarm gathers into): build, check, look at and optionally train one, from the repository alone |
| `sync.py` | one command from "a fauna was added or reshaped" to "the game's shapeshifter can be it" (`/shapeshifter-sync`) |
| `page.html`, `page_*.js`, `build.js` | the page (one self-contained file; three.js from cdnjs) |
| `test/page_test.js` | the page's own bars, headless |

## Run it

```bash
cd Tools/Build/fauna_kit/shapeshifter
export GENOME_OUT=/tmp/ss/fits        # the fits: copy Tools' saved ones here first (see the design doc, section 9)
python3 forms.py list                 # every form and whether it has a genome
python3 forms.py fit 4                # fit the missing ones (about 10 minutes a body a core)
python3 shapeshifter.py match         # put every genome in one correspondence
python3 shapeshifter.py bars          # the model's bars (writes /tmp/ss/out/bars.json)
python3 galaxy.py                     # the galaxy table and its checks
python3 swarm_nca.py train --iters 3000 [--resume]
python3 swarm_nca.py eval             # three seeds, worst of each
python3 swarm_nca.py parity           # the page's runtime against PyTorch
python3 swarm_nca.py export /tmp/ss/out/swarm.json
python3 ss_export.py /tmp/ss/out/shapeshifter.json
node build.js /tmp/ss/out/shapeshifters.html
node test/page_test.js                # writes /tmp/ss/test/page_bars.json; build again to show its rows on the page
```

`test/page_test.js` needs Playwright's Chromium and three.js r128 at `/tmp/three/package/build/three.min.js`
(`npm pack three@0.128.0` and unpack).

## Rules that hold

- A change of body is a turning line (`shapeshifter.shift`), never the genome's straight blend: the straight blend
  shortens limbs. The page's `shiftVec` is the same line and is checked against Python.
- A line is used only if it passes `viable` (no strand leaves the body, none under half its length, the body never
  under 0.8 of its reach). A form with no passing line down or up fails the STEP bar; do not lower the bar.
- A bar is written in the file's docstring before the run. A failure is exported and shown as a failure.
- The law files (`celestial.py`, `organic.py`, `elements.py`, `spindle.py`, `silhouette.py`, `_kit.py`) are not
  touched from here.
