# The Onboarding tree

Garrett, 2026-12-09, on an old idea called Lillypad, now the Onboarding tab of the atlas: "it will hold all of the
concepts as nodes and all the edges will connect to each concept's prerequisite. people should be able to understand
our whole game, and any concept that they need to understand first is sharing an edge. [...] concepts should have
unlimited possibility for question and example generation. e.g. the pythagorean theorem never runs out of triangles.
[...] everyone should have a profile with more than just saved views it should be everything they have done and learned
by getting 100% on a random 5 questions."

`concepts.yaml` here is the tree. The atlas's Onboarding view (`Tools/Build/froglet_atlas/views/onboarding.py`) draws
it; the words are in the glossary's "Learning on the atlas" group (`Docs/LoopAtlas/GLOSSARY.md`).

## What is in it

- A **concept** is an idea that can make examples and questions without end. Its card holds four parts:
  1. a **description**: what it is (`what`), what it does (`does`), how to use it (`use`);
  2. **examples** (`examples`), and an "Another example" button that works one out from the test's generators;
  3. a **test** (`test`): five questions drawn at random from its generators; all five right is a **pass**;
  4. the people who **passed** it.
- A **fact** (`kind: fact`) is only stated (`what`), on the assumption that you understand what it points to. It has
  no test.
- **Prerequisites** (`needs`) are the edges: concepts or facts that must be understood first. The view puts each node
  one row above the deepest thing it needs, so the bottom row needs nothing; an arrow points down to each prerequisite.
- Each node has a **subject** (its colour) and a **source** (`src`), the doc or asset it was read from. Assets and code
  win over docs; when the game changes, the source is where to look.
- The rows are the **rungs** of a ladder (Shombith, 2026-12-23: "the first thing should be how they install Unity and
  everything ... And then they go up above"). The bottom rungs are the subject `setup` (accounts, the Froglet Hub,
  Unity, the code, the first Play, Claude Code); the first concepts of the game need them. `rungs` at the top of
  `concepts.yaml` names each row, bottom first; a new concept that adds a row needs one more name there (the check
  says so).
- Everything is open from the first visit: nothing is locked, dimmed or hidden by a test not taken. Testing is
  optional and starts easy: a quick check of three questions, the answer shown after each, that records nothing; the
  full test below is the pass.

## Questions that never run out

A concept's `test` is a list of generators, never a fixed list of questions:

| Generator | Fields | What it does |
| --- | --- | --- |
| `pick` | `table`, `ask`, `answer`, `where`, `among`, `wrong`, `cross` | Takes a random row of a table and fills `{field}` in `ask` from it. The right option is the row's `answer` field; the wrong ones are other values of that field (`among: <field>` prefers rows that share that field, such as the same vessel; `wrong` adds options). A value that is also right for the same question is never offered as wrong. `cross: true` takes a second row too, its fields named `{field2}`. |
| `num` | `vars`, `ask`, `answer`, `when` | Draws whole numbers in `vars: {x: [lo, hi]}`, keeps them when `when` holds, and works `answer` out (`+ - * /`, brackets, `min`, `max`, one comparison, whose answer is yes or no). Wrong options are near misses. |

Tables come from two places:

- written in `concepts.yaml` under `tables` (the arena games, the intensity rungs, how petals move, ...);
- built from the repo each time the atlas is built, so the questions follow the game: `abilities` and `upgrades`
  (every vessel's four abilities and level-5 upgrades, from the Fleet view, which reads the shipped ability maps),
  `games` (every listed game card, from the Games view), `terms` (the atlas glossary, with each term's own word blanked
  out of its definition), `tiers` (the loop ladder) and `prereqs` (this tree's own edges).

The card shows how many different questions each concept can ask. The check refuses a concept that cannot ask five.

## Passes and profiles

A pass is written to the atlas database under your own id (`passes/<your id>`; only you can write it, everyone signed
in can read it), and kept in your browser too, so a test passed before you sign in reaches your profile once you do.
The **profile** (◎ Profile in the header, or a name under "Passed by") shows what a person learned (their passes and
what they are ready for next), what they did on the atlas (comments pinned on nodes, requests, decisions), their saved
views (your own only) and, when the People view has them, their commits and pull requests.

The test runs in the page, so a pass is a record of honest effort, not proof: anyone determined could write their own
record. It is the beginning of the idea, not an exam.

## Add a concept or a fact

1. Find where it belongs: what must be understood first (`needs`) and what it unlocks. Prefer splitting a big idea into
   two concepts joined by an edge over one concept with a long description.
2. Write the description in plain words, each part one or two sentences, with the doc or asset it came from as `src`.
3. Write two or three examples, then the test: at least one generator that can ask many questions. A table of real
   game data (or a `num` generator over the rule the concept states) beats a hand list. If the data lives in the repo,
   add a built table in `built_tables()` in `Tools/Build/froglet_atlas/onboarding.py` rather than copying it here.
4. Run `python3 Tools/Build/froglet_atlas self-test` (it checks the tree and draws twenty tests from every concept)
   and `python3 Tools/Build/froglet_atlas build --only onboarding,fleet,games,terms --html <dir>`, then open
   `<dir>/index.html#onboarding` and take the test yourself.
5. The atlas shows it after the next republish (`/loop-atlas` section 6).
