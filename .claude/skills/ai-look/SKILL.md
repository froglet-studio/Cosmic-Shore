---
name: ai-look
description: Audit a UI for the look of generated, unedited work - the froglet.games website, Windrift (Tumult), a Cosmic Shore menu or HUD, a Frogma board, an artifact - and return a score out of 100, area by area, with every place it loses points and the fix for each from the Froglet style guide. Runs Tools/Build/ai_look/audit.py (source or a real browser through render.js - colour, type, shape and surfaces, layout, icons, words, motion), then looks at the screenshots and judges what cannot be measured (composition, art and identity, craft). Use on "/ai-look", "does this look AI", "AI authenticity", "remove the AI look", "looks generated", "looks like AI slop", "make it look hand made", "audit the UI", "score the website", before marketing or a launch shows a screen to the public, and before a PR that restyles a page.
---

# /ai-look: does this UI read as generated?

## 0. What this is, in one paragraph

Shombith, 2026-12-15: "a tool or a command which can detect ai authenticity in the UI/UX of a game ... and give me a
detailed score and where it can be perfected." Nothing can tell who made a screen. What can be counted is the set of
habits people have learned to read as "a model made this and nobody looked twice" (the violet gradient, glass cards,
glows, pills, a stock font, three matching cards, emoji for icons, "seamless" and "unleash"), and how far a screen
sits from Froglet's own drawn style (`Docs/UI_STYLE_GUIDE.md`). The audit counts those, prices each, and names the
fix. 100 means none were found. Say this plainly whenever you hand over a score; never say "X percent AI".

## 1. The round

1. **Name the target and the profile** (`Tools/Build/ai_look/profiles.json`): `website`, `windrift`, `cosmic-shore`,
   or `froglet` for anything else Froglet makes; `default` for a UI with no house style.
2. **Measure.** From a real browser when the UI is a page (dead CSS costs nothing, and the screenshots come with it);
   from source otherwise. Commands in section 2.
