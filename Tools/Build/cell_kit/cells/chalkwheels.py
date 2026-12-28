"""The armour of a drifting plant of one cell: chalk wheels, grown inside it one at a time and pushed out to lock with the others.

Each wheel is two shields on one short tube, like a cotton reel, and the sea can see in through every hub. When the plant dies its
wheels come apart and sink, and enough of them make a white cliff. Here the globe is whole but for the gap where the last wheels are
leaving; under it stand the trumpets of a second kind of armour, on a floor paved with the wheels of those that sank before.
"""
import math

import numpy as np

import room
import world as W

KEY = "chalkwheels"
SEED = 467
NAME = "Chalk Wheels"
DESCRIPTION = "A drifting plant too small to see wears a globe of chalk wheels, and white cliffs are made of nothing else. Dive through a hub, race round between the two shields, and leave by the gap where the last wheels are coming loose."
ORIGIN = {
    "maker": "a living drifter that grows a wheel inside itself, pushes it out and locks it to its neighbours",
    "today": "the world lays the wheels, the trumpets and the paved floor",
    "needs": "a creature that lays prisms on its own outside and sheds the oldest, so that a dead one leaves its armour to sink",
}
UPPER, TRUMPET, LOWER = W.TEAMS
COUNT, OUT, IN = 30, 905.0, 795.0                                # wheels in the globe, and how high the two shields ride
GAP = W.unit([0.55, 0.62, 0.56])
SEATS = [d for d in W.fibonacci(COUNT)]
AGE = sorted(range(COUNT), key=lambda k: -(SEATS[k] @ GAP))
LOOSE, OLDEST = AGE[:4], AGE[-10:]                               # new wheels are pushed out by the gap, so the oldest are across from it


def blades(w, c, up, a, r0, r1, n, rows, rise, twist, thick, team, part, pale=0):
    """One shield: blades from the tube to the rim, each lying a little over the next, bending round as they go out."""
    b = np.cross(up, a)
    w.part = part

    def at(e, f):
        r = r0 + (r1 - r0) * f
        e = e + twist * f * f
        return c + (a * math.cos(e) + b * math.sin(e)) * r + up * rise * (f * f if rise < 0 else f)
    for i in range(n):
        e = math.tau * i / n
        for q in range(rows):
            p0, p1 = at(e, q / rows), at(e, (q + 1) / rows)
            go = p1 - p0
            m = (p0 + p1) / 2
            out = W.unit((m - c) - up * ((m - c) @ up))
            side = np.cross(up, out)
            nrm = W.unit(np.cross(go, side))
            nrm = nrm if nrm @ up > 0 else -nrm
            wide = math.tau * np.linalg.norm((m - c) - up * ((m - c) @ up)) / n
            w.plate(m, W.unit(nrm + 0.20 * side), go, (wide * 0.86, thick, np.linalg.norm(go) * 0.93), W.BLUE if pale and i % pale == 0 else team)


def wheel(w, c, up, S, spin, n=30, low=True, name="", team=UPPER):
    """Two shields on a tube, and a cross of bars half way down the hub that leaves four windows, or one, to fly through."""
    a, b = W.tangent_pair(up)
    a = a * math.cos(spin) + b * math.sin(spin)
    b = np.cross(up, a)
    hub = 0.34 * S
    blades(w, c, up, a, hub + 9, S, n, 3, -0.17 * S, 0.34, 8, team, name + "upper", 6)
    w.ring(c + up * 7, up, hub, 20, 10, max(14, round(math.tau * hub / 34)), W.BLUE)
    if low:
        drop = OUT - IN
        blades(w, c - up * drop, up, a, hub + 9, 0.86 * S, n - 6, 2, -0.11 * S, -0.30, 8, LOWER, name + "lower", 4)
        w.part = name + "tube"
        m = 14
        for q in range(2):
            for i in range(m):
                e = math.tau * (i + 0.5 * q) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(c - up * drop * (0.24 + 0.50 * q) + o * hub, o, up, (math.tau * hub / m * 0.86, 7, drop * 0.45), W.BLUE)


