#!/usr/bin/env python3
"""
The cell kit's worlds as ARENAS: writes Assets/Resources/WorldLibrary.asset, the one list that lets a mode be played in
any kit world (WorldLibrarySO.cs, Docs/WORLDS_IN_MODES.md).

    python3 Tools/Build/cell_kit/arenas.py            # write the library from the shipped layouts, print the starts
    python3 Tools/Build/cell_kit/arenas.py --check    # hold it: no world missing, no pilot starting in a prism

`cell.py write` runs this for the cells it wrote, and `cell.py --check` checks it, so a new cell needs nothing here.

A world is named by KEY (ConfigKey: its cell config's guid), with the config's file name and its CellName beside it, not
by reference: the menu's Cell loads this library as it starts, and 550 references loaded 550 worlds with it
(Docs/ON_DEMAND_ASSETS.md). Tools/Build/on_demand.py writes the handle each key is loaded through; write() runs it.

What it works out for each world is WHERE PILOTS START. A mode stands them on a ring round the core (CellSpawnFormation),
and in a kit world that ring can pass through the scenery. For 1 to 9 pilots this turns the ring and moves it in or out,
as little as it can, until every pilot has CLEAR units of room round them and all along the first RUN units ahead.
"""
from __future__ import annotations

import functools
import math
import os
import re
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import cell  # noqa: E402
import world as W  # noqa: E402

LIBRARY = "Assets/Resources/WorldLibrary.asset"
LIBRARY_CS = "Assets/_Scripts/ScriptableObjects/WorldLibrarySO.cs"
SCENES = "Assets/_Scenes"

# The modes that can be played in any world: (scene, keeps its own life). A mode belongs here when its arena is cover and
# its rules never read the arena. Docs/WORLDS_IN_MODES.md says why each is in, and why the others are not.
MODES = (
    ("MinigameBroadside", False), ("MinigameBroodRush", True), ("MinigameDogFight", False), ("MinigameDustup", False),
    ("MinigameFlitstrike", False), ("MinigameLarder", False), ("MinigamePodHunt", False), ("MinigameShockfront", False),
    ("MinigameGrizzlyCharge", False),
)

PILOTS = 9
HOME = 700.0                                   # the ring the listed modes use in their own arenas
RADII = np.arange(400.0, 1121.0, 20.0)         # from just outside the nucleus (world.py, 392) to just inside the membrane
TURNS = np.arange(0.0, 360.0, 15.0)
CLEAR = 36.0                                   # room round a pilot: a hull is under 10 units across
RUN = 120.0                                    # and this far ahead, about two seconds at cruise
VOXEL = 12.0


def formation(n):
    """CellSpawnFormation.Direction for the Symmetric arrangement (WorldLibraryTests and CellSpawnFormationTests hold the C#)."""
    if n == 1:
        return np.array([[0, 0, 1.0]])
    if n == 2:
        return np.array([[0, 0, 1.0], [0, 0, -1.0]])
    if n == 3:
        a = np.arange(3) * 2 * math.pi / 3
        return np.column_stack([np.sin(a), 0 * a, np.cos(a)])
    if n == 4:
        return W.unit(np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1.0]]))
    k = np.arange(n)
    y = 1 - (k + 0.5) * 2 / n
    r = np.sqrt(np.maximum(0, 1 - y * y))
    t = math.pi * (3 - math.sqrt(5)) * k
    return np.column_stack([np.cos(t) * r, y, np.sin(t) * r])


def turned(d, degrees):
    """Quaternion.AngleAxis(degrees, up) on each direction (Unity turns +z towards +x)."""
    a = math.radians(degrees)
    return np.column_stack([d[:, 0] * math.cos(a) + d[:, 2] * math.sin(a), d[:, 1], -d[:, 0] * math.sin(a) + d[:, 2] * math.cos(a)])


