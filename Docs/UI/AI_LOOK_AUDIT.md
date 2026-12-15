# The AI-look audit

A score out of 100 for how much a screen reads as generated and unedited, area by area, with every place it loses
points and the fix for each. For the website, Windrift, Cosmic Shore's menus and anything else Froglet shows people.
Asked for by Shombith, 2026-12-15, before marketing work begins on the website. Owner: Shombith.

**See it:** the AI-look hub, https://claude.ai/artifact/J9XvnpTLGX9cTSLQ7H2adi. One tab per target: the score, a
bar for each area, every page with its thumbnail and score, and each finding as a row that opens to its fix and the
places. Choose an area to see only its findings. A `/ai-look` session rebuilds it (`Tools/Build/ai_look/hub.py`).

**In a Claude session:** `/ai-look` and name the target ("/ai-look the website", "/ai-look Windrift's home screen").
**By hand:** `python3 Tools/Build/ai_look/audit.py <folder or file> --profile website --md report.md`.

## What the number means

Nothing can tell who made a screen, and the audit does not try. It counts the habits people have learned to read as
"a model made this and nobody looked twice", and how far the screen sits from our own style guide
(`Docs/UI_STYLE_GUIDE.md`). **100 means none of those habits were found.** A low score does not prove a model made
it; a hand-made page full of glass cards and glows scores low too, and it should, because readers judge it the same.

| Score | Reads as |
|---|---|
| 85 to 100 | made by hand |
| 70 to 84 | mostly its own, with a few stock habits |
| 50 to 69 | generated in places |
| under 50 | generated |

## What it looks at

Seven areas are measured from the page's source, or better, from a real browser (so styles no page uses any more
cost nothing): **colour, type, shape and surfaces, layout, icons and imagery, words, motion.** Three more can only
be judged by looking, which the `/ai-look` session does from screenshots: **composition, art and identity, craft
and finish.** The report says which is which. A Unity screen has no page source, so it gets the three judged areas
from the look sheet (`Docs/LOOK_SHEET.md`).

Each finding has a price (a base for having the habit at all, plus its share of the places it could have been, with
a cap), the files and lines, why readers notice it and the fix in the style guide's words. Fix from the top.

## Keeping something on purpose

Some habits are ours by choice. A project's entry in `Tools/Build/ai_look/profiles.json` can switch a finding off
(`off`, with the reason in `kept`), allow a symbol (`allowed_glyphs`) or a word (`allowed_words`), or allow more of
a thing (`free_loops` and its siblings). Changing a profile is a design decision: say who made it in the commit.

## Holding the line

`--baseline base.json` records today's result; `--check base.json` fails when the score falls or a new habit
appears. No workflow runs it yet; add it to a repository's checks once its score is where the team wants it.

## What it cannot do

- It cannot see whether a picture was generated. The eye review says which images read that way and why.
- It reads CSS, markup and the words in scripts. It does not read Unity prefabs; a Unity screen is judged by eye.
- Motion is judged from the rules, not from watching. Whether a transition feels right needs a person.
- The prices are tuned on two test pages (`--self-test`), not on a study of readers. Treat the score as an order of
  work, and move a price in `signals.py` when the team disagrees with it.

## First results (2026-12-15)

| Target | How | Score |
|---|---|---|
| froglet.games, 11 pages, local build of `main` | browser, measured areas only | 58 |
| froglet.games with the eye review of 4 frames | browser + eye | 63 |
| Windrift, all UI source (`src/ui`) | source | 64 |
| Windrift, first screen of the 2.152 build | browser | 76 |

The website's largest losses: Inter carries 74% of the text on screen (the guide says Aldrich and Chakra Petch),
coloured glows, 19 loops that never stop, frosted glass, hover lifts, long dashes in the vessel descriptions.
Windrift's: emoji and typed symbols used as icons, loops, glows, rounded corners.
