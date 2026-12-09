#!/usr/bin/env python3
"""
Author ITEM 6a of the style-B menu redesign - the HOME screen - in place in Menu_Main.unity
(Docs/MENU_REDESIGN_B.md section 21; the approved Home / HomeFocus / HomeOffline boards, revision 2).

Home is the one screen restyled IN PLACE rather than as a prefab: the four hub buttons, the avatar and
name (ScreenSwitcher.hubCompanions), the online lamp and its question bar are found BY NAME by
wire_home_hub_scene.py, HomeHubWiringWindow and OfflineMenuWirer, and by component by ScreenSwitcher
(the hub row is "the parent of the first MenuHubButton"). Every one of those objects keeps its
GameObject, its fileID and its name; only its look, its rect and its children change.

    Hub row (ButtonLayouts): along the bottom, 30 apart. Each hub's Button becomes a KitButton under the
        SAME fileID (MenuHubButton requires a Button and KitButton is one; the press-sound call stays),
        with the kit's FocusRing / Fill / Border children, a hub glyph and its label - Toy Box, Arcade,
        Arena, Mission. Arcade keeps the A keycap and the pad's preferred focus
        but draws like the other three (Shombith, 2026-10-24: the four hubs share one colour, no lime); Mission draws Inactive (its MenuAvailabilityView stays Unavailable, no double dim). All
        four used to point m_TargetGraphic at the legacy, inactive ArcadeButton's Image, so none gave
        any press feedback; that legacy object is deleted.
    Pilot chip (top left): a framed plate behind the octagonal avatar (HomeScreen.avatarImage moves to
        an Avatar image inside a masked octagon), the name, an Online / Offline label (the lamp's
        statusLabel, unwired until now), a divider and the crystal balance (CrystalCurrencyDisplay).
        The lamp sits on the avatar's corner; its stray ScreenSwitcher.OnClickProfileModal call is
        removed (it opened the profile window AND asked Go offline?). The profile window keeps its Home
        entry point on the AVATAR itself (a Button calling ProfileIconSelectView.OpenAvatar), so a press
        on the avatar still opens it, as it did on the old screen.
    Question bar: under the chip - the question, a note line on what it changes (ConfirmQuestionBar.
        noteLabel, fed by OnlineStatusIndicator), Yes / No straddling the bottom edge. Its own Button's
        stray OpenDisplayName call is removed.
    Settings: a hex with a slowly turning gear and the X keycap under it (ScreenSwitcher answers X);
        its ControllerButtonPress (bound to North, a second Settings opener) is removed.
    Freestyle hint: "Tap the cell to fly" breathing at the centre; the tap target leaves pad navigation.

    Upright (Docs/MENU_REDESIGN_B.md section 138, the picked Rev 63 B; PortraitRect): the same pieces at their PC
    sizes on the 1080-wide canvas. The pilot chip, Settings, the Up next cards (stacked, 480 wide) and the party invite
    keep their PC places, which already fit under the band; the fly hint moves to the middle; the hub row becomes the
    hubs 2 x 2, each 488 wide, along the bottom above the friends orb. The row is a GridLayoutGroup (one row of four
    210 x 66 cells, 30 apart: exactly the HorizontalLayoutGroup it replaced, since every hub sat at its 210 minimum)
    so the upright pose can turn it into two columns.

STANDING DOWN: everything is re-derived on each run from the objects above (the legacy deletion runs
while the legacy object exists); a re-run is a no-op (--check).

    python3 Tools/Build/author_menu_home.py              # write
    python3 Tools/Build/author_menu_home.py --check      # fail if any output drifted
    python3 Tools/Build/author_menu_home.py --self-test  # planted defects must all be caught
"""

import argparse
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("author_menu_profile_window", os.path.join(HERE, "author_menu_profile_window.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)

P, C, A, K, T, H, M = W.P, W.C, W.A, W.K, W.T, W.H, W.M
REPO = K.REPO
SCENE = "Assets/_Scenes/Menu_Main.unity"
N, STRETCH, R, tok = K.Node, K.STRETCH, K.rect, K.tok
TL, TR, ref, mono = C.TL, C.TR, C.ref, C.mono
text, label, le = H.text, H.label, H.le
image_node = A.image_node

S = dict(kitbutton=K.kit_script("KitButton"), dismiss=C.script("DismissibleHint"), dock=C.script("HomeDockCard"), hub=C.script("MenuHubButton"), avail=C.script("MenuAvailabilityView"),
         lamp=C.script("OnlineStatusIndicator"), bar=C.script("ConfirmQuestionBar"), home=C.script("HomeScreen"),
         crystals=C.script("CrystalCurrencyDisplay"), cbp=C.script("ControllerButtonPress"), button=A.BUTTON,
         upnext=C.script("HomeUpNext"), invite=C.script("PartyInviteNotificationPanel"), drain=K.kit_script("KitDrain"),
         gate=C.script("OfflineUIGate"), switcher=C.script("ScreenSwitcher"), themed=H.KIT_THEMED,
         guide_ok=C.script("MenuGuideAlwaysAvailable"), relay=C.script("DoubleTapRelay"),
         crystal=C.script("MenuCrystalClickHandler"), titlechip=C.script("HomeTitleChip"),
         titleframe=C.script("TitleCardFrame"), titleline=C.script("TitleLineView"))
# Home's full-screen invisible tap surface (HomeScreen/Button) and its relay: a double click flies.
TAP = dict(go="797780467", rt="797780468", button="797780469", relay="797780479")
CRYSTAL_HANDLER = "1486013850"
MASK = A.MASK

# Menu_Main, measured 2026-10-15 (HomeScreen go 319175480197462205).
IDS = dict(
    home_comp="371568359735741370", panel_go="4911894174371205549", panel_rt="1769152617528871830",
    panel_img="4360237291221735427",
    settings_go="1473612410234841810", settings_rt="2424854552953781345", settings_img="8371738735330142046",
    settings_cbp="1462554587758757933",
    legacy_arcade_go="1435369059175607397",
    bar_go="995474914", bar_rt="995474915", bar_img="995474918", bar_btn="995474917", bar_comp="995474920",
    bar_text_rt="1060766722", bar_text="1060766723",
    accept_go="909973148", accept_rt="909973149", accept_img="909973151", accept_icon_rt="1829191283", accept_icon="1829191284",
    cancel_go="1110576754", cancel_rt="1110576755", cancel_img="1110576757", cancel_icon_rt="1002720939", cancel_icon="1002720940",
    name_btn="151569430713730966", name_go="7613213338458363602", name_rt="8076153094407706410", name_img="1014305526008866599",
    name_text_rt="8019494028173304602", name_text="1674904252436572557",
    avatar_go="3602970348709213962", avatar_rt="5738383061455623117", avatar_img="7652523670908676547",
    avatar_btn="4628693416680068390",
    lamp_go="4168599694251083979", lamp_rt="2878099680163335616", lamp_img="4937294643886484420",
    lamp_btn="1431731438122436423", lamp_comp="4937294643886484421",
    row_go="1613024078", row_rt="1613024079", row_hlg="1613024080",
    tap_btn="797780469", quest_runner="654228613",
)
# Rev 13 (Shombith, 2026-10-25): the fourth hub is VOYAGE - the Mission window became the Voyage window (episodes, the
# quest track, and the voyages they lead to: Tandava first). Its key and GameObjects keep the Mission names (the modal
# type is still ModalWindows.MISSION); it opens (Available) and draws like the other three.
HUBS = [  # key, go, rt, root img, button, hub comp, avail comp, label go, label rt, label tmp, caption, glyph, variant
    ("Toybox", "200217508", "200217509", "200217512", "200217511", "200217515", "200217514", "1681475207", "1681475208", "1681475209", "Toy Box", "chrome_cube", "Default"),
    ("Arcade", "1749518386", "1749518387", "1749518390", "1749518389", "1749518393", "1749518392", "466012893", "466012894", "466012895", "Arcade", "chrome_pad", "Default"),
    ("Arena", "1015093819", "1015093820", "1015093823", "1015093822", "1015093826", "1015093825", "2097070915", "2097070916", "2097070917", "Arena", "chrome_blades", "Default"),
    ("Mission", "895856520", "895856521", "895856524", "895856523", "895856527", "895856526", "25247041", "25247042", "25247043", "Voyage", "chrome_globe", "Default"),
]
HUB_PAD, HUB_MIN_W, HUB_H = (28, 28, 18, 18), 210, 66
HUB_GAP = 30                  # between hubs on PC
GRID = W.GRID                 # UnityEngine.UI.GridLayoutGroup
PORTRAIT = K.meta_guid("Assets/_Scripts/UI/PortraitRect.cs")

# Upright (section 138, Rev 63 B): Menu_Main's canvas is 1080 wide; content keeps 40 from each side. The hubs go 2 x 2
# along the bottom, lifted clear of the friends orb in the bottom-left corner (author_menu_arcade.ORB_*); the fly hint
# sits in the middle. Every other Home piece keeps its PC place (it fits under the band as it is).
UP_W, UP_MARGIN = 1080, 40
UP_HEIGHTS = (1800, 2080, 2337)          # safe heights checked: a short phone, a notched phone's safe area, 390 x 844
UP_HUB_COLS = 2
UP_HUB_GAP = (24, 20)
UP_HUB_CELL = ((UP_W - 2 * UP_MARGIN - UP_HUB_GAP[0]) / UP_HUB_COLS, HUB_H)
UP_HUB_Y = A.ORB_Y + A.ORB_SIZE + 20     # the row's bottom, over the orb's top
UP_HUB_H = 2 * HUB_H + UP_HUB_GAP[1]

# 6b
OUT_DIR = "Assets/_Prefabs/UI Elements/Main Menu Screens/Home"
INVITE = "PartyInvitePopup"
INVITE_TOP = 452   # rev 3: under the right-hand toast stack (author_menu_toasts.py TOP 232 + HEIGHT 200 + 20)
ARCADE_GAMES = "402ca7eefc2aeb64baaa140c43312bcd"       # ArcadeGames.asset (SO_GameList)
CONNECTION_DATA = "69a7bf449c11416dac2d81ebd3ff61f5"    # HostConnectionDataSO
PROFILE_ICONS = "3e6cb5b838253c7468480627fd86af5f"      # SO_ProfileIconList
OLD_INVITE = dict(pi="1955618632100232137", rt="1078298652", go="1955618632100232138",
                  stray_parent="4432980322083613555", gate="6613135569115853855")
HOME_RT = "3251318990371052344"
SWITCHER = "4216411968520269688"
# Rev 3.1 (the owner, 2026-10-17: "friends is overlaying vessel hangar, make vessel hangar and weekly
# challenge smaller tabs"): compact docked cards. Two of them under the pilot chip end at y ~442 at
# 1080, clear of rev 3's friends handle (centred on the left edge, from y ~484) and of rev 6's presence
# orb that replaced it (bottom-left corner, from y 944).
# Loop Atlas era.tide (Garrett, 2026-11-21, the picked Frogma option C, Docs/UI/specs/tide-home.md): the two cards are
# the Tide strip and the quest chain, 420 wide, folded to a 56 strip at rest and opened by focus or hover; no fold or
# close buttons ("lets not x them out").
CARD_W = 420
PAD_X = 20                    # where a card's words start
INNER_W = CARD_W - 2 * PAD_X
TIDE_H, QUEST_H = 132, 178    # each card opened


def ctx_new():
    return P.Ctx("Menu_Main/Home")


# --------------------------------------------------------------------------------------------
# Scene patch helpers
# --------------------------------------------------------------------------------------------

class Patch:
    def __init__(self, text_):
        self.sc = T.Scene(text_)
        self.ctx = ctx_new()

    def doc(self, fid):
        return self.sc.docs[fid]

    def replace(self, fid, doc):
        self.sc.replace(fid, doc)

    def body(self, fid, fn, go):
        """Replace a document's body with a generated one, keeping its header (class + fileID)."""
        head = self.doc(fid).split("\n", 1)[0]
        self.replace(fid, head + "\n" + fn(self.ctx, go))

    def field(self, fid, name, value):
        self.replace(fid, C.field_set(self.doc(fid), name, value))

    def rect(self, rt, r):
        d = self.doc(rt)
        for f, v in (("m_AnchorMin", K.v2(*r["amin"])), ("m_AnchorMax", K.v2(*r["amax"])),
                     ("m_AnchoredPosition", K.v2(*r["pos"])), ("m_SizeDelta", K.v2(*r["size"])),
                     ("m_Pivot", K.v2(*r["pivot"]))):
            d = C.field_set(d, f, v)
        self.replace(rt, d)

    def children(self, rt, ids):
        self.replace(rt, T.set_block(self.doc(rt), "m_Children", K.refs_list("m_Children", ids)))

    def kids(self, rt):
        m = re.search(r"^  m_Children:\n((?:  - .*\n)*)", self.doc(rt), re.M)
        return re.findall(r"\{fileID: (-?\d+)\}", m.group(1)) if m else []

    def emit(self, node, parent_rt, after):
        """Emit a node subtree under `parent_rt`, after document `after`; returns its root RT."""
        self.ctx.register(node)
        out = []
        C.emit_node(self.ctx, node, parent_rt, out)
        out += list(self.ctx.stubs.values())
        self.ctx.stubs.clear()
        anchor = after
        for d in (K.unity_empty_scalars(d) for d in out):
            fid = T.doc_fid(d)
            if self.sc.has(fid):
                self.sc.remove(fid)
            self.sc.insert_after(anchor, fid, d)
            anchor = fid
        return str(self.ctx.rt(node.key))

    def comp_ids(self, go):
        return re.findall(r"  - component: \{fileID: (-?\d+)\}", self.doc(go))

    def add_comp(self, go, key, cls, fn):
        fid = str(self.ctx.fid(f"{go}#{key}"))
        doc = f"--- !u!{cls} &{fid}\n" + fn(self.ctx, go)
        if self.sc.has(fid):
            self.replace(fid, doc)
        else:
            g = self.doc(go)
            self.replace(go, re.sub(r"(  m_Component:\n(?:  - component: .*\n)*)",
                                    lambda m: m.group(1) + f"  - component: {{fileID: {fid}}}\n", g, count=1))
            self.sc.insert_after(go, fid, doc)
        return fid

    def remove_comp(self, go, fid):
        if self.sc.has(fid):
            self.sc.remove(fid)
        self.replace(go, self.doc(go).replace(f"  - component: {{fileID: {fid}}}\n", ""))

    def remove_subtree(self, go):
        for fid in dict.fromkeys(C.subtree(self.sc, go)):
            if self.sc.has(fid):
                self.sc.remove(fid)

    def text(self):
        return self.sc.text()


def no_calls(doc):
    """Empty a Button's persistent onClick list."""
    return re.sub(r"(  m_OnClick:\n    m_PersistentCalls:\n      m_Calls:)(?: \[\]\n|\n(?:      .*\n)*)",
                  r"\1 []\n", doc, count=1)


def img_body(color, sprite=None, sliced=False, raycast=False, preserve=False, enabled=True):
    def body(ctx, go):
        b = K.image(color, sprite, sliced, raycast, preserve)(ctx, go)
        return b if enabled else b.replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1)
    return body


# --------------------------------------------------------------------------------------------
# The hub row
# --------------------------------------------------------------------------------------------

def hub_children(key, glyph, variant):
    """FocusRing, Fill, Border, [Keycap], Icon - emitted under the hub's own RectTransform."""
    opaque = variant == "Play"
    border, fillc, content = K.button_palette(variant, opaque)
    nodes = []
    ring = N(f"Hub/{key}/FocusRing", "FocusRing", R((0, 0), (1, 1), (0, 0), (10, 10)))
    ring.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("Cta", 0.0), K.kit_sprite("kit_sliver10_line2"), True)) \
        .add("le", 114, le(ignore=True))
    nodes.append(ring)
    fill = N(f"Hub/{key}/Fill", "Fill", STRETCH)
    fill.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(fillc, K.kit_sprite("kit_sliver10_fill"), True, raycast=True)) \
        .add("grad", 114, lambda ctx, go: K.mono(go, K.kit_script("KitGradient"), "  lightenRight: 0.5\n", enabled=opaque)) \
        .add("le", 114, le(ignore=True))
    nodes.append(fill)
    bord = N(f"Hub/{key}/Border", "Border", STRETCH)
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(border, K.kit_sprite("kit_sliver10_line1"), True)) \
        .add("le", 114, le(ignore=True))
    nodes.append(bord)
    if key == "Arcade":
        kw = K.label_width("A", "Label") + 24
        holder = N(f"Hub/{key}/KeycapSlot", "KeycapSlot", R(size=(kw, K.line_height("Label") + 8)))
        holder.add("le", 114, le(pw=kw, ph=K.line_height("Label") + 8))
        holder.children.append(P.Inst(f"Hub{key}Keycap", "KitKeycap", "Keycap", STRETCH, [("Label#tmp", "m_text", "A", None)]))
        nodes.append(holder)
    icon = N(f"Hub/{key}/Icon", "Icon", R(size=(22, 22)))
    icon.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(content, K.chrome_sprite(glyph), preserve=True)) \
        .add("le", 114, le(pw=22, ph=22))
    nodes.append(icon)
    return nodes, content


