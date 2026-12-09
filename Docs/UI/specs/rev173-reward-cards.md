# Spec rev173-reward-cards: Rev 173 - reward cards: omni crystal, pilot and artifact at Common, Rare, Epic and Legendary

Board: R173Sheet.dc.html, R173Omni.dc.html, R173Pilot.dc.html, R173Artifact.dc.html on Frogma (https://claude.ai/artifact/BBY7FtynauUCWruasaYcCq), tab Rewards, version 1796767114-2c74
Status: approved (Shombith, 2026-12-08: Rev 169 "Lets do C", Rev 173 "approved", then "Build it now", in the project thread)
Allowed overrides: 0

## Target

The reward popup over Menu_Main (`RewardCardsModal`, modal type `REWARDS = 23`), built in code by
`ScreenSwitcher.EnsureRewardCardsModal` (ScreenSwitcher.Rewards.cs) with the Voyage window's kit (`VoyageKit`), as the
What's new window is. Its words are `Assets/Resources/RewardCards.asset` (`RewardCardsSO`). It opens by itself when a
deal waits in `RewardCardsQueue` and the menu is at rest (Ready, no veil, no guide, no other window). No reward source
calls `RewardCardsQueue.Enqueue` yet (Shombith: no real rewards until he names them); the preview deal is queued from
FrogletTools > Interface > Preview Reward Cards in Play Mode.

## Regions

The board's 1920 x 1080 frame fitted to the canvas (`VoyageKit.Fit`): a dim with a soft glow, the header at y 118 (the
trigger's kicker over the result line), the row of up to four cards at y 250 (530 tall, 48 apart, bottom aligned so the
taller rarities stand up), the count line at y 820 ("2 of 4 turned"), and the buttons at the foot right (Turn all,
Turn, Continue).

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| card (back) | face down, a choice | plate Popup, edge Outline, diamond and pips Light / Sub | label 14 | 300 wide, 420 + 30 per tier tall | 10 | `RewardCardView` Back |
| card (face) | the reward | ground kit gradient, edge Outline, art, kind / name / line / amount Light / Sub | label 14, h2 28, body 18 | as above | 10 | `RewardCardView` Face |
| rarity frame | tells the rarity without colour | Rare ticks, Epic ring, Legendary second frame, rays and crest; Light at fades | - | - | 10 | `RewardCardView` Shell, `RewardLineArt` |
| button "Turn all" | quiet, X / West | plate Popup, edge Sub, label Light | button 18 | 240 x 56 | 10 | `VoyageKit.Quiet` |
| button "Turn" | quiet, turns the next card | as above | button 18 | 220 x 56 | 10 | `VoyageKit.Quiet` |
| button "Continue" | the call to action (Lime), A; grants and closes | CtaFill, CtaText | button 18 | 260 x 56 | soft band | `VoyageKit.Cta` |

## States

| State | Looks like | Token / rule |
|---|---|---|
| dealt | every card face down, Continue present from the start (no Claim step) | Shombith's answer 4 |
| focus | the pad's selection on a card shows a Cyan line | ControlActive (web selection) |
| turning | the card's reveal for its rarity (Motion) | `RewardReveal.Sample` |
| legendary turning | the other cards dim for 3.3 s | `RewardReveal.DimOthers` |
| all turned | Turn and Turn all hide; Continue keeps focus | - |
| closed | the deal counts as granted (no reward source yet) | Shombith's answer 4 |

## Text

Every word is a `RewardCardsSO` field: title, header join, the count template "{shown} of {total} turned", Turn /
Turn all / Continue labels and keys, the kind join, the four rarity names, and per preview card kind, name, line,
amount. The trigger's kicker and result line come with each deal (`RewardDeal`). Sizes as the board, snapped to the
type roles: label 14, body 18, h2 28, h1 36; the board's 12 / 16 / 24-30 px marks are drawn at the nearest role.

## Icons

None. The card art is a sprite per card (omni crystal, pilot avatar, artifact); the keycaps are the kit's boxes.

## Motion

One reveal per rarity, each a pure timeline sampled every frame (`RewardReveal.Sample`):
- Common, Flip (0.56 s): the card turns over.
- Rare, Lift and sheen (1.75 s): lifts, turns, a sheen crosses the face.
- Epic, Charge and burst (3.2 s): shakes as it charges, bursts twice, turns.
- Legendary, Rise and crown (4.15 s): rises, the others dim, a trace runs the frame, rays turn, the crest lands.
No idle motion after a card rests.

## Devices

- PC: the board's layout at 1920 x 1080, fitted evenly to other sizes.
- Phone: the same frame scaled to the canvas height; words at 14 and up.
- iPad: 4:3 is narrower, so the fit scales the frame down to the width.
- Gamepad: left and right walk the cards, A on a card turns it, X turns all, down goes to the buttons, A on Continue.

