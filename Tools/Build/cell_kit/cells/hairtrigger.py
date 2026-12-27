"""How a jellyfish stings: a capsule under pressure, a thread coiled inside it, a lid, and one hair that must not be touched.

Twelve capsules stand in the skin round the core. Most are loaded: through the gaps in the wall a pilot sees the barbed shaft and the coil
round it. One is going off now, with half its coil still inside. Three are spent, and their threads, turned inside out like a sleeve,
lie flung across the cell as long barbed tunnels.
"""
import math

import numpy as np

import room
import world as W

KEY = "hairtrigger"
SEED = 503
NAME = "Hair Trigger"
DESCRIPTION = "The skin of a jellyfish, armed. Wind down the coil inside a loaded capsule, slip out between its staves, then dive into the mouth of a thread that has fired and ride it, barbs outside, right across the cell."
ORIGIN = {
    "maker": "a living animal that builds each capsule once, fires it once, and grows another in its place",
    "today": "danger prisms on a creature are always live; nothing in a cell waits, fires and is spent",
    "needs": "a plant or creature part that is armed until something passes close, then throws out a line of mass and is safe",
}
SHELL, BARB, THREAD = W.JADE, W.RUBY, W.GOLD
TILT = W.frame([0.38, 0.84, 0.39], [0.80, -0.10, -0.59])
PHI = (1 + 5 ** 0.5) / 2
SEATS = [TILT @ W.unit(np.array(v, float)) for a in (-1, 1) for b in (-PHI, PHI) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
#        which capsules have fired, how far their thread has gone round the world, and which way it went
SPENT = {1: (2.35, 0.5), 6: (2.35, 2.2), 10: (2.35, 4.4), 3: (0.62, 1.1)}
MID, TALL, WIDE = 676.0, 218.0, 132.0
RISE, HALF = 1052.0, 52.0                                        # how high a thrown thread flies, and half its width


def wall_at(z):
    """Half the width of a capsule at height z from its middle: an egg, blunter at the top."""
    u = min(1.0, abs(z) / TALL)
    return WIDE * (1 - u ** 2.5) ** 0.5


def capsule(w, d, spin, open_):
    """The shell: staves with gaps between them, three hoops, and a lid with its hinge."""
    a, b = W.tangent_pair(d)
    c = d * MID
    w.part = "shell"
    rows, cols = 11, 20
    zs = np.linspace(-TALL * 0.97, TALL * 0.93, rows + 1)
    for j in range(rows):
        z0, z1 = zs[j], zs[j + 1]
        r0, r1 = wall_at(z0), wall_at(z1)
        z, r = (z0 + z1) / 2, (r0 + r1) / 2
        hoop = j in (2, 5, 8)
        for g in range(cols):
            if not hoop and g % 5 > 2:
                continue
            e = spin + math.tau * g / cols
            o = a * math.cos(e) + b * math.sin(e)
            run = d * (z1 - z0) + o * (r1 - r0)
            n = W.unit(np.cross(np.cross(d, o), run))
            w.plate(c + d * z + o * r, n if n @ o > 0 else -n, run, (math.tau * r / cols * 0.90, 7, np.linalg.norm(run) * 0.93), W.BLUE if hoop else SHELL)
    w.part = "lid"
    top = c + d * TALL * 0.97
    o = a * math.cos(spin) + b * math.sin(spin)
    t = 2.0 if open_ else 0.0                                    # thrown right back on its hinge
    hinge = top - o * 62
    x, y = o * math.cos(t) + d * math.sin(t), np.cross(d, o)
    n = d * math.cos(t) - o * math.sin(t)
    for q, long in ((-2, 62), (-1, 104), (0, 122), (1, 104), (2, 62)):
        w.plate(hinge + x * (62 + q * 24) + n * 9, n, y, (22.5, 8, long), W.BLUE)


def coil(w, d, spin, share, shaft):
    """The thread still inside: a coil that follows the wall, and up its middle the shaft with its barbs folded."""
    a, b = W.tangent_pair(d)
    c = d * MID
    w.part = "coil"
    turns = 9.0 * share
    pts = []
    for q in range(int(turns * 40) + 1):
        t = q / 40 / 9.0
        z = -TALL * 0.78 + TALL * 1.42 * t
        e = spin + math.tau * 9.0 * t
        pts.append(c + d * z + (a * math.cos(e) + b * math.sin(e)) * (wall_at(z) - 27))
    w.rod(np.array(pts), 13, 11, 33, THREAD, normal=lambda p: W.unit((p - c) - d * ((p - c) @ d)))
    if not shaft:
        return
    w.part = "shaft"
    w.rod([c + d * z for z in np.linspace(-TALL * 0.25, TALL * 0.84, 9)], 17, 17, 40, BARB)
    for k in range(15):
        z = -TALL * 0.20 + TALL * 0.98 * k / 14
        e = spin + 2.4 * k
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + d * z + o * 25, np.cross(d, o), W.unit(d * 0.9 - o * 0.5), (16, 7, 36), BARB)


