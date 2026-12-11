"""Depictions: the pictures a node shows at each zoom depth (Docs/LoopAtlas/model/depictions.yaml, VIEWS.md 5.10).

`apply(views)` gives every record a `depict` entry matches a `vs` field: {source: picture path | list}, resolved from
where the game itself keeps the picture (a ScriptableObject's Sprite field, the HUD prefab's ability row, the element
petal config, the asset previews). The page draws each layer while the node's radius on screen is inside the layer's
range. `report(views)` is the gap finder (`python3 Tools/Build/froglet_atlas visuals`): what each layer resolved,
what is missing, which picture fields of the game's assets no depiction uses, and which kinds have no depiction yet
although pictures named after their records exist in the repo.

Generators never write; this module only reads the repo, the previews index and the hud_icons reader.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import froglet_atlas as fa

RULES = fa.ATLAS / "model" / "depictions.yaml"
PREVIEWS = fa.ATLAS / "previews-out" / "index.json"
ELEMENTS = ("Time", "Charge", "Mass", "Space", "Omni")
AT = {"centre", "rim", "beside", "below", "back"}
AS = {"pic", "mark", "petal", "flower", "mesh", "stack", "row", "petals"}
SPRITE_FIELD = r"^  {f}: \{{fileID: -?\d+(?:, guid: ([0-9a-f]{{32}}))?"
IMAGE_EXT = (".png", ".jpg", ".jpeg")


def load(path: Path = RULES) -> dict:
    import yaml
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    errs = check_rules(doc)
    if errs:
        raise ValueError("depictions.yaml: " + "; ".join(errs))
    return doc


def check_rules(doc: dict) -> list[str]:
    errs, known = [], set(doc.get("sources") or {})
    for i, d in enumerate(doc.get("depict") or []):
        if not isinstance(d.get("kind"), str):
            errs.append(f"entry {i} needs a kind")
        for j, l in enumerate(d.get("layers") or []):
            where = f"{d.get('kind')} layer {j}"
            if l.get("show") not in known:
                errs.append(f"{where}: source {l.get('show')!r} is not listed under sources")
            if l.get("show") not in RESOLVERS and not isinstance((doc.get("sources") or {}).get(l.get("show")), dict):
                errs.append(f"{where}: no resolver for {l.get('show')!r} in depict.py")
            if l.get("at", "centre") not in AT:
                errs.append(f"{where}: at must be one of {sorted(AT)}")
            if l.get("as", "pic") not in AS:
                errs.append(f"{where}: as must be one of {sorted(AS)}")
            if not isinstance(l.get("from", 0), (int, float)) or not isinstance(l.get("to", 1e9), (int, float)):
                errs.append(f"{where}: from and to are numbers (px)")
    return errs


# ------------------------------------------------------------------------------------------------- the repo's pictures
def _hud_icons():
    sys.path.insert(0, str(fa.REPO / "Tools" / "Build"))
    try:
        import hud_icons
        return hud_icons
    except ImportError:
        return None


@lru_cache(maxsize=1)
def guid_paths() -> dict:
    h = _hud_icons()
    return h.guid_paths() if h else {}


@lru_cache(maxsize=1)
def hud() -> dict:
    """{hud: {Element: {sprite, parts, upgraded, prefab}}} from the HUD prefabs (hud_icons.icons)."""
    h = _hud_icons()
    try:
        return h.icons() if h else {}
    except Exception:  # noqa: BLE001  the atlas still builds without icons
        return {}


@lru_cache(maxsize=1)
def fleet_hulls() -> tuple:
    d = fa.REPO / "Assets" / "_SO_Assets" / "Classes"
    return tuple(sorted(p.stem[len("SO_Class_"):] for p in d.glob("SO_Class_*.asset"))) if d.exists() else ()


@lru_cache(maxsize=1)
def previews() -> dict:
    try:
        return json.loads(PREVIEWS.read_text())
    except (OSError, ValueError):
        return {}


def _exists(rel: str | None) -> str | None:
    return rel if rel and (fa.REPO / rel).is_file() and rel.lower().endswith(IMAGE_EXT) else None


def icon_of(rel: str | None) -> str | None:
    """A repo picture as the page's `pics/<path under Assets/>`: the build copies and shrinks it and ships it in small
    pics-<n>.json bundles (a file holding hundreds of embedded pictures can't be reviewed for outside guests)."""
    rel = _exists(rel)
    return "pics/" + rel[len("Assets/"):] if rel and rel.startswith("Assets/") else None


@lru_cache(maxsize=512)
def sprite_fields(asset_rel: str) -> dict:
    """{field: picture path} for every Sprite/Texture field of one Unity asset (top-level fields only)."""
    try:
        text = (fa.REPO / asset_rel).read_text(errors="replace")
    except OSError:
        return {}
    out, gp = {}, guid_paths()
    for m in re.finditer(r"^  (\w+): \{fileID: -?\d+, guid: ([0-9a-f]{32}), type: 3\}", text, re.M):
        p = gp.get(m.group(2))
        if p and p.lower().endswith(IMAGE_EXT):
            out[m.group(1)] = p
    return out


def class_asset(hull: str) -> str:
    return f"Assets/_SO_Assets/Classes/SO_Class_{hull}.asset"


@lru_cache(maxsize=64)
def vessel_model(hull: str) -> str | None:
    """The FBX the vessel's prefab draws (one level of nested prefabs), preferring one named after the hull."""
    gp, pre = guid_paths(), f"Assets/_Prefabs/Spacevessels/{hull}.prefab"
    over = ((RULES_DOC().get("models") or {}).get(hull))
    if over:
        return over

    def fbx(p, depth=0):
        try:
            t = (fa.REPO / p).read_text(errors="replace")
        except OSError:
            return []
        out = []
        for g in dict.fromkeys(re.findall(r"guid: ([0-9a-f]{32})", t)):
            q = gp.get(g, "")
            if q.lower().endswith(".fbx") and "/Vessel Models/" in q:
                out.append(q)
            elif q.endswith(".prefab") and depth < 2 and "/Spacevessels/" in q:
                out += fbx(q, depth + 1)
        return out
    found = list(dict.fromkeys(fbx(pre)))
    key = hull.lower()[:5]
    named = [f for f in found if key in Path(f).stem.lower().replace("urchan", "urchin")]
    pick = (named or found or [None])[-1 if not named else 0]
    return pick


@lru_cache(maxsize=1)
def RULES_DOC() -> dict:  # noqa: N802
    try:
        return load()
    except (OSError, ValueError, ImportError):
        return {}


# ------------------------------------------------------------------------------------------------- subjects
def hull_of(rid: str, r: dict) -> str | None:
    for i in [rid] + list(r.get("x") or []):
        m = re.match(r"^(?:V:|L:vessel/|kit:|A:|L:verb/|L:combo/|canon:grammar/)([A-Za-z]+)", i)
        if m and m.group(1) in fleet_hulls():
            return m.group(1)
    return None


def element_of(rid: str, r: dict) -> str | None:
    for i in [rid] + list(r.get("x") or []):
        m = re.match(r"^(?:A:|L:verb/|canon:grammar/)[A-Za-z]+/(\w+)$", i) or re.match(r"^(?:E:|bucket:canon/)(\w+)$", i)
        if m and m.group(1) in ELEMENTS:
            return m.group(1)
    for f in r.get("f") or []:
        if f and f[0] == "Element" and isinstance(f[1], str) and f[1].split()[0] in ELEMENTS:
            return f[1].split()[0]
    return None


def chain_of(r: dict) -> list[str]:
    c = next((f[1] for f in r.get("f") or [] if f and f[0] == "Chain" and isinstance(f[1], str)), "")
    return [m.group(1) for s in c.split("→") if (m := re.match(r"\s*(Time|Charge|Mass|Space|Omni)\b", s))]


def petal_pic(el: str | None) -> str | None:
    return icon_of(f"Assets/Resources/ElementPetals/{el.lower()}_petal.png") if el and el != "Omni" else \
        icon_of("Assets/_Graphics/ElementIcons/OmniCrystal_Active.png") if el == "Omni" else None


# ------------------------------------------------------------------------------------------------- resolvers
def _class_field(field):
    def res(rid, r):
        h = hull_of(rid, r)
        return icon_of(sprite_fields(class_asset(h)).get(field)) if h else None
    return res


def _silhouette(rid, r):
    h = hull_of(rid, r)
    if not h:
        return None
    return icon_of(sprite_fields(class_asset(h)).get("CardSilohoutteInactive")) or \
        icon_of(f"Assets/_Graphics/CardImages/{h}_silhouette.png")


def _model(key):
    def res(rid, r):
        h = hull_of(rid, r)
        m = vessel_model(h) if h else None
        return (previews().get(m) or {}).get(key) if m else None
    return res


def _hud(key):
    def res(rid, r):
        h, el = hull_of(rid, r), element_of(rid, r)
        if not (h and el):
            return None
        hh = hud_name(h)
        x = (hud().get(hh) or hud().get(h) or {}).get(el) or {}
        if key == "sprite":
            one = icon_of(x.get("sprite"))
            if one:
                return one
            parts = [p for p in (icon_of(q) for q in x.get("parts") or []) if p]
            if parts:
                return parts
            own = own_icon(h, el, r)
            if own:
                UNWIRED[(h, el)] = own
            return own
        if key == "upgraded" and el == "Omni":
            return None  # an omni ability has no level-5 upgrade
        return icon_of(x.get(key)) or icon_of(seat_upgraded(x.get("prefab") or "").get(el))
    return res


UNWIRED: dict = {}  # (hull, element) -> an ability icon drawn for the ability that its HUD does not wire (LOCKED there)


@lru_cache(maxsize=64)
def seat_upgraded(prefab: str) -> dict:
    """{element: level-5 picture} from a crew HUD's seatIcons (the Goby's: each seat's own icon and its upgraded one,
    `gobyUpgraded` / `pistolUpgraded`), for a HUD whose abilityIcons rows leave upgradedSprite empty."""
    if not prefab:
        return {}
    try:
        text = (fa.REPO / prefab).read_text(errors="replace")
    except OSError:
        return {}
    if "seatIcons:" not in text:
        return {}
    block = re.split(r"\n  [A-Za-z]", text.split("seatIcons:", 1)[1], maxsplit=1)[0]
    out, gp = {}, guid_paths()
    names = {1: "Charge", 2: "Mass", 3: "Space", 4: "Time"}
    for m in re.finditer(r"- element: (\d+)\n((?:    .*\n?)+)", block):
        el = names.get(int(m.group(1)))
        for g in re.findall(r"\w+Upgraded: \{fileID: \d+, guid: ([0-9a-f]{32})", m.group(2)):
            if el and g in gp:
                out.setdefault(el, gp[g])
    return out


@lru_cache(maxsize=1)
def ability_maps() -> dict:
    """{hull: {element: {label, upgrade, ...}}} from the shipped ability maps (Resources/ElementalAbilityMaps)."""
    try:
        from froglet_atlas.views.fleet import ability_map  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return {}
    out = {}
    for p in sorted((fa.REPO / "Assets" / "Resources" / "ElementalAbilityMaps").glob("*.asset")):
        try:
            out[p.stem] = ability_map(p.read_text(errors="replace"))
        except Exception:  # noqa: BLE001
            continue
    return out


def camel(s: str) -> str:
    return "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", re.sub(r"['\u2019]", "", s or "")))


