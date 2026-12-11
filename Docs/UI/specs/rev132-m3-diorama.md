# Spec rev132-m3-diorama: the Diorama game card on the level's own picture

Board: R132M3.dc.html ("Rev 132 M3 - Frame + Diorama", Frogma archive, Game Cards tab), version 1795519477-9078
Status: built (PR #2356; picked by Shombith, 2026-11-29: "Lets build m3 + dioroma the screenshots in the card should be the og one of that level or inspired from it")
Allowed overrides: 0
Generators: Tools/Build/author_menu_arcade.py, Tools/Build/author_card_acts.py, Tools/Build/author_ui_kit_sprites.py

## Target

`ArcadeGameCard.prefab` (the Arcade grid's card, every arcade mode), written by `author_menu_arcade.py build_card`. No
scene override: Menu_Main instances the prefab. The Arena card is untouched.

## Regions

The Poster as built (Rev 128 E, section 222) keeps its name, fade, tag, star and reveal panel. The picture becomes
three planes inside the card's clip:
- **Back:** the mode's own `CardBackground` (the `/cardart` render of that mode's arena, inside the cell): "the og one
  of that level". The board's S1 frames were generic game frames; the render is per mode, so every card has its own.
- **Middle (`Clip/Act/Mid`):** the prop (hoop, ring, crystal or rival), three shot slots, ten pane slots, the bloom.
- **Front (`Clip/Act/Front`):** the hull (GameCard's `VesselIcon`, Hull_Lit) and the word.

## Components

| Part | Token | Unity |
|---|---|---|
| Hoop / ring, crystal, pane, ball | `TextLight` | `kit_hoop_line`, `kit_diamond_line`, `kit_box_line`, `kit_ring_fill` (new kit sprites, white, tinted) |
| Bloom | `TextLight` | `kit_ring_glow` |
| Rival | the mode's hull, mirrored | `KitDioramaAct` |
| Word | `TextLight`, H3 (Aldrich 22) | TMP + `KitText`; the word is authored in `card_acts.json` |

## States

| State | Looks like |
|---|---|
| rest | the planes flat, the hull at the start of its path, the prop in place, no shot, no word |
| hover / pad focus | the reveal panel opens; the planes part (back +6,+3 and 1.03; middle -4,-2; front -12,-6 and 1.06); the act loops every 2.6 s |
| touch | rest (no hover) |
| locked | the planes part but the hull does not act; the prop dims with the art |

## Text

One word per mode (`Tools/Build/card_acts.json`): "+1", "First", "Through", "Hit", "Joust"; empty shows nothing.

## Icons

No new icons. The element tag, the star and the lock are the Poster's, unchanged. The props are kit sprites (above).

## Motion

From the board's CSS: the hull flies its path between 8% and 62% of the loop (smoothstep); the shot in its window; at
the impact the prop pulses, bursts or is knocked off, the panes fly and fade, the bloom opens over 30% of the loop and
the word rises 22. Seven kinds (`CardActKind`): None, Reach, Gate, Score, Shoot, Smash, Ram; 86 cards mapped.

## Differs from the board

- The back plane is the mode's own render, not S1's frame (the ask).
- One hull per card (GameCard's resolved vessel); the board drew the four modes' hulls the same way.
- The board's 76-84 px hull is 84 at the reference card; it does not scale with a wider card (the parts' positions do).

## Devices

- PC: the board's size (341 x 296 at 1920 x 1080); pointer hover plays the act.
- Phone: the PC UI scaled (the style guide's rule); touch has no hover, so the card stays at rest and a tap opens it.
- iPad: as the phone.
- Gamepad: pad focus plays the act exactly as hover does (`KitPosterReveal` select / deselect); the focus ring is the tile's, unchanged.

## Literals

None in code. The words are authored in `Tools/Build/card_acts.json` (written into `CardActLibrary.asset`); the
prefab's "+1" in the Word text is a placeholder replaced at draw time.

## Questions

1. Should the Arena card (tall layout) become a Diorama too? Meanwhile: unchanged.
2. The hull chip at the bottom right is gone (the hull is in the picture, as the board draws it), so `KitPosterReveal.hull`
   is now empty on purpose: the hull acts instead of fading. Meanwhile: as built.

## Build map

| Board | Unity |
|---|---|
| `.pic` / the frame | `Clip/Band/Art` (the mode's `CardBackground`), the back plane |
| `.mid` / the prop | `Clip/Act/Mid` (Target, Shot0-2, Piece0-9, Bloom) |
| `.front` / `.ves` | `Clip/Act/Front` (VesselIcon, Word) |
| `:hover` parting | `KitDioramaAct.SetReveal`, driven by `KitPosterReveal` |
| the act's keyframes | `KitDioramaAct.Pose`, looks in `CardActLibrary.asset` |