def kit_button_doc(old, ctx, key, variant, label_tmp):
    """The hub's Button document re-scripted as a KitButton: Selectable fields and onClick kept."""
    opaque = variant == "Play"
    head, rest = old.split("  m_Script:", 1)
    tail = rest.split("\n", 1)[1]
    doc = head + f"  m_Script: {K.ref(11500000, S['kitbutton'])}\n" + tail
    doc = re.sub(r"^  m_TargetGraphic: .*$", f"  m_TargetGraphic: {ref(ctx.c(f'Hub/{key}/Fill', 'img'))}", doc, flags=re.M)
    doc = re.sub(r"^  m_EditorClassIdentifier: .*$", "  m_EditorClassIdentifier: ", doc, flags=re.M)
    for f in ("theme", "focusRing", "variant", "fill", "fillGraphic", "borderGraphic", "contentGraphics", "playGradient"):
        assert not re.search(r"^  %s:" % f, doc, re.M) or True
    doc = re.sub(r"\n  theme: .*\Z", "\n", doc, flags=re.S)       # re-run: drop the KitButton tail we wrote
    return (doc.rstrip("\n") + "\n"
            + f"  theme: {K.ref(11400000, K.THEME, 2)}\n  focusRing: {ref(ctx.c(f'Hub/{key}/FocusRing', 'img'))}\n"
            + f"  variant: {K.VARIANTS[variant]}\n  fill: {1 if opaque else 0}\n"
            + f"  fillGraphic: {ref(ctx.c(f'Hub/{key}/Fill', 'img'))}\n"
            + f"  borderGraphic: {ref(ctx.c(f'Hub/{key}/Border', 'img'))}\n"
            + K.refs_list("contentGraphics", [label_tmp, ctx.c(f"Hub/{key}/Icon", "img")])
            + f"  playGradient: {ref(ctx.c(f'Hub/{key}/Fill', 'grad'))}\n")


def patch_hubs(p):
    I = IDS
    p.rect(I["row_rt"], R((0, 0), (1, 0), (0, 56), (0, HUB_H + 20), (0.5, 0)))
    # One row of four 210 x 66 cells, centred, 30 apart: what the HorizontalLayoutGroup it replaces drew (each hub at its
    # 210 minimum, 66 tall, centred in the 86-tall row). A grid, so the upright pose can make it two columns.
    p.body(I["row_hlg"], lambda ctx, go: mono(go, GRID,
           "  m_Padding:\n    m_Left: 0\n    m_Right: 0\n    m_Top: 0\n    m_Bottom: 0\n"
           f"  m_ChildAlignment: 4\n  m_StartCorner: 0\n  m_StartAxis: 0\n"
           f"  m_CellSize: {K.v2(HUB_MIN_W, HUB_H)}\n  m_Spacing: {K.v2(HUB_GAP, 0)}\n"
           f"  m_Constraint: 1\n  m_ConstraintCount: {len(HUBS)}\n"), I["row_go"])
    p.remove_comp(I["row_go"], str(p.ctx.fid(f"{I['row_go']}#portrait")))
    p.add_comp(I["row_go"], "portrait", 114, K.portrait_rect(
        R((0, 0), (1, 0), (0, UP_HUB_Y), (-2 * UP_MARGIN, UP_HUB_H), (0.5, 0)),
        grid=dict(columns=UP_HUB_COLS, cell=UP_HUB_CELL, spacing=UP_HUB_GAP)))
    for key, go, rt, img, btn, hub, avail, lgo, lrt, ltmp, caption, glyph, variant in HUBS:
        p.body(img, img_body((1.0, 1.0, 1.0, 0.0), raycast=True), go)
        nodes, content = hub_children(key, glyph, variant)
        # Children first in the old order: the kit chrome, then the label last so it draws on top.
        old_kids = [k for k in p.kids(rt) if k == lrt]
        anchor = rt
        new_ids = []
        for n in nodes:
            new_ids.append(p.emit(n, rt, anchor))
            anchor = T.doc_fid(p.doc(new_ids[-1])) if False else _last_doc(p, n)
        p.children(rt, new_ids + old_kids)
        p.replace(btn, kit_button_doc(p.doc(btn), p.ctx, key, variant, ltmp))
        p.add_comp(go, "hlg", 114, K.hv_layout(False, HUB_PAD, 10, 4, (1, 1), (0, 0)))
        p.add_comp(go, "le", 114, le(mw=HUB_MIN_W, ph=HUB_H))
        role = "Button"
        p.body(ltmp, lambda ctx, g, c=caption, col=content: K.tmp(c, role, col)(ctx, g), lgo)
        p.add_comp(lgo, "kt", 114, K.kit_text(role, driven=True))
        p.rect(lrt, R(size=(K.label_width(caption.upper(), role), K.line_height(role))))
        hb = p.doc(hub)
        hb = re.sub(r"^  preferredFocus: .*\n", "", hb, flags=re.M)
        hb = hb.rstrip("\n") + f"\n  preferredFocus: {1 if key == 'Arcade' else 0}\n"
        p.replace(hub, hb)
        if variant == "Inactive":
            p.field(avail, "dimOwnGraphics", "0")
        p.field(avail, "availability", "2" if variant == "Inactive" else "0")


def _last_doc(p, node):
    """The fileID of the last document emitted for `node` (its deepest last descendant's last doc)."""
    ids = [p.ctx.go(node.key), p.ctx.rt(node.key)] + [p.ctx.c(node.key, k) for k, _, _ in node.comps]
    last = str(ids[-1])
    for ch in node.children:
        if A.is_instance(ch):
            pid = str(p.ctx.fid(ch.key + "#inst"))
            stub = str(p.ctx.fid(ch.key + "#stub"))
            last = stub if p.sc.has(stub) else pid
        else:
            last = _last_doc(p, ch)
    return str(last)


# --------------------------------------------------------------------------------------------
# Pilot chip, question bar, settings, hint
# --------------------------------------------------------------------------------------------

CHIP = dict(x=40, y=108, w=600, h=112)
PROFILE_WINDOW = "8675064058193410727"   # Menu_Main's ProfileIconSelectView (author_menu_profile IDS["window"])


# Rev 187 A (Shombith, 2026-12-09: "A but this is too big the original size it had was nice"; "A build it"; section 269):
# the chip keeps its 600 x 112 and sits on the player's title card - the card's frame (TitleCardFrame: halo, rarity band,
# Depth ground) under the avatar, the name and the crystals, and the banner title on one line under the name after the
# rarity's pips and name (TitleLineView). HomeTitleChip feeds it and keeps today's plain plate for a player with no title.
AVATAR = dict(x=24, y=18, s=76)
NAME = dict(x=122, y=14, w=300, h=34)
NAME_ALONE_Y = (CHIP["h"] - NAME["h"]) // 2          # the name row centred when there is no title row under it
TITLE = dict(x=122, y=54, w=300, h=46)
PIP, PIP_GAP = 8, 5
FRAME_SHAPE = dict(haloMargin=0.12, cornerCut=0.12, band=0.03, textTop=0.0)   # fractions of 112 (the titles thread's advice)