def own_icon(hull: str, el: str, r: dict) -> str | None:
    """An icon named exactly after the ability in its hull's icon folder (AbilityIcons/<Hull>/<Hull>_<Ability>.png),
    drawn for an ability whose HUD slot has none. Never a -PLACEHOLDER file and never a part (Parts/ are fragments)."""
    d = fa.REPO / "Assets" / "_Graphics" / "Icons" / "AbilityIcons" / hull
    if not d.is_dir():
        return None
    label = ((ability_maps().get(hull) or {}).get(el) or {}).get("label") or ""
    for name in dict.fromkeys([label, r.get("n") or ""]):
        for piece in [name] + [x for x in re.split(r"\s*/\s*", name) if x != name]:
            c = camel(piece)
            if len(c) >= 4:
                got = icon_of(f"Assets/_Graphics/Icons/AbilityIcons/{hull}/{hull}_{c}.png")
                if got:
                    return got
    return None


def art_to_make(views) -> list[dict]:
    """The level-5 icons, trails and game icons the atlas would draw if the art existed: what the game needs made
    (the /ability-icon skill for ability icons, /cardart for game card art), never drawn by the atlas."""
    out = []
    have_l5 = {(hull_of(i, r), element_of(i, r)) for v in views if not v.external for i, r in v.records.items()
               if r.get("k") == "ability" and (r.get("vs") or {}).get("l5_icon")}
    for h, els in sorted(ability_maps().items()):
        for el, m in els.items():
            if el in ("Time", "Charge", "Mass", "Space") and m.get("upgrade") and (h, el) not in have_l5:
                f = f"Assets/_Graphics/Icons/AbilityIcons/{h}/{h}_{camel(m['upgrade'])}.png"
                out.append({"what": "l5_icon", "for": f"{h} {el}", "name": m["upgrade"],
                            "file": f + (" (a file by this name exists; the HUD does not wire it as the level-5 icon)"
                                         if (fa.REPO / f).is_file() else "")})
    for v in views:
        if v.external or v.id != "fleet":
            continue
        for i, r in v.records.items():
            if r.get("k") == "vessel" and not (r.get("vs") or {}).get("trail"):
                h = hull_of(i, r)
                old = sprite_fields(class_asset(h)).get("TrailPreviewImage") if h else None
                out.append({"what": "trail", "for": r.get("n"), "name": "trail shape card",
                            "file": f"TrailPreviewImage on {class_asset(h)}" + (f" (now {Path(old).name}, another vessel's)" if old else "")})
    for (vid, k, s_), ids in SHARED_IDS.items():
        for rid in ids:
            if s_ == "game_icon":
                out.append({"what": "game_icon", "for": rid, "name": "arcade card icon",
                            "file": "IconActive (now a shared legacy icon)"})
    return out


