#!/usr/bin/env python3
"""
Author ITEM 4 of the style-B menu redesign - the GAME CONFIGURE windows - as prefabs, and wire them
into ArcadeGameConfigureModal.prefab and Menu_Main.unity (Docs/MENU_REDESIGN_B.md section 13; the
approved Configure, ConfigureArena and ConfigureMaelstrom boards on the "Menu Redesign B" canvas).

    Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/
        ConfigureSeatChip.prefab       one seat row under a domain: DomainAvatarChip - avatar, name,
                                       role, the AI kick button (the modal's chipPrefab)
        ConfigureAbilityRow.prefab     one controls row: VesselControlRow - icon, petal, name, glyph
        ConfigurePoolRow.prefab        one Maelstrom pool row: MaelstromPoolEntry
        ConfigureIntensityNode.prefab  one intensity node: KitIntensityNode on a KitTile - numeral,
                                       caption, bar meter, lock + goal, and its route stub
        ConfigureDomainColumn.prefab   one domain column: KitDomainTile - tile, seat strip, open seat
                                       with "+ AI" (decision Q2)
        ConfigureHullTile.prefab       one hull of the Arena hull strip: KitHullTile on a KitTile
        ConfigureView.prefab           the arcade card window body: MinigameLaunchPanel
        ConfigureArenaView.prefab      the Arena window body: ArenaLaunchPanel (hull strip + Claim)
        ConfigureMaelstromView.prefab  the Maelstrom window body: MaelstromLaunchPanel (clip, format,
                                       pool)

    The three views are built by ONE builder (build_view) with a per-window variant, because each
    root carries a different launch-panel CLASS - which a Prefab Variant cannot change. Everything
    they share is a nested prefab (the node, the column, the chip, the rows), so a change to any part
    lands once.

    ArcadeGameConfigureModal.prefab: Content's old Border and ConfigurationContent subtrees are
    replaced by one ConfigureView instance; the modal's ModalType moves 10 -> 1 (ARCADE_GAME_CONFIGURE:
    10 is the Arcade window's own, so one B press closed both); selectedGame* point into the view;
    the hidden steppers are dropped; chipPrefab is ConfigureSeatChip; launchPanels[1] is the view.

    Menu_Main.unity: the instance's overrides that named retired objects are dropped and launchPanels
    [0] / [2] point at the new Arena / Maelstrom panels; the Arena and Maelstrom windows' Content is
    replaced the same way, with each panel's hostModal set to its own window's modal copy.

STANDING DOWN. The migrations (deleting the old subtrees) run only while those subtrees exist; after
that the script re-emits the documents it owns and validates the wiring AS COMMITTED on every run,
--check included.

    python3 Tools/Build/author_menu_configure.py              # write
    python3 Tools/Build/author_menu_configure.py --check      # fail if any output drifted
    python3 Tools/Build/author_menu_configure.py --self-test  # planted defects must all be caught
"""

import argparse
import hashlib
import math
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load("author_menu_arcade")         # node emitter (rotation, added comps), part helpers
K = A.K                                 # node model, component bodies, tokens, roles
T = A.T                                 # Scene, stub writers
H = A.H                                 # text / label / le / canvas_group / themed
M = _load("menu_b_motion")              # revision-2 motion + surfaces
SP = _load("author_ui_kit_sprites")     # the kit sprites' shapes (the card's cradle)

REPO = K.REPO
SCENE = "Assets/_Scenes/Menu_Main.unity"
MODAL_PREFAB = "Assets/_Prefabs/ArcadeGameConfigureModal.prefab"
OUT_DIR = "Assets/_Prefabs/UI Elements/Main Menu Screens/Configure"
MASK63 = 0x7FFFFFFFFFFFFFFF

N, STRETCH, R, tok = K.Node, K.STRETCH, K.rect, K.tok
text, label, le, canvas_group, themed = H.text, H.label, H.le, H.canvas_group, H.themed
ref, mono, refs = A.ref, A.mono, A.refs
image_node, art_node, ring_node, frame_nodes, label_e = A.image_node, A.art_node, A.ring_node, A.frame_nodes, A.label_e


def script(cls, folder="Assets/_Scripts"):
    """A project script's guid, found by its class declaration (never recalled)."""
    for root, _, files in os.walk(os.path.join(REPO, folder)):
        for f in files:
            if f == cls + ".cs":
                return K.meta_guid(os.path.relpath(os.path.join(root, f), REPO))
    raise AssertionError(f"no script {cls}.cs")


S = dict(
    popup=script("VesselInfoPopup"),
    minigame=script("MinigameLaunchPanel"), aipicker=script("AIDifficultyPicker"), arena=script("ArenaLaunchPanel"), maelstrom=script("MaelstromLaunchPanel"),
    briefing=script("GameBriefingView"), objective=script("ObjectiveBoxView"), preview=script("ModePreviewWindow"),
    toast=script("PreviewMicroToast"), favorite=script("FavoriteIcon"), controls=script("VesselControlsPanel"),
    row=script("VesselControlRow"), video=script("ModeVideoView"), pool=script("MaelstromPoolListView"), setchip=script("MaelstromGameSetChip"),
    pool_entry=script("MaelstromPoolEntry"), brief=script("ArcadeGameBrief"), flower=K.kit_script("KitElementFlower"),
    chip=script("DomainAvatarChip"),
    lbpanel=script("WeeklyChallengeLeaderboardPanel"), lbmodal=script("WeeklyChallengeLeaderboardModal"),
    podium=script("LeaderboardPodiumSlot"), band=script("LeaderboardRewardBand"), node=script("KitIntensityNode"),
    dtile=script("KitDomainTile"), hull=script("KitHullTile"), close=script("ModalWindowCloseButton"),
    modal=script("ArcadeGameConfigureModal"), audio=script("MenuAudio"), cinema=script("ConfigureCinema"),
    fit=script("ConfigurePilotsFit"),
    kt=K.kit_script("KitText"), th=K.kit_script("KitThemedGraphic"), button=K.kit_script("KitButton"),
    tile=K.kit_script("KitTile"), cover=K.kit_script("KitCoverImage"), entrance=K.kit_script("KitEntrance"),
    ambient=K.kit_script("KitAmbient"), spark=K.kit_script("KitSpark"), shake=K.kit_script("KitShake"),
    lineup=script("ConfigureSeatLineup"), pedestal=script("ConfigureSeatPedestal"),
    seatcard=script("ConfigureSeatCard"), crewstage=script("ConfigureCrewStage"),
    stepper=script("IntensityStepper"), pip=script("KitIntensityPip"), gradient=K.kit_script("KitGradient"),
)
RAW_IMAGE = "1344c3c82d62a2a41a3576d8abb8e3ea"
GRID_LAYOUT = "8a8695521f0d02e499659fee002a26c2"   # UnityEngine.UI.GridLayoutGroup
PACKAGE = A.PACKAGE | {RAW_IMAGE, M.RECT_MASK_2D, GRID_LAYOUT}

# --- data assets (read off the shipped wiring the rebuild replaces) ------------------------------
INTENSITY_VAR = "490485287c38a2f4e9178566394efd69"       # the IntVariable every intensity button writes
COLOR_SET = "8d1c1bdcb636a424d9c54fbd1afc952f"           # ThemeManagerDataContainer.ColorSet
VESSEL_PREFABS = "05f8f1205bd90e14b8e59cf78da1a6f2"      # VesselControlsPanel.vesselPrefabs
OMNI_ICON = K.meta_guid("Assets/_Graphics/ElementIcons/OmniCrystal_Active.png")   # VesselControlsPanel.omniIcon
# VesselControlsPanel.elementShapes, Charge..Time: the element's SHAPE, the Codex's icon, never the HUD petal (Shombith,
# 2026-11-02: "use the correct icons for elements, check codex for that").
ELEMENT_SHAPES = [K.meta_guid(f"Assets/_Graphics/ElementShapes/{e}_label.png")
                  for e in ("charge_pentagon", "mass_triangle", "space_kite", "time_diamond")]
TOURNAMENT = "f1738a31735a43a196f1b3a711c91947"          # MaelstromData.asset
ARENA_ROSTER = "45f4a55e49b44cc7ac47e0bf96411234"        # ArenaGames.asset
STAR_ON, STAR_OFF = "09f81e9c4fc304748819eca2110c75c0", "2f19932d871d57543a48ef3270061ffb"
SQUIRREL_ICON = K.VESSEL_ICON["Squirrel"]               # placeholder art until the card binds
AVATAR_PLACEHOLDER = A.AVATAR_PLACEHOLDER
AI_PROFILES = "32e9d97079547024991d0d39d1417f69"          # MainAIProfileList.asset (the AI roster's portraits)

PART_PREFABS = ("ConfigureSeatChip", "VesselInfoCard", "ConfigureAbilityRow", "ConfigurePoolRow", "ConfigureIntensityNode",
                "ConfigureDomainColumn", "ConfigureHullTile", "ConfigureSeatPedestal")
VIEW_PREFABS = ("ConfigureView", "ConfigureArenaView", "ConfigureMaelstromView")
BOARD_PREFABS = ("LeaderboardRow", "LeaderboardView")
PREFABS = PART_PREFABS + VIEW_PREFABS + BOARD_PREFABS

DOMAINS = (("Jade", 1), ("Ruby", 2), ("Gold", 4))         # Domains enum values (Blue = 3 is never drawn)


def asset_guid(name):
    return hashlib.md5(f"CosmicShore/MenuB/assets/{name}".encode()).hexdigest()


def prefab_guid(name):
    return asset_guid(name) if name in PREFABS else A.prefab_guid(name)


def prefab_path(name):
    return f"{OUT_DIR}/{name}.prefab"


def derived(src, pid):
    return (int(src) ^ int(pid)) & MASK63


def TL(x, y, w, h):
    """A rect placed by its top-left corner inside a top-left-anchored parent."""
    return R((0, 1), None, (x, -y), (w, h), (0, 1))


def TR(x, y, w, h):
    """A rect placed by its top-right corner, `x` in from the parent's right edge."""
    return R((1, 1), None, (-x, -y), (w, h), (1, 1))


# --------------------------------------------------------------------------------------------
# Node model: instances of this script's prefabs, added GameObjects, stubs for nested refs
# --------------------------------------------------------------------------------------------

class Inst(K.Instance):
    """A nested prefab instance that may carry added components and added GameObjects."""

    def __init__(self, key, prefab_key, name, r, mods=(), added=(), added_nodes=()):
        super().__init__(key, prefab_key, prefab_guid(prefab_key), name, r, mods)
        self.added = list(added)
        self.added_nodes = list(added_nodes)


STUB_KIND = {"go": (1, None), "rt": (224, None), "tmp": (114, K.TMP_UGUI), "img": (114, K.IMAGE),
             "raw": (114, RAW_IMAGE), "kt": (114, S["kt"]), "button": (114, S["button"]), "tile": (114, S["tile"]),
             "node": (114, S["node"]), "dtile": (114, S["dtile"]), "hull": (114, S["hull"]), "chip": (114, S["chip"]),
             "row": (114, S["row"]), "entry": (114, S["pool_entry"]), "cg": (225, None),
             "minigame": (114, S["minigame"]), "arena": (114, S["arena"]), "maelstrom": (114, S["maelstrom"]),
             "briefing": (114, S["briefing"]), "favorite": (114, S["favorite"]),
             "lbpanel": (114, S["lbpanel"]), "pedestal": (114, S["pedestal"])}


def stub_doc(fid, comp, src, guid, pid):
    cls, scr = STUB_KIND[comp]
    if cls == 1:
        return T.stub_go(fid, src, guid, pid)
    if cls == 114:
        return T.stub_mono(fid, src, guid, pid, scr)
    name = {224: "RectTransform", 225: "CanvasGroup"}[cls]
    return (f"--- !u!{cls} &{fid} stripped\n{name}:\n  m_CorrespondingSourceObject: {K.ref(src, guid)}\n"
            f"  m_PrefabInstance: {{fileID: {pid}}}\n  m_PrefabAsset: {{fileID: 0}}\n")


class Ctx(A.PCtx):
    def iref(self, inst_key, src_key):
        prefab = self.instances[inst_key]
        src = K.source_fid(prefab, src_key)
        pid = self.fid(inst_key + "#inst")
        fid = derived(src, pid)
        self.stubs.setdefault(fid, stub_doc(fid, src_key.split("#")[1], src, prefab_guid(prefab), pid))
        return fid

    def register(self, node):
        for ch in node.children:
            if A.is_instance(ch):
                self.instances[ch.key] = ch.prefab_key
                for added in getattr(ch, "added_nodes", []):
                    self.register_node(added)
            else:
                self.register(ch)

    def register_node(self, node):
        self.register(node)


_ARCADE_EMIT_INSTANCE = A.emit_instance


def emit_instance(ctx, inst, parent_rt, out):
    """A.emit_instance, plus m_AddedGameObjects: children parented under the instance root."""
    tmp = []
    _ARCADE_EMIT_INSTANCE(ctx, inst, parent_rt, tmp)
    nodes = getattr(inst, "added_nodes", [])
    if nodes:
        root_rt_src = K.source_fid(inst.prefab_key, "root#rt")
        stub_rt = ctx.fid(inst.key + "#stub")
        lines = "".join(f"    - targetCorrespondingSourceObject: {K.ref(root_rt_src, inst.prefab_guid)}\n"
                        f"      insertIndex: -1\n      addedObject: {{fileID: {ctx.rt(n.key)}}}\n" for n in nodes)
        tmp[0] = tmp[0].replace("    m_AddedGameObjects: []\n", "    m_AddedGameObjects:\n" + lines)
        for n in nodes:
            emit_node(ctx, n, stub_rt, tmp)
    out.extend(tmp)


def emit_node(ctx, node, parent_rt, out):
    """A.emit_node, routing instances through this script's emit_instance."""
    saved = A.emit_instance
    A.emit_instance = emit_instance
    try:
        A.emit_node(ctx, node, parent_rt, out)
    finally:
        A.emit_instance = saved


def prefab_text(root, file_key):
    ctx = Ctx(file_key)
    ctx.register(root)
    out = []
    emit_node(ctx, root, 0, out)
    return K.unity_empty_scalars(K.HEADER + "".join(out) + "".join(ctx.stubs.values()))


# --------------------------------------------------------------------------------------------
# Small builders
# --------------------------------------------------------------------------------------------

def c(node_key, comp):
    return lambda ctx: ctx.c(node_key, comp)


def ir(inst_key, src_key):
    return lambda ctx: ctx.iref(inst_key, src_key)


def kt_ref(node_key):
    return c(node_key, "kt")


def themed_line(parent, key, name, r, token, alpha=1.0, layout=None):
    return image_node(parent, key, name, r, token, alpha=alpha, layout=layout)


def raw_image(color=(1.0, 1.0, 1.0, 1.0), raycast=False, enabled=True):
    def body(ctx, go):
        return K.mono(go, RAW_IMAGE,
                      "  m_Material: {fileID: 0}\n"
                      f"  m_Color: {K.col(color)}\n  m_RaycastTarget: {1 if raycast else 0}\n"
                      "  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}\n  m_Maskable: 1\n"
                      "  m_OnCullStateChanged:\n    m_PersistentCalls:\n      m_Calls: []\n"
                      "  m_Texture: {fileID: 0}\n  m_UVRect:\n    serializedVersion: 2\n"
                      "    x: 0\n    y: 0\n    width: 1\n    height: 1\n", enabled=enabled)
    return body


def plain_button(target_img, nav=3):
    """A uGUI Button (transition None) whose target graphic is `target_img`."""
    return lambda ctx, go: mono(go, A.BUTTON,
                                A.selectable(nav).replace("  m_Transition: 1\n", "  m_Transition: 0\n")
                                + f"  m_TargetGraphic: {ref(target_img(ctx))}\n" + A.calls([]))


def chip_node(parent, key, name, caption, kt_driven=False):
    """A summary chip: slivered frame, one Label, sized by its text (HLG + fitter)."""
    n = parent.child(N(key, name, R((0, 0.5), None, (0, 0), (K.label_width(caption, "Label") + 20, 26), (0, 0.5))))
    H.framed(n, key, 10, "SurfaceVeryDark", "SurfaceDark")
    lab = n.child(N(f"{key}/Label", "Label", R(size=(K.label_width(caption, "Label"), K.line_height("Label")))))
    label(lab, caption, "Label", "TextLight")
    n.add("hlg", 114, K.hv_layout(False, (10, 10, 5, 5), 0, 4, (1, 1), (0, 0))).add("csf", 114, K.fitter(2, 2))
    return n


def section_label(parent, key, name, caption, r, token="TextLight", align="left"):
    return label(parent.child(N(key, name, r)), caption, "Label", token, align=align)


# --------------------------------------------------------------------------------------------
# ConfigureSeatChip.prefab - one seat row (206 x 40)
# --------------------------------------------------------------------------------------------

COL_W, SEAT_H, TILE_H = 206, 40, 62
COL_SPACING, STRIP_PAD, STRIP_GAP = 6, 4, 6   # a domain column's rows: tile, seat strip (its own top inset), open seat
SEAT_MIN = 32             # a tightened seat row (ConfigurePilotsFit) never gets shorter than its 32 x 32 kick button
ROW_GAP_COMPACT = 2       # the gap between a crowded column's rows


NAME_RIGHT = 108          # the name stops here (from the right): role, (i) and the X live beyond it
ROLE_RIGHT, ROLE_W = 64, 44
INFO_RIGHT, INFO_SIZE = 40, 22


def build_seat_chip():
    root = N("root", "ConfigureSeatChip", R(size=(COL_W, SEAT_H)))
    frame_nodes(root, "Frame", 10, "SurfaceVeryDark", "SurfaceDark")
    outline = image_node(root, "LocalOutline", "LocalOutline", STRETCH, "ControlActive",
                         K.kit_sprite("kit_sliver10_line2"), sliced=True)
    outline.active = False
    outline.add("le", 114, le(ignore=True))
    _, x = A.avatar_nodes(root, "Avatar", 28, x=8)
    left = x + 8
    label_e(root.child(N("Name", "Name", R((0, 0.5), (1, 0.5), ((left - NAME_RIGHT) / 2, 0), (-(left + NAME_RIGHT), 22)))),
            "Pilot", "Body", "TextLight", align="left", driven=False)
    label(root.child(N("Role", "Role", R((1, 0.5), None, (-ROLE_RIGHT, 0), (ROLE_W, 18), (1, 0.5)))),
          "Pilot", "Label", "NeutralLightest", align="right")
    # Rev 5 (Yash's AI seat info in style B): the (i) is a small hex in the row, left of the X.
    info = root.child(N("Info", "Info", R((1, 0.5), None, (-INFO_RIGHT, 0), (INFO_SIZE, INFO_SIZE), (1, 0.5))))
    info.active = False
    info.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_hex_fill"), raycast=True, preserve=True)) \
        .add("th", 114, themed("SurfaceVeryDark"))
    image_node(info, "Info/Line", "Line", STRETCH, "ControlActive", K.kit_sprite("kit_hex_line2"), preserve=True)
    label(info.child(N("Info/Glyph", "Glyph", STRETCH)), "i", "Label", "ControlActive", align="center")
    info.add("button", 114, plain_button(c("Info", "img"))).add("audio", 114, A.menu_audio(2))
    # The hover: the row stays its size; the hull's name takes the place of the name and the role
    # (DomainAvatarChip.hoverReplacesText) and the row's edge lights.
    hover = root.child(N("HoverName", "HoverName", STRETCH))
    hover.active = False
    hover.add("cr", 222, K.canvas_renderer()).add("tmp", 114, hover_text()) \
        .add("kt", 114, K.kit_text("Label", "ControlActive"))
    image_node(hover, "HoverName/Edge", "Edge", STRETCH, "ControlActive", K.kit_sprite("kit_sliver10_line2"), sliced=True)
    kick = A.small_button("Kick", "Kick", "Cancel", None, (1, 0.5), (1, 0.5), icon="chrome_close")
    kick.rect = R((1, 0.5), None, (-4, 0), (32, 32), (1, 0.5))
    kick.active = False
    root.children.append(kick)
    root.add("chip", 114, lambda ctx, go: mono(go, S["chip"],
             f"  avatarImage: {ref(ctx.c('Avatar/Icon', 'img'))}\n"
             f"  localPlayerOutline: {ref(ctx.go('LocalOutline'))}\n"
             f"  nameText: {ref(ctx.c('Name', 'tmp'))}\n"
             f"  roleText: {ref(ctx.c('Role', 'tmp'))}\n"
             f"  kickButton: {ref(ctx.iref('Kick', 'root#button'))}\n"
             "  hullPickButton: {fileID: 0}\n"
             f"  infoButton: {ref(ctx.c('Info', 'button'))}\n"
             f"  hoverLabel: {ref(ctx.c('HoverName', 'tmp'))}\n"
             "  hoverScale: 1\n  hoverSeconds: 0.12\n  hoverReplacesText: 1\n"))
    root.add("le", 114, le(ph=SEAT_H, pw=COL_W))
    root.add("in", 114, M.entrance("Rise", by_sibling=True, distance=8))
    root.add("cg", 225, canvas_group(True))
    return root


def hover_text():
    """The hull's name over the name + role slot: the TMP spans the row (so its Edge child outlines the whole
    row) and its margins keep the words between the avatar and the (i)."""
    base = text("SPARROW", "Label", tok("ControlActive"), align="left")
    left = 8 + 28 + 8
    return lambda ctx, go: base(ctx, go).replace("  m_margin: {x: 0, y: 0, z: 0, w: 0}\n",
                                                f"  m_margin: {{x: {left}, y: 0, z: {ROLE_RIGHT}, w: 0}}\n")


# --------------------------------------------------------------------------------------------
# ConfigureAbilityRow.prefab - one controls row (396 x 34)
# --------------------------------------------------------------------------------------------

ROW_W = 396


CTRL_NAME_RIGHT = 44          # the control's glyph / key label (32 + air)
CTRL_COLS = 2                 # the controls grid: two wide columns, so each ability's name reads whole


def build_ability_row():
    root = N("root", "ConfigureAbilityRow", R(size=(ROW_W, 34)))
    root.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", by_sibling=True, distance=8))
    art_node(root, "Icon", "Icon", R((0, 0.5), None, (13, 0), (26, 26)), K.kit_sprite("kit_hex_fill"), preserve=True)
    petal = art_node(root, "Petal", "Petal", R((0, 0.5), None, (24, -8), (12, 12)), None, preserve=True)
    petal.active = False
    # Section 83 (Shombith, 2026-10-26: "texts for controls are tooooo small"): the name takes the cell up to the
    # control's glyph (it lost 96 to a description that is never shown), so it reads whole instead of "Skyburst ...".
    label_e(root.child(N("Name", "Name", R((0, 0.5), (1, 0.5), ((36 - CTRL_NAME_RIGHT) / 2, 0), (-(36 + CTRL_NAME_RIGHT), 22)))),
            "Ability", "Body", "TextLight", align="left")
    desc = label_e(root.child(N("Description", "Description", R((1, 0.5), None, (-44, 0), (140, 18), (1, 0.5)))),
                   "", "BodySmall", "NeutralLightest", align="right")
    desc.active = False
    glyph = art_node(root, "Glyph", "Glyph", R((1, 0.5), None, (-4, 0), (32, 22), (1, 0.5)), None, preserve=True)
    glyph.active = False
    key = root.child(N("KeyLabel", "KeyLabel", R((1, 0.5), None, (-4, 0), (36, 22), (1, 0.5))))
    label(key, "", "Label", "NeutralLightest", align="right")
    key.active = False
    root.add("row", 114, lambda ctx, go: mono(go, S["row"],
             f"  icon: {ref(ctx.c('Icon', 'img'))}\n"
             f"  elementPetal: {ref(ctx.c('Petal', 'img'))}\n"
             f"  nameText: {ref(ctx.c('Name', 'tmp'))}\n"
             f"  descriptionText: {ref(ctx.c('Description', 'tmp'))}\n"
             f"  chipGlyph: {ref(ctx.c('Glyph', 'img'))}\n"
             f"  chipLabel: {ref(ctx.c('KeyLabel', 'tmp'))}\n"
             "  highlightScale: 1.1\n  restAlpha: 0.55\n  demonstrateCooldown: 1\n"))
    root.add("le", 114, le(ph=34))
    return root


# --------------------------------------------------------------------------------------------
# ConfigurePoolRow.prefab - one dealt game of the Maelstrom's wall, as a poster (356 x 274)
# Rev 166 B (Docs/MENU_REDESIGN_B.md section 260; Shombith 2026-12-02): the game's card picture with its element's
# flower top left and its hull top right, then its name, "HULL · ELEMENT" and its one short line (ArcadeGameBrief).
# The file keeps its name and guid (MaelstromPoolListView.rowPrefab); it was a 44-tall list row until Rev 166.
# --------------------------------------------------------------------------------------------

POSTER_W, POSTER_H, POSTER_ART_H, POSTER_PAD = 356, 274, 160, 16


def build_pool_row():
    root = N("root", "ConfigurePoolRow", R(size=(POSTER_W, POSTER_H)))
    root.add("cg", 225, canvas_group(True))
    H.framed(root, "Frame", 14, "SurfaceVeryDark", "SurfaceDark")
    across = lambda y, h, pad=POSTER_PAD: R((0, 1), (1, 1), (0, -y), (-2 * pad, h), (0.5, 1))
    clip = root.child(N("ArtClip", "ArtClip", across(1, POSTER_ART_H, 1)))
    clip.add("mask", 114, A.rect_mask()).add("cover", 114, lambda ctx, go: mono(go, S["cover"],
             f"  image: {ref(ctx.c('ArtClip/Art', 'img'))}\n  overscan: 1\n"))
    art = clip.child(N("ArtClip/Art", "Art", STRETCH))
    art.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(K.WHITE))
    image_node(clip, "ArtClip/Fade", "Fade", R((0, 0), (1, 0), (0, 40), (0, 80)), "SurfaceVeryDark", K.kit_sprite("kit_fade_v"))
    H.element_flower(root, "Flower", "Flower", TL(12, 12, 40, 40), "Charge", active=False)
    hull = root.child(N("Hull", "Hull", TR(12, 10, 96, 54)))
    hull.add("cr", 222, K.canvas_renderer()).add("img", 114, hidden_image(K.WHITE, None, preserve=True))
    label_e(root.child(N("Name", "Name", across(POSTER_ART_H + 10, 30))), "Game", "H3", "TextLight", driven=True)
    label_e(root.child(N("Detail", "Detail", across(POSTER_ART_H + 44, 18))), "HULL", "Label", "NeutralLightest", driven=True)
    short = root.child(N("Short", "Short", across(POSTER_ART_H + 66, POSTER_H - POSTER_ART_H - 66 - 8)))
    short.add("cr", 222, K.canvas_renderer()) \
        .add("tmp", 114, text("", "BodySmall", tok("TextLight"), valign="top", wrap=True)) \
        .add("kt", 114, K.kit_text("BodySmall", "TextLight", driven=True))
    root.add("brief", 114, lambda ctx, go: mono(go, S["brief"],
             f"  art: {ref(ctx.c('ArtClip', 'cover'))}\n"
             f"  nameText: {ref(ctx.c('Name', 'tmp'))}\n"
             f"  shortText: {ref(ctx.c('Short', 'tmp'))}\n"
             f"  detailText: {ref(ctx.c('Detail', 'tmp'))}\n"
             "  detailLine: \"{hull} \\xB7 {element}\"\n  detailNoElementLine: '{hull}'\n"
             f"  hullImage: {ref(ctx.c('Hull', 'img'))}\n"
             "  hullText: {fileID: 0}\n  hullLine: \n  anyHullName: Any vessel\n"
             f"  flower: {ref(ctx.c('Flower', 'flower'))}\n"
             "  elementText: {fileID: 0}\n  elementLine: \n"
             "  elementNames:\n  - Charge\n  - Mass\n  - Space\n  - Time\n  elementJoin: '-'\n"))
    root.add("entry", 114, lambda ctx, go: mono(go, S["pool_entry"],
             "  icon: {fileID: 0}\n  nameText: {fileID: 0}\n  detailText: {fileID: 0}\n  lockedText: {fileID: 0}\n"
             f"  brief: {ref(ctx.c('root', 'brief'))}\n"
             "  lockedFormat: Intensity {0}\n  neverUnlockedText: Not in pool\n"
             "  detailFormat: TIER {0}  -  {1}\n  lockedAlpha: 0.4\n"))
    root.add("in", 114, M.entrance("Rise", by_sibling=True, distance=8))
    return root


# --------------------------------------------------------------------------------------------
# ConfigureIntensityNode.prefab - one intensity node (150 x 148) and its route stub
# --------------------------------------------------------------------------------------------

NODE_W, NODE_H, STUB_H = 150, 148, 26
BAR_HEIGHTS = (14, 22, 30, 38)


# IntensitySelectButton's legacy fields: empty sprites and colours (the style-B subclasses draw instead), and the
# shared IntVariable every intensity button writes.
INTENSITY_LEGACY = ("  BorderImage: {fileID: 0}\n  IntensityImage: {fileID: 0}\n  IntensityText: {fileID: 0}\n"
                    "  BorderSpriteSelected: {fileID: 0}\n  BorderSpriteUnselected: {fileID: 0}\n"
                    "  IntensityOneSpriteSelected: {fileID: 0}\n  IntensityOneSpriteUnselected: {fileID: 0}\n"
                    "  IntensityTwoSpriteSelected: {fileID: 0}\n  IntensityTwoSpriteUnselected: {fileID: 0}\n"
                    "  IntensityThreeSpriteSelected: {fileID: 0}\n  IntensityThreeSpriteUnselected: {fileID: 0}\n"
                    "  IntensityFourSpriteSelected: {fileID: 0}\n  IntensityFourSpriteUnselected: {fileID: 0}\n"
                    "  IntensityColorSelected:\n    serializedVersion: 2\n    rgba: 4294967295\n"
                    "  IntensityColorUnselected:\n    serializedVersion: 2\n    rgba: 4294967295\n"
                    "  IntensityColorActive:\n    serializedVersion: 2\n    rgba: 4294967295\n"
                    "  IntensityColorInactive:\n    serializedVersion: 2\n    rgba: 4294967295\n"
                    "  IntensityColorLocked:\n    serializedVersion: 2\n    rgba: 4282137720\n"
                    f"  selectedIntensityCount: {K.ref(11400000, INTENSITY_VAR, 2)}\n")


