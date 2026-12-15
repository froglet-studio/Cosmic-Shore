# The eye review

The three areas the audit cannot measure. Read at most four screenshots (the report's worst pages, one at phone
size; for a game, the look sheet). Score each area 0 to 100 against the anchors, say what you saw in one or two
sentences that name the screen, and give fixes someone can act on. Judge the screen, not the team: you cannot know
how anything was made, so write "reads as", never "is".

## Composition

Does the screen have a picture and a reading order, or is it blocks stacked down the middle?

- **90+** One clear subject. Text sits against the art on a real edge. Sizes follow importance. Nothing is there to
  fill space. You could not swap this layout onto another product.
- **70** A sound layout with one borrowed pattern (a stat row, a strip of equal cards) or one dead band of space.
- **50** A template: label, heading, sentence, two buttons, three cards, repeated section after section.
- **30 or less** Every block centred, equal weight everywhere, sections that could be reordered with no loss.

## Art and identity

Is what you see the game's own, and would you know whose it is with the logo covered?

- **90+** Real frames of the game, its own icons, shapes and type; the house style is visible in the small parts
  (Froglet: the cut corner, the element symbols, the six colour families, sea lines).
- **70** The game's own art, set in a generic frame; or strong identity with one image that reads as generated.
- **50** Mostly decoration (gradients, glows, abstract shapes) with a little real art; or key art that reads as
  generated (smeared small detail, wrong hands, rigging or text, the same glossy painterly finish throughout).
- **30 or less** No real art. Could be any product. Pictures read as generated or stock.

Name each image that reads as generated and say what gives that impression. Say that you cannot know its origin.

## Craft and finish

Did someone look at this at every size and in every state?

- **90+** Edges line up, text never clips or orphans, images are cropped on purpose, the phone size is designed (not
  squeezed), hover, focus and empty states exist, nothing overlaps.
- **70** One or two slips: a clipped label, an overlapping banner, an awkward wrap at phone size.
- **50** Several: uneven gaps, overflow, placeholder or empty sections, a phone layout that only stacks.
- **30 or less** Broken or unfinished in the first screen.

## The review file

```json
{
  "reviewer": "Claude, /ai-look",
  "looked_at": ["Logs/AiLook/site/home-desktop.png", "Logs/AiLook/site/home-phone.png"],
  "areas": {
    "Composition": {"score": 74, "saw": "Home: ...", "fixes": ["..."]},
    "Art and identity": {"score": 80, "saw": "...", "fixes": ["..."]},
    "Craft and finish": {"score": 70, "saw": "...", "fixes": ["..."]}
  },
  "notes": ["anything the capture could not show, such as motion"]
}
```

Hand it in with `--review review.json`. The three areas weigh the same as a measured area. What a still cannot
show (how a transition feels, whether a loop distracts, sound) goes in `notes`, with "needs a person in a browser"
or "needs the Unity editor".