@lru_cache(maxsize=64)
def hud_name(hull: str) -> str:
    """The HUD prefab a vessel uses (hud_icons.hud_of_vessel reads every HUD prefab, so ask once per hull)."""
    hi = _hud_icons()
    try:
        return (hi.hud_of_vessel(hull) if hi and hasattr(hi, "hud_of_vessel") else None) or hull
    except Exception:  # noqa: BLE001
        return hull


def _petal(rid, r):
    return petal_pic(element_of(rid, r))


def _element_shape(rid, r):
    el = element_of(rid, r)
    d = fa.REPO / "Assets" / "_Graphics" / "ElementShapes"
    if not el or not d.exists():
        return None
    hit = sorted(d.glob(f"{el.lower()}_*_label.png"))
    return icon_of(str(hit[0].relative_to(fa.REPO))) if hit else None


def _upgrade_ladder(rid, r):
    el = element_of(rid, r)
    if not el:
        return None
    pics = [icon_of(f"Assets/_Graphics/ElementIcons/icon_{el.lower()}Upgrade_{n}_active.png") for n in range(6)]
    pics = [p for p in pics if p]
    return pics or None


def _game_field(field):
    def res(rid, r):
        p = r.get("path") or ""
        return icon_of(sprite_fields(p).get(field)) if p.endswith(".asset") else None
    return res