def build_intensity_node():
    root = N("root", "ConfigureIntensityNode", R(size=(NODE_W, NODE_H)))
    root.add("cg", 225, canvas_group(True))
    ring_node(root, "FocusRing", 14)
    fill, bord = frame_nodes(root, "Frame", 14, "SurfaceVeryDark", "SurfaceDark", raycast=True, themed_paint=False)
    num = root.child(N("Numeral", "Numeral", TL(18, 10, 80, 54)))
    num.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("1", "Display", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("Display", "NeutralLightest", driven=True))
    cap = root.child(N("Caption", "Caption", TL(18, 64, 120, 18)))
    cap.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("INTENSITY", "Label", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("Label", "NeutralLightest", driven=True))
    lock = image_node(root, "Lock", "Lock", TR(14, 14, 16, 18), "TextLight", K.chrome_sprite("chrome_lock"), preserve=True)
    lock.comps = [x for x in lock.comps if x[0] != "th"]

    meter = root.child(N("Meter", "Meter", R((0, 0), None, (18, 16), (4 * 14 + 3 * 6, 38), (0, 0))))
    meter.add("cg", 225, canvas_group(True)) \
        .add("in", 114, M.entrance("GrowY", play_on_enable=False, distance=0))
    for i, h in enumerate(BAR_HEIGHTS):
        image_node(meter, f"Meter/Bar{i + 1}", f"Bar{i + 1}", R((0, 0), None, (i * 20, 0), (14, h), (0, 0)), "SurfaceDark")
        meter.children[-1].comps = [x for x in meter.children[-1].comps if x[0] != "th"]
    goal = root.child(N("Goal", "Goal", R((0, 0), (1, 0), (0, 14), (-36, 40), (0.5, 0))))
    goal.add("cg", 225, canvas_group(False))
    goal.add("cr", 222, K.canvas_renderer()) \
        .add("tmp", 114, text("Play Intensity 2 to unlock", "BodySmall", tok("NeutralLightest"), valign="bottom", wrap=True)) \
        .add("kt", 114, K.kit_text("BodySmall", "NeutralLightest", driven=True))

    stub = root.child(N("RouteStub", "RouteStub", R((0.5, 0), None, (0, 0), (2, STUB_H), (0.5, 1))))
    stub.add("cg", 225, canvas_group(False))
    M.spark_line(stub, "RouteStub/Line", "Line", STRETCH, vertical=True, token="TextLight", period=1.4)

    root.add("tile", 114, A.tile_body(c("FocusRing", "img"), c("Frame/Fill", "img"), c("Frame/Border", "img"), 14,
                                      primary=[c("Numeral", "tmp"), c("Caption", "tmp")], unsel_primary="NeutralLightest",
                                      secondary=[c("Goal", "tmp")], lock=c("Lock", "img")))
    root.comps[-1] = ("tile", 114, locked_secondary(root.comps[-1][2], "NeutralLightest"))
    root.add("node", 114, lambda ctx, go: mono(go, S["node"],
             INTENSITY_LEGACY
             + f"  theme: {K.ref(11400000, K.THEME, 2)}\n"
             f"  tile: {ref(ctx.c('root', 'tile'))}\n"
             f"  nodeGroup: {ref(ctx.c('root', 'cg'))}\n"
             f"  numeralText: {ref(ctx.c('Numeral', 'kt'))}\n"
             f"  captionText: {ref(ctx.c('Caption', 'kt'))}\n"
             + refs("bars", [ctx.c(f"Meter/Bar{i + 1}", "img") for i in range(4)])
             + f"  meterGroup: {ref(ctx.c('Meter', 'cg'))}\n"
             f"  meterGrow: {ref(ctx.c('Meter', 'in'))}\n"
             f"  goalText: {ref(ctx.c('Goal', 'kt'))}\n"
             f"  goalGroup: {ref(ctx.c('Goal', 'cg'))}\n"
             f"  routeStub: {ref(ctx.c('RouteStub', 'cg'))}\n"))
    root.add("shake", 114, M.shake())
    root.add("in", 114, M.entrance("Rise", by_sibling=True))
    return root


def locked_secondary(body, token):
    def wrap(ctx, go):
        return re.sub(r"  lockedSecondaryToken: \d+\n", f"  lockedSecondaryToken: {K.TOKEN_INDEX[token]}\n", body(ctx, go))
    return wrap


# --------------------------------------------------------------------------------------------
# ConfigureDomainColumn.prefab - one domain column (206 wide)
# --------------------------------------------------------------------------------------------

def build_domain_column():
    root = N("root", "ConfigureDomainColumn", R(size=(COL_W, TILE_H + 10 + 2 * (SEAT_H + 6))))
    root.add("cg", 225, canvas_group(True))
    root.add("vlg", 114, K.hv_layout(True, (0, 0, 0, 0), COL_SPACING, 0, (1, 1), (1, 0))).add("csf", 114, K.fitter(0, 2))

    tile = root.child(N("Tile", "Tile", TL(0, 0, COL_W, TILE_H)))
    tile.add("le", 114, le(ph=TILE_H))
    ring_node(tile, "Tile/FocusRing", 14)
    fill = tile.child(N("Tile/Fill", "Fill", STRETCH))
    fill.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_sliver14_fill"), True, raycast=True))
    bord = tile.child(N("Tile/Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("ControlActive"), K.kit_sprite("kit_sliver14_line1"), True))
    image_node(tile, "Tile/Accent", "Accent", R((0, 0), (0, 1), (2, 0), (4, -16), (0, 0.5)), "ControlActive")
    tile.children[-1].comps = [x for x in tile.children[-1].comps if x[0] != "th"]
    name = tile.child(N("Tile/Name", "Name", TL(18, 12, 120, 22)))
    name.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("JADE", "Label", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("Label", "TextLight", driven=True))
    line = tile.child(N("Tile/Line", "Line", TL(18, 34, 130, 18)))
    line.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("Tap to join", "BodySmall", tok("NeutralLightest"))) \
        .add("kt", 114, K.kit_text("BodySmall", "NeutralLightest", driven=True))
    count = tile.child(N("Tile/Count", "Count", TR(16, 10, 40, 40)))
    count.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("0", "H2", tok("ControlActive"), align="right")) \
        .add("kt", 114, K.kit_text("H2", "ControlActive", driven=True))
    tile.add("tile", 114, A.tile_body(c("Tile/FocusRing", "img"), c("Tile/Fill", "img"), lambda ctx: 0, 14,
                                      primary=[c("Tile/Name", "tmp")], secondary=[c("Tile/Line", "tmp")]))

    strip = root.child(N("Strip", "Seats", TL(0, TILE_H + 6, COL_W, SEAT_H)))
    strip.add("vlg", 114, K.hv_layout(True, (0, 0, STRIP_PAD, 0), STRIP_GAP, 0, (1, 1), (1, 0)))

    open_seat = root.child(N("OpenSeat", "OpenSeat", TL(0, 0, COL_W, SEAT_H)))
    open_seat.add("cg", 225, canvas_group(True)).add("le", 114, le(ph=SEAT_H))
    image_node(open_seat, "OpenSeat/Fill", "Fill", STRETCH, "SurfaceVeryDark", K.kit_sprite("kit_sliver10_fill"),
               sliced=True, alpha=0.6, layout=le(ignore=True))
    image_node(open_seat, "OpenSeat/Border", "Border", STRETCH, "SurfaceDark", K.kit_sprite("kit_sliver10_line1"),
               sliced=True, layout=le(ignore=True))
    label(open_seat.child(N("OpenSeat/Label", "Label", R((0, 0.5), None, (14, 0), (110, 20), (0, 0.5)))),
          "Open seat", "BodySmall", "NeutralLightest")
    add = open_seat.child(N("OpenSeat/AddAI", "AddAI", R((1, 0.5), None, (-4, 0), (56, 28), (1, 0.5))))
    add.add("cg", 225, canvas_group(True))
    w, h = K.button_size("+ AI", small=True)
    add.children.append(Inst("AddAIButton", "KitButtonSmall", "AddAIButton", R((1, 0.5), None, (0, 0), (w, h), (1, 0.5)),
                             K.button_mods("KitButtonSmall", "Default", False, "+ AI", small=True)))

    root.add("dtile", 114, lambda ctx, go: mono(go, S["dtile"],
             "  domain: 1\n"
             f"  button: {ref(ctx.c('Tile', 'tile'))}\n"
             "  backgroundImage: {fileID: 0}\n  selectedSprite: {fileID: 0}\n  unselectedSprite: {fileID: 0}\n"
             f"  labelText: {ref(ctx.c('Tile/Name', 'tmp'))}\n"
             "  selectedTextColor: {r: 1, g: 1, b: 1, a: 1}\n  unselectedTextColor: {r: 1, g: 1, b: 1, a: 1}\n"
             f"  avatarStrip: {ref(ctx.c('Strip', 'vlg'))}\n"
             f"  addAiButton: {ref(ctx.iref('AddAIButton', 'root#button'))}\n"
             f"  theme: {K.ref(11400000, K.THEME, 2)}\n"
             f"  colorSet: {K.ref(11400000, COLOR_SET, 2)}\n"
             f"  tile: {ref(ctx.c('Tile', 'tile'))}\n"
             f"  borderImage: {ref(ctx.c('Tile/Border', 'img'))}\n"
             f"  borderSelectedSprite: {K.sprite_ref(K.kit_sprite('kit_sliver14_line2'))}\n"
             f"  borderUnselectedSprite: {K.sprite_ref(K.kit_sprite('kit_sliver14_line1'))}\n"
             f"  accent: {ref(ctx.c('Tile/Accent', 'img'))}\n"
             f"  columnGroup: {ref(ctx.c('root', 'cg'))}\n"
             f"  lineText: {ref(ctx.c('Tile/Line', 'kt'))}\n"
             f"  countText: {ref(ctx.c('Tile/Count', 'kt'))}\n"
             f"  openSeatGroup: {ref(ctx.c('OpenSeat', 'cg'))}\n"
             f"  addAiGroup: {ref(ctx.c('OpenSeat/AddAI', 'cg'))}\n"))
    root.add("in", 114, M.entrance("Rise", by_sibling=True))
    return root


# --------------------------------------------------------------------------------------------
# ConfigureHullTile.prefab - one hull of the Arena strip (76 x 60)
# --------------------------------------------------------------------------------------------

# Section 82 (Shombith, 2026-10-26: "this place is a bit noisy"): the hull's icon alone - the caption row names the hull
# on show - and no outline until the tile is the pick or under the pointer.
HULL_W, HULL_H, HULL_GAP = 40, 34, 4                 # Rev 164 C: a hull is a capsule on the seat card's Vessel row
HULL_ART = 26


def build_hull_tile():
    """Rev 164 C (section 259): a hull is a small capsule - its icon in a pill outline, the pick lit in the Selection
    band over its wash. No sliver corners (Shombith, 2026-12-02: the hard edges "look weird")."""
    root = N("root", "ConfigureHullTile", R(size=(HULL_W, HULL_H)))
    root.add("cg", 225, canvas_group(True))
    root.child(N("FocusRing", "FocusRing", R((0, 0), (1, 1), (0, 0), (8, 8)))).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("Cta", 0.0), K.kit_sprite("kit_pill_line1"), True)).add("le", 114, le(ignore=True))
    root.child(N("Frame/Fill", "Fill", STRETCH)).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_pill_fill"), True, True)).add("le", 114, le(ignore=True))
    root.child(N("Frame/Border", "Border", STRETCH)).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite("kit_pill_line1"), True)).add("le", 114, le(ignore=True))
    art_node(root, "Art", "Art", R((0.5, 0.5), None, (0, 0), (HULL_ART, HULL_ART)), SQUIRREL_ICON, preserve=True)
    lock = image_node(root, "Lock", "Lock", TR(2, 2, 9, 11), "TextLight", K.chrome_sprite("chrome_lock"), preserve=True)
    lock.comps = [x for x in lock.comps if x[0] != "th"]
    tile = A.tile_body(c("FocusRing", "img"), c("Frame/Fill", "img"), c("Frame/Border", "img"), 10,
                       art=[c("Art", "img")], lock=c("Lock", "img"))
    root.add("tile", 114, lambda ctx, go: tile(ctx, go)
             .replace(K.sprite_ref(K.kit_sprite("kit_sliver10_line2")), K.sprite_ref(K.kit_sprite("kit_pill_sel1")))
             .replace(K.sprite_ref(K.kit_sprite("kit_sliver10_line1")), K.sprite_ref(K.kit_sprite("kit_pill_line1"))))
    root.add("hull", 114, lambda ctx, go: mono(go, S["hull"],
             f"  tile: {ref(ctx.c('root', 'tile'))}\n"
             f"  art: {ref(ctx.c('Art', 'img'))}\n"
             "  nameText: {fileID: 0}\n"
             f"  group: {ref(ctx.c('root', 'cg'))}\n"))
    root.add("shake", 114, M.shake())
    root.add("in", 114, M.entrance("Rise", by_sibling=True, distance=8))
    return root


# --------------------------------------------------------------------------------------------
# The views - ConfigureView / ConfigureArenaView / ConfigureMaelstromView
# --------------------------------------------------------------------------------------------

LEFT_TOP, COL_H = 196, 844           # the leaderboard's columns run from y 196 to y 1040 at 1080
# Rev 4 simple (the owner, 2026-10-17: "I like this UI apart from the latest one" - the R4Configure board):
# ONE framed live preview and ONE settings column. At the 1920 x 1080 reference:
#   x 60 - 1160, y 196 - 816   the preview: background, glowing border, brackets; FLY bottom-left, the
#                              objective bottom-right (Maelstrom: the clip)
#   y 830 - 1048 under it      the briefing (two lines) and the controls as a 3-column grid
#                              (Maelstrom: the briefing beside the game pool)
#   x 1180 - 1860, y 196 - 976 the settings column: Vessel, Intensity, Pilots (+ AI)
#                              (Maelstrom: Intensity, Pilots, Format)
#   y 990                      the launch row under the column: status, summary chips, START
# While the player flies the preview, ConfigureCinema fades every one of those out (the Chrome node).
MARGIN = 60
TOP = 196
PV_W, PV_H = 1100, 620               # 16:9-ish; ModePreviewWindow renders at the drawn pixel size
SET_GAP, SET_W = 20, 680
SET_X = MARGIN + PV_W + SET_GAP
SET_H = 780
PAD, SEC_GAP = 18, 10                # the column's inset and the gap between its sections
SEC_HEAD = 28                        # a section's caption row (caption left, live value right)
BOTTOM = 1048                        # the lowest edge anything under the preview reaches
UNDER_TOP = TOP + PV_H + 14          # the briefing / controls (Maelstrom: pool) under the preview
NODE_GAP = (SET_W - 2 * PAD - 4 * NODE_W) // 3
COL_GAP = (SET_W - 2 * PAD - 3 * COL_W) // 2
EYEBROW = {"arcade": "Arcade", "arena": "Arena", "maelstrom": "Arcade - Maelstrom"}
PANEL_CLASS = {"arcade": "minigame", "arena": "arena", "maelstrom": "maelstrom"}
VIEW_NAME = {"arcade": "ConfigureView", "arena": "ConfigureArenaView", "maelstrom": "ConfigureMaelstromView"}




def frame(parent, key, sliver=14, fill="SurfaceVeryDark", border="SurfaceDark", fill_alpha=1.0):
    H.framed(parent, key, sliver, fill, border, fill_alpha=fill_alpha)


def glass(parent, key, name, r, stagger):
    """A rev-3 glass panel over the preview: 82 % fill (the game reads through), border, entrance."""
    n = parent.child(N(key, name, r))
    n.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=stagger))
    frame(n, f"{key}/Frame", 14, fill_alpha=0.82)
    return n


def header(parent, kind):
    hd = parent.child(N("Header", "Header", R((0, 1), (1, 1), (0, -108), (-80, 64), (0.5, 1))))
    hd.add("in", 114, M.entrance("Rise", distance=10)).add("cg", 225, canvas_group(True))
    label(hd.child(N("Header/Eyebrow", "Eyebrow", TL(0, 0, 600, 18))), EYEBROW[kind], "Label", "NeutralLightest")
    row = hd.child(N("Header/TitleRow", "TitleRow", TL(0, 20, 1100, 46)))
    row.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 16, 3, (1, 1), (0, 0)))
    title = row.child(N("Header/Title", "Title", R((0, 0.5), None, (0, 0), (300, 46), (0, 0.5))))
    title.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("Game", "H1", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("H1", "TextLight"))
    star = row.child(N("Header/Star", "Star", R((0, 0.5), None, (0, 0), (26, 26), (0, 0.5))))
    star.add("le", 114, le(pw=26, ph=26))
    star.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("TextLight"), K.chrome_sprite("chrome_star"), raycast=True, preserve=True)) \
        .add("button", 114, plain_button(c("Header/Star", "img"))) \
        .add("fav", 114, lambda ctx, go: mono(go, S["favorite"],
             f"  IconActive: {K.sprite_ref(K.chrome_sprite('chrome_star_fill'))}\n"
             f"  IconInActive: {K.sprite_ref(K.chrome_sprite('chrome_star'))}\n"
             f"  IconImage: {ref(ctx.c('Header/Star', 'img'))}\n")) \
        .add("audio", 114, A.menu_audio(11))
    back = A.back_button(hd)
    # The leaderboard is offered on the weekly challenge only (ArcadeLaunchPanel.SetLeaderboardAvailable).
    back_w = 16 + (K.label_width("B", "Label") + 24) + 10 + K.label_width("BACK", "ButtonSmall") + 16
    lb_w, lb_h = K.button_size("LEADERBOARD", small=True)
    lb = hd.child(N("Header/Leaderboard", "Leaderboard", R((1, 0), None, (-(back_w + 12), 0), (lb_w, 40), (1, 0))))
    lb.add("cg", 225, canvas_group(False))
    lb.children.append(Inst("LeaderboardButton", "KitButtonSmall", "LeaderboardButton",
                            R((0.5, 0.5), None, (0, 0), (lb_w, lb_h)),
                            K.button_mods("KitButtonSmall", "Default", False, "LEADERBOARD", small=True)))
    return back



def preview_window(root, kind):
    """The live arena (ModePreviewWindow): one framed window on the left (rev 4 simple). The Maelstrom window has none
    (Rev 166 B: its left is the wall of dealt games). Its tap-to-fly surface is navigation None: drawn first, it would otherwise be
    the control the pad lands on when the window opens; the pad flies through FLY instead
    (ModePreviewWindow.RequestFocus)."""
    pv = root.child(N("Preview", "Preview", TL(MARGIN, TOP, PV_W, PV_H)))
    # No entrance on the preview: the window opens by a CanvasGroup fade, and a rise that started
    # under it could leave the preview at alpha 0. The preview is the window; it is simply there.
    pv.add("cg", 225, canvas_group(True))
    # A background (black, so a loading or empty arena never reads as the menu behind) and a glowing
    # border with corner brackets: a window onto the game.
    frame(pv, "Preview/Frame", 14, "SurfaceBlack", "ControlActive")
    surf = pv.child(N("Preview/Surface", "Surface", R((0, 0), (1, 1), (0, 0), (-4, -4))))
    surf.add("cr", 222, K.canvas_renderer()).add("raw", 114, raw_image(enabled=False))
    image_node(pv, "Preview/Fade", "Fade", R((0, 0), (1, 0), (0, 2), (-4, 90), (0.5, 0)), "SurfaceBlack",
               K.kit_sprite("kit_fade_v"), alpha=0.8)
    M.bracket_nodes(pv, "Preview/Bracket")
    mid = R((0.5, 0.5), None, (0, 10), (600, 60))
    status = pv.child(N("Preview/Status", "Status", mid))
    status.add("cr", 222, K.canvas_renderer()) \
        .add("tmp", 114, text("LOADING PREVIEW...", "Label", tok("NeutralLightest"), align="center", wrap=True)) \
        .add("kt", 114, K.kit_text("Label", "NeutralLightest"))
    focus = pv.child(N("Preview/Focus", "Focus", R((0, 0), (1, 1), (0, 0), (-4, -4))))
    focus.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True)) \
        .add("button", 114, plain_button(c("Preview/Focus", "img"), nav=0))
    toast = pv.child(N("Preview/Toast", "Toast", TR(24, 20, 120, 44)))
    toast.active = False
    toast.add("cg", 225, canvas_group(True))
    art_node(toast, "Preview/Toast/Icon", "Icon", R((0, 0.5), None, (18, 0), (28, 28)), None, preserve=True)
    tl = toast.child(N("Preview/Toast/Label", "Label", R((0, 0.5), None, (40, 0), (80, 30), (0, 0.5))))
    tl.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("+1", "Data", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("Data", "TextLight", driven=True))
    # Framed again (rev 3.1): the surface renders at the pixel size it is drawn at, capped at 720.
    pv.add("window", 114, lambda ctx, go: mono(go, S["preview"],
           f"  surface: {ref(ctx.c('Preview/Surface', 'raw'))}\n"
           f"  statusLabel: {ref(ctx.c('Preview/Status', 'tmp'))}\n"
           f"  focusButton: {ref(ctx.c('Preview/Focus', 'button'))}\n"
           f"  focusHint: {ref(ctx.go('Fly/Hint'))}\n"
           "  renderHeight: 360\n  maxRenderHeight: 720\n"
           + (f"  textureWidthScale: {TRAY_TEXTURE_SCALE:.6g}\n" if kind in G_KINDS else "")
           # Full-bleed behind the settings: one stray tap must not launch the player (the owner,
           # 2026-10-17: "one tap in the screen is taking me into the game, it should be double tap").
           + "  doubleTapToFocus: 1\n  doubleTapSeconds: 0.4\n"
           # The first-login guide's Preview step spotlights this: the full-bleed surface would be a
           # hole the size of the screen with its caption pushed off the bottom.
           f"  guideTarget: {ref(ctx.rt('Fly/Button'))}\n"))
    # The "+1" toast's component lives ON THE TOAST: PreviewMicroToast shows and hides by
    # SetActive on its own GameObject, and on the Preview node every card open (which hides the
    # toast) switched off the whole preview - frame, live arena and tap-to-play target.
    toast.add("toast", 114, lambda ctx, go: mono(go, S["toast"],
           f"  group: {ref(ctx.c('Preview/Toast', 'cg'))}\n"
           f"  label: {ref(ctx.c('Preview/Toast/Label', 'tmp'))}\n"
           f"  icon: {ref(ctx.c('Preview/Toast/Icon', 'img'))}\n"
           "  holdSeconds: 0.8\n  fadeSeconds: 0.4\n  popScale: 1.3\n"))
    return pv


def text_button(parent, key, name, caption, preview_call, nav=3, target=("Preview", "window"),
                type_name="CosmicShore.UI.ModePreviewWindow"):
    """A small style-B KitButton whose click calls ModePreviewWindow.<preview_call> on this view's
    preview (FLY: RequestFocus, STOP: ReleaseFocus). Laid out by its parent's HLG."""
    w = 16 + K.label_width(caption, "ButtonSmall") + 16
    b = parent.child(N(key, name, R((0, 0.5), None, (0, 0), (w, 40), (0, 0.5))))
    b.add("le", 114, le(pw=w, ph=40))
    ring_node(b, f"{key}/FocusRing", 10)
    border, fillc, content = K.button_palette("Default", False)
    f = b.child(N(f"{key}/Fill", "Fill", STRETCH))
    f.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(fillc, K.kit_sprite("kit_sliver10_fill"), True, raycast=True))
    bd = b.child(N(f"{key}/Border", "Border", STRETCH))
    bd.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(border, K.kit_sprite("kit_sliver10_line1"), True))
    lab = b.child(N(f"{key}/Label", "Label", STRETCH))
    lab.add("cr", 222, K.canvas_renderer()).add("tmp", 114, K.tmp(caption, "ButtonSmall", content, align="center")) \
        .add("kt", 114, K.kit_text("ButtonSmall", driven=True))
    b.add("audio", 114, A.menu_audio(2))
    b.add("button", 114, lambda ctx, go: mono(go, S["button"],
          K.SELECTABLE_FIELDS.replace("    m_Mode: 3\n", f"    m_Mode: {nav}\n")
          + f"  m_TargetGraphic: {ref(ctx.c(f'{key}/Fill', 'img'))}\n"
          + A.calls([(ctx.c(*target), type_name, preview_call),
                     (ctx.c(key, "audio"), "CosmicShore.UI.MenuAudio", "PlayAudio")])
          + f"  theme: {K.ref(11400000, K.THEME, 2)}\n  focusRing: {ref(ctx.c(f'{key}/FocusRing', 'img'))}\n"
          "  variant: 0\n  fill: 0\n"
          f"  fillGraphic: {ref(ctx.c(f'{key}/Fill', 'img'))}\n  borderGraphic: {ref(ctx.c(f'{key}/Border', 'img'))}\n"
          + refs("contentGraphics", [ctx.c(f"{key}/Label", "tmp")]) + "  playGradient: {fileID: 0}\n"))
    return b


def fly_row(chrome, kind):
    """Tap to fly / FLY / vessel, in the open middle of the band. FLY is the pad's way into the
    full-bleed preview: a KitButton calling ModePreviewWindow.RequestFocus, the same request a tap
    on the surface makes."""
    row = chrome.child(N("Fly", "Fly", TL(MARGIN + 24, TOP + PV_H - 58, 460, 44)))
    row.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=4))
    row.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 14, 3, (0, 0), (0, 0)))
    hint = row.child(N("Fly/Hint", "FocusHint", R((0, 0.5), None, (0, 0), (180, 18), (0, 0.5))))
    hint.add("cg", 225, canvas_group(True)).add("amb", 114, M.ambient("Breathe", period=2.4, amplitude=0.45)) \
        .add("le", 114, le(pw=180, ph=18))
    label(hint, "Double-tap to fly", "Label", "TextLight")
    text_button(row, "Fly/Button", "FlyButton", "FLY", "RequestFocus")
    vname = row.child(N("Fly/Vessel", "Vessel", R((0, 0.5), None, (0, 0), (180, 18), (0, 0.5))))
    vname.add("le", 114, le(pw=180, ph=18))
    label(vname, "Squirrel", "Label", "NeutralLightest")
    return row


def flying_hint(root):
    """Shown only while the player flies the preview (ConfigureCinema): how to hand control back.
    STOP is for touch, which has neither START nor Esc - and a full-bleed preview leaves almost no
    "outside" to tap (ModePreviewWindow releases on a press outside its surface). Navigation None:
    the pad's way back is START."""
    # Above the picture at the top of the frame (the R4ConfigureFlying board).
    n = root.child(N("FlyingHint", "FlyingHint", R((0, 1), None, (MARGIN + PV_W / 2, -(TOP + 34)), (820, 40))))
    n.add("cg", 225, canvas_group(False))
    n.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 18, 4, (0, 0), (0, 0)))
    t = n.child(N("FlyingHint/Text", "Text", R((0, 0.5), None, (0, 0), (300, 18), (0, 0.5))))
    t.add("le", 114, le(pw=300, ph=18))
    label(t, "START or Esc to stop flying", "Label", "TextLight", align="right")
    text_button(n, "FlyingHint/Stop", "StopButton", "STOP", "ReleaseFocus", nav=0)
    # The option (the owner: fly in the little window, "there should be an option"): the frame grows to
    # the window and the settings fade; again, or handing the stick back, returns the frame.
    text_button(n, "FlyingHint/Full", "FullScreenButton", "FULL SCREEN", "ToggleFullScreen", nav=0,
                target=("root", "cinema"), type_name="CosmicShore.UI.ConfigureCinema")
    return n


def objective_bar(parent, r):
    ob = parent.child(N("Objective", "Objective", r))
    ob.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=1))
    frame(ob, "Objective/Frame", 14, "SurfaceBlack", "SurfaceDark", fill_alpha=0.6)
    ic = image_node(ob, "Objective/Icon", "Icon", R((0, 0.5), None, (32, 0), (22, 22)), "TextLight",
                    K.kit_sprite("kit_hex_line2"), preserve=True)
    ic.comps = [x for x in ic.comps if x[0] != "th"]
    label(ob.child(N("Objective/Label", "Label", R((0, 0.5), None, (56, 0), (140, 18), (0, 0.5)))), "Objective", "Label",
          "NeutralLightest")
    label_e(ob.child(N("Objective/Text", "Text", R((0, 0.5), (1, 0.5), ((156 - 80) / 2, 0), (-(156 + 80), 24)))),
            "Fly around. Get a feel for it.", "Body", "TextLight", align="left")
    cnt = ob.child(N("Objective/Count", "Count", R((1, 0.5), None, (-24, 0), (60, 26), (1, 0.5))))
    cnt.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("0", "Data", tok("ControlActive"), align="right")) \
        .add("kt", 114, K.kit_text("Data", "ControlActive", driven=True))
    ob.add("view", 114, lambda ctx, go: mono(go, S["objective"],
           f"  icon: {ref(ctx.c('Objective/Icon', 'img'))}\n"
           f"  countText: {ref(ctx.c('Objective/Count', 'tmp'))}\n"
           f"  objectiveText: {ref(ctx.c('Objective/Text', 'tmp'))}\n"
           "  pulseScale: 1.35\n  pulseSeconds: 0.35\n"))
    return ob


def briefing(chrome, kind):
    """The briefing under the preview: two lines of Body (the R4Configure board). The Maelstrom's sits under its wall
    of dealt games and the race target."""
    top = WALL_BRIEF_TOP if kind == "maelstrom" else UNDER_TOP
    b = chrome.child(N("Briefing", "Briefing", TL(MARGIN, top, PV_W, 64)))
    b.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=2))
    body = b.child(N("Briefing/Body", "Body", STRETCH))
    body.add("cr", 222, K.canvas_renderer()) \
        .add("tmp", 114, text("Find the fastest path to the crystal.", "Body", tok("TextLight"), valign="top", wrap=True)) \
        .add("kt", 114, K.kit_text("Body", "TextLight"))
    b.add("view", 114, lambda ctx, go: mono(go, S["briefing"],
          f"  bodyText: {ref(ctx.c('Briefing/Body', 'tmp'))}\n"
          "  tipPrefix: 'Tip: '\n  dwellSeconds: 6\n  fadeSeconds: 0.4\n  descriptionExtraDwell: 3\n"))
    return b


CTRL_CELL_H = 34


def controls(parent, r, cols, inner_w):
    """The vessel's controls (VesselControlsPanel) at the top of the right column (Rev 20 G): the hull named over a
    grid of `cols` columns."""
    cb = parent.child(N("Controls", "Controls", r))
    cb.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=3))
    label(cb.child(N("Controls/Vessel", "Vessel", TL(0, 0, 400, 28))), "Squirrel", "H3", "TextLight")
    section_label(cb, "Controls/Title", "Title", "Controls", TR(0, 6, 200, 18), token="NeutralLightest", align="right")
    sc = cb.child(N("Controls/Scroll", "Scroll", R((0, 0), (1, 1), (0, -18), (0, -36))))
    cell_w = (inner_w - (cols - 1) * 28) // cols
    sc.add("scroll", 114, A.scroll_rect("Controls/Scroll/Viewport/Content", "Controls/Scroll/Viewport", 20))
    vp = sc.child(N("Controls/Scroll/Viewport", "Viewport", STRETCH))
    vp.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True)) \
        .add("mask", 114, A.rect_mask())
    content = vp.child(N("Controls/Scroll/Viewport/Content", "Content", R((0, 1), (1, 1), (0, 0), (0, 0), (0.5, 1))))
    gap_x = 28
    content.add("grid", 114, lambda ctx, go: mono(go, GRID_LAYOUT,
                "  m_Padding:\n    m_Left: 0\n    m_Right: 0\n    m_Top: 0\n    m_Bottom: 0\n"
                "  m_ChildAlignment: 0\n  m_StartCorner: 0\n  m_StartAxis: 0\n"
                f"  m_CellSize: {{x: {cell_w}, y: {CTRL_CELL_H}}}\n  m_Spacing: {{x: {gap_x}, y: 4}}\n"
                f"  m_Constraint: 1\n  m_ConstraintCount: {cols}\n")).add("csf", 114, K.fitter(0, 2))
    cb.add("controls", 114, lambda ctx, go: mono(go, S["controls"],
           f"  rowContainer: {ref(ctx.rt('Controls/Scroll/Viewport/Content'))}\n"
           f"  rowPrefab: {K.ref(K.FileIds('ConfigureAbilityRow')('root#row'), asset_guid('ConfigureAbilityRow'))}\n"
           "  flightControls:\n  - Headline: Left stick\n    Description: Steer - yaw and pitch.\n"
           "    Icon: {fileID: 0}\n    Control: 0\n  - Headline: Right stick\n    Description: Throttle and roll.\n"
           "    Icon: {fileID: 0}\n    Control: 0\n"
           "  controlsLibrary: {fileID: 0}\n  glyphSet: {fileID: 0}\n  barsConfig: {fileID: 0}\n"
           "  elementShapes:\n" + "".join(f"  - {K.ref(21300000, g, 3)}\n" for g in ELEMENT_SHAPES) +
           f"  vesselPrefabs: {K.ref(11400000, VESSEL_PREFABS, 2)}\n"
           "  deviceSwitcher: {fileID: 0}\n  vesselNameText: {fileID: 0}\n  vesselIcon: {fileID: 0}\n"
           "  flightSectionTitle: \n"
           # Section 90 ("in the controls tab the omni crystal ability of the vessel should also show"): an Omni row
           # after the four elements, its words from the hull's ability map (OmniAbilityLabel).
           f"  omniIcon: {K.ref(21300000, OMNI_ICON, 3)}\n"
           "  omniRowTemplate: 'Omni crystal: {ability}'\n  omniDefaultLabel: 'Omni crystal: fly into it'\n"
           "  abilitySectionTitle: \n"
           "  rowDwellSeconds: 2.2\n  sweepRampFraction: 0.25\n  cooldownFraction: 0.6\n"))
    return cb