## Literals

| Literal | Count | Token |
|---|---|---|
| #E6E9FF | 132 | TextLight (web text) |
| #434C89 | 31 | SurfaceLight (web surface-raised, line) |
| #747BAD | 20 | NeutralLightest (web text-soft) |
| #00041F | 15 | SurfaceVeryDark (web ground, on-fill) |
| #758FFB | 15 | Q2 (sea lines and the blue rarity ramp) |
| #B9C9FA | 6 | Q2 (sea lines and the blue rarity ramp) |
| #16017F | 6 | Q1 (the rarity ramp: card grounds) |
| #99FF80 | 3 | Cta (web cta, cta-fill) |
| #0E1438 | 3 | Q1 (the rarity ramp: card grounds) |
| #141B4A | 3 | Q1 (the rarity ramp: card grounds) |
| #0A0F3A | 3 | Q1 (the rarity ramp: card grounds) |
| #566DFE | 3 | Q1 (the rarity ramp: card grounds) |
| #230BB0 | 3 | Q1 (the rarity ramp: card grounds) |
| #96ACFC | 3 | Q2 (sea lines and the blue rarity ramp) |
| #00010A | 1 | SurfaceBlack (web ground-deep) |
| #A600FF | 1 | Tooltip (web tooltip, commit, commit-fill) |
| #FFFFFF | 1 | UITheme.OnCommit (web on-commit) |
| #00D4FF | 1 | ControlActive (web control, selection) |
| rgba(0,4,31,.78) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(0,4,31,.86) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(0,4,31,.96) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(0,4,31,0) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(117,143,251,.16) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(117,143,251,0) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(150,172,252,.24) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(150,172,252,.6) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(153,255,128,0) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(185,201,250,.32) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(230,233,255,.8) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(230,233,255,.9) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(230,233,255,0) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |
| rgba(67,76,137,.9) | - | Q3 (dim, plate, fades: the kit colours at an alpha) |


## Questions

Q1. The board's rarity ramp (#0E1438, #141B4A, #0A0F3A, #16017F, #230BB0, #566DFE) has no token; rarity has no colour
family. Board: a neutral blue ramp darkest at Common. Meanwhile: the card grounds use the kit's gradient at rising
strength and rarity is told by the frame details (ticks, ring, second frame, crest) and the reveal, not by a colour.

Q2. The sea-line blues (#758FFB, #96ACFC, #B9C9FA) are the Home backdrop and the ramp's highlights. Board: the menu
behind and glints. Meanwhile: the real menu shows behind the dim; the glints are the kit's Light at a fade.

Q3. The dim, the plate and the soft fades are translucent colours. Board: rgba of ground, line and text. Meanwhile: the kit's Popup at .78 / .86 / .96 and
Outline / Light at a fade.

Q4. What grants a reward, and from where (after a game, sign-in, a quest)? Board: three trigger headers. Meanwhile:
nothing enqueues a deal in the game; `RewardCardsQueue.Enqueue` is the one door, and the preview tool uses it.

## Build map

| Change | File | Kind | Shared? |
|---|---|---|---|
| the window | Assets/_Scripts/UI/Modals/RewardCardsModal.cs | code (built at start) | Menu_Main only |
| one card | Assets/_Scripts/UI/Modals/RewardCardView.cs, RewardLineArt.cs | code | - |
| the reveals | Assets/_Scripts/UI/Modals/RewardReveal.cs | code (pure) | - |
| the queue | Assets/_Scripts/UI/Modals/RewardCardsQueue.cs | code (pure rules) | - |
| the words | Assets/_Scripts/ScriptableObjects/RewardCardsSO.cs, Assets/Resources/RewardCards.asset | data | - |
| build and auto-open | Assets/_Scripts/UI/ScreenSwitcher.cs (enum, one call), ScreenSwitcher.Rewards.cs | code | Menu_Main |
| preview | Assets/_Scripts/Editor/RewardCardsPreviewTool.cs | FrogletTools | - |
| test | Assets/_Scripts/Tests/Editor/RewardRevealTests.cs | edit-mode | - |

## Differs from the board

- The card grounds use the kit's gradient, not the board's blue ramp (Q1).
- The cut corner is the kit's 10 px sliver, not the board's 14 px.
- The turn is a horizontal squash in the overlay canvas (no perspective in a Screen Space Overlay canvas), not a 3D flip.
- No reward source is wired (Q4); the popup is reached only through the preview tool for now.
- The preview deal shows one card of each rarity (omni crystals Common, Hydra Rare, Volt Epic, Aegis Legendary); the
  sheet's twelve cards are an asset edit away.