def _norm(x: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (x or "").lower())


def _named_keys(rid: str, r: dict) -> list[str]:
    """What a container is named after: its name, and the last piece of its id (lane:astroleague, bucket:tests/g/bends,
    bucket:ideas/on/v-sparrow). Exact matches only, so "Guide" never becomes the Honeyguide."""
    tail = re.split(r"[:/.]", rid)[-1]
    tail = re.sub(r"^[vg]-", "", tail)
    return [k for k in dict.fromkeys([_norm(r.get("n")), _norm(tail)]) if len(k) >= 3]


def _named_vessel(rid, r):
    hulls = {_norm(h): h for h in fleet_hulls()}
    for k in _named_keys(rid, r):
        if k in hulls:
            return icon_of(sprite_fields(class_asset(hulls[k])).get("IconActive"))
    return None


GAME_ASSETS: dict = {}  # normalised game name / id -> its SO_ArcadeGame asset (filled by apply from the games view)


def _named_game(rid, r):
    if _named_vessel(rid, r):
        return None  # BrittleStar is the vessel, BrittleStarTime the game
    for k in _named_keys(rid, r):
        if k in GAME_ASSETS:
            return icon_of(sprite_fields(GAME_ASSETS[k]).get("CardBackground"))
    return None


def _chain(rid, r):
    ch = chain_of(r)
    return ch if len(ch) >= 2 else None