FORMAT_ROWS = (("First to", "WinTarget", "6 points"), ("Games", "GameCap", "up to 7"),
               ("Points by place", "Points", "2 / 1 / 0"), ("Seats", "Seats", "4"))


def section(steps, key, top, h, caption, value, stagger, x=PAD, w=SET_W - 2 * PAD):
    """One setting in the column: its caption on the left, the live value on the right, a rule under the
    caption row, then the setting's own controls from SEC_HEAD (the R4Configure board's rows)."""
    sec = steps.child(N(key, key, TL(x, top, w, h)))
    sec.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=stagger))
    label(sec.child(N(f"{key}/Caption", "Caption", TL(0, 0, 200, 20))), caption, "Label", "TextLight")
    if value is not None:
        label(sec.child(N(f"{key}/Value", "Value", TR(0, 0, 300, 22))), value, "Body", "TextLight", align="right")
    image_node(sec, f"{key}/Rule", "Rule", R((0, 1), (1, 1), (0, -(SEC_HEAD - 6)), (0, 1), (0.5, 1)), "SurfaceDark")
    return sec


HULL_TILE_GAP = 4
ARROW_W, ARROW_GAP = 26, 6        # the strip's < > chevrons: fixed size (a KitButton sizes itself to its label)


# AIDifficulty (Assets/_Scripts/Data), easiest first; Legendary is the AI with no deliberate mistakes (2026-10-26)
AI_LEVELS = (("Easy", 1), ("Medium", 2), ("Hard", 3), ("Legendary", 4))
AI_BTN_H = 52
AI_ROW_GAP = 8            # between the domain columns and the AI row (ConfigurePilotsFit keeps it as the columns grow)


# Rev 164 (Docs/MENU_REDESIGN_B.md section 259; Shombith 2026-12-02: "Lets build E arcade ... For arena C is good"): the
# lobby's choices are soft. The Arcade window's are SEGMENTED (round8: one rounded bar, the picked part lit); the Arena
# window's are PILLS (capsules). "line" is a choice at rest, "sel1" the picked one (the band over a faint wash of its
# tint), "sel2" the picked team tile (a 2-unit band in the team's colour). "rail" draws the bar round a segmented row.
SOFT = {
    "seg": dict(line="kit_round8_line1", sel1="kit_round8_sel1", sel2="kit_round8_sel2", rail=True, pad=3, gap=0, word=22),
    "pill": dict(line="kit_pill_line1", sel1="kit_pill_sel1", sel2="kit_pill_sel2", rail=False, pad=0, gap=8, word=28),
}
G_STYLE = {"arcade": "seg", "arena": "pill", "maelstrom": "seg"}
CHOICE_H = 34                  # a difficulty choice's row
ROW_LABEL_W = 104              # the seat card's captions (Difficulty, Domain) sit in this column


def soft_choice_w(name):
    return math.ceil(K.label_width(name, "Label")) + 28


def soft_choice_x(style, i):
    soft = SOFT[style]
    return soft["pad"] + sum(soft_choice_w(n) + soft["gap"] for n, _ in AI_LEVELS[:i])


def soft_row_w(style):
    soft = SOFT[style]
    return soft_choice_x(style, len(AI_LEVELS) - 1) + soft_choice_w(AI_LEVELS[-1][0]) + soft["pad"]


def soft_picker_look(soft):
    """The picker's plates in a soft style: the picked one the Selection band over its wash; at rest the pill's quiet
    outline, or nothing inside the segmented bar (its rail is the outline)."""
    rest = color("SurfaceLight", 0.0 if soft["rail"] else 1.0)
    return (f"  plateSelected: {K.sprite_ref(K.kit_sprite(soft['sel1']))}\n"
            f"  plateUnselected: {K.sprite_ref(K.kit_sprite(soft['line']))}\n"
            f"  labelSelected: {color('TextLight')}\n  labelUnselected: {color('NeutralLightest')}\n"
            f"  tintPlates: 1\n  plateSelectedColor: {color('Selection')}\n  plateUnselectedColor: {rest}\n"
            f"  plateSelectedMaterial: {{fileID: 2100000, guid: {M._lattice_guid('selection_rim_mat')}, type: 2}}\n")


def ai_row(card, inner, top, compact_x=None, style=None):
    """The AI DIFFICULTY row (AIDifficultyPicker, bleeding-edge 2026-10-14) drawn in style B: three
    plates under the domain columns, one lit. The panel shows it only on a card whose AI reads it
    (AIDifficultyRules.IsOfferedFor - Skim Race, Slingshot, Warpline), so it ships HIDDEN; the
    picker's CanvasGroup is the one ArcadeLaunchPanel.SetAIDifficultyAvailable drives, which also
    takes the buttons out of pad navigation while it is hidden."""
    compact = compact_x is not None
    soft = SOFT[style] if style else None
    if soft:
        # Rev 164 (section 259): the row sits on the picked seat's card, its plates the card's soft choices.
        row = card.child(N("AIRow", "AIDifficulty", TL(compact_x, top, inner, CHOICE_H)))
        row.add("cg", 225, canvas_group(False))
        if soft["rail"]:
            row.child(N("AIRow/Rail", "Rail", STRETCH)).add("cr", 222, K.canvas_renderer()) \
                .add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite(soft["line"]), True))
    elif compact:
        # Rev 20 G: one line beside ADD AI PILOT - "AI" then the three plates.
        row = card.child(N("AIRow", "AIDifficulty", TL(compact_x, top, inner, G_ACT_H)))
        row.add("cg", 225, canvas_group(False)).add("in", 114, M.entrance("Rise", stagger=9))
        label(row.child(N("AIRow/Caption", "Caption", TL(0, (G_ACT_H - 18) // 2, 36, 18))), "AI", "Label", "NeutralLightest")
    else:
        row = card.child(N("AIRow", "AIDifficulty", TL(0, top, inner, 30 + AI_BTN_H)))
        row.add("cg", 225, canvas_group(False)).add("in", 114, M.entrance("Rise", stagger=9))
        label(row.child(N("AIRow/Caption", "Caption", TL(0, 0, 200, 18))), "AI pilots", "Label", "TextLight")
        label(row.child(N("AIRow/Hint", "Hint", TR(0, 0, inner - 210, 18))), "How hard the AI races. The host picks.",
              "BodySmall", "NeutralLightest", align="right")
    wide = (inner - (len(AI_LEVELS) - 1) * COL_GAP) / len(AI_LEVELS)   # the Rev 4 row: equal plates across the column
    for i, (name, _) in enumerate(AI_LEVELS):
        key = f"AIRow/{name}"
        opt = row.child(N(key, name, TL(soft_choice_x(style, i), soft["pad"], soft_choice_w(name), CHOICE_H - 2 * soft["pad"])
                          if soft else TL(aic_btn_x(i), 0, aic_btn_w(name), G_ACT_H) if compact
                          else TL(round(i * (wide + COL_GAP), 2), 30, round(wide, 2), AI_BTN_H)))
        plate = opt.child(N(f"{key}/Plate", "Plate", STRETCH))
        plate.add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("TextLight"), K.kit_sprite(soft["line"] if soft else "kit_sliver10_line1"), True,
                                     raycast=True))
        cap = opt.child(N(f"{key}/Label", "Label", STRETCH))
        cap.add("cr", 222, K.canvas_renderer()) \
            .add("tmp", 114, text(name, "Label", tok("TextLight"), align="center")) \
            .add("kt", 114, K.kit_text("Label", "TextLight", driven=True))
        opt.add("audio", 114, A.menu_audio(2)) \
            .add("button", 114, lambda ctx, go, key=key: mono(go, A.BUTTON,
                 A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n")
                 .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n",
                          "    m_NormalColor: {r: 0.8, g: 0.8, b: 0.8, a: 1}\n")
                 + f"  m_TargetGraphic: {ref(ctx.c(f'{key}/Plate', 'img'))}\n"
                 + A.calls([(ctx.c(key, "audio"), "CosmicShore.UI.MenuAudio", "PlayAudio")])))
    row.add("picker", 114, lambda ctx, go: mono(go, S["aipicker"],
            "  options:\n" + "".join(
                f"  - Difficulty: {val}\n    Button: {ref(ctx.c(f'AIRow/{name}', 'button'))}\n"
                f"    Plate: {ref(ctx.c(f'AIRow/{name}/Plate', 'img'))}\n"
                f"    Label: {ref(ctx.c(f'AIRow/{name}/Label', 'tmp'))}\n" for name, val in AI_LEVELS)
            # Rev 7 (§47.1): the lit plate is the selection - the 2px band in the sky-blue Selection with the selection
            # light running round it - not a white slab; the others are a quiet outline.
            + (soft_picker_look(soft) if soft else "")
            + ("" if soft else f"  plateSelected: {K.sprite_ref(K.kit_sprite('kit_sliver10_line2'))}\n"
            f"  plateUnselected: {K.sprite_ref(K.kit_sprite('kit_sliver10_line1'))}\n"
            f"  labelSelected: {color('Selection')}\n  labelUnselected: {color('TextLight')}\n"
            f"  tintPlates: 1\n  plateSelectedColor: {color('Selection')}\n  plateUnselectedColor: {color('SurfaceLight')}\n"
            f"  plateSelectedMaterial: {{fileID: 2100000, guid: {M._lattice_guid('selection_rim_mat')}, type: 2}}\n")))


# --------------------------------------------------------------------------------------------
# Rev 166 B (Docs/MENU_REDESIGN_B.md section 260; Shombith 2026-12-02: "I like B for menu", then "make it look like the
# arcade only"): the Maelstrom window. A mode that draws other modes has no arena to preview, so the left is what it
# will deal - the Games row (All, Time, Mass-Space, Charge; no test set), "deals 6 at random", DEAL AGAIN, and the dealt
# games as a wall of posters - over one heading, the race target and the card's briefing. The right column is the
# Arcade window's card (g_column) from the top of the column, with no controls panel (the hull changes every round).
#   x 60 - 1160, y 196 - 236    the deal line: "This Maelstrom deals", how many, DEAL AGAIN
#   y 252 - 816                 the wall: three posters a row, two rows showing, more scroll
#   y 832 - 972                 "A different game every round.", the race target, the briefing
# The Games chips are the card's first section (g_games), as the board draws them.
# (key, caption, the name the panel shows, MaelstromGameSet value, count line)
# --------------------------------------------------------------------------------------------
GAME_SETS = (("All", "All", "All", 0, "{games}"), ("Time", "Time", "Time", 1, "{games}"),
             ("MassSpace", "Mass-Space", "Mass-Space", 2, "{games}"), ("Charge", "Charge", "Charge", 3, "{games}"))
GSET_H, GSET_GAP, GSET_COUNT_W, GSET_INSET = 34, 8, 34, 14
GAMES_ROW_H = 40
WALL_COLS, WALL_ROWS, WALL_GAP = 3, 2, 16
WALL_TOP = TOP + GAMES_ROW_H + 16
WALL_H = WALL_ROWS * POSTER_H + (WALL_ROWS - 1) * WALL_GAP
WALL_HEAD_TOP = WALL_TOP + WALL_H + 16
WALL_HEAD_H, WALL_TARGET_H, WALL_BRIEF_H = 36, 24, 64
WALL_TARGET_TOP = WALL_HEAD_TOP + WALL_HEAD_H + 8
WALL_BRIEF_TOP = WALL_TARGET_TOP + WALL_TARGET_H + 8
GAMES_CAPTION_W = 78


def gset_w(caption):
    return GSET_INSET + math.ceil(K.label_width(caption, "Label")) + 8 + GSET_COUNT_W + GSET_INSET - 8


def gset_x(i):
    return sum(gset_w(g[1]) + GSET_GAP for g in GAME_SETS[:i])


G_GAMES_H = SEC_HEAD + GSET_H + 2


def g_games(cfg, y):
    """The Games section, first in the Maelstrom's card (Rev 166 B): a soft chip per set with its count, the picked one
    lit. MaelstromGameSetChip per chip; MaelstromLaunchPanel wires the clicks."""
    soft = SOFT[G_STYLE["maelstrom"]]
    sec = g_section(cfg, "StepGames", y, G_GAMES_H, "Games", None, 0)
    assert gset_x(len(GAME_SETS) - 1) + gset_w(GAME_SETS[-1][1]) <= G_INNER, "the Games chips are wider than the card"
    for i, (key, caption, _, _, _) in enumerate(GAME_SETS):
        k = f"GameSet/{key}"
        w = gset_w(caption)
        chip = sec.child(N(k, key, TL(gset_x(i), SEC_HEAD, w, GSET_H)))
        chip.child(N(f"{k}/Plate", "Plate", STRETCH)).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite(soft["line"]), True, raycast=True))
        mark = chip.child(N(f"{k}/Mark", "Mark", STRETCH))
        mark.add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("Selection"), K.kit_sprite(soft["sel1"]), True)).add("cg", 225, canvas_group(key == "All"))
        label(chip.child(N(f"{k}/Caption", "Caption", R((0, 0), (1, 1), ((GSET_INSET - GSET_COUNT_W - 6) / 2, 0),
                                                      (-(GSET_INSET + GSET_COUNT_W + 6), 0)))), caption, "Label", "TextLight")
        label(chip.child(N(f"{k}/Count", "Count", R((1, 0), (1, 1), (-(GSET_INSET - 8), 0), (GSET_COUNT_W, 0), (1, 0.5)))), "",
              "Label", "NeutralLightest", align="right")
        chip.add("audio", 114, A.menu_audio(2)).add("button", 114, soft_button(f"{k}/Plate", k))
        chip.add("setchip", 114, lambda ctx, go, key=key: game_set_chip_body(ctx, go, key))
    return sec


DEAL_CAPTION = "This Maelstrom deals"


def deal_caption_w():
    return math.ceil(K.label_width(DEAL_CAPTION, "Label")) + 16


def games_row(chrome):
    """The line over the wall (Rev 166 B): "This Maelstrom deals", how many of the set, and DEAL AGAIN on the right.
    The set chips are in the card (g_games)."""
    row = chrome.child(N("GameSet", "GameSet", TL(MARGIN, TOP, PV_W, GAMES_ROW_H)))
    row.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=1))
    cw = deal_caption_w()
    label(row.child(N("GameSet/Caption", "Caption", TL(0, (GAMES_ROW_H - 18) // 2, cw, 18))), DEAL_CAPTION, "Label",
          "TextLight")
    dw, dh = K.button_size("DEAL AGAIN", small=True)
    deal = row.child(N("GameSet/Deal", "Deal", TR(0, (GAMES_ROW_H - dh) // 2, dw, dh)))
    deal.children.append(Inst("DealAgainButton", "KitButtonSmall", "DealAgainButton", STRETCH,
                              K.button_mods("KitButtonSmall", "Default", False, "DEAL AGAIN", small=True)))
    sum_w = PV_W - cw - dw - 16
    assert sum_w >= 300, f"the deal row leaves the deal line {sum_w} px"
    label_e(row.child(N("GameSet/Summary", "Summary", TL(cw, (GAMES_ROW_H - 20) // 2, sum_w, 20))),
            "6 of 85 games, drawn at random", "BodySmall", "NeutralLightest")
    return row


def game_set_chip_body(ctx, go, key):
    _, _, name, value, line = next(g for g in GAME_SETS if g[0] == key)
    k = f"GameSet/{key}"
    return mono(go, S["setchip"],
                f"  set: {value}\n"
                f"  button: {ref(ctx.c(k, 'button'))}\n"
                f"  displayName: {name}\n"
                f"  countText: {ref(ctx.c(f'{k}/Count', 'tmp'))}\n"
                f"  countLine: '{line}'\n"
                f"  selectedMark: {ref(ctx.c(f'{k}/Mark', 'cg'))}\n")


def games_wall(chrome):
    """The dealt games as posters, three a row (MaelstromPoolListView builds one ConfigurePoolRow per game under the
    grid); a deal of more than two rows scrolls. Under it the heading and the race target."""
    pool = chrome.child(N("Pool", "Pool", TL(MARGIN, WALL_TOP, PV_W, WALL_H)))
    pool.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=2))
    sc = pool.child(N("Pool/Scroll", "Scroll", STRETCH))
    sc.add("scroll", 114, A.scroll_rect("Pool/Scroll/Viewport/Content", "Pool/Scroll/Viewport", 20))
    vp = sc.child(N("Pool/Scroll/Viewport", "Viewport", STRETCH))
    vp.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True)) \
        .add("mask", 114, A.rect_mask())
    content = vp.child(N("Pool/Scroll/Viewport/Content", "Content", R((0, 1), (1, 1), (0, 0), (0, 0), (0.5, 1))))
    assert WALL_COLS * POSTER_W + (WALL_COLS - 1) * WALL_GAP == PV_W, "three posters do not fill the wall"
    content.add("grid", 114, lambda ctx, go: mono(go, GRID_LAYOUT,
                "  m_Padding:\n    m_Left: 0\n    m_Right: 0\n    m_Top: 0\n    m_Bottom: 0\n"
                "  m_ChildAlignment: 0\n  m_StartCorner: 0\n  m_StartAxis: 0\n"
                f"  m_CellSize: {{x: {POSTER_W}, y: {POSTER_H}}}\n  m_Spacing: {{x: {WALL_GAP}, y: {WALL_GAP}}}\n"
                f"  m_Constraint: 1\n  m_ConstraintCount: {WALL_COLS}\n")).add("csf", 114, K.fitter(0, 2))
    pool.add("list", 114, lambda ctx, go: mono(go, S["pool"],
             f"  rowContainer: {ref(ctx.rt('Pool/Scroll/Viewport/Content'))}\n"
             f"  rowPrefab: {K.ref(K.FileIds('ConfigurePoolRow')('root#entry'), asset_guid('ConfigurePoolRow'))}\n"
             f"  tournamentData: {K.ref(11400000, TOURNAMENT, 2)}\n"
             f"  summaryText: {ref(ctx.c('GameSet/Summary', 'tmp'))}\n"
             "  summaryFormat: '{dealt} of {total} games, drawn at random'\n"
             "  allDealtFormat: all {total} games\n"))
    info = chrome.child(N("Wall", "Wall", TL(MARGIN, WALL_HEAD_TOP, PV_W, WALL_TARGET_TOP + WALL_TARGET_H - WALL_HEAD_TOP)))
    info.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=3))
    label(info.child(N("Wall/Heading", "Heading", TL(0, 0, PV_W, WALL_HEAD_H))), "A different game every round.", "H2",
          "TextLight")
    label(info.child(N("Wall/Target", "Target", TL(0, WALL_TARGET_TOP - WALL_HEAD_TOP, PV_W, WALL_TARGET_H))), "", "Body",
          "TextLight")
    assert WALL_BRIEF_TOP + WALL_BRIEF_H <= BOTTOM, "the wall's words run off the bottom"
    return pool


# --------------------------------------------------------------------------------------------
# Rev 20 G (Docs/MENU_REDESIGN_B.md section 74, the approved R20ConfigureG2 board; Shombith 2026-10-26: "Go with G
# lovely. But remove the invite a friend button and remove the hold to launch"): the right column is the controls at
# the top, then ONE card - intensity turned with LB / RB, the pilots as a lineup of pedestals with ADD AI PILOT under
# them - and START full width at the foot.
# Rev 25 B (section 79; Shombith 2026-10-26: "Go with B and the signal sign ... the open panel that we used in the
# hangar use it here too" and "You can make the space bigger I guess bro, its too noisy if you cramp stuff up"): the
# Arena window (and so every voyage) takes the same card with six pedestals and the vessel strip for the pressed seat;
# intensity is a signal sign (bars rising to the level, no number); the card is the Hangar's open angled border; and
# the column widens from 680 to 920 by taking the room from the preview. The Maelstrom window keeps the Rev 4 column.
#   x 60 - 920                     the preview (860 x 620), the briefing under it
#   x 940 - 1860, y 196 - ...      the controls (VesselControlsPanel), the hull named on top
#   ... - 932                      the open card: intensity, pilots, (Arena) the vessel strip, ADD AI + the AI row
#   y 940 - 964                    why START cannot launch / waiting for others (only while it applies)
#   y 968 - 1048                   START
# --------------------------------------------------------------------------------------------

G_KINDS = ("arcade", "arena")                       # the windows with a live preview, FLY, the objective and the controls
CARD_KINDS = G_KINDS + ("maelstrom",)                # every window carries the open card (Rev 166 B: the Maelstrom too)
# Section 108 (Shombith, 2026-10-31: "when we press fullscreen it goes actual full screen rather the play area should
# extend as a tray and the other parts of the UI (right side) should get hidden"): FULL SCREEN slides the preview's right
# edge across the settings column, which fades (ConfigureCinema.extendAsTray); the preview renders that wide from the
# start and shows its centre (ModePreviewWindow.textureWidthScale), so the tray shows more arena, never a stretched one.
TRAY_EXTEND = SET_GAP + SET_W                        # the preview's right edge goes to the column's: 1160 -> 1860
TRAY_TEXTURE_SCALE = (PV_W + TRAY_EXTEND) / PV_W
TRAY_RIGHT_SIDE = ("ControlsPanel", "Steps", "Status", "Start")
# Rev 25 round 2 (Shombith 2026-10-26: "Bring the old preview card size. The controls tab does not need to be that big. We
# can make the detail view bigger also see texts are overlapping with images"): the preview is 1100 x 620 again and the
# right column 680; the controls are one compact panel and the card takes the rest of the column.
G_SET_X, G_SET_W = SET_X, SET_W
G_CTRL_H = 144                                       # the hull's name and two rows of two controls (section 84)
G_GAP = 14
G_START_H = 80
G_START_TOP = BOTTOM - G_START_H
G_STATUS_H = 24
G_STATUS_TOP = G_START_TOP - 4 - G_STATUS_H
G_CARD_TOP = TOP + G_CTRL_H + G_GAP
G_CARD_BOTTOM = G_STATUS_TOP - 8
G_PAD_L, G_PAD_R, G_PAD_T, G_PAD_B = 26, 52, 14, 18   # the right inset clears the leaning side (CARD_LEAN)
G_INNER = G_SET_W - G_PAD_L - G_PAD_R
# Section 82 (Shombith, 2026-10-26: "Decrease the size"): LB, the signal sign and RB as one small group under the caption.
G_INT_BODY_H = 34
G_INT_H = SEC_HEAD + G_INT_BODY_H
INT_KEY_W, INT_KEY_H, INT_KEY_GLYPH, INT_GAP = 54, 32, 24, 14
BAR_W, BAR_SLOT, BAR_H0, BAR_STEP = 12, 18, 8, 6       # the signal sign: bars 12 wide, rising 6 a step
# MaxMatchSeats / MaxArenaSeats (ArcadeGameConfigureModal); MaelstromDataSO.SeatCount's ceiling
G_SEATS = {"arcade": 9, "arena": 9, "maelstrom": 4}
PED_GAP = {"arcade": 6, "arena": 6, "maelstrom": 6}
PED_MAX_W = 150                                      # the widest a seat is drawn (ConfigureSeatLineup.maxSeatWidth)
# Rev 164 (section 259; Shombith 2026-12-02: no Pilots row, and no team set-ups on either window): under the lineup
# the picked seat's card - which seat, (Arena) its vessel row, the AI's difficulty (shown for an AI), a tile per team.
# ConfigureSeatCard moves the Domain row up into the Difficulty row's place while that row is hidden.
PED_MAX_H = 176                                      # a pedestal is no taller than this; the card's foot stays open
PED_MAX_H_OF = {"maelstrom": 240}                    # Rev 166 B: four seats, drawn large
SEAT_HEAD_H, SEAT_ROW_GAP, TILE_ROW_H, TILE_GAP = 24, 10, 46, 8
G_ACT_H = 44
AIC_GAP, AIC_PAD, AIC_MIN = 6, 20, 56   # the compact AI row: gap between plates, a plate's padding round its word, its least width
ADD_AI_W = 200          # leaves room for the four AI plates (Legendary is the widest) on the card's 602 inner width


def aic_btn_w(name):
    """A compact AI plate is as wide as its word needs (Legendary is twice Easy), never under AIC_MIN."""
    return max(AIC_MIN, math.ceil(K.label_width(name, "Label")) + AIC_PAD)


def aic_btn_x(i):
    return 40 + sum(aic_btn_w(n) + AIC_GAP for n, _ in AI_LEVELS[:i])


AIC_W = aic_btn_x(len(AI_LEVELS) - 1) + aic_btn_w(AI_LEVELS[-1][0])
STRIP_SLOTS = 6                                      # hull tiles on the strip; the < > arrows slide it over more hulls
G_STRIP_H = HULL_H                                   # Rev 164 C: one row - Vessel, < the hull pills >, its name, CLAIM
CARD_LEAN, CARD_KNEE, CARD_CHAMFER, CARD_RAIL = 40, 0.46, 30, 0.70


def ped_w(kind):
    return (G_INNER - (G_SEATS[kind] - 1) * PED_GAP[kind]) // G_SEATS[kind]


# Rev 170 B (Shombith, 2026-12-08: "Lets build B"): the crew stage under the seat's head on the Arcade card - the picked
# pilot's hull with a face on each of its seats and the seats as a list beside it, shown only for a vessel with crew seats
# (SO_Vessel.CrewSeats); the rows under it move up into its place while it is hidden (ConfigureSeatCard.crewShift).
CREW_KINDS = ("arcade",)
CREW_H, CREW_SPOTS = 144, 4                          # the picture is CREW_H square; four seats (the Orca's)
CREW_FACE, CREW_ROW_GAP, CREW_LIST_GAP = 28, 4, 14
CREW_ROW_H = (CREW_H - (CREW_SPOTS - 1) * CREW_ROW_GAP) // CREW_SPOTS
CREW_INVITE_W, CREW_INVITE_H = 52, 16                # the Invite pill under an empty seat's face (arc.social)
ORCA_SQUAD_ART = K.meta_guid("Assets/_Graphics/CardImages/Orca_large.png")   # placeholder until a card binds a hull


def g_sections(kind):
    """The card's sections, top to bottom, as (name, height) - the pilots' height fills what the others leave."""
    secs = [("intensity", G_INT_H), ("pilots", None), ("seat", SEAT_HEAD_H)]
    if kind in CREW_KINDS:
        secs.append(("crew", CREW_H))
    if kind == "maelstrom":
        secs.insert(0, ("games", G_GAMES_H))
    if kind == "arena":
        secs.append(("vessel", G_STRIP_H))
    return secs + [("ai", CHOICE_H), ("domain", TILE_ROW_H)]


# The gap under each section: the seat card's rows sit closer together than the card's sections.
SEC_GAP_AFTER = {"seat": 8, "crew": SEAT_ROW_GAP, "vessel": SEAT_ROW_GAP, "ai": SEAT_ROW_GAP}


def sec_gap(name):
    return SEC_GAP_AFTER.get(name, G_SEC_GAP)


G_SEC_GAP = 16


def g_card_top(kind):
    """The card sits under the controls panel; the Maelstrom window has none, so its card starts the column."""
    return TOP if kind == "maelstrom" else G_CARD_TOP


def g_card_h(kind):
    return G_CARD_BOTTOM - g_card_top(kind)


def ped_h(kind):
    """The card fills the column under the controls; the pedestals take what the other sections leave."""
    secs = g_sections(kind)
    fixed = G_PAD_T + G_PAD_B + sum(h for _, h in secs if h) + sum(sec_gap(n) for n, _ in secs[:-1])
    return min(PED_MAX_H_OF.get(kind, PED_MAX_H), g_card_h(kind) - fixed)


def g_content(kind):
    return [(n, h if h else ped_h(kind)) for n, h in g_sections(kind)]


def keycap_glyph(parent, key, glyph, size, colour):
    """A console prompt's button: the octagon outline and its letter (the boards' circled A, X, LB). Tinted by its
    KitButton through contentGraphics, so it reads on any fill (dark on START's lime)."""
    cap = parent.child(N(key, "Keycap", R(size=(size, size))))
    cap.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(colour, K.kit_sprite("kit_oct_line2"), preserve=True)) \
        .add("le", 114, le(pw=size, ph=size))
    g = cap.child(N(f"{key}/Glyph", "Glyph", STRETCH))
    g.add("cr", 222, K.canvas_renderer()).add("tmp", 114, K.tmp(glyph, "Label", colour, "center")) \
        .add("kt", 114, K.kit_text("Label", driven=True))
    return cap


def prompt_button(parent, key, name, r, glyph, caption, variant="Default", opaque=False, role="ButtonSmall", key_size=24,
                  sliver=10):
    """A KitButton drawn as a console prompt: the button's glyph (keycap_glyph) then its caption, centred. Fixed size
    (no fitter), so START fills its row. Play keeps the kit's gradient."""
    border, fillc, content = K.button_palette(variant, opaque)
    b = parent.child(N(key, name, r))
    ring_node(b, f"{key}/FocusRing", sliver)
    f = b.child(N(f"{key}/Fill", "Fill", STRETCH))
    f.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(fillc, K.kit_sprite(f"kit_sliver{sliver}_fill"), True, raycast=True))
    if variant == "Play":
        f.add("grad", 114, lambda ctx, go: mono(go, S["gradient"], "  lightenRight: 0.5\n"))
    f.add("le", 114, le(ignore=True))
    bd = b.child(N(f"{key}/Border", "Border", STRETCH))
    bd.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(border, K.kit_sprite(f"kit_sliver{sliver}_line1"), True)).add("le", 114, le(ignore=True))
    keycap_glyph(b, f"{key}/Keycap", glyph, key_size, content)
    content_keys = [(f"{key}/Keycap", "img"), (f"{key}/Keycap/Glyph", "tmp")]
    if caption:
        lab = b.child(N(f"{key}/Label", "Label", R(size=(K.label_width(caption, role), K.line_height(role)))))
        lab.add("cr", 222, K.canvas_renderer()).add("tmp", 114, K.tmp(caption, role, content)) \
            .add("kt", 114, K.kit_text(role, driven=True))
        content_keys.append((f"{key}/Label", "tmp"))
    b.add("button", 114, lambda ctx, go: mono(go, S["button"],
          K.SELECTABLE_FIELDS + f"  m_TargetGraphic: {ref(ctx.c(f'{key}/Fill', 'img'))}\n" + A.calls([])
          + f"  theme: {K.ref(11400000, K.THEME, 2)}\n  focusRing: {ref(ctx.c(f'{key}/FocusRing', 'img'))}\n"
          f"  variant: {K.VARIANTS[variant]}\n  fill: {1 if opaque else 0}\n"
          f"  fillGraphic: {ref(ctx.c(f'{key}/Fill', 'img'))}\n  borderGraphic: {ref(ctx.c(f'{key}/Border', 'img'))}\n"
          + refs("contentGraphics", [ctx.c(k, comp) for k, comp in content_keys])
          + f"  playGradient: {ref(ctx.c(f'{key}/Fill', 'grad') if variant == 'Play' else 0)}\n"))
    b.add("hlg", 114, K.hv_layout(False, (0, 0, 0, 0), 12, 4, (0, 0), (0, 0)))
    return b