def thrown(w, d, far, way, i):
    """The thread outside: three strands wound into a sleeve, hoops to hold it, and barbs standing out along each strand."""
    a, b = W.tangent_pair(d)
    g = a * math.cos(way) + b * math.sin(way)
    h = np.cross(d, g)
    P = []
    for s in np.linspace(0, far, 400):
        lift = 1 - math.exp(-(s / 0.10) ** 1.4)
        side = 0.10 * math.sin(3.4 * s) * min(1, s / 0.5)
        P.append(W.unit(d * math.cos(s) + g * math.sin(s) + h * side) * (MID + TALL * 0.9 + (RISE - MID - TALL * 0.9) * lift))
    P = W.resample(np.array(P), 14)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = h - T * (T @ h)[:, None]
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    V = np.cross(T, U)
    n = len(P)
    size = HALF * np.minimum(1, 0.62 + 0.012 * np.arange(n)) * np.minimum(1, 0.35 + (n - 1 - np.arange(n)) / 22)
    for lane in range(3):
        e = math.tau * lane / 3 + 0.115 * np.arange(n)
        O = U * np.cos(e)[:, None] + V * np.sin(e)[:, None]
        L = P + O * size[:, None]
        w.part = "sleeve"
        w.rod(L, 28, 7, 40, THREAD, normal=lambda c: W.unit(c - P[np.argmin(((P - c) ** 2).sum(1))]))
        w.part = "barb"
        for k in range(6 + 2 * lane, n - 6, 7):
            back = W.unit(O[k] - T[k] * 0.55)                    # they lie back along the thread, so it goes in and not out
            w.plate(L[k] + back * 26, np.cross(T[k], O[k]), back, (20, 8, 42), BARB)
    w.part = "hoop"
    for k in range(10, n - 8, 13):
        for q in range(9):
            e = math.tau * q / 9
            o = U[k] * math.cos(e) + V[k] * math.sin(e)
            w.plate(P[k] + o * (size[k] - 10), o, np.cross(T[k], o), (9, 5, math.tau * size[k] / 9 * 0.80), W.BLUE)
        if k % 39 == 10:
            w.sow(P[k] + U[k] * (size[k] + 6), U[k], W.BASKET)
    if far > 1:
        w.part = "tip"
        for q in range(5):
            e = math.tau * q / 5
            o = U[-1] * math.cos(e) + V[-1] * math.sin(e)
            w.plate(P[-1] + T[-1] * 14 + o * 12, W.unit(o + T[-1] * 0.4), T[-1], (13, 6, 40), BARB)


def hairs(w, d, spin, i):
    """The trigger: one long hair on the hinge's far side, in a ring of short stiff ones."""
    a, b = W.tangent_pair(d)
    w.part = "hair"
    for k in range(11):
        e = spin + 0.35 + (math.tau - 0.7) * k / 10
        o = a * math.cos(e) + b * math.sin(e)
        long = k == 5
        base, up = (W.unit(d * 470 + o * 176) * 462), (505 if long else 150 + 34 * math.sin(2.1 * k + i))
        pts = [base + d * up * t + o * (34 * math.sin(1.5 * t) - (90 * t * t if long else 0)) for t in np.linspace(0, 1, 12)]
        w.rod(np.array(pts), 11 if long else 9, 11 if long else 9, 38, BARB if long else W.BLUE)
        if k in (1, 9):
            w.sow(pts[-1] + d * 10, d, W.WATER)
    w.part = "socket"
    for r, n, dom in ((150, 20, BARB), (196, 26, BARB)):
        for k in range(n):
            e = math.tau * (k + 0.5) / n
            o = a * math.cos(e) + b * math.sin(e)
            p = W.unit(d * 452 + o * r)
            w.plate(p * 452, W.unit(p + o * 0.35), np.cross(d, o), (36, 8, math.tau * r / n * 0.90), dom)


def skin(w):
    """The cushion cells between: low six-sided pads, each with a dimple."""
    w.part = "skin"
    P = W.fibonacci(330)
    S = np.array(SEATS)
    for i, p in enumerate(P):
        if (S @ p).max() > math.cos(0.47):
            continue
        a, b = W.tangent_pair(p)
        for q in range(6):
            e = math.tau * q / 6
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(p * 448 + o * 26, W.unit(p + o * 0.30), np.cross(p, o), (19, 7, 27), W.BLUE)
        if i % 3 == 0:
            w.plate(p * 443, p, a, (22, 6, 22), (SHELL, BARB, THREAD)[i // 3 % 3])
        if i % 2 == 1:
            w.sow(p * 456, p, (W.BED, W.LEDGE, W.CLIMB)[i // 2 % 3])


def build(w):
    for i, d in enumerate(SEATS):
        spin = 1.7 * i
        far, way = SPENT.get(i, (0.0, 0.0))
        capsule(w, d, spin, i in SPENT)
        if far:
            thrown(w, d, far, way, i)
        if far < 1:
            coil(w, d, spin, 0.45 if far else 1.0, not far)
        hairs(w, d, spin, i)
    skin(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_A, _B = W.tangent_pair(SEATS[0])
_C, _D = W.tangent_pair(SEATS[3])
_E, _H = W.tangent_pair(SEATS[1])
_G = _E * math.cos(0.5) + _H * math.sin(0.5)
_N = np.cross(SEATS[1], _G)


def along(s, r=RISE):
    return W.unit(SEATS[1] * math.cos(s) + _G * math.sin(s) + _N * 0.10 * math.sin(3.4 * s) * min(1, s / 0.5)) * r


SHOTS = {
    "whole": {"azimuth": 40, "elevation": 24, "radius": 1100, "distance": 0.95, "centreOrigin": True, "fov": 72},
    "loaded": eye(SEATS[0] * 760 + _A * 400, SEATS[0] * 680, 74, SEATS[0]),
    "firing": eye(SEATS[3] * 900 + _C * 420 - _D * 120, SEATS[3] * 830, 82, SEATS[3]),
    "thread": eye(along(0.8), along(1.0), 100, along(0.8, 1.0)),
    "flung": eye(along(0.95, 930) + _N * 260, along(1.4, 1040), 84, along(1.0, 1.0)),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Workbasket", "cytoplasm": ("Culture", "layers"), "sky": "Tentacles"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Anemone", "element": "Charge", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.45},
    {"species": "Halimeda", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Nettle", "Space"), ("Siphon", "Time"), ("Minnow", "Charge"), ("Glaucus", "Mass"))]
HIVES = []
