"""Real lifeforms for an offline picture of a cell: each plant GROWN by its shipped numbers, each creature built from
its shipped spec, as rows of prisms (and wires) in the lifeform's own space, plus the population facts a cell's ladder
needs. Read from the assets; nothing here is typed from memory.

    plant("Reed", "Time", scale=2)   -> Life(pos, R, size, kind, wires=None)   axis up = +y, root at the origin
    creature("Nettle", "Space")      -> Life(...)                              travels along +z, heart at the origin

Plants whose size a cell may set (`scalable`): the phyllotactic ones, grown here by their rule, and the figure plants
(FigureFlora: the fungi), read from the very table the game grows. The lattice, Mandelbulb and Borromean families have
growers of their own and are not drawn.
"""
from __future__ import annotations

import hashlib
import os
import pickle
import re
import sys
import tempfile
from collections import namedtuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(BUILD))
for p in (BUILD, os.path.join(BUILD, "fauna_kit"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import world as W  # noqa: E402

LIFEFORMS = os.path.join(REPO, "Assets/_SO_Assets/Lifeforms")
AP_SOURCE = os.path.join(BUILD, "alpine_flora_preview.py")
CACHE = os.path.join(tempfile.gettempdir(), "cell_kit_lifeforms")
ELEMENTS = ("Charge", "Mass", "Space", "Time")
Life = namedtuple("Life", "pos R size kind wires")


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def config(species, kingdom, element):
    return os.path.join(LIFEFORMS, f"{species} {kingdom} {element}.asset")


def number(text, key, default=None):
    m = re.search(rf"(?m)^\s*{key}: (-?[\d.eE+-]+)\s*$", text)
    return float(m.group(1)) if m else default


def guid_of(path):
    return re.search(r"(?m)^guid: (\w{32})", read(path + ".meta")).group(1)


_GUIDS = {}


def by_guid(guid):
    if not _GUIDS:
        for base in ("Assets/_Prefabs/FloraAndFauna", "Assets/_Models/Fauna", "Assets/_Prefabs/Environment"):
            for d, _s, files in os.walk(os.path.join(REPO, base)):
                for f in files:
                    if f.endswith(".prefab.meta"):
                        _GUIDS[re.search(r"(?m)^guid: (\w{32})", read(os.path.join(d, f))).group(1)] = os.path.join(d, f[:-5])
    return _GUIDS.get(guid)


def _value(s):
    s = s.strip()
    m = re.match(r"\{x: ([-\d.e]+), y: ([-\d.e]+), z: ([-\d.e]+)\}", s)
    if m:
        return tuple(float(x) for x in m.groups())
    try:
        return float(s) if "." in s or "e" in s else int(s)
    except ValueError:
        return s


def _cached(name, sources, make):
    os.makedirs(CACHE, exist_ok=True)
    h = hashlib.md5("|".join([name] + [read(s) for s in sources]).encode()).hexdigest()
    path = os.path.join(CACHE, h + ".pkl")
    if os.path.exists(path):
        with open(path, "rb") as fh:
            return pickle.load(fh)
    out = make()
    with open(path + f".{os.getpid()}", "wb") as fh:
        pickle.dump(out, fh)
    os.replace(path + f".{os.getpid()}", path)
    return out


def is_phyllotactic(species):
    m = re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", read(config(species, "Flora", "Time")))
    prefab = by_guid(m.group(1))
    return bool(prefab) and "initialTips:" in read(prefab)


def prefab_of(species, element="Time"):
    return by_guid(re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", read(config(species, "Flora", element))).group(1))


def figure_table(species):
    """The .bytes a figure plant grows, or None for any other plant."""
    prefab = prefab_of(species)
    m = re.search(r"(?m)^  figure: \{fileID: 4900000, guid: (\w+)", read(prefab)) if prefab else None
    if not m:
        return None
    path = os.path.join(LIFEFORMS, "Figures", f"{species}.bytes")
    if guid_of(path) != m.group(1):
        raise SystemExit(f"{species}: its prefab grows a table other than {path}")
    return path


def scalable(species):
    """True for a plant that reads PlantScale, so a cell may set its size."""
    return is_phyllotactic(species) or figure_table(species) is not None


def foot(species, element, scale=1.0):
    """How far above its planting site a plant's crystal stands (FigureFlora.Plant); its Life is drawn round the crystal."""
    path = figure_table(species)
    if not path:
        return 0.0
    import flora_figure as FF
    with open(path, "rb") as fh:
        up = FF.decode(fh.read())["foot"]
    return float(FF.element(element, np.array([[0, up, 0]]), np.ones((1, 3)))[0][0, 1]) * scale


def figure(species, element, scale):
    import flora_figure as FF
    with open(figure_table(species), "rb") as fh:
        t = FF.decode(fh.read())
    pos, size = FF.element(element, t["pos"], t["size"])
    x, y, z, w = t["quat"].T
    R = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1),
                  np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1),
                  np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1)
    pos = pos * scale
    roots = np.where(t["parent"][:, None] >= 0, pos[np.maximum(t["parent"], 0)], 0)
    kind = np.full(len(pos), W.DANGER if element == "Charge" else W.SHIELDED if element == "Mass" else W.PLAIN)
    return Life(pos, R, size * scale, kind, (roots, pos))