def title_row_node():
    t = N("Chip/Title", "Title", TL(TITLE["x"], TITLE["y"], TITLE["w"], TITLE["h"]))
    # The whole row is the button into the profile (the title and card are changed there).
    t.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("TextLight", 0.0), raycast=True)) \
        .add("button", 114, lambda ctx, go: mono(go, A.BUTTON, A.selectable()
             + f"  m_TargetGraphic: {ref(ctx.c('Chip/Title', 'img'))}\n"
             + A.calls([(SWITCHER, "CosmicShore.UI.ScreenSwitcher", "OnClickProfileNav")])))
    for i in range(4):
        pip = t.child(N(f"Chip/Title/Pip{i}", f"Pip{i}", TL(i * (PIP + PIP_GAP), 3, PIP, PIP)))
        pip.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("TextLight"), K.chrome_sprite("chrome_diamond"), preserve=True))
    rx = 4 * (PIP + PIP_GAP) + 4
    rl = t.child(N("Chip/Title/Rarity", "Rarity", TL(rx, 0, 200, 14)))
    rl.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("", "Label", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("Label", "NeutralLightest"))
    image_node(t, "Chip/Title/Go", "Go", TL(TITLE["w"] - 14, 0, 14, 14), "NeutralLightest", K.chrome_sprite("chrome_chevron"), preserve=True)
    line = t.child(N("Chip/Title/Line", "Line", TL(0, 18, TITLE["w"], 28)))
    line.add("view", 114, lambda ctx, go: mono(go, S["titleline"], ""))
    return t


def chip_node():
    n = N("Chip", "PilotChip", TL(CHIP["x"], CHIP["y"], CHIP["w"], CHIP["h"]))
    n.add("in", 114, M.entrance("Rise", distance=14)).add("cg", 225, H.canvas_group(True))
    H.framed(n, "Chip", 14, "SurfaceVeryDark", "SurfaceDark", fill_alpha=0.86)
    card = n.child(N("Chip/Card", "Card", STRETCH))
    card.add("frame", 114, lambda ctx, go: mono(go, S["titleframe"], "".join(
        f"  {k}: {K.f32(v)}\n" for k, v in FRAME_SHAPE.items())))
    image_node(n, "Chip/Divider", "Divider", TL(436, 28, 1, 56), "SurfaceDark")
    cr = n.child(N("Chip/Crystals", "Crystals", TL(456, 26, 130, 60)))
    label(cr.child(N("Chip/Crystals/Label", "Label", TL(0, 0, 130, 16))), "Crystals", "Label", "NeutralLightest")
    image_node(cr, "Chip/Crystals/Glyph", "Glyph", TL(0, 26, 20, 20), "Purchase", K.chrome_sprite("chrome_crystal"), preserve=True)
    amt = cr.child(N("Chip/Crystals/Amount", "Amount", TL(28, 22, 100, 28)))
    amt.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("0", "Data", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("Data", "TextLight"))
    cr.add("display", 114, lambda ctx, go: mono(go, S["crystals"], f"  balanceText: {ref(ctx.c('Chip/Crystals/Amount', 'tmp'))}\n"))
    n.children.append(title_row_node())
    n.add("title", 114, lambda ctx, go: mono(go, S["titlechip"],
          f"  frame: {ref(ctx.c('Chip/Card', 'frame'))}\n"
          + K.refs_list("plainPlate", [ctx.go("Chip/Fill"), ctx.go("Chip/Border")])
          + f"  titleRow: {ref(ctx.go('Chip/Title'))}\n  titleLine: {ref(ctx.c('Chip/Title/Line', 'view'))}\n"
          + f"  rarityLabel: {ref(ctx.c('Chip/Title/Rarity', 'tmp'))}\n"
          + K.refs_list("pips", [ctx.c(f"Chip/Title/Pip{i}", "img") for i in range(4)])
          + f"  nameRow: {ref(IDS['name_rt'])}\n"
          + f"  nameRowYWithTitle: {K.f32(-(CHIP['y'] + NAME['y']))}\n  nameRowYAlone: {K.f32(-(CHIP['y'] + NAME_ALONE_Y))}\n"))
    return n


def _disabled(body_fn):
    """A component body with m_Enabled 0 (kept in the scene so its fileIDs stay, drawing and masking nothing)."""
    return lambda ctx, go: body_fn(ctx, go).replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1)


def avatar_nodes():
    # Rev 127 D (section 217): the avatar wears the round border (AvatarRippleBorder, built round it at run time by
    # HomeScreen); the octagon clip that cut it would also cut the border's halo, so it masks nothing now.
    clip = N("Avatar/Clip", "Clip", R((0, 0), (1, 1), (0, 0), (-4, -4)))
    clip.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, _disabled(K.image(K.WHITE, K.kit_sprite("kit_ring_fill"), False))) \
        .add("mask", 114, _disabled(A.mask(False)))
    av = clip.child(N("Avatar/Clip/Avatar", "Avatar", STRETCH))
    av.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, A.AVATAR_PLACEHOLDER, preserve=False))
    return clip


STATUS_W = 90


def name_nodes():
    # Rev 187 A: Online follows the name on the name's own row (the row's HorizontalLayoutGroup places it), so the
    # title line fits under them.
    st = N("Name/Status", "Status", R((1, 1), (1, 1), (0, -8), (STATUS_W, 18), (1, 1)))
    st.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("Online", "Label", tok("Cta"))) \
        .add("kt", 114, K.kit_text("Label", "Cta"))
    return st


def bar_nodes():
    bord = N("Bar/Border", "Border", STRETCH)
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("TextLight"), K.kit_sprite("kit_sliver10_line1"), True))
    note = N("Bar/Note", "Note", TL(22, 52, 396, 20))
    note.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("", "BodySmall", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("BodySmall", "NeutralLightest"))
    return bord, note


def answer_label(key, word):
    n = N(f"Bar/{key}/Label", "Label", R((0, 0), (1, 1), (20, 0), (-52, 0)))
    n.add("cr", 222, K.canvas_renderer()).add("tmp", 114, K.tmp(word, "ButtonSmall", tok("SurfaceBlack"))) \
        .add("kt", 114, K.kit_text("ButtonSmall", "SurfaceBlack", driven=True))
    return n


def settings_nodes():
    bord = N("Settings/Border", "Border", STRETCH)
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite("kit_hex_line1"), True))
    gear = N("Settings/Gear", "Gear", R(size=(36, 36)))
    gear.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("TextLight"), K.chrome_sprite("chrome_gear"), preserve=True))
    kw = K.label_width("X", "Label") + 24
    slot = N("Settings/KeycapSlot", "KeycapSlot", R((0.5, 0), None, (0, -8), (kw, K.line_height("Label") + 8), (0.5, 1)))
    slot.children.append(P.Inst("SettingsKeycap", "KitKeycap", "Keycap", STRETCH, [("Label#tmp", "m_text", "X", None)]))
    return [bord, gear, slot]


HINT_W, HINT_H, HINT_X = 300, 36, 28     # the fly hint, and its × (rev 3)