RESOLVERS = {
    "silhouette": _silhouette,
    "vessel_icon": _class_field("IconActive"),
    "trail": _class_field("TrailPreviewImage"),
    "model": _model("img"),
    "model_mesh": _model("mesh"),
    "ability_icon": _hud("sprite"),
    "l5_icon": _hud("upgraded"),
    "petal": _petal,
    "element_shape": _element_shape,
    "upgrade_ladder": _upgrade_ladder,
    "game_icon": _game_field("IconActive"),
    "game_card": _game_field("CardBackground"),
    "chain": _chain,
    "named_vessel": _named_vessel,
    "named_game": _named_game,
    "own": lambda rid, r: r.get("img"),
    "own_mesh": lambda rid, r: r.get("mesh"),
}
# which Sprite fields of an asset a source reads (the gap finder lists the fields no depiction reads)
FIELDS_READ = {"vessel_icon": "IconActive", "trail": "TrailPreviewImage", "silhouette": "CardSilohoutteInactive",
               "game_icon": "IconActive", "game_card": "CardBackground"}


def _pattern(spec: dict):
    """A source declared in the YAML as a path pattern: {pattern: "Assets/.../artifact_{lower}.png"} (or a list,
    first file found wins). Fields: name, lower (letters and digits), slug (hyphens), tail (the id after its prefix and
    last slash), TAIL, hull, el, el_lower."""
    pats = spec.get("pattern")
    pats = pats if isinstance(pats, list) else [pats]

    def res(rid, r):
        n = r.get("n") or ""
        tail = re.split(r"[:/]", rid)[-1]
        el = element_of(rid, r) or ""
        f = {"name": n, "lower": re.sub(r"[^a-z0-9]", "", n.lower()), "slug": re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-"),
             "tail": tail, "TAIL": tail.upper(), "tail_lower": tail.lower(), "hull": hull_of(rid, r) or "",
             "el": el, "el_lower": el.lower()}
        for p in pats:
            try:
                got = icon_of(str(p).format(**f))
            except (KeyError, IndexError, ValueError):
                got = None
            if got:
                return got
        return None
    return res


def resolver(doc: dict, name: str):
    spec = (doc.get("sources") or {}).get(name)
    if isinstance(spec, dict) and spec.get("pattern"):
        return _pattern(spec)
    return RESOLVERS.get(name)


def entries_for(doc: dict, view_id: str, kind: str) -> list[dict]:
    return [d for d in doc.get("depict") or [] if d.get("kind") == kind and
            (not d.get("views") or view_id in d["views"])]