def is_fan(species):
    """True for a plant with a flat face the game turns by its axis (a fan, a curl, leaves in pairs), so a picture must
    turn it the same way and not at random."""
    table = figure_table(species)
    if table:
        import flora_figure as FF
        with open(table, "rb") as fh:
            return FF.decode(fh.read())["faces"]
    prefab = by_guid(re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", read(config(species, "Flora", "Time"))).group(1))
    return bool(re.search(r"(?m)^  (shootLayout: 1|curlDegrees: -?[\d.]*[1-9].*|leafArrangement: [12])$", read(prefab)))


def plant(species, element, scale=1.0, seed=7, budget=None):
    if figure_table(species):
        return figure(species, element, scale)
    path = config(species, "Flora", element)
    text = read(path)
    prefab = by_guid(re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", text).group(1))

    def make():
        import alpine_flora_preview as AP
        import author_alpine_flora_assets as A
        s = dict(A.sp())
        first = {}
        for k, v in re.findall(r"(?m)^  (\w+): (.*)$", read(prefab)):
            first.setdefault(k, _value(v))
        s.update(first)
        n = number(text, "MaxTotalSpawnedObjects", 0)
        if n and n > 0:
            s["maxTotalSpawnedObjects"] = int(n)
        if budget:
            s["maxTotalSpawnedObjects"] = int(budget)
        m = re.search(r"LeafSize: \{x: ([-\d.]+), y: ([-\d.]+)", text)
        leaf = (float(m.group(1)), float(m.group(2))) if m and float(m.group(1)) > 0 else s["leafSize"][:2]
        ups = []
        got = AP.grow(s, leaf, seed=seed, reach=AP.REACH[element], ups=ups, scale=scale)
        pos = np.array([g[0] for g in got])
        R = np.array([W.frame(g[1], u) for g, u in zip(got, ups)])
        size = np.array([g[2] for g in got])
        return pos, R, size

    pos, R, size = _cached(f"plant {species} {element} {seed} {budget} {scale}", [path, prefab, AP_SOURCE], make)
    kind = np.full(len(pos), W.DANGER if element == "Charge" else W.SHIELDED if element == "Mass" else W.PLAIN)
    return Life(pos, R, size, kind, None)


def creature(species, element, spec_key=None):
    """A creature's body prisms and its wires (polylines as [n,3] arrays), at the scale its config gives it."""
    key = spec_key or species.lower()
    path = config(species, "Fauna", element)
    scale = (number(read(path), "BaseBodyScale", 1.0) or 1.0) if os.path.exists(path) else 1.0
    src = os.path.join(BUILD, "fauna_kit/specs", key + ".py")
    shipped = not os.path.exists(src)           # the oldest creatures are transcribed from their prefabs, one body for all four elements
    if shipped:
        src = os.path.join(BUILD, "fauna_kit/specs/shipped", key + ".py")

    def make():
        import body as BODY
        import celestial as C
        import elements as EL
        made = BODY.from_spec(C.load("shipped/" + key) if shipped else EL.form(C.load(key), element))
        pos = np.array([p["at"] for p in made["prisms"]], float)
        q = np.array([p["q"] for p in made["prisms"]], float)
        size = np.array([p["size"] for p in made["prisms"]], float)
        kind = np.array([W.DANGER if (p["kind"] == "danger" or element == "Charge") else
                         W.SHIELDED if element == "Mass" else W.PLAIN for p in made["prisms"]])
        x, y, z, w = q.T
        R = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1),
                      np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1),
                      np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1)
        wires = []
        for wi in made["wires"]:
            v = np.array(wi["verts"], float)
            e = np.array(wi.get("edges") or [], int).reshape(-1, 2)
            if len(e):
                wires.append((v[e[:, 0]], v[e[:, 1]]))
        a = np.concatenate([w[0] for w in wires]) if wires else np.zeros((0, 3))
        b = np.concatenate([w[1] for w in wires]) if wires else np.zeros((0, 3))
        return pos, R, size, kind, a, b

    pos, R, size, kind, a, b = _cached(f"creature {key} {element}", [src], make)
    return Life(pos * scale, R, size * scale, kind, (a * scale, b * scale))