def rotations(q):
    x, y, z, s = np.asarray(q, float).T
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * s), 2 * (x * z + y * s),
                     2 * (x * y + z * s), 1 - 2 * (x * x + z * z), 2 * (y * z - x * s),
                     2 * (x * z - y * s), 2 * (y * z + x * s), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


class Room:
    """How far a point is from the nearest prism of a layout: exactly, or fast on a grid that errs on the safe side."""

    def __init__(self, layout):
        self.C = np.asarray(layout["pos"], float)
        self.R = rotations(layout["quat"])
        # A shield is drawn out past its box (world.half)
        reach = np.where(np.asarray(layout["kind"]) >= W.SHIELDED, W.SHIELD_REACH * 2 / 3, 1.0)
        self.H = np.asarray(layout["size"], float) / 2 * reach[:, None]

    def distance(self, p):
        d = np.abs(np.einsum("nji,nj->ni", self.R, p - self.C)) - self.H
        return float(np.linalg.norm(np.maximum(0, d), axis=1).min())

    def near(self, voxels, clear):
        """True for each voxel (whole numbers, VOXEL units a step) whose points may be within `clear` of a prism."""
        pts = []
        counts = np.maximum(1, np.ceil(2 * self.H / VOXEL).astype(int))
        for c in np.unique(counts, axis=0):
            mine = (counts == c).all(1)
            axes = [(np.arange(k) + 0.5) / k * 2 - 1 for k in c]
            local = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
            pts.append((self.C[mine][:, None] + np.einsum("nij,nkj->nki", self.R[mine], local[None] * self.H[mine][:, None])).reshape(-1, 3))
        at = np.unique(np.round(np.concatenate(pts) / VOXEL).astype(int), axis=0)
        r = int(math.ceil((clear + 1.5 * VOXEL) / VOXEL))
        away, _which = cKDTree(at).query(voxels, distance_upper_bound=r + 0.5)      # whole steps, so <= r is exact
        return away <= r


def track(directions, radius):
    """Every point the pilots of one ring pass in their first RUN units (they start facing the core)."""
    return np.concatenate([directions * (radius - s) for s in np.arange(0, RUN + 1, 12.0)])


@functools.lru_cache(1)
def rings():
    """For 1..PILOTS pilots, every ring in RADII x TURNS order: (radius, turn, its track's points). The same for every cell."""
    pairs = [(r, t) for r in RADII for t in TURNS]
    return [(np.array(pairs), np.array([track(turned(formation(n), t), r) for r, t in pairs])) for n in range(1, PILOTS + 1)]


@functools.lru_cache(1)
def ring_voxels():
    """(the voxels any ring passes, and for 1..PILOTS pilots each ring's (radius, turn) and voxel numbers, nearest home first)."""
    order = np.array([i for *_key, i in sorted((abs(r - HOME), min(t, 360 - t), r, t, i) for i, (r, t) in enumerate(rings()[0][0]))])
    at = [np.round(points[order] / VOXEL).astype(int) for _pairs, points in rings()]
    voxels, number = np.unique(np.concatenate([a.reshape(-1, 3) for a in at]), axis=0, return_inverse=True)
    parts = np.split(number.reshape(-1), np.cumsum([a.shape[0] * a.shape[1] for a in at])[:-1])
    return voxels, [(pairs[order], part.reshape(a.shape[:2])) for (pairs, _points), part, a in zip(rings(), parts, at)]


def starts(layout):
    """[(radius, turn)] for 1..PILOTS pilots, or None where no ring has room."""
    voxels, fields = ring_voxels()
    near = Room(layout).near(voxels, CLEAR)
    out = []
    for pairs, passed in fields:
        free = np.flatnonzero(~near[passed].any(1))
        out.append((float(pairs[free[0]][0]), float(pairs[free[0]][1])) if len(free) else None)
    return out


def layouts(unless=None):
    """[(module, layout)] of every kit cell as shipped, wherever it lives (cell.layout_path). `unless(module)`: a cell
    the caller would only throw away, so its layout is not read (thousands of cells wait, a megabyte and more each)."""
    out = []
    for m in cell.cells():
        if unless and unless(m):
            continue
        path = os.path.join(cell.REPO, cell.layout_path(m))
        if os.path.exists(path):
            with open(path, "rb") as fh:
                out.append((m, W.decode(fh.read())))
    return out