def globe(w):
    for k, d in enumerate(SEATS):
        if k in LOOSE:
            continue
        near = max(d @ e for j, e in enumerate(SEATS) if j != k)
        S = min(262.0, OUT * math.tan(math.acos(near) / 2) * 0.99)
        wheel(w, d * OUT, d, S, 0.7 * k, team=TRUMPET if k in OLDEST else UPPER)
        u, v = W.tangent_pair(d)
        o = u * math.cos(k) + v * math.sin(k)
        if k % 2:
            w.sow(d * (OUT + 12) + o * 0.36 * S, d, (W.LEDGE, W.BASKET)[k // 2 % 2])
        else:
            w.sow(d * (IN - 16) + o * 0.5 * S, -d, W.CLIMB)


def loose(w):
    """The wheels that are leaving, tipped over and turning."""
    u, v = W.tangent_pair(GAP)
    for i, k in enumerate(LOOSE):
        e = math.tau * i / 4 + 0.5
        o = u * math.cos(e) + v * math.sin(e)
        c = W.unit(GAP + o * 0.27) * (930 + 45 * (i % 2))
        wheel(w, c, W.unit(o * (1.1 if i % 2 else -0.9) + GAP * 0.55 + np.cross(GAP, o) * 0.4), 118, i, 22, low=False, name="loose ")


def trumpets(w):
    """The other kind of armour: thin stems that open into bells, a wood of them under the globe."""
    for k, d in enumerate(W.fibonacci(34)):
        if d @ GAP > 0.80:
            continue
        a, b = W.tangent_pair(d)
        top = 655 + 45 * math.sin(2.4 * k)
        w.part = "stem"
        for q in range(6):
            h = 446 + (top - 60 - 446) * (q + 0.5) / 6
            r = 17 - 1.1 * q
            for i in range(5):
                e = math.tau * (i + 0.5 * (q % 2)) / 5
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * h + o * r, o, d, (r * 1.20, 5, (top - 506) / 6 * 0.93), TRUMPET)
        w.part = "bell"
        prof = [(16, -58), (27, -30), (48, -8), (82, 5)]
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            n = 14
            for i in range(n):
                e = math.tau * (i + 0.5) / n
                o = a * math.cos(e) + b * math.sin(e)
                go = o * (r1 - r0) + d * (h1 - h0)
                w.plate(d * (top + (h0 + h1) / 2) + o * (r0 + r1) / 2, np.cross(np.cross(d, o), go), go,
                        ((r0 + r1) * math.tan(math.pi / n) * 0.90, 6, np.linalg.norm(go) * 0.92), W.BLUE if r1 == 82 and i % 2 else TRUMPET)
        if k % 2:
            w.sow(d * (top - 90) + a * 20, a, W.CLIMB)


def whips(w):
    """The plant's two oars and the short coiled thread it feels with, out through the gap."""
    u, v = W.tangent_pair(GAP)
    w.part = "whip"
    for s in (-1, 1):
        p = [GAP * (450 + 670 * t) + u * s * (30 + 150 * t * t) + v * 70 * math.sin(7.5 * t + s) * t for t in np.linspace(0, 1, 34)]
        w.rod(p, 17, 11, 30, TRUMPET, taper=lambda t: 1.25 - 0.8 * t, normal=lambda q: v)
    p = [GAP * (450 + 210 * t) + (u * math.cos(17 * t) + v * math.sin(17 * t)) * (34 - 12 * t) for t in np.linspace(0, 1, 60)]
    w.rod(p, 10, 8, 26, W.BLUE, normal=lambda q: q - GAP * (q @ GAP))


def floor(w):
    """Those that sank before: small wheels lying flat, rim to rim, chalk on its way to being a cliff."""
    for k, d in enumerate(W.fibonacci(92)):
        a, b = W.tangent_pair(d)
        w.part = "sunk"
        for i in range(12):
            e = math.tau * (i + 0.1 * k) / 12
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * 438 + o * 49, W.unit(d + 0.22 * np.cross(d, o) - 0.12 * o), o, (22, 5, 40), W.BLUE if k % 3 else LOWER)
        if k % 3 == 0:
            w.sow(d * 440, d, (W.BED, W.WATER)[k // 3 % 2])


def build(w):
    globe(w)
    loose(w)
    whips(w)
    trumpets(w)
    floor(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_U, _V = W.tangent_pair(GAP)
_T = W.unit(_U + 0.2 * _V)
SHOTS = {
    "whole": {"azimuth": 100, "elevation": 30, "radius": 1130, "distance": 1.04, "centreOrigin": True, "fov": 74},
    "gap": eye(GAP * 1130 + _U * 190, GAP * 500 - _U * 90, 92, _V),
    "between": eye(W.unit(_T + 0.05 * GAP) * 850, W.unit(_T + 0.75 * _V) * 850, 96, _T),
    "under": eye(_T * 735, W.unit(_T - 0.9 * _V) * 620, 96, _T),
    "hub": eye(SEATS[LOOSE[-1]] * 1130 - GAP * 420, SEATS[15] * 700, 84),
}
PARTS = {"nucleus": "Midnightcoach", "membrane": "Pondwater", "cytoplasm": ("Plankton", "streams"), "sky": "Twittwoisfour"}
FLORA = [
    {"species": "Diatom", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Anemone", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Charge"), ("Trilobite", "Mass"), ("Scallop", "Space"), ("Ammon", "Time"))]
HIVES = []
