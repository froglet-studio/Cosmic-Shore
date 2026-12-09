#!/usr/bin/env python3
"""
Author the FRIENDS DRAWER into Menu_Main (rev 3 of the style-B menu, 2026-10-16: "move the friends tab
out of all the tabs like arcade, arena - make it independent, like a popup from the left side we can
open, minimise, maximise whenever we want"), opened by the PRESENCE ORB (rev 6, Docs/MENU_REDESIGN_B.md
section 45.4; the owner chose option A, "Orb", over the bond rail).

    Safe Area/FriendsDrawerHost     after ModalWindows, so it draws over every window; CanvasGroup (the
    |                               freestyle fade list holds it), OfflineUIGate, FriendsDrawer
    '- Drawer                       the gated object: offline it is deactivated, as the panel was
       |- Orb                       92 x 92 in the bottom-left corner, inside the windows' 100 px left
       |                            gutter: the Presence-shader field (glow, the inner ring, the orbit
       |                            with one dot per player online, the bonds), you at the centre, up to
       |                            three party members on the inner ring, "N online" under it
       |                            (KitPresenceOrb); pressing it opens the drawer
       '- Window                    panel that slides in from the left and takes the whole left side
          |                         under the top nav (460 wide; section 68): over a hub
          |                         window it docks and the cards move right (FriendsDrawerDock); over a
          |                         game's configure or Settings it never opens. The lattice is behind it:
          |                         the people glyph and title, and a minimise (slide back) - no maximise
          '- PartyPanel             THE shared party panel (item 3's prefab, instanced - never copied),
                                    drawn as the party molecule since rev 6 (author_menu_arcade.py)

Also: MenuCrystalClickHandler.menuCanvasGroups gains the host's group, so the drawer fades with the
rest of the menu when the player flies.

STANDING DOWN: every document is minted with a deterministic fileID and re-emitted in place; a re-run is
a no-op (--check).

    python3 Tools/Build/author_menu_friends_drawer.py              # write
    python3 Tools/Build/author_menu_friends_drawer.py --check      # fail if the scene drifted
    python3 Tools/Build/author_menu_friends_drawer.py --self-test  # planted defects must all be caught
"""

import argparse
import importlib.util
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HM = _load("author_menu_home")
AR = _load("author_menu_arcade")
LAT = _load("author_ui_lattice")
P, C, A, K, T, H, M = HM.P, HM.C, HM.A, HM.K, HM.T, HM.H, HM.M
N, STRETCH, R, tok = K.Node, K.STRETCH, K.rect, K.tok
TL, TR, ref, mono, label = C.TL, C.TR, C.ref, C.mono, H.label

REPO = K.REPO
SCENE = "Assets/_Scenes/Menu_Main.unity"
S = dict(drawer=C.script("FriendsDrawer"), gate=C.script("OfflineUIGate"), crystal=C.script("MenuCrystalClickHandler"),
         orb=C.script("KitPresenceOrb"), popup=C.script("FriendProfilePopup"), titlecard=C.script("TitleCardView"))
PARTY_GUID = AR.asset_guid("PartyPanel")

# Menu_Main, measured 2026-10-16 (names asserted).
SAFE_AREA_RT = "1034510601983959698"
MODAL_WINDOWS_RT = "6818916199485298600"

# §68 (Shombith, 2026-10-25): the window takes the whole left side, from under the top nav (DOCK_TOP) to the bottom,
# flush with the screen edge, so its height follows the screen; over a hub window it docks and the cards move right
# (FriendsDrawerDock, author_menu_arcade.drawer_dock). Only the width is fixed (no maximise since 2026-10-26).
NORMAL_W = 460
DOCK_TOP, DOCK_BOTTOM = 84, 0
INSET = 0
BTN = 28
MIN_HIT, MIN_PLATE = 48, 36        # the friends drawer minimise: hit area, visible plate

# The presence orb (section 45.4). Its place is author_menu_arcade.ORB_* (the windows' gutter gate reads it too);
# its member seats sit on the shader's inner ring at author_ui_lattice.ORB_MEMBER_ANGLES.
ORB = AR.ORB_SIZE
YOU = 30            # your avatar's ring
MEMBER = 22         # a member's ring
COUNT_H = 24         # the count line is the top menu's size (Button, 18); "99 ONLINE" is ~101 wide: wider than the orb
COUNT_W = 104
MAX_DOTS = 8


def member_pos(i):
    a = math.radians(LAT.ORB_MEMBER_ANGLES[i])
    r = LAT.ORB_MEMBER_RADIUS * ORB / 2
    return round(r * math.cos(a), 2), round(r * math.sin(a), 2)


def ctx_new():
    return P.Ctx("Menu_Main/FriendsDrawer")


class Patch(HM.Patch):
    def __init__(self, text_):
        super().__init__(text_)
        self.ctx = ctx_new()


def seat_nodes(parent, key, size, pos=(0, 0)):
    """An avatar seat: the icon, which KitPresenceOrb / FriendProfilePopup wrap in the round avatar border
    (AvatarRippleBorder, Rev 127 D, section 217) in the pilot's domain colour. The octagon Ring and Gap it used to sit
    in stay as disabled Images, so the scripts' legacy ring fields keep their references."""
    for part, inset, colour in (("Ring", 0, tok("NeutralLightest")), ("Gap", 3, tok("SurfaceVeryDark"))):
        n = parent.child(N(f"{key}/{part}", part, R(pos=pos, size=(size - inset, size - inset))))
        img = K.image(colour, K.kit_sprite("kit_oct_fill"))
        n.add("cr", 222, K.canvas_renderer()).add(
            "img", 114, lambda ctx, go, img=img: img(ctx, go).replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1))
    icon = parent.child(N(f"{key}/Avatar", "Avatar", R(pos=pos, size=(size - 5, size - 5))))
    icon.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 1.0), AR.AVATAR_PLACEHOLDER, preserve=True))