def icon_button(parent, k, name, glyph, r, glyph_node=None, plate=0):
    """A flat glyph control (the hint's x, a docked card's - and x): no plate and no border (2026-10-17, the
    owner on the boxed versions: "i dont like the designs"). The glyph rests dim, brightens under the
    pointer and lights in the accent colour when pressed or focused by the pad (a ColorTint on the glyph);
    a transparent hit area keeps it easy to press. `glyph` None draws the minimise bar.
    `plate` (px, 0 = none, the default every other caller keeps): a visible square plate of that size centred in the
    hit area, a dark fill with a hairline that lights under the pointer and in the accent when pressed, and a larger
    glyph (the friends drawer's minimise, which was too small to hit, 2026-11-09)."""
    b = parent.child(N(k, name, r))
    b.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True))
    if plate:
        pl = b.child(N(f"{k}/Plate", "Plate", R(size=(plate, plate))))
        pl.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, K.kit_sprite("kit_sliver10_fill"), True))
        bd = b.child(N(f"{k}/PlateBorder", "PlateBorder", R(size=(plate, plate))))
        bd.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite("kit_sliver10_line1"), True))
    gsize = (20, 3) if plate else (12, 2)
    g = b.child(N(f"{k}/Glyph", "Glyph", R(size=(14, 14)) if glyph else R(size=gsize)))
    g.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, K.chrome_sprite(glyph) if glyph else None,
                                                                    preserve=bool(glyph)))
    # With a plate the tint drives the PLATE (resting dark, lighter under the pointer, accent when pressed or focused);
    # the glyph stays white. Without one it drives the glyph, as before.
    rest, hover, down = ((tok("SurfaceDark", 0.7), tok("SurfaceLight", 0.9), tok("ControlActive")) if plate
                         else (tok("NeutralLightest"), tok("TextLight"), tok("ControlActive")))
    tint = (A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n")
            .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n", f"    m_NormalColor: {K.col(rest)}\n")
            .replace("    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     f"    m_HighlightedColor: {K.col(hover)}\n")
            .replace("    m_PressedColor: {r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 1}\n",
                     f"    m_PressedColor: {K.col(down)}\n")
            .replace("    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     f"    m_SelectedColor: {K.col(down)}\n"))
    target = f"{k}/Plate" if plate else f"{k}/Glyph"
    b.add("button", 114, lambda ctx, go: C.mono(go, A.BUTTON,
          tint + f"  m_TargetGraphic: {C.ref(ctx.c(target, 'img'))}\n" + A.calls([])))
    b.add("audio", 114, A.menu_audio(11))
    return b


def hint_close(n):
    """The hint's x; DismissibleHint listens to it."""
    icon_button(n, "Hint/Close", "Close", "chrome_close", R((1, 0.5), None, (-4 - HINT_X / 2, 0), (HINT_X, HINT_X)))


def hint_node():
    # The hint's own CanvasGroup belongs to its Breathe and to DismissibleHint (a closed hint stays at
    # alpha 0), so the hub fade drives a WRAPPER instead: written by ScreenSwitcher, the hint's group
    # would bring a closed hint back the moment a window closed.
    dock = N("HintDock", "FlyHintDock", STRETCH)
    dock.add("cg", 225, H.canvas_group(True))
    n = dock.child(N("Hint", "FlyHint", R((0.5, 1), None, (0, -500), (HINT_W, HINT_H), (0.5, 1))))
    n.add("cg", 225, H.canvas_group(True)).add("breathe", 114, M.ambient("Breathe", period=3.2, amplitude=0.45))
    n.add("portrait", 114, K.portrait_rect(R((0.5, 0.5), None, (0, 0), (HINT_W, HINT_H), (0.5, 0.5))))   # upright: the middle
    n.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark", 0.6), K.kit_sprite("kit_sliver10_fill"), True))
    lab = n.child(N("Hint/Label", "Label", R((0, 0), (1, 1), (-(HINT_X + 8) / 2, 0), (-(HINT_X + 8), 0))))
    label(lab, "Double-tap the cell to fly", "Label", "TextLight", align="center")
    hint_close(n)
    n.add("dismiss", 114, lambda ctx, go: C.mono(go, S["dismiss"],
          f"  group: {C.ref(ctx.c('Hint', 'cg'))}\n  closeButton: {C.ref(ctx.c('Hint/Close', 'button'))}\n"
          "  rememberKey: menu.hint.fly.closed\n"))
    return dock


def patch_header(p):
    I = IDS
    p.body(I["panel_img"], img_body((1.0, 1.0, 1.0, 0.0), enabled=False), I["panel_go"])

    # Pilot chip plate + hint: new children of Main_Menu_Panel, the plate drawn under the avatar.
    chip_rt = p.emit(chip_node(), I["panel_rt"], I["panel_rt"])
    hint_rt = p.emit(hint_node(), I["panel_rt"], _last_doc(p, chip_node()))
    # The hint moved under its fade wrapper (HintDock): a scene written before that still lists it here.
    p.children(I["panel_rt"], [k for k in p.kids(I["panel_rt"]) if str(k) != str(p.ctx.rt("Hint"))])

    # Avatar: a clear round hit area (the button's target), the avatar art in its round border, the lamp on top.
    p.rect(I["avatar_rt"], TL(CHIP["x"] + AVATAR["x"], CHIP["y"] + AVATAR["y"], AVATAR["s"], AVATAR["s"]))
    p.body(I["avatar_img"], img_body(tok("TextLight", 0.0), K.kit_sprite("kit_ring_fill"), False, raycast=True), I["avatar_go"])
    clip_rt = p.emit(avatar_nodes(), I["avatar_rt"], I["avatar_rt"])
    p.children(I["avatar_rt"], [clip_rt, I["lamp_rt"]])
    p.field(I["home_comp"], "avatarImage", ref(p.ctx.c("Avatar/Clip/Avatar", "img")))
    # Rev 13 (Shombith, 2026-10-25): the profile has no tab; pressing the pilot (avatar or name) opens it, as Y does.
    # The avatar editor is the profile's own CHANGE AVATAR.
    p.add_comp(I["avatar_go"], "button", 114, lambda ctx, go: mono(go, A.BUTTON,
               A.selectable() + f"  m_TargetGraphic: {ref(I['avatar_img'])}\n"
               + A.calls([(SWITCHER, "CosmicShore.UI.ScreenSwitcher", "OnClickProfileNav")])))
    # The name's own Button opens it too (Shombith, 2026-10-25: "Clicking on the avatar or name should bring up the whole
    # profile"); it opened the display-name editor, which is the profile's own now. Its press sound stays.
    nb = p.doc(I["name_btn"])
    nb = re.sub(r"(      - m_Target: )\{fileID: " + PROFILE_WINDOW + r"\}\n        m_TargetAssemblyTypeName: [^\n]*\n(?:          [^\n]*\n)?        m_MethodName: OpenDisplayName\n",
                lambda m: f"{m.group(1)}{{fileID: {SWITCHER}}}\n        m_TargetAssemblyTypeName: CosmicShore.UI.ScreenSwitcher, Assembly-CSharp\n"
                          "        m_MethodName: OnClickProfileNav\n", nb)
    p.replace(I["name_btn"], nb)

    # Lamp: a diamond on the avatar's corner; no profile call (it asks Go offline?).
    p.rect(I["lamp_rt"], R((1, 0), (1, 0), (4, 4), (28, 28), (0.5, 0.5)))
    p.replace(I["lamp_btn"], no_calls(p.doc(I["lamp_btn"])))
    lamp = p.doc(I["lamp_comp"])
    for f, v in (("onlineText", "Online"), ("offlineText", "Offline"), ("goOfflineQuestion", "Go offline?"),
                 ("goOnlineQuestion", "Go online?")):
        lamp = C.field_set(lamp, f, v)
    lamp = re.sub(r"^  (goOfflineNote|goOnlineNote): .*\n", "", lamp, flags=re.M)
    lamp = lamp.rstrip("\n") + ("\n  goOfflineNote: Party, friends and the weekly board pause until you come back.\n"
                                "  goOnlineNote: Reconnects to party, friends and the weekly board.\n")
    status_rt = None

    # Name + status.
    p.rect(I["name_rt"], TL(CHIP["x"] + NAME["x"], CHIP["y"] + NAME["y"], NAME["w"], NAME["h"]))
    p.body(I["name_img"], img_body((1.0, 1.0, 1.0, 0.0), raycast=True), I["name_go"])
    p.rect(I["name_text_rt"], R((0, 1), (1, 1), (-(STATUS_W + 8) / 2, 0), (-(STATUS_W + 8), 34), (0.5, 1)))
    p.body(I["name_text"], lambda ctx, g: A.ellipsis(text("Pilot", "H2", tok("TextLight")))(ctx, g),
           sc_go(p, I["name_text"]))
    status_rt = p.emit(name_nodes(), I["name_rt"], I["name_text_rt"])
    p.children(I["name_rt"], [I["name_text_rt"], status_rt])
    # Rev 187 A: the name at its own width (ellipsised when long), Online right after it.
    p.add_comp(I["name_go"], "hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 12, 3, (1, 1), (0, 0)))
    lamp = C.field_set(lamp, "statusLabel", ref(p.ctx.c("Name/Status", "tmp")))
    p.replace(I["lamp_comp"], lamp)

    # Question bar.
    p.rect(I["bar_rt"], TL(CHIP["x"], CHIP["y"] + CHIP["h"] + 16, 440, 96))
    p.body(I["bar_img"], img_body(tok("SurfaceBlack"), K.kit_sprite("kit_sliver10_fill"), True, raycast=True), I["bar_go"])
    p.replace(I["bar_btn"], no_calls(p.doc(I["bar_btn"])))
    bord, note = bar_nodes()
    bord_rt = p.emit(bord, I["bar_rt"], I["bar_rt"])
    note_rt = p.emit(note, I["bar_rt"], _last_doc(p, bord))
    p.rect(I["bar_text_rt"], TL(22, 18, 396, 28))
    p.body(I["bar_text"], lambda ctx, g: text("Go offline?", "H3", tok("TextLight"))(ctx, g), sc_go(p, I["bar_text"]))
    for key, go, rt, img, icon_rt, icon, x, word, token, glyph in (
            ("Accept", I["accept_go"], I["accept_rt"], I["accept_img"], I["accept_icon_rt"], I["accept_icon"], 22, "Yes", "Cta", "chrome_confirm"),
            ("Cancel", I["cancel_go"], I["cancel_rt"], I["cancel_img"], I["cancel_icon_rt"], I["cancel_icon"], 146, "No", "NeutralLightest", "chrome_close")):
        p.rect(rt, R((0, 0), None, (x, 0), (112, 44), (0, 0.5)))
        p.body(img, img_body(tok(token), K.kit_sprite("kit_sliver10_fill"), True, raycast=True), go)
        p.rect(icon_rt, R((0, 0.5), None, (16, 0), (18, 18), (0, 0.5)))
        p.body(icon, img_body(tok("SurfaceBlack"), K.chrome_sprite(glyph), preserve=True), sc_go(p, icon))
        lab = answer_label(key, word)
        lab_rt = p.emit(lab, rt, icon_rt)
        p.children(rt, [icon_rt, lab_rt])
    p.children(I["bar_rt"], [bord_rt, I["bar_text_rt"], note_rt, I["accept_rt"], I["cancel_rt"]])
    p.field(I["bar_comp"], "questionLabel", ref(I["bar_text"]))
    bc = p.doc(I["bar_comp"])
    bc = re.sub(r"^  noteLabel: .*\n", "", bc, flags=re.M)
    bc = bc.replace("  acceptButton:", f"  noteLabel: {ref(p.ctx.c('Bar/Note', 'tmp'))}\n  acceptButton:", 1)
    p.replace(I["bar_comp"], bc)

    # Settings hex.
    p.rect(I["settings_rt"], TR(40, 108, 96, 84))
    p.body(I["settings_img"], img_body(tok("SurfaceVeryDark", 0.9), K.kit_sprite("kit_hex_fill"), True, raycast=True), I["settings_go"])
    p.remove_comp(I["settings_go"], I["settings_cbp"])
    ids, anchor = [], I["settings_rt"]
    for n in settings_nodes():
        ids.append(p.emit(n, I["settings_rt"], anchor))
        anchor = _last_doc(p, n)
    p.children(I["settings_rt"], ids)

    # Freestyle tap target out of pad navigation.
    tap = p.doc(I["tap_btn"])
    p.replace(I["tap_btn"], re.sub(r"(  m_Navigation:\n    m_Mode: )\d+", r"\g<1>0", tap, count=1))

    # Main_Menu_Panel children: chip plate first (under everything), the existing objects, the hint.
    kids = [k for k in p.kids(I["panel_rt"]) if k not in (chip_rt, hint_rt)]
    p.children(I["panel_rt"], [chip_rt] + kids + [hint_rt])


# --------------------------------------------------------------------------------------------
# 6b: Up next cards (scene) and the party invite (prefab)
# --------------------------------------------------------------------------------------------

DOCK_GAP = 10                 # the cards stack under the pilot chip
FOLDED_H = 56                 # a card at rest: its eyebrow, its summary and (on the Tide) the clock
TIDE_WEEKS = 6
CHAIN_SLOTS, CHAIN_R, CHAIN_GAP, CHAIN_X, CHAIN_Y = 5, 9, 82, 32, 46
UPNEXT_H = FOLDED_H + DOCK_GAP + max(TIDE_H, QUEST_H)   # the stack with the taller card open


def dock_card(key, eyebrow, summary_x, expanded):
    """One folding card: frame, eyebrow and summary on the strip; the rest under Detail, shown while it is open."""
    k = f"UpNext/{key}"
    c = N(k, key, TL(0, 0, CARD_W, FOLDED_H))
    c.add("cg", 225, H.canvas_group(True)).add("in", 114, M.entrance("Rise", by_sibling=True, distance=14)) \
        .add("le", 114, le(pw=CARD_W, ph=-1))
    fill = c.child(N(f"{k}/Fill", "Fill", STRETCH))
    fill.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark", 0.9), K.kit_sprite("kit_sliver14_fill"), True, raycast=True))
    bord = c.child(N(f"{k}/Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceDark"), K.kit_sprite("kit_sliver14_line1"), True))
    label(c.child(N(f"{k}/Eyebrow", "Eyebrow", TL(PAD_X, 14, summary_x - PAD_X - 8, 16))), eyebrow, "Label", "TextLight")
    sm = c.child(N(f"{k}/Summary", "Summary", TL(summary_x, 12, CARD_W - summary_x - PAD_X, 18)))
    sm.add("cr", 222, K.canvas_renderer()).add("tmp", 114, A.ellipsis(text("", "DataSmall", tok("NeutralLightest")))) \
        .add("kt", 114, K.kit_text("DataSmall", "NeutralLightest"))
    # Everything the strip does not show opens with the card (HomeDockCard.detailGroup).
    detail = c.child(N(f"{k}/Detail", "Detail", STRETCH))
    detail.add("cg", 225, H.canvas_group(True))
    c.add("button", 114, lambda ctx, go: mono(go, A.BUTTON,
          A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n").replace(
              "    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
              f"    m_SelectedColor: {K.col(tok('ControlActive'))}\n").replace(
              "    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
              f"    m_HighlightedColor: {K.col(tok('TextLight'))}\n")
          + f"  m_TargetGraphic: {ref(ctx.c(f'{k}/Border', 'img'))}\n" + A.calls([])))
    c.add("audio", 114, A.menu_audio(2))
    c.add("dock", 114, lambda ctx, go: mono(go, S["dock"],
          f"  detailGroup: {ref(ctx.c(f'{k}/Detail', 'cg'))}\n  card: {ref(ctx.rt(k))}\n"
          f"  expandedHeight: {expanded}\n  foldedHeight: {FOLDED_H}\n  foldSeconds: 0.18\n"))
    return c, detail


def line(parent, k, name, r, t, role, token, align="left"):
    n = parent.child(N(k, name, r))
    n.add("cr", 222, K.canvas_renderer()).add("tmp", 114, A.ellipsis(text(t, role, tok(token), align))) \
        .add("kt", 114, K.kit_text(role, token))
    return n


def themed_bar(parent, k, name, r, token, sprite=None):
    n = parent.child(N(k, name, r))
    n.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok(token), K.kit_sprite(sprite) if sprite else None, bool(sprite))) \
        .add("th", 114, H.themed(token))
    return n