def apply(views, doc: dict | None = None) -> int:
    """Add `vs` (resolved sources) to every record a depiction matches. Returns how many records got one."""
    doc = doc if doc is not None else RULES_DOC()
    if not doc:
        return 0
    n, shared = 0, defaultdict(list)
    for v in views:  # the games, by name and id, for the containers named after one
        if v.id == "games" and not v.external:
            for rid, r in v.records.items():
                if r.get("k") == "game" and str(r.get("path") or "").endswith(".asset"):
                    for k in (_norm(r.get("n")), _norm(rid.split(":", 1)[-1])):
                        GAME_ASSETS.setdefault(k, r["path"])
    for v in views:
        if v.external:
            continue
        for rid, r in v.records.items():
            ents = entries_for(doc, v.id, r.get("k"))
            if not ents:
                continue
            vs = {}
            for e in ents:
                for layer in e.get("layers") or []:
                    s = layer.get("show")
                    fn = resolver(doc, s)
                    if s in vs or not fn:
                        continue
                    try:
                        val = fn(rid, r)
                    except Exception:  # noqa: BLE001  one bad asset never stops the build
                        val = None
                    if val:
                        vs[s] = val
            el = element_of(rid, r)
            distinct = {l["show"] for e in ents for l in e.get("layers") or [] if l.get("distinct")}
            for s_ in distinct & set(vs):
                shared[(v.id, r.get("k"), s_, json.dumps(vs[s_]))].append(rid)
            if el and vs:
                vs["el"] = el
            if vs:
                r["vs"] = vs
                n += 1
    # a `distinct` layer drops a picture more records share than it allows (`distinct: true` allows 3; a number sets
    # it): the 87 game cards that all show one legacy icon, the trail card of one vessel that seven others reuse. The
    # record the picture is named after keeps it (Urchin keeps "Urchin Trail.png"; the Grizzly that reuses it does not)
    byid = {v.id: v for v in views}
    limit = {(e["kind"], l["show"]): (3 if l.get("distinct") is True else int(l["distinct"]))
             for e in doc.get("depict") or [] for l in e.get("layers") or [] if l.get("distinct")}
    for (vid, k, s_, pic), ids in shared.items():
        if len(ids) > limit.get((k, s_), 3):
            stem = re.sub(r"[^a-z0-9]", "", Path(json.loads(pic)).stem.lower()) if pic.startswith('"') else ""
            dropped = []
            for rid in ids:
                r = byid[vid].records[rid]
                nm = re.sub(r"[^a-z0-9]", "", (hull_of(rid, r) or r.get("n") or "").lower())
                if nm and len(nm) >= 4 and stem.startswith(nm):
                    continue
                r["vs"].pop(s_, None)
                if not r["vs"] or set(r["vs"]) == {"el"}:
                    r.pop("vs", None)
                dropped.append(rid)
            NOT_DISTINCT[(vid, k, s_)] = NOT_DISTINCT.get((vid, k, s_), 0) + len(dropped)
            SHARED_PICS.setdefault((vid, k, s_), []).append(json.loads(pic))
            SHARED_IDS.setdefault((vid, k, s_), []).extend(dropped)
    return n


NOT_DISTINCT: dict = {}
SHARED_PICS: dict = {}  # (view, kind, source) -> the pictures dropped for being shared
SHARED_IDS: dict = {}   # (view, kind, source) -> the records that lost them


def page_rules(doc: dict | None = None) -> list[dict]:
    """What the page needs: kind, views and layers (sources' descriptions stay in the YAML)."""
    doc = doc if doc is not None else RULES_DOC()
    return [{k: d[k] for k in ("kind", "views", "layers") if k in d} for d in doc.get("depict") or []]


def pictures(vs: dict) -> list[str]:
    out = []
    for k, val in (vs or {}).items():
        if k in ("el", "chain"):
            continue
        for x in val if isinstance(val, list) else [val]:
            if isinstance(x, str):
                out.append(x)
    return out