def tint_button(target_key, nav=3, normal=0.55):
    """A uGUI Button tinting `target_key`'s graphic: dim at rest, full when pointed at, focused or pressed."""
    return lambda ctx, go: mono(go, A.BUTTON,
                                A.selectable(nav).replace("  m_Transition: 0\n", "  m_Transition: 1\n")
                                .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n",
                                         f"    m_NormalColor: {{r: {normal}, g: {normal}, b: {normal}, a: 1}}\n")
                                .replace("    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                                         "    m_HighlightedColor: {r: 1, g: 1, b: 1, a: 1}\n")
                                .replace("    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                                         "    m_SelectedColor: {r: 1, g: 1, b: 1, a: 1}\n")
                                + f"  m_TargetGraphic: {ref(ctx.c(target_key, 'img'))}\n" + A.calls([]))


def plain_image(parent, key, name, r, colour, sprite, raycast=False, preserve=True):
    """An Image painted by code (no KitThemedGraphic to repaint it): the pool, the rim, a pip's bar."""
    n = parent.child(N(key, name, r))
    n.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(colour, sprite, raycast=raycast, preserve=preserve))
    return n


# ConfigureSeatPedestal.prefab - one seat of the lineup. Each lineup sizes its instances (the Arcade's four are wider
# and taller than the Arena's six), so the seat is laid out to stretch: the images share the region above the words in
# fractions of it, and the words sit in fixed rows at the foot - no word ever sits on a picture (Shombith 2026-10-26:
# "texts are overlapping with images").
STATUS_ROW, NAME_ROW = 16, 24                        # px, from the foot up (Rev 164: no team stepper under them)
WORDS_H = STATUS_ROW + 2 + NAME_ROW                   # the word rows
IMG_TOP, IMG_GAP = 4, 6                               # the image region's inset from the top, its gap above the words
AVATAR_FROM = 0.40                                    # the portrait takes the region's top 60 %
HULL_TO = 0.36                                        # the hull the pilot stands on, under it (no overlap)


KICK = 22


def build_seat_pedestal():
    w, h = ped_w("arena"), ped_h("arena")
    root = N("root", "ConfigureSeatPedestal", R(size=(w, h)))
    root.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise"))
    region = lambda a0, a1, x0=0.0, x1=1.0: R((x0, a0), (x1, a1), (0, 0), (0, 0))
    foot = lambda y, hh: R((0, 0), (1, 0), (0, y + hh / 2), (-8, hh), (0.5, 0.5))
    name_y, status_y = STATUS_ROW + 2, 0

    # A taken seat: the portrait, the hull on its pool of the team's light, then name and status.
    pilot = root.child(N("Pilot", "Pilot", STRETCH))
    pilot.add("cg", 225, canvas_group(True))
    img = pilot.child(N("Pilot/Images", "Images", R((0, 0), (1, 1), (0, (WORDS_H + IMG_GAP - IMG_TOP) / 2),
                                                    (-4, -(WORDS_H + IMG_GAP + IMG_TOP)))))
    plain_image(img, "Pilot/Pool", "Pool", region(0.0, 0.16, 0.06, 0.94), (1.0, 1.0, 1.0, 0.85), K.kit_sprite("kit_pool"))
    plain_image(img, "Pilot/Rim", "Rim", region(0.02, 0.14, 0.12, 0.88), (1.0, 1.0, 1.0, 0.9), K.kit_sprite("kit_pool_rim"))
    # The seat the vessel strip is picking: its podium glows (a wider pool of the team's light and a white-hot rim,
    # breathing) - no outline round the pilot (Shombith 2026-10-26: "We do not need a selection icon we can glow the
    # podium below more"; the outline ran over the neighbouring portraits). Under the hull, inside the seat's width.
    lit = img.child(N("Pilot/Lit", "Lit", STRETCH))
    lit.add("cg", 225, canvas_group(False)).add("amb", 114, M.ambient("Breathe", period=1.6, amplitude=0.55))
    plain_image(lit, "Pilot/Lit/Halo", "Halo", region(0.0, 0.24, 0.0, 1.0), (1.0, 1.0, 1.0, 1.0), K.kit_sprite("kit_pool"))
    plain_image(lit, "Pilot/Lit/Core", "Core", region(0.02, 0.14, 0.12, 0.88), (1.0, 1.0, 1.0, 1.0), K.kit_sprite("kit_pool_rim"))
    hull = img.child(N("Pilot/Hull", "Hull", region(0.05, HULL_TO, 0.04, 0.96)))
    hull.add("cg", 225, canvas_group(True))
    art_node(hull, "Pilot/Hull/Art", "Art", STRETCH, SQUIRREL_ICON, preserve=True)
    glow = image_node(img, "Pilot/Glow", "LocalGlow", region(AVATAR_FROM - 0.03, 1.0, -0.05, 1.05), "Selection",
                      K.kit_sprite("kit_oct_fill"), alpha=0.4, preserve=True)
    glow.add("cg", 225, canvas_group(False))
    art_node(img, "Pilot/Avatar", "Avatar", region(AVATAR_FROM, 1.0), AVATAR_PLACEHOLDER, preserve=True)
    # The pilot and their hull as one button (its podium glows while the vessel strip picks this seat's hull).
    pick = img.child(N("Pilot/Pick", "Pick", STRETCH))
    pick.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True)) \
        .add("button", 114, plain_button(c("Pilot/Pick", "img"), nav=0))
    label_e(pilot.child(N("Pilot/Name", "Name", foot(name_y, NAME_ROW))), "Pilot", "Body", "TextLight", align="center")
    label_e(pilot.child(N("Pilot/Status", "Status", foot(status_y, STATUS_ROW))), "Host", "Label", "NeutralLightest",
            align="center")

    # An open seat: the + octagon in the portrait's place (its ring lights when pointed at or focused), the rim where
    # the pool would be, and "Open / Seat 04" in the word rows.
    opn = root.child(N("Open", "Open", STRETCH))
    opn.add("cg", 225, canvas_group(False))
    oimg = opn.child(N("Open/Images", "Images", R((0, 0), (1, 1), (0, (WORDS_H + IMG_GAP - IMG_TOP) / 2),
                                                  (-4, -(WORDS_H + IMG_GAP + IMG_TOP)))))
    plain_image(oimg, "Open/Rim", "Rim", region(0.02, 0.14, 0.12, 0.88), tok("Selection", 0.7), K.kit_sprite("kit_pool_rim"))
    plain_image(oimg, "Open/Ring", "Ring", region(0.30, 0.90, 0.1, 0.9), tok("Selection"), K.kit_sprite("kit_oct_fill"), raycast=True)
    image_node(oimg, "Open/Inner", "Inner", region(0.31, 0.89, 0.11, 0.89), "SurfaceVeryDark", K.kit_sprite("kit_oct_fill"),
               preserve=True)
    label(oimg.child(N("Open/Plus", "Plus", region(0.30, 0.90))), "+", "H1", "TextLight", align="center")
    label(opn.child(N("Open/Name", "Name", foot(name_y, NAME_ROW))), "Open", "Body", "TextLight", align="center")
    label(opn.child(N("Open/Line", "Line", foot(status_y, STATUS_ROW))), "Add an AI", "Label", "Selection", align="center")
    opn.add("button", 114, tint_button("Open/Ring"))

    # The x on an AI's seat (Rev 164: "the remove button thats weird"): a small soft button on the portrait's corner.
    kg = root.child(N("KickGroup", "KickGroup", R((1, 1), None, (-2, -2), (KICK, KICK), (1, 1))))
    kg.add("cg", 225, canvas_group(False))
    kick = kg.child(N("Kick", "Kick", STRETCH))
    kick.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_ring_fill"), raycast=True))
    kick.child(N("Kick/Ring", "Ring", STRETCH)).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("NeutralLightest"), K.kit_sprite("kit_round8_line1"), True))
    kick.child(N("Kick/Glyph", "Glyph", R((0.5, 0.5), None, (0, 0), (10, 10), (0.5, 0.5)))).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("TextLight"), K.chrome_sprite("chrome_close"), preserve=True))
    kick.add("audio", 114, A.menu_audio(2)) \
        .add("button", 114, lambda ctx, go: mono(go, A.BUTTON,
             A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n")
             + f"  m_TargetGraphic: {ref(ctx.c('Kick', 'img'))}\n"
             + A.calls([(ctx.c("Kick", "audio"), "CosmicShore.UI.MenuAudio", "PlayAudio")])))

    root.add("pedestal", 114, lambda ctx, go: mono(go, S["pedestal"],
             f"  seatGroup: {ref(ctx.c('root', 'cg'))}\n"
             f"  pilotGroup: {ref(ctx.c('Pilot', 'cg'))}\n"
             f"  openGroup: {ref(ctx.c('Open', 'cg'))}\n"
             f"  avatar: {ref(ctx.c('Pilot/Avatar', 'img'))}\n"
             f"  pool: {ref(ctx.c('Pilot/Pool', 'img'))}\n"
             f"  poolRim: {ref(ctx.c('Pilot/Rim', 'img'))}\n"
             f"  localGlow: {ref(ctx.c('Pilot/Glow', 'cg'))}\n"
             f"  nameText: {ref(ctx.c('Pilot/Name', 'tmp'))}\n"
             f"  statusText: {ref(ctx.c('Pilot/Status', 'tmp'))}\n"
             "  aiTag: {fileID: 0}\n"
             f"  hullImage: {ref(ctx.c('Pilot/Hull/Art', 'img'))}\n"
             f"  hullGroup: {ref(ctx.c('Pilot/Hull', 'cg'))}\n"
             f"  pickButton: {ref(ctx.c('Pilot/Pick', 'button'))}\n"
             f"  editingMark: {ref(ctx.c('Pilot/Lit', 'cg'))}\n"
             f"  podiumGlow: {ref(ctx.c('Pilot/Lit/Halo', 'img'))}\n"
             f"  kickButton: {ref(ctx.c('Kick', 'button'))}\n"
             f"  kickGroup: {ref(ctx.c('KickGroup', 'cg'))}\n"
             f"  seatButton: {ref(ctx.c('Open', 'button'))}\n"
             f"  openNameText: {ref(ctx.c('Open/Name', 'tmp'))}\n"
             f"  openLineText: {ref(ctx.c('Open/Line', 'tmp'))}\n"
             f"  colorSet: {K.ref(11400000, COLOR_SET, 2)}\n"
             f"  theme: {K.ref(11400000, K.THEME, 2)}\n"))
    return root


def g_section(cfg, key, y, h, caption, value, stagger):
    """A section of the open card: section() at the card's inset and inner width."""
    return section(cfg, key, y, h, caption, value, stagger, x=G_PAD_L, w=G_INNER)


def g_intensity(cfg, y):
    """Intensity as a signal sign (Rev 25: "just that signal sign"): LB, four bars rising left to right and lit up to
    the picked level, RB. The bars are the panel's intensity buttons; no numeral. What opens the next level sits on the
    caption row's right."""
    sec = g_section(cfg, "Step2", y, G_INT_H, "Intensity", None, 1)
    label(sec.child(N("Stepper/Hint", "Hint", TR(0, 2, G_INNER - 160, 18))), "Play 2 to unlock 3", "BodySmall",
          "NeutralLightest", align="right")
    body = sec.child(N("Stepper", "Stepper", TL(0, SEC_HEAD, G_INNER, G_INT_BODY_H)))
    bw, bh, pips_w = INT_KEY_W, INT_KEY_H, 4 * BAR_SLOT
    prompt_button(body, "Stepper/Prev", "Previous", R((0, 0.5), None, (0, 0), (bw, bh), (0, 0.5)), "LB", None,
                  key_size=INT_KEY_GLYPH)
    prompt_button(body, "Stepper/Next", "Next", R((0, 0.5), None, (bw + 2 * INT_GAP + pips_w, 0), (bw, bh), (0, 0.5)),
                  "RB", None, key_size=INT_KEY_GLYPH)
    tall = BAR_H0 + 3 * BAR_STEP
    assert tall + 2 <= G_INT_BODY_H and bh <= G_INT_BODY_H, "the intensity group is taller than its row"
    pips = body.child(N("Stepper/Pips", "Pips", R((0, 0.5), None, (bw + INT_GAP, 0), (pips_w, tall + 2), (0, 0.5))))
    for i in range(4):
        key = f"Stepper/Pips/Pip{i + 1}"
        pip = pips.child(N(key, f"Pip{i + 1}", R((0, 0), (0, 1), (i * BAR_SLOT + BAR_SLOT / 2, 0), (BAR_SLOT, 0), (0.5, 0.5))))
        pip.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True))
        plain_image(pip, f"{key}/Fill", "Fill", R((0.5, 0), None, (0, 1), (BAR_W, BAR_H0 + i * BAR_STEP), (0.5, 0)),
                    tok("SurfaceDark"), None, preserve=False)
        pip.add("button", 114, plain_button(c(key, "img")))
        pip.add("pip", 114, lambda ctx, go, key=key: mono(go, S["pip"], INTENSITY_LEGACY
                + f"  stepper: {ref(ctx.c('Stepper', 'stepper'))}\n  fill: {ref(ctx.c(f'{key}/Fill', 'img'))}\n"))
    body.add("stepper", 114, lambda ctx, go: mono(go, S["stepper"],
             refs("pips", [ctx.c(f"Stepper/Pips/Pip{i + 1}", "pip") for i in range(4)])
             + "  numeralText: {fileID: 0}\n"
             f"  hintText: {ref(ctx.c('Stepper/Hint', 'tmp'))}\n"
             f"  previousButton: {ref(ctx.c('Stepper/Prev', 'button'))}\n"
             f"  nextButton: {ref(ctx.c('Stepper/Next', 'button'))}\n"
             "  numerals:\n  - 1\n  - 2\n  - 3\n  - 4\n"
             "  unlockLine: Play {level} to unlock\n"
             f"  theme: {K.ref(11400000, K.THEME, 2)}\n"))
    return sec


def g_pilots(cfg, y, kind):
    """The pilots: a pedestal per seat the card can hold. ConfigureSeatLineup draws the seated pilots and ONE open
    seat after them and shares the row between them, so nine pedestals fit the card. The three domain columns stay,
    hidden, as the modal's seat book (its chips live in their strips). Rev 164: no caption row."""
    seats, gap, h = G_SEATS[kind], PED_GAP[kind], ped_h(kind)
    w = ped_w(kind)
    sec = cfg.child(N("Step3", "Step3", TL(G_PAD_L, y, G_INNER, h)))
    sec.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=2))
    lu = sec.child(N("Lineup", "Lineup", TL(0, 0, G_INNER, h)))
    for i in range(seats):
        lu.children.append(Inst(f"Seat{i + 1}", "ConfigureSeatPedestal", f"Seat{i + 1}",
                                TL(i * (w + gap), 0, w, h), [("root#in", "staggerIndex", i + 3, None)]))
    book = sec.child(N("SeatBook", "SeatBook", TL(0, 0, G_INNER, 10)))
    book.add("cg", 225, canvas_group(False))
    for i, (dname, dval) in enumerate(DOMAINS):
        book.children.append(Inst(f"Domain{dname}", "ConfigureDomainColumn", f"{dname}Column",
                                  TL(i * (COL_W + COL_GAP), 0, COL_W, TILE_H + 6 + SEAT_H),
                                  [("root#dtile", "domain", dval, None), ("root#in", "staggerIndex", i + 6, None)]))
    lu.add("lineup", 114, lambda ctx, go: mono(go, S["lineup"],
           refs("pedestals", [ctx.iref(f"Seat{i + 1}", "root#pedestal") for i in range(seats)])
           + f"  seatGap: {gap}\n  maxSeatWidth: {PED_MAX_W}\n"
           f"  aiProfiles: {K.ref(11400000, AI_PROFILES, 2)}\n"
           "  aiName: AI pilot\n  hostLine: Host\n  youLine: You\n  pilotLine: \n"
           "  aiDifficultyLine: '{difficulty} AI'\n  aiLine: AI\n"
           "  difficultyNames:\n" + "".join(f"  - {n}\n" for n, _ in AI_LEVELS)
           + "  openName: Open\n  seatLine: Add an AI\n"))
    return sec


def hidden_image(*a, **kw):
    """An Image that ships disabled: its component shows it (a picked plate, a dot a card may not need)."""
    body = K.image(*a, **kw)
    return lambda ctx, go: body(ctx, go).replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1)


def soft_button(target_key, audio_key):
    """A soft choice's button: a ColorTint on its plate (brighter when pointed at or focused), and the press sound."""
    return lambda ctx, go: mono(go, A.BUTTON,
        A.selectable().replace("  m_Transition: 0\n", "  m_Transition: 1\n")
        .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n", "    m_NormalColor: {r: 0.8, g: 0.8, b: 0.8, a: 1}\n")
        + f"  m_TargetGraphic: {ref(ctx.c(target_key, 'img'))}\n"
        + A.calls([(ctx.c(audio_key, "audio"), "CosmicShore.UI.MenuAudio", "PlayAudio")]))


def g_seat_head(cfg, y):
    """The picked seat's card starts here: a rule, then the seat's dot, "Seat 3", who sits there and their line."""
    head = cfg.child(N("SeatCard", "SeatCard", TL(G_PAD_L, y, G_INNER, SEAT_HEAD_H)))
    head.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=3))
    image_node(head, "SeatCard/Rule", "Rule", R((0, 1), (1, 1), (0, 7), (0, 1), (0.5, 1)), "SurfaceDark")
    head.child(N("SeatCard/Dot", "Dot", R((0, 0.5), None, (0, 0), (10, 10), (0, 0.5)))).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("TextLight"), K.kit_sprite("kit_ring_fill")))
    label(head.child(N("SeatCard/Seat", "Seat", TL(22, 2, 76, 20))), "Seat 1", "Label", "TextLight")
    label_e(head.child(N("SeatCard/Name", "Name", TL(104, 0, 300, 24))), "Pilot", "Body", "TextLight")
    label_e(head.child(N("SeatCard/Role", "Role", TR(0, 2, G_INNER - 104 - 300 - 12, 20))), "Host", "Label", "NeutralLightest",
            align="right")
    return head


def g_domain(cfg, y, kind):
    """A tile per team (Rev 164: "I want the domain selection to be better than arrows"): its dot, its name and how many
    pilots it holds; the seat's own team is lit in the team's colour; a press moves the picked seat there."""
    soft = SOFT[G_STYLE[kind]]
    row = cfg.child(N("DomainRow", "DomainRow", TL(G_PAD_L, y, G_INNER, TILE_ROW_H)))
    row.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=4))
    label(row.child(N("DomainRow/Caption", "Caption", TL(0, (TILE_ROW_H - 18) // 2, ROW_LABEL_W, 18))), "Domain", "Label",
          "NeutralLightest")
    w = (G_INNER - ROW_LABEL_W - 2 * TILE_GAP) // 3
    inset = 18 if soft["gap"] else 14          # a capsule's words sit further in from its round ends
    for i, (dname, _) in enumerate(DOMAINS):
        key = f"DomainRow/{dname}"
        tile = row.child(N(key, dname, TL(ROW_LABEL_W + i * (w + TILE_GAP), 0, w, TILE_ROW_H)))
        tile.add("cg", 225, canvas_group(True))
        tile.child(N(f"{key}/Plate", "Plate", STRETCH)).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite(soft["line"]), True, raycast=True))
        tile.child(N(f"{key}/Picked", "Picked", STRETCH)).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, hidden_image(tok("TextLight"), K.kit_sprite(soft["sel2"]), True))
        tile.child(N(f"{key}/Dot", "Dot", R((0, 0.5), None, (inset, 0), (10, 10), (0, 0.5)))).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("TextLight"), K.kit_sprite("kit_ring_fill")))
        left, right = inset + 20, inset + 28
        cap = tile.child(N(f"{key}/Name", "Name", R((0, 0), (1, 1), ((left - right) / 2, 0), (-(left + right), 0))))
        cap.add("cr", 222, K.canvas_renderer()) \
            .add("tmp", 114, text(dname, "Label", tok("NeutralLightest"))) \
            .add("kt", 114, K.kit_text("Label", "NeutralLightest", driven=True))
        label(tile.child(N(f"{key}/Count", "Count", R((1, 0), (1, 1), (-inset, 0), (28, 0), (1, 0.5)))), "0", "Label",
              "NeutralLightest", align="right")
        tile.add("audio", 114, A.menu_audio(2)).add("button", 114, soft_button(f"{key}/Plate", key))
    return row