3. **Look.** Read at most four screenshots (the worst pages from the report's page table, one of them at phone size)
   and judge the three areas the tool cannot measure, by `references/EYE_REVIEW.md`. Write the review JSON.
4. **Report.** Run the audit again with `--review`, send the Markdown report, and lead your reply with the score,
   the three biggest losses and their fixes. Say which parts were measured and which you judged.
5. **Update the hub.** People look at the hub, not at the report: the one artifact **AI-look hub**
   (https://claude.ai/artifact/J9XvnpTLGX9cTSLQ7H2adi, slug `8adc5df8-a7d8-4320-8e38-b7a1f710a71d`). Write each
   target's result with `--json`, build the page with `hub.py`, and republish it to that same artifact (the
   Artifact tool, with the artifact's current version as the base). Give every target that has a tab, or say which
   tab is older. Then give the person the link and the three biggest losses in a few lines; never paste the report.
6. **Fix only when asked.** The audit reports; it changes nothing. A fix to a page is its own change, checked
   against the page's owner (`/swimlanes`) and, for anything drawn, a Frogma round (`/frogma`).

## 2. Commands

```
# the website: build it, serve it, capture it, score it
cd ../Cosmic-Shore-landing-page && LANG=C.UTF-8 bundle exec jekyll build -d /tmp/site && (cd /tmp/site && python3 -m http.server 4173 &)
node Tools/Build/ai_look/render.js --out Logs/AiLook/site --base http://localhost:4173 / /vessels/ /arcade/ /arena/ /voyages/ /pilots/ /tumult/ /team/ /blog/ /support.html /screensaver/
python3 Tools/Build/ai_look/audit.py --rendered Logs/AiLook/site/render.json --src ../Cosmic-Shore-landing-page --profile website --md Logs/AiLook/site/report.md

# the live site works the same way: name full URLs instead of --base
# Windrift: its single-file build in a browser (first screen), and all of its UI source
(cd ../TumultTTG && npm run build)
node Tools/Build/ai_look/render.js --out Logs/AiLook/windrift --no-phone --fold --wait 2500 ../TumultTTG/dist/TUMULT.html
python3 Tools/Build/ai_look/audit.py --rendered Logs/AiLook/windrift/render.json --src ../TumultTTG/src/ui --profile windrift
python3 Tools/Build/ai_look/audit.py ../TumultTTG/src/ui --profile windrift --md Logs/AiLook/windrift/report.md

# any folder, file or single page from source (no browser needed)
python3 Tools/Build/ai_look/audit.py <folder or file> --profile froglet --md report.md --full

# Cosmic Shore in Unity: there is no CSS to read, so the look sheet is judged by eye (section 3)
python3 Tools/Build/unity_look/look.py menu HOME,HANGAR,PORT,PROFILE,CODEX
python3 Tools/Build/ai_look/audit.py Logs/LookSheet/*.png --review review.json --md report.md

# the hub: one page for every target (tabs in the order given)
python3 Tools/Build/ai_look/audit.py ... --json Logs/AiLook/website.json      # once per target
python3 Tools/Build/ai_look/hub.py "Website=Logs/AiLook/website.json" "Windrift=Logs/AiLook/windrift.json" --out Logs/AiLook/hub/index.html

# with the eye review; the gate; the controls
python3 Tools/Build/ai_look/audit.py <target> --review review.json --md report.md
python3 Tools/Build/ai_look/audit.py <target> --baseline base.json     # then later: --check base.json
python3 Tools/Build/ai_look/audit.py --self-test
```

`render.js` needs the `playwright` package and its Chromium (cloud sessions have both; it is not a dependency of
this repo). `--click "<selector>"` presses something before the capture (to get past a title screen); `--fold`
captures only the first screen; `--no-phone` skips the phone size.

## 3. What is measured, and what you judge

| Area | How | The tells |
|---|---|---|
| Colour | measured | violet to blue or pink gradients, gradient-filled headings, colours typed in place, white-film panels |
| Type | measured | stock fonts (Inter, Orbitron, Poppins...), too many faces, no type scale, wide capital labels everywhere |
| Shape and surfaces | measured | frosted glass, coloured glows, pills, rounded corners (Froglet cuts corners), blur blobs |
| Layout | measured | everything centred, rows of matching cards, spacing off the scale, the stock hero |
| Icons and imagery | measured | emoji and typed symbols as icons, sparkles, stock icon libraries, placeholder media, "Learn more →" |
| Words | measured | stock phrases, long dashes, "not just X, it's Y", three one-word sentences |
| Motion | measured | loops that never stop, hover lifts, `transition: all`, float / pulse / shimmer, no reduce-motion rule |
| Composition | **you, by eye** | is there a picture and a reading order, or stacked centred blocks |
| Art and identity | **you, by eye** | is the art the game's own and does any image read as generated |
| Craft and finish | **you, by eye** | alignment, cropping, states, the phone size, things left unfinished |

A Unity screen has only the three eye areas (plus `Tools/Build/audit_ui_color_literals.py` and the UI checklist for
its colours and words). Say so in the report; do not present a three-area score as the full audit.

## 4. Reading a report honestly

- A cost is a base for having the habit at all, plus its share of the places it could have been, capped so one habit
  cannot sink an area. The costs are tuned on two fixtures (`--self-test`): a page with every tell scores under 40,
  a page on the style guide scores 100. They are a ranking of what to fix first, not a measurement of people.
- The source audit counts every rule in every stylesheet, including ones no page uses any more. Prefer the browser.
- A habit the team keeps on purpose goes in the project's profile: `off` (with the reason in `kept`), an
  `allowed_glyphs` string, an `allowed_words` list, or a higher `free_*` number. A changed profile is a decision:
  name who made it in the commit.
- The pixel hints on a screenshot cost nothing and are often wrong on a space game (dark, saturated, symmetric by
  nature). Look at the frame.
- Generated pictures: the tool cannot see them. If an image reads as generated (smeared small detail, impossible
  hands or rigging, the same painterly finish on everything), say which image and why under Art and identity, and
  say you cannot know how it was made.

## 5. Where things are

- `Tools/Build/ai_look/audit.py` (the command, scoring, report, `--check`, `--self-test`), `signals.py` (every tell,
  its price and its fix), `facts.py` (the CSS, markup and script readers), `render.js` (the browser capture),
  `hub.py` (the hub page), `profiles.json` (house rules and fixes), `fixtures/` (the two controls).
- `Docs/UI/AI_LOOK_AUDIT.md`: the plain-words guide for the team. `references/EYE_REVIEW.md`: the eye rubric.
- Owner: Shombith (tooling, UI). The style rules the fixes quote: `Docs/UI_STYLE_GUIDE.md`.