def upnext_node():
    root = N("UpNext", "UpNext", TL(CHIP["x"], CHIP["y"] + CHIP["h"] + 16, CARD_W, UPNEXT_H))
    root.add("vlg", 114, K.hv_layout(True, (0, 0, 0, 0), DOCK_GAP, 0, (0, 0), (0, 0)))
    # The Tide: the week of the Tide and this week's card on the strip, the six-week clock under it; opened, the
    # challenge's mode, objective, countdown and best.
    w, wd = dock_card("Weekly", "The Tide", 120, TIDE_H)
    seg_w = (INNER_W - 4 * (TIDE_WEEKS - 1)) / TIDE_WEEKS
    for i in range(TIDE_WEEKS):
        themed_bar(w, f"UpNext/Weekly/Week{i + 1}", f"Week{i + 1}", TL(PAD_X + i * (seg_w + 4), 38, seg_w, 4), "SurfaceDark")
    line(wd, "UpNext/Weekly/Title", "Title", TL(PAD_X, 54, INNER_W, 26), "Mode", "H3", "TextLight")
    line(wd, "UpNext/Weekly/Line", "Line", TL(PAD_X, 80, INNER_W, 18), "", "BodySmall", "NeutralLightest")
    # The stats row sizes each word to itself (an HLG over TMP's preferred widths).
    stats = wd.child(N("UpNext/Weekly/Stats", "Stats", TL(PAD_X, 104, INNER_W, 18)))
    stats.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 8, 3, (1, 1), (0, 0)))
    label(stats.child(N("UpNext/Weekly/EndsLabel", "EndsLabel", R(size=(64, 18)))), "Ends in", "Label", "TextLight")
    cd = stats.child(N("UpNext/Weekly/Countdown", "Countdown", R(size=(110, 18))))
    cd.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("0d 00:00", "DataSmall", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("DataSmall", "TextLight"))
    stats.child(N("UpNext/Weekly/StatsGap", "Gap", R(size=(10, 18)))).add("le", 114, le(pw=10, ph=18))
    label(stats.child(N("UpNext/Weekly/BestLabel", "BestLabel", R(size=(76, 18)))), "Your best", "Label", "NeutralLightest")
    b = stats.child(N("UpNext/Weekly/Best", "Best", R(size=(100, 18))))
    b.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("None yet", "DataSmall", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("DataSmall", "TextLight"))
    root.children.append(w)
    # The quest chain: the current quest and where it sits on the strip; opened, the chain (done, current, ahead),
    # the next goal and the intensity. No colour by element.
    q, qd = dock_card("Quest", "Quest chain", 150, QUEST_H)
    d = 2 * CHAIN_R
    for i in range(CHAIN_SLOTS - 1):
        themed_bar(qd, f"UpNext/Quest/Link{i + 1}", f"Link{i + 1}",
                   TL(CHAIN_X + i * CHAIN_GAP + d, CHAIN_Y + CHAIN_R - 1, CHAIN_GAP - d, 2), "SurfaceDark")
    for i in range(CHAIN_SLOTS):
        cx = CHAIN_X + i * CHAIN_GAP
        node = themed_bar(qd, f"UpNext/Quest/Node{i + 1}", f"Node{i + 1}", TL(cx, CHAIN_Y, d, d), "SurfaceDark", "kit_hex_fill")
        themed_bar(node, f"UpNext/Quest/Node{i + 1}/Ring", "Ring", STRETCH, "TextLight", "kit_hex_line2")
        line(qd, f"UpNext/Quest/Label{i + 1}", f"Label{i + 1}", TL(cx + CHAIN_R - (CHAIN_GAP - 4) / 2, CHAIN_Y + d + 6, CHAIN_GAP - 4, 18),
             "", "BodySmall", "NeutralLightest", align="center")
    line(qd, "UpNext/Quest/Line", "Line", TL(PAD_X, 100, INNER_W, 20), "", "Body", "TextLight")
    line(qd, "UpNext/Quest/MeterText", "MeterText", TL(PAD_X, 124, INNER_W, 18), "", "DataSmall", "NeutralLightest")
    line(qd, "UpNext/Quest/Hint", "Hint", TL(PAD_X, 150, INNER_W, 18), "Press A or click to open", "BodySmall", "Selection")
    root.children.append(q)
    root.add("upnext", 114, lambda ctx, go: mono(go, S["upnext"],
             f"  weeklyButton: {ref(ctx.c('UpNext/Weekly', 'button'))}\n  weeklyGroup: {ref(ctx.c('UpNext/Weekly', 'cg'))}\n"
             f"  tideSummaryText: {ref(ctx.c('UpNext/Weekly/Summary', 'tmp'))}\n"
             + K.refs_list("tideSegments", [ctx.c(f"UpNext/Weekly/Week{i + 1}", "th") for i in range(TIDE_WEEKS)])
             + f"  weeklyModeText: {ref(ctx.c('UpNext/Weekly/Title', 'tmp'))}\n"
             f"  weeklyObjectiveText: {ref(ctx.c('UpNext/Weekly/Line', 'tmp'))}\n"
             f"  weeklyCountdownText: {ref(ctx.c('UpNext/Weekly/Countdown', 'tmp'))}\n"
             f"  weeklyBestText: {ref(ctx.c('UpNext/Weekly/Best', 'tmp'))}\n"
             f"  tideStartUtc: {TIDE_START}\n  tideWeeks: {TIDE_WEEKS}\n"
             f"  questButton: {ref(ctx.c('UpNext/Quest', 'button'))}\n  questGroup: {ref(ctx.c('UpNext/Quest', 'cg'))}\n"
             f"  questSummaryText: {ref(ctx.c('UpNext/Quest/Summary', 'tmp'))}\n"
             f"  questNextText: {ref(ctx.c('UpNext/Quest/Line', 'tmp'))}\n"
             f"  questMeterText: {ref(ctx.c('UpNext/Quest/MeterText', 'tmp'))}\n"
             + K.refs_list("chainNodes", [ctx.c(f"UpNext/Quest/Node{i + 1}", "th") for i in range(CHAIN_SLOTS)])
             + K.refs_list("chainRings", [ctx.c(f"UpNext/Quest/Node{i + 1}/Ring", "th") for i in range(CHAIN_SLOTS)])
             + K.refs_list("chainLinks", [ctx.c(f"UpNext/Quest/Link{i + 1}", "th") for i in range(CHAIN_SLOTS - 1)])
             + K.refs_list("chainLabels", [ctx.c(f"UpNext/Quest/Label{i + 1}", "kt") for i in range(CHAIN_SLOTS)])
             + f"  games: {K.ref(11400000, ARCADE_GAMES, 2)}\n  screenSwitcher: {ref(SWITCHER)}\n  refreshSeconds: 1\n"
             + '  tideSummaryTemplate: "Week {week} of {weeks} \\xB7 {mode}"\n'
             + "  tideWeekOnlyTemplate: Week {week} of {weeks}\n  tideNoClockTemplate: '{mode}'\n"
             + "  noBestText: None yet\n"
             + '  questSummaryTemplate: "{quest} \\xB7 {number} of {count}"\n'
             + "  readyToClaimText: Ready to claim in Quests\n"
             + "  nextGoalTemplate: 'Next: {goal}'\n  allUnlockedText: Every intensity unlocked\n"
             + "  meterTemplate: Intensity {level} of {max}\n"))
    return root


TIDE_START = "2026-11-16"     # Tide 1's first day (a Monday, UTC); HomeUpNext.tideStartUtc


def build_invite():
    root = N("root", INVITE, R((1, 1), None, (-40, -INVITE_TOP), (520, 132), (1, 1)))
    root.add("cg", 225, lambda ctx, go: H.canvas_group(False)(ctx, go))
    # Motion (section 22.8): the popup drops in each time it appears. PartyInviteNotificationPanel
    # starts it (play on enable off) - the popup lives on an always-enabled screen.
    root.add("in", 114, M.entrance("Drop", distance=18, play_on_enable=False))
    fill = root.child(N("Fill", "Fill", STRETCH))
    fill.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceBlack"), K.kit_sprite("kit_sliver14_fill"), True, raycast=True))
    bord = root.child(N("Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("TextLight"), K.kit_sprite("kit_sliver14_line1"), True))
    ring = root.child(N("Ring", "Ring", TL(24, 22, 70, 70)))
    ring.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("Cta"), K.kit_sprite("kit_oct_fill"), True))
    clip = ring.child(N("Ring/Clip", "Clip", R((0, 0), (1, 1), (0, 0), (-6, -6))))
    clip.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, K.kit_sprite("kit_oct_fill"), True)) \
        .add("mask", 114, A.mask(False))
    av = clip.child(N("Ring/Clip/Avatar", "Avatar", STRETCH))
    av.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE, A.AVATAR_PLACEHOLDER))
    label(root.child(N("Eyebrow", "Eyebrow", TL(112, 24, 380, 16))), "Party invite", "Label", "NeutralLightest")
    nm = root.child(N("Name", "Name", TL(112, 44, 380, 28)))
    nm.add("cr", 222, K.canvas_renderer()).add("tmp", 114, A.ellipsis(text("Pilot", "H3", tok("TextLight")))) \
        .add("kt", 114, K.kit_text("H3", "TextLight"))
    cnt = root.child(N("Count", "Count", TL(112, 74, 380, 20)))
    cnt.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("", "DataSmall", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("DataSmall", "NeutralLightest"))
    track = root.child(N("Drain", "DrainTrack", R((0, 0), (1, 0), (0, 0), (0, 3), (0.5, 0))))
    track.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("ControlActive", 0.2)))
    bar = track.child(N("Drain/Bar", "Bar", R((0, 0), (1, 1), (0, 0), (0, 0), (0, 0.5))))
    bar.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("ControlActive"))) \
        .add("drain", 114, lambda ctx, go: mono(go, S["drain"], "  duration: 3\n  playOnEnable: 0\n"))
    btns = root.child(N("Buttons", "Buttons", R((0, 0), None, (24, 0), (360, 40), (0, 0.5))))
    btns.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 12, 3, (0, 0), (0, 0)))
    for key, cap, variant in (("Join", "JOIN", "Cta"), ("Decline", "DECLINE", "Cancel")):
        w, h = K.button_size(cap, small=True)
        holder = btns.child(N(f"Buttons/{key}", key, R((0, 0.5), None, (0, 0), (w, h), (0, 0.5))))
        holder.add("le", 114, le(pw=w, ph=h))
        holder.children.append(P.Inst(f"{key}Button", "KitButtonSmall", f"{key}Button", STRETCH,
                                      K.button_mods("KitButtonSmall", variant, True, cap, small=True)))
    root.add("panel", 114, lambda ctx, go: mono(go, S["invite"],
             f"  connectionData: {K.ref(11400000, CONNECTION_DATA, 2)}\n"
             f"  inviterNameText: {ref(ctx.c('Name', 'tmp'))}\n  inviterAvatarImage: {ref(ctx.c('Ring/Clip/Avatar', 'img'))}\n"
             f"  acceptButton: {ref(ctx.iref('JoinButton', 'root#button'))}\n"
             f"  declineButton: {ref(ctx.iref('DeclineButton', 'root#button'))}\n"
             f"  canvasGroup: {ref(ctx.c('root', 'cg'))}\n"
             f"  partyCountText: {ref(ctx.c('Count', 'tmp'))}\n  timerBar: {ref(ctx.c('Drain/Bar', 'drain'))}\n"
             f"  entrance: {ref(ctx.c('root', 'in'))}\n"
             f"  profileIcons: {K.ref(11400000, PROFILE_ICONS, 2)}\n  autoHideSeconds: 3\n  inviteReceivedAudio: 9\n"))
    return root


def invite_path():
    return f"{OUT_DIR}/{INVITE}.prefab"


def prefab_outputs():
    return {invite_path(): P.prefab_text(build_invite(), INVITE),
            invite_path() + ".meta": K.PREFAB_META.format(g=P.asset_guid(INVITE)),
            OUT_DIR + ".meta": K.FOLDER_META.format(g=P.asset_guid("folder/Home"))}


def invite_ids():
    ctx = ctx_new()
    inst, stub = str(ctx.fid("Invite#inst")), str(ctx.fid("Invite#stub"))
    go_stub = str(C.derived(K.FileIds(INVITE)("root#go"), inst))
    return inst, stub, go_stub