def volume(layout):
    return int(round(float(np.prod(np.asarray(layout["size"], float), axis=1).sum()), -2))


def scene(name):
    for root, _d, files in os.walk(os.path.join(cell.REPO, SCENES)):
        if name + ".unity" in files:
            with open(os.path.join(root, name + ".unity"), encoding="utf-8") as fh:
                return fh.read()
    raise SystemExit(f"no scene {name}")


def game_id(scene_name):
    """The GameModes number of the card that opens this scene."""
    import glob
    for path in glob.glob(os.path.join(cell.REPO, "Assets/_SO_Assets/**/ArcadeGame*.asset"), recursive=True):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if re.search(rf"(?m)^  SceneName: {scene_name}\s*$", text):
            return int(re.search(r"(?m)^  Mode: (\d+)", text).group(1))
    raise SystemExit(f"no card opens {scene_name}")


def mode_problems():
    """A listed mode must stand its pilots on the symmetric ring, which is the one measured here."""
    out = []
    for name, _own in MODES:
        text = scene(name)
        if "arrangeSpawnPointsAroundCell: 1" not in text or not re.search(r"spawnFormation: 0\s*\n", text):
            out.append(f"{name} does not start its pilots on the symmetric ring round the cell")
    return out


def words(text):
    """The label block a person may have edited: kept as it stands."""
    at = text.find("  pickerTemplate:") if text else -1
    return text[at:] if at >= 0 else ("  pickerTemplate: World  {world}\n  ownArenaLabel: Home arena\n"
                                      "  surpriseLabel: Surprise me\n  previousLabel: <\n  nextLabel: '>'\n")


def asset(rows, old):
    out = cell.arboretum.HEADER % (cell.L.guid_of(os.path.join(cell.REPO, LIBRARY_CS)), "WorldLibrary")
    out += "  worlds:\n"
    for m, layout, ring in rows:
        out += world_head(cell.guid(m.KEY, f"{m.NAME} Cell Config"), m.NAME)
        out += f"    Prisms: {len(layout['pos'])}\n    Volume: {volume(layout)}\n    Starts:\n"
        out += "".join(f"    - {{x: {r:g}, y: {t:g}}}\n" for r, t in ring)
    out += "  modes:\n"
    for name, own in MODES:
        out += f"  - Game: {game_id(name)}\n    Scene: {name}\n    KeepsOwnLife: {int(own)}\n"
    return out + words(old)


def world_head(key, name):
    """The lines that name one world: its config's key, the config asset's file name, and the CellName cell.py gives it."""
    return f"  - ConfigKey: {key}\n    ConfigName: {name} Cell Config\n    CellName: {name}\n"


def read_library():
    path = os.path.join(cell.REPO, LIBRARY)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return fh.read().replace("\r\n", "\n")


def shipped_starts(text, m):
    """The starts the library holds for a cell, or None."""
    at = text.find(cell.guid(m.KEY, f"{m.NAME} Cell Config"))
    if at < 0:
        return None
    block = re.split(r"\n  - Config|\n  modes:", text[at:], maxsplit=1)[0]     # "- ConfigKey", and "- Config" as it was
    return [(float(a), float(b)) for a, b in re.findall(r"- \{x: ([-\d.]+), y: ([-\d.]+)\}", block)]


def room_at(job):
    """The least room any pilot has at each of a cell's shipped starts."""
    layout, ring = job
    room = Room(layout)
    return [min(room.distance(p) for p in track(turned(formation(n), t), r)) for n, (r, t) in enumerate(ring, 1)]


