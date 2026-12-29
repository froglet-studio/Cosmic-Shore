# Level pictures

One picture for each level of a game, as the Froglet Atlas shows it on its Games workbench:
`<Game>-I<1 to 4>.png`, 864 by 576, where `<Game>` is the card asset's name without `ArcadeGame` (`SkimRace-I2.png`).

- They are put here from the Atlas: **New picture** on a level films it in Amoebius (`Port/src/CosmicShore.Player/FilmCamera.cs`,
  the `arena` shot and `fit=1`), or takes an uploaded one, and the Hub opens the pull request.
- A level with no file here shows the picture drawn from its arena offline by froglet-tools' `atlas/tools/level_shots.py`,
  which uses this repo's `Tools/Build/render_card_backgrounds.py`.
- No build reads this folder. A game's card in the menus is its own picture (`/cardart`).