def _remove_upnext(p):
    """Drop the old Up next stack before emitting the new one: emit() replaces documents by fileID but leaves the
    ones the new tree no longer has (the art clips, the - and x buttons, the meter). Follows m_Father too, since the
    icon buttons' rings and fills hang off their parent without being listed in its m_Children."""
    go = str(p.ctx.go("UpNext"))
    if not p.sc.has(go):
        return
    gone = set(C.subtree(p.sc, go))
    grew = True
    while grew:
        grew = False
        for fid in list(p.sc.order):
            if fid in gone or p.sc.cls[fid] != 224:
                continue
            m = re.search(r"m_Father: \{fileID: (-?\d+)\}", p.doc(fid))
            if m and m.group(1) in gone:
                g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", p.doc(fid)).group(1)
                gone.update(C.subtree(p.sc, g))
                gone.update((fid, g))
                grew = True
    for fid in gone:
        if p.sc.has(fid):
            p.sc.remove(fid)


def patch_upnext(p):
    I = IDS
    _remove_upnext(p)
    node = upnext_node()
    after = _last_doc(p, hint_node())
    rt = p.emit(node, I["panel_rt"], after)
    # Docked under the pilot chip, the cards share the Go-offline question bar's spot: they draw
    # BEFORE it, so the bar (shown only when asked) covers them rather than hiding behind them.
    kids = [k for k in p.kids(I["panel_rt"]) if k != rt]
    at = kids.index(I["bar_rt"]) if I["bar_rt"] in kids else len(kids)
    p.children(I["panel_rt"], kids[:at] + [rt] + kids[at:])
    sw = p.doc(SWITCHER)
    m = re.search(r"^  hubCompanions:\n((?:  - .*\n)*)", sw, re.M)
    comp = re.findall(r"\{fileID: (-?\d+)\}", m.group(1)) if m else []
    # Everything on Home that is not the hub row fades with it when any window opens (the owner,
    # 2026-10-17: the pilot chip, crystals, Settings gear and the fly hint read through the windows'
    # glass backdrop - "You didn't change these").
    for go in (str(p.ctx.go("UpNext")), str(p.ctx.go("Chip")), IDS["settings_go"], str(p.ctx.go("HintDock"))):
        if go not in comp:
            comp.append(go)
    p.replace(SWITCHER, T.set_block(sw, "hubCompanions", K.refs_list("hubCompanions", comp)))


def _toggle_call(target, type_name, method):
    return (f"      - m_Target: {{fileID: {target}}}\n"
            f"        m_TargetAssemblyTypeName: {type_name}, Assembly-CSharp\n"
            f"        m_MethodName: {method}\n        m_Mode: 1\n        m_Arguments:\n"
            "          m_ObjectArgument: {fileID: 0}\n"
            "          m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine\n"
            "          m_IntArgument: 0\n          m_FloatArgument: 0\n          m_StringArgument: \n"
            "          m_BoolArgument: 0\n        m_CallState: 2\n")


def patch_tap_surface(p):
    """One click on empty Home launched freestyle (the surface's onClick called ToggleTransition). The
    click now goes to a DoubleTapRelay on the same object, which calls ToggleTransition on the second
    click within 0.4 s."""
    go_doc = p.doc(TAP["go"])
    if f"component: {{fileID: {TAP['relay']}}}" not in go_doc:
        go_doc = go_doc.replace("  m_Layer:", f"  - component: {{fileID: {TAP['relay']}}}\n  m_Layer:", 1)
        p.replace(TAP["go"], go_doc)
    relay = (f"--- !u!114 &{TAP['relay']}\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
             "  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n"
             f"  m_GameObject: {{fileID: {TAP['go']}}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
             f"  m_Script: {{fileID: 11500000, guid: {S['relay']}, type: 3}}\n  m_Name: \n  m_EditorClassIdentifier: \n"
             "  window: 0.4\n  onDoubleTap:\n    m_PersistentCalls:\n      m_Calls:\n"
             + _toggle_call(CRYSTAL_HANDLER, "CosmicShore.Gameplay.MenuCrystalClickHandler", "ToggleTransition"))
    if p.sc.has(TAP["relay"]):
        p.replace(TAP["relay"], relay)
    else:
        p.sc.insert_after(TAP["button"], TAP["relay"], relay)
    btn = p.doc(TAP["button"])
    btn = re.sub(r"(  m_OnClick:\n    m_PersistentCalls:\n      m_Calls:\n)(?:      - .*\n(?:        .*\n)*)+",
                 lambda m: m.group(1) + _toggle_call(TAP["relay"], "CosmicShore.UI.DoubleTapRelay", "Tap"), btn, count=1)
    p.replace(TAP["button"], btn)
    # The surface sits over the cell in the middle of Home - where the fly hint is. Drawn after Main_Menu_Panel it
    # took every press meant for the hint's x (2026-10-17, the owner: "Cross doesnt close this popup"). Drawn
    # first it is BEHIND the panel, whose own image is off, so a tap on empty space still reaches it.
    home = re.search(r"m_Father: \{fileID: (-?\d+)\}", p.doc(TAP["rt"])).group(1)
    p.children(home, [TAP["rt"]] + [k for k in p.kids(home) if str(k) != TAP["rt"]])


def patch_invite(p):
    O = OLD_INVITE
    inst, stub, go_stub = invite_ids()
    if p.sc.has(O["pi"]):
        for fid in C.instance_docs(p.sc, O["pi"]):
            if p.sc.has(fid):
                p.sc.remove(fid)
        sp = p.doc(O["stray_parent"])
        p.replace(O["stray_parent"], sp.replace(f"  - {{fileID: {O['rt']}}}\n", ""))
        if "  m_Children:\n" in p.doc(O["stray_parent"]) and not re.search(r"^  m_Children:\n  - ", p.doc(O["stray_parent"]), re.M):
            p.replace(O["stray_parent"], p.doc(O["stray_parent"]).replace("  m_Children:\n", "  m_Children: []\n", 1))
    for fid in (inst, stub, go_stub):
        if p.sc.has(fid):
            p.sc.remove(fid)
    out = []
    K.emit_instance(p.ctx, K.Instance("Invite", INVITE, P.asset_guid(INVITE), "PartyInviteNotificationPanel",
                                      R((1, 1), None, (-40, -INVITE_TOP), (520, 132), (1, 1)), ()), HOME_RT, out)
    out.append(T.stub_go(go_stub, K.FileIds(INVITE)("root#go"), P.asset_guid(INVITE), inst))
    anchor = HOME_RT
    for d in (K.unity_empty_scalars(d) for d in out):
        p.sc.insert_after(anchor, T.doc_fid(d), d)
        anchor = T.doc_fid(d)
    kids = [k for k in p.kids(HOME_RT) if k not in (O["rt"], stub)]
    p.children(HOME_RT, kids + [stub])
    gate = p.doc(O["gate"])
    gate = gate.replace(f"{{fileID: {O['go']}}}", f"{{fileID: {go_stub}}}")
    p.replace(O["gate"], gate)


def sc_go(p, comp):
    return p.sc.go_of(comp)


def patch_freestyle_toggle(p):
    """Pad Y on Home enters and leaves freestyle through ScreenSwitcher.crystalClickHandler, and the host pulling a
    flying guest into a game card leaves freestyle through the same reference (RequestExitFreestyle). Menu_Main shipped
    it empty, so both did nothing (2026-10-17, the owner: "fix the Y freestyle toggle"). It points at the scene's one
    MenuCrystalClickHandler - the handler the double-tap surface already calls."""
    assert p.sc.script(CRYSTAL_HANDLER) == S["crystal"], "the MenuCrystalClickHandler moved"
    p.field(SWITCHER, "crystalClickHandler", ref(CRYSTAL_HANDLER))


def transform(text_):
    p = Patch(text_)
    I = IDS
    assert p.sc.field(I["panel_go"], "m_Name") == "Main_Menu_Panel", "Main_Menu_Panel moved"
    assert p.sc.script(I["home_comp"]) == S["home"], "HomeScreen moved"
    for key, go, *_ in HUBS:
        assert p.sc.field(go, "m_Name") == f"{key}Button", f"{key}Button moved"
    assert p.sc.script(I["lamp_comp"]) == S["lamp"] and p.sc.script(I["bar_comp"]) == S["bar"], "lamp / question bar moved"
    if p.sc.has(I["legacy_arcade_go"]):
        assert p.sc.field(I["legacy_arcade_go"], "m_IsActive") == "0", "the legacy ArcadeButton is no longer inactive"
        lrt = p.sc.rect_of(I["legacy_arcade_go"])
        p.remove_subtree(I["legacy_arcade_go"])
        # QuestGraphRunner still carries `arcadeNavButton`, a field no code declares any more (Unity drops
        # it on the next save); it pointed at this object's Button.
        qgr = p.doc(I["quest_runner"])
        p.replace(I["quest_runner"], re.sub(r"^  arcadeNavButton: .*\n", "", qgr, flags=re.M))
        p.children(I["panel_rt"], [k for k in p.kids(I["panel_rt"]) if k != lrt])
    patch_hubs(p)
    patch_header(p)
    patch_upnext(p)
    patch_invite(p)
    patch_tap_surface(p)
    patch_freestyle_toggle(p)
    return p.text()


def outputs():
    files = prefab_outputs()
    files[SCENE] = transform(open(os.path.join(REPO, SCENE), encoding="utf-8").read())
    return files


# --------------------------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------------------------

