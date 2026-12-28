"""DNA being copied: the ladder being unzipped by a ring that runs along it, one side copied in one long go, the other side in short pieces backwards, each started by a little primer and joined up afterwards, with clamps like doughnuts holding the copiers on.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "bothatonce"
SEED = 2626
NAME = "It Has to Be Copied Before Tonight"
DESCRIPTION = "Somebody has to copy out the whole book before the cell can split, and there is only tonight. The zip runs along in front at a thousand letters a second. The one side is easy, you follow it. The other side is printed the wrong way round, so you have to run ahead, and write backwards, and run ahead again."
ORIGIN = {
    "maker": "a cell that means to be two cells by the morning",
    "today": "page nine million, and a long way to go",
    "needs": "somebody to unzip, two to write, and one to run back for the ends",
}
OLD, WRITER, NEW = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
R = 700.0
FORK = math.radians(-96)


def road(a, k=0.0):
    """The way the ladder lies: round the core, tilted. k is which way it has parted from the middle (-1 the lower, 1 the upper)."""
    d = max(0.0, (a - FORK)) if k else 0.0
    part = 1 - math.exp(-(d / 0.62) ** 2)
    r = R + 40 * part
    y = k * (330 * part) + 60 * math.sin(a * 2)
    p = np.array([r * math.cos(a), y, r * math.sin(a)])
    c, s = math.cos(0.22), math.sin(0.22)
    return np.array([p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c])


def ladder(w, lo, hi, k, two, name, broken=False):
    """A stretch of ladder between two angles, along branch k. two says which rails are there: (old, new)."""
    n = max(4, int((hi - lo) * R / 25))
    frames = []
    for i in range(n + 1):
        a = lo + (hi - lo) * i / n
        c = road(a, k)
        d = W.unit(road(a + 0.01, k) - road(a - 0.01, k))
        o = W.unit(c - d * (c @ d))
        f = (a - FORK) * R / 80 * (1 if two[1] else 0.25)
        x = o * math.cos(f) + np.cross(d, o) * math.sin(f)
        frames.append((c, d, x))
    for e, dom, there in ((1, OLD, two[0]), (-1, NEW, two[1])):
        if not there:
            continue
        pts = [c + x * e * 94 for c, d, x in frames]
        w.part = name if e == 1 else "new rail"
        w.rod([p for p in pts if 440 < np.linalg.norm(p) < 1130], 42, 20, 42, OLD if (name == "old ladder") else dom)
    for i in range(1, n, 2):
        c, d, x = frames[i]
        a = [c + x * 78, c + x * (6 if not two[1] else -78)]
        if min(np.linalg.norm(q) for q in a) > 436:
            w.part = "rungs"
            w.rod(a, 25, 14, 80, W.BLUE, normal=d)


def ring(w, a, k, r, wide, n, dom, name, teeth=0):
    """A ring that goes round the ladder at angle a."""
    c = road(a, k)
    d = W.unit(road(a + 0.01, k) - road(a - 0.01, k))
    x, y = W.tangent_pair(d)
    for i in range(n):
        f = math.tau * i / n
        o = x * math.cos(f) + y * math.sin(f)
        for z in ((-1, 1) if wide > 60 else (0,)):
            w.part = name
            w.plate(c + o * r + d * z * wide * 0.27, o, d, (math.tau * r / n * 0.93, 24, wide * (0.52 if z else 1)), dom if (i % 6) else W.BLUE)
        if teeth and i % teeth == 0:
            w.plate(c + o * (r + 27), np.cross(o, d), o, (wide * 0.8, 16, 32), dom)


def writer(w, a, k, turn):
    """One that copies: a hand shut round the ladder, a palm with fingers over and a thumb under."""
    c = road(a, k)
    d = W.unit(road(a + 0.01, k) - road(a - 0.01, k)) * turn
    o = W.unit(c - d * (c @ d))
    b = np.cross(d, o)
    for i, q in enumerate(W.fibonacci(74)):
        if q[2] > 0.72 or q[2] < -0.86 or (q[1] < -0.35 and abs(q[0]) < 0.35):
            continue
        p = c + (b * q[0] * 156 + o * q[1] * 160 + d * q[2] * 142)
        if 440 < np.linalg.norm(p) < 1135:
            w.part = "writers"
            n = b * q[0] + o * q[1] + d * q[2]
            w.plate(p, n, d + n * 0.1, (62, 21, 66), W.BLUE if i % 11 == 5 else WRITER)
    for j in range(4):                                                       # fingers
        s = (j - 1.5) * 46
        pts = [c + b * s + o * (172 * math.cos(t)) + d * (90 + 105 * math.sin(t)) for t in np.linspace(-0.2, 1.7, 7)]
        w.part = "writers"
        w.rod([p for p in pts if 440 < np.linalg.norm(p) < 1135], 34, 21, 40, WRITER)


def build(w):
    ladder(w, FORK - 2.35, FORK - 0.10, 0.0, (True, True), "old ladder")     # still to do
    ladder(w, FORK + 0.18, FORK + 0.60, 1.0, (True, False), "old rail")
    ladder(w, FORK + 0.60, FORK + 2.62, 1.0, (True, True), "old rail")       # the easy side: copied in one go
    ladder(w, FORK + 0.18, FORK + 1.00, -1.0, (True, False), "old rail")
    for lo, hi in ((1.00, 1.42), (1.50, 1.98), (2.06, 2.62)):                # the hard side: in pieces, with a gap before each
        ladder(w, FORK + lo, FORK + hi, -1.0, (True, True), "old rail")
        ladder(w, FORK + hi, FORK + hi + 0.08, -1.0, (True, False), "old rail")
    ring(w, FORK - 0.02, 0.0, 172, 104, 30, NEW, "zip", 4)                    # the one that unzips
    writer(w, FORK + 0.62, 1.0, -1)
    ring(w, FORK + 0.86, 1.0, 150, 52, 26, WRITER, "clamp")
    writer(w, FORK + 1.03, -1.0, 1)
    ring(w, FORK + 1.27, -1.0, 150, 52, 26, WRITER, "clamp")
    ring(w, FORK + 2.02, -1.0, 150, 52, 26, WRITER, "clamp")
    p, q = road(FORK + 0.62, 1.0), road(FORK + 1.03, -1.0)                   # the arm that holds the two writers to the one that unzips
    z = road(FORK - 0.02)
    hub = W.unit(p + q + z * 0.6) * 960
    for s in (p, q, z):
        t = s + W.unit(s) * 140
        w.part = "arm"
        w.rod([t + (hub - t) * u + W.unit(hub) * 34 * math.sin(math.pi * u) for u in np.linspace(0, 1, 9)], 27, 20, 44, WRITER)
    for i, d in enumerate(W.fibonacci(30)):
        w.part = "arm"
        w.plate(hub + d * 52, d, W.tangent_pair(d)[0], (31, 15, 31), WRITER)
    for i in range(80):                                                      # loose letters, waiting to be picked up
        a = FORK + 0.2 + 2.3 * ((i * 0.618) % 1)
        side = 1 if i % 2 else -1
        c = road(a, side)
        d = W.fibonacci(80)[(i * 13) % 80]
        c = c + d * (215 + 120 * ((i * 0.7549) % 1))
        if 470 < np.linalg.norm(c) < 1125:
            w.part = "letters"
            x, y = W.tangent_pair(d)
            w.plate(c, d, x, (24, 14, 52), NEW)
            w.plate(c + x * 27, d, y, (20, 13, 40), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "zip", "clamp", "writers", "arm", "old rail", "old ladder", "new rail", "rungs", "letters")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-140, 830, -790], [30, 0, -20], 104),
    "fork": eye(road(FORK) * 1.42 + np.array([-330, 120, 0]), road(FORK + 0.3), 96),
    "pieces": eye([1090, -330, -120], [420, -230, 60], 98),
    "front": eye([60, 60, -1160], [40, 0, 0], 104),
}
PARTS = {"nucleus": "Bottomrow", "membrane": "Itgoesonlikethat", "cytoplasm": ("Helix", "twine"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Space", 3), ("Firefly", "Charge", 4), ("Starling", "Time", 4), ("Crab", "Mass", 3))]
HIVES = []