def g_ai(cfg, y, kind):
    """The picked AI's difficulty, the last row of the seat card: hidden for a pilot's own seat."""
    style = G_STYLE[kind]
    row = cfg.child(N("DifficultyRow", "DifficultyRow", TL(G_PAD_L, y, G_INNER, CHOICE_H)))
    row.add("cg", 225, canvas_group(False))
    label(row.child(N("DifficultyRow/Caption", "Caption", TL(0, (CHOICE_H - 18) // 2, ROW_LABEL_W, 18))), "Difficulty", "Label",
          "NeutralLightest")
    assert ROW_LABEL_W + soft_row_w(style) <= G_INNER, f"{kind}: the difficulty choices run past the card"
    ai_row(row, soft_row_w(style), 0, compact_x=ROW_LABEL_W, style=style)
    return row


def g_crew(cfg, y):
    """Rev 170 B: the crew stage - the hull's picture with a face per seat on the seat's own place (ConfigureCrewStage
    puts each on its SO_Vessel.CrewSeats anchor), and the seats as a list beside it: the seat, its element, who sits there
    and what a press does. Hidden until the picked seat's hull has crew seats."""
    stage = cfg.child(N("CrewStage", "CrewStage", TL(G_PAD_L, y, G_INNER, CREW_H)))
    stage.add("cg", 225, canvas_group(False))
    pic = stage.child(N("CrewStage/Picture", "Picture", TL(0, 0, CREW_H, CREW_H)))
    art_node(pic, "CrewStage/Picture/Hull", "Hull", STRETCH, ORCA_SQUAD_ART, preserve=True)
    for i in range(CREW_SPOTS):
        key = f"CrewStage/Spot{i}"
        spot = pic.child(N(key, f"Spot{i}", R((0, 0), None, (CREW_H / 2, CREW_H / 2), (CREW_FACE, CREW_FACE), (0.5, 0.5))))
        spot.add("cg", 225, canvas_group(True))
        plain_image(spot, f"{key}/Ring", "Ring", STRETCH, tok("SurfaceLight"), K.kit_sprite("kit_ring_fill"), raycast=True)
        art_node(spot, f"{key}/Face", "Face", R((0.5, 0.5), None, (0, 0), (CREW_FACE - 6, CREW_FACE - 6), (0.5, 0.5)),
                 AVATAR_PLACEHOLDER, preserve=True)
        badge = spot.child(N(f"{key}/Ai", "Ai", R((1, 0), None, (4, -4), (22, 14), (1, 0))))
        badge.add("cg", 225, canvas_group(False))
        image_node(badge, f"{key}/Ai/Plate", "Plate", STRETCH, "SurfaceVeryDark", K.kit_sprite("kit_pill_line1"), sliced=True)
        label(badge.child(N(f"{key}/Ai/Word", "Word", STRETCH)), "AI", "Label", "NeutralLightest", align="center")
        # The atlas's arc.social proposal (2026-12-09, "a crew vessel's empty seat is the invite"): a pill under an empty
        # seat's face that opens the party panel's friends list. Its word is the stage's authored `invite` field, so the
        # label ships empty (like a row's Verb); hidden at rest and shown only on a seat a friend could take.
        inv = spot.child(N(f"{key}/Invite", "Invite", R((0.5, 0), None, (0, -2), (CREW_INVITE_W, CREW_INVITE_H), (0.5, 1))))
        inv.add("cg", 225, canvas_group(False))
        image_node(inv, f"{key}/Invite/Plate", "Plate", STRETCH, "Selection", K.kit_sprite("kit_pill_line1"), sliced=True,
                   raycast=True)
        label(inv.child(N(f"{key}/Invite/Word", "Word", STRETCH)), "", "Label", "TextLight", align="center")
        inv.add("audio", 114, A.menu_audio(2)).add("button", 114, tint_button(f"{key}/Invite/Plate", normal=1))
        spot.add("audio", 114, A.menu_audio(2)).add("button", 114, tint_button(f"{key}/Ring", normal=1))
    list_x = CREW_H + CREW_LIST_GAP
    list_w = G_INNER - list_x
    verb_w, elem_w, seat_w = 96, 72, 96
    occ_w = list_w - 12 - seat_w - 8 - elem_w - 8 - verb_w - 12
    assert occ_w >= 96, f"the crew list leaves a name {occ_w} px"
    assert CREW_ROW_H >= 28, f"a crew row is {CREW_ROW_H} px: too tight for a name"
    for i in range(CREW_SPOTS):
        key = f"CrewStage/Row{i}"
        row = stage.child(N(key, f"Row{i}", TL(list_x, i * (CREW_ROW_H + CREW_ROW_GAP), list_w, CREW_ROW_H)))
        row.add("cg", 225, canvas_group(True))
        row.child(N(f"{key}/Plate", "Plate", STRETCH)).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, K.image(tok("SurfaceLight"), K.kit_sprite(SOFT["seg"]["line"]), True, raycast=True))
        row.child(N(f"{key}/Picked", "Picked", STRETCH)).add("cr", 222, K.canvas_renderer()) \
            .add("img", 114, hidden_image(tok("Selection"), K.kit_sprite(SOFT["seg"]["sel1"]), True))
        ty = (CREW_ROW_H - 24) // 2
        label_e(row.child(N(f"{key}/Seat", "Seat", TL(12, ty, seat_w, 24))), "Helm", "Body", "TextLight")
        label_e(row.child(N(f"{key}/Element", "Element", TL(12 + seat_w + 8, ty + 2, elem_w, 20))), "Time", "Label",
                "NeutralLightest")
        label_e(row.child(N(f"{key}/Occupant", "Occupant", TR(12 + verb_w + 8, ty, occ_w, 24))), "AI", "Body", "TextLight",
                align="right")
        label_e(row.child(N(f"{key}/Verb", "Verb", TR(12, ty + 2, verb_w, 20))), "", "Label", "Selection", align="right")
        row.add("audio", 114, A.menu_audio(2)).add("button", 114, soft_button(f"{key}/Plate", key))
    stage.add("crewstage", 114, lambda ctx, go: mono(go, S["crewstage"],
        f"  hullImage: {ref(ctx.c('CrewStage/Picture/Hull', 'img'))}\n"
        f"  picture: {ref(ctx.rt('CrewStage/Picture'))}\n"
        "  spots:\n" + "".join(
            f"  - Rect: {ref(ctx.rt(f'CrewStage/Spot{i}'))}\n"
            f"    Group: {ref(ctx.c(f'CrewStage/Spot{i}', 'cg'))}\n"
            f"    Button: {ref(ctx.c(f'CrewStage/Spot{i}', 'button'))}\n"
            f"    Ring: {ref(ctx.c(f'CrewStage/Spot{i}/Ring', 'img'))}\n"
            f"    Face: {ref(ctx.c(f'CrewStage/Spot{i}/Face', 'img'))}\n"
            f"    AiBadge: {ref(ctx.c(f'CrewStage/Spot{i}/Ai', 'cg'))}\n"
            f"    Invite: {ref(ctx.c(f'CrewStage/Spot{i}/Invite', 'button'))}\n"
            f"    InviteGroup: {ref(ctx.c(f'CrewStage/Spot{i}/Invite', 'cg'))}\n"
            f"    InviteWord: {ref(ctx.c(f'CrewStage/Spot{i}/Invite/Word', 'tmp'))}\n" for i in range(CREW_SPOTS))
        + "  rows:\n" + "".join(
            f"  - Group: {ref(ctx.c(f'CrewStage/Row{i}', 'cg'))}\n"
            f"    Button: {ref(ctx.c(f'CrewStage/Row{i}', 'button'))}\n"
            f"    Picked: {ref(ctx.c(f'CrewStage/Row{i}/Picked', 'img'))}\n"
            f"    Seat: {ref(ctx.c(f'CrewStage/Row{i}/Seat', 'tmp'))}\n"
            f"    Element: {ref(ctx.c(f'CrewStage/Row{i}/Element', 'tmp'))}\n"
            f"    Occupant: {ref(ctx.c(f'CrewStage/Row{i}/Occupant', 'tmp'))}\n"
            f"    Verb: {ref(ctx.c(f'CrewStage/Row{i}/Verb', 'tmp'))}\n" for i in range(CREW_SPOTS))
        + "  aiName: AI\n  yourSeat: Your seat\n  sitHere: Sit here\n  taken: Taken\n  invite: Invite\n"
        + f"  colorSet: {K.ref(11400000, COLOR_SET, 2)}\n"
        f"  theme: {K.ref(11400000, K.THEME, 2)}\n"))
    return stage


def seat_card_body(ctx, go, kind):
    """ConfigureSeatCard on the seat's head row: it draws the head, shows the two rows and lights the team tiles."""
    crew = (f"  crewStage: {ref(ctx.c('CrewStage', 'crewstage'))}\n"
            f"  crewStageGroup: {ref(ctx.c('CrewStage', 'cg'))}\n"
            f"  crewShift: {CREW_H + sec_gap('crew')}\n") if kind in CREW_KINDS else \
        "  crewStage: {fileID: 0}\n  crewStageGroup: {fileID: 0}\n  crewShift: 0\n"
    return mono(go, S["seatcard"],
                f"  seatDot: {ref(ctx.c('SeatCard/Dot', 'img'))}\n"
                f"  seatText: {ref(ctx.c('SeatCard/Seat', 'tmp'))}\n"
                f"  nameText: {ref(ctx.c('SeatCard/Name', 'tmp'))}\n"
                f"  roleText: {ref(ctx.c('SeatCard/Role', 'tmp'))}\n"
                "  seatLine: Seat {n}\n"
                f"  difficultyRow: {ref(ctx.c('DifficultyRow', 'cg'))}\n"
                f"  domainRow: {ref(ctx.c('DomainRow', 'cg'))}\n"
                f"  difficultyRowRect: {ref(ctx.rt('DifficultyRow'))}\n"
                f"  domainRowRect: {ref(ctx.rt('DomainRow'))}\n"
                "  tiles:\n" + "".join(
                    f"  - Domain: {dval}\n"
                    f"    Group: {ref(ctx.c(f'DomainRow/{dname}', 'cg'))}\n"
                    f"    Button: {ref(ctx.c(f'DomainRow/{dname}', 'button'))}\n"
                    f"    Picked: {ref(ctx.c(f'DomainRow/{dname}/Picked', 'img'))}\n"
                    f"    Dot: {ref(ctx.c(f'DomainRow/{dname}/Dot', 'img'))}\n"
                    f"    Name: {ref(ctx.c(f'DomainRow/{dname}/Name', 'tmp'))}\n"
                    f"    Count: {ref(ctx.c(f'DomainRow/{dname}/Count', 'tmp'))}\n" for dname, dval in DOMAINS)
                + f"  colorSet: {K.ref(11400000, COLOR_SET, 2)}\n"
                f"  theme: {K.ref(11400000, K.THEME, 2)}\n"
                + crew
                + "  setByChallengeLine: Set by challenge\n"
                "  lockedTeamAlpha: 0.4\n")


def chevron(parent, key, name, r, glyph):
    """A < or > that steps a strip: the glyph alone on a clear hit area, white when pointed at, the selection blue when
    focused (a ColorTint on the glyph). Fixed size - a KitButton sizes itself to its label and spilled over the strip's
    end tiles (section 83)."""
    n = parent.child(N(key, name, r))
    n.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True))
    label(n.child(N(f"{key}/Glyph", "Glyph", STRETCH)), glyph, "Body", "TextLight", align="center")
    tint = (K.SELECTABLE_FIELDS.replace("  m_Transition: 0\n", "  m_Transition: 1\n")
            .replace("    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n", "    m_NormalColor: {r: 0.6, g: 0.6, b: 0.6, a: 1}\n")
            .replace("    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     "    m_HighlightedColor: {r: 1, g: 1, b: 1, a: 1}\n")
            .replace("    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}\n",
                     "    m_SelectedColor: {r: 0.23921569, g: 0.69803923, b: 1, a: 1}\n")
            .replace("    m_DisabledColor: {r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 0.5019608}\n",
                     "    m_DisabledColor: {r: 0.6, g: 0.6, b: 0.6, a: 0.25}\n"))
    n.add("button", 114, lambda ctx, go: mono(go, A.BUTTON, tint + f"  m_TargetGraphic: {ref(ctx.c(f'{key}/Glyph', 'tmp'))}\n"
                                               + A.calls([])))
    return n


def g_vessel(cfg, y):
    """Rev 164 C (section 259): the picked seat's hull as one row of the seat card - "Vessel", < the card's hulls as
    capsules >, the hull's name, and CLAIM (or, once claimed, CHANGE, which takes the claim back) at the row's end."""
    sec = cfg.child(N("Step1", "Step1", TL(G_PAD_L, y, G_INNER, G_STRIP_H)))
    sec.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=3))
    (cw, bh), (gw, _) = K.button_size("CLAIM", small=True), K.button_size("CHANGE", small=True)
    bw = max(cw, gw)
    label(sec.child(N("Step1/Caption", "Caption", TL(0, (G_STRIP_H - 18) // 2, ROW_LABEL_W, 18))), "Vessel", "Label",
          "NeutralLightest")
    aw, ag = 16, 2          # slim chevrons: the board has none, the game needs them past six hulls
    row_w = STRIP_SLOTS * HULL_W + (STRIP_SLOTS - 1) * HULL_GAP
    strip_w = row_w + 2 * (aw + ag)
    strip = sec.child(N("HullStrip", "HullStrip", TL(ROW_LABEL_W, 0, strip_w, HULL_H)))
    x0 = aw + ag
    for i in range(STRIP_SLOTS):
        strip.children.append(Inst(f"Hull{i + 1}", "ConfigureHullTile", f"Hull{i + 1}",
                                   TL(x0 + i * (HULL_W + HULL_GAP), 0, HULL_W, HULL_H)))
    chevron(strip, "PrevVesselButton", "PrevVesselButton", TL(0, 0, aw, HULL_H), "<")
    chevron(strip, "NextVesselButton", "NextVesselButton", TL(x0 + row_w + ag, 0, aw, HULL_H), ">")
    name_x = ROW_LABEL_W + strip_w + 10
    name_w = G_INNER - name_x - bw - 10
    assert name_w >= 64, f"the vessel row leaves the hull's name {name_w} px"
    label_e(sec.child(N("Step1/Value", "Value", TL(name_x, (G_STRIP_H - 24) // 2, name_w, 24))), "Dolphin", "Body", "TextLight")
    for key, caption, variant, w in (("Claim", "CLAIM", "Cta", cw), ("Change", "CHANGE", "Default", gw)):
        slot = sec.child(N(key, key, TR(0, (G_STRIP_H - bh) // 2, w, bh)))
        # CHANGE starts hidden (the panel shows it once the claim lands; the button has no CanvasGroup, so SetActive).
        hidden = [("root#go", "m_IsActive", 0, None)] if key == "Change" else []
        slot.children.append(Inst(f"{key}Button", "KitButtonSmall", f"{key}Button", STRETCH,
                                  K.button_mods("KitButtonSmall", variant, False, caption, small=True) + hidden))
    return sec


def open_card(chrome, kind):
    """The Hangar's open angled border (Rev 24 "2 Rail") as the configure card: open at the top-left, the rail along the
    top from 70 % across, chamfered into the right side, which leans in from 46 % down; the body fades in from faint."""
    top, h = g_card_top(kind), g_card_h(kind)
    card = chrome.child(N("Steps", "Steps", TL(G_SET_X, top, G_SET_W, h)))
    card.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=0))
    card.child(N("Steps/Fill", "Fill", STRETCH)).add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_cradle_card")))
    H.rail_border(card, G_SET_W, h, prefix="Steps/Border", lean=CARD_LEAN, knee=CARD_KNEE, rail_y=0, chamfer=CARD_CHAMFER,
                  start=CARD_RAIL)
    return card


def g_column(chrome, kind):
    """The right column (Rev 20 G, widened in Rev 25): the open card first in the chrome, so the pad lands on intensity
    - never on FLY or Back - then the controls above it."""
    cfg = open_card(chrome, kind)
    y = G_PAD_T
    head = None
    for name, h in g_content(kind):
        if name == "games":
            g_games(cfg, y)
        elif name == "intensity":
            g_intensity(cfg, y)
        elif name == "pilots":
            g_pilots(cfg, y, kind)
        elif name == "seat":
            head = g_seat_head(cfg, y)
        elif name == "crew":
            g_crew(cfg, y)
        elif name == "vessel":
            g_vessel(cfg, y)
        elif name == "ai":
            g_ai(cfg, y, kind)
        else:
            g_domain(cfg, y, kind)
            y += h
            break
        y += h + sec_gap(name)
    head.add("seatcard", 114, lambda ctx, go: seat_card_body(ctx, go, kind))
    assert y + G_PAD_B <= g_card_h(kind), f"{kind}: the card's sections run past its foot"
    assert ped_w(kind) >= 56, f"{kind}: nine seats leave a pedestal {ped_w(kind)} px"
    assert ped_h(kind) - WORDS_H - IMG_GAP - IMG_TOP >= 120, f"{kind}: the pedestals leave the portraits no room"
    if kind not in G_KINDS:
        return cfg
    ctrl = glass(chrome, "ControlsPanel", "ControlsPanel", TL(G_SET_X, TOP, G_SET_W, G_CTRL_H), 3)
    controls(ctrl, TL(PAD, PAD, G_SET_W - 2 * PAD, G_CTRL_H - 2 * PAD), cols=CTRL_COLS, inner_w=G_SET_W - 2 * PAD)
    name_w = (G_SET_W - 2 * PAD - (CTRL_COLS - 1) * 28) // CTRL_COLS - 36 - CTRL_NAME_RIGHT
    assert name_w >= K.label_width("Pulsefire Cannons", "Body"), f"a control's name has {name_w} px: it would be cut"
    assert (G_CTRL_H - 2 * PAD - 36) >= 2 * CTRL_CELL_H + 4, "the controls panel cannot show two rows"
    return cfg


def g_footer(chrome):
    """START full width at the foot of the right column; the line above it says why it cannot launch, or that the
    host is waiting for the others. No summary chips and no "Ready to launch" (Rev 19: the chips repeated what the
    window already shows)."""
    status = chrome.child(N("Status", "Status", TL(G_SET_X, G_STATUS_TOP, G_SET_W, G_STATUS_H)))
    status.add("cg", 225, canvas_group(True))     # the tray fades the whole right side (section 108)
    why = status.child(N("Status/Reason", "Reason", STRETCH))
    why.add("cg", 225, canvas_group(False))
    label_e(why, "", "Body", "Danger", align="center")   # why it cannot launch: a problem, so fire (never the spend gold)
    wait = status.child(N("Status/Waiting", "Waiting", STRETCH))
    wait.add("cg", 225, canvas_group(False)).add("amb", 114, M.ambient("Breathe", period=1.6, amplitude=0.5))
    label(wait, "Waiting for others...", "Body", "ControlActive", align="center")
    start = chrome.child(N("Start", "Start", TL(G_SET_X, G_START_TOP, G_SET_W, G_START_H)))
    start.add("in", 114, M.entrance("Rise", stagger=5)).add("cg", 225, canvas_group(True))
    prompt_button(start, "Start/Button", "StartButton", STRETCH, "A", "START", variant="Commit", opaque=True, role="Button",
                  key_size=34, sliver=14)


def fmt(v):
    return f"{v:.6g}"


MODAL_SCRIPT = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.cs"
MAELSTROM_DATA_SCRIPT = "Assets/_Scripts/Utility/DataContainers/Maelstrom/MaelstromDataSO.cs"


def seat_ceiling(kind):
    """The modal's seat ceiling for a card of this window (MatchSeatCeiling's house cap), read from the code."""
    if kind == "maelstrom":
        # The Maelstrom keeps its own field (2026-11-18: "Fixed-spawn scenes and Maelstrom keep their caps"): every
        # round seats MaelstromDataSO.SeatCount, clamped to at most this, whatever the house cap says.
        with open(os.path.join(REPO, MAELSTROM_DATA_SCRIPT), encoding="utf-8") as fh:
            return int(re.search(r"SeatCount => Mathf\.Clamp\(seatCount, 1, (\d+)\)", fh.read()).group(1))
    with open(os.path.join(REPO, MODAL_SCRIPT), encoding="utf-8") as fh:
        src = fh.read()
    name = "MaxArenaSeats" if kind == "arena" else "MaxMatchSeats"
    return int(re.search(rf"const int {name} = (\d+);", src).group(1))


def asset_path_of(guid):
    for root, _, files in os.walk(os.path.join(REPO, "Assets", "_SO_Assets")):
        for f in files:
            if f.endswith(".asset.meta"):
                full = os.path.join(root, f)
                with open(full, encoding="utf-8") as fh:
                    if f"guid: {guid}\n" in fh.read():
                        return os.path.relpath(full, REPO)[:-len(".meta")]
    raise AssertionError(f"no asset with guid {guid}")


# --------------------------------------------------------------------------------------------
# Upright (Docs/MENU_REDESIGN_B.md section 138, the picked Rev 63 B; Docs/UI_STYLE_GUIDE.md section 8): when a phone is
# held upright the canvas is 1080 wide (about 2337 tall on a 390 x 844-pt phone, 1920 on a 16:9 one) and every
# PortraitRect takes its pose. The same pieces at their PC sizes, stacked down one 1000-wide column under the band:
#   the header (title, star, Back, Leaderboard) - already stretched across the top, 40 in from each side
#   the preview, full width at 16:9 (FLY over its bottom-left as on PC)
#   (Arcade, Arena) the objective, the briefing, the controls panel, the open card widened to the column
#   (Maelstrom) the briefing, the game pool, the settings column widened to the column, its launch row under it
#   (Arcade, Arena) Status and START full width at the foot, anchored to the bottom edge
# PC is untouched: every pose here acts only upright (PortraitRect puts the authored pose back on a turn to landscape).
# --------------------------------------------------------------------------------------------

UP_W, UP_M = 1080, 40                        # the upright canvas's width and the content margin
UP_COL = UP_W - 2 * UP_M                     # the one column, 1000
UP_HEIGHTS = (1920, 2337)                    # a 16:9 phone and a 390 x 844-pt one, matched to the width
UP_PV_H = UP_COL * 9 // 16                   # the preview at 16:9: 562
UP_GAP = 14                                  # between stacked blocks (the PC G_GAP)
UP_TOP = TOP                                 # the preview starts where it does on PC, under the header
UP_FOOT = 40                                 # START's gap to the bottom edge (the safe area adds the home bar)
UP_INNER = UP_COL - G_PAD_L - G_PAD_R        # the open card's inner width upright: 922
UP_BRIEF_H = 64                              # two lines of Body, as under the Arcade's preview on PC
UP_POSTER_W = (UP_COL - (WALL_COLS - 1) * WALL_GAP) // WALL_COLS      # the Maelstrom's posters upright: 322 wide
# The friends orb draws over every window in the bottom-left corner (author_menu_arcade.ORB_*): the launch row starts
# right of it, the gutter every hub window keeps on PC, and runs to the column's right edge.
UP_LAUNCH_L = A.ORB_CLEARANCE
UP_LAUNCH_W = UP_W - UP_M - UP_LAUNCH_L
UP_ORB = (A.ORB_X, A.ORB_Y, A.ORB_SIZE + 4)       # the orb's box: x, y up from the bottom, size (plus air)


def find_node(root, key):
    """The node or instance with this key under root."""
    if root.key == key:
        return root
    for ch in getattr(root, "children", []):
        hit = find_node(ch, key)
        if hit is not None:
            return hit
    return None


def pose(root, key, r=None, **kw):
    """Put a PortraitRect on `key` (a node, or a nested instance as an added component)."""
    n = find_node(root, key)
    assert n is not None, f"upright: no {key!r} to pose"
    body = K.portrait_rect(r, **kw)
    if A.is_instance(n):
        assert not any(k == "portrait" for k, _, _ in n.added), f"upright: {key} posed twice"
        n.added.append(("portrait", 114, body))
    else:
        assert not any(k == "portrait" for k, _, _ in n.comps), f"upright: {key} posed twice"
        n.add("portrait", 114, body)


def BL(x, y, w, h):
    """A rect placed by its bottom-left corner, `y` up from the parent's bottom edge."""
    return R((0, 0), None, (x, y), (w, h), (0, 0))


def header_title_w():
    """The title row upright: it stops short of Back and LEADERBOARD on the header's right."""
    return UP_COL - (A.back_width() + 12 + K.button_size("LEADERBOARD", small=True)[0] + 12)


def upright_blocks(kind):
    """The column's blocks upright, top to bottom, as (key, (form, x, y, w, h), overlay): the arithmetic the poses and
    the validation share. TL is from the canvas's top-left, BL from its bottom-left. `overlay` blocks sit over or beside
    another (FLY over the preview) and stay out of the stack check."""
    y = UP_TOP
    if kind not in G_KINDS:
        # The Maelstrom (Rev 166 B): the Games row, the wall (posters narrowed to three a row), its words, the card.
        out = [("GameSet", ("TL", UP_M, y, UP_COL, GAMES_ROW_H), False)]
        y += GAMES_ROW_H + 16
        out.append(("Pool", ("TL", UP_M, y, UP_COL, WALL_H), False))
        y += WALL_H + UP_GAP
        wall_h = WALL_TARGET_TOP + WALL_TARGET_H - WALL_HEAD_TOP
        out.append(("Wall", ("TL", UP_M, y, UP_COL, wall_h), False))
        y += wall_h + 8
        out.append(("Briefing", ("TL", UP_M, y, UP_COL, UP_BRIEF_H), False))
        y += UP_BRIEF_H + UP_GAP
        out.append(("Steps", ("TL", UP_M, y, UP_COL, g_card_h(kind)), False))
        out.append(("Status", ("BL", UP_LAUNCH_L, UP_FOOT + G_START_H + 4, UP_LAUNCH_W, G_STATUS_H), False))
        out.append(("Start", ("BL", UP_LAUNCH_L, UP_FOOT, UP_LAUNCH_W, G_START_H), False))
        return out
    out = [("Preview", ("TL", UP_M, y, UP_COL, UP_PV_H), False)]
    out.append(("Fly", ("TL", UP_M + 24, y + UP_PV_H - 58, 460, 44), True))
    y += UP_PV_H + UP_GAP
    out.append(("Objective", ("TL", UP_M, y, UP_COL, 48), False))
    y += 48 + UP_GAP
    out.append(("Briefing", ("TL", UP_M, y, UP_COL, UP_BRIEF_H), False))
    y += UP_BRIEF_H + UP_GAP
    out.append(("ControlsPanel", ("TL", UP_M, y, UP_COL, G_CTRL_H), False))
    y += G_CTRL_H + UP_GAP
    out.append(("Steps", ("TL", UP_M, y, UP_COL, g_card_h(kind)), False))
    out.append(("Status", ("BL", UP_LAUNCH_L, UP_FOOT + G_START_H + 4, UP_LAUNCH_W, G_STATUS_H), False))
    out.append(("Start", ("BL", UP_LAUNCH_L, UP_FOOT, UP_LAUNCH_W, G_START_H), False))
    return out


def as_rect(spec):
    form, x, y, w, h = spec
    return TL(x, y, w, h) if form == "TL" else BL(x, y, w, h)


def rail_line_poses(w, h, prefix):
    """The open card's rail at a new width: the same lines (rail_border) re-placed. Only the horizontal runs change
    length - every angle depends on the lean, knee and chamfer, never the width - so each line keeps its rotation."""
    pts = H.rail_points(w, h, lean=CARD_LEAN, knee=CARD_KNEE, rail_y=0, chamfer=CARD_CHAMFER, start=CARD_RAIL)
    segs = [(f"{prefix}/Line{i}", a, b) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    x, y = pts[-1]
    segs.append((f"{prefix}/Dash", (x - 30, y), (x - 14, y)))
    out = []
    for key, (x0, y0), (x1, y1) in segs:
        length = math.hypot(x1 - x0, y1 - y0) + H.LINE_W
        out.append((key, R((0, 1), None, ((x0 + x1) / 2, -(y0 + y1) / 2), (length, H.LINE_W))))
    return out


def upright_g_card(root, kind):
    """The open card widened from 680 to the column: its sections take the new inner width (captions stay left, values
    and the CLAIM button stay right), the pedestals share it, the AI row stays on the right, the rail is re-drawn."""
    for key, r in rail_line_poses(UP_COL, g_card_h(kind), "Steps/Border"):
        pose(root, key, r)
    y = G_PAD_T
    for name, h in g_content(kind):
        if name == "games":
            pose(root, "StepGames", TL(G_PAD_L, y, UP_INNER, h))
        elif name == "intensity":
            pose(root, "Step2", TL(G_PAD_L, y, UP_INNER, h))
            pose(root, "Stepper", TL(0, SEC_HEAD, UP_INNER, G_INT_BODY_H))
        elif name == "pilots":
            # The lineup takes the width; ConfigureSeatLineup shares it between the seats it shows.
            pose(root, "Step3", TL(G_PAD_L, y, UP_INNER, h))
            pose(root, "Lineup", TL(0, 0, UP_INNER, h))
        elif name == "vessel":
            # The vessel row keeps its PC width on the left, like the rows under it.
            pose(root, "Step1", TL(G_PAD_L, y, G_INNER, h))
        y += h + sec_gap(name)


def upright(root, kind):
    """Every upright pose of one configure view (see the block comment above)."""
    for key, spec, _ in upright_blocks(kind):
        pose(root, key, as_rect(spec))
    pose(root, "Header/TitleRow", TL(0, 20, header_title_w(), 46))
    if kind in G_KINDS:
        ctrl_w = UP_COL - 2 * PAD
        pose(root, "Controls", TL(PAD, PAD, ctrl_w, G_CTRL_H - 2 * PAD))
        cell_w = (ctrl_w - (CTRL_COLS - 1) * 28) // CTRL_COLS
        pose(root, "Controls/Scroll/Viewport/Content", None, grid=dict(cell=(cell_w, CTRL_CELL_H)))
        # Shown only while flying: centred over the preview's top, as on PC.
        pose(root, "FlyingHint", R((0, 1), None, (UP_M + UP_COL / 2, -(UP_TOP + 34)), (820, 40)))
    else:
        dw = K.button_size("DEAL AGAIN", small=True)[0]
        pose(root, "GameSet/Summary", TL(deal_caption_w(), (GAMES_ROW_H - 20) // 2, UP_COL - deal_caption_w() - dw - 16, 20))
        pose(root, "Pool/Scroll/Viewport/Content", None, grid=dict(cell=(UP_POSTER_W, POSTER_H)))
        pose(root, "Wall/Heading", TL(0, 0, UP_COL, WALL_HEAD_H))
        pose(root, "Wall/Target", TL(0, WALL_TARGET_TOP - WALL_HEAD_TOP, UP_COL, WALL_TARGET_H))
    upright_g_card(root, kind)
    return root


def upright_rect(pr, canvas_h):
    """A posed top-level block's (x, top, w, h) on an upright canvas `canvas_h` tall, from its PortraitRect body (the
    blocks are children of full-canvas stretched parents; anchors are a point, never stretched)."""
    num = lambda f: tuple(float(v) for v in re.search(r"  %s: \{x: ([-\d.e]+), y: ([-\d.e]+)\}" % f, pr).groups())
    amin, amax, pv, pos, size = num("anchorMin"), num("anchorMax"), num("pivot"), num("anchoredPosition"), num("sizeDelta")
    assert amin == amax, "upright: a top-level block stretched (its width would follow the canvas, not the pose)"
    left = amin[0] * UP_W + pos[0] - pv[0] * size[0]
    bottom = amin[1] * canvas_h + pos[1] - pv[1] * size[1]
    return left, canvas_h - bottom - size[1], size[0], size[1]


def check_upright(files):
    """Every view's upright layout as committed: each block posed (movesRect) where upright_blocks puts it, inside the
    1000-wide column, the stack in order with no overlaps on a 1920- and a 2337-tall canvas, the card's inner pieces
    inside the column, and no view drawn as a fitted PC block (that is the fallback for screens with no pose)."""
    guid = K.meta_guid("Assets/_Scripts/UI/PortraitRect.cs")
    for kind, name in VIEW_NAME.items():
        text = files[prefab_path(name)]
        F = K.FileIds(name)
        assert "  drawAtPcScale: 1\n" not in text, f"{name}: drawn upright as the fitted PC layout (it has its own pose)"
        for canvas_h in UP_HEIGHTS:
            stack = []
            for key, spec, overlay in upright_blocks(kind):
                _, body = comp_doc(text, F(f"{key}#portrait"))
                assert body and f"guid: {guid}" in body, f"{name}: {key} has no upright pose"
                assert "  movesRect: 1\n" in body, f"{name}: {key}'s upright pose does not move it"
                x, top, w, h = upright_rect(body, canvas_h)
                assert x >= UP_M - 0.01 and x + w <= UP_W - UP_M + 0.01, \
                    f"{name}: {key} upright spans x {x:g}-{x + w:g}, outside the column {UP_M}-{UP_W - UP_M}"
                assert top >= UP_TOP - 0.01 and top + h <= canvas_h, \
                    f"{name}: {key} upright spans y {top:g}-{top + h:g}, off a {canvas_h}-tall canvas"
                ox, oy, osz = UP_ORB
                assert x >= ox + osz - 0.01 or top + h <= canvas_h - (oy + osz) + 0.01, \
                    f"{name}: {key} upright runs under the friends orb in the bottom-left corner on {canvas_h}"
                if not overlay:
                    stack.append((top, top + h, key))
            for (t0, b0, k0), (t1, b1, k1) in zip(stack, stack[1:]):
                assert b0 <= t1 + 0.01, f"{name}: upright {k0} (y {t0:g}-{b0:g}) overlaps {k1} (y {t1:g}-{b1:g}) on {canvas_h}"
        # The pieces inside the widened card / column stay inside it.
        inner = UP_INNER
        for key in ("Step2", "Step3", "Lineup") + (("Step1",) if kind == "arena" else ()):
            _, body = comp_doc(text, F(f"{key}#portrait"))
            assert body, f"{name}: {key} has no upright pose"
            x, _, w, _ = upright_rect(body, 0)
            assert x >= 0 and x + w <= (UP_COL if key.startswith("Step") or key == "Format" else inner) + 0.01, \
                f"{name}: {key} upright runs past its card ({x:g}-{x + w:g})"


def build_view(kind):
    root = N("root", VIEW_NAME[kind], STRETCH)
    # Opaque (Shombith 2026-10-26: the Arcade window's title and cards read through the 0.95 veil, words over words).
    image_node(root, "Veil", "Veil", R((0, 0), (1, 1), (0, -42), (0, -84)), "SurfaceBlack", alpha=1.0, raycast=True)
    # §67: the sea lines over the veil (Sea_Window.mat).
    root.child(M.window_sea_node("VeilLattice", rect=R((0, 0), (1, 1), (0, -42), (0, -84))))
    if kind in G_KINDS:
        preview_window(root, kind)

    # Everything but the preview. ConfigureCinema fades this one group while the player flies.
    chrome = root.child(N("Chrome", "Chrome", STRETCH))
    chrome.add("cg", 225, canvas_group(True))
    g_column(chrome, kind)
    g_footer(chrome)
    if kind in G_KINDS:
        fly_row(chrome, kind)
        objective_bar(chrome, TL(MARGIN + PV_W - 24 - 500, TOP + PV_H - 66, 500, 48))
    else:
        games_row(chrome)
        games_wall(chrome)
    briefing(chrome, kind)
    header(chrome, kind)
    if kind != "maelstrom":
        flying_hint(root)
        root.add("cinema", 114, lambda ctx, go: mono(go, S["cinema"],
                 f"  preview: {ref(ctx.c('Preview', 'window'))}\n"
                 f"  previewRect: {ref(ctx.rt('Preview'))}\n"
                 f"  chrome: {ref(ctx.c('Chrome', 'cg'))}\n"
                 f"  flyingHint: {ref(ctx.c('FlyingHint', 'cg'))}\n"
                 "  fadeSeconds: 0.35\n  fullOffsetMin: {x: 0, y: 0}\n  fullOffsetMax: {x: 0, y: -84}\n"
                 + (f"  extendAsTray: 1\n  trayExtend: {TRAY_EXTEND}\n"
                    + A.refs("rightSide", [ctx.c(k, "cg") for k in TRAY_RIGHT_SIDE])
                    + A.refs("followTray", [ctx.rt("Objective")])
                    if kind in G_KINDS else "")))

    root.add("panel", 114, lambda ctx, go: panel_body(ctx, go, kind))
    return upright(root, kind)


def vessel_names(ctx, kind):
    out = []
    if kind == "arena":
        out += [ctx.c("Step1/Value", "tmp"), ctx.c("Fly/Vessel", "tmp"), ctx.c("Controls/Vessel", "tmp")]
    elif kind == "arcade":
        out += [ctx.c("Fly/Vessel", "tmp"), ctx.c("Controls/Vessel", "tmp")]
    return out


def panel_body(ctx, go, kind):
    # Rev 20 G / Rev 25 / Rev 166 B: on every window the pips are the intensity buttons and START is the prompt slab.
    nodes = [ctx.c(f"Stepper/Pips/Pip{i + 1}", "pip") for i in range(4)] + [0, 0, 0]
    tiles = [ctx.iref(f"Domain{d}", "root#dtile") for d, _ in DOMAINS]
    start = ctx.c("Start/Button", "button")
    fields = (f"  gameNameText: {ref(ctx.c('Header/Title', 'tmp'))}\n"
              f"  briefing: {ref(ctx.c('Briefing', 'view'))}\n"
              f"  favoriteIcon: {ref(ctx.c('Header/Star', 'fav'))}\n"
              + refs("intensityButtons", nodes) + refs("domainTiles", tiles)
              + f"  seatLineup: {ref(ctx.c('Lineup', 'lineup'))}\n"
              + f"  seatCard: {ref(ctx.c('SeatCard', 'seatcard'))}\n"
              + f"  startButton: {ref(start)}\n"
              f"  waitingForOthersLabel: {ref(ctx.go('Status/Waiting'))}\n"
              f"  leaderboardButton: {ref(ctx.iref('LeaderboardButton', 'root#button'))}\n"
              f"  startUnavailableLabel: {ref(ctx.c('Status/Reason', 'tmp'))}\n"
              "  hostModal: {fileID: 0}\n  lobbyRow: {fileID: 0}\n  fillWithAIToggle: {fileID: 0}\n"
              + refs("vesselNameTexts", vessel_names(ctx, kind))
              + f"  eyebrowText: {ref(ctx.c('Header/Eyebrow', 'tmp'))}\n"
              "  vesselDescriptionText: {fileID: 0}\n"
              f"  vesselArt: {ref(0)}\n"
              "  intensityValueText: {fileID: 0}\n  intensityChipText: {fileID: 0}\n  seatValueText: {fileID: 0}\n"
              "  pilotsChipText: {fileID: 0}\n  readyLabel: {fileID: 0}\n")
    fields += f"  aiDifficultyPicker: {ref(ctx.c('AIRow', 'picker'))}\n"
    if kind in ("arcade", "arena"):
        fields += (f"  previewWindow: {ref(ctx.c('Preview', 'window'))}\n"
                   f"  controlsPanel: {ref(ctx.c('Controls', 'controls'))}\n"
                   f"  objectiveBox: {ref(ctx.c('Objective', 'view'))}\n"
                   f"  microToast: {ref(ctx.c('Preview/Toast', 'toast'))}\n")
    if kind == "arena":
        fields += (f"  roster: {K.ref(11400000, ARENA_ROSTER, 2)}\n"
                   "  vesselIcon: {fileID: 0}\n"
                   f"  prevButton: {ref(ctx.c('PrevVesselButton', 'button'))}\n"
                   f"  nextButton: {ref(ctx.c('NextVesselButton', 'button'))}\n"
                   f"  selectVesselButton: {ref(ctx.iref('ClaimButton', 'root#button'))}\n"
                   f"  changeVesselButton: {ref(ctx.iref('ChangeButton', 'root#button'))}\n"
                   + refs("hullTiles", [ctx.iref(f"Hull{i + 1}", "root#hull") for i in range(STRIP_SLOTS)])
                   + f"  seatCaptionText: {ref(ctx.c('Step1/Caption', 'tmp'))}\n"
                   "  ownSeatCaption: Vessel\n"
                   "  aiSeatCaption: Vessel\n"
                   "  autoVesselLine: Auto\n"
                   + refs("seatVesselNameTexts", [ctx.c("Step1/Value", "tmp")]))
    if kind == "maelstrom":
        # Rev 166 B: no clip, no format block, no per-intensity counts and no summary chip - the wall shows the deal,
        # one line names the race target.
        fields += ("  videoView: {fileID: 0}\n"
                   f"  poolList: {ref(ctx.c('Pool', 'list'))}\n"
                   f"  tournamentData: {K.ref(11400000, TOURNAMENT, 2)}\n"
                   f"  winTargetText: {ref(ctx.c('Wall/Target', 'tmp'))}\n"
                   "  gameCapText: {fileID: 0}\n"
                   "  winTargetLine: First domain to {points} points wins\n"
                   "  gameCapLine: \n  noGameCapLine: \n"
                   "  pointsByPlaceText: {fileID: 0}\n  seatsText: {fileID: 0}\n"
                   + refs("gameSetChips", [ctx.c(f"GameSet/{k}", "setchip") for k, *_ in GAME_SETS])
                   + "  gameSetValueText: {fileID: 0}\n  intensityGameTexts: []\n"
                   "  intensityGamesLine: '{games} games'\n  intensityAllLine: 'All {games}'\n"
                   "  gameSetChipText: {fileID: 0}\n"
                   "  gameSetChipLine: '{set} - {games} games'\n"
                   f"  dealAgainButton: {ref(ctx.iref('DealAgainButton', 'root#button'))}\n")
    return mono(go, S[PANEL_CLASS[kind]], fields)


# --------------------------------------------------------------------------------------------
# Prefab outputs
# --------------------------------------------------------------------------------------------


# --------------------------------------------------------------------------------------------
# The weekly leaderboard - LeaderboardRow / LeaderboardView (item 4b)
# --------------------------------------------------------------------------------------------

LB_ROW_W, LB_ROW_H = 1336, 58
REWARD_BANDS = ((1, 1, "1st", "100"), (2, 2, "2nd", "50"), (3, 3, "3rd", "20"), (4, 20, "4th - 20th", "10"),
                (21, 0, "21st and below", "5"))
# Docs/UI_COLOR_RULES.md: gold means spending only, so first place is the lime of a good outcome, then white, then the
# neutral blue (no gold / silver / bronze).
PODIUM = (("Podium1", 1, "Cta"), ("Podium2", 2, "TextLight"), ("Podium3", 3, "NeutralLightest"))
TABS = (("World", "chrome_globe", "World"), ("Regional", "chrome_pin", "Regional"), ("Friends", "chrome_people", "Friends"))
ALL_GAMES = A.ALL_GAMES
PROFILE_ICONS = A.PROFILE_ICONS


def color(tok_name, alpha=1.0):
    return K.col(tok(tok_name, alpha))


def build_leaderboard_row():
    root = N("root", "LeaderboardRow", R(size=(LB_ROW_W, LB_ROW_H)))
    root.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceDark", 0.35)))
    root.add("cg", 225, canvas_group(True)).add("le", 114, le(ph=LB_ROW_H)) \
        .add("in", 114, M.entrance("Rise", by_sibling=True, distance=8))
    rank = root.child(N("Rank", "Rank", R((0, 0.5), None, (32, 0), (60, 28), (0, 0.5))))
    rank.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("4", "Data", tok("TextLight"))) \
        .add("kt", 114, K.kit_text("Data", "TextLight", driven=True))
    image_node(root, "AvatarBack", "AvatarBack", R((0, 0.5), None, (156, 0), (40, 40)), "SurfaceDark",
               K.kit_sprite("kit_oct_fill"))
    art_node(root, "Avatar", "Avatar", R((0, 0.5), None, (156, 0), (38, 38)), AVATAR_PLACEHOLDER, preserve=True)
    name = root.child(N("Name", "Name", R((0, 0.5), None, (196, 0), (700, 26), (0, 0.5))))
    name.add("cr", 222, K.canvas_renderer()).add("tmp", 114, A.ellipsis(text("PILOT", "Body", tok("TextLight")))) \
        .add("kt", 114, K.kit_text("Body", "TextLight", driven=True))
    t = root.child(N("Time", "Time", R((1, 0.5), None, (-24, 0), (200, 28), (1, 0.5))))
    t.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text("1:04.88", "Data", tok("TextLight"), align="right")) \
        .add("kt", 114, K.kit_text("Data", "TextLight", driven=True))
    image_node(root, "Rule", "Rule", R((0, 0), (1, 0), (0, 0), (0, 1), (0.5, 0)), "SurfaceDark")
    return root


def podium_slot(parent, key, rank, accent, amin, amax, top, height):
    n = parent.child(N(key, key, R(amin, amax, (0, -top), (0, height), (0.5, 1))))
    n.add("cg", 225, canvas_group(False)).add("in", 114, M.entrance("Pop" if rank == 1 else "Rise", stagger=rank))
    first = rank == 1
    frame(n, f"{key}/Frame", 14, "SurfaceVeryDark", accent if first else "SurfaceDark")
    if first:
        n.children[-1].comps = [(k, cid, b) if k != "img" else
                                ("img", 114, K.image(tok(accent), K.kit_sprite("kit_sliver14_line2"), True))
                                for k, cid, b in n.children[-1].comps]
    badge = image_node(n, f"{key}/Badge", "Badge", R((0, 0.5), None, (46, 0), (46, 46)), accent,
                       K.kit_sprite("kit_hex_fill"), alpha=1.0 if rank != 3 else 0.55, preserve=True)
    num = badge.child(N(f"{key}/Badge/Num", "Num", STRETCH))
    label(num, str(rank), "H3", "SurfaceBlack", align="center")
    image_node(n, f"{key}/AvatarBack", "AvatarBack", R((0, 0.5), None, (122, 0), (62, 62)), "SurfaceDark",
               K.kit_sprite("kit_oct_fill"))
    av = art_node(n, f"{key}/Avatar", "Avatar", R((0, 0.5), None, (122, 0), (58, 58)), AVATAR_PLACEHOLDER, preserve=True)
    nm = n.child(N(f"{key}/Name", "Name", R((0, 0.5), (1, 0.5), ((170 - 20) / 2, 14), (-(170 + 20), 26))))
    nm.add("cr", 222, K.canvas_renderer()).add("tmp", 114, A.ellipsis(text("PILOT", "H3", tok("TextLight")))) \
        .add("kt", 114, K.kit_text("H3", "TextLight"))
    tm = n.child(N(f"{key}/Time", "Time", R((0, 0.5), None, (170, -16), (200, 26), (0, 0.5))))
    label(tm, "0:58.12", "Data", "TextLight")
    n.add("slot", 114, lambda ctx, go, k=key: mono(go, S["podium"],
          f"  group: {ref(ctx.c(k, 'cg'))}\n"
          f"  avatar: {ref(ctx.c(k + '/Avatar', 'img'))}\n"
          f"  nameText: {ref(ctx.c(k + '/Name', 'tmp'))}\n"
          f"  timeText: {ref(ctx.c(k + '/Time', 'tmp'))}\n"))
    return n


def reward_band(parent, i, lo, hi, caption, amount):
    key = f"Rewards/Band{i + 1}"
    n = parent.child(N(key, f"Band{i + 1}", TL(22, 52 + i * 48, 376, 44)))
    mark = n.child(N(f"{key}/Mark", "Mark", STRETCH))
    mark.add("cg", 225, canvas_group(False))
    frame(mark, f"{key}/Mark/Frame", 10, "SurfaceDark", "ControlActive")
    label(mark.child(N(f"{key}/Mark/You", "You", R((0, 0.5), None, (150, 0), (60, 16), (0, 0.5)))), "You", "Label",
          "ControlActive")
    label(n.child(N(f"{key}/Rank", "Rank", R((0, 0.5), None, (14, 0), (200, 24), (0, 0.5)))), caption, "Body", "TextLight")
    label(n.child(N(f"{key}/Amount", "Amount", R((1, 0.5), None, (-40, 0), (100, 26), (1, 0.5)))), amount, "Data",
          "Cta", align="right")   # what you win: good, so lime (the crystal beside it stays the currency's gold)
    ic = image_node(n, f"{key}/Crystal", "Crystal", R((1, 0.5), None, (-14, 0), (18, 18), (1, 0.5)), "Purchase",
                    K.chrome_sprite("chrome_crystal"), preserve=True)
    n.add("band", 114, lambda ctx, go: mono(go, S["band"],
          f"  minRank: {lo}\n  maxRank: {hi}\n  localMark: {ref(ctx.c(key + '/Mark', 'cg'))}\n"))
    return n


def tab_node(parent, i, key, icon, caption):
    k = f"Tabs/{key}"
    n = parent.child(N(k, key, TL(i * 120, 0, 120, 108)))
    ring = n.child(N(f"{k}/FocusRing", "FocusRing", R((0.5, 1), None, (0, 6), (100, 88), (0.5, 1))))
    ring.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("Cta", 0.0), K.kit_sprite("kit_hex_line2")))
    fill = n.child(N(f"{k}/Fill", "Fill", R((0.5, 1), None, (0, 0), (88, 76), (0.5, 1))))
    fill.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark"), K.kit_sprite("kit_hex_fill"), raycast=True))
    bord = n.child(N(f"{k}/Border", "Border", R((0.5, 1), None, (0, 0), (88, 76), (0.5, 1))))
    bord.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceDark"), K.kit_sprite("kit_hex_line2")))
    ic = n.child(N(f"{k}/Icon", "Icon", R((0.5, 1), None, (0, -22), (32, 32), (0.5, 1))))
    ic.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("NeutralLightest"), K.chrome_sprite(icon), preserve=True))
    lab = n.child(N(f"{k}/Label", "Label", R((0, 0), (1, 0), (0, 0), (0, 18), (0.5, 0))))
    lab.add("cr", 222, K.canvas_renderer()).add("tmp", 114, text(caption.upper(), "Label", tok("NeutralLightest"), align="center")) \
        .add("kt", 114, K.kit_text("Label", driven=True))
    n.add("tile", 114, A.tile_body(c(f"{k}/FocusRing", "img"), c(f"{k}/Fill", "img"), c(f"{k}/Border", "img"), 14,
                                   primary=[c(f"{k}/Icon", "img"), c(f"{k}/Label", "tmp")], unsel_primary="NeutralLightest",
                                   lock=None))
    # The hex tile keeps the 2px band in both states (KitTile's hex convention).
    body = n.comps[-1][2]
    n.comps[-1] = ("tile", 114, lambda ctx, go, b=body: b(ctx, go).replace(
        K.sprite_ref(K.kit_sprite("kit_sliver14_line1")), K.sprite_ref(K.kit_sprite("kit_hex_line2"))).replace(
        K.sprite_ref(K.kit_sprite("kit_sliver14_line2")), K.sprite_ref(K.kit_sprite("kit_hex_line2"))))
    n.add("audio", 114, A.menu_audio(11))
    return n


def build_leaderboard_view():
    root = N("root", "LeaderboardView", STRETCH)
    image_node(root, "Veil", "Veil", R((0, 0), (1, 1), (0, -42), (0, -84)), "SurfaceBlack", alpha=A.WINDOW_BACKDROP_ALPHA,
               raycast=True)
    root.child(M.window_sea_node("VeilSea", rect=R((0, 0), (1, 1), (0, -42), (0, -84))))

    right = root.child(N("Board", "Board", R((0, 1), (1, 1), ((500 - 40) / 2, -LEFT_TOP), (-(500 + 40), COL_H), (0.5, 1))))
    tabs = right.child(N("Tabs", "Tabs", TL(8, 0, 360, 108)))
    tabs.add("in", 114, M.entrance("Rise")).add("cg", 225, canvas_group(True))
    for i, (key, icon, cap) in enumerate(TABS):
        tab_node(tabs, i, key, icon, cap)
    thirds = (((0, 1), (0.326, 1)), ((0.337, 1), (0.663, 1)), ((0.674, 1), (1, 1)))
    for (key, rank, accent), (amin, amax), top, height in zip(PODIUM, (thirds[1], thirds[0], thirds[2]), (112, 132, 132), (130, 110, 110)):
        podium_slot(right, key, rank, accent, amin, amax, top, height)

    lst = right.child(N("List", "List", R((0, 1), (1, 1), (0, -260), (0, COL_H - 260), (0.5, 1))))
    lst.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=4))
    fill = lst.child(N("List/Fill", "Fill", STRETCH))
    fill.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceVeryDark", 0.92), K.kit_sprite("kit_sliver14_fill"), True)) \
        .add("th", 114, themed("SurfaceVeryDark", 0.92))
    lst.child(M.panel_sea_node("List/Grid"))
    bord = lst.child(N("List/Border", "Border", STRETCH))
    bord.add("cr", 222, K.canvas_renderer()) \
        .add("img", 114, K.image(tok("SurfaceDark"), K.kit_sprite("kit_sliver14_line1"), True)).add("th", 114, themed("SurfaceDark"))
    M.bracket_nodes(lst, "List/Bracket")
    section_label(lst, "List/HeadRank", "HeadRank", "Rank", TL(42, 28, 100, 18), "NeutralLightest")
    section_label(lst, "List/HeadPilot", "HeadPilot", "Pilot", TL(126, 28, 200, 18), "NeutralLightest")
    section_label(lst, "List/HeadTime", "HeadTime", "Time", TR(42, 28, 120, 18), "NeutralLightest", align="right")
    themed_line(lst, "List/HeadRule", "HeadRule", R((0, 1), (1, 1), (0, -54), (-44, 1), (0.5, 1)), "SurfaceDark")
    sc = lst.child(N("List/Scroll", "Scroll", R((0, 0), (1, 1), (0, -30), (-44, -100))))
    sc.add("scroll", 114, A.scroll_rect("List/Scroll/Viewport/Content", "List/Scroll/Viewport", 20))
    vp = sc.child(N("List/Scroll/Viewport", "Viewport", STRETCH))
    vp.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True)) \
        .add("mask", 114, A.rect_mask())
    content = vp.child(N("List/Scroll/Viewport/Content", "Content", R((0, 1), (1, 1), (0, 0), (0, 0), (0.5, 1))))
    content.add("vlg", 114, K.hv_layout(True, (0, 0, 0, 0), 4, 0, (1, 1), (1, 0))).add("csf", 114, K.fitter(0, 2))
    empty = lst.child(N("List/Empty", "Empty", R((0.5, 0.5), None, (0, -20), (700, 90))))
    empty.add("cg", 225, canvas_group(False))
    label(empty.child(N("List/Empty/Text", "Text", TL(0, 0, 700, 36))), "No times yet - be the first.", "H3", "TextLight",
          align="center")
    label(empty.child(N("List/Empty/Hint", "Hint", TL(0, 44, 700, 40))),
          "Finish this week's challenge to put a time on the board.", "Body", "NeutralLightest", align="center")

    left = root.child(N("Side", "Side", TL(40, LEFT_TOP, 420, COL_H)))
    best = left.child(N("Best", "Best", TL(0, 0, 420, 200)))
    best.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=1))
    frame(best, "Best/Frame", 14)
    M.bracket_nodes(best, "Best/Bracket")
    section_label(best, "Best/Title", "Title", "Your best run", TL(22, 22, 300, 18))
    label(best.child(N("Best/Rank", "Rank", TL(22, 46, 130, 58))), "-", "Display", "TextLight")
    label(best.child(N("Best/Time", "Time", TL(150, 66, 220, 30))), "--:--.--", "Data", "NeutralLightest")
    label(best.child(N("Best/Line", "Line", TL(22, 124, 376, 52))),
          "Your rank on this board and your best time this week. One attempt a day.", "BodySmall", "NeutralLightest",
          valign="top", wrap=True)
    rw = left.child(N("Rewards", "Rewards", TL(0, 220, 420, 340)))
    rw.add("cg", 225, canvas_group(True)).add("in", 114, M.entrance("Rise", stagger=2))
    frame(rw, "Rewards/Frame", 14)
    M.bracket_nodes(rw, "Rewards/Bracket")
    section_label(rw, "Rewards/Title", "Title", "Rewards", TL(22, 22, 300, 18))
    for i, band in enumerate(REWARD_BANDS):
        reward_band(rw, i, *band)
    label(rw.child(N("Rewards/Note", "Note", TL(22, 300, 376, 22))), "Paid in crystals when the week closes.",
          "BodySmall", "NeutralLightest")

    hd = root.child(N("Header", "Header", R((0, 1), (1, 1), (0, -108), (-80, 64), (0.5, 1))))
    hd.add("in", 114, M.entrance("Rise", distance=10)).add("cg", 225, canvas_group(True))
    label(hd.child(N("Header/Eyebrow", "Eyebrow", TL(0, 0, 600, 18))), "Weekly challenge - Leaderboard", "Label",
          "NeutralLightest")
    label(hd.child(N("Header/Title", "Title", TL(0, 20, 1100, 46))), "Weekly challenge", "H1", "TextLight")
    A.back_button(hd)
    back_w = 16 + (K.label_width("B", "Label") + 24) + 10 + K.label_width("BACK", "ButtonSmall") + 16
    cd = hd.child(N("Header/Countdown", "Countdown", R((1, 0), None, (-(back_w + 24), 6), (200, 28), (1, 0))))
    label(cd, "6d 03:12:09", "Data", "TextLight", align="right")
    label(hd.child(N("Header/EndsIn", "EndsIn", R((1, 0), None, (-(back_w + 24 + 212), 10), (120, 18), (1, 0)))),
          "Ends in", "Label", "NeutralLightest", align="right")

    lst.add("panel", 114, lambda ctx, go: mono(go, S["lbpanel"],
            f"  rowContainer: {ref(ctx.rt('List/Scroll/Viewport/Content'))}\n"
            f"  rowTemplate: {K.ref(K.FileIds('LeaderboardRow')('root#rt'), asset_guid('LeaderboardRow'))}\n"
            "  rowCount: 10\n"
            f"  templateRank: {K.ref(K.FileIds('LeaderboardRow')('Rank#tmp'), asset_guid('LeaderboardRow'))}\n"
            f"  templateAvatar: {K.ref(K.FileIds('LeaderboardRow')('Avatar#img'), asset_guid('LeaderboardRow'))}\n"
            f"  templateName: {K.ref(K.FileIds('LeaderboardRow')('Name#tmp'), asset_guid('LeaderboardRow'))}\n"
            f"  templateScore: {K.ref(K.FileIds('LeaderboardRow')('Time#tmp'), asset_guid('LeaderboardRow'))}\n"
            f"  templateBackground: {K.ref(K.FileIds('LeaderboardRow')('root#img'), asset_guid('LeaderboardRow'))}\n"
            "  titleText: {fileID: 0}\n"
            f"  emptyState: {ref(ctx.go('List/Empty'))}\n"
            f"  emptyStateText: {ref(ctx.c('List/Empty/Text', 'tmp'))}\n"
            "  emptyBoardMessage: No times yet - be the first.\n  loadingMessage: Loading...\n"
            f"  profileIcons: {K.ref(11400000, PROFILE_ICONS, 2)}\n"
            f"  localRowColor: {color('ControlActive')}\n  rowColor: {color('TextLight')}\n"
            "  localNameSuffix: ' *'\n"
            "  podiumColors:\n" + "".join(f"  - {color(accent)}\n" for _, _, accent in PODIUM)
            + refs("podium", [ctx.c(k, "slot") for k, _, _ in PODIUM])
            + refs("rewardBands", [ctx.c(f"Rewards/Band{i + 1}", "band") for i in range(len(REWARD_BANDS))])
            + f"  bestRankText: {ref(ctx.c('Best/Rank', 'tmp'))}\n"
            f"  bestTimeText: {ref(ctx.c('Best/Time', 'tmp'))}\n"
            f"  localRowBackground: {color('SurfaceDark')}\n"
            "  rowFadeDuration: 0.22\n  rowStagger: 0.04\n  maxStaggerTotal: 0.32\n  rowStartScale: 0.94\n"))
    return root