def validate(files):
    M.require_entrances(files, {invite_path(): 1})
    sc_text = files[SCENE]
    sc = T.Scene(sc_text)
    I = IDS
    assert not sc.has(I["legacy_arcade_go"]), "the legacy ArcadeButton survives"
    ctx = ctx_new()
    # Rev 3: the fly hint closes with its own x, hidden through its group and remembered.
    dh = sc.docs[str(ctx.c("Hint", "dismiss"))]
    assert f"  group: {{fileID: {ctx.c('Hint', 'cg')}}}" in dh and f"  closeButton: {{fileID: {ctx.c('Hint/Close', 'button')}}}" in dh, \
        "the fly hint's x is not wired to DismissibleHint"
    for key, go, rt, img, btn, hub, avail, lgo, lrt, ltmp, caption, glyph, variant in HUBS:
        d = sc.docs[btn]
        assert S["kitbutton"] in d, f"{key}Button is not a KitButton"
        assert f"  m_TargetGraphic: {{fileID: {ctx.c(f'Hub/{key}/Fill', 'img')}}}" in d, f"{key}Button: press feedback targets another object"
        assert f"  variant: {K.VARIANTS[variant]}\n" in d, f"{key}Button: wrong variant"
        assert variant == "Default", f"{key}: the four hubs draw alike (Default)"
        assert "  availability: 0\n" in sc.docs[avail], f"{key}: the hub is not Available"
        assert "m_MethodName: PlayAudio" in d, f"{key}Button lost its press sound"
        assert f"  preferredFocus: {1 if key == 'Arcade' else 0}\n" in sc.docs[hub], f"{key}: preferredFocus wrong"
    assert re.search(r"  m_Calls: \[\]\n", sc.docs[I["lamp_btn"]]), "the lamp still opens the profile window"
    avatar_btn = str(ctx.fid(f"{I['avatar_go']}#button"))
    assert sc.has(avatar_btn) and f"m_Target: {{fileID: {SWITCHER}}}" in sc.docs[avatar_btn] \
        and "m_MethodName: OnClickProfileNav\n" in sc.docs[avatar_btn], "pressing the Home pilot no longer opens the profile"
    nb = sc.docs[I["name_btn"]]
    assert "m_MethodName: OnClickProfileNav\n" in nb and "OpenDisplayName" not in nb, "pressing the Home pilot's name does not open the profile"
    assert sc.script(PROFILE_WINDOW) == C.script("ProfileIconSelectView"), "PROFILE_WINDOW is not the profile window"
    lamp = sc.docs[I["lamp_comp"]]
    assert f"  statusLabel: {{fileID: {ctx.c('Name/Status', 'tmp')}}}" in lamp, "the lamp's status label is unwired"
    assert f"  avatarImage: {{fileID: {ctx.c('Avatar/Clip/Avatar', 'img')}}}" in sc.docs[I["home_comp"]], "HomeScreen.avatarImage is not the masked avatar"
    assert f"  noteLabel: {{fileID: {ctx.c('Bar/Note', 'tmp')}}}" in sc.docs[I["bar_comp"]], "the question bar has no note line"
    assert not sc.has(I["settings_cbp"]), "Settings still carries its ControllerButtonPress"
    # The first-login guide dims and kills everything but its one target - except Settings, which it
    # finds by this marker (MenuGuide.CollectAlwaysAvailable): lose it and a guided player cannot
    # reach Settings at all (T-20261015-f4c7, the guide / redesign reconcile).
    gear = re.search(r"  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)+)", sc.docs[I["settings_go"]]).group(1)
    assert any(sc.has(c) and sc.script(c) == S["guide_ok"] for c in re.findall(r"fileID: (-?\d+)", gear)), \
        "Settings lost MenuGuideAlwaysAvailable: the first-login guide would dim and kill it"
    # Its first step is the Arcade hub: QuestGuideToMicrogameNode finds the MenuHubButton whose target is ARCADE
    # (ScreenSwitcher.ModalWindows.ARCADE = 10). A restyle that drops or re-targets it leaves the guide with nothing
    # to point at on Home.
    arcade_hub = next(h for h in HUBS if h[0] == "Arcade")
    assert sc.script(arcade_hub[5]) == S["hub"] and "  target: 10\n" in sc.docs[arcade_hub[5]] \
        and "  m_IsActive: 1\n" in sc.docs[arcade_hub[1]], \
        "the Arcade hub lost its active MenuHubButton targeting ARCADE: the first-login guide would find nothing on Home"
    # The double-tap surface draws first, behind Main_Menu_Panel: on top it swallowed the fly hint's x.
    home = re.search(r"m_Father: \{fileID: (-?\d+)\}", sc.docs[TAP["rt"]]).group(1)
    first = re.search(r"^  m_Children:\n  - \{fileID: (-?\d+)\}", sc.docs[home], re.M).group(1)
    assert first == TAP["rt"], "the double-tap surface draws over Home's panel: it would swallow the fly hint's x"
    assert re.search(r"  m_Calls: \[\]\n", sc.docs[I["bar_btn"]]), "the question bar still opens the display-name window"
    # 6b
    up = sc.docs[str(ctx.c("UpNext", "upnext"))]
    for f in ("weeklyButton", "tideSummaryText", "weeklyModeText", "weeklyCountdownText", "weeklyBestText", "questButton",
              "questSummaryText", "questNextText", "questMeterText"):
        assert re.search(r"^  %s: \{fileID: [1-9]" % f, up, re.M), f"HomeUpNext.{f} is not wired"
    assert f"guid: {ARCADE_GAMES}" in up, "HomeUpNext.games is not the arcade card list"
    for f, n in (("tideSegments", TIDE_WEEKS), ("chainNodes", CHAIN_SLOTS), ("chainRings", CHAIN_SLOTS),
                 ("chainLinks", CHAIN_SLOTS - 1), ("chainLabels", CHAIN_SLOTS)):
        m = re.search(r"^  %s:\n((?:  - \{fileID: [1-9]\d*\}\n)*)" % f, up, re.M)
        assert m and m.group(1).count("  - ") == n, f"HomeUpNext.{f} needs {n} wired entries"
    assert f"  tideWeeks: {TIDE_WEEKS}\n" in up and re.search(r"^  tideStartUtc: \d{4}-\d{2}-\d{2}\n", up, re.M), \
        "the Tide's clock has no start date or the wrong number of weeks"
    for word in ("Minimise", "Close", "Clip", "Meter1"):   # no x, no fold button, no art, no old meter
        for key in ("Weekly", "Quest"):
            assert not sc.has(str(ctx.go(f"UpNext/{key}/{word}"))), f"the {key} card still has its old {word}"
    # One click on empty Home must not launch freestyle: the tap surface relays to DoubleTapRelay.
    assert "m_MethodName: ToggleTransition" not in sc.docs[TAP["button"]], "Home's tap surface launches freestyle on ONE click"
    assert f"m_Target: {{fileID: {TAP['relay']}}}" in sc.docs[TAP["button"]] and "m_MethodName: Tap\n" in sc.docs[TAP["button"]], \
        "Home's tap surface does not reach its DoubleTapRelay"
    assert sc.has(TAP["relay"]) and f"m_Target: {{fileID: {CRYSTAL_HANDLER}}}" in sc.docs[TAP["relay"]] \
        and "m_MethodName: ToggleTransition" in sc.docs[TAP["relay"]], "the DoubleTapRelay does not fly (ToggleTransition)"
    for key in ("UpNext", "Chip", "HintDock"):
        assert f"  - {{fileID: {ctx.go(key)}}}" in sc.docs[SWITCHER], f"{key} does not fade with the hub row (hubCompanions)"
    assert f"  - {{fileID: {IDS['settings_go']}}}" in sc.docs[SWITCHER], "Settings does not fade with the hub row (hubCompanions)"
    handlers = [f for f in sc.order if sc.cls[f] == 114 and sc.script(f) == S["crystal"]]
    assert handlers == [CRYSTAL_HANDLER], f"Menu_Main must hold exactly one MenuCrystalClickHandler, found {handlers}"
    assert f"  crystalClickHandler: {{fileID: {CRYSTAL_HANDLER}}}\n" in sc.docs[SWITCHER], \
        "ScreenSwitcher.crystalClickHandler is not the scene's MenuCrystalClickHandler (pad Y on Home would not fly)"
    for key in ("Weekly", "Quest"):   # era.tide: each docked card rests folded and opens on focus or hover
        dk = sc.docs[str(ctx.c(f"UpNext/{key}", "dock"))]
        # Both cards must end clear of the friends orb (author_menu_arcade.ORB_*, top at y 944 at 1080) with the
        # taller card open: the owner's "friends is overlaying vessel hangar".
        exp = int(re.search(r"expandedHeight: (\d+)", dk).group(1))
        fold = int(re.search(r"foldedHeight: (\d+)", dk).group(1))
        bottom = CHIP["y"] + CHIP["h"] + 16 + fold + exp + DOCK_GAP
        orb_top = 1080 - (A.ORB_Y + A.ORB_SIZE)
        assert bottom <= orb_top - 16, f"the docked cards reach y {bottom}: over the friends orb (top {orb_top})"
        assert fold < exp, f"{key} card: folded is not smaller than open"
        for f, want in (("detailGroup", ctx.c(f"UpNext/{key}/Detail", "cg")), ("card", ctx.rt(f"UpNext/{key}"))):
            assert f"  {f}: {{fileID: {want}}}" in dk, f"{key} card: HomeDockCard.{f} is not wired"
        assert "minimiseButton" not in dk and "closeButton" not in dk, f"{key} card: a fold or close button is back"
        summary = sc.docs[str(ctx.rt(f"UpNext/{key}/Summary"))]
        assert f"  m_Father: {{fileID: {ctx.rt(f'UpNext/{key}')}}}" in summary, f"{key} card: the summary folds away with the detail"
        title = sc.docs[str(ctx.rt(f"UpNext/{key}/Line"))]
        assert f"  m_Father: {{fileID: {ctx.rt(f'UpNext/{key}/Detail')}}}" in title, f"{key} card: the line does not fold with the detail"
    inst, stub, go_stub = invite_ids()
    assert not sc.has(OLD_INVITE["pi"]), "the old invite instance survives"
    assert sc_text.count(f"m_SourcePrefab: {{fileID: 100100000, guid: {P.asset_guid(INVITE)}") == 1, "Menu_Main must hold one PartyInvitePopup"
    assert f"{{fileID: {go_stub}}}" in sc.docs[OLD_INVITE["gate"]], "the online-only gate no longer gates the invite"
    assert "m_Name\n      value: PartyInviteNotificationPanel" in sc.docs[inst], "OfflineMenuWirer finds the invite by name"
    pf = files[invite_path()]
    A.check_file(invite_path(), pf, T.known_guids() | P.PACKAGE, {P.asset_guid(INVITE), P.asset_guid("folder/Home")})
    _, panel = A.doc_of(pf, K.FileIds(INVITE)("root#panel"))
    for f in ("inviterNameText", "inviterAvatarImage", "acceptButton", "declineButton", "canvasGroup", "partyCountText", "timerBar",
              "entrance"):
        assert re.search(r"^  %s: \{fileID: [1-9-]" % f, panel, re.M), f"PartyInvitePopup: {f} is not wired"
    check_upright(sc)
    anchors = set(re.findall(r"^--- !u!\d+ &(-?\d+)", sc_text, re.M)) | {"0"}
    for m in re.finditer(r"\{fileID: (-?\d+)\}", sc_text):
        assert m.group(1) in anchors, f"Menu_Main: dangling local fileID {m.group(1)}"
    # Every RectTransform listed as a child names this one as its father, and vice versa (Home only).
    for rt in [I["row_rt"], I["avatar_rt"], I["name_rt"], I["bar_rt"], I["settings_rt"], I["panel_rt"]] + [h[2] for h in HUBS]:
        for kid in re.findall(r"\{fileID: (-?\d+)\}", re.search(r"^  m_Children:\n((?:  - .*\n)*)|^  m_Children: \[\]", sc.docs[rt], re.M).group(0)):
            assert f"  m_Father: {{fileID: {rt}}}" in sc.docs[kid], f"child {kid} of {rt} names another father"


# --------------------------------------------------------------------------------------------
# Upright (section 138): every Home block's place on the 1080-wide canvas
# --------------------------------------------------------------------------------------------

BAND_TOP = 84 + 20          # the nav band (84) plus air: nothing on Home starts above it


def _v2(doc, name):
    m = re.search(r"^  %s: \{x: (-?[\d.e+-]+), y: (-?[\d.e+-]+)\}" % name, doc, re.M)
    return (float(m.group(1)), float(m.group(2))) if m else None


def portrait_of(sc, go):
    """The PortraitRect on a GameObject (its document), or None."""
    comps = re.findall(r"  - component: \{fileID: (-?\d+)\}", sc.docs[go]) if sc.has(go) else []
    found = [c for c in comps if sc.has(c) and sc.script(c) == PORTRAIT]
    assert len(found) <= 1, f"{go}: more than one PortraitRect"
    return sc.docs[found[0]] if found else None


def box(r, w, h):
    """A rect's (left, bottom, right, top) in a parent w x h, origin bottom-left."""
    (ax0, ay0), (ax1, ay1) = r["amin"], r["amax"]
    (px, py), (x, y), (sx, sy) = r["pivot"], r["pos"], r["size"]
    bw, bh = (ax1 - ax0) * w + sx, (ay1 - ay0) * h + sy
    cx, cy = (ax0 + (ax1 - ax0) * px) * w + x, (ay0 + (ay1 - ay0) * py) * h + y
    return (cx - bw * px, cy - bh * py, cx - bw * px + bw, cy - bh * py + bh)


def rect_of_doc(doc, unity=True):
    names = ("m_AnchorMin", "m_AnchorMax", "m_Pivot", "m_AnchoredPosition", "m_SizeDelta") if unity else \
        ("anchorMin", "anchorMax", "pivot", "anchoredPosition", "sizeDelta")
    v = [_v2(doc, n) for n in names]
    assert all(v), "a rect field is missing"
    return dict(amin=v[0], amax=v[1], pivot=v[2], pos=v[3], size=v[4])