def orb_tint():
    """A flat ColorTint on the orb's field, the same states as the menu's glyph controls (HM.icon_button)."""
    return (A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n")
            .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n", f"    m_NormalColor: {K.col(tok('NeutralLightest'))}\n")
            .replace("    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     f"    m_HighlightedColor: {K.col(tok('TextLight'))}\n")
            .replace("    m_PressedColor: {r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 1}\n",
                     f"    m_PressedColor: {K.col(tok('ControlActive'))}\n")
            .replace("    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     f"    m_SelectedColor: {K.col(tok('TextLight'))}\n"))


def orb_node(parent):
    o = parent.child(N("Drawer/Orb", "PresenceOrb", R((0, 0), None, (AR.ORB_X, AR.ORB_Y), (ORB, ORB), (0, 0))))
    o.add("cg", 225, H.canvas_group(True))
    field = o.child(N("Drawer/Orb/Field", "Field", STRETCH))
    field.add("cr", 222, K.canvas_renderer()).add("img", 114, M.material_image(K.WHITE, M.PRESENCE_MAT, raycast=True))
    for i in range(len(LAT.ORB_MEMBER_ANGLES)):
        m = o.child(N(f"Drawer/Orb/Member{i + 1}", f"Member{i + 1}", R(pos=member_pos(i), size=(MEMBER, MEMBER))))
        m.add("cg", 225, H.canvas_group(False))
        seat_nodes(m, f"Drawer/Orb/Member{i + 1}", MEMBER)
    you = o.child(N("Drawer/Orb/You", "You", R(size=(YOU, YOU))))
    seat_nodes(you, "Drawer/Orb/You", YOU)
    # Left-aligned on the orb's left edge and wider than the orb (the 16 px margin to the wall stays the margin).
    count = o.child(N("Drawer/Orb/Count", "Count", R((0, 0), None, (0, -4), (COUNT_W, COUNT_H), (0, 1))))
    AR.label_e(count, "Friends", "Button", "NeutralLightest", driven=True, align="left")
    o.add("button", 114, lambda ctx, go: mono(go, A.BUTTON,
          orb_tint() + f"  m_TargetGraphic: {ref(ctx.c('Drawer/Orb/Field', 'img'))}\n" + A.calls([])))
    o.add("audio", 114, A.menu_audio(11))
    o.add("orb", 114, lambda ctx, go: mono(go, S["orb"],
          "  party: {fileID: 0}\n"
          f"  orb: {ref(ctx.c('Drawer/Orb/Field', 'img'))}\n  maxDots: {MAX_DOTS}\n"
          f"  centreAvatar: {ref(ctx.c('Drawer/Orb/You/Avatar', 'img'))}\n"
          f"  centreRing: {ref(ctx.c('Drawer/Orb/You/Ring', 'img'))}\n"
          "  members:\n" + "".join(
              f"  - group: {ref(ctx.c(f'Drawer/Orb/Member{i + 1}', 'cg'))}\n"
              f"    avatar: {ref(ctx.c(f'Drawer/Orb/Member{i + 1}/Avatar', 'img'))}\n"
              f"    ring: {ref(ctx.c(f'Drawer/Orb/Member{i + 1}/Ring', 'img'))}\n"
              for i in range(len(LAT.ORB_MEMBER_ANGLES)))
          + f"  countText: {ref(ctx.c('Drawer/Orb/Count', 'kt'))}\n"
          "  onlineTemplate: '{count} online'\n  aloneText: Friends\n"
          f"  theme: {K.ref(11400000, K.THEME, 2)}\n"))
    return o


# The window's blue wash over its black was 0.6 (the pilot record's), then 0.45 (2026-10-31: "decrease the tone of the
# blue a little bit on the bg"), and is gone since Rev 172 A (Docs/MENU_REDESIGN_B.md section 267; Shombith, 2026-12-08:
# "with the blue bg it does not match the theme of other UIs in the game"): the drawer is the Arcade window's own plate,
# SurfaceBlack under the sea lines, with no SurfaceDark wash. The record keeps its 0.6.


def window_node(parent):
    w = parent.child(N("Drawer/Window", "Window", R((0, 0), (0, 1), (-NORMAL_W - 8, (DOCK_BOTTOM - DOCK_TOP) / 2),
                                                    (NORMAL_W, -(DOCK_TOP + DOCK_BOTTOM)), (0, 0.5))))
    w.add("cg", 225, H.canvas_group(False))
    fill = w.child(N("Drawer/Window/Fill", "Fill", STRETCH))
    # Fully opaque, the pilot record's surface (the owner, 2026-10-18: "Make the friends panel bg the same and full
    # opaque"): solid SurfaceBlack with a SurfaceDark wash, so it reads navy, not black. It was glass at 0.9 (2026-10-16 /
    # 10-17). The lattice draws over both.
    fill.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceBlack"), K.kit_sprite("kit_sliver14_fill"), True, raycast=True))
    # Rev 6: the living lattice behind the panel and a Space (people) rim round it. Rev 7: the two-layer window lattice
    # (with its element energy) rather than the faint panel one - the party panel no longer covers it with a slab.
    # Rev 172 A, second pass (Shombith, 2026-12-08, over the first build: "Pretty sure this is the old friend UI"): no sea
    # behind the drawer either - its wash (Sea_Window.mat's WashTop, a navy at 0.75) and wave lines were the blue the
    # board took away. The board draws the drawer flat: the ground, its hairline and the sliver.
    bord = w.child(N("Drawer/Window/Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite("kit_sliver14_line1"), True))
    glyph = w.child(N("Drawer/Window/TitleGlyph", "TitleGlyph", TL(20, 16, 24, 24)))
    # The people glyph, never an element's (Shombith, 2026-10-26: "you used elemental icon for friends you should never
    # do that"): element glyphs mean elements only.
    glyph.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("NeutralLightest"), K.chrome_sprite("chrome_people"), preserve=True))
    label(w.child(N("Drawer/Window/Title", "Title", TL(52, 18, 200, 22))), "Friends", "Label", "NeutralLightest")
    # Minimise (a bar): slides the window back to the handle. No maximise (Shombith, 2026-10-26).
    # The panel starts below the title row; the minimise (drawn after it, so it keeps the clicks) is a 48 hit area round
    # a 36 square plate: too small and plateless before, hard to hit on a phone (2026-11-09).
    w.children.append(K.Instance("Drawer/Window/PartyPanel", "PartyPanel", PARTY_GUID, "PartyPanel",
                                 R((0, 0), (1, 1), (0, -48), (-40, -96)), ()))
    HM.icon_button(w, "Drawer/Window/Minimise", "Minimise", None, TR(8, 6, MIN_HIT, MIN_HIT), plate=MIN_PLATE)
    return w


# Rev 7 (section 47.3): an online pilot's profile card, popped beside the drawer's window level with the avatar the
# pointer rests on (the approved "Friend profile" board).
CARD_W = 400
# Rev 186 Seen (Docs/UI/specs/titles-rev186-seen.md): the pilot's TITLE CARD leads the card when their presence carries
# one (card A on the Depth ground, the title foundation's TitleCardView, at the board's 1 : 1.62); otherwise the avatar
# header stays. Either sits over the same BODY (where they are, the game, the actions), anchored to the card's foot,
# and FriendProfilePopup sets the card's height to header + body at run time.
HEADER_H = 128
TITLE_CARD = (20, 52, 360, 583)                     # TL x, y, w, h: under the close strip
TITLE_H = TITLE_CARD[1] + TITLE_CARD[3] + 12         # 647
BODY_H = 236
CARD_H = HEADER_H + BODY_H
# The card's actions (2026-10-31, Shombith: the card's one button read as garble, and JOIN was missing): JOIN and INVITE on
# one row, REPORT and BLOCK on the row under it, each in its own slot. Report and Block were runtime copies of INVITE, and
# a copy keeps the original's place, so three words drew over each other in one button. Choosing a report reason swaps
# the four for the three reasons in the same slots (FriendProfilePopup.reasonGroups).
# Rev 172 A (section 267): the card leads with the row's verb, full width (PRIMARY), the other choice under it
# (SECONDARY), and REPORT / BLOCK small at the foot. FriendProfilePopup.rowVerbFirst puts Join or Invite in the primary
# slot by the pilot's state; the reasons take the same three places when Report is pressed.
ACT_FULL = CARD_W - 40
PRIMARY = ((20, 98), (ACT_FULL, 44))                 # (anchored position from the card's bottom-left, size)
SECONDARY = ((20, 54), (ACT_FULL, 36))
FOOT_W, FOOT_H = 120, 28
FOOT_REPORT = ((CARD_W - 20 - 2 * FOOT_W - 8, 16), (FOOT_W, FOOT_H))
FOOT_BLOCK = ((CARD_W - 20 - FOOT_W, 16), (FOOT_W, FOOT_H))
FOOT_FULL = ((20, 16), (ACT_FULL, FOOT_H))
# (key, place, variant, caption): the words on REPORT, BLOCK and the reasons are replaced from
# Resources/PlayerReportConfig when the card starts; these captions are what the editor shows before that.
CARD_ACTIONS = (("Join", PRIMARY, "Cta", "JOIN"), ("Invite", SECONDARY, "Default", "INVITE"),
                ("Report", FOOT_REPORT, "Default", "REPORT"), ("Block", FOOT_BLOCK, "Cancel", "BLOCK"),
                ("Reason0", PRIMARY, "Default", "CHEATING"), ("Reason1", SECONDARY, "Default", "OFFENSIVE NAME"),
                ("Reason2", FOOT_FULL, "Default", "TROLLING"))
CARD_AVATAR = 84
PK = "Drawer/Profile/Card"


def chip(parent, key, name, word, x, filled):
    """A FRIEND / ONLINE tag: filled Space with dark text, or a Space outline with Space text."""
    w = K.label_width(word.upper(), "Label") + 20
    n = parent.child(N(key, name, TL(x, 74, w, 24)))
    sprite = K.kit_sprite("kit_sliver10_fill" if filled else "kit_sliver10_line1")
    n.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("NeutralLightest"), sprite, True))
    lab = n.child(N(f"{key}/Label", "Label", STRETCH))
    label(lab, word, "Label", "SurfaceBlack" if filled else "NeutralLightest", align="center")
    return n, x + w + 8


def profile_node(parent):
    pr = parent.child(N("Drawer/Profile", "ProfileCard", STRETCH))
    pr.add("cg", 225, H.canvas_group(False))
    card = pr.child(N(PK, "Card", R((0.5, 0.5), None, (0, 0), (CARD_W, CARD_H), (0, 0.5))))
    fill = card.child(N(f"{PK}/Fill", "Fill", STRETCH))
    fill.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceVeryDark", 0.95), K.kit_sprite("kit_sliver14_fill"), True, raycast=True))
    bord = card.child(N(f"{PK}/Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite("kit_sliver14_line1"), True))
    head = card.child(N(f"{PK}/Header", "Header", R((0, 1), (1, 1), (0, 0), (0, HEADER_H), (0.5, 1))))
    head.add("cg", 225, H.canvas_group(True))
    av = head.child(N(f"{PK}/Avatar", "Avatar", TL(20, 20, CARD_AVATAR + 6, CARD_AVATAR + 6)))
    seat_nodes(av, f"{PK}/Avatar", CARD_AVATAR + 6)
    label(head.child(N(f"{PK}/Name", "Name", TL(128, 28, 220, 36))), "Pilot", "H2", "TextLight")
    _, x = chip(head, f"{PK}/FriendTag", "FriendTag", "Friend", 128, True)
    next(c for c in head.children if c.key == f"{PK}/FriendTag").add("cg", 225, H.canvas_group(False))
    chip(head, f"{PK}/OnlineTag", "OnlineTag", "Online", x, False)
    tx, ty, tw, th = TITLE_CARD
    title = card.child(N(f"{PK}/TitleCard", "TitleCard", TL(tx, ty, tw, th)))
    title.add("view", 114, lambda ctx, go: mono(go, S["titlecard"], "  style: {fileID: 0}\n"))
    HM.icon_button(card, f"{PK}/Close", "Close", "chrome_close", TR(14, 14, BTN, BTN))
    # The body, from the card's foot up: the actions (PRIMARY, SECONDARY, the foot row), the game row, where they are.
    for key, y in (("RuleTop", 226), ("RuleMid", 186)):
        rule = card.child(N(f"{PK}/{key}", key, R((0, 0), (1, 0), (0, y), (-40, 1), (0.5, 0))))
        rule.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceDark")))
    AR.label_e(card.child(N(f"{PK}/StateLabel", "StateLabel", R((0, 0), None, (20, 190), (200, 30), (0, 0)))), "Online",
               "Label", "NeutralLightest", driven=True)
    AR.label_e(card.child(N(f"{PK}/StateValue", "StateValue", R((1, 0), None, (-20, 190), (160, 30), (1, 0)))), "", "Body",
               "TextLight", driven=True, align="right")
    game = card.child(N(f"{PK}/Game", "GameRow", R((0, 0), (1, 0), (0, 146), (0, 36), (0.5, 0))))
    game.add("cg", 225, H.canvas_group(False))
    label(game.child(N(f"{PK}/Game/Key", "Key", TL(20, 4, 120, 28))), "Game", "Label", "NeutralLightest")
    AR.label_e(game.child(N(f"{PK}/Game/Value", "Value", TR(20, 4, 240, 28))), "", "Body", "TextLight",
               driven=True, align="right")
    # JOIN in Time (where you go next), INVITE in Space (people), as the board; the popup swaps JOIN for SPECTATE.
    for key, (pos, size), variant, caption in CARD_ACTIONS:
        slot = card.child(N(f"{PK}/{key}Slot", f"{key}Slot", R((0, 0), None, pos, size, (0, 0))))
        slot.add("cg", 225, H.canvas_group(False))
        slot.children.append(P.kit_button(f"{PK}/{key}", f"{key}Button", variant, caption, STRETCH, opaque=False, small=True))
    pr.add("popup", 114, lambda ctx, go: mono(go, S["popup"],
           f"  group: {ref(ctx.c('Drawer/Profile', 'cg'))}\n  card: {ref(ctx.rt(PK))}\n"
           f"  edge: {ref(ctx.rt('Drawer/Window'))}\n  friendsData: {K.ref(11400000, AR.FRIENDS_DATA, 2)}\n"
           f"  theme: {K.ref(11400000, K.THEME, 2)}\n"
           f"  avatar: {ref(ctx.c(f'{PK}/Avatar/Avatar', 'img'))}\n  ring: {ref(ctx.c(f'{PK}/Avatar/Ring', 'img'))}\n"
           f"  nameText: {ref(ctx.c(f'{PK}/Name', 'tmp'))}\n  friendTag: {ref(ctx.c(f'{PK}/FriendTag', 'cg'))}\n"
           f"  stateLabel: {ref(ctx.c(f'{PK}/StateLabel', 'kt'))}\n  stateValue: {ref(ctx.c(f'{PK}/StateValue', 'kt'))}\n"
           f"  gameRow: {ref(ctx.c(f'{PK}/Game', 'cg'))}\n  gameValue: {ref(ctx.c(f'{PK}/Game/Value', 'kt'))}\n"
           f"  joinButton: {ref(ctx.iref(f'{PK}/Join', 'root#button'))}\n"
           f"  joinLabel: {ref(ctx.iref(f'{PK}/Join', 'Label#kt'))}\n  joinGroup: {ref(ctx.c(f'{PK}/JoinSlot', 'cg'))}\n"
           f"  inviteButton: {ref(ctx.iref(f'{PK}/Invite', 'root#button'))}\n"
           f"  inviteLabel: {ref(ctx.iref(f'{PK}/Invite', 'Label#kt'))}\n  inviteGroup: {ref(ctx.c(f'{PK}/InviteSlot', 'cg'))}\n"
           f"  closeButton: {ref(ctx.c(f'{PK}/Close', 'button'))}\n"
           f"  reportButton: {ref(ctx.iref(f'{PK}/Report', 'root#button'))}\n"
           f"  reportLabel: {ref(ctx.iref(f'{PK}/Report', 'Label#kt'))}\n  reportGroup: {ref(ctx.c(f'{PK}/ReportSlot', 'cg'))}\n"
           f"  blockButton: {ref(ctx.iref(f'{PK}/Block', 'root#button'))}\n"
           f"  blockLabel: {ref(ctx.iref(f'{PK}/Block', 'Label#kt'))}\n  blockGroup: {ref(ctx.c(f'{PK}/BlockSlot', 'cg'))}\n"
           + "  reasonGroups:\n" + "".join(f"  - {ref(ctx.c(f'{PK}/Reason{i}Slot', 'cg'))}\n" for i in range(3))
           + "  onlineWord: Online\n  inLobbyWord: In a lobby\n  inYourPartyWord: In your party\n"
           "  partyFullWord: Party full\n  inMatchWord: In a match\n  countTemplate: '{count} / {max}'\n"
           "  joinWord: Join\n  spectateWord: Spectate\n  inviteWord: Invite\n  invitedWord: Invited\n"
           "  rowVerbFirst: 1\n"
           f"  primaryPosition: {{x: {PRIMARY[0][0]}, y: {PRIMARY[0][1]}}}\n  primarySize: {{x: {PRIMARY[1][0]}, y: {PRIMARY[1][1]}}}\n"
           f"  secondaryPosition: {{x: {SECONDARY[0][0]}, y: {SECONDARY[0][1]}}}\n"
           f"  secondarySize: {{x: {SECONDARY[1][0]}, y: {SECONDARY[1][1]}}}\n"
           "  showDelay: 0.3\n  hideDelay: 0.25\n  gap: 16\n"
           f"  titleCard: {ref(ctx.c(f'{PK}/TitleCard', 'view'))}\n  headerGroup: {ref(ctx.c(f'{PK}/Header', 'cg'))}\n"
           f"  headerHeight: {HEADER_H}\n  titleHeight: {TITLE_H}\n  bodyHeight: {BODY_H}\n"))
    return pr


def host_node():
    host = N("Host", "FriendsDrawerHost", STRETCH)
    host.add("cg", 225, H.canvas_group(True))
    drawer = host.child(N("Drawer", "Drawer", STRETCH))
    orb_node(drawer)
    window_node(drawer)
    profile_node(drawer)
    host.add("gate", 114, lambda ctx, go: mono(go, S["gate"],
             "  style: 0\n"
             f"  onlineOnlyObjects:\n  - {ref(ctx.go('Drawer'))}\n  onlineOnlyControls: []\n  offlineOnlyObjects: []\n"
             "  disabledAlpha: 0.4\n"))
    host.add("drawer", 114, lambda ctx, go: mono(go, S["drawer"],
             f"  handleGroup: {ref(ctx.c('Drawer/Orb', 'cg'))}\n  handleButton: {ref(ctx.c('Drawer/Orb', 'button'))}\n"
             f"  windowGroup: {ref(ctx.c('Drawer/Window', 'cg'))}\n  window: {ref(ctx.rt('Drawer/Window'))}\n"
             f"  minimiseButton: {ref(ctx.c('Drawer/Window/Minimise', 'button'))}\n"
             "  screenSwitcher: {fileID: 0}\n"
             f"  normalWidth: {NORMAL_W}\n  dockTop: {DOCK_TOP}\n  dockBottom: {DOCK_BOTTOM}\n"
             f"  openInset: {INSET}\n  moveSeconds: 0.22\n"))
    return host


def crystal_handler(sc):
    found = [f for f in sc.order if sc.cls[f] == 114 and sc.script(f) == S["crystal"]]
    assert len(found) == 1, "Menu_Main should hold one MenuCrystalClickHandler"
    return found[0]


def subtree_docs(sc, rt):
    """Every document under RectTransform `rt`, itself included: each GameObject with its components, and for a
    prefab instance its PrefabInstance with every stripped stub that belongs to it."""
    out, todo = set(), [rt]
    while todo:
        r = todo.pop()
        if not sc.has(r):
            continue
        doc = sc.docs[r]
        if " stripped\n" in doc.split("\n", 1)[0] + "\n":
            pi = re.search(r"m_PrefabInstance: \{fileID: (-?\d+)\}", doc).group(1)
            out.add(pi)
            out |= {f for f in sc.order if " stripped" in sc.docs[f].split("\n", 1)[0]
                    and f"m_PrefabInstance: {{fileID: {pi}}}" in sc.docs[f]}
            continue
        go = sc.go_of(r)
        out |= {r, go} | set(sc.components(go))
        todo += sc.children(r)
    return out


# Rev 7's hub window nav (author_menu_hub_nav.py) sits right after ModalWindows; the drawer draws over it, so an
# open drawer covers the left edge arrow rather than the arrow cutting through the drawer.
HUB_NAV_RT = str(P.Ctx("Menu_Main/HubWindowNav").rt("Host"))


def drawer_anchor(kids):
    """The Safe Area child the drawer follows: the hub nav when the scene has it, else ModalWindows."""
    return HUB_NAV_RT if HUB_NAV_RT in kids else MODAL_WINDOWS_RT


def transform(text_):
    p = Patch(text_)
    assert p.sc.rect_of(p.sc.go_of(SAFE_AREA_RT)) == SAFE_AREA_RT and p.sc.field(p.sc.go_of(SAFE_AREA_RT), "m_Name") == "Safe Area", "Safe Area moved"
    assert p.sc.field(p.sc.go_of(MODAL_WINDOWS_RT), "m_Name") == "ModalWindows", "ModalWindows moved"
    # The drawer is re-emitted whole: what an earlier version emitted and this one no longer does (rev 3's Handle,
    # retired for the orb) is removed rather than left orphaned under the Drawer.
    host_rt = str(p.ctx.rt("Host"))
    if p.sc.has(host_rt):
        gone = subtree_docs(p.sc, host_rt)
        # A RectTransform an older version parented under the drawer but its parent no longer lists (a retired focus
        # ring under the retired maximise button) is not reached through m_Children: sweep by m_Father as well.
        while True:
            strays = {f for f in p.sc.order if f not in gone and p.sc.cls[f] == 224
                      and (m := re.search(r"m_Father: \{fileID: (-?\d+)\}", p.sc.docs[f])) and m.group(1) in gone}
            if not strays:
                break
            for r in strays:
                gone |= subtree_docs(p.sc, r)
        for fid in gone:
            p.sc.remove(fid)
    host = host_node()
    rt = p.emit(host, SAFE_AREA_RT, MODAL_WINDOWS_RT)
    kids = [k for k in p.kids(SAFE_AREA_RT) if k != rt]
    at = kids.index(drawer_anchor(kids)) + 1
    p.children(SAFE_AREA_RT, kids[:at] + [rt] + kids[at:])
    # Flying fades the menu through MenuCrystalClickHandler.menuCanvasGroups: the drawer joins it.
    ch = crystal_handler(p.sc)
    doc = p.doc(ch)
    m = re.search(r"^  menuCanvasGroups:\n((?:  - .*\n)*)", doc, re.M)
    groups = re.findall(r"\{fileID: (-?\d+)\}", m.group(1)) if m else []
    mine = str(p.ctx.c("Host", "cg"))
    if mine not in groups:
        groups.append(mine)
    p.replace(ch, T.set_block(doc, "menuCanvasGroups", K.refs_list("menuCanvasGroups", groups)))
    return p.sc.text()


def outputs():
    return {SCENE: transform(open(os.path.join(REPO, SCENE), encoding="utf-8").read())}


def validate(files):
    sc = T.Scene(files[SCENE])
    ctx = ctx_new()
    host_rt = str(ctx.rt("Host"))
    kids = re.findall(r"\{fileID: (-?\d+)\}", re.search(r"^  m_Children:\n((?:  - .*\n)*)", sc.docs[SAFE_AREA_RT], re.M).group(1))
    assert host_rt in kids, "the drawer is not under Safe Area"
    assert kids.index(host_rt) == kids.index(drawer_anchor(kids)) + 1, \
        "the drawer must draw right after ModalWindows and the hub nav (over every window)"
    dr = sc.docs[str(ctx.c("Host", "drawer"))]
    for f, want in (("handleButton", ctx.c("Drawer/Orb", "button")), ("window", ctx.rt("Drawer/Window")),
                    ("minimiseButton", ctx.c("Drawer/Window/Minimise", "button")),
                    ("windowGroup", ctx.c("Drawer/Window", "cg")), ("handleGroup", ctx.c("Drawer/Orb", "cg"))):
        assert f"  {f}: {{fileID: {want}}}" in dr, f"FriendsDrawer.{f} is not wired"
    validate_orb(sc, ctx)
    gate = sc.docs[str(ctx.c("Host", "gate"))]
    assert f"  - {{fileID: {ctx.go('Drawer')}}}" in gate, "the drawer is not gated offline (the party panel was)"
    pis = [f for f in sc.order if sc.cls[f] == 1001 and f"guid: {PARTY_GUID}" in sc.docs[f]]
    assert len(pis) == 1, f"Menu_Main must instance the PartyPanel exactly once (the drawer); found {len(pis)}"
    assert f"m_TransformParent: {{fileID: {ctx.rt('Drawer/Window')}}}" in sc.docs[pis[0]], "the PartyPanel is not in the drawer window"
    ch = sc.docs[crystal_handler(sc)]
    assert f"  - {{fileID: {ctx.c('Host', 'cg')}}}" in ch, "the drawer does not fade with the menu in freestyle"
    validate_profile(sc, ctx)
    validate_plate(sc, ctx)
    validate_dock(sc, ctx, files.get("__hub__") or hub_windows())
    for fid in sc.order:
        for m in re.finditer(r"\{fileID: (-?\d+)\}", sc.docs[fid]):
            assert m.group(1) == "0" or sc.has(m.group(1)), f"dangling local fileID {m.group(1)} in {fid}"


HUB_WINDOWS = [f"Assets/_Prefabs/UI Elements/Main Menu Screens/{p}" for p in (
    "Arcade/ArcadeView.prefab", "Arena/ArenaView.prefab", "Mission/MissionView.prefab", "Toybox/ToyboxView.prefab")]
DOCK = C.script("FriendsDrawerDock")


def hub_windows():
    return {p: open(os.path.join(REPO, p), encoding="utf-8").read() for p in HUB_WINDOWS}


def validate_dock(sc, ctx, hub):
    """§68: the window takes the whole left side under the nav (its height follows the screen), and every hub window
    makes room for it (FriendsDrawerDock pushing its Header and Body)."""
    win = sc.docs[str(ctx.rt("Drawer/Window"))]
    for want in ("m_AnchorMin: {x: 0, y: 0}", "m_AnchorMax: {x: 0, y: 1}",
                 f"m_SizeDelta: {K.v2(NORMAL_W, -(DOCK_TOP + DOCK_BOTTOM))}"):
        assert want in win, f"the drawer window does not take the whole left side ({want} missing)"
    dr = sc.docs[str(ctx.c("Host", "drawer"))]
    for f, v in (("normalWidth", NORMAL_W), ("dockTop", DOCK_TOP), ("dockBottom", DOCK_BOTTOM)):
        assert f"  {f}: {v}\n" in dr, f"FriendsDrawer.{f} is not {v}"
    for path, text_ in hub.items():
        dock = re.search(r"^--- !u!114 &-?\d+\nMonoBehaviour:\n((?:(?!--- ).*\n)*?  m_Script: \{fileID: 11500000, guid: %s, type: 3\}\n(?:(?!--- ).*\n)*)" % DOCK, text_, re.M)
        assert dock, f"{path} does not make room for the friends drawer (no FriendsDrawerDock)"
        pushed = re.findall(r"^  - \{fileID: (-?\d+)\}", dock.group(1), re.M)
        names = set()
        for fid in pushed:
            rt = re.search(r"^--- !u!224 &%s\n(?:(?!--- ).*\n)*?  m_GameObject: \{fileID: (-?\d+)\}" % fid, text_, re.M)
            go = rt and re.search(r"^--- !u!1 &%s\n(?:(?!--- ).*\n)*?  m_Name: (\w+)" % rt.group(1), text_, re.M)
            names.add(go.group(1) if go else None)
        # The Voyage window's dock also pushes its VoyagePages (the Mission window's own generator owns that wiring).
        assert names == {"Header", "Body"} or names == {"Header", "Body", "VoyagePages"}, \
            f"{path}: the dock must push the Header and the Body, pushes {names}"


def validate_plate(sc, ctx):
    """Rev 172 A: the drawer's window has no SurfaceDark wash over its black (the blue that did not match)."""
    kids = re.findall(r"\{fileID: (-?\d+)\}", re.search(r"^  m_Children:\n((?:  - .*\n)*)",
                                                         sc.docs[str(ctx.rt("Drawer/Window"))], re.M).group(1))
    assert str(ctx.rt("Drawer/Window/Tint")) not in kids, "the drawer's blue wash (Window/Tint) is back"


def validate_profile(sc, ctx):
    """Rev 7 (section 47.3): the profile card is the drawer's last child (it draws over the window), rests hidden, sits
    beside the window, and every word it shows is an authored field on FriendProfilePopup."""
    kids = re.findall(r"\{fileID: (-?\d+)\}", re.search(r"^  m_Children:\n((?:  - .*\n)*)", sc.docs[str(ctx.rt("Drawer"))], re.M).group(1))
    assert kids[-1] == str(ctx.rt("Drawer/Profile")), "the profile card must be the drawer's last child (over the window)"
    cg = sc.docs[str(ctx.c("Drawer/Profile", "cg"))]
    assert "  m_Alpha: 0\n" in cg and "  m_BlocksRaycasts: 0\n" in cg, "the profile card must rest hidden"
    pop = sc.docs[str(ctx.c("Drawer/Profile", "popup"))]
    assert S["popup"] in pop, "the profile card carries no FriendProfilePopup"
    assert f"  edge: {{fileID: {ctx.rt('Drawer/Window')}}}\n" in pop, "the card does not sit beside the drawer's window"
    assert f"  friendsData: {{fileID: 11400000, guid: {AR.FRIENDS_DATA}, type: 2}}\n" in pop, "the card cannot tell a friend"
    for f in ("group", "card", "avatar", "ring", "nameText", "friendTag", "stateLabel", "stateValue", "gameRow", "gameValue",
              "joinButton", "joinLabel", "joinGroup", "inviteButton", "inviteLabel", "inviteGroup", "closeButton",
              "reportButton", "reportLabel", "reportGroup", "blockButton", "blockLabel", "blockGroup"):
        m = re.search(rf"^  {f}: \{{fileID: (-?\d+)\}}", pop, re.M)
        assert m and m.group(1) != "0", f"FriendProfilePopup.{f} is not wired"
    for f in ("onlineWord", "inLobbyWord", "inYourPartyWord", "partyFullWord", "inMatchWord", "joinWord", "spectateWord",
              "inviteWord", "invitedWord"):
        assert re.search(rf"^  {f}: \S", pop, re.M), f"FriendProfilePopup.{f} is blank (the card would show nothing there)"
    assert "  countTemplate: '{count} / {max}'\n" in pop, "the party size template lost a token"
    reasons = re.findall(r"^  - \{fileID: (-?\d+)\}", pop.split("  reasonGroups:\n")[1], re.M)[:3] if "  reasonGroups:\n" in pop else []
    assert reasons == [str(ctx.c(f"{PK}/Reason{i}Slot", "cg")) for i in range(3)], \
        "the three report reasons are not authored slots (copies of INVITE land on INVITE)"
    # The actions shown together never share a place (2026-10-31: REPORT, BLOCK and INVITE drew as one button).
    def box(key):
        rt = sc.docs[str(ctx.rt(f"{PK}/{key}Slot"))]
        return _vec(rt, "m_AnchoredPosition") + _vec(rt, "m_SizeDelta")
    for together in (("Join", "Invite", "Report", "Block"), ("Reason0", "Reason1", "Reason2")):
        boxes = [box(k) for k in together]
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                (ax, ay, aw, ah), (bx, by, bw, bh) = boxes[i], boxes[j]
                assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, \
                    f"the card's {together[i]} and {together[j]} overlap: they would draw as one button"
    # Rev 172 A: the card leads with the row's verb; the popup's two places are the generator's.
    assert "  rowVerbFirst: 1\n" in pop, "the card does not lead with the row's verb (Rev 172 A)"
    assert f"  primarySize: {{x: {PRIMARY[1][0]}, y: {PRIMARY[1][1]}}}\n" in pop, "the card's primary place is not the generator's"
    # Rev 186 Seen: the title card leads the card, the avatar header is its fallback, and the heights are the generator's.
    for f, key in (("titleCard", (f"{PK}/TitleCard", "view")), ("headerGroup", (f"{PK}/Header", "cg"))):
        assert f"  {f}: {{fileID: {ctx.c(*key)}}}\n" in pop, f"FriendProfilePopup.{f} is not wired"
    assert S["titlecard"] in sc.docs[str(ctx.c(f"{PK}/TitleCard", "view"))], "the title card slot carries no TitleCardView"
    for f, v in (("headerHeight", HEADER_H), ("titleHeight", TITLE_H), ("bodyHeight", BODY_H)):
        assert f"  {f}: {v}\n" in pop, f"FriendProfilePopup.{f} is not the generator's {v}"
    assert TITLE_CARD[1] + TITLE_CARD[3] <= TITLE_H and TITLE_H + BODY_H <= 1080 - DOCK_TOP - 32, \
        "the card with its title card no longer fits under the top nav"
    assert abs(TITLE_CARD[3] / TITLE_CARD[2] - 1.62) < 0.01, "the title card lost the board's 1 : 1.62"
    card = sc.docs[str(ctx.c(f"{PK}/Fill", "img"))]
    assert "  m_RaycastTarget: 1\n" in card, "the card does not take the pointer (it would close as you reach for JOIN)"


def _vec(doc, field):
    m = re.search(rf"^  {field}: \{{x: (-?[\d.e-]+), y: (-?[\d.e-]+)\}}", doc, re.M)
    assert m, f"no {field}"
    return float(m.group(1)), float(m.group(2))


def validate_orb(sc, ctx):
    """Rev 6 (section 45.4): the presence orb is the drawer's handle, sits where the windows' gutter gate expects it,
    draws its field with the presence material, has its member seats on the shader's inner ring at the shader's
    angles, and the window wears the Space rim over the lattice. Rev 3's Handle is gone."""
    names = [sc.field(sc.go_of(r), "m_Name") for r in subtree_rts(sc, str(ctx.rt("Host")))]
    assert "Handle" not in names, "rev 3's Handle is still under the drawer (the orb replaced it)"
    assert "Maximise" not in names, "the friends window has a maximise button again (Shombith, 2026-10-26: remove it)"
    title = sc.docs[str(ctx.c("Drawer/Window/TitleGlyph", "img"))]
    assert f"guid: {K.chrome_sprite('chrome_people')}" in title, "the friends title glyph is not the people glyph"
    for element in ("Charge", "Mass", "Space", "Time"):
        assert f"guid: {H.element_glyph(element)}" not in title, \
            f"the friends title wears the {element} glyph (an element glyph means an element, never people)"
    orb_rt = sc.docs[str(ctx.rt("Drawer/Orb"))]
    assert _vec(orb_rt, "m_AnchoredPosition") == (AR.ORB_X, AR.ORB_Y) and _vec(orb_rt, "m_SizeDelta") == (ORB, ORB), \
        f"the orb moved off author_menu_arcade.ORB_* (the windows' gutter gate measures against those)"
    assert AR.ORB_X + ORB < AR.WINDOW_LEFT, "the orb no longer fits the windows' left gutter"
    field = sc.docs[str(ctx.c("Drawer/Orb/Field", "img"))]
    assert f"m_Material: {{fileID: 2100000, guid: {M.PRESENCE_MAT}, type: 2}}" in field, "the orb's field is not drawn with Presence_Orb.mat"
    assert "  m_RaycastTarget: 1\n" in field, "the orb's field is not its press area"
    orb = sc.docs[str(ctx.c("Drawer/Orb", "orb"))]
    for fld, key in (("orb", ("Drawer/Orb/Field", "img")), ("centreAvatar", ("Drawer/Orb/You/Avatar", "img")),
                     ("centreRing", ("Drawer/Orb/You/Ring", "img")), ("countText", ("Drawer/Orb/Count", "kt"))):
        assert f"  {fld}: {{fileID: {ctx.c(*key)}}}" in orb, f"KitPresenceOrb.{fld} is not wired"
    seats = re.findall(r"^  - group: \{fileID: (-?\d+)\}", orb, re.M)
    assert len(seats) == len(LAT.ORB_MEMBER_ANGLES), f"KitPresenceOrb needs {len(LAT.ORB_MEMBER_ANGLES)} member seats, has {len(seats)}"
    r = LAT.ORB_MEMBER_RADIUS * ORB / 2
    for i, angle in enumerate(LAT.ORB_MEMBER_ANGLES):
        assert seats[i] == str(ctx.c(f"Drawer/Orb/Member{i + 1}", "cg")), f"KitPresenceOrb.members[{i}] is not Member{i + 1}"
        x, y = _vec(sc.docs[str(ctx.rt(f"Drawer/Orb/Member{i + 1}"))], "m_AnchoredPosition")
        want = (r * math.cos(math.radians(angle)), r * math.sin(math.radians(angle)))
        assert math.hypot(x - want[0], y - want[1]) < 0.5, \
            f"Member{i + 1} sits at ({x}, {y}); the shader's bond {i + 1} ends at ({want[0]:.1f}, {want[1]:.1f})"
    assert "  onlineTemplate: '{count} online'\n" in orb, "the orb's count line lost its authored template"
    border = sc.docs[str(ctx.c("Drawer/Window/Border", "img"))]
    assert not any(f"guid: {g}" in border for g in M.RETIRED_RIM_GUIDS), \
        "the drawer window is lit with an element rim again (Docs/UI_COLOR_RULES.md)"
    window = sc.docs[str(ctx.rt("Drawer/Window"))]
    assert f"fileID: {ctx.rt('Drawer/Window/Lattice')}}}" not in window, \
        "the drawer has the sea behind it again (its navy wash and waves are the blue Rev 172 A took away)"


def subtree_rts(sc, rt):
    out, todo = [], [rt]
    while todo:
        r = todo.pop()
        if sc.has(r) and " stripped" not in sc.docs[r].split("\n", 1)[0]:
            out.append(r)
            todo += sc.children(r)
    return out


def self_test(files):
    ctx = ctx_new()

    def expect(label_, mutate):
        bad = dict(files)
        mutate(bad)
        try:
            validate(bad)
        except AssertionError as e:
            print(f"  caught: {label_} ({e})")
            return True
        print(f"  MISSED: {label_}")
        return False
    def in_doc(text_, fid, old, new):
        return T.in_doc(text_, str(fid), old, new)
    member = ctx.rt("Drawer/Orb/Member2")
    x, y = member_pos(1)
    cases = [
        ("the orb unwired as the handle", lambda f: f.__setitem__(SCENE, re.sub(r"(  handleButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[SCENE], count=1))),
        ("a member seat off its bond", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], member, f"m_AnchoredPosition: {K.v2(x, y)}", f"m_AnchoredPosition: {K.v2(x, y + 9)}"))),
        ("the orb grown into the windows", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt("Drawer/Orb"), f"m_SizeDelta: {K.v2(ORB, ORB)}", f"m_SizeDelta: {K.v2(140, 140)}"))),
        ("the orb's field on another material", lambda f: f.__setitem__(SCENE, f[SCENE].replace(M.PRESENCE_MAT, M.SEA_PANEL_MAT, 1))),
        ("the window's element rim back", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.c("Drawer/Window/Border", "img"), "  m_Material: {fileID: 0}\n",
            f"  m_Material: {{fileID: 2100000, guid: {M.rim_material('Space')}, type: 2}}\n"))),
        ("an element glyph on the friends title", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.c("Drawer/Window/TitleGlyph", "img"), K.chrome_sprite("chrome_people"), H.element_glyph("Space")))),
        ("a maximise button back on the friends window", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.go("Drawer/Window/Minimise"), "  m_Name: Minimise\n", "  m_Name: Maximise\n"))),
        ("rev 3's handle left behind", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.go("Drawer/Orb"), "  m_Name: PresenceOrb\n", "  m_Name: Handle\n"))),
        ("the drawer ungated offline", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  onlineOnlyObjects:\n  - {{fileID: {ctx.go('Drawer')}}}\n", "  onlineOnlyObjects: []\n", 1))),
        ("the drawer left out of the freestyle fade", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  - {{fileID: {ctx.c('Host', 'cg')}}}\n", "", 1))),
        ("the profile card under the window", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt("Drawer"), f"  - {{fileID: {ctx.rt('Drawer/Window')}}}\n  - {{fileID: {ctx.rt('Drawer/Profile')}}}\n",
            f"  - {{fileID: {ctx.rt('Drawer/Profile')}}}\n  - {{fileID: {ctx.rt('Drawer/Window')}}}\n"))),
        ("the profile card's JOIN word blanked", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.c("Drawer/Profile", "popup"), "  joinWord: Join\n", "  joinWord: \n"))),
        ("REPORT on INVITE's place again (one unreadable button)", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt(f"{PK}/ReportSlot"), f"m_AnchoredPosition: {K.v2(*FOOT_REPORT[0])}",
            f"m_AnchoredPosition: {K.v2(*SECONDARY[0])}"))),
        ("the blue wash back on the drawer", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt("Drawer/Window"), "  m_Children:\n", f"  m_Children:\n  - {{fileID: {ctx.rt('Drawer/Window/Tint')}}}\n"))),
        ("the sea back behind the drawer", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt("Drawer/Window"), "  m_Children:\n", f"  m_Children:\n  - {{fileID: {ctx.rt('Drawer/Window/Lattice')}}}\n"))),
        ("the card back to its authored Join and Invite places", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.c("Drawer/Profile", "popup"), "  rowVerbFirst: 1\n", "  rowVerbFirst: 0\n"))),
        ("the report reasons back to copies of INVITE", lambda f: f.__setitem__(SCENE, re.sub(
            r"  reasonGroups:\n(  - \{fileID: -?\d+\}\n)+", "  reasonGroups: []\n", f[SCENE], count=1))),
        ("the profile card's friend list unwired", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.c("Drawer/Profile", "popup"), f"guid: {AR.FRIENDS_DATA}", "guid: " + "0" * 32))),
    ]
    hub = hub_windows()
    cases += [
        ("the drawer window back to a fixed height", lambda f: f.__setitem__(SCENE, in_doc(
            f[SCENE], ctx.rt("Drawer/Window"), "m_AnchorMax: {x: 0, y: 1}", "m_AnchorMax: {x: 0, y: 0.5}"))),
        ("the Arena window without its dock", lambda f: f.__setitem__("__hub__", dict(hub, **{
            HUB_WINDOWS[1]: hub[HUB_WINDOWS[1]].replace(DOCK, "6" * 32)}))),
        ("the Arcade dock pushing only the header", lambda f: f.__setitem__("__hub__", dict(hub, **{
            HUB_WINDOWS[0]: re.sub(r"(  pushed:\n  - \{fileID: -?\d+\}\n)  - \{fileID: -?\d+\}\n", r"\1", hub[HUB_WINDOWS[0]], count=1)}))),
    ]
    ok = all(expect(l, m) for l, m in cases)
    print("OK: every negative control fires" if ok else "FAIL: a negative control did not fire")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    files = outputs()
    validate(files)
    print("OK: the friends drawer validates in Menu_Main")
    if args.self_test:
        return 0 if self_test(files) else 1
    stale = [p for p, t in files.items() if open(os.path.join(REPO, p), encoding="utf-8").read() != t]
    if args.check:
        for p in stale:
            print(f"DRIFT: {p}")
        print("OK: no drift" if not stale else f"FAIL: {len(stale)} file(s) drifted")
        return 1 if stale else 0
    for path in stale:
        with open(os.path.join(REPO, path), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(files[path])
        print(f"wrote {path}")
    if not stale:
        print("no files written (already current)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
