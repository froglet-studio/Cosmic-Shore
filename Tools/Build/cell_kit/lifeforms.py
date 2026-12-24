"""Real lifeforms for an offline picture of a cell: each plant GROWN by its shipped numbers, each creature built from
its shipped spec, as rows of prisms (and wires) in the lifeform's own space, plus the population facts a cell's ladder
needs. Read from the assets; nothing here is typed from memory.

    plant("Reed", "Time", scale=2)   -> Life(pos, R, size, kind, wires=None)   axis up = +y, root at the origin
    creature("Nettle", "Space")      -> Life(...)                              travels along +z, heart at the origin

Phyllotactic plants (the Hesperides eight, the alpine twelve, the lab two) and the plant maker's: the lattice, Mandelbulb and Borromean
families have growers of their own; `other_plant` stands a simple globe of the right span in for them and says so.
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


def limb_map(species):
    """The plant maker's table for this species (Tools/Build/plant_maker), or None."""
    path = os.path.join(BUILD, "plant_maker", re.sub(r"[^a-z0-9]+", "_", species.lower()) + ".json")
    return path if os.path.exists(path) else None


def takes_scale(species):
    """True for the plants whose class reads PlantScale."""
    return bool(limb_map(species)) or is_phyllotactic(species)


def limb_map_plant(species, element, scale):
    import author_limb_map_flora_assets as LM
    t = LM.Table(limb_map(species))
    spread, size, _reach, _clear = LM.element_law()[element]
    scale = max(1.0, scale)
    return t.at * spread * scale, t.frames().transpose(0, 2, 1), t.size * size * scale


def is_fan(species):
    """True for a plant with a flat face the game turns by its axis (a fan, a curl, leaves in pairs), so a picture must
    turn it the same way and not at random."""
    prefab = by_guid(re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", read(config(species, "Flora", "Time"))).group(1))
    return bool(re.search(r"(?m)^  (shootLayout: 1|curlDegrees: -?[\d.]*[1-9].*|leafArrangement: [12])$", read(prefab)))


def kind_of(element):
    return W.DANGER if element == "Charge" else W.SHIELDED if element == "Mass" else W.PLAIN


def plant(species, element, scale=1.0, seed=7, budget=None):
    path = config(species, "Flora", element)
    text = read(path)
    prefab = by_guid(re.search(r"FloraPrefab: \{fileID: -?\d+, guid: (\w+)", text).group(1))
    if limb_map(species):
        pos, R, size = limb_map_plant(species, element, scale)
        return Life(pos, R, size, np.full(len(pos), kind_of(element)), None)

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
    return Life(pos, R, size, np.full(len(pos), kind_of(element)), None)


def creature(species, element, spec_key=None):
    """A creature's body prisms and its wires (polylines as [n,3] arrays), at the scale its config gives it."""
    key = spec_key or species.lower()
    path = config(species, "Fauna", element)
    scale = (number(read(path), "BaseBodyScale", 1.0) or 1.0) if os.path.exists(path) else 1.0
    src = os.path.join(BUILD, "fauna_kit/specs", key + ".py")

    def make():
        import body as BODY
        import celestial as C
        import elements as EL
        made = BODY.from_spec(EL.form(C.load(key), element))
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


def volume(life):
    return float(np.prod(life.size, axis=1).sum())


def span(life):
    return float(np.linalg.norm(life.pos.max(0) - life.pos.min(0)))