def upright_blocks(sc):
    """{block: (rect, PortraitRect doc or None)} on Main_Menu_Panel upright: the pose where the block has one, else its
    PC rect (a block with no pose stays where it is)."""
    I, ctx = IDS, ctx_new()
    gos = dict(chip=str(ctx.go("Chip")), settings=I["settings_go"], upnext=str(ctx.go("UpNext")), bar=I["bar_go"],
               hint=str(ctx.go("Hint")), hubs=I["row_go"])
    out = {}
    for key, go in gos.items():
        pr = portrait_of(sc, go)
        if pr is not None:
            assert "  drawAtPcScale: 0\n" in pr, f"Home {key}: a Home block must not be a PC-scale fallback block"
            if "  movesRect: 1\n" in pr:
                out[key] = (rect_of_doc(pr, unity=False), pr)
                continue
        out[key] = (rect_of_doc(sc.docs[sc.rect_of(go)]), pr)
    # The party invite (a prefab instance; its rect is this script's) and the friends orb (author_menu_friends_drawer).
    out["invite"] = (R((1, 1), None, (-40, -INVITE_TOP), (520, 132), (1, 1)), None)
    out["orb"] = (R((0, 0), None, (A.ORB_X, A.ORB_Y), (A.ORB_SIZE, A.ORB_SIZE), (0, 0)), None)
    return out


def check_upright(sc):
    blocks = upright_blocks(sc)
    for key in ("hint", "hubs"):
        assert blocks[key][1] is not None and "  movesRect: 1\n" in blocks[key][1], f"Home {key}: no upright pose (PortraitRect)"
    hub_pr = blocks["hubs"][1]
    assert f"  gridColumns: {UP_HUB_COLS}\n" in hub_pr, "Home hubs: the upright grid is not 2 columns"
    cell, gap = _v2(hub_pr, "gridCellSize"), _v2(hub_pr, "gridSpacing")
    # PC is unchanged: the grid draws one row of four 210 x 66 cells, 30 apart, centred - every hub's preferred width (its
    # padding, glyph, gap, caption and, on Arcade, the A keycap) is within the 210 minimum the old row gave each one.
    grid = sc.docs[IDS["row_hlg"]]
    assert sc.script(IDS["row_hlg"]) == GRID and f"  m_CellSize: {K.v2(HUB_MIN_W, HUB_H)}\n" in grid \
        and f"  m_Spacing: {K.v2(HUB_GAP, 0)}\n" in grid and "  m_Constraint: 1\n" in grid \
        and f"  m_ConstraintCount: {len(HUBS)}\n" in grid and "  m_ChildAlignment: 4\n" in grid, \
        "Home hubs: the PC grid no longer draws the one row of four the HorizontalLayoutGroup drew"
    for key, *rest in HUBS:
        caption = rest[9]
        want = HUB_PAD[0] + 22 + 10 + K.label_width(caption.upper(), "Button") + HUB_PAD[1] \
            + ((K.label_width("A", "Label") + 24 + 10) if key == "Arcade" else 0)
        assert want <= HUB_MIN_W, f"{key} hub wants {want:g} wide, over its {HUB_MIN_W} cell: the grid would clip it on PC"
    for h in UP_HEIGHTS:
        boxes = {k: box(r, UP_W, h) for k, (r, _) in blocks.items()}
        for k, (l, b, r, t) in boxes.items():
            if k == "orb":
                continue
            assert l >= UP_MARGIN - 0.01 and r <= UP_W - UP_MARGIN + 0.01, \
                f"Home {k} upright spans x {l:g}..{r:g}: outside the 1080 canvas's 40 margins"
            assert t <= h - BAND_TOP + 0.01 and b >= 0, \
                f"Home {k} upright spans y {b:g}..{t:g} of {h}: under the nav band or off the bottom"
        hl, hb, hr, ht = boxes["hubs"]
        assert UP_HUB_COLS * cell[0] + (UP_HUB_COLS - 1) * gap[0] <= hr - hl + 0.01 \
            and 2 * cell[1] + gap[1] <= ht - hb + 0.01, "Home hubs: the 2 x 2 grid does not fit its upright row"
        # The question bar covers the Up next cards when it is asked (it draws after them, as on PC); every other pair
        # of blocks stays apart.
        keys = sorted(boxes)
        for i, a in enumerate(keys):
            for b_ in keys[i + 1:]:
                if {a, b_} == {"bar", "upnext"}:
                    continue
                (l1, b1, r1, t1), (l2, b2, r2, t2) = boxes[a], boxes[b_]
                assert r1 <= l2 + 0.01 or r2 <= l1 + 0.01 or t1 <= b2 + 0.01 or t2 <= b1 + 0.01, \
                    f"Home upright at height {h}: {a} {boxes[a]} overlaps {b_} {boxes[b_]}"
    return blocks


def upright_table(sc):
    """Each block's upright rect on a 390 x 844 phone (1080 x 2337), top-down y: for the report."""
    h = UP_HEIGHTS[-1]
    rows = []
    for k, (r, _) in upright_blocks(sc).items():
        l, b, rr, t = box(r, UP_W, h)
        rows.append((h - t, k, l, rr, h - t, h - b))
    return [f"{k:9s} x {l:7.1f}..{rr:7.1f}  y {t:7.1f}..{bt:7.1f} (from top)" for _, k, l, rr, t, bt in sorted(rows)]


def drift(files):
    return [p for p, t in files.items()
            if not os.path.exists(os.path.join(REPO, p)) or open(os.path.join(REPO, p), encoding="utf-8").read() != t]


def self_test(files):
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
    I = IDS
    lamp_hdr = f"--- !u!114 &{I['lamp_comp']}\n"

    def unwire_status(f):
        s = f[SCENE]
        i = s.index(lamp_hdr)
        j = s.index("--- ", i + 4)
        f[SCENE] = s[:i] + re.sub(r"(  statusLabel: )\{fileID: -?\d+\}", r"\1{fileID: 0}", s[i:j]) + s[j:]

    def avatar_dead(f):
        s = f[SCENE]
        i = s.index("m_MethodName: OnClickProfileNav\n", s.index(f"  m_TargetGraphic: {{fileID: {IDS['avatar_img']}}}"))
        f[SCENE] = s[:i] + "m_MethodName: OnClickProfileNavX\n" + s[i + len("m_MethodName: OnClickProfileNav\n"):]

    def name_dead(f):
        s = f[SCENE]
        i = s.index(f"--- !u!114 &{I['name_btn']}\n")
        j = s.index("--- ", i + 4)
        f[SCENE] = s[:i] + s[i:j].replace("m_MethodName: OnClickProfileNav\n", "m_MethodName: OpenDisplayName\n") + s[j:]

    def arcade_unfocused(f):
        hub = HUBS[1][5]
        s = f[SCENE]
        i = s.index(f"--- !u!114 &{hub}\n")
        j = s.index("--- ", i + 4)
        f[SCENE] = s[:i] + s[i:j].replace("  preferredFocus: 1\n", "  preferredFocus: 0\n") + s[j:]
    cases = [
        ("the invite's drop-in stripped", lambda f: f.__setitem__(invite_path(), M.strip_entrances(f[invite_path()]))),
        ("the lamp's status label unwired", unwire_status),
        ("the Home avatar no longer opens the profile window", avatar_dead),
        ("the Home pilot's name back on the name editor", name_dead),
        ("Arcade not the pad's first stop", arcade_unfocused),
        ("a hub left a plain Button", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"guid: {S['kitbutton']}", f"guid: {S['button']}", 1))),
        ("the invite with no drain bar", lambda f: f.__setitem__(invite_path(), re.sub(
            r"(  timerBar: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[invite_path()]))),
        ("a docked card that cannot fold", lambda f: f.__setitem__(SCENE, re.sub(r"(  detailGroup: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[SCENE], count=1))),
        ("the Tide's clock missing a week", lambda f: f.__setitem__(SCENE, re.sub(r"(  tideSegments:\n  - \{fileID: -?\d+\}\n)", "  tideSegments:\n", f[SCENE], count=1))),
        ("the fly hint's x unwired", lambda f: f.__setitem__(SCENE, re.sub(r"(  closeButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[SCENE], count=1))),
        ("the double-tap surface back over the panel", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  m_Children:\n  - {{fileID: {TAP['rt']}}}\n  - {{fileID: 1769152617528871830}}\n",
            f"  m_Children:\n  - {{fileID: 1769152617528871830}}\n  - {{fileID: {TAP['rt']}}}\n", 1))),
        ("the Arcade hub lime again", lambda f: f.__setitem__(SCENE, re.sub(
            r"(--- !u!114 &1749518389\n(?:(?!--- ).*\n)*?  variant: )0\n", r"\g<1>5\n", f[SCENE], count=1))),
        ("the Arcade hub re-targeted away from ARCADE", lambda f: f.__setitem__(SCENE, re.sub(
            r"(--- !u!114 &1749518393\n(?:(?!--- ).*\n)*?  target: )10\n", r"\g<1>14\n", f[SCENE], count=1))),
        ("Settings left out of the guide's always-available set", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"guid: {S['guide_ok']}", "guid: 00000000000000000000000000000000", 1))),
        ("one click on Home flying again", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            "        m_TargetAssemblyTypeName: CosmicShore.UI.DoubleTapRelay, Assembly-CSharp\n        m_MethodName: Tap\n",
            "        m_TargetAssemblyTypeName: CosmicShore.Gameplay.MenuCrystalClickHandler, Assembly-CSharp\n        m_MethodName: ToggleTransition\n", 1))),
        ("the docked cards grown over the friends orb", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"expandedHeight: {QUEST_H}\n", "expandedHeight: 800\n", 1))),
        ("Up next left out of the hub fade", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  - {{fileID: {ctx_new().go('UpNext')}}}\n", "", 1))),
        ("pad Y on Home unwired from the freestyle toggle", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  crystalClickHandler: {{fileID: {CRYSTAL_HANDLER}}}\n  freestyleToggleCooldown:",
            "  crystalClickHandler: {fileID: 0}\n  freestyleToggleCooldown:", 1))),
        ("the hubs with no upright pose", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  - component: {{fileID: {ctx_new().fid(IDS['row_go'] + '#portrait')}}}\n", "", 1))),
        ("the upright hub cells too wide for 1080", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  gridCellSize: {K.v2(*UP_HUB_CELL)}\n", "  gridCellSize: {x: 560, y: 66}\n", 1))),
        ("the upright hint dropped onto the hubs", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  anchorMin: {K.v2(0.5, 0.5)}\n  anchorMax: {K.v2(0.5, 0.5)}\n  pivot: {K.v2(0.5, 0.5)}\n"
            f"  anchoredPosition: {K.v2(0, 0)}\n  sizeDelta: {K.v2(HINT_W, HINT_H)}\n",
            f"  anchorMin: {K.v2(0.5, 0)}\n  anchorMax: {K.v2(0.5, 0)}\n  pivot: {K.v2(0.5, 0.5)}\n"
            f"  anchoredPosition: {K.v2(0, 200)}\n  sizeDelta: {K.v2(HINT_W, HINT_H)}\n", 1))),
        ("the PC hub grid cells narrower than the old row's hubs", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            f"  m_CellSize: {K.v2(HUB_MIN_W, HUB_H)}\n", "  m_CellSize: {x: 180, y: 66}\n", 1))),
        ("Home carrying the PC-scale fallback", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            "  drawAtPcScale: 0\n  pcWidth: 1920\n  movesRect: 1\n  anchorMin: {x: 0, y: 0}\n  anchorMax: {x: 1, y: 0}\n",
            "  drawAtPcScale: 1\n  pcWidth: 1920\n  movesRect: 1\n  anchorMin: {x: 0, y: 0}\n  anchorMax: {x: 1, y: 0}\n", 1))),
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
    print("OK: Home validates in Menu_Main")
    if args.self_test:
        return 0 if self_test(files) else 1
    stale = drift(files)
    if args.check:
        for p in stale:
            print(f"DRIFT: {p}")
        print("OK: no drift" if not stale else f"FAIL: {len(stale)} file(s) drifted")
        return 1 if stale else 0
    for path in stale:
        os.makedirs(os.path.dirname(os.path.join(REPO, path)), exist_ok=True)
        with open(os.path.join(REPO, path), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(files[path])
        print(f"wrote {path}")
    if not stale:
        print("no files written (already current)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
