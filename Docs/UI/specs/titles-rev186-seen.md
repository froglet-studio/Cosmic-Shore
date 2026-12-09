# Spec titles-rev186-seen: the title card in your profile, the Friends drawer and the faction

Board: Frogma v2 (https://claude.ai/artifact/BBY7FtynauUCWruasaYcCq), Profile Cards tab, Rev 186 `R186Profile.dc.html` (4a Your profile) and `R186Seen.dc.html` (4b Seen by others), read at the Rev 186 publish (branch claude/project-thread-7shmu9, commit e566e3c4b)
Status: built, branch claude/project-thread-rtzb1g (the card picked: Rev 182 A, 184 A, 185 B; Q2 and the Stats tab decided by Shombith 2026-12-09; the screens await his approval on Frogma)
Allowed overrides: 0
Generators: author_menu_friends_drawer.py, author_menu_port.py, author_menu_profile.py

## Target

Three places show the one finished title card (card A Standard, rarity as a colour set in Nocturne, Depth ground):
1. **Your profile** (4a): the card at the left of the Profile's Record tab (`ProfileTitlesPanel` in `ProfileView.prefab`, `author_menu_profile.py`; the old record moves to a new Stats tab, Shombith 2026-12-09), beside the record numbers, last ten match titles, the streak, the three ladders closest to their next step and the count by rarity.
2. **Friends drawer** (4b, left): each row (`KitOnlineRow`) carries the friend's banner title in its family's type under the name; opening a row shows the friend's full card beside the drawer (`FriendProfilePopup`, `author_menu_friends_drawer.py`), with the row's verb (Join or Invite) and Profile under it.
3. **Faction** (4b, right): a roster of cards by role, captain first. The game has no roster today (one global faction, All Pilots, a Vivox chat in the Port's Faction tab): where it goes is Q2.

The card itself (prefab, colours, effects, title data) is the title foundation's (thread "Design match titles system"); this spec places it and feeds it.

## Regions

- 4a: card 400x648 at left; record grid (6 numbers, 3 by 2); last ten matches row (badges, newest left) and streak line; three ladder bars; rarity counts and "Customize the card".
- 4b Friends: drawer rows 520x84 (avatar in domain ring, name, banner title line, status at right); the open row ringed in selection; the card 340x551 beside the drawer; Join (commit) and Profile (default) under the card; one line of help.
- 4b Faction: cards 200x324 in a 3-wide grid, captain first; a count line under it.

## Components

| Component | Role | Tokens | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| Title card | the player's card | the card's own (Q1) | card's | card's | card's | title foundation's card prefab, `TitleCardView` (name per its PR) |
| Row banner line | banner title under a friend's name | the title family's type and colour (card's) | Caption | 4 under the name | none | a new `TMP_Text` on `KitOnlineRow`, filled by the foundation's one-line renderer |
| Open-row ring | the row whose card is open | ControlActive | - | inset 2 | none | the row's existing selection ring |
| Join / Profile | the row's verb, the record | Commit, Default kit variants | Button | 12 gap | kit | the popup's existing join and a new Profile button (KitButton) |
| Record numbers | 4a | TextLight, NeutralLightest labels | Label / Number | 24 rows | none | `ProfileRecordWindow` fields |
| Ladder bar | 4a | TextLight fill on SurfaceDark track | Small | 12 | none | Image fill, anchorMax.x |

## States

- Row: rest, hover (opens the card after the popup's existing delay), focus (pad: opens the card, as today), open (selection ring), disabled n/a.
- Card: shown, hidden; a friend with no title data shows the card with no banner (Q3).
- Join / Profile: rest, hover, focus, pressed, disabled (Join hidden when there is nothing to join, as today).

## Text

Every word is an authored field: the record labels, "Your last ten matches", "Jouster streak" template `{title} streak`, "{n} of 10", the ladder next-step template `{title} at {count}`, "Titles by rarity", "Customize the card", the Profile button word, the faction count line `{captain} first, then by matches played this week. {shown} of {total} shown.` Title names and rarity words come from the title catalog (the foundation's authored data).

## Icons

Title badges (the foundation's), rarity pips (the card's), the kit's A and Y key caps.

## Motion

None new on these boards: the card keeps its own effects (Rev 183 D band, Rev 184 inside effects). The popup keeps its open delay and fade.

## Devices

- PC: as drawn at 1920x1080; the drawer card sits beside the drawer as today.
- Phone: the card opens over the drawer, scaled to fit the safe height; the roster shows 2 wide.
- iPad: as PC, scaled by match height.
- Gamepad: moving focus down the rows opens each friend's card (today's behaviour); A is the row's verb, Y opens Profile; in the roster, focus moves card to card and A opens the full card.

## Literals

| Literal | Count | Token |
|---|---|---|
| #E6E9FF | 241 | TextLight (web text) |
| #00041F | 23 | SurfaceVeryDark (web ground, on-fill) |
| #434C89 | 19 | SurfaceLight (web surface-raised, line) |
| #00D4FF | 10 | ControlActive (web control, selection) |
| #00010A | 8 | SurfaceBlack (web ground-deep) |
| #A600FF | 7 | Tooltip (web tooltip, commit, commit-fill) |
| #747BAD | 6 | NeutralLightest (web text-soft) |
| #FFFFFF | 1 | UITheme.OnCommit (web on-commit) |
| #99FF80 | 1 | Cta (web cta, cta-fill) |
| #4BD5D4 | 1146 | Q1: the card's colour set (Nocturne), the foundation's |
| #ECBD44 | 338 | Q1: the card's colour set |
| #E8614E | 104 | Q1: the card's colour set |
| #739AFB | 22 | Q1: the card's colour set |
| #758FFB | 8 | Q1: the card's colour set |
| #B9C9FA | 8 | Q1: the card's colour set |
| #480135 | 8 | Q1: the card's colour set |
| #15E8DC | 7 | Q1: the card's colour set |
| #FFBC5D | 6 | Q1: the card's colour set |
| #FE5645 | 5 | Q1: the card's colour set |
| #C800C3 | 5 | Q1: the card's colour set |
| #566DFE | 5 | Q1: the card's colour set |
| #96ACFC | 4 | Q1: the card's colour set |
| #262E66 | 4 | Q4: the row's hairline, nearest SurfaceDark |
| #081F5C | 4 | Q1: the card's colour set |
| #8D95C8 | 3 | Q4: help text, nearest NeutralLightest |
| #B9C0EE | 2 | Q4: body text, nearest TextLight |
| #0A1A4F | 2 | Q1: the card's colour set |

## Questions

Q1. Which colour-set tokens paint the card?
Board: Nocturne pigments for the rarity rim and face, the family theme as a halo.
Meanwhile: none here: the card is the foundation's prefab and this build never paints it.

Q2. Where is the faction roster, with one global faction and no member list?
Board: a 3-wide grid of six of 24 cards, captain first, on a "Your faction" page.
Meanwhile: ANSWERED (Shombith, 2026-12-09, decision card): pressing a sender in the Port's Faction chat opens their title card; no roster until real factions exist. The sender's TitleCardData compact string rides with each chat message.

Q3. What does a friend's card show when their client has not published title data (older build, never played a titled match)?
Board: every card has a banner title.
Meanwhile: the card without a banner line and no trackers (the foundation's empty state); the row shows no title line.

Q4. Three greys with no token (row hairline, help text, body text).
Board: #262E66, #8D95C8, #B9C0EE.
Meanwhile: SurfaceDark, NeutralLightest, TextLight.

## Build map

| Change | File | Prefab / scene / code | Shared? |
|---|---|---|---|
| Friend's card payload published with presence | `FriendPresenceActivity.cs` (+1 optional DataMember) | code | every client's presence (additive, old clients ignore it) |
| Row banner line | `KitOnlineRow.cs`, `author_menu_friends_drawer.py` | Menu_Main drawer | Menu_Main only |
| Card in the popup, Profile button | `FriendProfilePopup.cs`, `author_menu_friends_drawer.py` | Menu_Main drawer | Menu_Main only |
| Card and the 4a panels on the Record tab; Stats tab | `ProfileTitlesPanel.cs`, `ProfileColorSetsPanel.cs`, `author_menu_profile.py` | ProfileView.prefab | Menu_Main only |
| Faction: a sender's card from the chat | `FactionMessageRow.cs`, `FactionMessagesPane.cs`, `FactionChatService` | Port, Menu_Main | Menu_Main only |

## Differs from the board

- The board's drawer is drawn at 560 wide; the built drawer is 460 (Rev 172 A second pass). The card sits beside it at the board's size.
- "Profile" under the card opens the friend's record, which does not exist for another player yet: it opens their card full size until a read of another player's record exists.
- The drawer card stacks the title card (360x583) over the existing body (state, game, the row's verb, Report /
  Block), so it is 400 x 883, taller than the board's card + two buttons. No Profile (Y) button: another player's record
  cannot be read yet.
- A friend's card only: a pilot online who is not your friend has no card in the drawer (presence is the friends
  service's). The card goes out with presence when it is set (sign-in, menu, party, match), not on every save.
- Faction: no roster (Q2); a sender's card opens beside Report / Mute. Messages from an older build carry none, and an
  older build shows a new message's sender name followed by the card text (the metadata grew): flagged in the PR.
- 4a: no "Wins" or "Favourite" numbers (not recorded) and no "last ten matches" row: TITLE_DATA keeps the current run
  (title and length), not a history. Shown instead: Sessions, Titles held, Best rarity, and the streak line.
- Proof: `Docs/Look/rev186-seen_2026-12-09.jpg`, `Docs/Look/rev186-profile_2026-12-09.jpg` (board beside a layout
  simulation from the generators' constants; the card itself is the foundation's TitleCardView, drawn as a box).