# --------------------------------------------------------------------------------------------
# VesselInfoCard.prefab - Yash's AI seat info card, in style B (rev 5)
# --------------------------------------------------------------------------------------------

CARD_ELEMENTS = (("Charge", 1), ("Mass", 2), ("Space", 3), ("Time", 4))
INFO_W, INFO_H = 420, 480


def build_info_card():
    """Opened by the (i) on an AI seat (ArcadeGameConfigureModal instantiates it over the modal): a glass card
    with a glowing border beside the settings column - the hull's art, the seat and element line, its name,
    the Hangar's line about it and its four element abilities. A tap outside or the X closes it."""
    root = N("root", "VesselInfoCard", STRETCH)
    root.active = False
    root.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceBlack", 0.35), raycast=True)) \
        .add("button", 114, plain_button(c("root", "img"), nav=0)).add("cg", 225, canvas_group(True))
    card = root.child(N("Card", "Card", TL(SET_X - SET_GAP - INFO_W, TOP + 24, INFO_W, INFO_H)))
    card.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image((1.0, 1.0, 1.0, 0.0), raycast=True))
    frame(card, "Card/Frame", 14, "SurfaceVeryDark", "ControlActive", fill_alpha=0.92)
    clip = card.child(N("Card/Art", "Art", TL(2, 2, INFO_W - 4, 150)))
    clip.add("cr", 222, K.canvas_renderer()).add("img", 114, K.image(tok("SurfaceBlack"))) \
        .add("th", 114, themed("SurfaceBlack")).add("mask", 114, A.rect_mask())
    image_node(clip, "Card/Art/Glow", "Glow", R(size=(360, 200)), "ControlActive", "006e134e05ff461bbd48ab3fd31629b4", alpha=0.35)
    art_node(clip, "Card/Art/Icon", "Icon", R(size=(260, 130)), SQUIRREL_ICON, preserve=True)
    image_node(clip, "Card/Art/Edge", "Edge", R((0, 0), (1, 0), (0, 1), (0, 2), (0.5, 0)), "ControlActive")
    label(card.child(N("Card/Subtitle", "Subtitle", TL(22, 166, INFO_W - 90, 18))), "Ruby AI  -  Space vessel", "Label",
          "ControlActive")
    label_e(card.child(N("Card/Name", "Name", TL(22, 186, INFO_W - 90, 40))), "SPARROW", "H2", "TextLight", align="left")
    close = A.small_button("Close", "Close", "Cancel", None, (1, 1), (1, 1), icon="chrome_close")
    close.rect = R((1, 1), None, (-14, -164), (32, 32), (1, 1))
    card.children.append(close)
    label(card.child(N("Card/Description", "Description", TL(22, 232, INFO_W - 44, 64))), "", "BodySmall",
          "TextLight", valign="top", wrap=True)
    grp = card.child(N("Card/Abilities", "Abilities", TL(22, 306, INFO_W - 44, 24 + 4 * 34)))
    label(grp.child(N("Card/Abilities/Heading", "Heading", TL(0, 0, 200, 18))), "Abilities", "Label", "NeutralLightest")
    for i, (el, _) in enumerate(CARD_ELEMENTS):
        k = f"Card/Abilities/{el}"
        row = grp.child(N(k, el, TL(0, 24 + i * 34, INFO_W - 44, 32)))
        image_node(row, f"{k}/Hex", "Hex", R((0, 0.5), None, (12, 0), (24, 21)), "TextLight", K.kit_sprite("kit_hex_fill"),
                   preserve=True)
        label_e(row.child(N(f"{k}/Name", "Name", R((0, 0.5), (1, 0.5), (19, 0), (-38, 24)))), "Ability", "Body",
                "TextLight", align="left")
        if i:
            image_node(row, f"{k}/Rule", "Rule", R((0, 1), (1, 1), (0, 0), (0, 1), (0.5, 1)), "SurfaceDark")
    root.add("popup", 114, lambda ctx, go: mono(go, S["popup"],
             f"  card: {ref(ctx.rt('Card'))}\n  canvasGroup: {ref(ctx.c('root', 'cg'))}\n"
             f"  vesselIcon: {ref(ctx.c('Card/Art/Icon', 'img'))}\n"
             f"  vesselNameText: {ref(ctx.c('Card/Name', 'tmp'))}\n"
             f"  subtitleText: {ref(ctx.c('Card/Subtitle', 'tmp'))}\n"
             f"  descriptionText: {ref(ctx.c('Card/Description', 'tmp'))}\n"
             "  abilitiesText: {fileID: 0}\n"
             "  abilityRows:\n" + "".join(
                 f"  - element: {v}\n    hex: {ref(ctx.c(f'Card/Abilities/{el}/Hex', 'img'))}\n"
                 f"    name: {ref(ctx.c(f'Card/Abilities/{el}/Name', 'tmp'))}\n" for el, v in CARD_ELEMENTS)
             + f"  abilitiesGroup: {ref(ctx.go('Card/Abilities'))}\n"
             f"  hexTint: {K.TOKEN_INDEX['NeutralLightest']}\n"
             "  subtitleTemplate: '{seat}  -  {element} vessel'\n  elementOnlyTemplate: '{element} vessel'\n"
             "  abilitiesHeading: ABILITIES\n  abilityBullet: '-  '\n"
             f"  backdropButton: {ref(ctx.c('root', 'button'))}\n"
             f"  closeButton: {ref(ctx.iref('Close', 'root#button'))}\n"
             "  openSeconds: 0.15\n"))
    return root


BUILDERS = {"ConfigureSeatChip": build_seat_chip, "ConfigureAbilityRow": build_ability_row,
            "ConfigurePoolRow": build_pool_row, "ConfigureIntensityNode": build_intensity_node,
            "ConfigureDomainColumn": build_domain_column, "ConfigureHullTile": build_hull_tile,
            "ConfigureView": lambda: build_view("arcade"), "ConfigureArenaView": lambda: build_view("arena"),
            "ConfigureMaelstromView": lambda: build_view("maelstrom"),
            "LeaderboardRow": build_leaderboard_row, "LeaderboardView": build_leaderboard_view,
            "VesselInfoCard": build_info_card, "ConfigureSeatPedestal": build_seat_pedestal}


def prefab_outputs():
    out = {}
    for name in PREFABS:
        out[prefab_path(name)] = prefab_text(BUILDERS[name](), name)
        out[prefab_path(name) + ".meta"] = K.PREFAB_META.format(g=asset_guid(name))
    out[OUT_DIR + ".meta"] = K.FOLDER_META.format(g=asset_guid("folder/Configure"))
    return out


# --------------------------------------------------------------------------------------------
# The ArcadeGameConfigureModal.prefab and Menu_Main.unity patches
# --------------------------------------------------------------------------------------------

# Objects the patches edit, measured 2026-10-14 (names and scripts are asserted before any write).
PREFAB_IDS = dict(root_go="3548093454574644931", content_go="7262487156279510012", modal="4357675176818844460",
                  retired={"4226051420078605782": "Border", "60959156505399860": "ConfigurationContent"})
SCENE_PI = "2098022921"
WINDOWS = {
    "arena": dict(root_go="3044068640210271855", content_go="9208280041627865936", modal="2844720265101833088",
                  retired={"2424655266495518074": "Border", "2007332722038735512": "ConfigurationContent"},
                  name="ArenaGameConfigureModal", panel_slot=0),
    "maelstrom": dict(root_go="2862063298324705436", content_go="8236171957964135843", modal="3097589415591017843",
                      retired={"3179743876454734729": "Border", "1611683190258469995": "ConfigurationContent"},
                      name="MaelstromGameConfigurationModal", panel_slot=2),
}
# Modal fields that named objects inside the retired subtrees, and what each becomes.
MODAL_REFS = {"selectedGameName": ("Header/Title#tmp", "tmp"), "selectedGameDescription": ("Briefing/Body#tmp", "tmp"),
              "selectedGameFavoriteIcon": ("Header/Star#fav", "favorite")}
MODAL_DROPPED = ("pcStepper", "dcStepper")       # the hidden steppers the d-pad used to drive


class Mount:
    """One view instance mounted under a window's Content, and the stubs its referrers need."""

    def __init__(self, file_key, view):
        self.view = view
        self.ctx = Ctx(file_key)
        self.inst = str(self.ctx.fid("View#inst"))
        self.stub = str(self.ctx.fid("View#stub"))
        self.guid = asset_guid(view)
        self.kind = {"ConfigureView": "minigame", "ConfigureArenaView": "arena", "ConfigureMaelstromView": "maelstrom"}[view]

    def src(self, key):
        return K.FileIds(self.view)(key)

    def stub_fid(self, key):
        return str(derived(self.src(key), self.inst))

    def stub_text(self, key, comp):
        return stub_doc(self.stub_fid(key), comp, self.src(key), self.guid, self.inst)

    def panel(self):
        return self.stub_fid("root#panel")

    def docs(self, parent_rt, mods=()):
        out = []
        K.emit_instance(self.ctx, K.Instance("View", self.view, self.guid, self.view, STRETCH, mods), parent_rt, out)
        out.append(self.stub_text("root#panel", self.kind))
        for key, comp in MODAL_REFS.values():
            out.append(self.stub_text(key, comp))
        return [K.unity_empty_scalars(d) for d in out]

    def ids(self):
        return {self.inst, self.stub, self.panel()} | {self.stub_fid(k) for k, _ in MODAL_REFS.values()}


def field_set(doc, name, value):
    pat = re.compile(r"^  " + re.escape(name) + r":.*(?:\n    .*)?$", re.M)
    found = pat.findall(doc)
    assert len(found) == 1, f"field {name} not found exactly once"
    return pat.sub(lambda _m: f"  {name}: {value}", doc)


def stretch_rt(doc):
    for f, v in (("m_AnchorMin", "{x: 0, y: 0}"), ("m_AnchorMax", "{x: 1, y: 1}"), ("m_AnchoredPosition", "{x: 0, y: 0}"),
                 ("m_SizeDelta", "{x: 0, y: 0}"), ("m_Pivot", "{x: 0.5, y: 0.5}")):
        doc = field_set(doc, f, v)
    return doc


def card_ref():
    return f"{{fileID: {K.FileIds('VesselInfoCard')('root#popup')}, guid: {asset_guid('VesselInfoCard')}, type: 3}}"


def field_put(doc, name, value, after):
    """field_set, or the line inserted after `after` when the field is not serialized yet (a field added in
    C# after the asset was last saved)."""
    if re.search(r"^  " + re.escape(name) + r":", doc, re.M):
        return field_set(doc, name, value)
    pat = re.compile(r"^(  " + re.escape(after) + r":.*(?:\n    .*)?)$", re.M)
    assert len(pat.findall(doc)) == 1, f"field {after} not found exactly once"
    return pat.sub(lambda m: f"{m.group(1)}\n  {name}: {value}", doc, count=1)


def chip_ref():
    return f"{{fileID: {K.FileIds('ConfigureSeatChip')('root#chip')}, guid: {asset_guid('ConfigureSeatChip')}, type: 3}}"


def rewrite_modal(doc, mount, modal_type=None, panels=None):
    for field, (key, _) in MODAL_REFS.items():
        doc = field_set(doc, field, ref(mount.stub_fid(key)))
    for field in MODAL_DROPPED:
        doc = field_set(doc, field, "{fileID: 0}")
    doc = field_set(doc, "chipPrefab", chip_ref())
    doc = field_put(doc, "vesselInfoPopupPrefab", card_ref(), "chipPrefab")
    if modal_type is not None:
        doc = field_set(doc, "ModalType", str(modal_type))
    if panels is not None:
        doc = T.set_block(doc, "launchPanels", K.refs_list("launchPanels", panels))
    return doc


def subtree(sc, go):
    """Every document under a GameObject - its components, child objects and, for a nested prefab
    instance, the PrefabInstance with every stripped stub and added object that belongs to it."""
    out = [go] + [c for c in sc.components(go) if sc.has(c)]
    for ch in sc.children(sc.rect_of(go)):
        head = sc.docs[ch].split("\n", 1)[0]
        if "stripped" in head:
            pid = re.search(r"m_PrefabInstance: \{fileID: (-?\d+)\}", sc.docs[ch]).group(1)
            out += instance_docs(sc, pid)
        else:
            out += subtree(sc, sc.go_of(ch))
    return out


def instance_docs(sc, pid):
    out = [pid]
    for fid in sc.order:
        if fid != pid and re.search(r"m_PrefabInstance: \{fileID: " + pid + r"\}", sc.docs[fid]):
            out.append(fid)
    # Added GameObjects / components (non-stripped documents parented into the instance).
    pi = sc.docs[pid]
    for added in re.findall(r"addedObject: \{fileID: (-?\d+)\}", pi):
        if sc.has(added):
            out += subtree(sc, added if sc.cls[added] == 1 else sc.go_of(added)) if sc.cls[added] in (1, 224) else [added]
    return out


def mount_window(sc, ids, mount, mods=()):
    """Retire a window's old Content children (while they exist) and mount `mount` there."""
    assert sc.has(ids["content_go"]) and sc.field(ids["content_go"], "m_Name") == "Content", "a window's Content moved"
    migrating = any(sc.has(g) for g in ids["retired"])
    if migrating:
        clash = mount.ids() & set(sc.order)
        assert not clash, f"minted fileIDs already present: {sorted(clash)[:3]}"
    for go, name in ids["retired"].items():
        if sc.has(go):
            assert sc.field(go, "m_Name") == name, f"retired root {go} is no longer {name}"
            for fid in dict.fromkeys(subtree(sc, go)):
                if sc.has(fid):
                    sc.remove(fid)
    for fid in list(sc.order):
        if fid in mount.ids():
            sc.remove(fid)
    content_rt = sc.rect_of(ids["content_go"])
    anchor = content_rt
    for d in mount.docs(content_rt, mods):
        sc.insert_after(anchor, T.doc_fid(d), d)
        anchor = T.doc_fid(d)
    sc.replace(content_rt, stretch_rt(T.set_block(sc.docs[content_rt], "m_Children",
                                                  K.refs_list("m_Children", [mount.stub]))))


def prefab_transform(text):
    sc = T.Scene(text)
    P = PREFAB_IDS
    assert sc.field(P["root_go"], "m_Name") == "ArcadeGameConfigureModal", "the modal prefab's root moved"
    assert sc.script(P["modal"]) == S["modal"], "ArcadeGameConfigureModal moved"
    mount = Mount("ArcadeGameConfigureModal/Configure", "ConfigureView")
    mount_window(sc, P, mount)
    sc.replace(P["modal"], rewrite_modal(sc.docs[P["modal"]], mount, modal_type=1,
                                         panels=["0", mount.panel(), "0"]))
    return sc.text(), mount