def check(keys=None):
    """The shipped library against the shipped layouts: every number re-measured exactly, nothing searched again.

    A cell that waits to be listed has no starts to re-measure, so those are searched for, which is slow. With `keys` only the
    waiting cells among them are, so a check split into parts does not search for all of them in every part."""
    text = read_library()
    if text is None:
        return [f"{LIBRARY} is missing"]
    bad = mode_problems()
    rows, later = [], []
    waits = set(cell.waiting.folders())                   # read once: there are thousands of markers
    unasked = (lambda m: m.KEY in waits and m.KEY not in keys and not shipped_starts(text, m)) if keys else None
    for m, layout in layouts(unasked):
        ring = shipped_starts(text, m)
        if not ring and m.KEY in waits:
            if not keys or m.KEY in keys:
                later.append((m, layout))
            continue
        if not ring or len(ring) != PILOTS:
            bad.append(f"{m.NAME}: not in {LIBRARY} with starts for 1 to {PILOTS} pilots (cell.py write {m.KEY})")
            continue
        rows.append((m, layout, ring))
    with cell.workers(len(rows)) as each:
        for (m, _layout, _ring), spare in zip(rows, each(room_at, [(layout, ring) for _m, layout, ring in rows])):
            bad += [f"{m.NAME}: with {n} pilots one starts {least:.0f} units from a prism" for n, least in enumerate(spare, 1) if least < CLEAR]
    if later:                       # not in the library yet, but it must be able to join it
        with cell.workers(len(later)) as each:
            for (m, _layout), ring in zip(later, each(starts, [layout for _m, layout in later])):
                bad += [f"{m.NAME}: no ring has room for {ring.index(None) + 1} pilots"] if None in ring else []
    if not bad and asset(rows, text) != text:
        bad.append(f"{LIBRARY} differs from what arenas.py writes")
    return bad


def write(keys=None):
    """Author the library. `keys`: search again for these cells only and keep the others' starts. A waiting cell that is not
    among them is left out: it is not in the library, and the search for its starts was thrown away (five minutes for 754)."""
    old = read_library()
    waits = set(cell.waiting.folders()) - set(keys) if keys is not None else ()
    rows, found = [], {}
    for m, layout in layouts(lambda m: m.KEY in waits):
        ring = shipped_starts(old, m) if old and keys is not None and m.KEY not in keys else None
        found[m.KEY] = ring if ring and len(ring) == PILOTS else None
        rows.append((m, layout))
    search = [(m.KEY, layout) for m, layout in rows if found[m.KEY] is None]
    if search:
        with cell.workers(len(search)) as each:
            found.update(zip((k for k, _layout in search), each(starts, [layout for _k, layout in search])))
    rows, made, ok = [], rows, True
    still = set(cell.waiting.folders())                   # read once: there are thousands of markers
    for m, layout in made:
        ring = found[m.KEY]
        if None in ring:                                        # keep its old starts, and still save everyone else's new ones
            print(f"  FAIL {m.NAME}: no ring has room for {ring.index(None) + 1} pilots")
            ok = False
            ring = shipped_starts(old, m) if old else None
            if not ring or len(ring) != PILOTS:
                continue
        if m.KEY not in still:
            rows.append((m, layout, ring))
        print(f"  {m.NAME:<12} starts " + "  ".join(f"{n}: {r:g}u {t:g}deg" for n, (r, t) in enumerate(ring, 1)))
    path = os.path.join(cell.REPO, LIBRARY)
    text = asset(rows, old)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    with open(path + ".meta", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(cell.arboretum.META % cell.guid("arenas", "library"))
    print(f"  wrote {LIBRARY}: {len(rows)} worlds, {len(MODES)} modes")
    import on_demand
    on_demand.sync(cell.REPO, quiet=True)                       # one handle per world, so a match can load it
    return ok


def main(argv):
    if "--check" in argv:
        bad = check()
        print("\n".join("  FAIL " + b for b in bad) or "OK - every world is in the library and every start is clear")
        return 1 if bad else 0
    bad = mode_problems()
    if bad:
        print("\n".join("  FAIL " + b for b in bad))
        return 1
    return 0 if write() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