def giant(key):
    """What a cell knows of a colony made for it: author_shapeshifter_cell.NAMED's row, as a dict, and its config file."""
    import author_shapeshifter_cell as SC
    name, tier, born, count, seat, team, speed = SC.NAMED[key]
    return dict(name=name, tier=tier, crystals=born[1], count=count, seat=seat, team=team, speed=speed,
                config=os.path.join(LIFEFORMS, f"{name} Fauna.asset"))


def colony(key, crystals, roll=0.0):
    """A giant of the shapeshifter library at a crystal count: [(domain number, Life)] by the colour its recipe gives each
    member, in the body's own frame (it travels along +z), turned `roll` radians about its travel."""
    ladder = os.path.join(BUILD, "fauna_kit/ladder")
    if ladder not in sys.path:
        sys.path.insert(0, ladder)
    import colony as CO
    import recipes as RE
    dom = {"Jade": 1, "Ruby": 2, "Blue": 3, "Gold": 4}
    stations = CO.load_colony(key).layout(crystals)
    parts = {st["part"] for st in stations}
    lib = {}
    for part in parts:
        made = CO.built(part)
        q = np.array([p["q"] for p in made["prisms"]], float)
        ends = [(np.array(w["verts"], float), np.array(w.get("edges") or [], int).reshape(-1, 2)) for w in made["wires"]]
        lib[part] = (np.array([p["at"] for p in made["prisms"]], float), np.array([quat_frame(x) for x in q]),
                     np.array([p["size"] for p in made["prisms"]], float), [p["kind"] for p in made["prisms"]],
                     np.concatenate([v[e[:, 0]] for v, e in ends if len(e)]), np.concatenate([v[e[:, 1]] for v, e in ends if len(e)]))
    c, s = np.cos(roll), np.sin(roll)
    turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    rules, by = RE.rules_of(key), {}
    for st in stations:
        element, colour = RE.token(rules, st)
        at, R, size, kinds, a, b = lib[st["part"]]
        F, p = turn @ quat_frame(st["q"]), turn @ np.array(st["p"], float)
        kind = np.array([W.DANGER if k == "danger" or element == "Charge" else W.SHIELDED if element == "Mass" else W.PLAIN for k in kinds])
        by.setdefault(dom[colour], []).append((at * st["s"] @ F.T + p, F @ R, size * st["s"], kind, a * st["s"] @ F.T + p, b * st["s"] @ F.T + p))
    return [(d, Life(*(np.concatenate([r[i] for r in rows]) for i in range(4)), tuple(np.concatenate([r[i] for r in rows]) for i in (4, 5))))
            for d, rows in sorted(by.items())]


def quat_frame(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def volume(life):
    return float(np.prod(life.size, axis=1).sum())


def span(life):
    return float(np.linalg.norm(life.pos.max(0) - life.pos.min(0)))