# ------------------------------------------------------------------------------------------------- the gap finder
def report(views, doc: dict | None = None) -> dict:
    doc = doc if doc is not None else RULES_DOC()
    rows, missing = [], defaultdict(list)
    kinds_with = {(d["kind"], tuple(d.get("views") or ())) for d in doc.get("depict") or []}
    for d in doc.get("depict") or []:
        for v in views:
            if v.external or (d.get("views") and v.id not in d["views"]):
                continue
            allrecs = [(i, r) for i, r in v.records.items() if r.get("k") == d["kind"]]
            if not allrecs:
                continue
            for layer in d.get("layers") or []:
                s = layer["show"]
                recs = [(i, r) for i, r in allrecs if applies(s, i, r)]
                have = [i for i, r in recs if (r.get("vs") or {}).get(s)]
                rows.append({"view": v.id, "kind": d["kind"], "show": s, "at": layer.get("at", "centre"),
                             "from": layer.get("from", 0), "to": layer.get("to"), "have": len(have), "of": len(recs)})
                for i, r in recs if not layer.get("optional") else []:  # an optional layer draws where it matches
                    m_ = missing[f"{v.id}/{d['kind']}/{s}"]
                    if not (r.get("vs") or {}).get(s) and (r.get("n") or i) not in m_:
                        m_.append(r.get("n") or i)
    # pictures a depiction shows that come from a legacy or placeholder folder: the game shows them too, so they are
    # art to replace (the atlas shows what the game shows, never a nicer stand-in)
    suspect = defaultdict(list)
    for v in views:
        if v.external:
            continue
        for i, r in v.records.items():
            for k, val in (r.get("vs") or {}).items():
                for pic in val if isinstance(val, list) else [val]:
                    if isinstance(pic, str) and re.search(r"\{LEGACY\}|PLACEHOLDER", pic, re.I):
                        suspect[f"{v.id}/{r.get('k')}/{k}"].append(f"{r.get('n')} ({pic.split('/')[-1]})")
    # picture fields on the game's own assets that no depiction reads (fields looked at and passed over, with the
    # reason, are listed under `considered` in the YAML and not reported again)
    used_fields = {FIELDS_READ[l["show"]] for d in doc.get("depict") or [] for l in d.get("layers") or []
                   if l.get("show") in FIELDS_READ} | set(doc.get("considered") or {})
    unread = Counter()
    examples = defaultdict(list)
    for h in fleet_hulls():
        for f, p in sprite_fields(class_asset(h)).items():
            if f not in used_fields:
                unread[("vessel class", f)] += 1
                examples[("vessel class", f)].append(p)
    for v in views:
        if v.external:
            continue
        for r in v.records.values():
            p = r.get("path") or ""
            if r.get("k") == "game" and p.endswith(".asset"):
                for f, pic in sprite_fields(p).items():
                    if f not in used_fields:
                        unread[("game", f)] += 1
                        examples[("game", f)].append(pic)
    # kinds with no depiction whose records have pictures named after them somewhere under Assets/
    stems = defaultdict(list)
    generic = {re.sub(r"[^a-z0-9]", "", str(w).lower()) for w in doc.get("generic_words") or []}
    for f in (fa.REPO / "Assets").rglob("*"):
        if f.suffix.lower() in IMAGE_EXT and "{LEGACY}" not in f.parts:
            stems[re.sub(r"[^a-z0-9]", "", f.stem.lower())].append(str(f.relative_to(fa.REPO)))
    keys = list(stems)
    candidates = []
    for v in views:
        if v.external:
            continue
        by_kind = defaultdict(list)
        for i, r in v.records.items():
            k = r.get("k")
            if not k or (k, ()) in kinds_with or (k, (v.id,)) in kinds_with or r.get("img") or k in ("root", "group"):
                continue
            nm = re.sub(r"[^a-z0-9]", "", (r.get("n") or "").lower())
            if len(nm) < 5 or nm in generic:
                continue
            # the picture's own name is the record's name, alone or after a prefix (fauna_shark, Icon_Settings): a
            # record called "Fauna" must not take fauna_shark.png
            hits = [s for s in keys if s == nm or (s.endswith(nm) and len(s) - len(nm) <= 6)]
            if hits:
                by_kind[k].append((r.get("n"), stems[hits[0]][0]))
        for k, lst in by_kind.items():
            n_kind = sum(1 for r in v.records.values() if r.get("k") == k)
            candidates.append({"view": v.id, "kind": k, "records": n_kind, "with_picture": len(lst),
                               "examples": lst[:4]})
    candidates.sort(key=lambda c: -c["with_picture"])
    pv = previews()
    return {"previews_built": bool(pv), "unwired": [{"for": f"{h} {el}", "icon": p} for (h, el), p in sorted(UNWIRED.items())],
            "shared": [{"view": a, "kind": b, "show": c, "pictures": sorted(set(ps))} for (a, b, c), ps in SHARED_PICS.items()],
            "art_to_make": art_to_make(views),
            "layers": rows, "missing": {k: v[:12] + ([f"... {len(v) - 12} more"] if len(v) > 12 else [])
                                        for k, v in missing.items()},
            "suspect": {k: sorted(set(v))[:12] + ([f"... {len(set(v)) - 12} more"] if len(set(v)) > 12 else [])
                        for k, v in suspect.items()},
            "not_distinct": [{"view": a, "kind": b, "show": c, "records": n} for (a, b, c), n in NOT_DISTINCT.items()],
            "unread_fields": [{"on": on, "field": f, "count": n, "example": examples[(on, f)][0]}
                              for (on, f), n in unread.most_common()],
            "candidates": candidates}


