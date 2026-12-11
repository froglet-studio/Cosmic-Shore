# Spec friends-rev172a: Rev 172 A - Halo crown, the Friends drawer, the right verb per row and the new profile card

Board: R172A.dc.html on Frogma (https://claude.ai/artifact/BBY7FtynauUCWruasaYcCq), tab Friends, version 1796766068-5954
Status: built, in PR (picked by Shombith, 2026-12-08: "Lets build A")
Allowed overrides: 0
Generators: Tools/Build/author_menu_arcade.py, Tools/Build/author_menu_friends_drawer.py

## Target

The Friends drawer in `Menu_Main.unity` (Drawer, written by `author_menu_friends_drawer.py`), the party molecule in
`PartyPanel.prefab` and the online row `PartyOnlineRow.prefab` (both written by `author_menu_arcade.py build_panel`), and
the profile card `FriendProfilePopup` in the drawer. Code: `ArcadeLobbyList` (layout), `FriendsListPanel` (which verb a
row shows, Join asks first), `KitOnlineRow` (the row's verb slot), `FriendProfilePopup` (card order).
Section: `Docs/MENU_REDESIGN_B.md` section 267.

## Regions

1. The drawer plate: the Arcade window's own plate over the sea, no blue wash.
2. The crown: the host in the central halo at the top, the party seats in one row under it, a bond from the host's rim
   to each seat's ring, each name under its seat, the host's name and role beside the host.
3. The online list: grouped rows, one verb per row in the verb slot, the whole row left of the verb answers the pointer.
4. The profile card beside the drawer: avatar, name, status, the row's verb first (full width), the other choice under
   it, Report and Block small at the foot.

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| host seat | the halo, 84 avatar | ring: domain colour; ripple: AvatarRippleBorder | h2 name, body-small role | label 56 right of centre | no | PartySlot Slot1, instance mods |
| party seat | 80 avatar, name under | TextLight name | body-small | step 124, drop 150 | no | PartySlot Slot2-4 |
| bond | rim to ring line | NeutralLightest | - | rims 56 / 40 | no | Bond Image, authored rect |
| row verb: Invite | call to invite | Cta outline (kit Cta) | button-small | verb slot | kit | KitButton Cta |
| row verb: Join / Accept | join their party / take their invite | Cta fill (kit Play) | button-small | verb slot | kit | KitButton Play |
| row verb: Spectate / Cancel | watch / withdraw | neutral (kit Default / Cancel) | button-small | verb slot | kit | KitButton |
| card primary | the row's verb | Cta / Play | button | 360 x 44 at 20,98 | kit | FriendProfilePopup primary slot |
| card secondary | the other choice | Default | button-small | 360 x 36 at 20,54 | kit | secondary slot |
| Report, Block | small at the foot | Default | button-small | 120 x 28 | kit | foot slots |
| Leave party | leave | Default | button-small | existing | kit | unchanged |

## States

| State | Looks like | Token / rule |
|---|---|---|
| rest | as the board | tokens above |
| hover | the kit's hover sheen | KitButton |
| focus | the kit's focus ring | ControlActive |
| pressed | the kit's pressed tint | KitButton |
| disabled | Spectate with no session: neutral, greyed | KitButton disabled |
| armed Join | first press of a Join that leaves your party shows a toast; the second press within 4 s joins | `joinLeavesPartyTemplate`, `joinConfirmSeconds` |
| invited you | the row's verb is Accept | `KitOnlineRow.acceptWord` |

## Text

Every word is an authored field: `KitOnlineRow.acceptWord` ("Accept"), `FriendsListPanel.joinLeavesPartyTemplate`
("Press again to leave your party and join {name}.", filled by `TemplateText.Fill`); the other words are the existing
fields. Type roles: names body-small, host name h2, buttons button / button-small (the board's 12-17 px sizes are read
as the nearest roles).

## Icons

No new icons; the row and the card keep the kit's existing glyphs.

## Motion

The host's two slow ripples (AvatarRippleBorder) are the only idle motion. No new motion.

## Devices

- PC: drawer 460 wide at its place; the card beside it.
- Phone: the drawer's existing scaling; the crown fits 3 seats in 372 at step 124.
- iPad: as PC at the canvas's match-height scale.
- Gamepad: the rows and card buttons keep their existing navigation order; the new card slots reuse the existing Join
  and Invite selectables (moved, not added).

## Literals

| Literal | Count | Token |
|---|---|---|
| #E6E9FF | 10 | TextLight (web text) |
| #00D4FF | 8 | ControlActive (web control, selection) |
| #747BAD | 7 | NeutralLightest (web text-soft) |
| #B9C0EE | 5 | Q1 |
| #434C89 | 4 | SurfaceLight (web surface-raised, line) |
| #99FF80 | 4 | Cta (web cta, cta-fill) |
| #00041F | 3 | SurfaceVeryDark (web ground, on-fill) |
| #00010A | 2 | SurfaceBlack (web ground-deep) |
| #8D95C8 | 1 | Q1 |
| #262E66 | 1 | Q1 |
| rgba(0,1,10,.55) | - | Q2 |
| rgba(0,1,10,.6) | - | Q2 |
| rgba(0,1,10,.7) | - | Q2 |
| rgba(0,1,10,.92) | - | Q2 |
| rgba(0,1,10,0) | - | Q2 |
| rgba(0,212,255,.06) | - | Q2 |
| rgba(0,4,31,.9) | - | Q2 |
| rgba(0,4,31,.98) | - | Q2 |
| rgba(153,255,128,.08) | - | Q2 |

## Questions

Q1. The board's soft text tints (#B9C0EE, #8D95C8) and the dark line #262E66 have no token.
Board: secondary words and a divider.
Meanwhile: the build keeps the existing tokens (TextLight, NeutralLightest, SurfaceLight); no new colour.

Q2. The board's translucent grounds and sheens have no named token.
Board: the plate at 90 %, card shades, hover sheens.
Meanwhile: the drawer is the existing plate with the blue wash removed; sheens are the kit's.

Q3. Should Join that leaves your party ask with a modal instead of a second press?
Board: "asks first".
Meanwhile: a two-press guard with a toast (4 s).

## Build map

| Change | File | Kind | Shared? |
|---|---|---|---|
| crown layout, bond rim to ring | ArcadeLobbyList.cs, author_menu_arcade.py | code + PartyPanel.prefab | Menu_Main only |
| row verb rules, Accept, Join asks first | FriendsListPanel.cs, KitOnlineRow.cs | code + PartyOnlineRow.prefab | Menu_Main only |
| whole row answers the pointer | author_menu_arcade.py | PartyOnlineRow.prefab | Menu_Main only |
| no blue wash; card layout | author_menu_friends_drawer.py, FriendProfilePopup.cs | Menu_Main.unity + code | no |
| tests | PartyTrayTests.cs | edit-mode tests | no |

## Differs from the board

- The drawer keeps its 460 width; to fit the host's name beside the halo, the host stands 56 left of the seat row's centre (the board centres it).
- Second pass: the blue sea behind the drawer is gone, the party has no box and no Invite button, every seat shows.
- No domain chip on the card: FriendProfile carries no domain name.
- Report and Block are small kit buttons, not text-only.
- The card's second choice says Join / Invite, not "Join their game" / "Invite to yours" (existing words kept).
- "Asks first" is a two-press toast confirm, not a modal (Q3).
- The host's halo is the existing AvatarRippleBorder at the bigger avatar size.
- Not run in Unity; the proof is the offline simulation.
