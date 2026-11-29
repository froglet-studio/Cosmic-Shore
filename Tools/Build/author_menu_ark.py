#!/usr/bin/env python3
"""
Author ITEM 7 of the style-B menu redesign - the ARK screen's ELEMENTAL CONVERTER overlay - as a prefab,
and mount it in Menu_Main.unity (Docs/MENU_REDESIGN_B.md section 16; the approved Ark / ArkConverting
boards, revision 2, on the "Menu Redesign B" canvas).

    Assets/_Prefabs/UI Elements/Main Menu Screens/Ark/
        ArkView.prefab   the Ark's five tabs (ArkTabsView: CONVERTER, SQUADS, DECOR - Shombith, 2026-10-27; ARTIFACTS -
                         Garrett, 2026-10-27; PILOTS - Garrett, 2026-11-12) and
                         their pages:
                         CONVERTER, the overlay over the pier (Rev 104 B, section 196: no cards): the shade, and the
                         holo dais at the pier's foot - the player's four elemental balances (ConverterBalance, fly-in
                         order) round its arc, each with its beam to the omni wallet at its centre, the line over it,
                         and CONVERT with the sweep under it;
                         SQUADS (ArkSquadsScreen, section 246): the window's ground; the screen is built at runtime
                         (the squads, the active squad's three seats and the pick strip, the Voyage window's kit);
                         PILOTS (ArkPilotsPage, sections 92.1 and 191): the crew PDA on the hangar's workbench (Rev
                         99 C, the nautilus of Rev 109 B): lying down, the last pilot read and PICK UP; picked up, the
                         crew on its glass, one portrait card a pilot, and a pilot's file, whose FULL PROFILE opens
                         their profile page (author_menu_pilot_profile.py);
                         ARTIFACTS (ArkArtifactsPage, Rev 140 A, section 231): the room is the screen - an
                         ArtifactSpot over each artifact on its pedestal and each dark alcove; a pick lights it where
                         it stands, dims the room round it and stands its words beside it on a leader;
                         FEED IT shows its level, crystals and FEED;
                         DECOR: the banner and hull skins, LOCKED (MenuAvailabilityView) - not open yet

    Menu_Main.unity, `ArkScreen/ElementalConverter` (author_elemental_converter.py made it):
        One ArkView instance is mounted under the converter, which fills ArkScreen exactly (ScreenSwitcher
        lays the screen out at the full safe height, under the translucent nav);
        ElementalConverterView's style-B fields are wired into the view, which switches the first cut's
        code-built title and button off. The picture stays built in code, behind the overlay; its arkTabs
        field names the view's ArkTabsView (it hides the picture while another tab is up).

The documents this script owns are re-emitted and validated on every run, --check included.

    python3 Tools/Build/author_menu_ark.py              # write
    python3 Tools/Build/author_menu_ark.py --check      # fail if any output drifted
    python3 Tools/Build/author_menu_ark.py --self-test  # planted defects must all be caught
"""

import argparse
import importlib.util
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("author_menu_profile", os.path.join(HERE, "author_menu_profile.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

C, A, K, T, H, M = P.C, P.A, P.K, P.T, P.H, P.M
REPO = K.REPO
SCENE = P.SCENE
OUT_DIR = "Assets/_Prefabs/UI Elements/Main Menu Screens/Ark"
N, STRETCH, R, tok = K.Node, K.STRETCH, K.rect, K.tok
TL, TR, ref, mono, refs = C.TL, C.TR, C.ref, C.mono, C.refs
text, label, le, canvas_group = H.text, H.label, H.le, H.canvas_group
image_node, art_node = A.image_node, A.art_node

VIEW = "ArkView"
S = dict(view=C.script("ElementalConverterView"), balance=C.script("ConverterBalance"),
         button=K.kit_script("KitButton"), kt=K.kit_script("KitText"), entrance=K.kit_script("KitEntrance"),
         ambient=K.kit_script("KitAmbient"), spark=K.kit_script("KitSpark"), tabs=C.script("ArkTabsView"),
         squads=C.script("ArkSquadsScreen"),
         availability=C.script("MenuAvailabilityView"), text_tab=K.kit_script("KitTextTab"),
         chip=C.script("SquadPickChip"), artifacts=C.script("ArkArtifactsPage"),
         pilots=C.script("ArkPilotsPage"), spot=C.script("ArtifactSpot"),
         glass=C.script("PdaGlassImage"), locked=C.script("ArkLockedRoom"))
C.STUB_KIND.update({"balance": (114, S["balance"]), "entrance": (114, S["entrance"]), "tabs": (114, S["tabs"])})

ORDER = ("Space", "Charge", "Mass", "Time")       # OmniCombineCore.Order: the fly-in order
CRYSTAL = {k: K.meta_guid(f"Assets/_Graphics/Codex/ethirion_{k.lower()}.png") for k in ORDER}
OMNI = K.meta_guid("Assets/_Graphics/Codex/ethirion_omni.png")
# The converter fills its screen exactly. It used to grow 170.4 upward to cancel ArkScreen's authored top inset,
# but ScreenSwitcher.LayoutScreensToViewport lays every screen out at the full safe height at runtime, so the
# grow pushed the title and the recipe panel up under the nav (2026-10-17, the owner: "Ark screen is messed up").
TOP_GROW = 0


def c(node_key, comp):
    return lambda ctx: ctx.c(node_key, comp)


def title_band(root, key="Title", heading="Elemental converter",
               line="Space, Charge, Mass and Time combine into one omni crystal."):
    band = root.child(N(key, "Title", TL(40, 108, 514, 116)))
    band.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise"))
    H.framed(band, key, 14, "SurfaceBlack", "SurfaceVeryDark")
    label(band.child(N(f"{key}/Eyebrow", "Eyebrow", TL(22, 22, 300, 16))), "Ark", "Label", "NeutralLightest")
    label(band.child(N(f"{key}/Heading", "Heading", TL(22, 38, 480, 44))), heading, "H1", "TextLight")
    label(band.child(N(f"{key}/Line", "Line", TL(22, 84, 480, 20))), line, "BodySmall", "NeutralLightest")


# The converter's overlay over Garrett's live combine (Shombith, 2026-11-24: "No no bring back garretts older design where
# the crystals in the 3d view animates"; Docs/MENU_REDESIGN_B.md section 223.2). The picture is the combine itself, so
# nothing is laid on it: one line at the screen's foot holds the player's four balances, CONVERT between them, and the
# omni wallet past a hairline, with the recipe line over it. (Rev 139 C's pad was the pier clip's ring, gone with the
# clip; Rev 104 B's dais before it.)
FOOT_Y, FOOT_H, FOOT_ITEM_W, FOOT_GAP, FOOT_ART = 40, 60, 170, 56, 44
FOOT_OMNI_W, CONVERT_MIN_W = 220, 300
FOOT_LINE_Y, FOOT_LINE_W = FOOT_Y + FOOT_H + 16, 1000
FOOT_W = 4 * FOOT_ITEM_W + CONVERT_MIN_W + 6 * FOOT_GAP + 1 + FOOT_OMNI_W
FOOT_X0 = -FOOT_W // 2
_x = FOOT_X0
FOOT_X = {}
for _i, _n in enumerate(ORDER):
    FOOT_X[_n] = _x
    _x += FOOT_ITEM_W + FOOT_GAP
    if _i == 1:
        FOOT_CONVERT_X = _x
        _x += CONVERT_MIN_W + FOOT_GAP
FOOT_RULE_X = _x
FOOT_OMNI_X = FOOT_RULE_X + 1 + FOOT_GAP
# The foot stays low: the live combine frames itself in the middle of the screen.
FOOT_CEILING = 270


def foot(x, y, w, h, pivot=(0, 0)):
    """A rect anchored at the screen's foot-centre: (x, y) is its pivot, y up from the foot."""
    return R((0.5, 0), None, (x, y), (w, h), pivot)


def foot_item(parent, k, name, x, w, art_guid, art_size):
    item = parent.child(N(k, name, foot(x, FOOT_Y, w, FOOT_H)))
    art_node(item, f"{k}/Art", "Art", TL(0, (FOOT_H - art_size) // 2, art_size, art_size), art_guid, preserve=True)
    label(item.child(N(f"{k}/Count", "Count", TL(art_size + 12, 0, w - art_size - 12, 40))), "0", "Data", "TextLight")
    label(item.child(N(f"{k}/Name", "Name", TL(art_size + 12, 42, w - art_size - 12, 18))), name, "Label",
          "NeutralLightest")
    return item


def converter_overlay(root):
    f = root.child(N("Foot", "Foot", R((0, 0), (1, 1), (0, 0), (0, 0))))
    f.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise"))
    label(f.child(N("Foot/Line", "Line", foot(0, FOOT_LINE_Y, FOOT_LINE_W, 20, (0.5, 0)))),
          "One of each makes one omni crystal", "Label", "NeutralLightest", align="center")
    for name in ORDER:
        k = f"Foot/{name}"
        foot_item(f, k, name, FOOT_X[name], FOOT_ITEM_W, CRYSTAL[name], FOOT_ART)
        f.children[-1].add("balance", 114, lambda ctx, go, k=k: mono(go, S["balance"],
                           f"  art: {ref(ctx.c(f'{k}/Art', 'img'))}\n  countText: {ref(ctx.c(f'{k}/Count', 'kt'))}\n"
                           f"  nameText: {ref(ctx.c(f'{k}/Name', 'kt'))}\n  beam: {{fileID: 0}}\n"))
    image_node(f, "Foot/Rule", "Rule", foot(FOOT_RULE_X, FOOT_Y + 2, 1, FOOT_H - 4), "NeutralLightest", alpha=0.45)
    om = foot_item(f, "Foot/Omni", "Omni", FOOT_OMNI_X, FOOT_OMNI_W, OMNI, 48)
    om.add("pop", 114, M.entrance("Pop", play_on_enable=False, duration=M.CEREMONY))

    w, h = K.button_size("CONVERT")
    w = max(w, CONVERT_MIN_W)
    holder = root.child(N("Convert", "Convert", foot(FOOT_CONVERT_X, FOOT_Y + (FOOT_H - h) // 2, w, h)))
    holder.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=1))
    holder.children.append(P.Inst("ConvertButton", "KitButton", "ConvertButton", STRETCH,
                                  K.button_mods("KitButton", "Purchase", True, "CONVERT"),
                                  added=[("mask", 114, A.rect_mask())], added_nodes=[C.sweep_node()]))


# --------------------------------------------------------------------------------------------
# The Ark's tabs (Shombith, 2026-10-27: "add two more tabs along with the converter. 1. Squads ... 2. Decor - lock it")
# --------------------------------------------------------------------------------------------

# ARTIFACTS (Garrett, 2026-10-27, Docs/Pilots/ARTIFACTS.md §4 and §8.3: "the Ark screen gets an artifact panel beside the
# Converter"): spend elemental crystals on an artifact's four tracks.
# PILOTS (Garrett, 2026-11-12: "use the full size art for each pilot's profile page in the ark"; section 92.1): the crew,
# each pilot a door to their profile page. Between Squads and Artifacts, the order of a squad mate's cards.
TABS = ("Converter", "Squads", "Pilots", "Artifacts", "Decor")
# No tab refuses its press any more: ARTIFACTS and DECOR open on their room, veiled, with one line and nothing to press
# (Shombith, 2026-11-29, Round 2: "Artifacts and decors are cool"; section 247). A tab here would refuse again
# (MenuAvailability.Locked: the sting and "Not open yet.").
LOCKED_TABS = set()
# The locked rooms: tab -> (ArkRoom value, the one line). Taking a tab out gives it its page back (ARTIFACTS: Rev 140 A).
LOCKED_ROOMS = {"Artifacts": (3, "The vault opens later"), "Decor": (5, "The window room opens later")}
LOCKED_ROOM_VEIL = 0.45   # the room behind a locked tab, dimmed (under VEIL_ALPHA: the room still reads)
TAB_Y, TAB_H = 108, 52
VESSEL_LIST = K.meta_guid("Assets/_SO_Assets/Classes/SO_Classlist_Classes.asset")   # the Hangar's roster
PILOT_CATALOG = K.meta_guid("Assets/Resources/Pilots/PilotArtifactCatalog.asset")
SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .,()!?/-]*[A-Za-z0-9.!?)]$|^[A-Za-z0-9]$")


def ystr(v):
    """A YAML scalar as Unity writes one: bare when nothing in it needs quoting, else single-quoted."""
    if v == "":
        return ""
    return v if SAFE.match(v) else "'" + v.replace("'", "''") + "'"


def yfield(name, v):
    return f"  {name}: {ystr(v)}\n"


def ylist(name, values):
    return f"  {name}:\n" + "".join(f"  - {ystr(v)}\n" for v in values)


def page_node(root, key, shown):
    pg = root.child(N(key, key, STRETCH))
    pg.add("cg", 225, canvas_group(shown))
    return pg


# The window backdrop every style-B window draws (author_menu_arcade.WINDOW_BACKDROP_ALPHA; the Codex and the Hangar
# build the same pair): a near-opaque veil under the top bar, and the sea lines over it.
WINDOW_BACKDROP_ALPHA = 0.95
TOP_BAR = 84


def page_backdrop(page, key):
    """The veil and the sea behind a page that has no 3D picture of its own (Shombith 2026-10-27, of the Squads tab
    showing the game world straight through: "Ark no sea line"). First under the page, so its content draws over it;
    the page's CanvasGroup hides it with the page. Only DECOR draws it now: the converter, SQUADS and ARTIFACTS each
    show their room of the Ark behind them (ElementalConverterView's picture), and a veil there hid it (Shombith,
    2026-11-12: "why are the old UI images on top of our newly created Ark")."""
    under_bar = R((0, 0), (1, 1), (0, -TOP_BAR / 2), (0, -TOP_BAR))
    veil = page.child(N(f"{key}/Backdrop", "Backdrop", under_bar))
    veil.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceBlack", WINDOW_BACKDROP_ALPHA), raycast=True)) \
        .add("th", 114, H.themed("SurfaceBlack", WINDOW_BACKDROP_ALPHA))
    page.children.append(M.window_sea_node(f"{key}/Sea", "Sea", under_bar))


EDGE = 40   # the boards' margin, left and right
# The tabs with no room behind them: the veil and the sea lines (validate_tabs holds both ways). None since the room
# stills (section 247): SQUADS stands on the hangar still, DECOR on its window room, PILOTS on the bench (Rev 99 C).
VEILED = set()
# The boards' glass (R67Ark / R86ArtifactsAB `.glass`: rgba(0,4,31,.62), SurfaceVeryDark at 62 %): the room reads through.
GLASS_ALPHA = 0.62
BUTTON_GLASS_ALPHA = 0.55   # the boards' `.def` button: rgba(0,4,31,.55)
SHADE_TOP, SHADE_TOP_ALPHA = 238, 0.72         # the boards' gradient over the room: SurfaceBlack .72 at the top to 0 at 22 %,
SHADE_FOOT, SHADE_FOOT_ALPHA = 324, 0.7        # and 0 at 70 % to .7 at the foot, so the words up there and down here read


def glass(node, sliver=10, alpha=GLASS_ALPHA):
    """The board's glass under `node`'s own drawing: SurfaceVeryDark at `alpha`, first child, so a kit row's or a
    button's own fill (the theme's 12 % tint) and border draw over it."""
    g = N(f"{node.key}/Glass", "Glass", STRETCH)
    g.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark", alpha), K.kit_sprite(f"kit_sliver{sliver}_fill"), True)) \
        .add("th", 114, H.themed("SurfaceVeryDark", alpha))
    node.children.insert(0, g)
    return node


def glass_panel(parent, key, name, r):
    """A glass panel (the boards' `.glass sl`): the 14 slivered fill at GLASS_ALPHA and its hairline."""
    pn = parent.child(N(key, name, r))
    H.framed(pn, f"{key}/Frame", 14, "SurfaceVeryDark", "SurfaceDark", fill_alpha=GLASS_ALPHA)
    return pn


def page_ground(page, key, veiled):
    """What a page stands on: the veil and the sea (a tab in `veiled`, no room behind it), or the shade over its room."""
    (page_backdrop if key in veiled else page_shade)(page, key)


def page_shade(page, key):
    """The boards' shade over the room (no veil: the middle stays clear): darker at the top and the foot only."""
    top = image_node(page, f"{key}/ShadeTop", "ShadeTop", R((0, 1), (1, 1), (0, 0), (0, SHADE_TOP), (0.5, 1)),
                     "SurfaceBlack", K.kit_sprite("kit_fade_v"), alpha=SHADE_TOP_ALPHA)
    top.rot = 180                               # kit_fade_v is clear at its top: turned, it is dark at the screen's top
    image_node(page, f"{key}/ShadeFoot", "ShadeFoot", R((0, 0), (1, 0), (0, 0), (0, SHADE_FOOT), (0.5, 0)),
               "SurfaceBlack", K.kit_sprite("kit_fade_v"), alpha=SHADE_FOOT_ALPHA)


def stretch_x(left, right, top, h):
    """A rect stretched across its parent between `left` and `right`, `top` down from the top, `h` tall."""
    return R((0, 1), (1, 1), ((left - right) / 2, -top), (-(left + right), h), (0.5, 1))


def tab_row(root):
    w = sum(K.label_width(t.upper(), H.TAB_ROLE) + H.TAB_PAD for t in TABS) + H.TAB_GAP * (len(TABS) - 1)
    row = root.child(N("Tabs", "Tabs", R((0.5, 1), None, (0, -TAB_Y), (w, TAB_H), (0.5, 1))))
    row.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), H.TAB_GAP, 4, (0, 0), (0, 0)))
    for t in TABS:
        tab = H.text_tab(row, f"Tabs/{t}", t, t.upper(), H.TAB_ROLE, K.label_width(t.upper(), H.TAB_ROLE) + H.TAB_PAD, TAB_H)
        if t in LOCKED_TABS:
            tab.add("gate", 114, lambda ctx, go, k=f"Tabs/{t}": K.mono(go, S["availability"],
                    "  availability: 1\n  lockedOverlay: {fileID: 0}\n  unavailableOverlay: {fileID: 0}\n"
                    f"  label: {ref(ctx.c(f'{k}/Label', 'tmp'))}\n"
                    "  unavailableLabelColor: {r: 1, g: 1, b: 1, a: 0.4}\n  dimOwnGraphics: 1\n"
                    "  dimTint: {r: 1, g: 1, b: 1, a: 0.35}\n  lockedMessage: Not open yet.\n"))
    # Right of the row the Ark's three tabs never reach the title band (TL 40..554) or the recipe panel (TR 40, 438 wide).
    assert w <= 1920 - 2 * 554, f"the Ark's tab row runs into the title band ({w})"