def scene_transform(text, new_prefab_text):
    sc = T.Scene(text)
    mounts = {}
    for kind, ids in WINDOWS.items():
        assert sc.field(ids["root_go"], "m_Name") == ids["name"], f"{ids['name']} moved"
        assert sc.script(ids["modal"]) == S["modal"], f"{ids['name']}'s modal copy moved"
        view = "ConfigureArenaView" if kind == "arena" else "ConfigureMaelstromView"
        mount = Mount(f"Menu_Main/Configure/{kind}", view)
        mods = [("root#panel", "hostModal", None, ref(ids["modal"]))]
        mount_window(sc, ids, mount, mods)
        sc.replace(ids["modal"], rewrite_modal(sc.docs[ids["modal"]], mount, panels=[]))
        mounts[kind] = mount

    lb = LEADERBOARD
    assert sc.field(lb["root_go"], "m_Name") == lb["name"], "the leaderboard window moved"
    assert sc.script(lb["modal"]) == S["lbmodal"], "WeeklyChallengeLeaderboardModal moved"
    board = BoardMount()
    mount_window(sc, lb, board)
    sc.replace(lb["modal"], rewrite_board_modal(sc.docs[lb["modal"]], board))
    mounts["leaderboard"] = board

    # The arcade modal's instance: overrides naming objects the prefab no longer has go, and the two
    # scene panels it lists are the new Arena / Maelstrom panels.
    pi = sc.docs[SCENE_PI]
    live = set(re.findall(r"^--- !u!\d+ &(-?\d+)", new_prefab_text, re.M))
    kept, seen = [], 0
    for m in re.finditer(r"    - target: \{fileID: (-?\d+), guid: [0-9a-f]{32},?\s*type: 3\}\n(?:      .*\n)+?"
                         r"      objectReference: .*\n(?:        .*\n)?", pi):
        seen += 1
        if m.group(1) in live:
            kept.append(m.group(0))
    assert seen == pi.count("    - target:"), "the arcade modal's overrides did not all parse"
    head, rest = pi.split("    m_Modifications:\n", 1)
    tail = rest[rest.index("    m_RemovedComponents:"):]
    body = "".join(kept)
    for kind, ids in WINDOWS.items():
        body = re.sub(r"(propertyPath: 'launchPanels\.Array\.data\[" + str(ids["panel_slot"]) +
                      r"\]'\n      value: \n      objectReference: )\{fileID: -?\d+\}",
                      lambda mm, k=kind: mm.group(1) + ref(mounts[k].panel()), body)
    sc.replace(SCENE_PI, head + "    m_Modifications:\n" + body + tail)
    return sc.text(), mounts


LEADERBOARD = dict(root_go="6411554931226249784", content_go="940898935156434695", modal="6411554931226249785",
                   name="LeaderboardConfigureModal",
                   retired={"1321063439027614107": "Background", "1620340554": "Header",
                            "3510227859404491540": "LeaderboardHeader", "1589591837": "Time",
                            "1368105608": "ButtonTabs", "1559680147": "LeaderboardScrollView",
                            "6857392746860362337": "CloseButton", "2024813792": "RankRewardButton",
                            "156670760": "RankRewardPanel"})
LB_REFS = {"panel": ("List#panel", "lbpanel"), "timeLeftText": ("Header/Countdown#tmp", "tmp"),
           "challengeTitleText": ("Header/Title#tmp", "tmp"), "worldTab": ("Tabs/World#tile", "tile"),
           "regionalTab": ("Tabs/Regional#tile", "tile"), "friendsTab": ("Tabs/Friends#tile", "tile")}
LB_DROPPED = ("rankRewardButton", "rankRewardPanel", "rankRewardBackdrop", "closeButton")


class BoardMount(Mount):
    def __init__(self):
        self.view = "LeaderboardView"
        self.ctx = Ctx("Menu_Main/Leaderboard")
        self.inst = str(self.ctx.fid("View#inst"))
        self.stub = str(self.ctx.fid("View#stub"))
        self.guid = asset_guid(self.view)
        self.kind = None

    def docs(self, parent_rt, mods=()):
        out = []
        K.emit_instance(self.ctx, K.Instance("View", self.view, self.guid, self.view, STRETCH, mods), parent_rt, out)
        for key, comp in LB_REFS.values():
            out.append(self.stub_text(key, comp))
        return [K.unity_empty_scalars(d) for d in out]

    def ids(self):
        return {self.inst, self.stub} | {self.stub_fid(k) for k, _ in LB_REFS.values()}


def rewrite_board_modal(doc, mount):
    for field, (key, _) in LB_REFS.items():
        doc = field_set(doc, field, ref(mount.stub_fid(key)))
    for field in LB_DROPPED:
        doc = field_set(doc, field, "{fileID: 0}")
    doc = field_set(doc, "timeLeftPrefix", "")
    # Fields added by item 4b (WeeklyChallengeLeaderboardModal.games / countdownInDays), in
    # declaration order right after challengeTitleText.
    doc = re.sub(r"^  games: .*\n|^  countdownInDays: .*\n", "", doc, flags=re.M)
    doc = re.sub(r"(^  challengeTitleText: .*\n)",
                 lambda m: m.group(1) + f"  games: {{fileID: 11400000, guid: {ALL_GAMES}, type: 2}}\n"
                 "  countdownInDays: 1\n", doc, count=1, flags=re.M)
    return doc


def outputs():
    out = prefab_outputs()
    modal_text = open(os.path.join(REPO, MODAL_PREFAB), encoding="utf-8").read()
    new_modal, _ = prefab_transform(modal_text)
    out[MODAL_PREFAB] = new_modal
    scene_text = open(os.path.join(REPO, SCENE), encoding="utf-8").read()
    out[SCENE], _ = scene_transform(scene_text, new_modal)
    return out


# --------------------------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------------------------

KIT_SOURCES = ("KitButton", "KitButtonSmall", "KitTile", "KitDivider", "KitKeycap", "KitCurrencyPill", "KitChip")


def known_guids():
    return T.known_guids() | PACKAGE


def prefab_source(guid, files):
    for name in PREFABS:
        if asset_guid(name) == guid:
            return files[prefab_path(name)]
    for name in KIT_SOURCES:
        if K.prefab_guid(name) == guid:
            return open(os.path.join(REPO, K.PREFAB_DIR, name + ".prefab"), encoding="utf-8").read()
    if guid == K.meta_guid(MODAL_PREFAB):
        return files[MODAL_PREFAB]
    raise AssertionError(f"no source prefab for guid {guid}")


def prefab_objects(guid, files, _memo=None):
    memo = {} if _memo is None else _memo
    if guid in memo:
        return memo[guid]
    text = prefab_source(guid, files)
    objs = A.anchors_of(text)
    for m in re.finditer(r"^--- !u!1001 &(-?\d+)\n(.*?)(?=^--- |\Z)", text, re.M | re.S):
        pid = int(m.group(1))
        src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", m.group(2)).group(1)
        objs |= {str(derived(o, pid)) for o in prefab_objects(src, files, memo)}
    memo[guid] = objs
    return objs


def check_sources(path, text, files, guids_owned):
    """Every stub, override target and added-object target names an object its prefab holds - for
    the prefabs this script authors (and the modal prefab); scene objects of other prefabs are not
    this script's to judge."""
    for src, g in re.findall(r"(?:target|m_CorrespondingSourceObject|targetCorrespondingSourceObject): "
                             r"\{fileID: (-?\d+), guid: ([0-9a-f]{32})", text):
        if g in guids_owned:
            assert src in prefab_objects(g, files), f"{path}: source object {src} is not in the prefab {g}"


def comp_doc(text, fid):
    return A.doc_of(text, fid)


def wired(text, body, field, want, name):
    m = re.search(r"^  " + field + r": \{fileID: (-?\d+)", body, re.M)
    assert m and m.group(1) != "0", f"{name}.{field} is not wired"
    cls, scr = A.kind_of(text, m.group(1))
    ok = cls == want if isinstance(want, int) else scr == want
    assert ok, f"{name}.{field} points at the wrong kind of object ({cls}, {scr})"


TMP, IMG = K.TMP_UGUI, K.IMAGE
PANEL_FIELDS = dict(gameNameText=TMP, briefing=S["briefing"], favoriteIcon=S["favorite"], startButton=S["button"],
                    waitingForOthersLabel=1, leaderboardButton=S["button"], startUnavailableLabel=TMP,
                    eyebrowText=TMP, intensityValueText=TMP, intensityChipText=TMP, seatValueText=TMP,
                    pilotsChipText=TMP, readyLabel=1)
PART_FIELDS = [
    ("ConfigureSeatChip", "root#chip", dict(avatarImage=IMG, localPlayerOutline=1, nameText=TMP, roleText=TMP,
                                            kickButton=S["button"], infoButton=A.BUTTON, hoverLabel=TMP)),
    ("VesselInfoCard", "root#popup", dict(card=224, canvasGroup=225, vesselIcon=IMG, vesselNameText=TMP,
                                          subtitleText=TMP, descriptionText=TMP, abilitiesGroup=1,
                                          backdropButton=A.BUTTON, closeButton=S["button"])),
    ("ConfigureAbilityRow", "root#row", dict(icon=IMG, elementPetal=IMG, nameText=TMP, descriptionText=TMP,
                                             chipGlyph=IMG, chipLabel=TMP)),
    ("ConfigurePoolRow", "root#entry", dict(brief=S["brief"])),
    ("ConfigurePoolRow", "root#brief", dict(art=S["cover"], nameText=TMP, shortText=TMP, detailText=TMP, hullImage=IMG,
                                            flower=S["flower"])),
    ("ConfigureIntensityNode", "root#node", dict(tile=S["tile"], nodeGroup=225, numeralText=S["kt"],
                                                 captionText=S["kt"], meterGroup=225, meterGrow=S["entrance"],
                                                 goalText=S["kt"], goalGroup=225, routeStub=225)),
    ("ConfigureDomainColumn", "root#dtile", dict(button=S["tile"], labelText=TMP, addAiButton=S["button"],
                                                 tile=S["tile"], borderImage=IMG, accent=IMG, columnGroup=225,
                                                 lineText=S["kt"], countText=S["kt"], openSeatGroup=225,
                                                 addAiGroup=225)),
    ("ConfigureHullTile", "root#hull", dict(tile=S["tile"], art=IMG, group=225)),
    ("ConfigureSeatPedestal", "root#pedestal", dict(seatGroup=225, pilotGroup=225, openGroup=225, avatar=IMG, pool=IMG,
                                                    poolRim=IMG, localGlow=225, nameText=TMP, statusText=TMP,
                                                    kickButton=A.BUTTON,
                                                    kickGroup=225, seatButton=A.BUTTON, openNameText=TMP,
                                                    openLineText=TMP, hullImage=IMG, hullGroup=225,
                                                    pickButton=A.BUTTON, editingMark=225,
                                                    podiumGlow=IMG)),
]
# Rev 20 G: the arcade window drops the summary chips, the "Ready to launch" line and the step value under intensity
# (the stepper's numeral says it).
G_DROPPED = ("intensityValueText", "intensityChipText", "pilotsChipText", "readyLabel", "seatValueText")


def validate_prefabs(files):
    M.require_entrances(files, {prefab_path("ConfigureAbilityRow"): 1, prefab_path("LeaderboardRow"): 1})
    guids = known_guids()
    minted = {re.search(r"^guid: (\w+)$", t, re.M).group(1) for p, t in files.items() if p.endswith(".meta")}
    owned = {asset_guid(n) for n in PREFABS} | {K.prefab_guid(n) for n in KIT_SOURCES}
    for path, text in files.items():
        if path.endswith(".meta") or path == SCENE:
            continue
        A.check_file(path, text, guids, minted)
        check_sources(path, text, files, owned)
    for name, comp, wanted in PART_FIELDS:
        text = files[prefab_path(name)]
        _, body = comp_doc(text, K.FileIds(name)(comp))
        assert body, f"{name}: no {comp}"
        for field, want in wanted.items():
            wired(text, body, field, want, name)
    # Section 82: the strip's tiles are quiet - an outline only on the pick (and under the pointer), no names.
    hull_tile = files[prefab_path("ConfigureHullTile")]
    _, hull_kt = comp_doc(hull_tile, K.FileIds("ConfigureHullTile")("root#tile"))
    # Rev 164 C: the hulls are round pills, outlined at rest like every other choice in the window.
    assert K.kit_sprite("kit_pill_line1") in hull_tile, "ConfigureHullTile: the hull pill lost its round outline"
    assert "  m_Name: Name\n" not in hull_tile, "ConfigureHullTile: the hull's name is back on the tile"
    # The seat being picked glows on its podium; no outline round the pilot (it ran over the neighbours' portraits).
    ped = files[prefab_path("ConfigureSeatPedestal")]
    P = K.FileIds("ConfigureSeatPedestal")
    assert K.kit_sprite("kit_sliver10_line2") not in ped, "ConfigureSeatPedestal: the selection outline is back round the pilot"
    _, lit_amb = comp_doc(ped, P("Pilot/Lit#amb"))
    assert lit_amb and f"  mode: {M.AMBIENT['Breathe']}\n" in lit_amb, "ConfigureSeatPedestal: the picked seat's podium does not breathe"

    # Rev 5: a seat row's hover never grows the row (its neighbours would be covered); the hull's name takes
    # the place of the name and role instead. The card names all four elements' abilities.
    chip = files[prefab_path("ConfigureSeatChip")]
    _, cbody = comp_doc(chip, K.FileIds("ConfigureSeatChip")("root#chip"))
    assert "  hoverScale: 1\n" in cbody and "  hoverReplacesText: 1\n" in cbody, \
        "the seat row's hover must keep its size and replace the name and role (DomainAvatarChip.hoverReplacesText)"
    card = files[prefab_path("VesselInfoCard")]
    _, pbody = comp_doc(card, K.FileIds("VesselInfoCard")("root#popup"))
    rows = re.findall(r"^  - element: (\d+)\n    hex: \{fileID: (-?\d+)\}\n    name: \{fileID: (-?\d+)\}", pbody, re.M)
    assert [r[0] for r in rows] == ["1", "2", "3", "4"] and all(r[1] != "0" and r[2] != "0" for r in rows), \
        "the info card needs a wired row for each of Charge, Mass, Space and Time"
    assert f"  hexTint: {K.TOKEN_INDEX['NeutralLightest']}\n" in pbody, "the info card's hexes wear an element colour again"

    # The intensity node writes the shared IntVariable, or the modal's selection never reaches the
    # session (IntensitySelectButton.SetSelected).
    node = files[prefab_path("ConfigureIntensityNode")]
    assert f"selectedIntensityCount: {{fileID: 11400000, guid: {INTENSITY_VAR}" in node, \
        "the intensity node does not write the shared intensity variable"

    # The domain strip is a layout group the modal parents chips under (DomainInfoData.avatarStrip).
    col = files[prefab_path("ConfigureDomainColumn")]
    _, dtile = comp_doc(col, K.FileIds("ConfigureDomainColumn")("root#dtile"))
    strip = re.search(r"avatarStrip: \{fileID: (-?\d+)\}", dtile).group(1)
    assert A.kind_of(col, strip) == (114, K.VLAYOUT), "the domain column's avatarStrip is not its seat VLG"

    board = files[prefab_path("LeaderboardView")]
    BV = K.FileIds("LeaderboardView")
    _, panel = comp_doc(board, BV("List#panel"))
    assert panel, "LeaderboardView: no WeeklyChallengeLeaderboardPanel"
    for field, want in (("emptyState", 1), ("emptyStateText", TMP), ("bestRankText", TMP), ("bestTimeText", TMP)):
        wired(board, panel, field, want, "LeaderboardView")
    slots = re.findall(r"^  - \{fileID: (-?\d+)\}", panel.split("  podium:")[1].split("  rewardBands:")[0], re.M)
    assert len(slots) == 3 and all(A.kind_of(board, x) == (114, S["podium"]) for x in slots), "the podium needs three slots"
    bands = re.findall(r"^  - \{fileID: (-?\d+)\}", panel.split("  rewardBands:")[1].split("  bestRankText:")[0], re.M)
    assert len(bands) == len(REWARD_BANDS) and all(A.kind_of(board, x) == (114, S["band"]) for x in bands), \
        "the rewards table needs its five bands"
    ranges = []
    for x in bands:
        b = comp_doc(board, x)[1]
        ranges.append((int(re.search(r"minRank: (\d+)", b).group(1)), int(re.search(r"maxRank: (\d+)", b).group(1))))
    for (lo, hi), (nlo, _) in zip(ranges, ranges[1:]):
        assert hi and nlo == hi + 1, f"reward bands must tile without overlap (Q4): {ranges}"
    assert ranges[-1][1] == 0, "the last reward band must be open-ended"
    tmpl = f"rowTemplate: {{fileID: {K.FileIds('LeaderboardRow')('root#rt')}, guid: {asset_guid('LeaderboardRow')}"
    assert tmpl in panel, "the row template is not the LeaderboardRow prefab"

    for kind, view in VIEW_NAME.items():
        text = files[prefab_path(view)]
        V = K.FileIds(view)
        # No window fits a Pilots column any more (Rev 20 G, Rev 25, and Rev 166 B for the Maelstrom): the pilots are the
        # pedestal lineup and the domain columns a hidden seat book, which a ConfigurePilotsFit would move START to fit.
        assert S["fit"] not in text, f"{view}: ConfigurePilotsFit would move START and the lineup to fit the hidden seat book"
        cls, body = comp_doc(text, V("root#panel"))
        assert body and S[PANEL_CLASS[kind]] in body, f"{view}: the root carries no {PANEL_CLASS[kind]} launch panel"
        for field, want in PANEL_FIELDS.items():
            if field in G_DROPPED:
                assert re.search(r"^  " + field + r": \{fileID: 0\}", body, re.M), f"{view}: {field} is back (Rev 20 G dropped it)"
                continue
            wired(text, body, field, want, view)
        nodes = re.findall(r"^  - \{fileID: (-?\d+)\}", body.split("  intensityButtons:")[1].split("  domainTiles:")[0], re.M)
        live = [n for n in nodes if n != "0"]
        assert len(live) == 4 and len(set(live)) == 4, f"{view}: needs four distinct intensity nodes, ascending"
        assert all(A.kind_of(text, n) == (114, S["pip"]) for n in live), f"{view}: an intensity entry is not a pip"
        validate_g(text, body, V, kind, view)
        tiles = re.findall(r"^  - \{fileID: (-?\d+)\}", body.split("  domainTiles:")[1].split("  startButton:")[0], re.M)
        assert len(tiles) == 3 and all(A.kind_of(text, t) == (114, S["dtile"]) for t in tiles), \
            f"{view}: needs the three domain tiles"
        assert "  hostModal: {fileID: 0}\n" in body, f"{view}: hostModal must stay empty in the prefab (scene-only)"
        # The AI difficulty row, on every window: every mode offers it (AIDifficultyRules.IsOfferedFor, 2026-10-26).
        wired(text, body, "aiDifficultyPicker", S["aipicker"], view)
        _, pick = comp_doc(text, V("AIRow#picker"))
        assert pick.count("  - Difficulty: ") == len(AI_LEVELS) and "Button: {fileID: 0}" not in pick, \
            f"{view}: the AI difficulty row needs Easy, Medium, Hard and Legendary, each with its button"
        doms = []
        for d, _ in DOMAINS:
            m = re.search(r"target: \{fileID: (\d+), guid: " + asset_guid("ConfigureDomainColumn") +
                          r", type: 3\}\n      propertyPath: domain\n      value: (\d+)", text)
            doms = re.findall(r"propertyPath: domain\n      value: (\d+)", text)
        assert sorted(doms) == ["1", "2", "4"], f"{view}: the columns must be Jade, Ruby and Gold ({doms})"
        if kind != "maelstrom":
            for field, want in (("previewWindow", S["preview"]), ("controlsPanel", S["controls"]),
                                ("objectiveBox", S["objective"]), ("microToast", S["toast"])):
                wired(text, body, field, want, view)
            # PreviewMicroToast hides by SetActive(false) on ITS OWN GameObject. Sharing one with the
            # preview window switched the whole window off on every card open.
            pv_go = str(V("Preview#go"))
            for fid, d in re.findall(r"^--- !u!114 &(-?\d+)\n((?:(?!--- ).*\n)*)", text, re.M):
                if f"guid: {S['toast']}" in d:
                    assert f"m_GameObject: {{fileID: {pv_go}}}" not in d, \
                        f"{view}: the +1 toast shares the preview's GameObject (hiding it hides the preview)"
        if kind == "arena":
            wired(text, body, "selectVesselButton", S["button"], view)
            wired(text, body, "changeVesselButton", S["button"], view)
            # The < > arrows step the shared vessel panel (and slide the strip past its seventh tile). Plain uGUI buttons
            # of a fixed size: a KitButton fits itself to its label and spilled over the end tiles (section 83).
            wired(text, body, "prevButton", A.BUTTON, view)
            wired(text, body, "nextButton", A.BUTTON, view)
            for arrow in ("PrevVesselButton", "NextVesselButton"):
                assert f"  m_Name: {arrow}\n" in text and f"m_Name: {arrow}\n  m_TagString" in text, f"{view}: no {arrow}"
            wired(text, body, "seatCaptionText", TMP, view)
            tiles_block = re.match(r"(?:  - .*\n)*", body.split("  hullTiles:\n")[1]).group(0)
            hulls = re.findall(r"^  - \{fileID: (-?\d+)\}", tiles_block, re.M)
            assert len(hulls) == STRIP_SLOTS and all(A.kind_of(text, h) == (114, S["hull"]) for h in hulls), \
                f"{view}: the hull strip needs {STRIP_SLOTS} hull tiles"
            assert f"roster: {{fileID: 11400000, guid: {ARENA_ROSTER}" in body, f"{view}: no Arena roster (Handles is false)"
        if kind == "maelstrom":
            validate_maelstrom(text, body, V, view)
        # Focus order: the step cards before FLY and the header (Back), so the first A press neither
        # takes off nor closes the window.
        order = re.findall(r"^  - \{fileID: (-?\d+)\}", A.doc_of(text, V("Chrome#rt"))[1], re.M)
        assert order[0] == str(V("Steps#rt")), f"{view}: the step cards must come first in focus order"
        assert order.index(str(V("Steps#rt"))) < order.index(str(V("Header#rt"))), f"{view}: Back must come last in focus order"
        if kind != "maelstrom":
            # Rev 3.1: the preview is a framed window - a background and a border, never a bare surface.
            for part in ("Preview/Frame/Fill#img", "Preview/Frame/Border#img"):
                assert A.doc_of(text, V(part))[0] == 114, f"{view}: the preview lost its {part.split('/')[2].split('#')[0].lower()}"
            root_kids = re.findall(r"^  - \{fileID: (-?\d+)\}", A.doc_of(text, V("root#rt"))[1], re.M)
            assert root_kids.index(str(V("Preview#rt"))) < root_kids.index(str(V("Chrome#rt"))), \
                f"{view}: the preview must draw BEHIND the settings (rev 3: full-bleed)"
            # Rev 3 cinema: the full-bleed surface is drawn first, so it must not be the control the pad
            # lands on; FLY is the pad's way in, and ConfigureCinema hides the settings while flying.
            _, focus = comp_doc(text, V("Preview/Focus#button"))
            assert re.search(r"m_Navigation:\n    m_Mode: 0\n", focus), \
                f"{view}: the full-bleed tap-to-fly surface must be navigation None (it would take the window's first focus)"
            _, fly = comp_doc(text, V("Fly/Button#button"))
            assert f"m_Target: {{fileID: {V('Preview#window')}}}" in fly and "m_MethodName: RequestFocus" in fly, \
                f"{view}: FLY must call ModePreviewWindow.RequestFocus (the pad's only way to fly the preview)"
            _, win = comp_doc(text, V("Preview#window"))
            assert "  doubleTapToFocus: 1\n" in win, f"{view}: one stray tap on the full-bleed preview would launch the player"
            assert f"  guideTarget: {{fileID: {V('Fly/Button#rt')}}}" in win, \
                f"{view}: ModePreviewWindow.guideTarget must be FLY (the guide's Preview step would spotlight the whole screen)"
            _, stop = comp_doc(text, V("FlyingHint/Stop#button"))
            _, full = comp_doc(text, V("FlyingHint/Full#button"))
            assert f"m_Target: {{fileID: {V('root#cinema')}}}" in full and "m_MethodName: ToggleFullScreen" in full, \
                f"{view}: FULL SCREEN must call ConfigureCinema.ToggleFullScreen (the option to leave the frame)"
            assert "m_MethodName: ReleaseFocus" in stop, \
                f"{view}: STOP must call ModePreviewWindow.ReleaseFocus (touch has no START / Esc to stop flying)"
            _, cin = comp_doc(text, V("root#cinema"))
            assert cin and S["cinema"] in cin, f"{view}: no ConfigureCinema on the root"
            for field, want in (("preview", V("Preview#window")), ("previewRect", V("Preview#rt")), ("chrome", V("Chrome#cg")),
                                ("flyingHint", V("FlyingHint#cg"))):
                assert f"  {field}: {{fileID: {want}}}" in cin, f"{view}: ConfigureCinema.{field} is not wired"
            if kind in G_KINDS:
                # Section 108: FULL SCREEN is a tray - the preview's right edge slides over the settings column, which
                # fades; the preview's texture is that wide from the start, so the tray never stretches the picture.
                assert "  extendAsTray: 1\n" in cin and f"  trayExtend: {TRAY_EXTEND}\n" in cin, \
                    f"{view}: FULL SCREEN fills the window again instead of extending as a tray"
                block = re.match(r"(?:  - .*\n)*", cin.split("  rightSide:\n")[1]).group(0)
                assert re.findall(r"fileID: (-?\d+)", block) == [str(V(f"{k}#cg")) for k in TRAY_RIGHT_SIDE], \
                    f"{view}: the tray must fade exactly the right side ({', '.join(TRAY_RIGHT_SIDE)})"
                assert f"  followTray:\n  - {{fileID: {V('Objective#rt')}}}\n" in cin, \
                    f"{view}: the objective bar must ride the preview's right edge"
                _, win = comp_doc(text, V("Preview#window"))
                assert f"  textureWidthScale: {TRAY_TEXTURE_SCALE:.6g}\n" in win, \
                    f"{view}: the preview's texture is not as wide as the tray: FULL SCREEN would stretch the arena"
                assert abs(MARGIN + PV_W + TRAY_EXTEND - (G_SET_X + G_SET_W)) < 0.5, "the tray stops short of the column's edge"
        _, back = comp_doc(text, V("Back#button"))
        assert back and A.doc_of(text, V("Back#close"))[0] == 114 and "m_Calls: []" in back, \
            f"{view}: Back must close through ModalWindowCloseButton, not a persistent call"


def validate_maelstrom(text, body, V, view):
    """Rev 166 B, as approved (section 260): the dealt games as a wall of posters where the clip was, the Games row over
    it with no test set, one line for the race target, and the right column the Arcade window's card."""
    for field, want in (("poolList", S["pool"]), ("winTargetText", TMP), ("dealAgainButton", S["button"])):
        wired(text, body, field, want, view)
    assert "  videoView: {fileID: 0}\n" in body and "VideoPlayer:" not in text, \
        f"{view}: the clip is back (Rev 166 B: the wall of dealt games takes its place)"
    chips = re.findall(r"^  - \{fileID: (-?\d+)\}", body.split("  gameSetChips:")[1].split("  gameSetValueText:")[0], re.M)
    sets = [re.search(r"^  set: (\d+)$", comp_doc(text, c)[1], re.M).group(1) for c in chips]
    assert sets == ["0", "1", "2", "3"], \
        f"{view}: the Games row must be All, Time, Mass-Space, Charge - no curated squad test set (Shombith, 2026-12-02): {sets}"
    words = " ".join(re.findall(r"^  (?:m_text|displayName): (.*)$", text, re.M)).lower()
    assert not re.search(r"\b(squad|curated|test)\b", words), f"{view}: the test set is named on the window again"
    _, lst = comp_doc(text, V("Pool#list"))
    assert f"rowPrefab: {{fileID: {K.FileIds('ConfigurePoolRow')('root#entry')}, guid: {asset_guid('ConfigurePoolRow')}" in lst, \
        f"{view}: the wall does not build posters"
    wired(text, lst, "summaryText", TMP, view)
    _, grid = comp_doc(text, V("Pool/Scroll/Viewport/Content#grid"))
    assert grid and f"  m_ConstraintCount: {WALL_COLS}\n" in grid and f"m_CellSize: {{x: {POSTER_W}, y: {POSTER_H}}}" in grid, \
        f"{view}: the wall is not {WALL_COLS} posters a row"
    assert "  m_Name: Preview\n" not in text and "  m_Name: Format\n" not in text, f"{view}: the Rev 4 clip or format block is back"


def validate_g(text, body, V, kind, view):
    """Rev 20 G, as approved, on the Arcade and (Rev 25) the Arena window, and since Rev 166 B the Maelstrom's (its card
    alone: it has no controls panel): the pedestal lineup - a pedestal per seat the
    window's cards hold, each pilot standing on their hull - with ADD AI PILOT and no invite; START pressed (no hold);
    intensity a signal sign whose bars are the panel's intensity buttons, no numeral; the card the Hangar's open
    angled border; the controls at the top of the right column."""
    wired(text, body, "seatLineup", S["lineup"], view)
    _, lineup = comp_doc(text, V("Lineup#lineup"))
    peds = re.findall(r"^  - \{fileID: (-?\d+)\}", lineup.split("  pedestals:")[1].split("  seatGap:")[0], re.M)
    seats = seat_ceiling(kind)
    assert seats == G_SEATS[kind], f"{view}: the modal seats {seats} on these cards, the lineup draws {G_SEATS[kind]}"
    assert len(peds) == seats and all(A.kind_of(text, x) == (114, S["pedestal"]) for x in peds), \
        f"{view}: the lineup needs {seats} pedestals (the modal's seat ceiling for these cards)"
    # Rev 164 (section 259): the picked seat's card - no Pilots caption, no ADD AI PILOT prompt, no team stepper on a
    # pedestal; a soft tile per team; the AI's difficulty on the card; the Arcade window's three team set-ups.
    soft = SOFT[G_STYLE[kind]]
    wired(text, body, "seatCard", S["seatcard"], view)
    _, card = comp_doc(text, V("SeatCard#seatcard"))
    for field, want in (("seatDot", IMG), ("seatText", TMP), ("nameText", TMP), ("roleText", TMP), ("difficultyRow", 225),
                        ("domainRow", 225)):
        wired(text, card, field, want, view)
    assert re.findall(r"^  - Domain: (\d+)$", card, re.M) == [str(v) for _, v in DOMAINS], \
        f"{view}: the seat card needs a tile for Jade, Ruby and Gold, in that order"
    assert "{fileID: 0}" not in card.split("  tiles:")[1].split("  colorSet:")[0], f"{view}: a team tile on the seat card is missing a part"
    for dname, _ in DOMAINS:
        for part, sprite in (("Plate", soft["line"]), ("Picked", soft["sel2"])):
            _, img = comp_doc(text, V(f"DomainRow/{dname}/{part}#img"))
            assert f"guid: {K.kit_sprite(sprite)}" in img, f"{view}: the {dname} tile's {part} is not the soft {sprite}"
    _, pick = comp_doc(text, V("AIRow#picker"))
    assert f"plateSelected: {K.sprite_ref(K.kit_sprite(soft['sel1']))}" in pick, f"{view}: the difficulty choices are hard-edged again"
    assert A.doc_of(text, V("AIRow#rt"))[1].count(f"m_Father: {{fileID: {V('DifficultyRow#rt')}}}") == 1, \
        f"{view}: the difficulty row is not on the seat card"
    assert "  m_Name: Presets\n" not in text and "even teams" not in text.lower(), \
        f"{view}: the team set-ups are back (Shombith, 2026-12-02: remove them from the Arcade and the Arena)"
    order = [float(re.search(r"m_AnchoredPosition: \{x: [-\d.]+, y: ([-\d.]+)\}", A.doc_of(text, V(f"{k}#rt"))[1]).group(1))
             for k in ("DifficultyRow", "DomainRow")]
    assert order[0] > order[1], f"{view}: Difficulty must sit above Domain, as the board draws them"
    assert f"aiProfiles: {{fileID: 11400000, guid: {AI_PROFILES}" in lineup, f"{view}: the AI seats have no portraits"
    words = " ".join(re.findall(r"^  m_text: (.*)$", text, re.M)).lower()
    # The general INVITE A FRIEND button stays gone. A crew hull's empty seat carries its own Invite (the atlas's arc.social
    # proposal, 2026-12-09); its word is ConfigureCrewStage's authored `invite` field, never a label's m_text, so this holds.
    assert "invite" not in words, f"{view}: an invite control is back (Shombith: remove the invite a friend button)"
    assert "hold" not in words, f"{view}: START holds again (Shombith: remove the hold to launch, START is enough)"
    _, start = comp_doc(text, V("Start/Button#button"))
    assert f"  variant: {K.VARIANTS['Commit']}\n  fill: 1\n" in start, f"{view}: START is not the solid Ruby Commit slab (Play / Ready)"
    assert "START GAME" not in [w.upper() for w in re.findall(r"^  m_text: (.*)$", text, re.M)], \
        f"{view}: the old START GAME button is back"
    validate_crew(text, card, V, kind, view)
    if kind in G_KINDS:
        validate_g_controls(text, V, view)
    validate_g_card(text, body, V, kind, view)