def applies(show: str, rid: str, r: dict) -> bool:
    """Whether a source can exist for the record at all: an omni ability has no level-5 upgrade."""
    return not (show == "l5_icon" and element_of(rid, r) == "Omni")


def print_report(rep: dict) -> None:
    if not rep.get("previews_built"):
        print("NOTE: Docs/LoopAtlas/previews-out is not built, so model, model_mesh and the pilots' own pictures show as\n"
              "missing. Build them first (as the publish does): python3 Tools/Build/asset_previews.py build --only models\n"
              "and python3 Tools/Build/lore.py pictures.\n")
    print("Depictions: what each layer resolved (have / records; a layer that cannot apply to a record, such as an\n"
          "omni ability's level-5 icon, does not count it)")
    for r in rep["layers"]:
        rng = f"{r['from']}-{r['to'] or ''}px"
        print(f"  {r['view']:<8} {r['kind']:<8} {r['show']:<15} {r['at']:<7} {rng:<10} {r['have']:>4} / {r['of']}")
    if rep["missing"]:
        print("\nMissing (the source found no picture):")
        for k, names in rep["missing"].items():
            print(f"  {k}: {', '.join(map(str, names))}")
    shared = {(d["view"], d["kind"], d["show"]): d["pictures"] for d in rep.get("shared") or []}
    for d in rep.get("not_distinct") or []:
        pics = ", ".join(p.split("/")[-1] for p in shared.get((d["view"], d["kind"], d["show"]), []))
        print(f"\nNot distinct: {d['records']} {d['view']}/{d['kind']} records lose a {d['show']} picture other records "
              f"share, so it is not drawn ({pics}).")
    if rep.get("unwired"):
        print("\nAbility icons drawn from the hull's icon folder that its HUD does not wire (LOCKED in the game):")
        print("  " + "; ".join(f"{u['for']} ({u['icon'].split('/')[-1]})" for u in rep["unwired"]))
    if rep.get("art_to_make"):
        print("\nArt to make (the atlas draws it once it exists; ability icons by /ability-icon, card art by /cardart):")
        by = defaultdict(list)
        for a in rep["art_to_make"]:
            by[a["what"]].append(a)
        for what, lst in by.items():
            print(f"  {what} ({len(lst)}):")
            if what == "game_icon":  # one line: every one is the same field on its own SO_ArcadeGame
                print("    IconActive is a shared legacy icon on " + ", ".join(a["for"].split(":")[-1] for a in lst))
                continue
            for a in lst[:200]:
                print(f"    {a['for']}: {a['name']} -> {a['file']}")
    if rep.get("suspect"):
        print("\nPictures the game shows from a legacy or placeholder folder (art to replace):")
        for k, names in rep["suspect"].items():
            print(f"  {k}: {', '.join(names)}")
    if rep["unread_fields"]:
        print("\nPicture fields the game fills that no depiction reads yet:")
        for u in rep["unread_fields"]:
            print(f"  {u['on']:<13} {u['field']:<24} {u['count']:>3}  e.g. {u['example']}")
    if rep["candidates"]:
        print("\nKinds with no depiction whose records have pictures named after them under Assets/:")
        for c in rep["candidates"][:25]:
            ex = "; ".join(f"{n} -> {p}" for n, p in c["examples"][:2])
            print(f"  {c['view']:<10} {c['kind']:<12} {c['with_picture']:>4} of {c['records']:<5} e.g. {ex}")