def off(body):
    """A component body authored disabled (its owner switches it on)."""
    return lambda ctx, go: body(ctx, go).replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1)


def small_button(parent, key, name, caption, r, variant="Default"):
    b = H.text_button(parent, key, name, caption, r, None, None, None, None, variant=variant)
    # A transparent button is only the theme's 12 % tint: over the room it takes the boards' `.def` glass under it.
    return glass(b, alpha=BUTTON_GLASS_ALPHA) if variant in ("Default", "Cancel") else b


def pick_chip(parent, key, name, r, h, caption="", picture=None, picture_rect=None, line_rect=None, label_rect=None,
              label_role="ButtonSmall", align="center", line_align="left"):
    """One SquadPickChip: a kit_row button, its word, an optional picture and second line, and the picked mark."""
    chip = glass(H.kit_row(parent, key, name, r, h, content_keys=((f"{key}/Label", "tmp"),)))
    chip.add("cg", 225, canvas_group(True))
    chip.child(N(f"{key}/Picked", "Picked", R((0, 0), (1, 1), (0, 0), (2, 2)))).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, off(K.image(tok("Selection"), K.kit_sprite("kit_sliver10_line2"), True)))
    if picture_rect is not None:
        pic = chip.child(N(f"{key}/Picture", "Picture", picture_rect))
        pic.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, picture, preserve=True))
    label(chip.child(N(f"{key}/Label", "Label", label_rect or STRETCH)), caption, label_role, "TextLight", align=align)
    if line_rect is not None:
        H.ellipsize(label(chip.child(N(f"{key}/Line", "Line", line_rect)), "", "Label", "NeutralLightest",
                          align=line_align))

    def body(ctx, go):
        pic = ref(ctx.c(f"{key}/Picture", "img")) if picture_rect is not None else "{fileID: 0}"
        line = ref(ctx.c(f"{key}/Line", "tmp")) if line_rect is not None else "{fileID: 0}"
        return mono(go, S["chip"], f"  button: {ref(ctx.c(key, 'button'))}\n  group: {ref(ctx.c(key, 'cg'))}\n"
                    f"  label: {ref(ctx.c(f'{key}/Label', 'tmp'))}\n  line: {line}\n  image: {pic}\n"
                    f"  selectedMark: {ref(ctx.c(f'{key}/Picked', 'img'))}\n")
    chip.add("chip", 114, body)
    return chip


def refs_of(ctx, keys, comp):
    return "".join(f"  - {ref(ctx.c(k, comp))}\n" for k in keys)


# SQUADS, the quick Ark rework (Shombith, 2026-11-29: "scrap the converter, squads and artifact screen ... the voyages
# need the ark and the squad quick"; Docs/MENU_REDESIGN_B.md section 246): no clip and no prefab layout. The page is the
# window's ground and ArkSquadsScreen builds its screen at runtime over it with the Voyage window's kit (VoyageKit) and its
# seat rules (VoyageSeats). Since Round 2 (section 247) it stands on the hangar still in three levels: the squads, one
# squad's domain and seats on the three pads, one seat's picker. It writes the squads the Voyages tab sails (SquadBook).
SQUADS_SCREEN_WORDS = (
    yfield("titleWord", "Squads") + yfield("levelLine", "Level {level} of {levels}")
    + yfield("pickLevelLine", "Level {level} of {levels} / {squad}") + yfield("backToSquadsWord", "< Squads")
    + yfield("backToSeatsWord", "< Seats") + yfield("newSquadWord", "+ New squad") + yfield("removeWord", "Remove squad")
    + yfield("removeConfirmWord", "Press again to remove") + yfield("sailsWord", "Sails next")
    + yfield("jadeWord", "Jade") + yfield("rubyWord", "Ruby") + yfield("goldWord", "Gold")
    + yfield("artifactLockedWord", "Artifact (locked)")
    + yfield("elementNote", "The element picks the seat's AI: one per vessel per element.")
    + yfield("emptyLine", "No squad yet. Make one, and the Voyages tab sails it.")
    + yfield("fullLine", "You have 4 squads. Remove one first.") + yfield("readOnlyLine", "Only {owner} changes this seat.")
    + yfield("domainReadOnlyLine", "Only {owner} changes this squad's domain.")
    + yfield("youName", "You") + yfield("newSquadName", "Squad {n}"))


def squads_page(root, veiled=VEILED):
    page = page_node(root, "Squads", False)
    page_ground(page, "Squads", veiled)

    def body(ctx, go):
        return mono(go, S["squads"],
                    f"  vessels: {K.ref(11400000, VESSEL_LIST, 2)}\n"
                    f"  font: {ref(ctx.c('Tabs/Squads/Label', 'tmp'))}\n"
                    "  publishDelaySeconds: 2\n  confirmSeconds: 3\n" + SQUADS_SCREEN_WORDS)
    page.add("logic", 114, body)
    return page


# The PILOTS tab, built from Rev 99 C (Shombith picked it 2026-11-13; section 191): the crew PDA lying on the hangar's
# workbench (the backdrop, ArkRoom.Bench). Lying down, its glass shows the last pilot read (PdaGlassImage over the
# render's own glass corners) and PICK UP stands beside it; picked up, the backdrop holds the PDA square to the view and
# a page of the crew or a pilot's file is laid on its glass. The crew is every painted pilot for now (fifty, callsigns
# shared, Garrett 2026-11-16) and later grows one pilot at a time, so the glass shows PILOT_CELLS at a time and steps
# through the pages with < and > on its foot row. The corners are the renders' (Docs/MenuRedesignB/rounds/r99_ark_pilots_render.py, pda_c
# and pda_c PDA_HELD=1), measured at 2400 x 1350 and written here at the backdrop's 1920 x 1080.
CALLSIGNS = len(re.findall(r"^\s+\w+ = [1-9]\d*,", open(os.path.join(
    REPO, "Assets/_Scripts/Data/Enums/PilotVision.cs"), encoding="utf-8").read(), re.M))
# TL TR BR BL of the display lying on the bench: the nautilus's standing sheet of light (Rev 109 B, picked 2026-11-13)
PDA_REST_CORNERS = ((709.5, 682.9), (1186.6, 671.2), (1139.9, 870.4), (743.6, 885.2))
PDA_GLASS_ASPECT = 0.325 / 0.236                     # the display's own width over height (r109_ark_pda_render.py SW / SD)
GLASS_X, GLASS_Y, GLASS_W, GLASS_H = 403, 194, 1114, 809   # held up: the glass, square to the view
LAST_X, LAST_Y, LAST_W, LAST_H = 1280, 812, 440, 176       # lying down: the last pilot read and PICK UP, right of the PDA
SCREEN_PAD, SCREEN_HEAD = 28, 52                    # the glass's margin and its header strip
SCREEN_GROUND_ALPHA = 0.9                           # the lit screen's ground over the render's pale glass
# The ground is near-black, not the theme's navy (Shombith, 2026-11-13: "I don't like the blue background, it looks so
# dull"): the crew's paintings carry the colour, as the pilot scenes inside the Ark do.
SCREEN_GROUND = "SurfaceBlack"
PILOT_CELLS = 18                                    # one page of the crew: six across, three down
PILOT_COLS, PILOT_W, PILOT_H, PILOT_GAP = 6, 164, 212, 14
PILOT_X = (GLASS_W - (PILOT_COLS * PILOT_W + (PILOT_COLS - 1) * PILOT_GAP)) // 2
PILOT_Y = SCREEN_HEAD + 20                          # the grid's top left on the glass
# A crew cell is a portrait card: the close-up fills it (square, cut to the card's width), a fade darkens its foot, and
# the words stand on the fade, left-aligned: the callsign large, the name, and what the callsign sees.
PILOT_FACE, PILOT_FACE_Y, PILOT_PAD = PILOT_H, 0, 10    # the close-up's side and top, and the words' inset
PILOT_FADE_Y = 56                                   # where the foot's fade starts
PILOT_LINE_Y, PILOT_LINE_H, PILOT_LINE_ROLE = 106, 28, "H3"     # the callsign
PILOT_NAME_Y, PILOT_NAME_H = 134, 20                # the name under it
# Under the name, the pilot's ability: what their sight shows, in two lines at most (Shombith, 2026-11-13).
PILOT_SIGHT_Y, PILOT_SIGHT_LINES, PILOT_SIGHT_ROLE = 158, 2, "BodySmall"
PILOT_SIGHT_H = PILOT_SIGHT_LINES * 20
PILOT_NAME_ROLE = "BodySmall"
FOOT_Y, FOOT_H = GLASS_H - 20 - 44, 44              # the glass's foot row: LAY DOWN, or CREW / PREV / NEXT / FULL PROFILE
# The name must hold the widest name PilotGenerator's tables compose (measured 2026-11-12 over its given and family names,
# in the UI font): on the PDA's glass at the kit's shrink-to-fit floor (KitText shrinks a label to 60 % before it clips).
PILOT_NAME_PAD, WIDEST_NAME = PILOT_PAD, "Darthawen Lanternweaver"
FILE_FACE = 320                                     # the file's close-up
FILE_COL_X = SCREEN_PAD + FILE_FACE + SCREEN_PAD    # the file's words column
FILE_COL_W = GLASS_W - FILE_COL_X - SCREEN_PAD
SCENE_CATALOG = K.meta_guid("Assets/_SO_Assets/Pilots/PilotSceneCatalog.asset")     # author_pilot_scene_assets.py
PILOT_LINES = (("nameTemplate", "{name}"), ("lineTemplate", "{callsign}"), ("sightTemplate", "Sees {brief}"),
               ("countTemplate", "Pilots: {count}"), ("pageTemplate", "{page} / {pages}"),
               ("lastCallsignTemplate", "{callsign}"), ("lastNameTemplate", "{name}"),
               ("fileKickerTemplate", "{callsign}"), ("fileNameTemplate", "{name}"), ("fileSpeciesTemplate", "{species}"),
               ("fileFactionTemplate", "{faction} - {homeworld}"), ("fileSightCaptionTemplate", "Sight"),
               ("fileSightTemplate", "{sight}"), ("fileStoryCaptionTemplate", "Story"),
               ("fileStoryTemplate", "{backstory}"), ("fileCountTemplate", "{index} / {count}"))
FILE_TEMPLATES = [f for f, _ in PILOT_LINES if f.startswith(("last", "file"))]


def pilot_tokens():
    """The tokens ArkPilotsPage fills in each of its lines, read from its own code, so the lists cannot drift from the
    page: a cell's two lines take the pilot's facts (its TemplateText.Fill call), the count takes {count} alone, and the
    file's and the last read's lines take every token of its FileTokens."""
    source = open(os.path.join(REPO, "Assets/_Scripts/UI/Elements/Ark/ArkPilotsPage.cs"), encoding="utf-8").read()
    cell = re.search(r"TemplateText\.Fill\(template,(.*?)\);", source, re.S)
    count = re.search(r"TemplateText\.Fill\(countTemplate,(.*?)\);", source, re.S)
    page = re.search(r"TemplateText\.Fill\(pageTemplate,(.*?)\);", source, re.S)
    filed = re.search(r"FileTokens\s*=\s*\{(.*?)\};", source, re.S)
    assert cell and count and page and filed, \
        "ArkPilotsPage.cs no longer fills its lines where author_menu_ark.py reads them"
    cell, count, page, filed = (tuple(re.findall(r'"(\w+)"', m.group(1))) for m in (cell, count, page, filed))
    assert cell and count and page and filed, "ArkPilotsPage's filled tokens read as empty"
    return dict({"nameTemplate": cell, "lineTemplate": cell, "sightTemplate": cell, "countTemplate": count,
                 "pageTemplate": page}, **{f: filed for f in FILE_TEMPLATES})


PILOT_TOKENS = pilot_tokens()
PILOT_WORDS = "".join(yfield(field, words) for field, words in PILOT_LINES)


def callsign_briefs():
    """Every callsign's brief, as CallsignSet.asset holds it (author_callsign_assets.py writes it)."""
    path = os.path.join(REPO, "Assets/Resources/Pilots/CallsignSet.asset")
    found = [v.strip().strip("'").replace("''", "'") for v in
             re.findall(r"^    brief: (.*)$", open(path, encoding="utf-8").read(), re.M)]
    assert len(found) == CALLSIGNS and all(found), "CallsignSet.asset does not hold a brief for every callsign"
    return found