def validate_crew(text, card, V, kind, view):
    """Rev 170 B (Shombith, 2026-12-08: "Lets build B"): the Arcade card's crew stage - wired to the seat card, a face and
    a list row per seat, its parts all wired, hidden at rest, sitting between the seat's head and the Difficulty row, and
    the shift the rows take while it is hidden equal to its height and gap."""
    if kind not in CREW_KINDS:
        assert "  crewStage: {fileID: 0}\n" in card, f"{view}: a crew stage on a card that has no room for it"
        return
    wired(text, card, "crewStage", S["crewstage"], view)
    wired(text, card, "crewStageGroup", 225, view)
    assert f"  crewShift: {CREW_H + sec_gap('crew')}\n" in card, f"{view}: the rows under the crew stage move by the wrong amount"
    _, stage = comp_doc(text, V("CrewStage#crewstage"))
    assert stage.count("  - Rect: ") == CREW_SPOTS and stage.count("  - Group: ") == CREW_SPOTS, \
        f"{view}: the crew stage needs {CREW_SPOTS} faces and {CREW_SPOTS} rows"
    assert "{fileID: 0}" not in stage.split("  hullImage:")[1].split("  aiName:")[0], f"{view}: a part of the crew stage is unwired"
    assert stage.count("    Invite: ") == CREW_SPOTS and stage.count("    InviteWord: ") == CREW_SPOTS, \
        f"{view}: every seat face needs its Invite pill (the arc.social proposal: an empty seat is the invite)"
    for i in range(CREW_SPOTS):
        assert "  m_Alpha: 0\n" in A.doc_of(text, V(f"CrewStage/Spot{i}/Invite#cg"))[1], \
            f"{view}: seat {i}'s Invite shows at rest (it is for an empty seat only)"
    for word in ("aiName: AI", "yourSeat: Your seat", "sitHere: Sit here", "taken: Taken", "invite: Invite"):
        assert f"  {word}\n" in stage, f"{view}: the crew stage's word '{word}' is not authored"
    assert "  m_Alpha: 0\n" in A.doc_of(text, V("CrewStage#cg"))[1], f"{view}: the crew stage shows at rest (it is for crew hulls only)"
    y = lambda k: float(re.search(r"m_AnchoredPosition: \{x: [-\d.]+, y: ([-\d.]+)\}", A.doc_of(text, V(f"{k}#rt"))[1]).group(1))
    assert y("SeatCard") > y("CrewStage") > y("DifficultyRow"), f"{view}: the crew stage is not between the seat's head and the rows"


def validate_g_controls(text, V, view):
    # Section 90: the controls tab shows the hull's Omni crystal ability after its four elements.
    ctrl = re.search(r"--- !u!114 &-?\d+\nMonoBehaviour:\n(?:(?!^--- ).*\n)*?  m_Script: \{fileID: 11500000, guid: %s, type: 3\}\n(?:(?!^--- ).*\n)*"
                     % S["controls"], text, re.M)
    assert ctrl and f"  omniIcon: {{fileID: 21300000, guid: {OMNI_ICON}, type: 3}}\n" in ctrl.group(0) \
        and "omniRowTemplate: 'Omni crystal: {ability}'" in ctrl.group(0), f"{view}: the controls show no Omni crystal row"
    shapes = re.search(r"^  elementShapes:\n((?:  - .*\n)+)", ctrl.group(0), re.M)
    assert shapes and re.findall(r"guid: (\w+)", shapes.group(1)) == ELEMENT_SHAPES, \
        f"{view}: the controls' element marks are not the four ElementShapes icons, Charge to Time (the Codex's)"
    wired(text, comp_doc(text, V("root#panel"))[1], "controlsPanel", S["controls"], view)
    ctrl = A.doc_of(text, V("Controls#rt"))[1]
    assert f"m_Father: {{fileID: {V('ControlsPanel#rt')}}}" in ctrl, f"{view}: the controls are not at the top of the right column"


def validate_g_card(text, body, V, kind, view):
    for gone in ("Chips", "Ready", "VesselNode", "Sweep", "ClassInfo", "Numeral", "AddAi", "AddAiButton"):
        assert f"  m_Name: {gone}\n" not in text, f"{view}: {gone} is back (Rev 20 G / Rev 25 / Rev 164 removed it)"
    assert "pilots" not in re.findall(r"^  m_text: (.*)$", text.lower(), re.M), \
        f"{view}: the Pilots caption row is back (Shombith, 2026-12-02: remove the pilots tab)"
    _, stepper = comp_doc(text, V("Stepper#stepper"))
    pips = re.findall(r"^  - \{fileID: (-?\d+)\}", stepper.split("  pips:")[1].split("  numeralText:")[0], re.M)
    order = re.findall(r"^  - \{fileID: (-?\d+)\}", body.split("  intensityButtons:")[1].split("  domainTiles:")[0], re.M)
    assert pips == [o for o in order if o != "0"], f"{view}: the stepper's pips and the panel's intensity buttons differ"
    assert "  numeralText: {fileID: 0}\n" in stepper, f"{view}: the intensity numeral is back (Rev 25: just the signal sign)"
    heights = []
    for i, fid in enumerate(pips):
        assert f"selectedIntensityCount: {{fileID: 11400000, guid: {INTENSITY_VAR}" in comp_doc(text, fid)[1], \
            f"{view}: a pip does not write the shared intensity variable"
        fill = re.search(r"  fill: \{fileID: (-?\d+)\}", comp_doc(text, fid)[1]).group(1)
        go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", comp_doc(text, fill)[1]).group(1)
        rt = next(d for f, d in re.findall(r"^--- !u!224 &(-?\d+)\n((?:(?!--- ).*\n)*)", text, re.M)
                  if f"m_GameObject: {{fileID: {go}}}" in d)
        heights.append(float(re.search(r"m_SizeDelta: \{x: [-\d.]+, y: ([-\d.]+)\}", rt).group(1)))
    assert all(b > a for a, b in zip(heights, heights[1:])), f"{view}: the signal sign's bars must rise level by level ({heights})"
    book = A.doc_of(text, V("SeatBook#cg"))[1]
    assert "  m_Alpha: 0\n  m_Interactable: 0\n  m_BlocksRaycasts: 0\n" in book, \
        f"{view}: the domain columns (the modal's seat book) must stay hidden under the lineup"
    # The open angled border (Rev 24 "2 Rail"): the cradle body and the rail's seven lines, and no glass frame.
    assert f"guid: {K.kit_sprite('kit_cradle_card')}" in text, f"{view}: the card lost its open cradle body"
    for i in range(6):
        assert A.doc_of(text, V(f"Steps/Border/Line{i}#img"))[0] == 114, f"{view}: the card's rail lost a line"
    assert A.doc_of(text, V("Steps/Frame#rt"))[0] is None, f"{view}: the card is a glass panel again"
    assert (SP.CARD_W, SP.CARD_H, SP.CARD_LEAN, SP.CARD_KNEE) == (G_SET_W, g_card_h("arena"), CARD_LEAN, CARD_KNEE), \
        "kit_cradle_card was drawn for another card: the fill and the rail would not register"
    assert G_PAD_R > CARD_LEAN, "the card's content runs into its leaning side"
def validate_modal(files):
    text = files[MODAL_PREFAB]
    sc = T.Scene(text)
    P = PREFAB_IDS
    for go in P["retired"]:
        assert not sc.has(go), f"the modal prefab still holds retired {P['retired'][go]}"
    body = sc.docs[P["modal"]]
    assert re.search(r"^  ModalType: 1$", body, re.M), "the configure modal must be ARCADE_GAME_CONFIGURE (1), not 10"
    for f in MODAL_DROPPED:
        assert re.search(r"^  " + f + r": \{fileID: 0\}", body, re.M), f"the modal still names its hidden {f}"
    assert chip_ref().split(", type")[0] in body, "chipPrefab is not ConfigureSeatChip"
    assert f"  vesselInfoPopupPrefab: {card_ref()}" in body, "the modal does not open the style-B vessel info card"
    panels = re.findall(r"^  - \{fileID: (-?\d+)\}", body.split("  launchPanels:")[1].split("  arcadeConfigSyncManager:")[0], re.M)
    assert len(panels) == 3 and panels[0] == "0" and panels[2] == "0" and panels[1] != "0", \
        "launchPanels must be [scene Arena, ConfigureView, scene Maelstrom] with the scene slots left to the scene"
    assert A.kind_of(text, panels[1]) == (114, S["minigame"]), "launchPanels[1] is not the view's MinigameLaunchPanel"
    content_rt = sc.rect_of(P["content_go"])
    kids = re.findall(r"^  - \{fileID: (-?\d+)\}", sc.docs[content_rt], re.M)
    assert len(kids) == 1 and "stripped" in sc.docs[kids[0]].split("\n")[0], "Content must hold exactly the view instance"


def validate_scene(text, files):
    sc = T.Scene(text)
    anchors = set(sc.order) | {"0"}
    for fid in sc.order:
        for m in re.finditer(r"\{fileID: (-?\d+)\}", sc.docs[fid]):
            assert m.group(1) in anchors, f"dangling local fileID {m.group(1)} in {fid}"
    owned = {asset_guid(n) for n in PREFABS} | {K.meta_guid(MODAL_PREFAB)}
    for fid in sc.order:
        check_sources(SCENE, sc.docs[fid], files, owned)
    for kind, ids in WINDOWS.items():
        for go in ids["retired"]:
            assert not sc.has(go), f"{ids['name']} still holds retired {ids['retired'][go]}"
        view = "ConfigureArenaView" if kind == "arena" else "ConfigureMaelstromView"
        mount = Mount(f"Menu_Main/Configure/{kind}", view)
        assert sc.has(mount.inst), f"{ids['name']}: the view instance is missing"
        pi = sc.docs[mount.inst]
        assert re.search(r"propertyPath: hostModal\n      value: \n      objectReference: \{fileID: " + ids["modal"] + r"\}", pi), \
            f"{ids['name']}: the panel's hostModal must be its own window's modal copy"
        copy = sc.docs[ids["modal"]]
        assert re.search(r"^  launchPanels: \[\]$", copy, re.M), f"{ids['name']}: a modal COPY must keep launchPanels empty"
        apis = sc.docs[SCENE_PI]
        assert re.search(r"launchPanels\.Array\.data\[" + str(ids["panel_slot"]) + r"\]'\n      value: \n"
                         r"      objectReference: \{fileID: " + mount.panel() + r"\}", apis), \
            f"the arcade modal's launchPanels[{ids['panel_slot']}] is not the new {kind} panel"
    board = BoardMount()
    lb = LEADERBOARD
    for go in lb["retired"]:
        assert not sc.has(go), f"the leaderboard still holds retired {lb['retired'][go]}"
    assert sc.has(board.inst), "the leaderboard view instance is missing"
    mdoc = sc.docs[lb["modal"]]
    for field, (key, comp) in LB_REFS.items():
        assert re.search(r"^  " + field + r": \{fileID: " + board.stub_fid(key) + r"\}", mdoc, re.M), \
            f"WeeklyChallengeLeaderboardModal.{field} does not point into the view"
    for field in LB_DROPPED:
        assert re.search(r"^  " + field + r": \{fileID: 0\}", mdoc, re.M), f"the leaderboard still names its old {field}"
    assert f"games: {{fileID: 11400000, guid: {ALL_GAMES}" in mdoc, "the leaderboard title has no card list"
    live = A.anchors_of(files[MODAL_PREFAB])
    for target in re.findall(r"- target: \{fileID: (-?\d+), guid: " + K.meta_guid(MODAL_PREFAB), sc.docs[SCENE_PI]):
        assert target in live, f"the arcade modal instance still overrides a retired object ({target})"


def drift(files):
    stale = []
    for path, text in files.items():
        full = os.path.join(REPO, path)
        if not os.path.exists(full) or open(full, encoding="utf-8").read() != text:
            stale.append(path)
    return stale


# --------------------------------------------------------------------------------------------
# Self-test: planted defects must all be caught
# --------------------------------------------------------------------------------------------

def self_test(files):
    def expect(label, mutate, check):
        bad = dict(files)
        mutate(bad)
        try:
            check(bad)
        except AssertionError as e:
            print(f"  caught: {label} ({e})")
            return True
        print(f"  MISSED: {label}")
        return False

    view, node, modal = prefab_path("ConfigureView"), prefab_path("ConfigureIntensityNode"), MODAL_PREFAB
    omni_plant = ("the controls without their Omni row", lambda f: f.__setitem__(view, f[view].replace(
        f"  omniIcon: {{fileID: 21300000, guid: {OMNI_ICON}, type: 3}}\n", "  omniIcon: {fileID: 0}\n", 1)))
    shape_plant = ("the controls' element marks back to the petal", lambda f: f.__setitem__(view, f[view].replace(
        ELEMENT_SHAPES[0], ELEMENT_SHAPES[1], 1)))
    V = K.FileIds("ConfigureView")
    AV = K.FileIds("ConfigureArenaView")
    arena, mael, ped = prefab_path("ConfigureArenaView"), prefab_path("ConfigureMaelstromView"), prefab_path("ConfigureSeatPedestal")
    lb_row, pool_row = prefab_path("LeaderboardRow"), prefab_path("ConfigurePoolRow")
    cases = [
        ("the crew stage unwired from the seat card", lambda f: f.__setitem__(view, re.sub(
            r"(  crewStage: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view], count=1)), validate_prefabs),
        ("the crew stage's Taken word missing", lambda f: f.__setitem__(view, f[view].replace("  taken: Taken\n", "  taken: \n", 1)),
         validate_prefabs),
        omni_plant + (validate_prefabs,),
        shape_plant + (validate_prefabs,),
        ("the leaderboard row's entrance stripped", lambda f: f.__setitem__(lb_row, M.strip_entrances(f[lb_row])),
         validate_prefabs),
        ("the AI difficulty row unwired", lambda f: f.__setitem__(view, re.sub(
            r"(  aiDifficultyPicker: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view])), validate_prefabs),
        # Rev 166 B (section 260): the Maelstrom's wall and its Games row.
        ("the curated squad test set back on the Games row", lambda f: f.__setitem__(mael, f[mael].replace(
            "  set: 3\n", "  set: 4\n", 1)), validate_prefabs),
        ("a poster that tells no game", lambda f: f.__setitem__(pool_row, re.sub(
            r"(  brief: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[pool_row])), validate_prefabs),
        ("the Maelstrom's lineup unwired", lambda f: f.__setitem__(mael, re.sub(
            r"(  seatLineup: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[mael])), validate_prefabs),
        ("a pilots fit on the Arena view, moving START to fit the hidden seat book", lambda f: f.__setitem__(arena,
            f[arena] + f"  m_Script: {{fileID: 11500000, guid: {S['fit']}, type: 3}}\n"), validate_prefabs),
        # Rev 25 (section 79), as approved.
        ("the Arena lineup back to four pedestals", lambda f: f.__setitem__(arena, re.sub(
            r"(  pedestals:\n(?:  - \{fileID: -?\d+\}\n){4})(?:  - \{fileID: -?\d+\}\n){2}", r"\1", f[arena], count=1)),
         validate_prefabs),
        ("the intensity numeral back over the signal sign", lambda f: f.__setitem__(arena, f[arena].replace(
            "  numeralText: {fileID: 0}\n", f"  numeralText: {{fileID: {AV('Stepper/Hint#tmp')}}}\n", 1)), validate_prefabs),
        ("the signal sign's top bar no taller than the first", lambda f: f.__setitem__(view, f[view].replace(
            f"m_SizeDelta: {{x: {BAR_W}, y: {BAR_H0 + 3 * BAR_STEP}}}", f"m_SizeDelta: {{x: {BAR_W}, y: {BAR_H0}}}", 1)),
         validate_prefabs),
        ("the card without its open cradle", lambda f: f.__setitem__(arena, f[arena].replace(K.kit_sprite("kit_cradle_card"), "0" * 32)),
         validate_prefabs),
        ("the card's rail missing a line", lambda f: f.__setitem__(view, re.sub(
            r"^--- !u!114 &" + str(V("Steps/Border/Line3#img")) + r"\n(?:(?!--- ).*\n)*", "", f[view], flags=re.M)),
         validate_prefabs),
        ("a pedestal whose pilot stands on no hull", lambda f: f.__setitem__(ped, re.sub(
            r"(  hullImage: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[ped], count=1)), validate_prefabs),
        ("the selection outline back round the picked pilot", lambda f: f.__setitem__(ped, f[ped].replace(
            K.kit_sprite("kit_pool_rim"), K.kit_sprite("kit_sliver10_line2"), 1)), validate_prefabs),
        ("the picked seat's podium glow unwired", lambda f: f.__setitem__(ped, re.sub(
            r"(  podiumGlow: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[ped], count=1)), validate_prefabs),
        ("a pedestal that cannot point the vessel strip at its seat", lambda f: f.__setitem__(ped, re.sub(
            r"(  pickButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[ped], count=1)), validate_prefabs),
        ("a pilots fit on the arcade view, moving START to fit the hidden seat book", lambda f: f.__setitem__(view,
            f[view] + f"  m_Script: {{fileID: 11500000, guid: {S['fit']}, type: 3}}\n"), validate_prefabs),
        # Section 82.
        ("the strip's arrows back to self-sizing kit buttons", lambda f: f.__setitem__(arena, re.sub(
            r"(  prevButton: \{fileID: )-?\d+", lambda m: m.group(1) + re.search(
                r"  selectVesselButton: \{fileID: (-?\d+)", f[arena]).group(1), f[arena], count=1)), validate_prefabs),
        ("CHANGE unwired", lambda f: f.__setitem__(arena, re.sub(
            r"(  changeVesselButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[arena], count=1)), validate_prefabs),
        ("a hard-edged hull tile", lambda f: f.__setitem__(prefab_path("ConfigureHullTile"), f[
            prefab_path("ConfigureHullTile")].replace(K.kit_sprite("kit_pill_line1"), K.kit_sprite("kit_sliver10_line2"))), validate_prefabs),
        ("the Arena's AI difficulty row unwired", lambda f: f.__setitem__(prefab_path("ConfigureArenaView"), re.sub(
            r"(  aiDifficultyPicker: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[prefab_path("ConfigureArenaView")])),
         validate_prefabs),
        ("the +1 toast back on the preview's GameObject", lambda f: f.__setitem__(view, f[view].replace(
            f"m_GameObject: {{fileID: {V('Preview/Toast#go')}}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {{fileID: 11500000, guid: {S['toast']}",
            f"m_GameObject: {{fileID: {V('Preview#go')}}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {{fileID: 11500000, guid: {S['toast']}", 1)),
         validate_prefabs),
        ("an unwired start button", lambda f: f.__setitem__(view, re.sub(r"(  startButton: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view])),
         validate_prefabs),
        ("a node that forgot the intensity variable", lambda f: f.__setitem__(node, f[node].replace(INTENSITY_VAR, "0" * 32)),
         validate_prefabs),
        # Rev 20 G (section 74): the approved board, line by line.
        ("an invite control back on the arcade window", lambda f: f.__setitem__(view, f[view].replace(
            "  m_text: Difficulty\n", "  m_text: INVITE A FRIEND\n", 1)), validate_prefabs),
        # Rev 164 (section 259).
        ("the Pilots caption row back", lambda f: f.__setitem__(view, f[view].replace(
            "  m_text: Difficulty\n", "  m_text: Pilots\n", 1)), validate_prefabs),
        ("a hard-edged team tile", lambda f: f.__setitem__(view, f[view].replace(
            f"guid: {K.kit_sprite('kit_round8_sel2')}", f"guid: {K.kit_sprite('kit_sliver10_line2')}", 1)), validate_prefabs),
        ("START held to launch again", lambda f: f.__setitem__(view, f[view].replace(
            "  m_text: START\n", "  m_text: HOLD TO LAUNCH\n", 1)), validate_prefabs),
        ("START no longer the Ruby Commit slab", lambda f: f.__setitem__(view, f[view].replace(
            f"  variant: {K.VARIANTS['Commit']}\n  fill: 1\n", "  variant: 0\n  fill: 0\n", 1)), validate_prefabs),
        ("the domain columns showing under the lineup", lambda f: f.__setitem__(view, re.sub(
            r"(--- !u!225 &" + str(V("SeatBook#cg")) + r"\n(?:.*\n)*?  m_Alpha: )0\n  m_Interactable: 0\n  m_BlocksRaycasts: 0\n",
            r"\g<1>1\n  m_Interactable: 1\n  m_BlocksRaycasts: 1\n", f[view], count=1)), validate_prefabs),
        ("a pip that is not one of the panel's intensity buttons", lambda f: f.__setitem__(view, f[view].replace(
            f"  - {{fileID: {V('Stepper/Pips/Pip4#pip')}}}\n  - {{fileID: 0}}", "  - {fileID: 0}\n  - {fileID: 0}", 1)),
         validate_prefabs),
        ("the summary chips back", lambda f: f.__setitem__(view, re.sub(r"(  pilotsChipText: )\{fileID: 0\}",
            r"\1{fileID: " + str(V("Steps#rt")) + "}", f[view], count=1)), validate_prefabs),
        ("the AI seats without portraits", lambda f: f.__setitem__(view, f[view].replace(AI_PROFILES, "0" * 32)),
         validate_prefabs),
        ("the header ahead of the step cards in focus order",
         lambda f: f.__setitem__(view, f[view].replace(f"  - {{fileID: {V('Steps#rt')}}}\n", "", 1).replace(
             f"  - {{fileID: {V('Header#rt')}}}\n", f"  - {{fileID: {V('Header#rt')}}}\n  - {{fileID: {V('Steps#rt')}}}\n", 1)),
         validate_prefabs),
        ("the tap-to-fly surface back in pad navigation", lambda f: f.__setitem__(view, f[view].replace(
            A.doc_of(f[view], V("Preview/Focus#button"))[1], A.doc_of(f[view], V("Preview/Focus#button"))[1].replace(
                "m_Navigation:\n    m_Mode: 0\n", "m_Navigation:\n    m_Mode: 3\n"), 1)), validate_prefabs),
        ("FLY calling nothing", lambda f: f.__setitem__(view, f[view].replace("m_MethodName: RequestFocus", "m_MethodName: GrantFocus", 1)),
         validate_prefabs),
        ("a single tap launching the player", lambda f: f.__setitem__(view, f[view].replace("  doubleTapToFocus: 1\n", "  doubleTapToFocus: 0\n", 1)),
         validate_prefabs),
        ("the preview without its background", lambda f: f.__setitem__(view, re.sub(
            r"^--- !u!114 &" + str(V("Preview/Frame/Fill#img")) + r"\n(?:(?!--- ).*\n)*", "", f[view], flags=re.M)),
         validate_prefabs),
        ("a seat row that grows on hover", lambda f: f.__setitem__(prefab_path("ConfigureSeatChip"), f[prefab_path("ConfigureSeatChip")]
            .replace("  hoverScale: 1\n", "  hoverScale: 1.35\n", 1)), validate_prefabs),
        ("the seat row's hover label unwired", lambda f: f.__setitem__(prefab_path("ConfigureSeatChip"), re.sub(
            r"(  hoverLabel: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[prefab_path("ConfigureSeatChip")], count=1)), validate_prefabs),
        ("an info card row unwired", lambda f: f.__setitem__(prefab_path("VesselInfoCard"), re.sub(
            r"(    name: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[prefab_path("VesselInfoCard")], count=1)), validate_prefabs),
        ("the modal back on the generated card", lambda f: f.__setitem__(modal, f[modal].replace(
            f"  vesselInfoPopupPrefab: {card_ref()}", "  vesselInfoPopupPrefab: {fileID: 0}", 1)), validate_modal),
        ("the guide pointed at the whole screen", lambda f: f.__setitem__(view, re.sub(
            r"(  guideTarget: )\{fileID: -?\d+\}", r"\1{fileID: 0}", f[view], count=1)), validate_prefabs),
        ("STOP calling nothing", lambda f: f.__setitem__(view, f[view].replace("m_MethodName: ReleaseFocus", "m_MethodName: Hide", 1)),
         validate_prefabs),
        ("FULL SCREEN calling nothing", lambda f: f.__setitem__(view, f[view].replace("m_MethodName: ToggleFullScreen", "m_MethodName: Hide", 1)),
         validate_prefabs),
        ("FULL SCREEN back to the whole window", lambda f: f.__setitem__(view, f[view].replace(
            "  extendAsTray: 1\n", "  extendAsTray: 0\n", 1)), validate_prefabs),
        ("the tray stretching a frame-sized texture", lambda f: f.__setitem__(view, re.sub(
            r"  textureWidthScale: [\d.]+\n", "", f[view], count=1)), validate_prefabs),
        ("the tray leaving START on screen", lambda f: f.__setitem__(view, f[view].replace(
            f"  - {{fileID: {V('Start#cg')}}}\n  followTray:", "  followTray:", 1)), validate_prefabs),
        ("the cinema fading nothing", lambda f: f.__setitem__(view, f[view].replace(
            f"  chrome: {{fileID: {V('Chrome#cg')}}}\n", "  chrome: {fileID: 0}\n", 1)), validate_prefabs),
        ("the preview drawn over the settings", lambda f: f.__setitem__(view, f[view].replace(
            f"  - {{fileID: {V('Preview#rt')}}}\n  - {{fileID: {V('Chrome#rt')}}}\n",
            f"  - {{fileID: {V('Chrome#rt')}}}\n  - {{fileID: {V('Preview#rt')}}}\n", 1)), validate_prefabs),
        ("a persistent call on Back", lambda f: f.__setitem__(view, f[view].replace(
            A.doc_of(f[view], V("Back#button"))[1], A.doc_of(f[view], V("Back#button"))[1].replace(
                "      m_Calls: []", "      m_Calls:\n      - m_Target: {fileID: 0}"), 1)), validate_prefabs),
        ("ModalType left at 10", lambda f: f.__setitem__(modal, re.sub(r"^  ModalType: 1$", "  ModalType: 10", f[modal], flags=re.M)),
         validate_modal),
        ("a modal still naming its stepper", lambda f: f.__setitem__(modal, re.sub(r"^  pcStepper: \{fileID: 0\}", "  pcStepper: {fileID: 1318977896088687642}",
                                                                                     f[modal], flags=re.M)), validate_modal),
        ("a dangling scene reference", lambda f: f.__setitem__(SCENE, f[SCENE].replace("  launchPanels: []", "  launchPanels:\n  - {fileID: 7316217782193027112}", 1)),
         lambda f: validate_scene(f[SCENE], f)),
        ("a modal copy given a panel", lambda f: f.__setitem__(SCENE, f[SCENE].replace(
            "  launchPanels: []", f"  launchPanels:\n  - {{fileID: {Mount('Menu_Main/Configure/arena', 'ConfigureArenaView').panel()}}}", 1)),
         lambda f: validate_scene(f[SCENE], f)),
    ]
    # Section 138 (Rev 63 B): the upright layout.
    MV = K.FileIds("ConfigureMaelstromView")
    cases += [
        ("the open card with no upright pose", lambda f: f.__setitem__(arena, re.sub(
            r"^--- !u!114 &" + str(AV("Steps#portrait")) + r"\n(?:(?!--- ).*\n)*", "", f[arena], flags=re.M)), check_upright),
        ("the preview wider than the column upright", lambda f: f.__setitem__(view, f[view].replace(
            f"  sizeDelta: {{x: {UP_COL}, y: {UP_PV_H}}}\n", f"  sizeDelta: {{x: {UP_COL + 80}, y: {UP_PV_H}}}\n", 1)),
         check_upright),
        ("the controls panel overlapping the card upright", lambda f: f.__setitem__(view, re.sub(
            r"(--- !u!114 &" + str(V("ControlsPanel#portrait")) + r"\n(?:(?!--- ).*\n)*?  sizeDelta: \{x: \d+, y: )\d+",
            r"\g<1>400", f[view], count=1)), check_upright),
        ("the Maelstrom view drawn as the fitted PC layout", lambda f: f.__setitem__(mael, f[mael].replace(
            "  drawAtPcScale: 0\n", "  drawAtPcScale: 1\n", 1)), check_upright),
        ("START upright under the friends orb", lambda f: f.__setitem__(view, re.sub(
            r"(--- !u!114 &" + str(V("Start#portrait")) + r"\n(?:(?!--- ).*\n)*?  anchoredPosition: \{x: )\d+",
            r"\g<1>" + str(UP_M), f[view], count=1)), check_upright),
        ("the Maelstrom pool upright but not moved", lambda f: f.__setitem__(mael, re.sub(
            r"(--- !u!114 &" + str(MV("Pool#portrait")) + r"\n(?:(?!--- ).*\n)*?  movesRect: )1", r"\g<1>0", f[mael], count=1)),
         check_upright),
    ]
    lbv = prefab_path("LeaderboardView")
    cases += [
        ("overlapping reward bands", lambda f: f.__setitem__(lbv, f[lbv].replace("  minRank: 21\n", "  minRank: 20\n", 1)),
         validate_prefabs),
        ("a leaderboard still naming its reward tooltip",
         lambda f: f.__setitem__(SCENE, re.sub(r"^  rankRewardButton: \{fileID: 0\}", "  rankRewardButton: {fileID: 7}",
                                               f[SCENE], flags=re.M)), lambda f: validate_scene(f[SCENE], f)),
    ]
    ok = all(expect(l, m, c) for l, m, c in cases)
    print("OK: every negative control fires" if ok else "FAIL: a negative control did not fire")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    files = outputs()
    validate_prefabs(files)
    check_upright(files)
    validate_modal(files)
    validate_scene(files[SCENE], files)
    print(f"OK: {len(PREFABS)} configure prefabs, the modal prefab and Menu_Main validate")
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