def callsign_words():
    """Every callsign's word, as CallsignSet.asset holds it."""
    path = os.path.join(REPO, "Assets/Resources/Pilots/CallsignSet.asset")
    found = [v.strip().strip("'") for v in re.findall(r"^    word: (.*)$", open(path, encoding="utf-8").read(), re.M)]
    assert len(found) == CALLSIGNS and all(found), "CallsignSet.asset does not hold a word for every callsign"
    return found


def pilot_card(parent, i):
    """Crew cell `i` (a SquadPickChip): the callsign's close-up filling the card, cut by a mask to its width, a fade up
    from its foot, the callsign large, the name, the sight, and the picked mark over all of it."""
    key = f"Pilots/Cell{i}"
    x, y = pilot_cell_rect(i)
    chip = glass(H.kit_row(parent, key, f"Cell{i}", TL(x, y, PILOT_W, PILOT_H), PILOT_H,
                           content_keys=((f"{key}/Label", "tmp"),)), alpha=1.0)
    chip.add("cg", 225, canvas_group(True))
    clip = chip.child(N(f"{key}/Clip", "Clip", STRETCH))
    clip.add("cr", 222, K.canvas_renderer()).add("rmask", 114, A.rect_mask())
    clip.child(N(f"{key}/Picture", "Picture", TL((PILOT_W - PILOT_FACE) // 2, PILOT_FACE_Y, PILOT_FACE, PILOT_FACE))) \
        .add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, None, preserve=True))
    image_node(clip, f"{key}/Fade", "Fade", TL(0, PILOT_FADE_Y, PILOT_W, PILOT_H - PILOT_FADE_Y), "SurfaceBlack",
               K.kit_sprite("kit_fade_v"))
    words_w = PILOT_W - 2 * PILOT_PAD
    H.ellipsize(label(chip.child(N(f"{key}/Line", "Line", TL(PILOT_PAD, PILOT_LINE_Y, words_w, PILOT_LINE_H))), "",
                      PILOT_LINE_ROLE, "TextLight"))
    label(chip.child(N(f"{key}/Label", "Label", TL(PILOT_NAME_PAD, PILOT_NAME_Y, PILOT_W - 2 * PILOT_NAME_PAD,
                                                   PILOT_NAME_H))), "", PILOT_NAME_ROLE, "TextLight")
    label(chip.child(N(f"{key}/Sight", "Sight", TL(PILOT_PAD, PILOT_SIGHT_Y, words_w, PILOT_SIGHT_H))),
          "", PILOT_SIGHT_ROLE, "TextLight", valign="top", wrap=True)
    chip.child(N(f"{key}/Picked", "Picked", R((0, 0), (1, 1), (0, 0), (2, 2)))).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, off(K.image(tok("Selection"), K.kit_sprite("kit_sliver10_line2"), True)))

    def body(ctx, go):
        return mono(go, S["chip"], f"  button: {ref(ctx.c(key, 'button'))}\n  group: {ref(ctx.c(key, 'cg'))}\n"
                    f"  label: {ref(ctx.c(f'{key}/Label', 'tmp'))}\n  line: {ref(ctx.c(f'{key}/Line', 'tmp'))}\n"
                    f"  image: {ref(ctx.c(f'{key}/Picture', 'img'))}\n"
                    f"  selectedMark: {ref(ctx.c(f'{key}/Picked', 'img'))}\n")
    chip.add("chip", 114, body)
    return chip


def pilot_cell_rect(i):
    """Cell `i` of the crew, left to right then down: (x, y) of its top left on the PDA's glass."""
    return (PILOT_X + (i % PILOT_COLS) * (PILOT_W + PILOT_GAP), PILOT_Y + (i // PILOT_COLS) * (PILOT_H + PILOT_GAP))


def frac(x, y):
    """A point of the 1920 x 1080 backdrop as a fraction of the page, from its bottom left (an anchor)."""
    return (round(x / 1920, 5), round(1 - y / 1080, 5))


def glass_image(parent, key, name):
    """The PDA's glass lying on the bench (PdaGlassImage): the last pilot's close-up drawn through the render's corners."""
    n = parent.child(N(key, name, STRETCH))
    corners = "".join(f"  - {{x: {round(x / 1920, 5)}, y: {round(y / 1080, 5)}}}\n" for x, y in PDA_REST_CORNERS)
    n.add("cr", 222, K.canvas_renderer()).add("glass", 114, lambda ctx, go: mono(
        go, S["glass"],
        "  m_Material: {fileID: 0}\n  m_Color: {r: 1, g: 1, b: 1, a: 1}\n  m_RaycastTarget: 0\n"
        "  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}\n  m_Maskable: 1\n"
        "  m_OnCullStateChanged:\n    m_PersistentCalls:\n      m_Calls: []\n"
        "  sprite: {fileID: 0}\n  corners:\n" + corners
        + f"  glassAspect: {round(PDA_GLASS_ASPECT, 4)}\n  cutFromTop: 0.3\n  grid: 8\n"))
    return n


def pilots_rest(page):
    """Lying down: the PDA's glass shows the last pilot read; their callsign and name and PICK UP stand right of it."""
    rest = page.child(N("Pilots/Rest", "Rest", STRETCH))
    rest.add("cg", 225, canvas_group(True))
    glass_image(rest, "Pilots/Rest/Glass", "Glass")
    pn = glass_panel(rest, "Pilots/Rest/Last", "Last", TL(LAST_X, LAST_Y, LAST_W, LAST_H))
    C.section_label(pn, "Pilots/Rest/Last/Kicker", "Kicker", "Last read", TL(22, 18, LAST_W - 44, 16))
    H.ellipsize(label(pn.child(N("Pilots/Rest/Last/Callsign", "Callsign", TL(22, 38, LAST_W - 44, 38))), "", "H2",
                      "TextLight"))
    H.ellipsize(label(pn.child(N("Pilots/Rest/Last/Name", "Name", TL(22, 78, LAST_W - 44, 24))), "", "Body",
                      "NeutralLightest"))
    small_button(pn, "Pilots/Rest/Last/PickUp", "PickUp", "Pick up", TL(22, 114, 200, 44), "Cta")


def pilots_crew(screen):
    """Picked up, the crew on the glass: one portrait card a pilot (pilot_card), the empty words, and LAY DOWN."""
    crew = screen.child(N("Pilots/Held/Screen/Crew", "Crew", STRETCH))
    crew.add("cg", 225, canvas_group(True))
    e = crew.child(N("Pilots/Empty", "Empty", TL(0, 250, GLASS_W, 200)))
    e.add("cg", 225, canvas_group(False))
    label(e.child(N("Pilots/Empty/Heading", "Heading", stretch_x(0, 0, 40, 40))), "No pilots yet", "H2", "TextLight",
          align="center")
    label(e.child(N("Pilots/Empty/Line", "Line", stretch_x(200, 200, 90, 60))),
          "Your crew appears here once your account has loaded.", "Body", "NeutralLightest", align="center", wrap=True)
    for i in range(PILOT_CELLS):
        pilot_card(crew, i)
    label(crew.child(N("Pilots/Held/Screen/Crew/Hint", "Hint", TL(SCREEN_PAD, FOOT_Y + 13, 360, 18))),
          "Tap a pilot to read their file.", "BodySmall", "NeutralLightest")
    # The crew's pages, centred on the foot row (shown only while the crew fills more than one page).
    mid = GLASS_W // 2
    small_button(crew, "Pilots/Held/Screen/Crew/PagePrevious", "PagePrevious", "<",
                 TL(mid - 60 - 8 - FOOT_H, FOOT_Y, FOOT_H, FOOT_H))
    label(crew.child(N("Pilots/Held/Screen/Crew/Page", "Page", TL(mid - 60, FOOT_Y + 10, 120, 24))), "", "Body",
          "TextLight", align="center")
    small_button(crew, "Pilots/Held/Screen/Crew/PageNext", "PageNext", ">", TL(mid + 60 + 8, FOOT_Y, FOOT_H, FOOT_H))
    small_button(crew, "Pilots/Held/Screen/Crew/PutDown", "PutDown", "Lay down", TR(SCREEN_PAD, FOOT_Y, 170, FOOT_H))


def pilots_file(screen):
    """A pilot's file on the glass: the close-up and the callsign's sight down the left; the callsign, name, animals,
    faction and home, and the story to the right; CREW, PREV / NEXT with the count, and FULL PROFILE along the foot."""
    f = screen.child(N("Pilots/Held/Screen/File", "File", STRETCH))
    f.add("cg", 225, canvas_group(False))
    k = "Pilots/Held/Screen/File"
    art_node(f, f"{k}/Picture", "Picture", TL(SCREEN_PAD, PILOT_Y, FILE_FACE, FILE_FACE), None, preserve=True)
    label(f.child(N(f"{k}/SightCaption", "SightCaption", TL(SCREEN_PAD, PILOT_Y + FILE_FACE + 16, FILE_FACE, 16))), "",
          "Label", "NeutralLightest")
    label(f.child(N(f"{k}/Sight", "Sight", TL(SCREEN_PAD, PILOT_Y + FILE_FACE + 38, FILE_FACE, FOOT_Y - PILOT_Y - FILE_FACE - 54))),
          "", "BodySmall", "TextLight", valign="top", wrap=True)
    x, w = FILE_COL_X, FILE_COL_W
    H.ellipsize(label(f.child(N(f"{k}/Kicker", "Kicker", TL(x, PILOT_Y, w, 18))), "", "Label", "NeutralLightest"))
    H.ellipsize(label(f.child(N(f"{k}/Name", "Name", TL(x, PILOT_Y + 22, w, 48))), "", "H1", "TextLight"))
    H.ellipsize(label(f.child(N(f"{k}/Species", "Species", TL(x, PILOT_Y + 76, w, 24))), "", "Body", "NeutralLightest"))
    H.ellipsize(label(f.child(N(f"{k}/Faction", "Faction", TL(x, PILOT_Y + 102, w, 24))), "", "Body", "NeutralLightest"))
    image_node(f, f"{k}/Rule", "Rule", TL(x, PILOT_Y + 140, w, 2), "SurfaceDark")
    label(f.child(N(f"{k}/StoryCaption", "StoryCaption", TL(x, PILOT_Y + 156, w, 16))), "", "Label", "NeutralLightest")
    label(f.child(N(f"{k}/Story", "Story", TL(x, PILOT_Y + 180, w, FOOT_Y - PILOT_Y - 196))), "", "BodySmall", "TextLight",
          valign="top", wrap=True)
    small_button(f, f"{k}/Back", "Back", "Crew", TL(SCREEN_PAD, FOOT_Y, 140, FOOT_H))
    mid = GLASS_W // 2
    small_button(f, f"{k}/Previous", "Previous", "Prev", TL(mid - 60 - 8 - 120, FOOT_Y, 120, FOOT_H))
    label(f.child(N(f"{k}/Count", "Count", TL(mid - 60, FOOT_Y + 10, 120, 24))), "", "Body", "TextLight", align="center")
    small_button(f, f"{k}/Next", "Next", "Next", TL(mid + 60 + 8, FOOT_Y, 120, FOOT_H))
    small_button(f, f"{k}/Profile", "Profile", "Full profile", TR(SCREEN_PAD, FOOT_Y, 200, FOOT_H))


def pilots_held(page):
    """Picked up: the glass square to the view (anchored to the render's corners, so it follows the stretched picture),
    its header (the caption and the crew's count), and the crew or a pilot's file."""
    held = page.child(N("Pilots/Held", "Held", STRETCH))
    held.add("cg", 225, canvas_group(False))
    screen = held.child(N("Pilots/Held/Screen", "Screen", R(frac(GLASS_X, GLASS_Y + GLASS_H), frac(GLASS_X + GLASS_W, GLASS_Y),
                                                             (0, 0), (0, 0))))
    # The screen lit: the render's glass is pale under the hangar's grade, so the words stand on the theme's dark ground.
    image_node(screen, "Pilots/Held/Screen/Ground", "Ground", STRETCH, SCREEN_GROUND, alpha=SCREEN_GROUND_ALPHA)
    image_node(screen, "Pilots/Held/Screen/Head", "Head", TL(0, 0, GLASS_W, SCREEN_HEAD), "SurfaceBlack", alpha=0.55)
    C.section_label(screen, "Pilots/Caption", "Caption", "Your crew", TL(SCREEN_PAD, 17, 300, 18))
    label(screen.child(N("Pilots/Count", "Count", TR(SCREEN_PAD, 17, 220, 18))), "", "Label", "NeutralLightest",
          align="right")
    pilots_crew(screen)
    pilots_file(screen)


def pilots_page(root, veiled=VEILED):
    """PILOTS (Rev 99 C, section 191): the crew PDA on the hangar's workbench. ArkPilotsPage draws it; every word is on
    that component or the text of a caption here."""
    page = page_node(root, "Pilots", False)
    page_ground(page, "Pilots", veiled)
    pilots_rest(page)
    pilots_held(page)
    F = "Pilots/Held/Screen/File"

    def body(ctx, go):
        def r(key, comp):
            return ref(ctx.c(key, comp))
        return mono(go, S["pilots"],
                    f"  scenes: {K.ref(11400000, SCENE_CATALOG, 2)}\n"
                    "  cells:\n" + refs_of(ctx, [f"Pilots/Cell{i}" for i in range(PILOT_CELLS)], "chip")
                    + "  sightLines:\n" + refs_of(ctx, [f"Pilots/Cell{i}/Sight" for i in range(PILOT_CELLS)], "tmp")
                    + f"  emptyGroup: {r('Pilots/Empty', 'cg')}\n"
                    f"  countText: {r('Pilots/Count', 'tmp')}\n"
                    f"  crewPreviousButton: {r('Pilots/Held/Screen/Crew/PagePrevious', 'button')}\n"
                    f"  crewNextButton: {r('Pilots/Held/Screen/Crew/PageNext', 'button')}\n"
                    f"  crewPageText: {r('Pilots/Held/Screen/Crew/Page', 'tmp')}\n"
                    "  screenSwitcher: {fileID: 0}\n"
                    f"  restGroup: {r('Pilots/Rest', 'cg')}\n  pickUpButton: {r('Pilots/Rest/Last/PickUp', 'button')}\n"
                    f"  glass: {r('Pilots/Rest/Glass', 'glass')}\n"
                    f"  lastCallsignText: {r('Pilots/Rest/Last/Callsign', 'tmp')}\n"
                    f"  lastNameText: {r('Pilots/Rest/Last/Name', 'tmp')}\n"
                    f"  heldGroup: {r('Pilots/Held', 'cg')}\n  crewGroup: {r('Pilots/Held/Screen/Crew', 'cg')}\n"
                    f"  putDownButton: {r('Pilots/Held/Screen/Crew/PutDown', 'button')}\n"
                    "  settleSeconds: 0.4\n  fadeSeconds: 0.2\n"
                    f"  fileGroup: {r(F, 'cg')}\n  filePicture: {r(F + '/Picture', 'img')}\n"
                    f"  fileKickerText: {r(F + '/Kicker', 'tmp')}\n  fileNameText: {r(F + '/Name', 'tmp')}\n"
                    f"  fileSpeciesText: {r(F + '/Species', 'tmp')}\n  fileFactionText: {r(F + '/Faction', 'tmp')}\n"
                    f"  fileSightCaptionText: {r(F + '/SightCaption', 'tmp')}\n  fileSightText: {r(F + '/Sight', 'tmp')}\n"
                    f"  fileStoryCaptionText: {r(F + '/StoryCaption', 'tmp')}\n  fileStoryText: {r(F + '/Story', 'tmp')}\n"
                    f"  fileCountText: {r(F + '/Count', 'tmp')}\n  backButton: {r(F + '/Back', 'button')}\n"
                    f"  previousButton: {r(F + '/Previous', 'button')}\n  nextButton: {r(F + '/Next', 'button')}\n"
                    f"  profileButton: {r(F + '/Profile', 'button')}\n"
                    + PILOT_WORDS)
    page.add("logic", 114, body)
    return page


# ARTIFACTS as Rev 140 A draws it (Docs/MENU_REDESIGN_B.md sections 230 and 231; Shombith, 2026-11-24: "I cannot click
# in the image itself that should be what I should be able to do", then "Lets build A"): the room's clip is the screen and
# the four artifacts floating over their pedestals ARE the buttons (ArtifactSpot, one per kind, laid over its place in the
# picture and anchored to it as a fraction of the picture, which the clip stretches over); the dark alcoves are the ones
# still to find. Three levels, one press each (ArkArtifactsPage.Level): the hoard (the room, one hint line), one artifact
# (lit where it stands: its pedestal and halo lit, the room dimmed round it, its words on the side with room tied to it by
# a leader), and feeding it (the attuned track's level, its crystals, FEED). Rev 105 B's rail and lens are gone.
TRACK_ELEMENTS = ("Mass", "Space", "Time", "Charge")   # ArkArtifactsPage.TrackOrder: the fixed rows take them in this order
ELEMENT_VALUE = dict(Charge=1, Mass=2, Space=3, Time=4)       # Element
CRYSTAL_BY_VALUE = (None, CRYSTAL["Charge"], CRYSTAL["Mass"], CRYSTAL["Space"], CRYSTAL["Time"], OMNI)
# The room's clip (artifacts_Nocturne_loop.mp4, 1920 x 1080), measured on its first frame
# (Docs/MenuRedesignB/rounds/r140_artifacts_in_room.py SPOTS): each kind's pedestal - the artifact's centre (hx, hy), the
# hit area's top and width, the pedestal's top ring (px, py, rx, ry) - and whether its words stand left of the room.
PICTURE_W, PICTURE_H = 1920, 1080
ART_SPOTS = (("javelin", 530, 588, 482, 100, 530, 695, 58, 11, False),
             ("hydra", 770, 562, 505, 210, 762, 672, 46, 10, False),
             ("aftershock", 1030, 562, 482, 110, 1038, 675, 56, 10, True),
             ("aegis", 1202, 578, 492, 200, 1205, 712, 66, 12, True))
ALCOVES = ((345, 578), (620, 560), (1328, 555), (1448, 585))   # the dark prisms in the alcoves: still to find
ALCOVE_W, ALCOVE_H = 70, 90
HALO = 320                       # the halo round a lit artifact (kit_ring_glow)
SPOTLIGHT = 4000                 # the dark field with a clear hole (ark_spotlight_hole: clear to 8 %, dark from 24 %)
SPOTLIGHT_SPRITE = K.meta_guid("Assets/_Graphics/UI/Ark/ark_spotlight_hole.png")
SPOTLIGHT_ALPHA = 0.62           # the board's rgba(0,1,10,.62) round the picked one
HINT_Y = 860
# The words, no box: 420 wide from (1340, 232) for the pedestals left of the column, from (50, 232) for the others (the
# Javelin's hit area starts at 480); the feed's meter and buttons 400 wide.
WORDS_RIGHT_X, WORDS_LEFT_X, COL_Y, COL_W, METER_W = 1340, 50, 232, 420, 400
COL_X = 80                       # the Decor page's left edge (it shared the old words' column)
ACTIONS_Y, BUTTON_H = 488, 44
FIXED_Y, FIXED_ROW = 556, 30
BAND_Y, CRYSTAL_ICONS, CRYSTAL_ICON, CRYSTAL_STEP = 524, 10, 34, 40
STATUS_Y = 776
LEADER_W = 2
assert WORDS_LEFT_X + COL_W < min(hx - w / 2 for _, hx, _, _, w, *_ in ART_SPOTS), "the left words run over the Javelin"
assert WORDS_RIGHT_X > max(hx + w / 2 for _, hx, _, _, w, *_ in ART_SPOTS), "the right words run over the Aegis"
assert FIXED_Y + 24 + 3 * FIXED_ROW <= STATUS_Y, "the fixed tracks run into the status line"


def artifact_words():
    """Every word ArkArtifactsPage shows, as (field, words). Templates name only the tokens ART_TOKENS lists."""
    return (
        ("hintWord", "Touch an artifact to see what it does."),
        ("alcoveWord", "An empty alcove. It waits for an artifact you have still to find."),
        ("notFoundTemplate", "No {kind} in your hoard yet. Find one on a voyage."),
        ("fixedTemplate", "{element} - {aspect}"),
        ("trailHoard", "Artifacts"), ("trailArtifact", "Artifacts  /  {kind}"),
        ("trailFeed", "Artifacts  /  {kind}  /  Feed"), ("kickerTemplate", "{kind} - {serial}"),
        ("attunedTemplate", "{element} - {aspect}  {value}"), ("heldTemplate", "Carried in {squad}, the {seat} seat"),
        ("notHeldWord", "In your hoard - no seat carries it"), ("giveWord", "Give to a seat"),
        ("giveAgainWord", "Give to another seat"), ("levelNowTemplate", "{level}"),
        ("levelNextTemplate", "{level}  >  {next}"),
        ("valueTemplate", "Next feed: {now} > {next} {aspect}. {fed} crystals fed so far."),
        ("twistLockedTemplate", "At {at}: {twist}"), ("twistOpenTemplate", "{twist}"),
        ("balanceTemplate", "{element} crystals {count} - Omni {omni} - a feed takes {batch}"),
        ("feedTemplate", "Feed {count} {element}"), ("omniTemplate", "Feed {count} Omni"),
        ("notEnoughTemplate", "Not enough {element} crystals. The Converter makes more."),
        ("wrongElementTemplate", "{artifact} takes only {element}."),
        ("goneWord", "That artifact is no longer in your hoard."),
        ("fedTemplate", "{artifact}: {aspect} is now level {level} (+{gain})."),
        ("twistedTemplate", "{artifact} twists: {twist}"))


# The tokens ArkArtifactsPage fills in each line (its TemplateText.Fill calls).
ART_TOKENS = dict(notFoundTemplate={"kind"}, fixedTemplate={"element", "aspect"}, trailHoard={"kind"}, trailArtifact={"kind"}, trailFeed={"kind"}, kickerTemplate={"kind", "serial"},
                  attunedTemplate={"element", "aspect", "value"}, heldTemplate={"squad", "seat"},
                  levelNowTemplate={"level"}, levelNextTemplate={"level", "next"},
                  valueTemplate={"now", "next", "aspect", "fed"}, twistLockedTemplate={"twist", "at"},
                  twistOpenTemplate={"twist"}, balanceTemplate={"element", "count", "omni", "batch"},
                  feedTemplate={"count", "element"}, omniTemplate={"count"}, notEnoughTemplate={"element"},
                  wrongElementTemplate={"artifact", "element"}, fedTemplate={"artifact", "aspect", "element", "level", "gain"},
                  twistedTemplate={"artifact", "twist"})
ARTIFACT_WORDS = (ylist("elementNames", ("", "Charge", "Mass", "Space", "Time", "Omni"))
                  + ylist("seatNames", ("Leader", "Rogue One", "Rogue Two"))
                  + "".join(yfield(f, w) for f, w in artifact_words()))


def filled(parent, key, name, r, token, alpha=1.0, sprite=None, method=0, origin=0, amount=0.0):
    """A themed Image, Filled: `method` 0 horizontal (from the left), 4 radial 360 (from `origin`, clockwise)."""
    base = K.image(tok(token, alpha), sprite)
    n = parent.child(N(key, name, r))
    n.add("cr", 222, K.canvas_renderer()).add("img", 114, lambda ctx, go: base(ctx, go)
        .replace("  m_Type: 0\n", "  m_Type: 3\n").replace("  m_FillMethod: 4\n", f"  m_FillMethod: {method}\n")
        .replace("  m_FillAmount: 1\n", f"  m_FillAmount: {K.f32(amount)}\n")
        .replace("  m_FillOrigin: 0\n", f"  m_FillOrigin: {origin}\n")).add("th", 114, H.themed(token, alpha))
    return n


def ring(parent, key, name, r, token, alpha=1.0, sprite="kit_ring_line", raycast=False, shown=True):
    n = image_node(parent, key, name, r, token, K.kit_sprite(sprite), alpha=alpha, raycast=raycast)
    if not shown:
        n.comps = [(k, cid, off(b)) if k == "img" else (k, cid, b) for k, cid, b in n.comps]
    return n


def at_picture(x, y):
    """Anchors at a point of the room's picture, as a fraction of it (the clip stretches over the page)."""
    return (x / PICTURE_W, 1 - y / PICTURE_H)


def spot_button(node, key):
    """The spot's invisible hit area (its own Image) as a plain Button with no transition: nothing on screen changes but
    the spot's light, which ArtifactSpot draws."""
    node.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True))
    node.add("audio", 114, A.menu_audio(11))
    node.add("button", 114, lambda ctx, go: mono(go, A.BUTTON, A.selectable() + f"  m_TargetGraphic: {ref(ctx.c(key, 'img'))}\n"
                                                 + A.calls([(ctx.c(key, "audio"), "CosmicShore.UI.MenuAudio", "PlayAudio")])))


def spot_body(key, kind_id, words_left):
    return lambda ctx, go: mono(go, S["spot"],
                                f"  button: {ref(ctx.c(key, 'button'))}\n  kindId: {kind_id}\n"
                                f"  wordsOnLeft: {1 if words_left else 0}\n"
                                f"  lightGroup: {ref(ctx.c(f'{key}/Light', 'cg'))}\n"
                                f"  tagGroup: {ref(ctx.c(f'{key}/Tag', 'cg'))}\n"
                                f"  nameText: {ref(ctx.c(f'{key}/Tag', 'tmp'))}\n  hoverLight: 0.6\n  pickedLight: 1\n")


def artifact_spot(room, i):
    """One kind's pedestal (ArtifactSpot): the hit area over the artifact and its pedestal, its pivot on the artifact's
    centre; the light (a halo round the artifact, a pool and a ring on the pedestal's top) and the name over it."""
    kind, hx, hy, top, w, px, py, rx, ry, left = ART_SPOTS[i]
    k = f"Artifacts/Room/Spot{i}"
    bottom = py + ry + 24
    h = bottom - top
    pivot_y = (bottom - hy) / h
    sp = room.child(N(k, f"Spot{kind.capitalize()}", R(at_picture(hx, hy), None, (0, 0), (w, h), (0.5, pivot_y))))
    spot_button(sp, k)
    at = lambda x, y, size: R((0.5, pivot_y), None, (x, y), size)
    lg = sp.child(N(f"{k}/Light", "Light", STRETCH))
    lg.add("cg", 225, canvas_group(False))
    image_node(lg, f"{k}/Light/Halo", "Halo", at(0, 0, (HALO, HALO)), "ControlActive", K.kit_sprite("kit_ring_glow"), alpha=0.3)
    image_node(lg, f"{k}/Light/Pool", "Pool", at(px - hx, hy - py, (2 * rx + 60, 2 * ry + 30)), "ControlActive",
               K.kit_sprite("kit_pool"), alpha=0.55)
    image_node(lg, f"{k}/Light/Ring", "Ring", at(px - hx, hy - py, (2 * rx, 2 * ry)), "ControlActive", K.kit_sprite("kit_ring_line"))
    image_node(lg, f"{k}/Light/Outer", "Outer", at(px - hx, hy - py, (2 * rx + 28, 2 * ry + 10)), "ControlActive",
               K.kit_sprite("kit_ring_line"), alpha=0.45)
    tg = sp.child(N(f"{k}/Tag", "Tag", at(0, hy - top + 24, (280, 22))))
    tg.add("cg", 225, canvas_group(False))
    label(tg, "", "Label", "TextLight", align="center")
    sp.add("spot", 114, spot_body(k, f"artifact.{kind}", left))
    return sp


def alcove(room, j):
    """A dark alcove (ArtifactSpot with no kind): an artifact still to find. Pointed at, a ring and a ? light round it."""
    x, y = ALCOVES[j]
    k = f"Artifacts/Room/Alcove{j}"
    a = room.child(N(k, f"Alcove{j}", R(at_picture(x, y), None, (0, 0), (ALCOVE_W, ALCOVE_H))))
    spot_button(a, k)
    lg = a.child(N(f"{k}/Light", "Light", STRETCH))
    lg.add("cg", 225, canvas_group(False))
    image_node(lg, f"{k}/Light/Ring", "Ring", STRETCH, "NeutralLightest", K.kit_sprite("kit_ring_line"), alpha=0.6)
    label(lg.child(N(f"{k}/Light/Mark", "Mark", STRETCH)), "?", "H2", "NeutralLightest", align="center")
    tg = a.child(N(f"{k}/Tag", "Tag", R((0.5, 1), None, (0, 24), (10, 10))))
    tg.add("cg", 225, canvas_group(False))
    label(tg, "", "Label", "TextLight", align="center")
    a.add("spot", 114, spot_body(k, "", False))
    return a


def spotlight(page):
    """The room dimmed round the picked artifact: a dark field with a clear hole, laid by the page on the picked spot."""
    sl = page.child(N("Artifacts/Spotlight", "Spotlight", R((0.5, 0.5), None, (0, 0), (SPOTLIGHT, SPOTLIGHT))))
    sl.add("cg", 225, canvas_group(False))
    sl.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceBlack", SPOTLIGHT_ALPHA), SPOTLIGHT_SPRITE)) \
        .add("th", 114, H.themed("SurfaceBlack", SPOTLIGHT_ALPHA))
    return sl


def leader(page):
    """The leader from the picked artifact to its words: straight up, then across, and a dot on the artifact."""
    L = "Artifacts/Leader"
    ld = page.child(N(L, "Leader", STRETCH))
    ld.add("cg", 225, canvas_group(False))
    mid = R((0.5, 0.5), None, (0, 0), (LEADER_W, LEADER_W))
    image_node(ld, f"{L}/Up", "Up", mid, "ControlActive", alpha=0.75)
    image_node(ld, f"{L}/Across", "Across", mid, "ControlActive", alpha=0.75)
    image_node(ld, f"{L}/Dot", "Dot", R((0.5, 0.5), None, (0, 0), (9, 9)), "ControlActive", K.kit_sprite("kit_ring_fill"))
    return ld


def artifact_detail(page):
    """The picked artifact's words, no box (levels 2 and 3), moved by the page to the side of the room with space; its two
    actions and the three tracks it was rolled with (level 2) and the feed (level 3)."""
    D = "Artifacts/Detail"
    d = page.child(N(D, "Detail", TL(WORDS_RIGHT_X, COL_Y, COL_W, STATUS_Y + 50 - COL_Y)))
    d.add("cg", 225, canvas_group(False))
    y = lambda v: v - COL_Y
    label(d.child(N(f"{D}/Kicker", "Kicker", TL(0, 0, COL_W, 16))), "", "Label", "NeutralLightest")
    H.ellipsize(label(d.child(N(f"{D}/Name", "Name", TL(0, 22, COL_W, 44))), "", "H1", "TextLight"))
    label(d.child(N(f"{D}/Description", "Description", TL(0, 74, COL_W, 84))), "", "Body", "NeutralLightest", valign="top",
          wrap=True)
    H.element_flower(d, f"{D}/Flower", "Flower", TL(0, 168, 30, 30), "Charge", 5)
    H.ellipsize(label(d.child(N(f"{D}/Attuned", "Attuned", TL(42, 170, COL_W - 42, 26))), "", "Body", "TextLight"))
    H.ellipsize(label(d.child(N(f"{D}/Held", "Held", TL(0, 210, COL_W, 20))), "", "BodySmall", "NeutralLightest"))
    act = d.child(N(f"{D}/Actions", "Actions", TL(0, y(ACTIONS_Y), COL_W, BUTTON_H)))
    act.add("cg", 225, canvas_group(True))
    small_button(act, f"{D}/Actions/FeedIt", "FeedIt", "Feed it", TL(0, 0, 160, BUTTON_H))
    small_button(act, f"{D}/Actions/Give", "Give", "Give to a seat", TL(172, 0, 240, BUTTON_H), "Cta")
    fx = d.child(N(f"{D}/Fixed", "Fixed", TL(0, y(FIXED_Y), COL_W, 24 + 3 * FIXED_ROW)))
    fx.add("cg", 225, canvas_group(True))
    label(fx.child(N(f"{D}/Fixed/Caption", "Caption", TL(0, 0, COL_W, 16))), "Rolled with it, fixed", "Label", "NeutralLightest")
    for i in range(3):
        rk = f"{D}/Fixed/Row{i}"
        row = fx.child(N(rk, f"Row{i}", TL(0, 24 + i * FIXED_ROW, COL_W, FIXED_ROW - 6)))
        H.element_flower(row, f"{rk}/Flower", "Flower", TL(0, 2, 20, 20), TRACK_ELEMENTS[i], 5)
        H.ellipsize(label(row.child(N(f"{rk}/Label", "Label", TL(30, 0, COL_W - 130, 24))), "", "BodySmall", "NeutralLightest"))
        label(row.child(N(f"{rk}/Value", "Value", TL(COL_W - 100, 0, 100, 24))), "", "DataSmall", "NeutralLightest", align="right")
    fg = d.child(N(f"{D}/Feed", "Feed", TL(0, y(ACTIONS_Y), COL_W, STATUS_Y + 50 - ACTIONS_Y)))
    fg.add("cg", 225, canvas_group(False))
    F = f"{D}/Feed"
    fy = lambda v: v - ACTIONS_Y
    label(fg.child(N(f"{F}/Caption", "Caption", TL(0, 8, 200, 16))), "Level", "Label", "NeutralLightest")
    label(fg.child(N(f"{F}/Level", "Level", TL(METER_W - 300, 0, 300, 28))), "", "Data", "TextLight", align="right")
    band = fg.child(N(f"{F}/Band", "Band", TL(0, fy(BAND_Y), METER_W, 6)))
    image_node(band, f"{F}/Band/Track", "Track", STRETCH, "NeutralLightest", alpha=0.3)
    filled(band, f"{F}/Band/Next", "Next", STRETCH, "Cta", 0.45, amount=0.5)
    filled(band, f"{F}/Band/Now", "Now", STRETCH, "ControlActive", amount=0.4)
    image_node(band, f"{F}/Band/TwistMark", "TwistMark", R((0.5, 0), (0.5, 1), (0, 0), (2, 12)), "TextLight", alpha=0.8)
    image_node(band, f"{F}/Band/Ceiling", "Ceiling", R((1, 0), (1, 1), (0, 0), (1, 8)), "NeutralLightest")
    tw = fg.child(N(f"{F}/Twist", "Twist", TL(0, fy(BAND_Y) + 20, METER_W, 44)))
    tw.add("cg", 225, canvas_group(True))
    label(tw.child(N(f"{F}/Twist/Words", "Words", STRETCH)), "", "BodySmall", "TextLight", valign="top", wrap=True)
    H.ellipsize(label(fg.child(N(f"{F}/Value", "Value", TL(0, fy(BAND_Y) + 70, METER_W, 20))), "", "DataSmall",
                      "NeutralLightest"))
    icons_y = fy(BAND_Y) + 104
    for i in range(CRYSTAL_ICONS):
        fg.child(N(f"{F}/Crystal{i}", f"Crystal{i}", TL(i * CRYSTAL_STEP, icons_y, CRYSTAL_ICON, CRYSTAL_ICON))) \
            .add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, CRYSTAL["Charge"], preserve=True))
    H.ellipsize(label(fg.child(N(f"{F}/Balance", "Balance", TL(0, icons_y + CRYSTAL_ICON + 8, METER_W, 20))), "", "DataSmall",
                      "NeutralLightest"))
    buttons_y = icons_y + CRYSTAL_ICON + 36
    small_button(fg, f"{F}/FeedButton", "FeedButton", "Feed", TL(0, buttons_y, (METER_W - 12) // 2, BUTTON_H), "Cta")
    small_button(fg, f"{F}/Omni", "Omni", "Feed Omni", TL((METER_W + 12) // 2, buttons_y, (METER_W - 12) // 2, BUTTON_H))
    assert ACTIONS_Y + buttons_y + BUTTON_H + 8 <= STATUS_Y, "the feed's buttons run into its status line"
    label(d.child(N(f"{D}/Status", "Status", TL(0, y(STATUS_Y), COL_W, 44))), "", "BodySmall", "TextLight", valign="top",
          wrap=True)
    return d


def locked_room_page(root, key, veiled=VEILED):
    """A locked room (section 247): the tab opens on its room of the Ark, dimmed, with "Locked" and one line in the middle
    and nothing to press. ArkLockedRoom names the room the picture shows."""
    room, line = LOCKED_ROOMS[key]
    page = page_node(root, key, False)
    page_ground(page, key, veiled)
    image_node(page, f"{key}/Dim", "Dim", STRETCH, "SurfaceBlack", alpha=LOCKED_ROOM_VEIL)
    words = page.child(N(f"{key}/Locked", "Locked", R((0.5, 0.5), None, (0, 0), (1000, 96))))
    label(words.child(N(f"{key}/Locked/Eyebrow", "Eyebrow", TL(0, 0, 1000, 20))), "Locked", "Label", "Danger",
          align="center")
    label(words.child(N(f"{key}/Locked/Line", "Line", TL(0, 32, 1000, 52))), line, "H1", "TextLight", align="center")
    page.add("logic", 114, lambda ctx, go: mono(go, S["locked"], f"  room: {room}\n"))
    return page


def artifacts_page(root, veiled=VEILED):
    """ARTIFACTS (Rev 140 A): the room is the screen - each artifact on its pedestal and each dark alcove a spot to touch;
    a pick lights it where it stands, dims the room round it and stands its words on the side with room, tied by a leader;
    FEED IT goes one level deeper; BACK one level up. ArkArtifactsPage draws it; every word is on that component.
    Locked for now (LOCKED_ROOMS): the room, veiled, with one line."""
    if "Artifacts" in LOCKED_ROOMS:
        return locked_room_page(root, "Artifacts", veiled)
    page = page_node(root, "Artifacts", False)
    page_ground(page, "Artifacts", veiled)
    spotlight(page)
    room = page.child(N("Artifacts/Room", "Room", STRETCH))
    for i in range(len(ART_SPOTS)):
        artifact_spot(room, i)
    for j in range(len(ALCOVES)):
        alcove(room, j)
    hint = page.child(N("Artifacts/Hint", "Hint", R((0.5, 1), None, (0, -HINT_Y), (1200, 28), (0.5, 1))))
    hint.add("cg", 225, canvas_group(True))
    label(hint.child(N("Artifacts/Hint/Words", "Words", STRETCH)), "Touch an artifact to see what it does.", "Body",
          "TextLight", align="center")
    # No artifacts: the words stand where the hint would.
    e = page.child(N("Artifacts/Empty", "Empty", R((0.5, 1), None, (0, -HINT_Y + 10), (1200, 80), (0.5, 1))))
    e.add("cg", 225, canvas_group(False))
    label(e.child(N("Artifacts/Empty/Heading", "Heading", TL(0, 0, 1200, 36))), "No artifacts yet", "H2", "TextLight",
          align="center")
    label(e.child(N("Artifacts/Empty/Line", "Line", TL(0, 44, 1200, 28))),
          "Find them on voyages and bring them home to your Ark.", "Body", "NeutralLightest", align="center")
    label(page.child(N("Artifacts/Trail", "Trail", TR(EDGE, TAB_Y + 16, 460, 20))), "", "Label", "TextLight", align="right")
    back = page.child(N("Artifacts/Back", "Back", TL(EDGE, TAB_Y + TAB_H + 4, 110, 38)))
    back.add("cg", 225, canvas_group(False))
    small_button(back, "Artifacts/Back/Button", "Button", "Back", STRETCH)
    leader(page)
    artifact_detail(page)
    D, F = "Artifacts/Detail", "Artifacts/Detail/Feed"
    spots = [f"Artifacts/Room/Spot{i}" for i in range(len(ART_SPOTS))] + [f"Artifacts/Room/Alcove{j}" for j in range(len(ALCOVES))]

    def body(ctx, go):
        fixed = "".join(f"  - flower: {ref(ctx.c(f'{D}/Fixed/Row{i}/Flower', 'flower'))}\n"
                        f"    labelText: {ref(ctx.c(f'{D}/Fixed/Row{i}/Label', 'tmp'))}\n"
                        f"    valueText: {ref(ctx.c(f'{D}/Fixed/Row{i}/Value', 'tmp'))}\n" for i in range(3))
        sprites = "".join(f"  - {K.sprite_ref(g)}\n" for g in CRYSTAL_BY_VALUE)
        return mono(go, S["artifacts"],
                    f"  catalog: {K.ref(11400000, PILOT_CATALOG, 2)}\n"
                    + "  spots:\n" + refs_of(ctx, spots, "spot")
                    + f"  hintGroup: {ref(ctx.c('Artifacts/Hint', 'cg'))}\n"
                    f"  hintText: {ref(ctx.c('Artifacts/Hint/Words', 'tmp'))}\n"
                    f"  emptyGroup: {ref(ctx.c('Artifacts/Empty', 'cg'))}\n"
                    f"  trailText: {ref(ctx.c('Artifacts/Trail', 'tmp'))}\n"
                    f"  spotlightGroup: {ref(ctx.c('Artifacts/Spotlight', 'cg'))}\n"
                    f"  spotlight: {ref(ctx.rt('Artifacts/Spotlight'))}\n"
                    f"  detailGroup: {ref(ctx.c(D, 'cg'))}\n  detailRect: {ref(ctx.rt(D))}\n"
                    f"  wordsRightX: {WORDS_RIGHT_X}\n  wordsLeftX: {WORDS_LEFT_X}\n"
                    f"  leaderGroup: {ref(ctx.c('Artifacts/Leader', 'cg'))}\n"
                    f"  leaderUp: {ref(ctx.rt('Artifacts/Leader/Up'))}\n"
                    f"  leaderAcross: {ref(ctx.rt('Artifacts/Leader/Across'))}\n"
                    f"  leaderDot: {ref(ctx.rt('Artifacts/Leader/Dot'))}\n"
                    f"  leaderWidth: {LEADER_W}\n  leaderMeetY: 8\n  leaderGap: 16\n"
                    f"  kickerText: {ref(ctx.c(f'{D}/Kicker', 'tmp'))}\n"
                    f"  nameText: {ref(ctx.c(f'{D}/Name', 'tmp'))}\n"
                    f"  descriptionText: {ref(ctx.c(f'{D}/Description', 'tmp'))}\n"
                    f"  attunedFlower: {ref(ctx.c(f'{D}/Flower', 'flower'))}\n"
                    f"  attunedText: {ref(ctx.c(f'{D}/Attuned', 'tmp'))}\n  heldText: {ref(ctx.c(f'{D}/Held', 'tmp'))}\n"
                    f"  actionsGroup: {ref(ctx.c(f'{D}/Actions', 'cg'))}\n"
                    f"  feedItButton: {ref(ctx.c(f'{D}/Actions/FeedIt', 'button'))}\n"
                    f"  giveButton: {ref(ctx.c(f'{D}/Actions/Give', 'button'))}\n"
                    f"  giveLabel: {ref(ctx.c(f'{D}/Actions/Give/Label', 'tmp'))}\n"
                    f"  fixedGroup: {ref(ctx.c(f'{D}/Fixed', 'cg'))}\n  fixedRows:\n" + fixed +
                    f"  backGroup: {ref(ctx.c('Artifacts/Back', 'cg'))}\n"
                    f"  backButton: {ref(ctx.c('Artifacts/Back/Button', 'button'))}\n"
                    f"  feedGroup: {ref(ctx.c(F, 'cg'))}\n  levelText: {ref(ctx.c(f'{F}/Level', 'tmp'))}\n"
                    f"  levelFill: {ref(ctx.c(f'{F}/Band/Now', 'img'))}\n  nextFill: {ref(ctx.c(f'{F}/Band/Next', 'img'))}\n"
                    f"  ceilingMark: {ref(ctx.rt(f'{F}/Band/Ceiling'))}\n"
                    f"  twistText: {ref(ctx.c(f'{F}/Twist/Words', 'tmp'))}\n  twistGroup: {ref(ctx.c(f'{F}/Twist', 'cg'))}\n"
                    f"  valueText: {ref(ctx.c(f'{F}/Value', 'tmp'))}\n"
                    "  crystalIcons:\n" + refs_of(ctx, [f"{F}/Crystal{i}" for i in range(CRYSTAL_ICONS)], "img")
                    + "  crystalSprites:\n" + sprites
                    + f"  balanceText: {ref(ctx.c(f'{F}/Balance', 'tmp'))}\n"
                    f"  feedButton: {ref(ctx.c(f'{F}/FeedButton', 'button'))}\n"
                    f"  feedLabel: {ref(ctx.c(f'{F}/FeedButton/Label', 'tmp'))}\n"
                    f"  omniButton: {ref(ctx.c(f'{F}/Omni', 'button'))}\n"
                    f"  omniLabel: {ref(ctx.c(f'{F}/Omni/Label', 'tmp'))}\n"
                    f"  statusText: {ref(ctx.c(f'{D}/Status', 'tmp'))}\n  feedBatch: 5\n"
                    + ARTIFACT_WORDS)
    page.add("logic", 114, body)
    return page


def decor_page(root, veiled=VEILED):
    """DECOR, locked (its tab refuses): the banner and the Ark's hull, outside and in. Drawn so that opening the tab is
    the one change (MenuAvailability.Available on the tab); nothing behind it yet. Locked for now (LOCKED_ROOMS): the
    window room, veiled, with one line."""
    if "Decor" in LOCKED_ROOMS:
        return locked_room_page(root, "Decor", veiled)
    page = page_node(root, "Decor", False)
    page_ground(page, "Decor", veiled)
    title_band(page, "Decor/Title", "Decor", "The Ark's banner and its hull, outside and in.")
    pn = page.child(N("Decor/Slots", "Slots", stretch_x(COL_X, 40, 180, 320)))
    C.frame(pn, "Decor/Slots/Frame", 14, "SurfaceVeryDark", "SurfaceDark", fill_alpha=0.92)
    for i, name in enumerate(("Banner", "Outer hull", "Inner hull")):
        k = f"Decor/Slots/{name.replace(' ', '')}"
        l, r = (28 if i == 0 else 8), (28 if i == 2 else 8)
        tile = pn.child(N(k, name.replace(" ", ""), R((i / 3, 1), ((i + 1) / 3, 1), ((l - r) / 2, -28), (-(l + r), 264),
                                                      (0.5, 1))))
        H.framed(tile, k, 10, "SurfaceBlack", "SurfaceDark", fill_alpha=0.85)
        label(tile.child(N(f"{k}/Name", "Name", stretch_x(18, 18, 20, 30))), name, "H3", "TextLight")
        label(tile.child(N(f"{k}/State", "State", stretch_x(18, 18, 220, 18))), "Locked", "Label", "NeutralLightest")
    return page


def build_view(veiled=VEILED):
    root = N("root", VIEW, STRETCH)
    # The converter's overlay keeps its node keys (and so every fileID the scene's stubs point at) under its page.
    conv = page_node(root, "Converter", True)
    page_shade(conv, "Converter")
    converter_overlay(conv)
    squads_page(root, veiled)
    pilots_page(root, veiled)
    artifacts_page(root, veiled)
    decor_page(root, veiled)
    tab_row(root)

    def body(ctx, go):
        entries = ""
        for t in TABS:
            logic = ref(ctx.c(t, "logic")) if t in ("Squads", "Pilots", "Artifacts") or t in LOCKED_ROOMS else "{fileID: 0}"
            gate = ref(ctx.c(f"Tabs/{t}", "gate")) if t in LOCKED_TABS else "{fileID: 0}"
            entries += (f"  - button: {ref(ctx.c(f'Tabs/{t}', 'tab'))}\n    page: {ref(ctx.c(t, 'cg'))}\n"
                        f"    pageLogic: {logic}\n    availability: {gate}\n")
        return mono(go, S["tabs"], "  tabs:\n" + entries + "  defaultTab: 0\n")
    root.add("tabs", 114, body)
    return root


def view_text(veiled=VEILED):
    return P.prefab_text(build_view(veiled), VIEW)


def prefab_outputs():
    out = {}
    out[f"{OUT_DIR}/{VIEW}.prefab"] = view_text()
    out[f"{OUT_DIR}/{VIEW}.prefab.meta"] = K.PREFAB_META.format(g=P.asset_guid(VIEW))
    out[OUT_DIR + ".meta"] = K.FOLDER_META.format(g=P.asset_guid("folder/Ark"))
    return out


# --------------------------------------------------------------------------------------------
# The Menu_Main patch
# --------------------------------------------------------------------------------------------

IDS = dict(go="7700130000000000001", rt="7700130000000000002", view="7700130000000000003")
VIEW_REFS = {
    "convertButton": ("ConvertButton|root#button", "button"),
    "convertLabel": ("ConvertButton|Label#tmp", "tmp"),
    "omniCountText": ("Foot/Omni/Count#kt", "kt"),
    "balanceLineText": ("Foot/Line#kt", "kt"),
    "omniPop": ("Foot/Omni#pop", "entrance"),
    "arkTabs": ("root#tabs", "tabs"),
}
LISTS = {
    "balances": [(f"Foot/{n}#balance", "balance") for n in ORDER],
}
OVERLAY_ORDER = ("convertButton", "convertLabel", "balances", "omniCountText", "balanceLineText", "omniPop", "arkTabs")
# The overlay fields Rev 104 A retired (section 196) with the cards they pointed into: their scene stubs are removed too.
RETIRED_REFS = (["Bar/Status#kt", "Bar/Clock#tmp", "Recipe/Merged#kt", "Recipe/Omni#cg", "Recipe/Omni#pop"]
                + [f"Bar/Seg{n}#img" for n in ORDER] + [f"Bar/Seg{n}/SparkGroup#cg" for n in ORDER]
                + [f"Recipe/{n}#row" for n in ORDER]
                # Rev 104 A's ledger, built first and replaced by B's dais (Shombith picked B, 2026-11-13)
                + ["Ledger/Omni/Count#kt", "Ledger/Line#kt", "Ledger/Omni#pop"] + [f"Ledger/{n}#balance" for n in ORDER]
                # Rev 104 B's holo dais (section 223), and Rev 139 C's pad, gone with the pier clip (section 223.2)
                + ["Dais/Omni/Count#kt", "Dais/Line#kt", "Dais/Omni#pop"] + [f"Dais/{n}#balance" for n in ORDER]
                + ["Pad#button", "Pad/Label#tmp", "Pad/Pulse#img"])


class ArkMount(C.Mount):
    def __init__(self):
        self.view = VIEW
        self.ctx = P.Ctx("Menu_Main/Ark")
        self.inst = str(self.ctx.fid("View#inst"))
        self.stub = str(self.ctx.fid("View#stub"))
        self.guid = P.asset_guid(VIEW)
        self.kind = None

    def src(self, key):
        V = K.FileIds(VIEW)
        if "|" in key:
            inst, src_key = key.split("|")
            return C.derived(K.source_fid("KitButton", src_key), V(inst + "#inst"))
        return V(key)

    def refs(self):
        return list(VIEW_REFS.values()) + [x for items in LISTS.values() for x in items]

    def docs(self, parent_rt, mods=()):
        out = []
        K.emit_instance(self.ctx, K.Instance("View", VIEW, self.guid, VIEW, STRETCH, mods), parent_rt, out)
        for key, comp in self.refs():
            out.append(self.stub_text(key, comp))
        return [K.unity_empty_scalars(d) for d in out]

    def ids(self):
        return ({self.inst, self.stub} | {self.stub_fid(k) for k, _ in self.refs()}
                | {self.stub_fid(k) for k in RETIRED_REFS})


def rebuild_view_doc(doc, mount):
    """ElementalConverterView: config and font kept, CONVERT's resting label, then the overlay fields."""
    head = doc[:doc.index("  config:")]
    config = re.search(r"^  config: .*\n", doc, re.M).group(0)
    font = re.search(r"^  font: .*\n", doc, re.M).group(0)
    body = config + "  buttonLabel: Convert\n" + font
    for k in OVERLAY_ORDER:
        if k in LISTS:
            body += K.refs_list(k, [mount.stub_fid(key) for key, _ in LISTS[k]])
        else:
            body += f"  {k}: {ref(mount.stub_fid(VIEW_REFS[k][0]))}\n"
    return head + body + "  converterTab: 0\n"


def scene_transform(text_):
    sc = T.Scene(text_)
    assert sc.field(IDS["go"], "m_Name") == "ElementalConverter", "the converter moved"
    assert sc.script(IDS["view"]) == S["view"], "ElementalConverterView moved"
    mount = ArkMount()
    for fid in list(sc.order):
        if fid in mount.ids():
            sc.remove(fid)
    rt = IDS["rt"]
    anchor = rt
    for d in mount.docs(rt):
        sc.insert_after(anchor, T.doc_fid(d), d)
        anchor = T.doc_fid(d)
    doc = T.set_block(sc.docs[rt], "m_Children", K.refs_list("m_Children", [mount.stub]))
    doc = C.field_set(doc, "m_AnchoredPosition", f"{{x: 0, y: {K.f32(TOP_GROW / 2)}}}")
    doc = C.field_set(doc, "m_SizeDelta", f"{{x: 0, y: {K.f32(TOP_GROW)}}}")
    sc.replace(rt, doc)
    sc.replace(IDS["view"], rebuild_view_doc(sc.docs[IDS["view"]], mount))
    return sc.text(), mount


def outputs():
    out = prefab_outputs()
    out[SCENE], _ = scene_transform(open(os.path.join(REPO, SCENE), encoding="utf-8").read())
    return out


# --------------------------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------------------------

def prefab_source(guid, files):
    if guid == P.asset_guid(VIEW):
        return files[f"{OUT_DIR}/{VIEW}.prefab"]
    for name in C.KIT_SOURCES:
        if K.prefab_guid(name) == guid:
            return open(os.path.join(REPO, K.PREFAB_DIR, name + ".prefab"), encoding="utf-8").read()
    return None


def prefab_objects(guid, files, memo):
    if guid in memo:
        return memo[guid]
    text_ = prefab_source(guid, files)
    objs = A.anchors_of(text_) if text_ is not None else None
    if objs is not None:
        for m in re.finditer(r"^--- !u!1001 &(-?\d+)\n(.*?)(?=^--- |\Z)", text_, re.M | re.S):
            pid = int(m.group(1))
            src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", m.group(2)).group(1)
            inner = prefab_objects(src, files, memo)
            if inner is not None:
                objs |= {str(C.derived(o, pid)) for o in inner}
    memo[guid] = objs
    return objs


def check_sources(path, text_, files, memo):
    for src, g in re.findall(r"(?:target|m_CorrespondingSourceObject|targetCorrespondingSourceObject): "
                             r"\{fileID: (-?\d+), guid: ([0-9a-f]{32})", text_):
        objs = prefab_objects(g, files, memo)
        if objs is not None:
            assert src in objs, f"{path}: source object {src} is not in the prefab {g}"


TMP, IMG = K.TMP_UGUI, K.IMAGE
BALANCE_FIELDS = dict(art=IMG, countText=S["kt"], nameText=S["kt"])


def validate(files):
    guids = T.known_guids() | P.PACKAGE
    minted = {re.search(r"^guid: (\w+)$", t, re.M).group(1) for p, t in files.items() if p.endswith(".meta")}
    memo = {}
    for path, text_ in files.items():
        if path.endswith(".meta") or path == SCENE:
            continue
        A.check_file(path, text_, guids, minted)
        check_sources(path, text_, files, memo)

    view = files[f"{OUT_DIR}/{VIEW}.prefab"]
    V = K.FileIds(VIEW)
    for n in ORDER:
        _, body = A.doc_of(view, V(f"Foot/{n}#balance"))
        assert body and S["balance"] in body, f"ArkView: the {n} balance carries no ConverterBalance"
        for field, want in BALANCE_FIELDS.items():
            C.wired(view, body, field, want, f"the {n} balance")
        assert f"guid: {CRYSTAL[n]}" in A.doc_of(view, V(f"Foot/{n}/Art#img"))[1], f"the {n} balance shows the wrong crystal"
    assert f"guid: {OMNI}" in A.doc_of(view, V("Foot/Omni/Art#img"))[1], "the omni wallet shows the wrong crystal"
    assert FOOT_LINE_Y + 20 <= FOOT_CEILING, "the foot line reaches up into the pier's crystals"
    assert FOOT_OMNI_X + FOOT_OMNI_W <= 960 and FOOT_X0 >= -960, "the foot line runs off a 1920 screen"
    assert FOOT_OMNI_X + FOOT_OMNI_W - FOOT_X0 == FOOT_W, "the foot line's width does not add up"
    # 223.2: CONVERT sits in the foot line between Charge and Mass; the dais and the pad stay gone.
    _, conv_rt = A.doc_of(view, V("Convert#rt"))
    assert conv_rt and re.search(r"m_AnchorMin: \{x: 0\.5, y: 0\}", conv_rt), "CONVERT is not on the foot line"
    cx = float(re.search(r"m_AnchoredPosition: \{x: (-?[\d.e-]+)", conv_rt).group(1))
    assert FOOT_X["Charge"] + FOOT_ITEM_W < cx and cx + CONVERT_MIN_W <= FOOT_X["Mass"], "CONVERT is not between Charge and Mass"
    for retired in ("Dais", "Pad"):
        assert not A.doc_of(view, V(f"{retired}#rt"))[1], f"the retired {retired} is back (the converter is Garrett's live combine)"
    # Rev 104: no cards on the converter (Shombith 2026-11-13: "The UI cards on top of each screen. I do not like them
    # at all"). The retired title band, recipe panel and converter bar stay gone.
    for retired in ("Title", "Recipe", "Bar"):
        assert not A.doc_of(view, V(f"{retired}#rt"))[1], f"the converter's {retired} card is back (Rev 104 has none)"
    assert view.count("guid: " + S["spark"]) == 1, "ArkView needs exactly the CONVERT sweep"
    validate_tabs(view, V)

    sc = T.Scene(files[SCENE])
    anchors = set(sc.order) | {"0"}
    for fid in sc.order:
        for m in re.finditer(r"\{fileID: (-?\d+)\}", sc.docs[fid]):
            assert m.group(1) in anchors, f"dangling local fileID {m.group(1)} in {fid}"
    for fid in sc.order:
        check_sources(SCENE, sc.docs[fid], files, memo)
    mount = ArkMount()
    doc = sc.docs[IDS["view"]]
    for field, (key, kind) in VIEW_REFS.items():
        fid = mount.stub_fid(key)
        assert f"  {field}: {{fileID: {fid}}}" in doc, f"ElementalConverterView.{field} does not point into the overlay"
        cls, scr = C.STUB_KIND[kind]
        assert sc.cls.get(fid) == cls and (scr is None or sc.script(fid) == scr), f"ElementalConverterView.{field} stub is the wrong kind"
    for field, items in LISTS.items():
        assert K.refs_list(field, [mount.stub_fid(k) for k, _ in items]) in doc, f"ElementalConverterView.{field} is not the four elements"
    assert re.search(r"^  config: \{fileID: 11400000, guid: [0-9a-f]{32}", doc, re.M), "the converter lost its config"
    rt = sc.docs[IDS["rt"]]
    assert K.refs_list("m_Children", [mount.stub]) in rt, "the converter holds more than its overlay"
    assert f"m_SizeDelta: {{x: 0, y: {K.f32(TOP_GROW)}}}" in rt, "the converter must fill its screen exactly (ScreenSwitcher already gives the screen the full height)"
    assert re.search(r"^  converterTab: 0$", doc, re.M), "ElementalConverterView.converterTab is not the Converter tab"


SQUADS_FIELDS = dict(font=TMP)
FLOWER = H.FLOWER_SCRIPT
ART_FIELDS = dict(hintGroup=225, hintText=TMP, emptyGroup=225, trailText=TMP, spotlightGroup=225, spotlight=224,
                  detailGroup=225, detailRect=224, leaderGroup=225, leaderUp=224, leaderAcross=224, leaderDot=224,
                  fixedGroup=225, kickerText=TMP,
                  nameText=TMP, descriptionText=TMP, attunedFlower=FLOWER, attunedText=TMP, heldText=TMP, actionsGroup=225,
                  feedItButton=S["button"], giveButton=S["button"], giveLabel=TMP, backGroup=225, backButton=S["button"],
                  feedGroup=225, levelText=TMP, levelFill=IMG, nextFill=IMG, ceilingMark=224, twistText=TMP,
                  twistGroup=225, valueText=TMP, balanceText=TMP, feedButton=S["button"], feedLabel=TMP,
                  omniButton=S["button"], omniLabel=TMP, statusText=TMP)
SPOT_FIELDS = dict(button=A.BUTTON, lightGroup=225, tagGroup=225, nameText=TMP)
FIXED_ROW_FIELDS = dict(flower=FLOWER, labelText=TMP, valueText=TMP)
# The first cut's fields (a list of rows, the four tracks with RAISE each, the five crystal counts), gone with Rev 105 B;
# Rev 105 B's rail, lens and kind looks, gone with Rev 140 A.
RETIRED_ART_FIELDS = ("rows", "tracks", "crystalTexts", "raiseTemplate", "topWord", "medallions", "lens", "kinds")
CHIP_FIELDS = dict(button=S["button"], group=225, label=TMP, selectedMark=IMG)

def listed(body, field):
    m = re.search(r"^  " + field + r":\n((?:  - .*\n)*)", body, re.M)
    assert m, f"{field} is missing"
    return re.findall(r"\{fileID: (-?\d+)\}", m.group(1))


def page_children(view, V, t):
    """The RectTransform fileIDs of the page `t`'s children, in draw order."""
    return re.findall(r"fileID: (-?\d+)", re.search(r"^  m_Children:\n((?:  - .*\n)*)", A.doc_of(view, V(f"{t}#rt"))[1],
                                                    re.M).group(1))


VEIL_ALPHA = 0.5     # a full-page image at least this opaque hides the room


def veil_of(view, rt):
    """(name, reason) for a page child: the reason is set when the child covers the whole page with an Image at least
    VEIL_ALPHA opaque, or draws the window's sea lines; empty otherwise."""
    _, body = A.doc_of(view, rt)
    go = re.search(r"^  m_GameObject: \{fileID: (-?\d+)\}", body, re.M).group(1)
    _, gdoc = A.doc_of(view, go)
    name = re.search(r"^  m_Name: (.*)$", gdoc, re.M).group(1)
    full = "  m_AnchorMin: {x: 0, y: 0}\n" in body and "  m_AnchorMax: {x: 1, y: 1}\n" in body
    for comp in re.findall(r"^  - component: \{fileID: (-?\d+)\}", gdoc, re.M):
        _, cdoc = A.doc_of(view, comp)
        if not cdoc or f"guid: {IMG}" not in cdoc:
            continue
        if f"guid: {M.SEA_WINDOW_MAT}" in cdoc:
            return name, "sea"
        a = re.search(r"^  m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: ([^}]+)\}", cdoc, re.M)
        if full and a and float(a.group(1)) >= VEIL_ALPHA:
            return name, "veil"
    return name, ""


PILOT_CELL_FIELDS = dict(CHIP_FIELDS, line=TMP, image=IMG)      # a crew cell needs its callsign line and its close-up
PILOTS_FIELDS = dict(emptyGroup=225, countText=TMP, restGroup=225, pickUpButton=S["button"], glass=S["glass"],
                     lastCallsignText=TMP, lastNameText=TMP, heldGroup=225, crewGroup=225, putDownButton=S["button"],
                     fileGroup=225, filePicture=IMG, fileKickerText=TMP, fileNameText=TMP, fileSpeciesText=TMP,
                     fileFactionText=TMP, fileSightCaptionText=TMP, fileSightText=TMP, fileStoryCaptionText=TMP,
                     fileStoryText=TMP, fileCountText=TMP, backButton=S["button"], previousButton=S["button"],
                     nextButton=S["button"], profileButton=S["button"], crewPreviousButton=S["button"],
                     crewNextButton=S["button"], crewPageText=TMP)


def rect_xy(view, fid, field):
    m = re.search(r"^  " + field + r": \{x: (-?[\d.e-]+), y: (-?[\d.e-]+)\}", A.doc_of(view, fid)[1], re.M)
    return float(m.group(1)), float(m.group(2))


def validate_pilots(view, V):
    """The PILOTS tab: one wired cell a callsign, laid out clear of the friends orb and inside the page, every word
    authored and naming only tokens ArkPilotsPage fills."""
    _, page = A.doc_of(view, V("Pilots#logic"))
    for field, want in PILOTS_FIELDS.items():
        C.wired(view, page, field, want, "ArkPilotsPage")
    assert f"guid: {SCENE_CATALOG}" in page, "ArkPilotsPage reads no pilot scene catalog"
    cells = listed(page, "cells")
    assert len(cells) == PILOT_CELLS and all(i != "0" and A.kind_of(view, i)[1] == S["chip"] for i in cells), \
        f"ArkPilotsPage.cells is not {PILOT_CELLS} wired SquadPickChips (one page of the crew)"
    assert len(set(cells)) == len(cells), "ArkPilotsPage.cells names a cell twice"
    sights = listed(page, "sightLines")
    assert sights == [str(V(f"Pilots/Cell{i}/Sight#tmp")) for i in range(PILOT_CELLS)], \
        "ArkPilotsPage.sightLines is not each crew cell's own Sight line, in cell order"
    for i in cells:
        for field, want in PILOT_CELL_FIELDS.items():
            C.wired(view, A.doc_of(view, i)[1], field, want, "a crew cell")
    # Each line names only the tokens the page fills in THAT line. Read from what was written, not from PILOT_LINES,
    # and before the next rule, so a planted token is caught by this one.
    written = re.findall(r"^  (\w+Template): (.*)$", page, re.M)
    assert {field for field, _ in written} == set(PILOT_TOKENS), \
        "ArkPilotsPage's lines in the prefab are not the ones its code fills"
    for field, value in written:
        for token in re.findall(r"\{(\w+)\}", value):
            assert token in PILOT_TOKENS[field], \
                f"ArkPilotsPage.{field} names {{{token}}}, which the page does not fill there"
    for field, words in PILOT_LINES:
        assert yfield(field, words) in page, f"ArkPilotsPage.{field} is not the authored line"
    for i in range(PILOT_CELLS):
        rt = V(f"Pilots/Cell{i}#rt")
        assert rect_xy(view, rt, "m_AnchorMin") == (0, 1) and rect_xy(view, rt, "m_Pivot") == (0, 1), \
            f"crew cell {i} is not laid out from the glass's top left"
        (x, y), (w, h) = rect_xy(view, rt, "m_AnchoredPosition"), rect_xy(view, rt, "m_SizeDelta")
        assert x >= 0 and x + w <= GLASS_W and -y >= SCREEN_HEAD and -y + h <= FOOT_Y, \
            f"crew cell {i} runs off the PDA's glass (over its header or its foot)"
        assert (x, -y) == pilot_cell_rect(i) and (w, h) == (PILOT_W, PILOT_H), f"crew cell {i} is off the grid"
        name_w = rect_xy(view, V(f"Pilots/Cell{i}/Label#rt"), "m_SizeDelta")[0]
        assert K.label_width(WIDEST_NAME, PILOT_NAME_ROLE) * K.FIT_MIN_SCALE <= name_w <= PILOT_W, \
            f"crew cell {i}'s name row ({name_w:g}) does not hold the widest name a pilot can have"
    assert PILOT_FADE_Y <= PILOT_LINE_Y and PILOT_LINE_Y + PILOT_LINE_H <= PILOT_NAME_Y \
        and PILOT_NAME_Y + PILOT_NAME_H <= PILOT_SIGHT_Y and PILOT_SIGHT_Y + PILOT_SIGHT_H + PILOT_PAD // 2 <= PILOT_H, \
        "a crew cell's callsign, name and sight overlap, leave the fade or run off the card"
    for w in callsign_words():
        assert K.label_width(w, PILOT_LINE_ROLE) <= PILOT_W - 2 * PILOT_PAD, f"the callsign {w} does not fit its card"
    assert K.line_height(PILOT_SIGHT_ROLE) * PILOT_SIGHT_LINES <= PILOT_SIGHT_H, "a crew cell's sight rows are too short"
    # Every callsign's sight, as the cell words it, wraps into the rows it has.
    words_w = PILOT_W - 2 * PILOT_PAD
    for brief in callsign_briefs():
        said = dict(PILOT_LINES)["sightTemplate"].replace("{brief}", brief)
        lines, cur = 1, ""
        for word in said.split():
            nxt = f"{cur} {word}".strip()
            if cur and K.label_width(nxt, PILOT_SIGHT_ROLE) > words_w:
                lines, cur = lines + 1, word
            else:
                cur = nxt
        assert lines <= PILOT_SIGHT_LINES, f"a crew cell's sight needs more than {PILOT_SIGHT_LINES} lines: {said}"
    assert K.line_height(PILOT_NAME_ROLE) <= PILOT_NAME_H and K.line_height(PILOT_LINE_ROLE) <= PILOT_LINE_H + 0.5, \
        "a crew cell's rows are shorter than their text"
    # The held glass is anchored to the held render's glass, so the words stay on it however the picture stretches.
    srt = V("Pilots/Held/Screen#rt")
    assert (rect_xy(view, srt, "m_AnchorMin"), rect_xy(view, srt, "m_AnchorMax")) == \
        (frac(GLASS_X, GLASS_Y + GLASS_H), frac(GLASS_X + GLASS_W, GLASS_Y)) and \
        rect_xy(view, srt, "m_SizeDelta") == (0, 0), "the PDA's screen is not anchored to the held render's glass"
    # Lying down, the picture is drawn through the rest render's glass corners.
    _, g = A.doc_of(view, V("Pilots/Rest/Glass#glass"))
    corners = [tuple(float(v) for v in m) for m in re.findall(r"^  - \{x: ([\d.]+), y: ([\d.]+)\}", g, re.M)]
    assert corners == [(round(x / 1920, 5), round(y / 1080, 5)) for x, y in PDA_REST_CORNERS], \
        "the PDA's glass on the bench is not drawn through the rest render's corners"
    last_x = LAST_X
    assert last_x >= PDA_REST_CORNERS[2][0] + 40, "the last pilot read and PICK UP stand over the PDA lying on the bench"


def validate_tabs(view, V):
    """The Ark's tabs: each a KitTextTab over a CanvasGroup page; SQUADS, PILOTS and ARTIFACTS driven by their pages;
    DECOR locked."""
    _, tabs = A.doc_of(view, V("root#tabs"))
    assert tabs and S["tabs"] in tabs, "ArkView's root carries no ArkTabsView"
    entries = re.findall(r"  - button: \{fileID: (-?\d+)\}\n    page: \{fileID: (-?\d+)\}\n"
                         r"    pageLogic: \{fileID: (-?\d+)\}\n    availability: \{fileID: (-?\d+)\}\n", tabs)
    assert len(entries) == len(TABS), f"the Ark has {len(entries)} tabs, not {len(TABS)} ({', '.join(TABS)})"
    # The page with no room behind it (DECOR) draws the window backdrop: the veil, then the sea lines, under everything
    # else. Every other page shows its room of the Ark (ElementalConverterView's picture) and must not hide it: no veil and
    # no sea under any name (Shombith 2026-11-12: "why are the old UI images on top of our newly created Ark").
    for t in TABS:
        kids = page_children(view, V, t)
        if t in VEILED:
            assert kids[:2] == [str(V(f"{t}/Backdrop#rt")), str(V(f"{t}/Sea#rt"))], \
                f"the {t} tab must open on the veil and the sea lines (\"Ark no sea line\")"
            assert f"guid: {M.SEA_WINDOW_MAT}" in A.doc_of(view, V(f"{t}/Sea#img"))[1], f"the {t} tab's sea is not the window sea"
            continue
        hiding = [name for name, why in (veil_of(view, rt) for rt in kids) if why]
        assert not hiding, f"the {t} tab hides its room of the Ark behind {', '.join(hiding)} (a veil or the sea lines)"
    for t, (button, page, logic, gate) in zip(TABS, entries):
        assert A.kind_of(view, button)[1] == S["text_tab"], f"the {t} tab's button is not a KitTextTab"
        assert A.kind_of(view, page)[0] == 225, f"the {t} tab's page is not a CanvasGroup"
        if t == "Squads":
            assert logic != "0" and A.kind_of(view, logic)[1] == S["squads"], "the Squads tab is not driven by its ArkSquadsScreen"
        if t in LOCKED_ROOMS:
            assert logic != "0" and A.kind_of(view, logic)[1] == S["locked"], f"the {t} tab is not a locked room (ArkLockedRoom)"
            _, lr = A.doc_of(view, logic)
            assert f"  room: {LOCKED_ROOMS[t][0]}\n" in lr, f"the {t} locked room shows the wrong room of the Ark"
            _, line = A.doc_of(view, V(f"{t}/Locked/Line#tmp"))
            assert LOCKED_ROOMS[t][1] in line, f"the {t} locked room lost its line"
        elif t == "Artifacts":
            assert logic != "0" and A.kind_of(view, logic)[1] == S["artifacts"], "the Artifacts tab is not driven by its ArkArtifactsPage"
        if t == "Pilots":
            assert logic != "0" and A.kind_of(view, logic)[1] == S["pilots"], \
                "the Pilots tab is not driven by its ArkPilotsPage"
        if t in LOCKED_TABS:
            assert gate != "0", f"the {t} tab has no MenuAvailabilityView: it would open"
            _, g = A.doc_of(view, gate)
            assert S["availability"] in g and "  availability: 1\n" in g, f"the {t} tab is not Locked"
        else:
            assert gate == "0", f"the {t} tab is gated"
    validate_pilots(view, V)
    if "Artifacts" not in LOCKED_ROOMS:
        validate_artifacts(view, V)
    _, page = A.doc_of(view, V("Squads#logic"))
    for field, want in SQUADS_FIELDS.items():
        C.wired(view, page, field, want, "ArkSquadsScreen")
    assert f"guid: {VESSEL_LIST}" in page, "ArkSquadsScreen reads no vessel list"

def fill_of(view, fid):
    """(type, method, origin) of an Image."""
    _, body = A.doc_of(view, fid)
    return tuple(int(re.search(r"^  " + f + r": (\d+)$", body, re.M).group(1)) for f in ("m_Type", "m_FillMethod", "m_FillOrigin"))


def validate_artifacts(view, V):
    """The ARTIFACTS tab as Rev 140 A draws it: a spot over every kind's pedestal (anchored to its place in the picture)
    and every alcove, every catalog kind on a pedestal, the spotlight, the leader, the words with their fixed tracks, the
    feed, every field wired; every word authored and naming only tokens the page fills; and no card or panel behind the
    words (the boards' whole point)."""
    _, art = A.doc_of(view, V("Artifacts#logic"))
    for field, want in ART_FIELDS.items():
        C.wired(view, art, field, want, "ArkArtifactsPage")
    for field in RETIRED_ART_FIELDS:
        assert not re.search(r"^  " + field + ":", art, re.M), f"ArkArtifactsPage.{field} is back (a retired cut)"
    assert f"guid: {PILOT_CATALOG}" in art, "ArkArtifactsPage reads no pilot catalog"
    spots = listed(art, "spots")
    want_spots = len(ART_SPOTS) + len(ALCOVES)
    assert len(spots) == want_spots and all(i != "0" and A.kind_of(view, i)[1] == S["spot"] for i in spots), \
        f"ArkArtifactsPage.spots is not {want_spots} wired ArtifactSpots"
    kinds = []
    for i, fid in enumerate(spots):
        _, sd = A.doc_of(view, fid)
        for field, want in SPOT_FIELDS.items():
            C.wired(view, sd, field, want, "an artifact spot")
        kinds.append(re.search(r"^  kindId: (.*)$", sd, re.M).group(1).strip())
        rt = re.search(r"^  m_GameObject: \{fileID: (-?\d+)\}", sd, re.M).group(1)
        rtd = next(A.doc_of(view, c)[1] for c in re.findall(r"^  - component: \{fileID: (-?\d+)\}", A.doc_of(view, rt)[1], re.M)
                   if A.kind_of(view, c)[0] == 224)
        x, y = (ART_SPOTS[i][1:3] if i < len(ART_SPOTS) else ALCOVES[i - len(ART_SPOTS)])
        ax, ay = at_picture(x, y)
        assert f"  m_AnchorMin: {{x: {K.f32(ax)}, y: {K.f32(ay)}}}\n" in rtd, \
            f"spot {i} is not anchored on its place in the picture: it would not sit over its artifact"
    assert kinds == [f"artifact.{k[0]}" for k in ART_SPOTS] + [""] * len(ALCOVES), \
        "the pedestals are not Javelin, Hydra, Aftershock, Aegis then the alcoves, or a kind sits on two pedestals"
    catalog_kinds = set()
    for name in os.listdir(os.path.join(REPO, "Assets/_SO_Assets/Pilots/Artifacts")):
        if name.endswith(".asset"):
            m = re.search(r"^  id: (artifact\.\w+)$", open(os.path.join(REPO, "Assets/_SO_Assets/Pilots/Artifacts", name),
                                                         encoding="utf-8").read(), re.M)
            if m:
                catalog_kinds.add(m.group(1))
    assert catalog_kinds == {k for k in kinds if k}, \
        f"every artifact kind needs its pedestal in the room (catalog {sorted(catalog_kinds)}, pedestals {sorted(k for k in kinds if k)})"
    _, sl = A.doc_of(view, V("Artifacts/Spotlight#img"))
    assert f"guid: {SPOTLIGHT_SPRITE}" in sl, "the spotlight is not the dark field with a clear hole"
    rows = re.findall(r"^  - flower: \{fileID: (-?\d+)\}\n    labelText: \{fileID: (-?\d+)\}\n    valueText: \{fileID: (-?\d+)\}\n",
                      art, re.M)
    assert len(rows) == 3, f"ArkArtifactsPage.fixedRows has {len(rows)} rows, not the three tracks it was rolled with"
    for ids in rows:
        for (field, want), fid in zip(FIXED_ROW_FIELDS.items(), ids):
            assert fid != "0" and A.kind_of(view, fid)[1] == want, f"a fixed row's {field} is not wired"
    icons = listed(art, "crystalIcons")
    assert len(icons) == CRYSTAL_ICONS and all(i != "0" and A.kind_of(view, i)[0] == 114 and A.kind_of(view, i)[1] == IMG
                                               for i in icons), f"ArkArtifactsPage.crystalIcons is not {CRYSTAL_ICONS} Images"
    m = re.search(r"^  crystalSprites:\n((?:  - .*\n)*)", art, re.M)
    assert m and m.group(1) == "".join(f"  - {K.sprite_ref(g)}\n" for g in CRYSTAL_BY_VALUE), \
        "ArkArtifactsPage.crystalSprites is not None, Charge, Mass, Space, Time, Omni"
    for key in ("Artifacts/Detail/Feed/Band/Now", "Artifacts/Detail/Feed/Band/Next"):
        assert fill_of(view, V(f"{key}#img"))[:2] == (3, 0), f"{key} is not a horizontal fill"
    # Every word: authored, and naming only the tokens the page fills there.
    written = dict(re.findall(r"^  (\w+(?:Template|Word)|trail(?:Hoard|Artifact|Feed)): (.*)$", art, re.M))
    assert set(written) == {f for f, _ in artifact_words()}, "ArkArtifactsPage's words in the prefab are not the authored set"
    for field, value in written.items():
        assert value.strip(), f"ArkArtifactsPage.{field} is blank: the line would show nothing"
        for token in re.findall(r"\{(\w+)\}", value):
            assert token in ART_TOKENS.get(field, ()), f"ArkArtifactsPage.{field} names {{{token}}}, which the page does not fill there"
    # No card or panel behind the words (the cards Shombith turned down): nothing on the page wears a panel's sliver.
    panel = {K.kit_sprite(f"kit_sliver14_{p}") for p in ("fill", "line1", "line2")}
    for name, cdoc in page_images(view, V("Artifacts#rt")):
        assert not any(f"guid: {g}" in cdoc for g in panel), f"the Artifacts tab draws a card again ({name})"


def page_images(view, rt):
    """(GameObject name, Image document) for every Image under the RectTransform `rt`, depth first."""
    _, body = A.doc_of(view, rt)
    go = re.search(r"^  m_GameObject: \{fileID: (-?\d+)\}", body, re.M).group(1)
    _, gdoc = A.doc_of(view, go)
    name = re.search(r"^  m_Name: (.*)$", gdoc, re.M).group(1)
    for comp in re.findall(r"^  - component: \{fileID: (-?\d+)\}", gdoc, re.M):
        _, cdoc = A.doc_of(view, comp)
        if cdoc and f"guid: {IMG}" in cdoc:
            yield name, cdoc
    kids = re.search(r"^  m_Children:\n((?:  - .*\n)*)", body, re.M)
    for kid in re.findall(r"fileID: (-?\d+)", kids.group(1) if kids else ""):
        yield from page_images(view, kid)

def drift(files):
    return [p for p, t in files.items()
            if not os.path.exists(os.path.join(REPO, p)) or open(os.path.join(REPO, p), encoding="utf-8").read() != t]


def recipe_card_plant(view):
    """The view with a RectTransform document under the retired Recipe card's fileID (the self-test's plant)."""
    fid = str(K.FileIds(VIEW)("Recipe#rt"))
    return view + f"--- !u!224 &{fid}\nRectTransform:\n  m_ObjectHideFlags: 0\n"


def veil_plant(view, key):
    """The view with node `key` (a shade) stretched over its whole page at 95 % (a veil by another name: a plant)."""
    V = K.FileIds(VIEW)

    def patch(text_, fid, old, new):
        m = re.search(r"^--- !u!\d+ &" + str(fid) + r"\n.*?(?=^--- )", text_, re.M | re.S)
        assert old in m.group(0), f"veil_plant: {old!r} not in {key}"
        return text_[:m.start()] + m.group(0).replace(old, new, 1) + text_[m.end():]
    view = patch(view, V(f"{key}#rt"), "  m_AnchorMax: {x: 1, y: 0}\n", "  m_AnchorMax: {x: 1, y: 1}\n")
    return re.sub(r"(--- !u!114 &" + str(V(f"{key}#img")) + r"\n(?:(?!--- ).*\n)*?  m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: )[^}]+",
                  r"\g<1>0.95", view, count=1)


def unlogic_tab(view, index):
    """The view with tab `index`'s pageLogic cut (a negative control)."""
    n = [0]

    def cut(m):
        n[0] += 1
        return m.group(1) + ("{fileID: 0}" if n[0] - 1 == index else m.group(2))
    return re.sub(r"(  - button: \{fileID: -?\d+\}\n    page: \{fileID: -?\d+\}\n    pageLogic: )(\{fileID: -?\d+\})", cut, view)


def in_doc(view, fid, change):
    """The view with `change` applied to the one document `fid` (a negative control's plant)."""
    m = re.search(r"^--- !u!\d+ &" + str(fid) + r"\n.*?(?=^--- |\Z)", view, re.M | re.S)
    out = change(m.group(0))
    assert out != m.group(0), f"the control changed nothing in document {fid}"
    return view[:m.start()] + out + view[m.end():]


def self_test(files):
    def expect(label_, mutate, by=""):
        """`by`: words of the rule that must catch the control. Caught by a neighbouring rule is not caught."""
        bad = dict(files)
        mutate(bad)
        try:
            validate(bad)
        except AssertionError as e:
            if by not in str(e):
                print(f"  CAUGHT BY THE WRONG RULE: {label_} ({e}); expected the rule that says '{by}'")
                return False
            print(f"  caught: {label_} ({e})")
            return True
        print(f"  MISSED: {label_}")
        return False
    view = f"{OUT_DIR}/{VIEW}.prefab"
    mount = ArkMount()
    V = K.FileIds(VIEW)
    cases = [
        ("a balance with no count", lambda f: f.__setitem__(view, re.sub(r"(  countText: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view], count=1)), "the Space balance"),
        ("the recipe card back", lambda f: f.__setitem__(view, recipe_card_plant(f[view])), "card is back"),
        ("CONVERT moved off the foot line", lambda f: f.__setitem__(view, in_doc(f[view], V("Convert#rt"), lambda d: re.sub(
            r"(m_AnchoredPosition: \{x: )-?[\d.e-]+", r"\g<1>700", d, count=1))), "between Charge and Mass"),
        ("CONVERT unwired", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  convertButton: {{fileID: {mount.stub_fid('ConvertButton|root#button')}}}", "  convertButton: {fileID: 0}"))),
        ("the converter grown up under the nav again", lambda f: f.__setitem__(SCENE, re.sub(
            r"(--- !u!224 &" + IDS["rt"] + r"\n(?:(?!--- ).*\n)*?  m_SizeDelta: )\{x: 0, y: 0\}", r"\1{x: 0, y: 170.4}",
            f[SCENE], count=1))),
        ("the wrong crystal on a balance", lambda f: f.__setitem__(view, f[view].replace(CRYSTAL["Mass"], CRYSTAL["Time"], 1)), "wrong crystal"),
        ("the veil back over the Squads hangar", lambda f: f.__setitem__(view, view_text(VEILED | {"Squads"})),
         "hides its room"),
        ("the veil back over the Decor window room", lambda f: f.__setitem__(view, view_text(VEILED | {"Decor"})),
         "hides its room"),
        ("the Decor locked room showing the Artifacts room", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Decor#logic"), lambda d: d.replace("  room: 5\n", "  room: 3\n"))), "wrong room"),
        ("the Artifacts locked room without its line", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Locked/Line#tmp"), lambda d: d.replace(LOCKED_ROOMS["Artifacts"][1], "Soon"))),
         "lost its line"),
        ("the Squads screen with no vessel list", lambda f: f.__setitem__(view, f[view].replace(f"guid: {VESSEL_LIST}", f"guid: {PILOT_CATALOG}", 1)), "vessel list"),
        ("the veil back over the Artifacts room", lambda f: f.__setitem__(view, view_text(VEILED | {"Artifacts"}))),
        ("an opaque full-page image over the Artifacts room, under another name",
         lambda f: f.__setitem__(view, veil_plant(f[view], "Artifacts/ShadeFoot"))),
    ]
    artifact_cases = [
        ("FEED unwired", lambda f: f.__setitem__(view, re.sub(
            r"(  feedButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view], count=1)), "feedButton is not wired"),
        ("a pedestal's light unwired", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Room/Spot1#spot"), lambda d: re.sub(r"(  lightGroup: )\{fileID: -?\d+\}", r"\1{fileID: 0}", d))),
         "lightGroup is not wired"),
        ("the Hydra's pedestal moved off the Hydra", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Room/Spot1#rt"), lambda d: re.sub(r"(  m_AnchorMin: \{x: )[-0-9.e]+", r"\g<1>0.9", d))),
         "not anchored on its place"),
        ("the Aegis's pedestal holding the Hydra", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Room/Spot3#spot"), lambda d: d.replace("  kindId: artifact.aegis\n", "  kindId: artifact.hydra\n"))),
         "a kind sits on two pedestals"),
        ("the spotlight a plain dark sheet", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Spotlight#img"), lambda d: d.replace(SPOTLIGHT_SPRITE, K.kit_sprite("kit_ring_fill")))),
         "clear hole"),
        ("a glass card behind the artifact's words", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts/Leader/Up#img"), lambda d: re.sub(r"(  m_Sprite: )\{fileID: 0\}",
                                                                    r"\1{fileID: 21300000, guid: " + K.kit_sprite("kit_sliver14_fill") + ", type: 3}", d))),
         "draws a card again"),
        ("the medallion rail back", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts#logic"), lambda d: d.replace("  spots:\n", "  medallions: []\n  spots:\n"))),
         "a retired cut"),
        ("an artifact line naming a token the page does not fill", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts#logic"), lambda d: d.replace(yfield("omniTemplate", "Feed {count} Omni"),
                                                                yfield("omniTemplate", "Feed {count} {element}")))),
         "which the page does not fill there"),
        ("an artifact line blanked", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts#logic"), lambda d: d.replace(yfield("goneWord", "That artifact is no longer in your hoard."),
                                                                "  goneWord: \n"))), "is blank"),
        ("the first cut's track rows back", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Artifacts#logic"), lambda d: d.replace("  spots:\n", "  rows: []\n  spots:\n"))),
         "a retired cut"),
    ]
    if "Artifacts" not in LOCKED_ROOMS:
        cases += artifact_cases
    cases += [
        ("the Artifacts tab with no page logic", lambda f: f.__setitem__(view, unlogic_tab(f[view], TABS.index("Artifacts")))),
        ("the Ark's arkTabs unwired", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  arkTabs: {{fileID: {mount.stub_fid('root#tabs')}}}", "  arkTabs: {fileID: 0}"))),
        ("the Pilots tab with no page logic", lambda f: f.__setitem__(view, unlogic_tab(f[view], TABS.index("Pilots")))),
        ("the Pilots tab reading no scene catalog", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(f"guid: {SCENE_CATALOG}", f"guid: {PILOT_CATALOG}")))),
        ("a page of the crew one cell short", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(f"  - {{fileID: {V('Pilots/Cell17#chip')}}}\n", "")))),
        ("a crew cell with no sight line", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(f"  - {{fileID: {V('Pilots/Cell5/Sight#tmp')}}}\n", "")))),
        ("a crew cell with no close-up", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots/Cell3#chip"), lambda d: re.sub(r"(  image: )\{fileID: -?\d+\}", r"\1{fileID: 0}", d)))),
        ("a crew cell off the PDA's glass", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots/Cell17#rt"), lambda d: re.sub(
                r"  m_AnchoredPosition: \{x: [\d.]+, y: ", f"  m_AnchoredPosition: {{x: {GLASS_W - 40}, y: ", d))),
         "runs off the PDA's glass"),
        ("a crew cell too narrow for the widest name", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots/Cell7/Label#rt"), lambda d: d.replace(
                f"  m_SizeDelta: {{x: {PILOT_W - 2 * PILOT_NAME_PAD}, y: ", "  m_SizeDelta: {x: 100, y: "))),
         "does not hold the widest name"),
        ("the veil back over the Pilots bench", lambda f: f.__setitem__(view, view_text(VEILED | {"Pilots"})),
         "hides its room"),
        ("the PDA's screen off its glass", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots/Held/Screen#rt"), lambda d: re.sub(r"  m_AnchorMin: \{x: [\d.]+", "  m_AnchorMin: {x: 0", d))),
         "not anchored to the held render's glass"),
        ("the glass drawn off the bench's corners", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots/Rest/Glass#glass"), lambda d: d.replace(f"{{x: {round(PDA_REST_CORNERS[0][0] / 1920, 5)},", "{x: 0.1,"))),
         "not drawn through the rest render's corners"),
        ("PICK UP unwired", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: re.sub(r"(  pickUpButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", d)))),
        ("a file template naming a token the page does not fill", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(yfield("fileStoryTemplate", "{backstory}"),
                                                             yfield("fileStoryTemplate", "{relic}")))),
         "which the page does not fill there"),
        ("a crew line naming a token the page does not fill", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(yfield("lineTemplate", "{callsign}"),
                                                             yfield("lineTemplate", "{homeworld}")))),
         "which the page does not fill there"),
        ("a crew line naming the count's token", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(yfield("nameTemplate", "{name}"),
                                                             yfield("nameTemplate", "{count}")))),
         "which the page does not fill there"),
        ("a crew line changed from its authored words", lambda f: f.__setitem__(view, in_doc(
            f[view], V("Pilots#logic"), lambda d: d.replace(yfield("lineTemplate", "{callsign}"),
                                                             yfield("lineTemplate", "{given}")))),
         "is not the authored line"),
    ]
    ok = all([expect(*case) for case in cases])
    print("OK: every negative control fires" if ok else "FAIL: a negative control did not fire")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    files = outputs()
    validate(files)
    print("OK: ArkView and Menu_Main validate")
    if args.self_test:
        return 0 if self_test(files) else 1
    stale = drift(files)
    if args.check:
        for p in stale:
            print(f"DRIFT: {p}")
        print("OK: no drift" if not stale else f"FAIL: {len(stale)} file(s) drifted")
        return 1 if stale else 0
    for path in stale:
        full = os.path.join(REPO, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(files[path])
        print(f"wrote {path}")
    if not stale:
        print("no files written (already current)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
